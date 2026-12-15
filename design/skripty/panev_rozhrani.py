"""Místní odvozený pánevní plášť, dvoudílný nosný oblouk a silové vedení."""
from math import cos,sin,pi,radians
from pathlib import Path
from runpy import run_path
import bpy
import numpy as np
from mathutils import Matrix,Vector

DIR=Path(__file__).resolve().parent.parent
common=run_path(str(DIR/"skripty/kotnik_stavitelny.py"));Parts=common["Parts"];cut=common["cut"]
sensor=run_path(str(DIR/"skripty/senzory_vlozka.py"))
iko=run_path(str(DIR/"skripty/integrace_iko.py"))
radial=iko["radial"];sector=iko["sector"]
METAL=(.53,.61,.64,1);HEAD=(.25,.31,.34,1);COVER=(.19,.38,.43,1);CASE=(.11,.22,.28,1)
ORANGE=(.93,.36,.10,1);BLACK=(.08,.09,.11,1);PCB=(.13,.45,.28,1)
SWITCH="Pánev před úpravou"
SRC="Původ X+"
SOLID="FIT pánev | plášť s místními výřezy"
CARRIER="A | napojení na tuhou pánevní výztuhu"
SIDES=((1,"X+"),(-1,"X−"))


def drive_visibility(o,ctrl,before,left=False):
    for key in ("hide_viewport","hide_render"):
        d=o.driver_add(key).driver
        for name,path in (("pred",SWITCH),*([("leva","Levá strana X−")] if left else [])):
            v=d.variables.new();v.name=name;v.targets[0].id=ctrl;v.targets[0].data_path='["'+path+'"]'
        d.expression=("not pred" if before else "pred")+(" or leva!=1" if left else "")


def convex(points):
    import bmesh
    bm=bmesh.new();vs=[bm.verts.new(p) for p in points]
    bmesh.ops.convex_hull(bm,input=vs);bm.normal_update()
    planes=[]
    for f in bm.faces:
        n=np.array(f.normal,dtype=float);h=n@np.array(f.verts[0].co)
        if all(np.linalg.norm(n-n0)>1e-5 or abs(h-h0)>.02 for n0,h0 in planes):planes.append((n,h))
    bm.free()
    return np.min(points,axis=0),np.max(points,axis=0),planes


def box_points(x,y,z):
    return [(i,j,k) for i in x for j in y for k in z]


def clip_scan(scene,collection,ctrl,cutters):
    """Clip each potentially intersected face against convex CAD windows.
    An open scanned triangle soup does not need to be interpreted as a solid.
    """
    src=scene.objects["Pánev"];m=np.array(src.matrix_world)
    mesh=src.data;mesh.calc_loop_triangles()
    vs=np.array([v.co[:] for v in mesh.vertices])@m[:3,:3].T*1000+m[:3,3]*1000
    idx=np.array([t.vertices[:] for t in mesh.loop_triangles]);tri=vs[idx];lo=tri.min(axis=1);hi=tri.max(axis=1)
    relevant={};affected=np.zeros(len(tri),bool)
    for k,(b0,b1,_) in enumerate(cutters):
        cand=np.where(((hi>=b0)&(lo<=b1)).all(axis=1))[0];affected[cand]=True
        for i in cand:relevant.setdefault(i,[]).append(k)
    faces=idx[~affected].tolist();vertices=vs.tolist()
    def clip(poly,planes):
        out=[]
        for n,h in planes:
            ds=poly@n-h
            if ds.max()<=1e-5:continue
            if ds.min()>=-1e-5:return out+[poly]
            pos=[];neg=[]
            for i,a in enumerate(poly):
                b=poly[(i+1)%len(poly)];da,db=ds[i],ds[(i+1)%len(poly)]
                if da>=0:pos.append(a)
                if da<=0:neg.append(a)
                if da*db<0:
                    p=a+(b-a)*da/(da-db);pos.append(p);neg.append(p)
            if len(pos)>2:out.append(np.array(pos))
            if len(neg)<3:return out
            poly=np.array(neg)
        return out
    for i,ids in relevant.items():
        polys=[tri[i]]
        for k in ids:
            polys=[piece for q in polys for piece in clip(q,cutters[k][2])]
            if not polys:break
        for q in polys:
            j=len(vertices);vertices.extend(q);faces.append(tuple(range(j,j+len(q))))
    # Reuse identical split points, drop disconnected vertices and tiny slivers.
    index={};verts=[];polys=[]
    for f in faces:
        face=[]
        for j in f:
            p=vertices[j];key=tuple(round(float(a),4) for a in p)
            if key not in index:index[key]=len(verts);verts.append(tuple(float(a)/1000 for a in p))
            ix=index[key]
            if ix not in face:face.append(ix)
        if len(face)>2:polys.append(face)
    data=bpy.data.meshes.new("Lokálně oříznutá síť povrchového skenu");data.from_pydata(verts,[],polys);data.update()
    out=bpy.data.objects.new(SOLID,data);collection.objects.link(out);out.color=src.color;out.parent=src.parent
    for poly in data.polygons:poly.use_smooth=True
    drive_visibility(src,ctrl,True);drive_visibility(out,ctrl,False)
    return out


