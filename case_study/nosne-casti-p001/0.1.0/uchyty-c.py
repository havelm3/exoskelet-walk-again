"""Eight removable C interfaces. All sketch coordinates are in local millimetres:
u toward the leg, v along the rail face, w vertical. The joint axis stack is w=0.
"""
import math
from pathlib import Path
import bpy
import bmesh
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

OUT=Path(__file__).resolve().parent
NOMINAL={"stehno":32., "holen":24.}
PITCH={"horní":86., "dolní":78., "podkolenní":72., "lýtková":67.}
MAT={"vidlice":("C • dělená objímka s vidlicí",(.09,.36,.38,1)),
     "celist":("C • vnější čelist",(.27,.53,.52,1)),
     "kazeta":("C • můstek se dvěma průvlaky",(.82,.43,.11,1)),
     "sroub":("C • šrouby",(.31,.36,.41,1))}


def objmesh(name,verts,faces):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    o=bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


def loft(rings):
    count=len(rings[0])
    faces=[tuple(range(count-1,-1,-1)),tuple(range((len(rings)-1)*count,len(rings)*count))]
    for j in range(len(rings)-1):
        for i in range(count):
            k=(i+1)%count
            faces.append((j*count+i,j*count+k,(j+1)*count+k,(j+1)*count+i))
    return objmesh("C skica",[p for ring in rings for p in ring],faces)


def prism(points,z0,z1):
    return loft([[(u,v,w) for u,v in points] for w in (z0,z1)])


def box(x0,x1,y0,y1,z0,z1):
    return prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1)


def rotate_axis(points,axis):
    if axis=="u":
        return [(w,v,-u) for u,v,w in points]
    return points


def revolved(uv,levels,axis="w",segments=48):
    rings=[]
    for w,r in levels:
        xy=[(uv[0]+r*math.cos(a),uv[1]+r*math.sin(a),w)
            for a in np.linspace(0,2*np.pi,segments,endpoint=False)]
        rings.append(rotate_axis(xy,axis))
    return loft(rings)


def apply_bool(main,tool,operation):
    modifier=main.modifiers.new("Konstrukční objem","BOOLEAN")
    modifier.operation=operation
    modifier.solver="EXACT"
    modifier.object=tool
    bpy.context.view_layer.objects.active=main
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    mesh=tool.data
    bpy.data.objects.remove(tool,do_unlink=True)
    if not mesh.users:
        bpy.data.meshes.remove(mesh)


def drill(o,uv,z0,z1,r,axis="w"):
    apply_bool(o,revolved(uv,[(z0,r),(z1,r)],axis),"DIFFERENCE")


def bezier(a,b,c,d):
    a,b,c,d=map(np.asarray,(a,b,c,d))
    return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d) for t in np.linspace(0,1,13)[1:]]


def yoke(d,h):
    # The internal saddle, both arms and both clevis tips are a single extrusion.
    half=[(.22,0),(.22,21.5)]
    half+=bezier(half[-1],(.22,23.2),(1.2,24.3),(3.1,24.3))
    half+=bezier(half[-1],(11,24.3),(d-12,h+7.8),(d,h+7.8))
    half += [(d+7.8*math.sin(a),h+7.8*math.cos(a)) for a in np.linspace(0,math.pi,25)[1:]]
    half+=bezier(half[-1],(d-6,h-7.8),(10.2,17.4),(10.2,6.2))
    half.append((10.2,0))
    outline=half+[(u,-v) for u,v in half[-2:0:-1]]
    fork=prism(outline,-8.,8.)
    apply_bool(fork,box(d-9.2,d+12.,-h-13,h+13,-4.18,4.18),"DIFFERENCE")
    for v in (-h,h):
        drill(fork,(d,v),4.08,9.,2.2)
        drill(fork,(d,v),-9.,-4.05,1.65)
    for v in (-19.5,19.5):
        drill(fork,(0,v),-1,8.35,1.65,"u")
    return fork


def rounded_xy(x0,x1,y0,y1,r):
    points=[]
    for cx,cy,a0 in ((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):
        for a in np.linspace(a0,a0+90,8):
            points.append((cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))))
    return points


def jaw():
    o=prism(rounded_xy(-10.,-.22,-24.3,24.3,2.),-8.,8.)
    for v in (-19.5,19.5):
        drill(o,(0,v),-11,1,2.2,"u")
    return o


