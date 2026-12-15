"""Protější vybavená X−. Rozměry a zdrojové sítě jsou v metrech."""
from pathlib import Path
import bpy
from mathutils import Matrix,Vector

SWITCH="Levá strana X−"
SOURCE="Původ X+"
COL="FIT X− | osazená levá strana"
SCAN="Strana X−"
MIRROR=Matrix.Diagonal((-1.,1.,1.,1.))
FRAME=Matrix.Translation((.008,0,0)) @ MIRROR
TURN_HUB=Matrix.Diagonal((1.,-1.,1.,1.))
MARKERS=("Kyčel IKO | pevná osa","Koleno IKO | pevná osa","Kotník X+ | osa pasivního kloubu")


def visible(own,ctrl,mode,source=None):
    for key in ("hide_viewport","hide_render"):
        d=own.driver_add(key).driver
        var=d.variables.new();var.name="stav";var.targets[0].id=ctrl;var.targets[0].data_path='["'+SWITCH+'"]'
        d.expression=f"stav!={mode}"
        if source:
            v=d.variables.new();v.name="skryt";v.targets[0].id=source;v.targets[0].data_path=key
            d.expression+=" or skryt"


def rear_clearance(scene,left):
    """Move the left junction away from the actual asymmetrical pelvic scan."""
    def offset_y(y):
        t=max(0.,min(1.,(y-.095)/.047))
        return .026*t*t*(3-2*t)
    for name,o in left.items():
        src=scene.objects[name]
        if name.startswith("Pánev |"):
            o.data=src.data.copy()
            o.data.transform(Matrix.Translation((0,.026,0)))
            o["Úprava"]="Rozbočovač X− posunut o 26 mm v +Y."
        elif name.startswith(("Signál 07","Kanál 07")):
            o.data=src.data.copy()
            local_vector=src.matrix_world.inverted().to_3x3()@Vector((0,1,0))
            if o.type=="CURVE":
                for spline in o.data.splines:
                    for p in spline.points:
                        xyz=p.co.to_3d()
                        p.co=(*(xyz+local_vector*offset_y((src.matrix_world@xyz).y)),1.)
            else:
                verts=o.data.vertices
                assert len(verts)%26==0
                for pos in range(0,len(verts),26):
                    centre=(verts[pos].co+verts[pos+12].co)*.5
                    dy=local_vector*offset_y((src.matrix_world@centre).y)
                    for i in range(pos,pos+26):verts[i].co+=dy
                o.data.update()
            o["Úprava"]="Chráněný přívod do přemístěné skříně; společný vstup na kloubu."
    # Two local standoffs terminate against the housing mounting ears. Their
    # foot profiles follow sampled scan points with a 1.5 mm pad allowance.
    scan=scene.objects["Pánev"];inv=scan.matrix_world.inverted()
    owner=scene.objects["FIT X+ | posun rámu vůči stojné noze"]
    for x,tag in ((-.159,167),(-.179,187)):
        flange=left["Pánev | příruba skříně "+str(tag)]
        pts=[];faces=[]
        for yrear in (False,True):
            for ix in range(3):
                for iz in range(5):
                    point=Vector((x+(ix-1)*.0025,.3,.922+(iz-2)*.003))
                    hit,co,_,_=scan.ray_cast(inv@point,(inv.to_3x3()@Vector((0,-1,0))).normalized())
                    assert hit
                    point.y=.154 if yrear else (scan.matrix_world@co).y+.0015
                    pts.append(point)
        for k in (0,15):
            for i in range(2):
                for j in range(4):
                    a=k+i*5+j;q=(a,a+5,a+6,a+1)
                    faces.append(q if k==0 else q[::-1])
        ring=[0,5,10,11,12,13,14,9,4,3,2,1]
        for a,b in zip(ring,ring[1:]+ring[:1]):faces.append((a,a+15,b+15,b))
        mesh=bpy.data.meshes.new("Pánevní distanční podložka");mesh.from_pydata(pts,[],faces);mesh.update()
        ob=bpy.data.objects.new("FIT X− | podložka rozbočovače "+str(tag),mesh)
        flange.users_collection[0].objects.link(ob);ob.parent=owner;ob.color=(.27,.53,.58,1)
        ob["Uložení"]="Tvar podle skenu. Návrhová rezerva pro podložení a přesné upevnění do výztuhy."
        visible(ob,scene.objects["FIT X+ | ovládání studie"],1)

