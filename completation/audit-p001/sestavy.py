"""Z aktuální mapy vytvoří dvě oboustranné montážní publikace. Spuštění a zdroj v README."""
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent
CAT = OUT.parent
ROOT = CAT.parent
PRODUCT = ROOT / "product/michal-havelec-0.8.0/sestava.blend"
CONFIG = {
    "007": ("nosniky-a-uchyty-manzet-p001", "Nosníky a úchyty manžet P001", {"013","016","017","095","096","097","098"},
            "Do kloubových rozhraní usadit oba nosníky C. Umístit vždy dvě sedlové vidlice na segment. Přiložit příslušnou vnější čelist a vložit oba příčné M4. Do obou konců vidlice zasunout kazetu a zajistit ji dvěma svislými M4.",
            "Před sejmutím kazety uvolnit oba svislé M4. Pro sejmutí celého úchytu dále povolit oba svěrné M4. Měkké manžety a montážní momenty jsou otevřené.",
            "case_study/nosne-casti-p001/0.1.0/README.md"),
    "008": ("prime-bederni-kotvy-p001", "Přímé bederní kotvy P001", {"045","047","099"},
            "Přiložit nosič k pevné straně příslušné kyčle. Patku přímé kotvy připojit čtyřmi šrouby M4 s roztečí 14 × 10 mm. V pracovní drážce usadit dvě původní kladky vozíku pásu podle produktového modelu.",
            "Pro vyjmutí vozíku oddělit jeho kladky. Pro demontáž kotvy uvolnit čtyři M4 na každé straně. Kladky, vozík, patky pásu a kyčelní ložiska jsou v navazujících skupinách produktu.",
            "case_study/prime-uchyceni-pasu-kycel-p001/0.2.0/README.md")}
def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,data):
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def relative(p,d):
    return Path(os.path.relpath(p,d)).as_posix()
