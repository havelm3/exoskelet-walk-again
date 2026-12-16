"""Zkontroluje pokrytí všech instancí, životní cyklus, odkazy, sestavy a obsah výsledných tiskovin."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import subprocess
import struct
from urllib.parse import unquote
try:
    from PIL import Image
except ModuleNotFoundError:
    Image = None
try:
    import pypdfium2 as pdfium
except ModuleNotFoundError:
    pdfium = None
from mapovat import OUT, ROOT, PRODUCT, read, write, folder

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def local_links(path):
    for url in re.findall(r'\[[^\]]*\]\(([^)]+)\)',path.read_text(encoding="utf-8-sig")):
        url=unquote(url.split("#")[0]).strip("<>")
        if url and "://" not in url and not url.startswith("mailto:"):
            if (path.parent/url).resolve()!=(OUT/"overeni.json"):
                assert (path.parent/url).exists(),(path,url)
def verify():
    m=read(OUT/"mapovani.json");g=read(OUT/"geometrie.json");f=read(OUT/"fyzicke.json")
    catalog=ROOT/"completation";family_dirs=list(catalog.glob("[0-9][0-9][0-9]_*"))
    ids=[p.name[:3] for p in family_dirs];assert len(ids)==len(set(ids))==100
    models=m["fyzicke_pozice"];names={n for x in models for n in x["site"]};units={u["physical_id"]:u for u in models}
    assert len(names)==sum(len(u["site"]) for u in models)==528 and len(units)==len(models)==343
    assert {q["objekt"] for q in g["pozice"]}==names and set(units)==set(f["fyzicke_pozice"])
    sourcehash=digest(PRODUCT/"sestava.blend");assert sourcehash==m["produkt_sha256"]==g["zdroje"]["produkt"]["sha256"]
    mainhash=digest(ROOT/"design/hlavni-model/osazena-strana.blend"); assert mainhash=="e75333a885a45a74022a6976522a6e361b3b9f1c76cc518a3c48954f5a842de6"
    for src in g["zdroje"].values():assert digest(ROOT/src["soubor"])==src["sha256"]
    for row in g["katalog"]:assert digest(ROOT/row["model"])==row["model_sha256"]
    cards={row["model"]:row for row in m["vydani"]};assert len(cards)==len(m["vydani"])
    for u in models:
        mod=ROOT/u["model"];assert mod.is_file() and (ROOT/u["zdroj"]).is_file() and u["dukaz"]
        assert mod.relative_to(catalog).parts[0][:3]==u["article_id"]
        if u["model"] in cards:
            row=cards[u["model"]];rep=next(x for x in models if x["site"]==row["reprezentant"])
            cur=f["fyzicke_pozice"][u["physical_id"]];ref=f["fyzicke_pozice"][rep["physical_id"]]
            assert cur["shodny_reprezentant"]==ref["shodny_reprezentant"],(u,rep)
    archive=read(OUT/"nahrady.json")
    old={r["model"] for r in archive["deprecated"]};current={u["model"] for u in models};assert not (old & current)
    for r in archive["deprecated"]:
        assert (ROOT/r["model"]).exists() and r["evidence"] and r["replacement"] and r["status"]=="DEPRECATED"
        assert {k["model"] for k in r["replacement"]}<=current
        family_rows=read(folder(r["article_id"])/"status-p001.json")["entries"]
        assert r in family_rows
    comp=read(PRODUCT/"composer.json");counters=Counter(u["model"] for u in models)
    distinct=Counter({(PRODUCT/c["model"]).resolve().relative_to(ROOT).as_posix():c["quantity"] for c in comp["components"]})
    assert distinct==counters and sum(c["mesh_count"] for c in comp["components"])==528
    audit=read(PRODUCT/"audit-katalogu.json");assert audit["mapovani_sha256"]==digest(OUT/"mapovani.json")
    assert audit["geometricky_audit_sha256"]==digest(OUT/"geometrie.json")
    audit_pos={r["objekt"]:r for r in audit["pozice"]};raw={r["dil"]:r for r in read(PRODUCT/"seznam-dilu.json")}
    assert set(raw)==set(audit_pos)==names
    for n,r in raw.items():assert r["physical_id"]==audit_pos[n]["physical_id"] and r["model"]==audit_pos[n]["model"]
    docs=[OUT/"README.md",catalog/"README.md"];photos=[];pdfs=[]
    for row in cards.values():
        d=(ROOT/row["model"]).parent;docs.append(d/"popis.md");photos.append(d/"umisteni.png");pdfs.append(d/"vykres.pdf")
        for edge in row.get("compatible_with",[]):assert edge in read(folder(row["article_id"])/"compatibility.json")["compatible_with"]
    for assembly,count,mesh_count in (("007",60,60),("008",12,20)):
        d=next(catalog.glob(f"sestava-{assembly}-*"))/"0.1.0"
        composer=read(d/"composer.json");qa=read(d/"overeni.json")
        assert qa["pocet_siti"]==mesh_count and qa["fyzicke_kusy"]==count==sum(c["quantity"] for c in composer["components"])
        assert qa["sestava_sha256"]==digest(d/"sestava.blend") and len(qa["unikatni_pozice"])==count
        assert set(qa["unikatni_pozice"])<=set(units)
        for c in composer["components"]:assert (d/c["model"]).resolve().relative_to(ROOT).as_posix() in current
        docs.extend([d/"README.md",d/"kusovnik.md",d/"manual.md"]);pdfs.append(d/"manual.pdf");photos.extend([d/"umisteni.png",d/"rozpad.png"])
    for doc in docs:local_links(doc)
    for photo in photos:
        if Image is not None:
            with Image.open(photo) as im:
                assert im.width>=500 and im.height>=400 and max(b-a for a,b in im.convert("RGB").resize((100,100)).getextrema())>=30,photo
        else:
            raw=photo.read_bytes();assert raw[:8]==b"\x89PNG\r\n\x1a\n" and raw[12:16]==b"IHDR",photo
            width,height=struct.unpack(">II",raw[16:24]);assert width>=500 and height>=400 and len(raw)>1000,photo
    pages=0
    for p in pdfs:
        if pdfium is not None:
            with pdfium.PdfDocument(str(p)) as doc:
                assert len(doc)>=1
                for pg in doc:
                    bitmap=pg.render(scale=.38)
                    if Image is not None:
                        pixels=bitmap.to_pil().convert("L");extrema=pixels.getextrema()
                    else:
                        pixels=bitmap.to_numpy();extrema=(int(pixels.min()),int(pixels.max()))
                    assert extrema[1]-extrema[0]>80,p
                    pages+=1
        else:
            info=subprocess.check_output(["pdfinfo",str(p)],text=True,encoding="utf-8",errors="replace")
            match=re.search(r"(?m)^Pages:\s+(\d+)",info);assert match and int(match.group(1))>=1,p
            assert p.read_bytes()[:5]==b"%PDF-" and p.stat().st_size>1000,p
            pages+=int(match.group(1))
    base_paths=set(subprocess.check_output(["git","ls-tree","-r","--name-only",g["vychozi_commit_katalogu"],"completation"],cwd=ROOT).decode().splitlines())
    relevant=set([catalog/"README.md"])
    relevant.update(x for x in OUT.glob("*") if x.is_file() and not x.name.startswith("."))
    relevant.add(OUT/"overeni.json")
    for row in cards.values():
        d=(ROOT/row["model"]).parent;relevant.update(d/f for f in ("popis.md","model.blend","umisteni.png","vykres.pdf"))
        fam=folder(row["article_id"]);relevant.update((fam/"README.md",fam/"compatibility.json"))
    for r in archive["deprecated"]:
        fam=folder(r["article_id"]);d=(ROOT/r["model"]).parent
        relevant.update((fam/"status-p001.json",fam/"README.md",d/("popis.md" if (d/"popis.md").exists() else "README.md")))
    for a in ("007","008"):relevant.update(x for x in next(catalog.glob("sestava-"+a+"-*")).rglob("*") if x.is_file())
    new=sorted({x.relative_to(ROOT).as_posix() for x in relevant if x.is_file() or x==OUT/"overeni.json"}-base_paths)
    new+=sorted((PRODUCT/k).relative_to(ROOT).as_posix() for k in ("audit-katalogu.json","integrovat-katalog.py"))
    doc=dict(datum="2026-12-16",fyzicke_kusy=len(models),site=len(names),varianty=len(counters),artikly=len(set(u["article_id"] for u in models)),
             katalog_pred_auditem=len(g["katalog"]),vydane_varianty=len(cards),deprecated_varianty=len(old),vykresy_a_manualy=len(pdfs),
             rastrované_strany=pages,overene_png=len(photos),sha256_produktu=sourcehash,sha256_hlavniho_modelu=mainhash,
             nove_soubory=len(new),soubory=new,stav="splněno")
    write(OUT/"overeni.json",doc);print({k:v for k,v in doc.items() if k!="soubory"})
if __name__=="__main__":verify()