def install(scene,ctrl,body):
    if bpy.data.collections.get(COL):
        raise ValueError("Druhá strana ve scéně již existuje")
    source_groups=[c for c in bpy.data.collections if c.name.startswith(("X+ |","Studie | tvarované"))]
    top=bpy.data.collections.new(COL);scene.collection.children.link(top)
    datum=bpy.data.objects.new("FIT X− | datum X 4 mm",None);top.objects.link(datum)
    datum.matrix_world=FRAME;datum.empty_display_size=.0001
    ctrl[SWITCH]=1
    ctrl.id_properties_ui(SWITCH).update(min=0,max=2,description="0 skrytá, 1 osazená protější noha, 2 původní sken")
    scan=bpy.data.collections[SCAN];scan.hide_viewport=False;scan.hide_render=False
    for o in scan.objects:visible(o,ctrl,2)
    for group in source_groups:
        col=bpy.data.collections.new("FIT X− | "+group.name.replace("X+ | ","").replace(" X+","").replace("Studie | ",""))
        top.children.link(col)
        for src in list(group.objects):
            cad=src.instance_type=="COLLECTION" and src.instance_collection is not None
            if src.type not in ("MESH","CURVE") and not cad and src.name not in MARKERS:continue
            local=None
            if cad:local=MIRROR
            if " | motorový náboj 6× M5" in src.name or " | výstup M5 " in src.name:local=TURN_HUB
            o=bpy.data.objects.new("FIT X− | "+src.name.replace(" X+","").replace("FIT ",""),src.data)
            col.objects.link(o);o[SOURCE]=src.name;o.parent=datum
            for modifier in src.modifiers:
                replica=o.modifiers.new(modifier.name,modifier.type)
                for prop in modifier.bl_rna.properties:
                    if prop.is_readonly or prop.type in ("POINTER","COLLECTION") or prop.identifier=="name":continue
                    setattr(replica,prop.identifier,getattr(modifier,prop.identifier))
            o.color=src.color;o.display_type=src.display_type;o.show_in_front=src.show_in_front
            if cad:
                o.instance_type="COLLECTION";o.instance_collection=src.instance_collection
                o["Osazení"]="Totožný STEP, vlastní otočení Rz(180°) ve stoji."
            if src.name in MARKERS:o.empty_display_type="ARROWS";o.empty_display_size=.025
            # Copy evaluated source world transforms, including servicing and motion.
            # The purchased motor and its phased hub undergo a proper rigid rotation.
            target=o
            if local:
                target=bpy.data.objects.new("FIT X− | orientace "+src.name,None);col.objects.link(target)
                target.empty_display_size=.0001;target.parent=datum;o.parent=target;o.matrix_basis=local
            constraint=target.constraints.new("COPY_TRANSFORMS");constraint.target=src
            constraint.target_space="WORLD";constraint.owner_space="LOCAL"
            visible(o,ctrl,1,src)
            if src.hide_get() and not src.hide_viewport:o.hide_set(True)
    rear_clearance(scene,{o[SOURCE]:o for o in top.all_objects if SOURCE in o})
    scene.name="Studie | oboustranné usazení"
    scene["Soustava X−"]="Rovina X=4 mm dle rozteče nohou figuríny. Režimy a servis jsou synchronní s X+."
    ctrl.update_tag();bpy.context.view_layer.update()


if __name__=="__main__":
    scene=bpy.context.scene
    install(scene,scene.objects["FIT X+ | ovládání studie"],scene.objects["Figurína | tělo 1700 mm"])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
