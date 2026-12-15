"""Dvě samostatně rozepínatelné tvarované manžety X+. Konstrukční míry v mm."""
from math import cos,sin,radians,tan,pi

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SELECTION="Tvarované manžety"
FOAM="Tloušťka výstelky Δ mm"
TAGS=("Stehenní upínka","Dolní stehenní upínka")
STATIONS=((101.5,14.4,177.8,715.,196.49,19.01775,25.01775,(707,723)),
          (106.3,4.2,169.,585.,186.98,-3.81428,1.18572,(585,593.8)))
LABELS=("horní","dolní")
GAP=2.8
PAD=4.
ANGLES=(14,0)
ORIGINAL_COVER="Plášť X+ | vnitřní díl s okny"
FITTED_COVER="FIT kryt | vnitřní díl s vůlí u dolní konzoly"
LINER=(.22,.65,.63,1)
WEB=(.16,.33,.41,1)
METAL=(.50,.65,.68,1)
OUTER=(.26,.43,.48,1)
FIX=(.78,.65,.44,1)

def mesh(name,verts,faces,col,color):
    data=bpy.data.meshes.new(name)
    data.from_pydata([v/1000 for v in verts],[],faces);data.update()
    bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free()
    obj=bpy.data.objects.new(name,data);col.objects.link(obj);obj.color=color
    return obj

def bridge(name,rings,col,color):
    n=len(rings[0]);faces=[]
    for i in range(len(rings)-1):
        for j in range(n):
            p=i*n+j;q=i*n+(j+1)%n;faces.append((p,q,q+n,p+n))
    faces.extend((tuple(reversed(range(n))),tuple((len(rings)-1)*n+i for i in range(n))))
    return mesh(name,[v for r in rings for v in r],faces,col,color)

def boolean(obj,tool,op):
    mod=obj.modifiers.new(op,"BOOLEAN");mod.operation=op;mod.solver="EXACT";mod.object=tool
    bpy.context.view_layer.objects.active=obj;bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool,do_unlink=True)

def cylinder(name,a,b,r,col,color):
    direction=(b-a).normalized()
    u=direction.cross(Vector((0,0,1)) if abs(direction.z)<.9 else Vector((0,1,0))).normalized()
    v=direction.cross(u)
    return bridge(name,[[p+r*(cos(i*pi/16)*u+sin(i*pi/16)*v) for i in range(32)] for p in (a,b)],col,color)

def visibility(obj,ctrl,old,property_name=SELECTION):
    for key in ("hide_viewport","hide_render"):
        existing=next((f for f in obj.animation_data.drivers if f.data_path==key),None) if obj.animation_data else None
        d=existing.driver if existing else obj.driver_add(key).driver
        prior=d.expression if existing else "0"
        var=d.variables.new();var.name="variant";var.type="SINGLE_PROP"
        var.targets[0].id=ctrl;var.targets[0].data_path='["'+property_name+'"]'
        d.expression=f"variant or ({prior})" if old else f"not variant or ({prior})"

def parent_world(obj,parent):
    obj.parent=parent;obj.matrix_parent_inverse=parent.matrix_world.inverted()

def fitted_cover(scene,col,ctrl):
    """Local rounded extension of the existing lower opening, in standing world mm."""
    src=scene.objects[ORIGINAL_COVER]
    obj=src.copy();obj.data=src.data.copy();obj.name=FITTED_COVER;col.objects.link(obj)
    if obj.animation_data and obj.animation_data.action:
        obj.animation_data.action=obj.animation_data.action.copy()
    # Existing bracket, tapped mounting features and both wall skins outside
    # the cut retain their source geometry. Limit cutter depth to the inner wall.
    y0,y1,z0,z1,r=-25.,15.,573.,601.,4.
    contour=[]
    for i,(y,z) in enumerate(((y1-r,z1-r),(y0+r,z1-r),(y0+r,z0+r),(y1-r,z0+r))):
        for k in range(13):
            angle=(i+k/12)*pi/2;contour.append((y+r*cos(angle),z+r*sin(angle)))
    tool=bridge("Lokální zaoblení okna",[[Vector((x,y,z)) for y,z in contour] for x in (160,185.8)],col,OUTER)
    boolean(obj,tool,"DIFFERENCE")
    obj["Lokální okno YZ [mm]"]=(y0,y1,z0,z1)
    obj["Rohový poloměr [mm]"]=r
    visibility(src,ctrl,True);visibility(obj,ctrl,False)

