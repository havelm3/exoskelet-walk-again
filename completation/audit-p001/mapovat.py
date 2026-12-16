"""Převod zdrojových montážních pozic na fyzické artikly produktu P001; pracuje z kořene repozitáře."""
from pathlib import Path
import json
import re
import sys
import unicodedata
from collections import Counter

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
PRODUCT=ROOT/"product/michal-havelec-0.8.0"
def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))
def write(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def slug(s):
    return re.sub("[^a-z0-9]+","-",unicodedata.normalize("NFKD",s.lower()).encode("ascii","ignore").decode()).strip("-")
NAMES={
 "095":"Stehenní nosník P001 mezi kyčlí a kolenem",
 "096":"Sedlová vidlice manžetové stanice se dvěma rameny",
 "097":"Vnější čelist sedlové vidlice P001",
 "098":"Odnímatelná kazeta se dvěma průvlaky",
 "099":"Přímá kyčelní kotva s obloukovým vedením pásu",
 "100":"Vyjímatelná měkká stélka patní misky C47"}
NAMES.update({"013":"Holenní nosník s kolenním unášečem","016":"Šroub dělené objímky M4","017":"Přípojný šroub destičky M4","045":"Nosný přípoj kyčle k pánvi"})
def folder(i):
    if i in NAMES and int(i)>=95:return ROOT/"completation"/(i+"_"+slug(NAMES[i]))
    return next((ROOT/"completation").glob(i+"_*"))
def issued_path(i,k,rev="0.1.0"):
    return (folder(i)/"varianty"/k/"revize"/rev/"model.blend").relative_to(ROOT).as_posix()
def axis(n):
    if "X+" in n or " | L |" in n:return "X+"
    if "X−" in n or " | P |" in n:return "X−"
    return "střed"
def hand(side):return {"X+":"x-plus","X−":"x-minus"}[side]
def main():
    inv=read(PRODUCT/"seznam-dilu.json");names={p["dil"] for p in inv}
    units=[];covered=set();published={}
    def add(parts,i,k,ver,path,title,side,source,edition=None):
        assert len(set(parts))==len(parts) and set(parts)<=names and not covered.intersection(parts),(parts,covered.intersection(parts))
        covered.update(parts)
        u=dict(physical_id=f"P{len(units)+1:03}",article_id=i,variant=k,version=ver,model=path,nazev=title,strana=side,site=parts,zdroj=source)
        units.append(u)
        if edition is not None and path not in published:
            published[path]={**{k:u[k] for k in ("article_id","variant","version","model","nazev")}, "reprezentant":parts,**edition}
    def series(i,k,side,parts,interface,dims,source,rev="0.1.0",material=None,manufacture=None):
        mat=material or "Návrhově obráběná konstrukční slitina. Konkrétní materiál, povrch a dovolená napětí jsou otevřené."
        process=manufacture or "Obrobit tvar podle prostorového modelu, začistit hrany a před sestavením ověřit sedla na zkušebním protikusu."
        path=issued_path(i,k,rev)
        add(parts,i,k,rev,path,NAMES[i],side,source,dict(rozhrani=interface,koty=dims,material=mat,vyroba=process))
    hip_file="case_study/kycel-p001/0.1.0/soupis.json"
    hip=read(ROOT/hip_file)
    knee_file="case_study/holen-p001/0.1.0/data.json"
    knee=read(ROOT/knee_file);kr={(r["i"],r["k"]):r["file"] for r in knee["article"]}
    torso_file="case_study/uchyceni-trupu/0.1.0/pozice.json"
    torso=read(ROOT/torso_file);tr=read(ROOT/"case_study/uchyceni-trupu/0.1.0/artikly.json")
    for group in hip:
        if set(group["source"])<=names:
            add(group["source"],group["i"],group["k"],group["version"],group["path"],group["name"],group["side"],hip_file)
    for group in knee["pieces"]:
        if set(group["source"])<=names:
            i,k=group["i"],group["k"];path=kr[(i,k)]
            title=next(s["name"] for s in hip if s["i"]==i) if any(s["i"]==i for s in hip) else folder(i).name[4:].replace("-"," ")
            add(group["source"],i,k,"0.1.0",path,title,group["side"],knee_file)
    for group in torso:
        if set(group["source"])<=names:
            i,k=group["id"],group["variant"];spec=tr[i+"-"+k]
            add(group["source"],i,k,"0.1.0",spec["model"],group["name"],group["strana"],torso_file)
    ankle=ROOT/"completation/sestava-001-kotnik-s08/0.1.0/composer.json"
    ankle_map={(r["article_id"],r["variant"]):r for r in read(ankle)["components"]}
    for r in inv:
        n=r["dil"]
        if not (re.match(r"^0(?:0[3-9]|1[0-2]) X",n) or "pevná patní miska" in n):continue
        side=axis(n)
        if "pevná patní miska" in n:
            i="002";k={"X+":"47-prava","X−":"47-leva"}[side]
            path=(folder(i)/"varianty"/k/"model.blend").relative_to(ROOT).as_posix()
            title="Pevný nášlap EU 47";source="case_study/patni-misky-eu47/0.8.0/README.md"
        else:
            i=n[:3];old=next(x for x in read(PRODUCT/"design/zdroje/pred-prevzetim-bederniho-pasu-c/seznam-dilu.json") if x["dil"]==n)
            k=old["varianta"];s=ankle_map[(i,k)]
            path=(ankle.parent/s["model"]).resolve().relative_to(ROOT).as_posix();title=s["name"];source=ankle.relative_to(ROOT).as_posix()
        add([n],i,k,"0.1.0",path,title,side,source)
    beams=read(PRODUCT/"rozmery.json")["nosniky"]
    leg_source="case_study/nosne-casti-p001/0.1.0/README.md"
    for r in beams:
        side=r["strana"];thigh=r["segment"]=="stehno"
        dims={"Osová vzdálenost Z kloubů":f"{abs(r['klouby_mm'][0][2]-r['klouby_mm'][1][2]):.2f} mm","Příčný oblouk studie":"6 mm",
              "Vyložení stanic od osy":f"{r['nominal_osova_vzdalenost_mm']:.2f} mm","Plocha středního řezu":f"{r['plocha_rezu_mm2']:.2f} mm²"}
        series("095" if thigh else "013","p001-c-"+hand(side),side,[r["objekt"]],
            "Připojení pevné a pohyblivé strany sousedních kloubů podle sestavy P001. Vnější tvar přijímá obě určené objímky segmentu.",dims,leg_source)
    for st in read(PRODUCT/"nosne-soucasti.json")["stanice"]:
        side=st["strana"];station=slug(st["stanice"]);pitch=st["roztec_ok_mm"]
        for role,n in st["role"].items():
            if role in ("vidlice","celist","kazeta"):
                i={"vidlice":"096","celist":"097","kazeta":"098"}[role]
                k=station+"-"+hand(side)
                dims={"Rozteč přípoje":f"{pitch:g} mm","Světlost vidlice":"8,36 mm","Tloušťka jazyka kazety":"7,9 mm","Vrtání přípoje":"Ø4,4 mm"}
                if role=="celist":dims={"Rozteč svěrných šroubů":"39 mm","Vrtání":"Ø4,4 mm","Výška":"16 mm"}
                if role=="kazeta":dims.update({"Dva průvlaky":"20 × 4 mm"})
                interface={"vidlice":"Dvě ramena k odnímatelné kazetě a vnitřní sedlo pro příslušný průřez nosníku.",
                    "celist":"Vnější tvarové sedlo pro příslušný nosník a dvě příčné M4 proti vidlici.",
                    "kazeta":"Odnímatelná dvě oka pro svislé M4, oboustranné průvlaky; měkká manžeta je odložena."}[role]
                series(i,k,side,[n],interface,dims,leg_source)
            else:
                clamp=role.endswith("sverny");i="016" if clamp else "017";l="17,83" if clamp else "15,73"
                series(i,"p001-c-" + ("17-83" if clamp else "15-73"),side,[n],
                    "Svěr čelisti s vidlicí." if clamp else "Odnímatelný spoj kazety a vidlice.",{"Délka pod hlavou":l+" mm","Dřík":"Ø4 mm","Hlava":"Ø7 × 4 mm","Otvor protikusu":"Ø4,4 mm"},
                    leg_source,material="Návrhově kovový šroub M4. Pevnostní třídu a normovaný objednací rozměr ověřit.",
                    manufacture="Zvolit dodavatelský nebo soustružený kus podle ověřené délky záběru. Produkt modeluje hladkou obálku závitu.")
    hip_source="case_study/prime-uchyceni-pasu-kycel-p001/0.2.0/README.md"
    for r in read(PRODUCT/"bederni-kotvy.json")["dily"]:
        side=axis(r["objekt"]);carrier=r["role"]=="nosič kyčle";i="045" if carrier else "099"
        dims={"Rozteč čtyř M4":"14 × 10 mm","Průchozí otvor nosiče":"Ø4,5 mm"} if carrier else {"Rozteč čtyř M4":"14 × 10 mm","Otvor příložky":"Ø4 mm","Poloměr kladek po dráze":"126 mm","Šířka drážky":"8,8 mm","Úhlové konce drážky":"−22,118° / +16,682°"}
        series(i,"p001-c-"+hand(side),side,[r["objekt"]],
            "Pevný člen ložiska a montážní čelo pro přímou kotvu." if carrier else "Patka navazuje na čtyři M4 pevné kyčle. V drážce se pohybuje původní dvojice kladek Ø8.",dims,hip_source)
    for n in sorted(names-covered):
        assert "vyjímatelná měkká stélka" in n,n
        side=axis(n)
        series("100","47-"+hand(side),side,[n],"Vyjímatelná kontaktní vložka nad individuální patní miskou ART002 C47.",
            {"Velikost obuvi":"EU 47","Obálka v neutrálu":"92,19 × 309,93 × 15,76 mm"},"case_study/patni-misky-eu47/0.8.0/README.md",
            material="Návrhově poddajná pěna s kontaktním povrchem. Tloušťku a vlastnosti potvrdit na přípravku.",
            manufacture="Vyříznout a vytvarovat podle schválené geometrie, zkontrolovat usazení v konkrétní obuvi.")
    assert covered==names and len(names)==528
    units=resolve(units,published)
    interfaces(units,published)
    positions=[dict(objekt=n,**{k:v for k,v in u.items() if k not in ("site",)}) for u in units for n in u["site"]]
    result=dict(datum="2026-12-16",produkt_sha256="7cc2d6a091da4118b9c22590763dd6893d1842780ad3b443172733de341f7bdf",pozice=positions,fyzicke_pozice=units,vydani=list(published.values()))
    write(OUT/"mapovani.json",result)
    print("Sítě",len(positions),"fyzické pozice",len(units),"vydání",len(published))

def interfaces(units,published):
    by_name={name:u for u in units for name in u["site"]}
    def link(a,b,description):
        for u,v in ((a,b),(b,a)):
            row=published.get(u["model"])
            if row is None:continue
            entries=row.setdefault("compatible_with",[])
            target_variant=v["variant"] if "/varianty/" in v["model"] else None
            pair=dict(variant=u["variant"],version=u["version"],article_id=v["article_id"],target_variant=target_variant,
                min_version=v["version"],before_version=".".join([*v["version"].split(".")[:2],str(int(v["version"].split(".")[2])+1)]),
                interface=description,evidence="Montáž P001 0.8.0, 16. 12. 2026; completation/audit-p001/mapovani.json, "+u["zdroj"])
            if pair not in entries:entries.append(pair)
    def by(i,side):return next(u for u in units if u["article_id"]==i and u["strana"] in (side,"střed"))
    for s in read(PRODUCT/"nosne-soucasti.json")["stanice"]:
        roles={k:by_name[n] for k,n in s["role"].items()}
        beam=by("095" if s["stanice"] in ("horní","dolní") else "013",s["strana"])
        link(beam,roles["vidlice"],"Dosednutí tvarového sedla v této stanici.")
        link(beam,roles["celist"],"Protilehlá čelist objímky příslušného řezu nosníku.")
        link(roles["vidlice"],roles["kazeta"],"Dva odnímatelné přípoje kazety v ramenech vidlice.")
        for k,r in roles.items():
            if k.endswith("sverny"):
                link(r,roles["celist"],"Příčný M4 a průchozí otvor čelisti.");link(r,roles["vidlice"],"Svěr čelisti a nosné vidlice.")
            if k.endswith("pripoj"):
                link(r,roles["vidlice"],"Svislý přípojný šroub ramena.");link(r,roles["kazeta"],"Vyvlečení odnímatelné kazety po vytažení obou M4.")
    for side in ("X+","X−"):
        link(by("100",side),by("002",side),"Vložení do odpovídající tvarované patní misky EU 47.")
        link(by("045",side),by("099",side),"Dosednutí přímé kotvy do čela nad kyčelním ložiskem.")
        link(by("047",side),by("099",side),"Čtveřice M4 pro patku přímé kotvy.")
        link(by("047",side),by("045",side),"Čtyři montážní body nad ložiskem.")
        link(by("084",side),by("099",side),"Kladky původního vozíku v upravené vodicí drážce.")
        for a,b in (("050","049"),("050","051"),("050","052"),("086","089"),("091","093")):
            link(by(a,side),by(b,side),"Sestavený protikus podle fyzických pozic P001.")
        for owner,targets in (("088",("086","087")),("090",("086","091"))):
            for u in units:
                if u["article_id"]==owner and u["strana"]==side and u["model"] in published:
                    for b in targets:link(u,by(b,side),"Modelované kontaktní místo na bederním křídle příslušné strany.")

def resolve(units,published):
    geom=read(OUT/"geometrie.json")
    physical=read(OUT/"fyzicke.json")["fyzicke_pozice"]
    catalogs={row["model"]:row for row in geom["katalog"]}
    by_name={r["objekt"]:r for r in geom["pozice"]}
    groups={frozenset(r["objekty"]):r for r in geom["skupiny"]}
    source_study=ROOT/"case_study/uchyceni-trupu/0.1.0"
    sys.path.insert(0,str(source_study))
    from dily_trupu import T
    issued=set(published)
    for u in units:
        pid=u["physical_id"];i=u["article_id"];parts=u["site"];metrics=physical[pid]
        u["zdrojovy_artikl_varianta"]=[i,u["variant"]]
        u["kontrola_fyzicke_pozice"]=pid
        if u["model"] in issued:
            u.update(stav="vydáno podle geometrie produktu",dukaz="Přímá extrakce reprezentanta a kontrola všech pozic v samostatných modelech P001.")
            continue
        if len(parts)==1:
            raw=by_name[parts[0]]
            matches=raw["shody"]+raw["kandidati"]
        else:
            matches=groups.get(frozenset(parts),{}).get("shody",[])
        # Restrict to the source-documented physical function, including like-looking fasteners.
        matches=[r for r in matches if r.get("max_mm") is not None and catalogs[r["model"]]["artikl"]==i]
        if matches:
            matches.sort(key=lambda r:(catalogs[r["model"]]["varianta"]!=u["variant"],r["model"]!=u["model"],
                                       r["max_mm"],len(r["model"]),r["model"]))
            chosen=matches[0];cat=catalogs[chosen["model"]]
            u.update(variant=cat["varianta"],version=cat["revize"],model=cat["model"],stav="převzato z katalogu",
                dukaz="Shoda tvaru a zdrojové funkce; geometrické porovnání celé pozice.",
                odchylka_katalog_mm=chosen["max_mm"])
        elif i in ("030","047","051"):
            # Original sources fuse heads and shafts. Check corresponding group from
            # original publication as well as width, depth and length of catalog model.
            path=u["model"] if i!="030" else (folder(i)/"archiv/0.1.0/model.blend").relative_to(ROOT).as_posix()
            cat=catalogs[path]
            delta=max(abs(a-b) for a,b in zip(sorted(metrics["obalky_mm"]),sorted(cat["rozmery_mm"])))
            assert metrics["odchylka_od_zdrojove_pozice_mm"] is not None and delta<0.006,(pid,delta)
            u.update(variant=cat["varianta"],version=cat["revize"],model=path,stav="převzato z katalogu",
                dukaz="Hlava a dřík tvoří jeden šroub. Numerická shoda s výchozí pozicí katalogu a kontrola vnější geometrie ve skupině.",
                rozdil_obalky_mm=round(delta,5),odchylka_od_zdroje_mm=metrics["odchylka_od_zdrojove_pozice_mm"])
        elif i in ("034","050","086","087","088","090","091","093"):
            orig=u["variant"];side=u["strana"]
            dims=metrics["obalky_mm"];k="p001-" + ("kycel-60" if i=="034" else "stred" if side=="střed" else hand(side))
            path=issued_path(i,k)
            if path in published:
                assert metrics["shodny_reprezentant"]!=pid,(i,pid)
            if i=="034":
                title="Zadní kapsa dorazu";interface="Sestava pevné kyčelní komory pro 60° s oběma sedly, přepážkami a patkami. Mezi původní sítí a rekonstruovanou variantou kycel-60 se místní povrchy liší."
                mat="Pro tvarový vzorek návrhově PA12. Materiál a energii nárazu potvrdit na přípravku."
                make="Před výrobou sjednotit styky deseti částí CAD pláště; rozhodnout způsob spojení odlišných konstrukčních prvků komory."
                dims_print={"Rozsah kyčle":"60°","Obvodová stěna":"R60,55–75,60 mm"}
            else:
                title,_,mates,attachment,_=T[str(int(i))]
                interface="Protikusy "+mates+". "+attachment
                if i in ("087","088","090","091"):
                    mat="Návrhově kontaktní textil, u polstrování s pěnovým jádrem. Tuhost, tření, složení a povrch jsou otevřené."
                    make="Převzít neutrální prostorovou geometrii P001 a připravit rozvin i vzorek. Švy a stlačení vyžadují ověření."
                elif i=="093":
                    mat="Návrhově polymer pro tvarový prototyp. Výběr uzávěru a konkrétního materiálu je otevřený."
                    make="Vyzkoušet obě poloviny se skutečnou šířkou textilu. Retence, západka a boční vůle vyžadují prototyp."
                else:
                    mat="Návrhově kovový nebo tuhý polymerový prototyp podle protikusu. Materiál a povrch potvrdit."
                    make="Vyrobit tvarový přípravek podle skutečného uložení a následně zkontrolovat spoj se sousedními díly."
                dims_print={"Protikusy":mates}
            dims_print.update({f"Obálka v ose {ax}":f"{d:.3f} mm" for ax,d in zip("XYZ",dims)})
            u.update(variant=k,version="0.1.0",model=path,nazev=title,stav="vydáno podle geometrie produktu",
                dukaz="Odlišný tvar původní publikace. Vydán přesný tvar P001 s původní funkční identitou.",
                predchozi_katalogovy_tvar=orig)
            if path not in published:
                published[path]={**{k:u[k] for k in ("article_id","variant","version","model","nazev")},
                    "reprezentant":parts,"rozhrani":interface,"koty":dims_print,"material":mat,"vyroba":make}
        else:raise ValueError((pid,i,parts))
    return units

if __name__=="__main__":main()
