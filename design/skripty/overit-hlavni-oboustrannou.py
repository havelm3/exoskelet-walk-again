"""Porovná uložené geometrie a ovládání hlavní a schválené studijní sestavy."""
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import bpy
import numpy as np

DIR=Path(__file__).resolve().parent.parent
cfg=run_path(str(DIR/"skripty/hlavni_oboustranna.py"))
SKIP={"Figurína | tělo 1700 mm"}
SKIP.update(prefix+"Pánev | skříň senzorového rozbočovače | víko" for prefix in ("","FIT X− | "))
SKIP.update("FIT "+side+" | "+joint+" měnič | vana" for side in ("X+","X−") for joint in ("kyčel","koleno"))
if any(o.get("Nosný bederní pás") for o in bpy.context.scene.objects):SKIP.add("FIT pánev | plášť s místními výřezy")
def snapshot():
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();result={}
    for o in s.objects:
        if o.get("Nosný bederní pás") or o.get("Štít torza") or o.get("Zádová opěrka") or o.get("Řídicí instalace") or o.get("Mediální chránič") or o.get("Zadní modul") or o.name in SKIP or o.name.startswith("FIT |") or o.type not in ("MESH","CURVE") and not o.instance_collection:continue
        show=(not o.hide_viewport and not o.hide_render and not o.hide_get())
        item=[o.type,show,o.instance_collection.name if o.instance_collection else None]
        if o.type=="MESH":
            a=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get("co",a)
            topo=np.empty(len(o.data.loops),np.int32);o.data.loops.foreach_get("vertex_index",topo)
            item.extend((sha256(a.tobytes()).digest(),sha256(topo.tobytes()).digest()))
        if show:
            ev=o.evaluated_get(dg)
            if o.instance_collection:
                inner=next(q for q in o.instance_collection.all_objects if q.type=="MESH")
                mat=ev.matrix_world@inner.matrix_world;mesh=inner.data
            else:
                mat=ev.matrix_world;mesh=ev.to_mesh()
            a=np.empty(3*len(mesh.vertices),np.float32);mesh.vertices.foreach_get("co",a)
            topo=np.empty(len(mesh.loops),np.int32);mesh.loops.foreach_get("vertex_index",topo)
            mat=np.array(mat);item.extend((sha256(topo.tobytes()).digest(),a.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]))
            if not o.instance_collection:ev.to_mesh_clear()
        result[o.name]=item
    return result

def compare(a,b):
    assert set(a)==set(b),set(a)^set(b)
    maximum=0.
    for n,r in a.items():
        q=b[n]
        if r[1]:
            assert q[1] and r[:-1]==q[:-1],n
            delta=np.max(np.abs(r[-1]-q[-1])) if len(q[-1]) else 0
            maximum=max(maximum,delta);assert delta<.000002,(n,delta)
        else:assert r==q,n
    return maximum*1000

def run():
    assert Path(bpy.data.filepath).resolve()==cfg["MASTER"].resolve()
    assert sha256(cfg["ARCHIVE"].read_bytes()).hexdigest()=="04d204a7ee4ea6509e45e9153b42f94e9bd22dab8c54f99af1162fd9f624cbb0"
    s=bpy.context.scene;ctrl=s.objects[cfg["CONTROL"]];b=s.objects["Figurína | tělo 1700 mm"]
    assert s.frame_current==1 and not ctrl.animation_data.action and not s.timeline_markers and b.hide_viewport and b.hide_render
    neutral=snapshot()
    def setc(k,v):
        ctrl[k]=v;ctrl.update_tag();bpy.context.view_layer.update()
    h,k=(s.objects[n+" IKO | pevná osa"] for n in ("Kyčel","Koleno"))
    hinge=s.objects["Kotník X+ | osa pasivního kloubu"]
    for ha,ka,ank in ((18.,41.,8.),(60.,90.,-10.)):
        for p,v in zip(cfg["ANGLES"],(ha,ka,ank)):setc(p,v)
        assert abs(h["Úhel"]-ha)<.001 and abs(k["Úhel"]-ka)<.001 and abs(np.rad2deg(hinge.rotation_euler.x)-ank)<.001
        assert np.isclose(np.rad2deg(s.objects["Kyčel IKO | pohyb"].rotation_euler.x),-ha,atol=.001)
        assert np.isclose(np.rad2deg(s.objects["Koleno IKO | pohyb"].rotation_euler.x),ka,atol=.001)
    for p in cfg["ANGLES"]:setc(p,0.)
    setc(cfg["FIGURE"],True);assert not b.hide_viewport and not b.hide_render
    setc("Silové vedení bez vík",True);assert s.objects["FIT X+ | silová smyčka servisní víko"].hide_viewport
    setc("Silové vedení bez vík",False)
    for f in (20,40,80):
        s.frame_set(f);assert h["Úhel"]==0 and k["Úhel"]==0
    s.frame_set(1);setc("Póza rámu",2);setc("Póza těla",2)
    assert h["Úhel"]==55 and k["Úhel"]==64
    bent=snapshot()
    bpy.ops.wm.open_mainfile(filepath=str(cfg["STUDY"]))
    s=bpy.context.scene;s.frame_set(1);a=snapshot();d0=compare(neutral,a)
    s.frame_set(40);b=snapshot();d1=compare(bent,b)
    print("SOUHLASÍ",len(a),"dílů a instancí,",sum(r[1] for r in a.values()),"viditelných; odchylka XYZ stoj a ohyb [mm]",d0,d1,flush=True)
if __name__=="__main__":run()
