"""Statická prostorová reference 1 700 mm v neutrálním stoji. Rozměry v mm."""
from math import ceil,cos,exp,pi,sin,tau

import bpy
from mathutils import Vector


COLLECTION="Figurína 170 cm | neutrální stoj"
BODY="Figurína | tělo 1700 mm"
SOLE_Z=32.4
HEIGHT=1700.
SKIN=(.68,.37,.22,1.)
N=64


def interpolate(rows,step=7):
    """Monotone Hermite interpolation avoids swellings between design stations."""
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        prev,nxt=rows[max(0,i-1)],rows[min(len(rows)-1,i+2)]
        h=b[0]-a[0]
        def slope(left,centre,right,k):
            dl=(centre[k]-left[k])/(centre[0]-left[0]) if left!=centre else None
            dr=(right[k]-centre[k])/(right[0]-centre[0]) if right!=centre else None
            if dl is None:return dr
            if dr is None:return dl
            return 2*dl*dr/(dl+dr) if dl*dr>0 else 0
        count=max(1,ceil(h/step))
        for j in range(count):
            t=j/count;u=t*t*(3-2*t)
            yield (a[0]+h*t,*[a[k]*(1-u)+b[k]*u+h*(slope(prev,a,b,k)*t*(1-t)**2+
                    slope(a,b,nxt,k)*t*t*(t-1)) for k in range(1,len(a))])
    yield rows[-1]