def casing_windows():
    cutters=[]
    for side,tag in SIDES:
        flip=lambda x:x if side==1 else 8-x
        def vertices(points):return [(flip(x),y,z) for x,y,z in points]
        # Circular relief clears the bearing OD and stationary load disc.
        cutters.append(convex(vertices([(x,32+68*cos(i*pi/32),824+68*sin(i*pi/32))
                                        for x in (216,315) for i in range(64)])))
        for bounds in ([(220,267,11,53,872),(218,251,11,53,924)],
                       [(215,250,10,54,912),(215,250,10,54,940),(178,245,80,138,975)],
                       [(217,246,11,53,910),(216,246,14,65,963),(183,234,100,145,994),(145,198,150,194,996)]):
            cutters.append(convex(vertices([v for x0,x1,y0,y1,z in bounds for v in box_points((x0,x1),(y0,y1),(z,z+.01))])))
        if side==1:cutters.append(convex(box_points((151,209),(122,170),(897,949))))
    return cutters


def chassis(scene,col,ctrl):
    root=scene.objects["FIT X+ | posun rámu vůči stojné noze"];p=Parts(col,None)
    carriers={1:scene.objects[CARRIER],-1:next(o for o in scene.objects if o.get(SRC)==CARRIER)}
    # Both hands use the same source mesh. A non-destructive modifier drills the
    # right carrier in local space, with a second instance on its reflected mate.
    toolcol=bpy.data.collections.new("FIT pánev | nástroje vrtání");scene.collection.children.link(toolcol)
    tools=Parts(toolcol,None)
    for y in (25,39):
        for z in (923,933):
            tool=tools.axial("FIT otvor | M4", (218,236),y,z,4.5,HEAD,36)
            tool.hide_set(True);tool.hide_render=True
            for sign,o in carriers.items():
                target=tool if sign==1 else tool.copy()
                if sign==-1:
                    target.data=tool.data;toolcol.objects.link(target);target.matrix_world=Matrix.Translation((.008,0,0))@Matrix.Diagonal((-1,1,1,1));target.hide_set(True)
                target.parent=root
                mod=o.modifiers.new("FIT průchozí otvor do pánevního nosiče","BOOLEAN")
                mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=target
    result=[]
    for sign,label in SIDES:
        def xx(x):return x if sign==1 else 8-x
        def record(o):o["Strana"]=label;result.append(o);return o
        def newbox(n,x,y,z):return record(p.box("FIT "+label+" | "+n,sorted(map(xx,x)),y,z,METAL))
        def bore(o,x,y,z,d):
            cut(o,p.axial("Nástroj",sorted(map(xx,x)),y,z,d,HEAD,36))
        # Seat flush on the external face X=229 through the drilling stations.
        sections=[(232,32,916,3,14),(232,32,936,3,14),(241,43,952,4,13),
                  (229,70,969,4.5,12),(204,107,981,5.5,12),(177,151,985,7,10)]
        sections.extend(((156,175,986,7,9),(130,188,986,8,7),(90,191,986,8,6),(4.1,191,986,8,6)))
        centers=[Vector(sec[:3]) for sec in sections];rings=[]
        for i,(_,_,_,hu,hv) in enumerate(sections):
            t=Vector((0,0,1)) if i<2 else (centers[min(i+1,len(centers)-1)]-centers[i-1]).normalized()
            u=Vector((t.z,0,-t.x)).normalized();v=t.cross(u).normalized()
            ring=[centers[i]+u*su*hu+v*sv*hv for su,sv in ((-1,-1),(1,-1),(1,1),(-1,1))]
            rings.append([(xx(pt.x),pt.y,pt.z) for pt in ring])
        rail=record(p.loft("FIT "+label+" | polovina pánevní výztuhy",rings,METAL))
        for y in (25,39):
            for z in (923,933):
                bore(rail,(220,244),y,z,4.5)
                bolt=record(p.axial("FIT "+label+" | M4 dřík "+str(y)+"-"+str(z),sorted(map(xx,(219.5,235))),y,z,3.8,HEAD,24))
                head=record(p.axial("FIT "+label+" | M4 hlava "+str(y)+"-"+str(z),sorted(map(xx,(235,239))),y,z,7,HEAD,36))
                cut(head,p.axial("Nástroj | imbus AF3",sorted(map(xx,(236.4,240))),y,z,3.4642,HEAD,6))
        nut=newbox("závitová příložka",(219.5,223),(18,46),(918,938))
        for y in (25,39):
            for z in (923,933):bore(nut,(216,226),y,z,4.0)
    # Back splice is accessible behind the pelvis; Y-axis fasteners.
    splice=p.box("FIT pánev | zadní spojovací příložka",(-36,44),(197,202),(977,995),METAL);result.append(splice)
    def yrod(name,x,yr,z,d,color,sides=40):
        rings=[[(x+d/2*cos(i*2*pi/sides),y,z+d/2*sin(i*2*pi/sides)) for i in range(sides)] for y in yr]
        return p.loft(name,rings,color)
    for x in (-22,-10,18,30):
        rail=next(o for o in result if "polovina" in o.name and o["Strana"]==("X+" if x>4 else "X−"))
        for q in (rail,splice):cut(q,yrod("Nástroj",x,(183,204),986,5.5,HEAD))
        for n,yr,dia in (("dřík",(184,202),4.8),("hlava",(202,207),8.5),("matice",(181,185),9.238)):
            o=yrod("FIT pánev | spoj M5 "+n+" "+str(x),x,yr,986,dia,HEAD,6 if n=="matice" else 40);result.append(o)
            if n=="matice":cut(o,yrod("Nástroj",x,(180,186),986,5,HEAD))
            if n=="hlava":cut(o,yrod("Nástroj",x,(204,208),986,4.619,HEAD,6))
    rails=[o for o in result if "polovina pánevní" in o.name]
    rails[1].data=rails[0].data.copy()
    rails[1].data.transform(Matrix.Translation((.008,0,0))@Matrix.Diagonal((-1,1,1,1)))
    rails[1].data.flip_normals()
    for o in result:
        o.parent=root
        drive_visibility(o,ctrl,False,o.get("Strana")=="X−")
    return result

