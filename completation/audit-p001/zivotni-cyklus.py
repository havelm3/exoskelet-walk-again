"""Z evidence skutečných starších pozic označí náhrady výhradně v P001."""
import json
import os
from collections import defaultdict
from pathlib import Path
from mapovat import read, write, folder, PRODUCT, OUT, ROOT
def rel(p,d):return Path(os.path.relpath(p,d)).as_posix()
def update(path,title,section):
    prior=path.read_text(encoding="utf-8-sig").rstrip() if path.exists() else title
    prior=prior.partition("\n<!-- P001-LIFECYCLE -->")[0].rstrip()
    path.write_text(prior+"\n\n<!-- P001-LIFECYCLE -->\n"+section+"\n",encoding="utf-8")
def main():
    geom=read(OUT/"geometrie.json");m=read(OUT/"mapovani.json");refs={r["model"]:r for r in geom["katalog"]}
    current={r["objekt"]:r for r in m["pozice"]};active_models={r["model"] for r in current.values()}
    legs=read(PRODUCT/"nosne-soucasti.json");hips=read(PRODUCT/"bederni-kotvy.json")
    replace={r["nahrazuje"]:[r["objekt"]] for r in legs["dily"]}
    for r in hips["dily"]:
        for n in r["nahrazuje"]:replace[n]=[r["objekt"]]
    hip_targets={x:next(q["objekt"] for q in hips["dily"] if q["strana"]==x and q["role"]!="nosič kyčle") for x in ("L","P")}
    for n in hips["vyrazene_bez_nahrady"]:
        side="L" if " L" in n else "P"
        replace[n]=[hip_targets[side]]
    results=defaultdict(list);intermediate={}
    # Sources define handedness and physical grouping. Same shapes from other
    # joints, later revisions and hypothetical alternative purchases are excluded.
    allowed={"013","014","015","016","017","020","021","022","045","046","078","079","080","081","082"}
    def record(label,names,s,area=""):
        path=s["model"];c=refs[path];i=c["artikl"];k=c["varianta"]
        if i not in allowed or path in active_models:return
        replacements=[t for n in names for t in replace.get(n,[])]
        if not replacements and i in ("020","021","022") and label=="070":
            station="lýtková" if "lýtk" in names[0] else "podkolenní" if "podkolenní" in names[0] else None
            if station:
                replacements=[r["objekt"] for r in legs["dily"] if r.get("stanice")==station and r.get("role")=="kazeta" and r["strana"]==("X−" if "X−" in names[0] else "X+")]
        if not replacements:return
        packages=sorted({current[n]["model"] for n in replacements})
        results[path].append(dict(archiv=label,site=names,nahradni_modely=packages,odchylka_mm=s.get("max_mm"),metoda=s.get("metoda",area or "geometrie celé fyzické skupiny")))
    for label,history in geom["historie"].items():
        for r in history["pozice"]:
            n=r["objekt"]
            if n in current:continue
            confirmed=list(r["shody"])
            # Product shin precursor was renamed; both the functional transfer
            # and the numerical match to the correct hand are required.
            if n in replace and any("olenní spojka" in t for t in replace[n]):
                confirmed += [s for s in r["kandidati"] if s["artikl"]=="013" and s["max_mm"] is not None]
            for s in confirmed:record(label,[n],s)
        for group in history["skupiny"]:
            if set(group["objekty"]) & set(current):continue
            for s in group["shody"]:record(label,group["objekty"],s)
    # Untagged archived right carrier is documented in its own first publication.
    right=next(r for r in read(ROOT/"case_study/kycel-p001/0.1.0/soupis.json") if r["i"]=="045" and r["side"]=="X+")
    if right["path"] not in results:
        candidates=geom["historie"]["D821"]["pozice"]
        row=next(r for r in candidates if r["objekt"]==right["source"][0])
        inherited=[dict(v,metoda="500 prvních průsečíků v šesti směrech a geometrie výchozí pozice sestavy 005/0.1.0") for v in row.get("vnejsi_povrch",[]) if v["model"]==right["path"] and v["spolecne"]==v["do_002_mm"] and v["pouze_jedna_silueta"]==0 and v["max_mm"]<0.005]
        for s in inherited:record("D821",right["source"],s)
    for n,targets in replace.items():
        historical=[r for rows in results.values() for r in rows if n in r["site"]]
        if not historical:intermediate[n]=dict(nahrada=targets,stav="Zástavbová změna pro P001; toto konkrétní staré provedení nebylo prokázáno jako vydaný katalogový model.")
    specs=[];by_family=defaultdict(list)
    for path,ev in sorted(results.items()):
        r=refs[path];i=r["artikl"];targets=sorted({t for e in ev for t in e["nahradni_modely"]})
        if i in ("013","014","015","016","017"):
            reason="Převzaté nosníky a stanice varianty C mají jiné tvarové napojení."
        elif i in ("020","021","022"):
            reason="Přítlačné destičky s M2 nahradila odnímatelná kazeta s průvlaky. Pro původní šroub na ní není přímá montážní pozice."
        elif i in ("078","079","080","082"):
            reason="Přímá kotva převzala vedení pásu; zadní sedlo, jeho spojovací materiál a vzpěry v této montáži odpadly."
        else:reason="Jednodílná kotva s pracovní drážkou a upravený nosič nahradily původní izolovaný přípoj kyčle a vedení pásu."
        d=dict(article_id=i,variant=r["varianta"],version=r["revize"],model=path,status="DEPRECATED",
            scope="Osobní konfigurace P001 0.8.0 po schválení varianty C. Platnost jiných sestav se řídí jejich vlastním composerem.",
            decision_date="2026-12-16",reason=reason,
            replacement=[{k:v for k,v in next(q for q in current.values() if q["model"]==t).items() if k in ("article_id","variant","version","model")} for t in targets],evidence=ev)
        specs.append(d);by_family[i].append(d)
    for i,rs in by_family.items():
        root=folder(i);write(root/"status-p001.json",dict(schema_version=1,article_id=i,entries=rs))
        for r in rs:
            d=(ROOT/r["model"]).parent;docs=d/"popis.md" if (d/"popis.md").exists() else d/"README.md"
            links=", ".join(f"[ART{x['article_id']} {x['variant']} {x['version']}]({rel(ROOT/x['model'],d)})" for x in r["replacement"])
            update(docs,f"# ART{i}",f"### Stav provedení v P001\n\n**DEPRECATED pro P001, 16. 12. 2026.** {r['reason']} Náhrada v této montáži: {links}. Starší sestavy dál odkazují na tuto revizi. [Doklad a přesný rozsah]({rel(root/'status-p001.json',d)}).")
        index=root/"README.md"
        if all((ROOT/r["model"]).parent!=root for r in rs):
            update(index,f"# ART{i}",f"### Životní cyklus variant P001\n\n[Varianty vyřazené pro aktuální P001, původní použití a náhrady](status-p001.json). Rozhodnutí 16. 12. 2026.")
    write(OUT/"nahrady.json",dict(datum="2026-12-16",deprecated=specs,zmeny_bez_dolozene_katalogove_shody=intermediate,
        odlozene=["ART018 a ART019: textil a výstelka jsou pro P001 dočasně vyjmuté. Katalogové provedení a použití v jiných konfiguracích zůstávají platné."]))
    print("DEPRECATED",len(specs),"variant",[k for k in by_family])
if __name__=="__main__":main()