def install():
    scene=bpy.context.scene
    collection=bpy.data.collections.new(COLLECTION)
    scene.collection.children.link(collection)
    verts=[];faces=[]
    def rings(seq):
        start=len(verts);rows=list(seq)
        for row in rows:verts.extend([tuple(c/1000 for c in pt) for pt in row])
        faces.append(tuple(start+j for j in reversed(range(N))))
        for k in range(len(rows)-1):
            a=start+N*k;b=a+N
            for j in range(N):
                n=(j+1)%N
                faces.append((a+j,a+n,b+n,b+j))
        faces.append(tuple(start+N*(len(rows)-1)+j for j in range(N)))
    angles=[i*tau/N for i in range(N)]
    def vertical(rows,sign=1,shape=None):
        def row(z,cx,cy,rx,ry):
            out=[]
            for a in angles:
                dx,dy=(shape(z,a) if shape else (0,0))
                out.append((sign*(cx+rx*cos(a)+dx),cy+ry*sin(a)+dy,z))
            return out
        cross=[row(*r) for r in interpolate(rows)]
        rings(cross if sign>0 else [r[::-1] for r in cross])
    def ellipsoid(c,rad):
        rows=[]
        for j in range(19):
            a=-pi/2+.001+(pi-.002)*j/18
            rows.append([(c[0]+rad[0]*cos(a)*cos(t),c[1]+rad[1]*cos(a)*sin(t),c[2]+rad[2]*sin(a)) for t in angles])
        rings(rows)
    def link(a,b,rx,ry):
        # Soft tapered ends on tubes of arbitrary direction, used for fingers.
        a,b=Vector(a),Vector(b);axis=(b-a).normalized()
        u=axis.cross(Vector((0,1,0))).normalized();v=axis.cross(u)
        rings([[a.lerp(b,t)+r*(rx*cos(th)*u+ry*sin(th)*v) for th in angles]
              for t,r in ((0,.12),(.05,.70),(.14,1),(.72,.86),(.91,.70),(1,.10))])
    # Unequal reference footbeds have different shapes. Use a common standing
    # level and centre the X+ heel on the neutral 250 × 98 carrier.
    foot=[(-162,116,7,5,6),(-157,120,23,11,4),(-143,123,36,17,2),
          (-120,124,39,22,.3),(-90,125,36,28,0),(-60,125,29,39,1),
          (-30,123,27,51,2),(-5,122,28,65,1),(20,123,29,70,0),
          (43,123,29,55,0),(59,124,24,36,.5),(68,124,9,13,4)]
    for sign in (-1,1):
        shift=0 if sign==1 else -8
        foot_sections=[]
        for y,cx,r,h,rise in interpolate(foot,4):
            ring=[]
            for a in angles:
                k=(1+sin(a))/2
                x=cx+shift+r*cos(a)
                arch=7*exp(-((y+45)/34)**2)*max(0,-cos(a))**2
                ring.append((sign*x,y,SOLE_Z+rise+arch*(1-k)+h*k**1.3))
            foot_sections.append(ring[::-1] if sign>0 else ring)
        rings(foot_sections)
        # Centreline passes the four cuff stations. Tibial crest faces −Y,
        # the gastrocnemius lies posterior and slightly medial.
        leg=[(65,121+shift,16,19,23),(79,122+shift,16,25,30),(93,121+shift,16,27,27),
             (115,118+shift,13,25,29),(153,113+shift,11,29,34),(210,105+shift,10,39,46),
             (260,99.5+shift,7.6,51,59),(309,101+shift,4,57,65),(355,102+shift,-2.5,50,59),
             (389,103+shift,-1,39,46),(422,105+shift,2,34,39),(448,106+shift,4,41,44),
             (469,107+shift,4,45,46),(487,108+shift,5,43,47),(512,109+shift,5,46,55),
             (551,109+shift,1,55,66),(585,106.3+shift,4.2,63,73),(650,101.2+shift,9.3,76,88),
             (715,96+shift,14.4,82,92),(755,94+shift,17,84,95),(795,93+shift,18,86,96),
             (828,86+shift,18,84,92),(854,78+shift,21,72,76),(875,75+shift,23,50,54)]
        def leg_contour(z,a):
            front=max(0,-sin(a));rear=max(0,sin(a));medial=max(0,-cos(a))
            patella=12*exp(-((z-472)/24)**2)*front**8
            crest=3.5*exp(-((z-344)/81)**2)*front**12
            calf=5*exp(-((z-314)/49)**2)*rear**3*medial
            quad=4*exp(-((z-610)/86)**2)*front**4
            return 0,-patella-crest-quad+calf
        vertical(leg,sign,leg_contour)
    # Single continuous torso, with gluteal division, waist, ribcage,
    # deltoids and a neck that actually enters the head.
    torso=[(776,0,21,24,35),(792,0,23,79,61),(820,0,27,142,84),
           (850,0,28,169,94),(885,0,29,178,98),(928,0,26,171,94),
           (980,0,22,148,88),(1040,0,19,137,88),(1100,0,22,143,92),
           (1180,0,22,155,100),(1260,0,23,172,102),(1330,0,25,181,99),
           (1385,0,26,187,86),(1411,0,25,186,69),(1430,0,24,151,56),
           (1450,0,24,91,48),(1473,0,21,58,43),(1515,0,17,46,42),
           (1545,0,13,45,45)]
    def core(z,a):
        rear=max(0,sin(a));front=max(0,-sin(a))
        split=14*exp(-((z-854)/49)**2)*rear**30
        pec=7*exp(-((z-1307)/45)**2)*front**2*abs(cos(a))
        return 0,-split-pec
    vertical(torso,shape=core)
    head=[(1511,0,-13,23,38),(1520,0,-13,40,54),(1538,0,-7,54,67),
          (1565,0,-3,64,78),(1606,0,0,73,87),(1649,0,5,77,91),
          (1684,0,10,72,84),(1712,0,12,53,64),(1727,0,13,27,33),(1732.4,0,13,1.2,2)]
    vertical(head)
    # Shallow, neutral facial planes. The mannequin is intended to show fit.
    ellipsoid((0,-81,1605),(12,17,22))
    ellipsoid((0,-90,1590),(15,12,8))
    for sign in (-1,1):
        ellipsoid((sign*72,3,1604),(10,16,26))
        arm=[(857,250,-18,11,12),(900,254,-13,18,21),(943,253,-9,21,25),
             (997,247,0,29,33),(1050,239,10,35,39),(1095,230,18,34,37),
             (1128,227,22,30,31),(1170,223,23,34,36),(1250,216,23,39,42),
             (1320,208,24,41,43),(1382,195,26,47,47),(1408,184,26,35,40),(1422,178,26,18,23)]
        arm=[(z,x,y-64*max(0,min(1,(1370-z)/430)),rx,ry) for z,x,y,rx,ry in arm]
        vertical(arm,sign)
        ellipsoid((sign*254,-79,884),(19,31,47))
        for k,(y,length) in enumerate(((-34,55),(-22,64),(-10,60),(2,46))):
            link((sign*(256+k*.5),y-64,866),(sign*(253+k),y-70,866-length),7.2,6)
        link((sign*245,-96,905),(sign*237,-118,862),10,9)
    mesh=bpy.data.meshes.new("Figurína | souvislý povrch")
    mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(BODY,mesh);collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT");obj.select_set(True);bpy.context.view_layer.objects.active=obj
    # A volumetric union removes intersections between hips, limbs and hands.
    mesh.remesh_voxel_size=.003
    bpy.ops.object.voxel_remesh()
    smooth=obj.modifiers.new("Zjemnění povrchu","SMOOTH");smooth.factor=.65;smooth.iterations=9
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    lo=min(v.co.z for v in obj.data.vertices);hi=max(v.co.z for v in obj.data.vertices)
    for v in obj.data.vertices:v.co.z=SOLE_Z/1000+(v.co.z-lo)*HEIGHT/1000/(hi-lo)
    for f in obj.data.polygons:f.use_smooth=True
    mat=bpy.data.materials.new("Figurína | teplá hlína");mat.diffuse_color=SKIN
    obj.data.materials.append(mat);obj.color=SKIN
    obj["Tělesná výška [mm]"]=HEIGHT
    obj["Střed kolene X+ [mm]"]=(107.,4.,469.)
    obj["Střed kolene X− [mm]"]=(-99.,4.,469.)
    obj["Poloha"]="Neutrální stoj; statická orientační figurína bez vazby na ovladače."
    obj.select_set(False);bpy.context.view_layer.objects.active=None
    # The full body is visible upon opening; original mechanical controls
    # remain unchanged and the entire mannequin can be hidden in one step.
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view=area.spaces.active.region_3d
                view.view_location=(0,0,.865);view.view_distance=2.65
    return obj