def export():
    import bpy
    from mathutils import Vector, Matrix
    mapping=read(OUT/"mapovani.json")
    assert hashlib.sha256(PRODUCT.read_bytes()).hexdigest()==mapping["produkt_sha256"]
    for i,(slug,title,ids,assembly,service,source) in CONFIG.items():
        dest=CAT/f"sestava-{i}-{slug}-s08"/"0.1.0";dest.mkdir(parents=True,exist_ok=True)
        units=[u for u in mapping["fyzicke_pozice"] if u["article_id"] in ids]
        assert len(units)==(60 if i=="007" else 12)
        bpy.ops.wm.open_mainfile(filepath=str(PRODUCT));scene=bpy.context.scene
        geometries={}
        for u in units:
            geom=[]
            for n in u["site"]:
                original=scene.objects[n]
                mesh=original.data.copy()
                mesh.transform(original.matrix_world)
                mesh.materials.clear()
                geom.append((n,mesh.copy(),tuple(original.color)))
            geometries[u["physical_id"]]=geom
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o,do_unlink=True)
        for col in list(bpy.data.collections):
            bpy.data.collections.remove(col)
        scene.animation_data_clear();scene.name=title
        scene.world=scene.world or bpy.data.worlds.new("Studiové světlo");scene.world.color=(.4,.4,.4)
        control=bpy.data.objects.new("Montážní rozpad",None)
        scene.collection.objects.link(control);control["Rozpad"]=0.
        control.id_properties_ui("Rozpad").update(min=0.,max=1.,description="Plynulý přechod od montáže k servisnímu rozpadu.")
        control.empty_display_size=.01
        parts=[]
        for u in units:
            a=u["article_id"];s=1 if u["strana"]=="X+" else -1
            r=u["site"][0].lower()
            dx={"013":0,"095":0,"096":.025,"097":.075,"098":-.050,"016":.120,"017":-.050,
                "045":0,"099":.070,"047":.13}[a]
            dy=(.025 if "zadní" in r or "-933" in r else -.025) if a in ("016","017","047") else 0
            dz=.040 if a=="017" else 0
            for n,mesh,color in geometries[u["physical_id"]]:
                ob=bpy.data.objects.new(n,mesh);scene.collection.objects.link(ob);ob.color=color
                ob["Artikl"]=a;ob["Varianta"]=u["variant"];ob["Revize"]=u["version"];ob["Montážní pozice"]=u["physical_id"]
                for axis,shift in enumerate((s*dx,dy,dz)):
                    if shift:
                        f=ob.driver_add("location",axis);v=f.driver.variables.new();v.name="r";v.targets[0].id=control;v.targets[0].data_path='["Rozpad"]';f.driver.expression=f"{shift:g}*r"
                parts.append(ob)
        exp=60 if i=="007" else 20
        assert len(parts)==exp
        bpy.context.view_layer.update()
        view=Vector((.79,-1,.36 if i=="007" else .62)).normalized();quat=(-view).to_track_quat("-Z","Y")
        def bounds():
            corners=[o.matrix_world@Vector(c) for o in parts for c in o.bound_box]
            coords=[quat.inverted()@v for v in corners]
            lo=Vector([min(v[j] for v in coords) for j in range(3)]);hi=Vector([max(v[j] for v in coords) for j in range(3)])
            return quat@((lo+hi)/2),max(hi.x-lo.x,(hi.y-lo.y)*1.25)*1.13
        center,scale=bounds()
        scene.unit_settings.system="METRIC";scene.unit_settings.length_unit="MILLIMETERS"
        for scr in bpy.data.screens:
            for area in scr.areas:
                if area.type=="VIEW_3D":
                    sp=area.spaces.active;sp.region_3d.view_rotation=quat;sp.region_3d.view_location=center;sp.region_3d.view_distance=scale*1.35;sp.region_3d.view_perspective="ORTHO";sp.overlay.show_overlays=False;sp.shading.color_type="OBJECT"
        scene["Zdroj SHA256"]=mapping["produkt_sha256"]
        bpy.context.preferences.filepaths.save_version=0;bpy.data.orphans_purge(do_recursive=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(dest/"sestava.blend"),compress=True)
        cam=bpy.data.cameras.new("Náhled");o=bpy.data.objects.new("Náhled",cam);scene.collection.objects.link(o);scene.camera=o;cam.type="ORTHO"
        scene.render.engine="BLENDER_WORKBENCH";scene.display.shading.light="STUDIO";scene.display.shading.color_type="OBJECT"
        scene.display.shading.background_type="WORLD";scene.world.color=(.80,.84,.86)
        scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.display.shading.cavity_type="WORLD"
        scene.render.resolution_x=1200;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.film_transparent=False
        scene.render.image_settings.file_format="PNG"
        for value,file in [(0.,"umisteni.png"),(1.,"rozpad.png")]:
            control["Rozpad"]=value;control.update_tag();bpy.context.view_layer.update()
            center,scale=bounds();o.rotation_euler=quat.to_euler();o.location=center+view*2;cam.ortho_scale=scale
            scene.render.filepath=str(dest/file);bpy.ops.render.render(write_still=True)
        bpy.ops.wm.open_mainfile(filepath=str(dest/"sestava.blend"))
        loaded={o.name:o for o in bpy.context.scene.objects if o.type=="MESH"}
        assert set(loaded)=={n for u in units for n in u["site"]} and all(o.location.length<1e-8 for o in loaded.values())
        ct=bpy.context.scene.objects["Montážní rozpad"];ct["Rozpad"]=1.;ct.update_tag();bpy.context.view_layer.update()
        displaced=sum(o.location.length>.000001 for o in loaded.values())
        assert displaced>0
        components=[]
        for model,count in sorted(Counter(u["model"] for u in units).items()):
            group=[u for u in units if u["model"]==model];u=group[0]
            components.append(dict(article_id=u["article_id"],variant=u["variant"],version=u["version"],name=u["nazev"],quantity=count,
                left=sum(u["strana"]=="X+" for u in group),right=sum(u["strana"]=="X−" for u in group),center=0,model=relative(ROOT/model,dest)))
        write(dest/"composer.json",dict(schema_version=1,assembly_id=i,assembly=dest.parent.name,version="0.1.0",scope="P001",total_quantity=len(units),components=components))
        write(dest/"overeni.json",dict(datum="2026-12-16",zdroj_sha256=mapping["produkt_sha256"],sestava_sha256=hashlib.sha256((dest/"sestava.blend").read_bytes()).hexdigest(),
            fyzicke_kusy=len(units),pocet_siti=exp,unikatni_pozice=[u["physical_id"] for u in units],rozpad_pohyblive_site=displaced,
            nezavisle_otevren_neutral=True,zdroj=source))
        table="| Artikl | Varianta | Revize | Ks |\n|---|---|---|---:|\n"+"\n".join(f"| [ART{r['article_id']}]({r['model']}) | {r['variant']} | {r['version']} | {r['quantity']} |" for r in components)
        (dest/"kusovnik.md").write_text(f"# Kusovník · {title}\n\n{len(units)} fyzických kusů, {exp} CAD sítí.\n\n"+table+"\n",encoding="utf-8")
        (dest/"manual.md").write_text(f"# {title} · montáž a demontáž\n\n{assembly}\n\n{service}\n\nVe scéně lze měnit vlastnost **Rozpad** od 0 do 1. Geometrie produktu byla převzata v neutrálu dne 16. 12. 2026. Utahovací momenty a životnost čekají na ověření.\n",encoding="utf-8")
        (dest/"README.md").write_text(f"# {title} · 0.1.0\n\nOboustranná sestava P001 má {len(units)} fyzických kusů v {exp} sítích. Zdroj 16. 12. 2026. [Studie]({relative(ROOT/source,dest)}) · [audit produktu]({relative(OUT/'README.md',dest)}).\n\n[Montážní model](sestava.blend) · [Poloha](umisteni.png) · [Rozpad](rozpad.png) · [Kusovník](kusovnik.md) · [Montáž](manual.md) · [Tisk](manual.pdf) · [Composer](composer.json) · [Kontrola](overeni.json).\n",encoding="utf-8")
        (dest.parent/"README.md").write_text(f"# {title}\n\n[Revize 0.1.0](0.1.0/README.md) pro P001 ze 16. 12. 2026.\n",encoding="utf-8")

def manuals():
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image
    pdfmetrics.registerFont(TTFont("Montaz","C:/Windows/Fonts/arial.ttf"))
    for i,(slug,title,ids,assembly,service,source) in CONFIG.items():
        dir=CAT/f"sestava-{i}-{slug}-s08"/"0.1.0"
        style=ParagraphStyle("Telo",fontName="Montaz",fontSize=11,leading=16)
        heading=ParagraphStyle("H",parent=style,fontSize=20,leading=26,textColor=colors.HexColor("#153c43"))
        pdf=SimpleDocTemplate(str(dir/"manual.pdf"),title=title)
        pdf.build([Paragraph(title,heading),Paragraph("Montážní sestava "+i+" · Revize 0.1.0 · 16. 12. 2026",style),Spacer(1,14),
                   Paragraph(assembly,style),Spacer(1,10),Paragraph(service,style),Image(str(dir/"rozpad.png"),370,296),Paragraph("Modelový rozpad při plném vysunutí. Rozložení slouží k identifikaci součástí. Vůle, momenty a provedení spoje musí potvrdit zkouška.",style)])
if __name__=="__main__":
    if "--manualy" in sys.argv:manuals()
    else:export()

