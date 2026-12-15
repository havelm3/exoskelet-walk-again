"""Měření proti předchozímu esíčku a prostorová kontrola obálek, délky v mm."""
from mathutils import Vector
from pathlib import Path
from runpy import run_path
import hashlib
import struct
from array import array
import bpy

DIR=Path(__file__).resolve().parent.parent
geo=run_path(str(DIR/"skripty/overit-senzorovou-vlozku.py"))
profile=run_path(str(DIR/"skripty/overit-stehno-esicko.py"))
BEAM="A | stehenní nosník mezi oběma klouby"


def assembly_snapshot(skip_mannequin=False):
    """Compare two independently saved scenes, including hidden parts and controls."""
    snapshot={}
    def field(h,items,key,dim,dtype):
        buf=array(dtype,[0])*(dim*len(items))
        items.foreach_get(key,buf)
        h.update(buf.tobytes())
    def drivers(block):
        a=getattr(block,"animation_data",None)
        if not a:return ()
        return tuple(sorted((f.data_path,f.array_index,f.driver.expression,
            tuple((v.name,tuple((t.id.name if t.id else None,t.data_path) for t in v.targets))
                  for v in f.driver.variables)) for f in a.drivers))
    for obj in bpy.context.scene.objects:
        if skip_mannequin and any(c.name=="Figurína 170 cm | neutrální stoj" for c in obj.users_collection):continue
        h=hashlib.sha256()
        matrix=tuple(v for row in obj.matrix_world for v in row)
        h.update(struct.pack("16f",*matrix))
        bindings=(obj.type,obj.parent.name if obj.parent else None,sorted(c.name for c in obj.users_collection),
                  obj.hide_get(),obj.hide_viewport,obj.hide_render,drivers(obj),
                  obj.instance_collection.name if obj.instance_collection else None)
        h.update(repr(bindings).encode())
        for key in ("Úhel","Poloha","Rozložení","Otevřít kryty"):
            if key in obj:h.update(repr((key,obj[key])).encode())
        d=obj.data
        if obj.type=="MESH":
            field(h,d.vertices,"co",3,"f");field(h,d.edges,"vertices",2,"i")
            field(h,d.loops,"vertex_index",1,"i");field(h,d.polygons,"loop_total",1,"i")
        if obj.type=="CURVE":
            h.update(repr((d.bevel_depth,d.bevel_resolution,d.resolution_u,drivers(d))).encode())
            for spline in d.splines:
                field(h,spline.points,"co",4,"f")
                field(h,spline.bezier_points,"co",3,"f")
            if d.shape_keys:
                for block in d.shape_keys.key_blocks:
                    field(h,block.data,"co",3,"f")
        snapshot[obj.name]=h.digest()
    return snapshot


def section(include_upper=True):
    objs=bpy.context.scene.objects
    mesh=objs[BEAM]
    rows,h=profile["audit"]([564.031+i*.25 for i in range(676)],include_upper)
    xmin,xmax,ymin,ymax=profile["sample"](mesh,[715.001])[0]
    inside=objs["Stehenní upínka | hladká vnitřní deska"]
    ex,ey,z=inside["Původ upínky [mm]"]
    skin=1000*(inside.matrix_world@(Vector((ex+.2,ey,z))/1000)).x
    screws=[o for o in objs if o.name.startswith("Stehenní upínka | přípoj M4")]
    axis=sum(o.matrix_world.translation.x*1000 for o in screws)/len(screws)
    shell=geo["geometry"](objs["Plášť X+ | vnitřní díl s okny"])
    face=shell.ray_cast(Vector((140,49,715)),Vector((1,0,0)),150)[0].x
    return rows,h,(xmin,xmax,ymin,ymax,skin,axis,face)