def cavity(o,beam_world,faces,center,sign,min_half_v):
    # Loft a circumscribing skew rectangle of each measured C section. The rail
    # itself is never used as a many-thousand-triangle Boolean knife.
    tri=(beam_world.astype(float)-center)*[sign,1,1]
    tri=tri[faces]
    ends=np.roll(tri,-1,axis=1)
    rings=[]
    for w in (-10.37,-7.71,-5.43,-3.11,-.83,1.51,3.83,6.21,8.57,10.43):
        cross=(tri[:,:,2]<=w)!=(ends[:,:,2]<=w)
        a,b=tri[cross],ends[cross]
        points=a+(b-a)*((w-a[:,2])/(b[:,2]-a[:,2]))[:,None]
        ymin,ymax=points[:,1].min(),points[:,1].max()
        def mid_at(y):
            xx=points[np.abs(points[:,1]-y)<.003,0]
            return (xx.min()+xx.max())/2
        skew=(mid_at(ymax)-mid_at(ymin))/(ymax-ymin)
        intercept=points[:,0]-skew*points[:,1]
        left,right=intercept.min()-.16,intercept.max()+.16
        # The upper shin has a 1 mm total width step within the jaw height.
        # Allow its wider profile throughout the local seat; a sloped loft
        # across the sharp shoulder would intersect the rail above that step.
        v_mid=(ymin+ymax)/2
        half=max((ymax-ymin)/2,min_half_v)+.16
        ymin,ymax=v_mid-half,v_mid+half
        rings.append([(x+skew*y,y,w) for x,y in ((left,ymin),(right,ymin),(right,ymax),(left,ymax))])
    apply_bool(o,loft(rings),"DIFFERENCE")

def ribbon(d,h):
    # One curved web with radiused, symmetric upright cheeks for the two strap slots.
    stations=np.unique(np.r_[np.linspace(-h-17.5,h+17.5,113),-h,h])
    rings=[]
    for v in stations:
        s=np.clip((abs(v)-(h-12))/9,0,1)
        s=s*s*(3-2*s)
        cap=np.clip((abs(v)-h-14)/3.5,0,1)
        height=7+8*s-2.7*cap**2
        thick=3.5+.7*s
        x=d+14.7+3.7*(v/h)**2
        # Rectangular section with 0.8 mm bevels on the four lengthwise edges.
        r=.8
        ring=[(x-thick+r,v,-height),(x+thick-r,v,-height),(x+thick,v,-height+r),(x+thick,v,height-r),
              (x+thick-r,v,height),(x-thick+r,v,height),(x-thick,v,height-r),(x-thick,v,-height+r)]
        rings.append(ring)
    body=loft(rings)
    for sgn in (-1,1):
        v=sgn*h
        # Rounded terminal eye, a full-width 14 mm tongue reaching into the web.
        outline=[(d,v-7.),(d+18.7,v-7.),(d+19.2,v-6.5),(d+19.2,v+6.5),(d+18.7,v+7.),(d,v+7.)]
        outline += [(d-7*math.sin(a),v+7*math.cos(a)) for a in np.linspace(0,math.pi,33)[1:-1]]
        apply_bool(body,prism(outline,-3.95,3.95),"UNION")
        drill(body,(d,v),-5,5,2.2)
        # Through-slot axis is radial (u). A 20 x 4 mm strap slot with round ends
        # leaves at least 5 mm of solid web above/below it.
        shape=[]
        for z,lo in ((8.,0.),(-8.,math.pi)):
            for a in np.linspace(lo,lo+math.pi,25):
                shape.append((v+sgn*10.5+2*math.cos(a),z+2*math.sin(a)))
        slot=loft([[(x,y,z) for y,z in shape] for x in (d+9.,d+31.)])
        apply_bool(body,slot,"DIFFERENCE")
    return body


def screw(axis,uv,tip,head):
    # Local +w points toward the head; reverse the profile for the cross clamp bolts.
    if axis=="w":
        levels=[(tip,1.72),(tip+.34,2),(head,2),(head,3.5),(head+3.5,3.5),(head+4,3.1)]
        socket_min,socket_max=head+1.6,head+4.4
    else:
        levels=[(tip,1.72),(tip-.34,2),(head,2),(head,3.5),(head-3.5,3.5),(head-4,3.1)]
        socket_min,socket_max=head-4.4,head-1.6
    o=revolved(uv,levels,axis)
    tool=revolved(uv,[(socket_min,1.73),(socket_max,1.73)],axis,6)
    apply_bool(o,tool,"DIFFERENCE")
    return o


def visibility(o,ctrl,expression):
    for prop in ("hide_viewport","hide_render"):
        o.driver_remove(prop)
        drv=o.driver_add(prop).driver
        var=drv.variables.new()
        var.name="index"
        var.targets[0].id=ctrl
        var.targets[0].data_path='["Varianta"]'
        drv.expression=expression


