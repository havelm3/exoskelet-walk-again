"""Změnit pouze konce obloukové desky na původní pevné kotvě B. Rozměry v mm."""
from pathlib import Path
import hashlib
import json
import runpy

import bpy
import numpy as np

OUT=Path(__file__).resolve().parent
OLD=OUT.parent/"0.1.0"
BASE=runpy.run_path(str(OLD/"sestavit.py"))
SOURCE=OLD/"studie.blend"
PINNED="05da1dc374b93cdf146ff054f9ec1c4684904f99e1295378c5a8b5ed0a7b49c6"
# Measured usable range in 0.1.0 included the envelope of each roller.
OLD_FORWARD=24.988970
OLD_BACK=2.188972
OFFSET=OLD_FORWARD-.60*(OLD_FORWARD+OLD_BACK)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def slab(source,col):
    # The central shape, including sampled polygon chords in the working track
    # and at the bridge, follows B. Only the two ends are shortened/extended.
    rims=(np.array([v.co[:] for v in source.data.vertices])*1000)[:128].reshape(32,4,3)
    outer=np.linspace(-34,11,32)
    slot=np.linspace(-30.8,8,32)
    front,rear=outer[[0,-1]]+OFFSET
    start,stop=slot[[0,-1]]+OFFSET
    extend=np.linspace(outer[-1],rear,10)
    outer_stations=np.r_[outer,extend[1:]]
    slot_stations=np.unique(np.r_[outer[0],slot,outer[-1],np.linspace(11,stop,7)[1:],rear])
    grid=np.unique(np.r_[outer_stations,slot_stations,front,start,stop,rear])
    grid=grid[(grid>=front)&(grid<=rear)]
    def ring_point(a,band,side):
        if band in (0,3) and a<=11:
            j=side if band==0 else 3-side
            return [np.interp(a,outer,rims[:,j,k]) for k in range(3)]
        r=(111,121.6,130.4,143)[band]
        axis=outer_stations if band in (0,3) else slot_stations
        theta=np.deg2rad(axis)
        return [247+5*side,np.interp(a,axis,32+r*np.sin(theta)),np.interp(a,axis,930+r*np.cos(theta))]
    nodes={};verts=[];boundary={}
    def point(i,j,k):
        key=i,j,k
        if key not in nodes:
            nodes[key]=len(verts)
            verts.append(ring_point(grid[i],j,k))
        return nodes[key]
    for i,(left,right) in enumerate(zip(grid,grid[1:])):
        for j in range(3):
            if j==1 and left>=start and right<=stop:continue
            base=[point(i,j,0),point(i+1,j,0),point(i+1,j+1,0),point(i,j+1,0)]
            top=[point(i,j,1),point(i+1,j,1),point(i+1,j+1,1),point(i,j+1,1)]
            for f in [base,top]+[[base[k],base[(k+1)%4],top[(k+1)%4],top[k]] for k in range(4)]:
                key=tuple(sorted(f))
                if key in boundary:del boundary[key]
                else:boundary[key]=f
    return BASE["close_mesh"]("Nový obrys vedení",verts,list(boundary.values()),col)

def make_anchor(sc,col):
    guide=slab(sc.objects["Bedra | pevná oblouková vodicí deska L"],col)
    data=json.loads((OLD/"geometrie.json").read_text(encoding="utf-8"))
    sections=data["rez_pripojovaciho_mustku_L_x_polovina_sirky_zmin_zmax_radius_mm"]
    bridge=BASE["loft"]("Původní můstek B",[BASE["rounded_yz"](*row) for row in sections],col)
    BASE["boolean"](guide,bridge,"UNION")
    for y in (25,39):
        for z in (1029,1039):
            angles=np.arange(36)*2*np.pi/36
            rings=[[(x,y+2*np.cos(t),z+2*np.sin(t)) for t in angles] for x in (257.2,266)]
            BASE["boolean"](guide,BASE["loft"]("Původní otvor M4",rings,col),"DIFFERENCE")
    return guide

def main():
    before=BASE["hashes"]()
    assert before==BASE["HASHES"] and digest(SOURCE)==PINNED
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    sc=bpy.context.scene
    ctrl=sc.objects["Studie | přímá kotva bederního pásu"]
    ctrl.id_properties_ui("Varianta").update(min=0,max=2,description="0 původní A, 1 přímá B 92/8, 2 přímá C 60/40")
    newcol=bpy.data.collections.new("C | stejné kotvení, drážka 60/40")
    sc.collection.children.link(newcol)
    left=make_anchor(sc,newcol)
    right=BASE["mirror"](left,newcol)
    new=[]
    for side,o in zip(("L","P"),(left,right)):
        b=sc.objects[f"B | {side} | přímá kotva s vedením"]
        o.name=f"C | {side} | přímá kotva s vedením";o.data.name=o.name
        o.parent=b.parent
        o.matrix_parent_inverse=b.matrix_parent_inverse.copy();o.matrix_basis=b.matrix_basis.copy()
        o["Varianta kotvy"]="C";o["Strana kotvy"]=side;o["Role kotvy"]=b["Role kotvy"];o["Výchozí díl"]=b.name
        o.color=b.color[:]
        for m in b.data.materials:o.data.materials.append(m)
        for setting in ("hide_viewport","hide_render"):
            drv=o.driver_add(setting).driver;v=drv.variables.new();v.name="volba"
            v.targets[0].id=ctrl;v.targets[0].data_path='["Varianta"]';drv.expression="volba != 2"
        carrier=sc.objects[f"B | {side} | nosič kyčle"]
        for d in carrier.animation_data.drivers:
            if d.data_path in ("hide_viewport","hide_render"):d.driver.expression="volba == 0"
        new.append(o.name)
    ctrl["Varianta"]=2;ctrl.update_tag();bpy.context.view_layer.update()
    sc["Studie"]="P001 · zdvih vozíku 60 % dopředu / 40 % dozadu · 0.2.0"
    bpy.ops.object.select_all(action="DESELECT");ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"studie.blend"),compress=True)
    spec=dict(datum="2026-12-15",zdroj="../0.1.0/studie.blend",zdroj_sha256=PINNED,produkt_sha256=before[0],hlavni_sha256=before[1],
              studie_sha256=digest(OUT/"studie.blend"),konfigurace="C",nove_site=new,zdrojove_kraje_drazky_deg=[-30.8,8],
              navrzene_kraje_drazky_deg=[-30.8+OFFSET,8+OFFSET],navrzene_kraje_materialu_deg=[-34+OFFSET,11+OFFSET],
              posun_koncu_deg=OFFSET,polomer_os_kladek_mm=126,nulovy_posun_voziku_mm=0,stred_YZ_mm=[32,930],
              cilovy_podil_volneho_chodu_dopredu=.60,prevzaty_prurez_mustku="0.1.0/geometrie.json",
              poznamka="Přední část materiálu se zkracuje, zadní prodlužuje. Můstek, rastr M4 a středová část desky používají původní geometrii.")
    (OUT/"geometrie.json").write_text(json.dumps(spec,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    assert BASE["hashes"]()==before and digest(SOURCE)==PINNED

if __name__=="__main__":main()
