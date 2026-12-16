"""Měření pozic proti reprezentantům a zdrojům původního katalogu. Spustit uvnitř Blenderu."""
import json, sys, hashlib
from pathlib import Path
import bpy
import numpy as np
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
sys.path.insert(0,str(OUT))
from geometrie import Shape, compare
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def relative(p):return p.relative_to(ROOT).as_posix()
SRC={"hip":ROOT/"product/michal-havelec-0.1.0/sestava.blend",
     "knee":ROOT/"case_study/patni-misky-eu47/0.8.0/prima-holen-p001.blend",
     "torso":ROOT/"design/hlavni-model/osazena-strana.blend"}
def snapshots(units):
    objs=bpy.context.scene.objects
    result={}
    for u in units:
        if all(n in objs and objs[n].type=="MESH" for n in u["site"]):
            pieces=[Shape.from_blender(objs[n]) for n in u["site"]]
            result[u["physical_id"]]=Shape.joined(pieces)
    return result
def main():
    m=read(OUT/"mapovani.json");units=m["fyzicke_pozice"]
    product=ROOT/"product/michal-havelec-0.8.0/sestava.blend"
    bpy.ops.wm.open_mainfile(filepath=str(product))
    parts=snapshots(units);data={};reps={}
    for u in units:
        key=u["physical_id"];shape=parts[key]
        group=reps.setdefault((u["article_id"],u["variant"]),[])
        rep=key;dist=0.
        for other in group:
            candidate=compare(shape,parts[other])
            if candidate is not None:rep=other;dist=candidate;break
        else:group.append(key)
        data[key]=dict(objekty=u["site"],obalky_mm=shape.size.round(4).tolist(),vrcholy=len(shape.v),
            plocha_mm2=round(shape.area,3),shodny_reprezentant=rep,odchylka_od_reprezentanta_mm=dist)
    obj={"datum":"2026-12-16","zdroje":{},"fyzicke_pozice":data}
    for typ,source in SRC.items():
        subset=[u for u in units if ("kycel-p001" if typ=="hip" else "holen-p001" if typ=="knee" else "uchyceni-trupu") in u["zdroj"]]
        bpy.ops.wm.open_mainfile(filepath=str(source));original=snapshots(subset)
        obj["zdroje"][typ]={"cesta":relative(source),"sha256":hashlib.sha256(source.read_bytes()).hexdigest()}
        for key,p in original.items():
            shape=parts[key];dist=compare(shape,p)
            data[key].update(zdroj_puvodniho_vydani=typ,odchylka_od_zdrojove_pozice_mm=dist,obalka_zdrojove_pozice_mm=p.size.round(4).tolist())
    (OUT/"fyzicke.json").write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()
