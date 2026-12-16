"""Join per-rail metrology to the results of the 21-pose interference study."""
import hashlib
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def read(name):
    return json.loads((HERE/name).read_text(encoding="utf-8-sig"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summary(code, geometry, test, hardware):
    poses=[p["varianty"][code] for p in test["polohy"]]
    records=[r for r in geometry if r["varianta"]==code]
    new={tuple(t) for p in poses for t in p["nove_pruniky"]}
    lost={tuple(t) for p in poses for t in p["ztracene_dotyky_objimek"]}
    # A and D may share source mesh imperfections. Only additional defects would exclude a trial.
    inventory={ (r["segment"],r["strana"]):r for r in test["nosniky"].values() if r["varianta"]==code}
    topological_error=any(r["komponenty_a_nemanifold_hrany"] != [1,0] or
        r["nove_samopruniky_mimo_puvodni_trojice"] for r in inventory.values())
    clamp_delta=max(abs(measure["mm"]-p["varianty"]["A"]["objimky"][name]["mm"])
                    for p in test["polohy"] for name,measure in p["varianty"][code]["objimky"].items())
    endpoint_error=max(v["max_vzdal_simulovaneho_povrchu_mm"] for r in inventory.values() for v in r["konce"].values())
    minimum=min((p["nejmensi_vule"]["mm"],idx,p["nejmensi_vule"]["nosnik"],p["nejmensi_vule"]["protikus"])
                for idx,p in enumerate(poses))
    m=[r["metriky"] for r in records]
    compatible_seat=clamp_delta<.01
    if code=="C":
        compatible_seat=(test["uchyty_C"]["splneno"] and
            all(min(station["stranove_vule_tvaroveho_sedla_na_ose_mm"])>0 and
                sum(station["stranove_vule_tvaroveho_sedla_na_ose_mm"])<.44 for station in hardware["stanice"]) and
            not any(r["pruniky"] for r in hardware["demontaz"]))
    return dict(varianta=code,pocet_poloh=len(poses),pocet_novych_paru_pruniku=len(new),nove_pary=sorted(new),
        pocet_poloh_s_novym_prunikem=sum(bool(p["nove_pruniky"]) for p in poses),
        pocet_ztracenych_kontaktu_objimek=len(lost),ztracene_kontakty_objimek=sorted(lost),
        min_vule_mm=round(minimum[0],5),nejblizsi_par_a_index_polohy=minimum[1:],max_chyba_konce_mm=round(endpoint_error,6),
        max_zmena_vule_objimek_mm=round(clamp_delta,6),nove_vady_site=topological_error,
        samopruniky_jednotlivych_siti={k[0]+" "+k[1]:v["samopruniky_spolecny_pocatek"] for k,v in inventory.items()},
        nejhorsi_excentricita_mm=max(r["proxy_excentricity_vuci_spojnici_stredu_kloubu_mm"] for r in m),
        prumer_abs_krivosti_deg=mean(r["absolutni_krivost_deg"] for r in m),soucet_delek_mm=sum(r["delka_mm"] for r in m),
        nejvetsi_rozpeti_stanic_mm=max(r["rozpeti_stanic_mm"] for r in records),
        splnuje_relativni_geometricke_podminky=(not new and not lost and not topological_error and endpoint_error<.01 and compatible_seat))


def main():
    dataset=read("geometrie.json")
    records=dataset["nosniky"]
    test=read("kontrola.json")
    hardware=read("uchyty-c-mereni.json")
    assert len(test["polohy"])==21 and sha(HERE/"studie.blend")==test["studie_sha256"]
    assert hardware["zdroj_studie_sha256"]==test["studie_sha256"]
    assert sha(ROOT/"product/michal-havelec-0.8.0/design/zdroje/pred-prevzetim-c/sestava.blend")==dataset["zdroj_sha256"]
    assert sha(ROOT/"design/hlavni-model/osazena-strana.blend")==dataset["hlavni_model_sha256"]
    summaries={c:summary(c,records,test,hardware) for c in "ABCD"}
    feasible=[r for r in summaries.values() if r["splnuje_relativni_geometricke_podminky"]]
    best=min(feasible,key=lambda r:(round(r["nejhorsi_excentricita_mm"],1),r["prumer_abs_krivosti_deg"],
                                     r["soucet_delek_mm"],r["nejvetsi_rozpeti_stanic_mm"]))["varianta"]
    nominal=[]
    for seg in ("stehno","holen"):
        grp=[r for r in records if r["varianta"]==best and r["segment"]==seg]
        target=mean(s["vzdalenost_mm"] for r in grp for s in r["stanice"])
        for r in grp:
            for s in r["stanice"]:
                shift=target-s["vzdalenost_mm"]
                nominal.append(dict(segment=seg,strana=r["strana"],stanice=s["nazev"],navrzeny_osovy_nominal_mm=round(target,3),
                    aktualni_vzdalenost_os_mm=s["vzdalenost_mm"],posun_stredu_ok_mm=round(shift,3),
                    navrzene_prime_vylozeni_od_povrchu_mm=round(s["od_povrchu_po_stred_ok_mm"]+shift,3),
                    aktualni_prime_vylozeni_od_povrchu_mm=s["od_povrchu_po_stred_ok_mm"]))
    obj=dict(datum="2026-12-15",zdroj_sha256=dataset["zdroj_sha256"],hlavni_model_sha256=dataset["hlavni_model_sha256"],
        studie_sha256=test["studie_sha256"],konfigurace=summaries,napojeni_nad_kolenem=test["napojeni_nad_kolenem"],doporuceni=dict(varianta=best,
        kriteria="Vůči A žádné nové nepovolené kolizní páry, ztracené dotyky objímek ani nové vady sítě. Chyba konce pod 0,01 mm. U převzatých objímek odchylka vůle pod 0,01 mm. U nových C kladná vůle obou tvarových ploch, v součtu menší než otevření dělené objímky 0,44 mm, volný servis, obě oka a štěrbiny, všech 56 sítí a 21 poloh. Poté nejhorší geometrická excentricita, křivost, délka a rozpětí stanic."),
        osove_nominaly_a_vylozeni=nominal,nominal_overeni="C má modelované a prověřené úchyty s novými polohami ok. U A, B, D se nadále používají výchozí pozice a případné sjednocení je návrhový cíl.",
        uchyty_C=dict(pocet_dilu=56,kontrola_21_poloh=test["uchyty_C"]["splneno"],stanice=hardware["stanice"],
                      pocet_servisnich_drah=len(hardware["demontaz"]),servisni_drahy_s_prunikem=sum(bool(t["pruniky"]) for t in hardware["demontaz"])),
        nosniky=[{k:v for k,v in r.items() if k!="strednice_mm"} for r in records],
        omezeni="Zkoumaná diskrétní sada A–D v referenční CAD sestavě. Výchozí kontakty mohou být nezamýšlené. Vůle je vzorkovaný horní odhad; 21 poloh není spojitý průběh. Digitální geometrie bez zatížení a bez lidského těla.")
    (HERE/"vysledky.json").write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    n=lambda value,d=2:f"{value:.{d}f}".replace(".",",")
    doc=["# Porovnání tras nosníků", "",f"Pro další geometrii vychází mezi čtyřmi konfiguracemi **{best}**. Pořadí vychází z kontrol v relativním porovnání s A. Výchozí sestava má kontakty mezi pohony, spojovacími prvky a nosníky.", "",
         "| Varianta | Nové dvojice průniků / pózy s novým průnikem | Max. změna vůle čelistí [mm] | Nejmenší měřená kladná vůle [mm] | Největší vzdálenost od spojnice kloubů [mm] |",
         "|---|---:|---:|---:|---:|"]
    for c,r in summaries.items():
        doc.append(f"| {c} | {r['pocet_novych_paru_pruniku']} / {r['pocet_poloh_s_novym_prunikem']} | {n(r['max_zmena_vule_objimek_mm'],4)} | {n(r['min_vule_mm'],4)} | {n(r['nejhorsi_excentricita_mm'])} |")
    doc += ["","Vůle je minimum kladných hodnot mimo kontakty klasifikované do 0,01 mm. Přesná dvojice a index pózy jsou u každé varianty ve výsledcích. Zdrojová A je srovnávací reference. Její sloupec nových průniků je z definice nulový.", "",
        "## Střednice levých a pravých nosníků","","| Varianta | Segment | Strana | Délka / navíc proti tětivě [mm] | Max / RMS od tětivy [mm] | Celkové natočení [°] | Min. poloměr [mm] | Počet změn ohybu XZ / YZ | Objemová proxy [cm³] |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in records:
        m=r["metriky"]
        c=m["zmeny_znamenka"]
        doc.append(f"| {r['varianta']} | {r['segment']} | {r['strana']} | {n(m['delka_mm'])} / {n(m['prodlouzeni_mm'])} | {n(m['max_odstup_mm'])} / {n(m['rms_odstup_mm'])} | {n(m['absolutni_krivost_deg'])} | {n(m['min_polomer_mm'])} | {c['celni_XZ']} / {c['bocni_YZ']} | {n(r['objemova_proxy_mm3']/1000)} |")
    doc += ["","Objemová proxy násobí plochu jednoho referenčního řezu délkou střednice. Skutečný objem kompletního dílu včetně obou přípojek je uveden zvlášť. Posun celých vodorovných řezů téměř zachovává objem modelu. Hmotnost v kg by vyžadovala hustotu materiálu. Úhly a délky koncových přechodů, maximální křivost a rozpětí i směrodatná odchylka stanic jsou v [tabulkových datech](vysledky.json).", "",
        "## Společná vzdálenost a potřebná přímá vyložení","",
        "| Segment | Strana | Stanice | Dnes osa / povrch [mm] | Společná osová vzdálenost [mm] | Posun středu ok [mm] | Nové přímé vyložení od povrchu [mm] |",
        "|---|---|---|---:|---:|---:|---:|"]
    for r in nominal:
        doc.append(f"| {r['segment']} | {r['strana']} | {r['stanice']} | {n(r['aktualni_vzdalenost_os_mm'])} / {n(r['aktualni_prime_vylozeni_od_povrchu_mm'])} | {n(r['navrzeny_osovy_nominal_mm'])} | {n(r['posun_stredu_ok_mm'])} | {n(r['navrzene_prime_vylozeni_od_povrchu_mm'])} |")
    doc+=["","Kladná hodnota posouvá střed ok od nosníku po stávající spojnici. Přímé vyložení sahá od povrchu nosníku ke středu mezi oky. Ve variantě C jsou polohy obou ok, dvojice ramen, tvarová sedla a dvě průchozí páskové štěrbiny modelované ve všech osmi stanicích. CAD vyložení od osy je 32 mm na stehně a 24 mm na holeni. [Kusovník a parametry](uchyty-c.md) · [Měření skutečných sítí](uchyty-c-mereni.json).", "",
        "Zdroj tvoří osobní produkt P001 0.8.0. Ověřeno 15. 12. 2026 v Blenderu 5.2.0. [Výsledky všech variant](vysledky.json) · [Test 21 poloh](kontrola.json) · [Souřadnice střednic](geometrie.json).",""]
    (HERE/"varianty.md").write_text("\n".join(doc),encoding="utf-8")


if __name__=="__main__":
    main()