def fit():
    objs=bpy.context.scene.objects
    envelope=[objs["Kontrolní obálka | "+label] for label in ("Stehno","Pánev")]
    rigid=[o for o in objs if o.type=="MESH" and (o.name==BEAM or o.name.startswith((
        "Plášť X+ |","Objímka stehna | horní","Stehenní upínka |","Svěrný šroub M4 | horní",
        "Šroub víka M3 | horní","Kanál 05 |","A | napojení na tuhou pánevní")))]
    rigid=[o for o in rigid if "textil" not in o.name]
    hip=objs["Kyčel IKO | pevná osa"]
    minima=[(1e6,None,None) for e in envelope]
    for angle in range(0,61,5):
        hip["Úhel"]=angle;hip.update_tag();bpy.context.view_layer.update()
        for i,obj in enumerate(envelope):
            body=geo["geometry"](obj)
            sample=[1000*(obj.matrix_world@v.co) for v in obj.data.vertices]
            for other in rigid:
                solid=geo["geometry"](other)
                assert not body.overlap(solid),(angle,obj.name,other.name,"průnik povrchů")
                point=1000*(other.matrix_world@other.data.vertices[0].co)
                assert not geo["inside"](body,point) and not geo["inside"](solid,sample[0])
                # Bidirectional vertex-to-surface sampling; no claim about
                # edge-to-edge nearest points or continuous-angle minima.
                a=min(solid.find_nearest(pt)[3] for pt in sample)
                b=min(body.find_nearest(1000*(other.matrix_world@v.co))[3] for v in other.data.vertices)
                if min(a,b)<minima[i][0]:minima[i]=(min(a,b),angle,other.name)
    hip["Úhel"]=0;hip.update_tag();bpy.context.view_layer.update()
    print("Ověřeno",len(rigid),"tuhých dílů, 13 úhlů kyčle, nejbližší vzorky",minima)


def upper_tool():
    objs=bpy.context.scene.objects
    obstacles=[o for o in objs if o.type=="MESH" and (o.name==BEAM or o.name.startswith(
               ("Plášť X+ |","Objímka stehna | horní","Stehenní upínka |","Svěrný šroub M4 | horní",
                "Šroub víka M3 | horní","Kanál 05 |")))]
    for screw in [o for o in obstacles if "přípoj M4" in o.name]:
        p=1000*screw.matrix_world.translation+Vector((0,-4.05,0))
        for obj in obstacles:
            if obj==screw:continue
            solid=geo["geometry"](obj)
            for dx,dz in ((0,0),(2,0),(-2,0),(0,2),(0,-2)):
                assert solid.ray_cast(p+Vector((dx,0,dz)),Vector((0,-1,0)),60)[0] is None,(screw.name,obj.name)
    print("Přístup k oběma M4 ve směru −Y, pět paprsků na Ø4 v délce 60 mm.")


if __name__=="__main__":
    study=bpy.data.filepath
    tilted=bool(bpy.context.scene.get("Sklon horního pásu [°]"))
    after,h,m=section(not tilted)
    bpy.ops.wm.open_mainfile(filepath=str(DIR/"archiv/stehno-esicko.blend"))
    before,h0,m0=section(not tilted)
    bpy.ops.wm.open_mainfile(filepath=study)
    assert h==h0
    assert max(abs(a[i]-b[i]) for a,b in zip(after,before) for i in (2,3))<.002
    assert all((a[0]+a[1])<=(b[0]+b[1])+.001 for a,b in zip(after,after[1:]))
    for label,v in (("před",m0),("po",m)):
        xmin,xmax,ymin,ymax,skin,axis,face=v
        print(label,"střed X / průřez / deska X / osa M4 X / líc krytu X / dosah k desce / osa–líc",
              (xmin+xmax)/2,(xmax-xmin,ymax-ymin),skin,axis,face,xmin-skin,axis-skin)
    assert 17.8<m0[0]-m[0]<18 and abs(m0[6]-m[6]-18)<.01
    assert 11.3<m[4]-m0[4]<11.5 if tilted else abs(m[4]-m0[4])<.001
    upper_tool()
    fit()
    if Path(study).name=="osazena-strana-jednostranna-archiv.blend":
        bpy.ops.wm.open_mainfile(filepath=study)
        canonical=assembly_snapshot(skip_mannequin=True)
        bpy.ops.wm.open_mainfile(filepath=str(DIR/"archiv/stehno-kratsi-konzola.blend"))
        approved=assembly_snapshot()
        changed={n for n in set(canonical)|set(approved) if canonical.get(n)!=approved.get(n)}
        expected=({n for n in canonical if n.startswith("Stehenní upínka |")}
                  |{"Objímka stehna | horní vnitřní","Vyjmutí | dva šrouby konzoly",
                    "Sklon horní stehenní upínky","Polstrování pásu | horní"}) if tilted else set()
        assert changed==expected,("rozdíly proti schválené studii",changed^expected)
        print("Shoda sítí, transformací, křivek, ovládání a počáteční viditelnosti:",len(canonical)-len(expected),
              "objektů; lokální změny horního pásu:",len(expected))