class Cuff:
    stations=STATIONS
    labels=LABELS
    prefix="FIT manžeta | "
    branch_end=4.
    def __init__(self,index,angle,tree,col):
        self.i=index;self.a=radians(angle);self.tree=tree;self.col=col;self.points={}
        self.name=self.prefix+self.labels[index]+" | "
        self.foam_offsets=[]
        self.cx,self.cy,self.lx,self.z,self.ax,self.y0,self.y1,self.holes=self.stations[index]

    def point(self,theta,w,d):
        key=(round(theta,6),w)
        if key not in self.points:
            a=self.a;t=radians(theta)
            center=Vector((self.cx,self.cy,self.z+(self.cx-self.lx)*tan(a)))+w*Vector((-sin(a),0,cos(a)))
            ray=Vector((cos(t)*cos(a),sin(t),cos(t)*sin(a)))
            skin,normal,_,_=self.tree.ray_cast(center/1000,ray,.2)
            assert skin is not None and normal.dot(ray)>.35,(self.i,theta,w)
            self.points[key]=(skin*1000,normal)
        p,n=self.points[key];return p+float(d)*n

    def patch(self,name,lo,hi,widths,inner,outer,color,taper=None):
        rings=[]
        # Use the same anatomical surface samples on neighbouring laminate layers.
        knots=(-69,-62,-56,-39,-34,-31,-28,-17,0,4)
        angles=sorted({lo,hi,*[float(t) for t in range(-110,271,2) if lo<t<hi],
                       *[t+k for t in knots for k in (0,360) if lo<t+k<hi]})
        grid=(-18,-17.5,-16,-15.3,-13,-12.5,-11,-10,-8,-4,0,4,8,10,11,12.5,13,15.3,16,17.5,18)
        widths=sorted({*widths,*[w for w in grid if min(widths)<w<max(widths)]})
        for th in angles:
            ws=[w*taper(th) for w in widths] if taper else widths
            rings.append([self.point(th,w,inner(th,w)) for w in ws]+
                         [self.point(th,w,outer(th,w)) for w in reversed(ws)])
            if name.startswith("výstelka"):
                for w in ws:
                    n=(self.point(th,w,1)-self.point(th,w,0)).normalized()
                    self.foam_offsets.append(-n*min(1.,max(0.,outer(th,w)-inner(th,w)-.85))/1000)
                self.foam_offsets.extend([Vector((0,0,0))]*len(ws))
        return bridge(self.name+name,rings,self.col,color)

    def lift(self,t):
        # Textile rises gently over the removable inner clamp plate.
        blend=max(0,min(1,(t+69)/7,(-27-t)/7))
        return 2.4*blend

    def make(self):
        flat=lambda d:lambda t,w:d
        padtop=GAP+PAD
        def top(t):
            theta=(t+180)%360-180
            relief=max(0,min(1,(theta+33)/10,(25-theta)/10)) if self.i else 0
            return padtop-2.0*relief
        pinner=lambda t,w:GAP+(1.35-.45*(padtop-top(t)))*max(0,(abs(w)-11)/7)**2
        pout=lambda t,w:top(t)-.10-.35*max(0,(abs(w)-13)/5)**2
        inner=lambda t,w:top(t)+self.lift((t+180)%360-180)
        outer=lambda t,w:inner(t,w)+1.4
        objs={}
        objs["výstelka"]=self.patch("výstelka s měkkým lemem",-86,266,(-18,-16,-13,-10,0,10,13,16,18),pinner,pout,LINER)
        objs["pás"]=self.patch("textilní nosný pás",-88,268,(-12.5,-8,0,8,12.5),inner,outer,WEB)
        # External hook-and-loop tongue sewn to one end, peel toward the front.
        # Transition outside at the first contact; no two overlapping solids.
        objs["zapínání"]=self.patch("překrytí suchého zipu vpředu",-108,-72,(-10,0,10),flat(padtop+1.55),flat(padtop+2.8),WEB)
        objs["vnitřní"]=self.patch("hladká přítlačná destička",-62,-34,(-17.5,-13,-9,0,9,13,17.5),
                                     flat(padtop+.08),flat(padtop+2.31),METAL)
        # Load-bearing curved back plate narrows to a stiffener outside the web.
        # It bridges the front-lateral grip and the unchanged frame interface.
        def underside(t,w):
            return top(t)+1.60+self.lift(t)
        taper=lambda t:1-.73*min(1,max(0,(t+32)/15))
        objs["vnější"]=self.patch("vnější destička s nosným přípojem",-62,self.branch_end,(-17.5,-13,-9,0,9,13,17.5),
                                   underside,lambda t,w:underside(t,w)+2.4,OUTER,taper)
        for th in (-56,-39):
            for w in (-15.3,15.3):
                p=self.point(th,w,0);d=(self.point(th,w,1)-p).normalized()
                # Retain smooth unbroken skin-side face. Bolt/seat are simplified.
                for k,lo,hi,r in (("vnitřní",padtop+.67,padtop+2.8,.99),("vnější",padtop+3.1,padtop+8,1.25)):
                    boolean(objs[k],cylinder("vrták",p+d*lo,p+d*hi,r,self.col,FIX),"DIFFERENCE")
                boolean(objs["vnější"],cylinder("dosednutí hlavy",p+d*(padtop+5.88),p+d*(padtop+9),2.02,self.col,FIX),"DIFFERENCE")
                shank=cylinder(self.name+f"šroub M2 {th} {w}",p+d*(padtop+.75),p+d*(padtop+6.28),.94,self.col,FIX)
                head=cylinder("hlava",p+d*(padtop+5.90),p+d*(padtop+7.60),1.85,self.col,FIX)
                boolean(shank,head,"UNION");objs[shank.name]=shank
        # Compact flange overlaps the curved back plate. Preserve the existing
        # M4 shank positions, mating Y faces and the extraction direction.
        y0,y1=self.y0+.012,self.y1-.012
        zlo,zhi=min(self.holes)-4,max(self.holes)+4
        sample=self.point(0,0,top(0)+(3.7 if self.i else 2.7))
        # Fit the slanted skin first; widen only toward the mounting ear.
        def ring(x,ya,yb,za,zb):return [Vector(p) for p in ((x,ya,za),(x,yb,za),(x,yb,zb),(x,ya,zb))]
        root=ring(sample.x-(.18 if self.i else .85),y0,y1,self.z-5,self.z+5)
        if self.branch_end>4:
            # Follow the outer strap across the inclined calf surface. Keep
            # the junction inside the metal layer along the full root.
            outside=BVHTree.FromObject(objs["vnější"],bpy.context.evaluated_depsgraph_get())
            strap=BVHTree.FromObject(objs["pás"],bpy.context.evaluated_depsgraph_get())
            for corner in root:
                ray=Vector((.25,corner.y/1000,corner.z/1000))
                v=outside.ray_cast(ray,Vector((-1,0,0)),.15)[0]
                if v:corner.x=v.x*1000-.8
                web=strap.ray_cast(ray,Vector((-1,0,0)),.15)[0]
                if web:corner.x=max(corner.x,web.x*1000+1.55)
        flange=bridge("nosný přípoj",[
            root,
            ring(self.ax-3.85,y0,y1,zlo,zhi),
            ring(self.ax+(3.25 if self.i else 3.95),y0,y1,zlo,zhi)],self.col,OUTER)
        for z in self.holes:
            boolean(flange,cylinder("průchod M4",Vector((self.ax,y0-1,z)),Vector((self.ax,y1+1,z)),2.22,self.col,FIX),"DIFFERENCE")
        boolean(objs["vnější"],flange,"UNION")
        return objs

