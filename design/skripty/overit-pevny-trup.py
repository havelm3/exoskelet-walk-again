"""Ověření pevných opor v uložené hlavní sestavě a porovnání se studií."""
from pathlib import Path
from runpy import run_path
from hashlib import sha256
import bpy
import numpy as np
from mathutils import Vector

D=Path(__file__).resolve().parent.parent
G=run_path(str(D/"skripty/overit-android-kolize.py"))
s=G["s"]; c=G["c"];geo=G["get"];update=G["setc"]
root=s.objects["FIT X+ | posun rámu vůči stojné noze"]
body=s.objects["Figurína | tělo 1700 mm"]
pads=[s.objects["Trup | přední polstrovaná opora "+side] for side in ("P","L")]
figure_rest=np.asarray([v.co[:] for v in body.data.vertices]);upper=figure_rest[:,2]>1.
feet=[o for o in s.objects if "Opora obuvi | pracovní deska" in o.name]
assert len(feet)==2
straps=[o for o in s.objects if o.name.startswith("Pás | popruh ")]
plate=s.objects["Pack | společná vana"]
shield=s.objects["Trup | pevný zadní štít"]
supports=[o for o in s.objects if o.name.startswith(("Trup | měkká boční","Opěrka | odnímatelná výstelka"))]
assert len(straps)==4 and len(supports)==4
def loc(points,root):
    mat=np.array(root.matrix_world.inverted())
    return np.asarray(points)@mat[:3,:3].T+mat[:3,3]
def digest(o):
    h=sha256()
    for seq in (o.data.vertices,*[k.data for k in o.data.shape_keys.key_blocks]):
        buf=np.empty(3*len(seq),"float32");seq.foreach_get("co",buf);h.update(buf.tobytes())
    ix=np.empty(len(o.data.loops),"int32");o.data.loops.foreach_get("vertex_index",ix);h.update(ix.tobytes())
    return h.hexdigest()
def measure():
    update(**{"Póza rámu":0,"Zobrazit figurínu":True})
    rest_feet=[np.asarray(geo(o)[0]) for o in feet]
    fixed={o:loc(geo(o)[0],root) for o in [plate,shield,*supports]}
    ref=loc(geo(body)[0],root)
    assert np.abs(ref[upper]-figure_rest[upper]).max()<.00001
    length_ref=None
    for mode,angle,service in [(0,0,False),(1,26,False),(2,55,False)]+[(3,h,False) for h in (0,5,12,23,35,45,55,60)]+[(3,23,True),(3,60,True)]:
        update(**{"Póza rámu":mode,"Kyčel ručně °":float(angle),"Rozepnout trupové pásy":float(service),"Vyjmutí baterie":float(service),"Vyjmout telefon":float(service)})
        bpoints,bskin=geo(body)
        dev=np.max(np.abs(loc(bpoints,root)[upper]-ref[upper]))*1000
        assert dev<.003,(mode,angle,dev)
        actual=np.degrees(root.rotation_euler.x)
        assert abs(actual-(angle if mode==3 else 0))<.001
        rest_motion=max(np.abs(np.asarray(geo(o)[0])-v).max()*1000 for o,v in zip(feet,rest_feet))
        if mode==3:assert rest_motion<.04,(angle,rest_motion,[o.name for o in feet])
        for o,v in fixed.items():
            if o==plate and service:continue
            assert np.max(np.abs(loc(geo(o)[0],root)-v))<.000003,(angle,o.name)
        gaps=[]
        for o in pads+supports:
            pts,mesh=geo(o);assert not mesh.overlap(bskin),(mode,angle,o.name)
            gaps.append(round(min(bskin.find_nearest(p)[3] for p in pts)*1000,3))
        for pad in pads:
            mask=G["bb"](pad);tree=geo(pad)[1];contacts=[]
            for other in s.objects:
                if other==pad or other.type not in ("MESH","CURVE") or other.hide_viewport or other.hide_get() or other.name.startswith("FIT |"):
                    continue
                if G["collide"](mask,G["bb"](other)) and tree.overlap(geo(other)[1]):
                    contacts.append(other.name)
            expected=["Pás | hrudní polstrování "+level+" "+pad.name[-1] for level in ("horní","dolní")]
            assert set(contacts)==set(expected),(mode,angle,service,pad.name,contacts)
        lengths=[]
        for o in straps:
            vertices,mesh=geo(o);assert not mesh.overlap(bskin),(mode,angle,o.name)
            mid=np.asarray(vertices).reshape(-1,4,3).mean(1)
            lengths.append(round(np.linalg.norm(np.diff(mid,axis=0),axis=1).sum()*1000,3))
        if not service:
            if length_ref is None:length_ref=lengths
            assert np.allclose(length_ref,lengths,atol=.01),(angle,lengths)
        print("POLOHA",mode,angle,service,"chodidla [mm]",round(rest_motion,4),"trup [mm]",round(dev,5),"mezery",gaps,"pásy",lengths,flush=True)
    assert "Řízený předklon štítu °" not in c and "Seřízení pásů pro pózu" not in c
    assert not any(o.name.startswith("Náklon |") for o in s.objects)
    checks={o.name[-1]:digest(o) for o in pads}
    study=D/"archiv/studie-pohybliveho-stitu.blend"
    assert sha256(study.read_bytes()).hexdigest()=="cfbd14adc0a602d71961f65d391b5f5581921a06203b414f1326e10f5ffb469e"
    bpy.ops.wm.open_mainfile(filepath=str(study))
    assert checks=={tag:digest(bpy.context.scene.objects["Náklon | přední polstrovaná opora "+tag]) for tag in ("P","L")}
    print("SHODA přední opory včetně otevření a topologie jsou identické se studií.",flush=True)
if __name__=="__main__":measure()