def make_space(scene):
    """Shift the sensor race axially only at each motor, preserving its drivers."""
    old=list(scene.objects);cache={}
    for o in old:
        src=scene.objects.get(o.get(SRC,"")) or o;n=src.name
        sector_part=" IKO | " in n and any(w in n for w in ("mezikruží kabelu","stěna kabelu","lem ","prachová clona","víko kabelu"))
        if not (sector_part or n.startswith(("Signál 03","Signál 04","Signál 05","Signál 06","Signál 07","Kanál 03","Kanál 05","Kanál 07"))):continue
        if o.type not in ("CURVE","MESH"):continue
        origin=src.matrix_world.translation*1000
        key=(round(origin.x,2),round(origin.z,2))
        if key not in cache:
            g=bpy.data.node_groups.new("FIT | prostor pro lokální měnič "+str(key),"GeometryNodeTree")
            for io in ("INPUT","OUTPUT"):g.interface.new_socket(name="Geometry",in_out=io,socket_type="NodeSocketGeometry")
            nd=g.nodes;link=g.links.new;entry=nd.new("NodeGroupInput");out=nd.new("NodeGroupOutput")
            pos=nd.new("GeometryNodeInputPosition");sep=nd.new("ShaderNodeSeparateXYZ");link(pos.outputs[0],sep.inputs[0])
            def op(kind,a,b):
                node=nd.new("ShaderNodeMath");node.operation=kind
                for j,v in enumerate((a,b)):
                    if isinstance(v,(float,int)):node.inputs[j].default_value=v
                    else:link(v,node.inputs[j])
                return node.outputs[0]
            x=op("ADD",sep.outputs[0],origin.x/1000);z=op("ADD",sep.outputs[2],origin.z/1000)
            amounts=[]
            for hx,hz in ((.217,.824),(.185,.469)):
                # Both through-ducts and variable-radius joint loops share
                # this field. Posts anchored at +39 grow towards the movable cassette.
                reach=op("MINIMUM",op("MAXIMUM",op("MULTIPLY",op("SUBTRACT",x,hx+.059),1/.023),0),1)
                dz=op("ABSOLUTE",op("SUBTRACT",z,hz),0)
                region=op("LESS_THAN",dz,.112)
                amounts.append(op("MULTIPLY",reach,region))
            dx=op("MULTIPLY",op("MAXIMUM",*amounts),.022)
            v=nd.new("ShaderNodeCombineXYZ");link(dx,v.inputs[0])
            move=nd.new("GeometryNodeSetPosition");link(entry.outputs[0],move.inputs["Geometry"]);link(v.outputs[0],move.inputs["Offset"]);link(move.outputs[0],out.inputs[0])
            cache[key]=g
        o.modifiers.new("FIT | místo pro výkonovou desku","NODES").node_group=cache[key]