def install(obj,role,old,side,station,coll,ctrl,position,sign):
    title={"kazeta":"symetrická kazeta s průvlaky","vidlice":"sedlová vidlice se dvěma rameny",
           "celist":"vnější čelist","predni_pripoj":"přední M4 kazety","zadni_pripoj":"zadní M4 kazety",
           "predni_sverny":"přední M4 objímky","zadni_sverny":"zadní M4 objímky"}
    obj.name="C "+side+" | "+station+" | "+title[role]
    obj.data.name=obj.name
    for collection in list(obj.users_collection):
        collection.objects.unlink(obj)
    coll.objects.link(obj)
    matname,color=MAT.get(role,MAT["sroub"])
    mat=bpy.data.materials.get(matname) or bpy.data.materials.new(matname)
    mat.diffuse_color=color
    obj.color=color
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    # Copy the physical rail parent without depending on its viewport visibility.
    world=Matrix.Translation(tuple(position/1000))
    local=Matrix.Diagonal((sign*.001,.001,.001,1))
    obj.data.transform(local)
    if sign<0:
        obj.data.flip_normals()
    obj.parent=old.parent
    obj.matrix_parent_inverse=Matrix.Identity(4)
    obj.matrix_basis=old.parent.matrix_world.inverted()@world
    obj["Úchyt C"]=True
    obj["Původní protikus"]=old.name
    obj["Stanice C"]=station
    obj["Strana C"]=side
    obj["Role C"]=role
    visibility(old,ctrl,"index == 2")
    visibility(obj,ctrl,"index != 2")


def mount_c(sc,ctrl,source_rows,records,geometry,section):
    coll=bpy.data.collections.new("C | osm tuhých úchytů")
    sc.collection.children.link(coll)
    all_rows=[]
    for source in source_rows:
        station,side=source["stanice"],source["strana"]
        sign=-1 if side=="X+" else 1
        beam=sc.objects["C | "+source["nosnik"]]
        # At construction time B/C meshes have display drivers. Bring the C
        # moving parent and all four rails into evaluation before reading vertices.
        ctrl["Varianta"]=2
        ctrl.update_tag()
        bpy.context.view_layer.update()
        seg=beam["Studie segment"]
        rec=next(r for r in records if r["varianta"]=="C" and r["segment"]==seg and r["strana"]==side)
        s=next(s for s in rec["stanice"] if s["nazev"]==station)
        z=s["merici_bod_mm"][2]
        vv,ff=geometry(beam)
        hull=section(vv[ff],z)
        center=hull.mean(0).astype(float)
        d,h=NOMINAL[seg],PITCH[station]/2
        parts={"vidlice":yoke(d,h),"celist":jaw(),"kazeta":ribbon(d,h)}
        for role in ("vidlice","celist"):
            cavity(parts[role],vv,ff,center,sign,13.60 if station=="podkolenní" else 0)
        for tag,direction in (("predni",-1),("zadni",1)):
            parts[tag+"_pripoj"]=screw("w",(d,direction*h),-7.70,8.03)
            parts[tag+"_sverny"]=screw("u",(0,direction*19.5),7.80,-10.03)
        before={"vidlice":source["vidlice"],"celist":source["celist"],"kazeta":source["soucastka"]}
        before.update({key+"_"+r:b["sroub"] for r,listname in (("pripoj","pripoje"),("sverny","sverne_srouby"))
                       for key,b in zip(("predni","zadni"),source[listname])})
        for role,o in parts.items():
            install(o,role,sc.objects[before[role]],side,station,coll,ctrl,center,sign)
        mid=center+[sign*d,0,0]
        all_rows.append(dict(stanice=station,strana=side,segment=seg,stred_objimky_mm=center.tolist(),
            stred_pripoju_mm=mid.tolist(),nominalni_vylozeni_os_mm=d,roztec_ok_mm=2*h,
            role={k:o.name for k,o in parts.items()},otvor_pro_pasek_mm=[20,4],
            vyska_vidlice_mm=16.,vyska_jazyka_mm=7.9,sirka_jazyka_mm=14.,
            svetlost_mezi_licnicemi_mm=8.36,sverne_M4_roztec_mm=39.))
        # Keep the old fixed-coordinate ray as a reference; the active study C
        # uses the actual centre between the two newly installed joint screws.
        s["puvodni_merici_bod_mm"]=s["merici_bod_mm"]
        s["puvodni_vzdalenost_mm"]=s["vzdalenost_mm"]
        s["merici_bod_mm"]=mid.round(4).tolist()
        s["vzdalenost_mm"]=d
        rail_tree=BVHTree.FromPolygons(vv.tolist(),ff.tolist(),all_triangles=True)
        edge=rail_tree.ray_cast(center,(sign,0,0),15)[0]
        assert edge is not None
        s["od_povrchu_po_stred_ok_mm"]=round(float(d-abs(edge.x-center[0])),4)
        rec["nominal_osova_vzdalenost_mm"]=d
        rec["rozpeti_stanic_mm"]=0.
        rec["smerodatna_odchylka_stanic_mm"]=0.
    ctrl["Varianta"]=2
    ctrl.update_tag()
    bpy.context.view_layer.update()
    return all_rows