def foam_control(ctrl,cuff,pad):
    pad.shape_key_add(name="Výchozí výstelka")
    key=pad.shape_key_add(name="Přídavek směrem ke stehnu");key.slider_min=-1.;key.slider_max=1.
    assert len(cuff.foam_offsets)==len(key.data)
    for vert,offset in zip(key.data,cuff.foam_offsets):vert.co+=offset
    drv=key.driver_add("value").driver;v=drv.variables.new();v.name="tl";v.type="SINGLE_PROP"
    v.targets[0].id=ctrl;v.targets[0].data_path='["'+FOAM+'"]';drv.expression="tl"

def install(scene,ctrl,body):
    col=bpy.data.collections.new("Studie | tvarované stehenní manžety X+");scene.collection.children.link(col)
    ctrl[SELECTION]=True;ctrl.id_properties_ui(SELECTION).update(description="Zapnuto: manžety podle figuríny. Vypnuto: původní úchyty a pásy.")
    ctrl[FOAM]=0.;ctrl.id_properties_ui(FOAM).update(min=-1.,max=1.,description="Přídavek výstelky směrem k tělu v mm. Textil a kotvy zůstanou v poloze.")
    tree=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get())
    for i,angle in enumerate(ANGLES):
        tag=TAGS[i];old=[o for o in scene.objects if (o.name.startswith(tag+" | ") and "přípoj M4" not in o.name)
                       or o.name=="Polstrování pásu | "+LABELS[i]]
        parent=scene.objects["Vyjmutí | dolní upínka"] if i else scene.objects["Sklon horní stehenní upínky"].parent
        # Move the full-size detachable cuff clear before the cover halves slide
        # out laterally. The original slim belt was hidden during this step.
        motion=bpy.data.objects.new("FIT servis | vyjmutí "+LABELS[i]+" manžety",None)
        col.objects.link(motion);motion.parent=parent;motion.empty_display_size=.006
        driver=motion.driver_add("location",1).driver;var=driver.variables.new();var.name="u";var.type="SINGLE_PROP"
        var.targets[0].id=scene.objects["Chránič stehna X+ | rozložení"];var.targets[0].data_path='["Rozložení"]'
        driver.expression="-.105*max(0,min(1,(u-.21)/.17))"
        bpy.context.view_layer.update()
        cuff=Cuff(i,angle,tree,col);new=cuff.make()
        foam_control(ctrl,cuff,new["výstelka"])
        for o in new.values():
            parent_world(o,motion);visibility(o,ctrl,False)
            o["Stanice"]=LABELS[i];o["Sklon stupně"]=angle
        for o in old:visibility(o,ctrl,True)
    fitted_cover(scene,col,ctrl)