def power(scene,col,ctrl):
    root=scene.objects["FIT X+ | posun rámu vůči stojné noze"]
    left={o[SRC]:o for o in scene.objects if SRC in o}
    inspect="Silové vedení bez vík";ctrl[inspect]=False
    ctrl.id_properties_ui(inspect).update(description="Odkrýt přední víka silové trasy a kabelové smyčky")
    result=[]
    for sign,label in SIDES:
        flip=lambda x:x if sign==1 else 8-x
        h=Vector((217,32,824));k=Vector((185,4,469))
        fixed=scene.objects["Kyčel IKO | pevná osa"];thigh=scene.objects["Kyčel IKO | pohyb"]
        def own(o,owner=root,cover=False):
            # All geometric definitions below are in standing world coordinates.
            # The right-hand motion is Y/Z only and applies to either side.
            scene.view_layers[0].update()
            ik=owner.matrix_world.inverted()
            o.parent=owner;o.matrix_parent_inverse=ik
            drive_visibility(o,ctrl,False,sign<0)
            if cover:
                for fc in o.animation_data.drivers:
                    dr=fc.driver;v=dr.variables.new();v.name="ot";v.targets[0].id=ctrl;v.targets[0].data_path='["'+inspect+'"]';dr.expression+=" or ot"
            o["Silová trasa"]=label;result.append(o);return o
        p=Parts(col,None);tag="FIT "+label+" | "
        def xyz(v):return Vector((flip(v[0]),v[1],v[2]))
        def wire(n,path,r,owner=root,color=ORANGE):
            o=sensor["cable"](p,tag+n,[xyz(v) for v in path],r,color);return own(o,owner)
        def race(n,path,owner=root):
            q=[];sensor["race"](p,tag+n,[xyz(v) for v in path],q,3.8,5.2)
            for i,o in enumerate(q):own(o,owner,i==1)
        def lines(n,path,owner=root,exact=False):
            smooth=[Vector(v) for v in path] if exact else sensor["rounded"](path,15)
            endcase="kyčel přívod"==n or "stehenní" in n
            trim_start=7 if "stehenní" in n else 0
            trim_end=7 if "pevný" in n else 0
            shell=smooth[trim_start:len(smooth)-trim_end]
            if endcase:
                # The gland carries the exposed jacket across the last 8 mm.
                shell=shell[:];shell[-1]=shell[-1]+Vector((0,8,0))
            race(n+" lišta",shell,owner)
            wire(n+" DC pár",smooth,2.7,owner,ORANGE)
        def box(n,x,y,z,color=CASE,owner=root):
            o=p.box(tag+n,sorted(map(flip,x)),y,z,color);return own(o,owner)
        # Rear DC feed/disconnect volume on the load-bearing bridge.
        dc=box("DC servisní odpojovač", (68,112),(198,225),(970,1004),CASE)
        cut(dc,p.box("Nástroj",sorted(map(flip,(70,110))),(200,223),(972,1006),CASE))
        for yy,zz in ((206,979),(216,995)):
            cut(dc,p.axial("Průchod DC",sorted(map(flip,(108,115))),yy,zz,12,HEAD))
            plug=box("odpojitelný kontaktní blok "+str(zz),(101,108),(yy-4,yy+4),(zz-4,zz+4),HEAD)
        cut(dc,p.axial("Vstup jištěné DC větve",sorted(map(flip,(65,72))),211,987,12,HEAD))
        inside=box("vstup jištěné DC větve",(68,77),(206,216),(982,992),HEAD)
        lid=p.box(tag+"DC rozvod odnímatelné víko",sorted(map(flip,(68,112))),(198,225),(1004,1006),COVER);own(lid,root,True)
        box("DC přípojná patka", (78,102),(197,199),(979,993),METAL)
        for jj,(c,owner) in enumerate(((h,root),(k,thigh))):
            joint="kyčel" if jj==0 else "koleno"
            x,y,z=c
            # Manufacturer CAD bounding envelope incl. components, with a
            # centre sensor/magnet keep-out distinct from the DC and phases.
            bx=box(joint+" AK80 obálka elektroniky",(x+83.5,x+96.19),(y-38.16,y+38.16),(z-40,z+45.33),PCB,owner)
            bx["Podklad"]="Obálka STL CubeMars 76,32 × 85,33 × 12,69 mm; orientace návrhová."
            # Approximated encoder chip on the underside and a coaxial magnet.
            box(joint+" orientační čip",(x+81,x+83.5),(y-1.6,y+1.6),(z-1.6,z+1.6),HEAD,owner)
            mag=p.axial(tag+joint+" magnet pro fit",sorted(map(flip,(x+78.15,x+80))),y,z,2.4,HEAD);own(mag,owner)
            case=p.box(tag+joint+" měnič | vana",sorted(map(flip,(x+82,x+99))),(y-44,y+44),(z-46,z+50),CASE)
            cut(case,p.box("Nástroj",sorted(map(flip,(x+80,x+100))),(y-41,y+41),(z-43,z+47),CASE))
            # Posterior entry for the DC pair; independent axial entry for UVW.
            cut(case,p.box("Nástroj",sorted(map(flip,(x+84,x+95))),(y+39,y+46),(z+13,z+27),CASE))
            def notch(obj):
                cut(obj,p.axial("Nástroj | úleva senzoru",sorted(map(flip,(x+80,x+102))),y+30,z+52.8,17,HEAD,64))
            # Protected lower recess for separately terminated motor phases.
            phasebox=p.box("Nástroj | kapsa fází",sorted(map(flip,(x+81.7,x+94.5))),(y-15,y+15),(z-51,z-43.5),CASE)
            common["boolean"](case,phasebox,"UNION")
            cut(case,p.box("Nástroj | dutina fází",sorted(map(flip,(x+83,x+93))),(y-13,y+13),(z-49.5,z-40.5),CASE))
            for dy in (-8,0,8):
                cut(case,p.axial("Nástroj | vývod fáze",sorted(map(flip,(x+80,x+85))),y+dy,z-47.4,3.8,HEAD,36))
            notch(case)
            for az in (63,136):
                vy=73*sin(radians(az));vz=-73*cos(radians(az))
                y0=min(vy,43.2);z0=max(-44.,min(48.,vz))
                rings=[]
                for f in (0,1):
                    yy=y+y0+(vy-y0)*f;zz=z+z0+(vz-z0)*f
                    rings.append([xyz((x+xx,yy,zz+dz)) for xx,dz in ((96.8,-2),(98.8,-2),(98.8,2),(96.8,2))])
                rib=p.loft("Nástroj | přípojná žebra",rings,METAL)
                common["boolean"](case,rib,"UNION")
            own(case,owner)
            lid=p.box(tag+joint+" měnič | víko",sorted(map(flip,(x+99,x+100.5))),(y-44,y+44),(z-46,z+50),COVER);notch(lid);own(lid,owner,True)
            # Short three-phase motor termination stays with its own stator.
            # Port locations are provisionally allocated; the vendor drawing
            # does not resolve the harness shape on the mounted motor.
            for j,cable_color in enumerate(((.86,.43,.13,1),(.72,.60,.24,1),(.55,.28,.18,1))):
                yy=y-8+j*8
                wire(joint+" fáze "+"UVW"[j],sensor["rounded"]([(x+81.55,yy,z-47.4),(x+86,yy,z-47.4),(x+90,yy,z-45),(x+90,yy,z-40.05)],2.8),1.05,owner,cable_color)
            # The real strain-relief gland has a through-bore; the conductor
            # diameter and clamping insert are provisional package allowances.
            anchor=xyz((x+89.5,y+46,z+20));g=sensor["grommet"](p,tag+joint+" průchodka DC",anchor,Vector((0,1,0)),3.45,6.4);own(g,owner)
            clamp=sensor["grommet"](p,tag+joint+" odlehčovací elastomer DC",anchor,Vector((0,1,0)),2.7,3.45)
            own(clamp,owner)
        # Common guide up to fixed hip regulator.
        lines("kyčel přívod",[(107.9,206,979),(131,206,979),(181,206,984),(230,194,987),(271,164,960),
                              (293,137,923),(306.5,118,886),(306.5,103,857),(306.5,90,844),(306.5,74,844)])
        # A separate second DC branch descends across the hip to the knee driver.
        # Its stator is fixed to the thigh, so there is no moving power lead across the knee.
        # Rolling U on an independent outer plane. Coordinates of its endpoints
        # are tangent to the circular tracks for all sampled angular positions.
        X=124.;rin,rout=42.,82.;feed,turn,end=map(radians,(18.,123.,82.))
        def rc(r,a):return h+radial(X,r,a)
        pf=Parts(col,None)
        for name,xx0,xx1,r0,r1 in (("zadní deska",119,120,33,90),("vnitřní lem",120,128,33,34.5),
                                     ("vnější lem",120,128,88.5,90),("servisní víko",128,129.5,33,90)):
            o=sector(pf,tag+"silová smyčka "+name,xx0,xx1,r0,r1,-46,155,CASE if "víko" not in name else COVER)
            if "víko" in name:
                for r0,r1,a0,a1 in ((35,52,-73,21),(74,90,61,83)):
                    cut(o,sector(pf,"Otvor pro pevný či pohyblivý vývod",127,131,r0,r1,a0,a1,HEAD))
            o.data.transform(Matrix.Translation(h/1000));o.data.transform(Matrix.Identity(4) if sign>0 else Matrix.Translation((.008,0,0))@Matrix.Diagonal((-1,1,1,1)))
            if sign<0:o.data.flip_normals()
            own(o,root,"víko" in name)
        specs=[];ratio=rin/(rin+rout)
        for i in range(41):
            f=i/40;specs.append((feed*(1-f)+turn*f,(1-f)+ratio*f,rin,0))
        for i in range(1,33):
            u=pi*i/32;specs.append((turn,ratio,(rin+rout)/2-20*cos(u),20*sin(u)))
        for i in range(1,33):
            f=i/32;specs.append((turn*(1-f)+end*f,ratio*(1-f),rout,0))
        # Exit/entry ducts approach the cassette in the axial direction.
        # Feed-throughs in the rear plate are cut after creating the guides.
        plans=[h+radial(X,r,a)+Vector((0,t*cos(a),t*sin(a))) for a,kf,r,t in specs]
        o=wire("kompenzační smyčka DC pár",plans,2.7,root,ORANGE)
        for pt,(a,kf,r,t) in zip(o.data.splines[0].points,specs):
            angle=f"({a:.10f}-{kf*pi/180:.10f}*q)"
            for axis,exp in ((1,f".032+{r/1000}*sin({angle})+{t/1000}*cos({angle})"),(2,f".824-{r/1000}*cos({angle})+{t/1000}*sin({angle})")):
                iko["driver"](pt.driver_add("co",axis),fixed,'["Úhel"]',exp)
        def elbow(r,a):
            q=rc(r,a);t=Vector((0,cos(a),sin(a)))
            return [q-18*t*sin(i*pi/32)+Vector((18*(1-cos(i*pi/32)),0,0)) for i in range(17)]
        ef=elbow(rout,end);em=elbow(rin,feed)
        fixed_path=[(107.9,216,995),(135,216,995),(180,225,1002),(228,210,999),(272,187,980),(305,164,948),
                    (331,148,912),(359,137,862),(381,124,824),(384,ef[-1].y,ef[-1].z),(370,ef[-1].y,ef[-1].z),ef[-1]]
        moving_path=[em[-1],(372,em[-1].y,em[-1].z),(378,em[-1].y,755),(358,55,713),(309,47,670),
                     (288,54,620),(277,68,565),(274.5,78,524),(274.5,74,504),(274.5,62,489),(274.5,46,489)]
        lines("koleno pevný přívod",[*sensor["rounded"](fixed_path,15),*reversed(ef[:-1])],root,True)
        lines("koleno stehenní přívod",[*em[:-1],*sensor["rounded"](moving_path,15)],thigh,True)
        # Removable travelling guard covers the slot in front of the hip
        # cartridge. Both the stationary and moving elbows enter via a notch.
        guard=sector(pf,tag+"silová smyčka pohyblivá clona",130.3,131.6,34,54,-87,95,COVER)
        cut(guard,sector(pf,"Výřez clony",129,133,35,53,-12,14,HEAD))
        guard.data.transform(Matrix.Translation(h/1000))
        if sign<0:guard.data.transform(Matrix.Translation((.008,0,0))@Matrix.Diagonal((-1,1,1,1)));guard.data.flip_normals()
        own(guard,thigh,True)
        for joint,c,owner in (("kyčel",h,root),("koleno",k,thigh)):
            for a in (63,136):
                # Stepped struts go above the motor OD and outside the sensor
                # race. The hip struts also seat the separate power cassette.
                xa=119 if joint=="kyčel" else 99
                stations=[(39,60),(43,60),(56,73),(xa,73)]
                rings=[]
                for x,r in stations:
                    v=c+radial(x,r,radians(a))
                    rings.append([xyz(v+Vector((0,2.5*cos(j*pi/16),2.5*sin(j*pi/16)))) for j in range(32)])
                own(p.loft(tag+joint+" pevný sloupek "+str(a),rings,METAL),owner)
    return result


def install(scene,ctrl,body):
    c=bpy.data.collections.new("Studie | nosná pánev a napájení");scene.collection.children.link(c)
    ctrl[SWITCH]=False;ctrl.id_properties_ui(SWITCH).update(description="Přepnout původní povrchový sken pro srovnání")
    clip_scan(scene,c,ctrl,casing_windows())
    chassis(scene,c,ctrl);make_space(scene);power(scene,c,ctrl)
    for o in scene.objects:
        for mod in o.modifiers:
            if not mod.name.startswith(("FIT | místo","FIT průchozí")):continue
            for key in ("show_viewport","show_render"):
                d=mod.driver_add(key).driver;v=d.variables.new();v.name="pred";v.targets[0].id=ctrl
                v.targets[0].data_path='["'+SWITCH+'"]';d.expression="not pred"
    ctrl.update_tag();bpy.context.view_layer.update()


if __name__=="__main__":
    s=bpy.context.scene
    install(s,s.objects["FIT X+ | ovládání studie"],s.objects["Figurína | tělo 1700 mm"])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
