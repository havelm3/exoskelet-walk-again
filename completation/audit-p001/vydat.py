"""Vydání katalogových podkladů z mapovani.json. Běžný Python spouští Blender na pozadí."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from collections import defaultdict
from datetime import date

HERE = Path(__file__).resolve().parent
CATALOG = HERE.parent
ROOT = CATALOG.parent
PRODUCT = ROOT / "product/michal-havelec-0.8.0/sestava.blend"
MARKER = "<!-- Zdroj: completation/audit-p001/vydat.py -->"
FONT = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
VIEWS = [
    ("celo", "Čelně", (0, -1, 0), 0, 2),
    ("bok", "Z boku", (1, 0, 0), 1, 2),
    ("shora", "Shora", (0, 0, 1), 0, 1),
]


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8")


def phrase(value):
    if isinstance(value, dict):
        return " · ".join(f"{key}: {phrase(val)}" for key,val in value.items())
    if isinstance(value, (list, tuple)):
        return " · ".join(phrase(item) for item in value)
    return str(value)


def mm(value):
    return f"{value:.2f}".replace(".", ",")


def target(row):
    path = (ROOT / row["model"]).resolve()
    rel = path.relative_to(CATALOG)
    if path.name != "model.blend" or not rel.parts[0].startswith(row["article_id"]+"_"):
        raise ValueError(f"Nesoulad ID/cesty: {path}")
    return path.parent, CATALOG / rel.parts[0]


def prepare(mapping, selected):
    records = [r for r in mapping["vydani"] if not selected or r["article_id"] in selected]
    if not records:
        raise ValueError("Výběr vydání je prázdný.")
    outputs = set()
    by_name = {r["objekt"]:r for r in mapping["pozice"]}
    for row in records:
        folder, _ = target(row)
        if folder in outputs:
            raise ValueError(f"Duplicitní vydání {folder}")
        outputs.add(folder)
        sources = row["reprezentant"]
        if not sources or len(set(sources)) != len(sources):
            raise ValueError(f"Chybné zdrojové sítě: {sources}")
        if len({by_name[n]["physical_id"] for n in sources}) != 1:
            raise ValueError(f"Reprezentant obsahuje více fyzických dílů: {sources}")
        physical_id = by_name[sources[0]]["physical_id"]
        actual = {name for name,r in by_name.items() if r["physical_id"] == physical_id}
        if set(sources) != actual:
            raise ValueError(f"Neúplný fyzický díl {physical_id}: {actual ^ set(sources)}")
        for n in sources:
            if any(row[k] != by_name[n][k] for k in ("article_id","variant","version","model")):
                raise ValueError(f"Nesouhlas vydání a pozice {n}")
        if any((folder/f).exists() for f in ("model.blend","popis.md","vykres.pdf","umisteni.png")):
            doc = folder/"popis.md"
            if not doc.exists() or MARKER not in doc.read_text(encoding="utf-8-sig"):
                raise FileExistsError(f"Cesta patří předchozímu katalogovému vydání: {folder}")
    return records


def blender_stage(work):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector

    records = read(work/"vydani.json")
    bpy.ops.wm.open_mainfile(filepath=str(PRODUCT))
    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()
    meshes = {o.name:o for o in scene.objects if o.type == "MESH"}
    vertices = {}
    for name,obj in meshes.items():
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        values = np.empty(len(mesh.vertices)*3, dtype=np.float32)
        mesh.vertices.foreach_get("co", values)
        matrix = np.asarray(evaluated.matrix_world)
        vertices[name] = values.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3]
        evaluated.to_mesh_clear()
        obj.color = (.62,.68,.71,1)
    camera_data = bpy.data.cameras.new("Katalog")
    camera = bpy.data.objects.new(camera_data.name,camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera_data.type = "ORTHO"
    camera_data.clip_start = .00001
    camera_data.clip_end = 10
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.film_transparent = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.display.shading.color_type = "OBJECT"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "BOTH"
    scene.view_settings.view_transform = "Standard"
    all_names = set(meshes)
    visible = None

    def render(path, names, eye, points, width, height, margin):
        nonlocal visible
        wanted = set(names)
        for name in (all_names if visible is None else visible ^ wanted):
            meshes[name].hide_render = name not in wanted
        visible = wanted
        axis = Vector(eye).normalized()
        rotation = (-axis).to_track_quat("-Z","Y")
        if tuple(eye) == (0,0,1):
            rotation = Matrix.Identity(3).to_quaternion()
        basis = np.asarray(rotation.to_matrix())
        xy = points @ basis
        low, high = xy.min(0), xy.max(0)
        center = (low+high)/2
        scale = max((high[0]-low[0])*max(1,height/width),
                    (high[1]-low[1])*max(1,width/height), .00001)*margin
        camera.rotation_euler = rotation.to_euler()
        camera.location = Vector(basis @ center)+axis*2
        camera_data.ortho_scale = scale
        scene.render.resolution_x,scene.render.resolution_y = width,height
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        return basis,center,scale/max(width,height)

    view_axis = (.75,-1.7,.37)
    full_points = np.concatenate(list(vertices.values()))
    basis, center, mpp = render(work/"sestava.png",all_names,view_axis,full_points,520,720,1.10)
    for i,row in enumerate(records):
        folder = work/str(i)
        folder.mkdir()
        names = row["reprezentant"]
        pts = np.concatenate([vertices[n] for n in names])
        low, high = pts.min(0),pts.max(0)
        mid = (low+high)/2
        for part_index,source_name in enumerate(names):
            obj = meshes[source_name].evaluated_get(depsgraph)
            mesh = obj.to_mesh()
            loops=np.empty(len(mesh.loops),dtype=np.int32)
            mesh.loops.foreach_get("vertex_index",loops)
            sizes=np.empty(len(mesh.polygons),dtype=np.int32)
            mesh.polygons.foreach_get("loop_total",sizes)
            edges=np.empty(len(mesh.edges)*2,dtype=np.int32)
            mesh.edges.foreach_get("vertices",edges)
            smooth=np.empty(len(sizes),dtype=bool)
            mesh.polygons.foreach_get("use_smooth",smooth)
            materials=np.empty(len(sizes),dtype=np.int32)
            mesh.polygons.foreach_get("material_index",materials)
            palette=[(m.name,list(m.diffuse_color)) if m else ("CAD",[.5,.5,.5,1]) for m in mesh.materials]
            np.savez(folder/f"sit-{part_index}.npz",xyz=vertices[source_name]-mid,loops=loops,sizes=sizes,
                     edges=edges.reshape(-1,2),smooth=smooth,materials=materials)
            write_json(folder/f"barvy-{part_index}.json",palette)
            obj.to_mesh_clear()
        bounds_mm = (1000*(high-low)).tolist()
        for name in names:
            meshes[name].color=(.26,.40,.48,1)
        for key,_,eye,_,_ in VIEWS:
            render(folder/(key+".png"),names,eye,pts,680,440,1.08)
        for name in names:
            meshes[name].color=(.93,.32,.045,1)
        local_eye = (view_axis[0] if mid[0] >= 0 else -view_axis[0],view_axis[1],view_axis[2])
        # Include adjacent components in a local window of at least 40 mm.
        half = np.maximum((high-low)*.13,.020)
        frame = np.array([mid + (point-mid)*1.25 for point in pts])
        frame = np.vstack([frame,mid-half,mid+half])
        render(folder/"okoli.png",all_names,local_eye,frame,670,550,1.20)
        render(folder/"zvyrazneni.png",names,local_eye,frame,670,550,1.20)
        offset=(pts@basis-center)/mpp
        bounds_px=[260+offset[:,0].min(),360-offset[:,1].max(),260+offset[:,0].max(),360-offset[:,1].min()]
        write_json(folder/"mereni.json",{"obrys_mm":bounds_mm,"poloha_mm":(1000*mid).tolist(),"okno":list(map(float,bounds_px))})
        for name in names:
            meshes[name].color=(.62,.68,.71,1)
        print(f"Model {i+1}/{len(records)} ART{row['article_id']} {row['variant']}",flush=True)

    # Standalone product files use ordinary Blender save/open, with a retained viewport.
    for i,row in enumerate(records):
        folder=work/str(i)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        part_scene=bpy.context.scene
        part_scene.name=f"ART{row['article_id']} {row['variant'] or ''}"
        part_scene.unit_settings.system="METRIC"
        part_scene.unit_settings.length_unit="MILLIMETERS"
        part_scene.unit_settings.scale_length=1
        part_scene["ID artiklu"]=row["article_id"]
        part_scene["Verze"]=row["version"]
        measure=read(folder/"mereni.json")
        part_scene["Referenční počátek v P001 [mm]"]=measure["poloha_mm"]
        materials={}
        for k,name in enumerate(row["reprezentant"]):
            with np.load(folder/f"sit-{k}.npz") as src:
                mesh=bpy.data.meshes.new(name)
                faces=np.split(src["loops"],np.cumsum(src["sizes"])[:-1]) if len(src["sizes"]) else []
                mesh.from_pydata(src["xyz"].tolist(),src["edges"].tolist(),[f.tolist() for f in faces])
                for mat_name,diffuse in read(folder/f"barvy-{k}.json"):
                    if mat_name not in materials:
                        mat=bpy.data.materials.new(mat_name)
                        mat.diffuse_color=diffuse
                        materials[mat_name]=mat
                    mesh.materials.append(materials[mat_name])
                mesh.polygons.foreach_set("use_smooth",src["smooth"])
                mesh.polygons.foreach_set("material_index",src["materials"])
                obj=bpy.data.objects.new(name,mesh)
                obj["Zdrojová síť"]=name
                part_scene.collection.objects.link(obj)
                obj.select_set(True)
                bpy.context.view_layer.objects.active=obj
        for area in bpy.context.screen.areas:
            if area.type=="VIEW_3D":
                space=area.spaces.active
                space.clip_start=.00001
                space.region_3d.view_distance=max(.005,max(measure["obrys_mm"])*.0021)
                space.region_3d.view_location=(0,0,0)
                space.overlay.show_floor=False
        path=folder/"model.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(path))
        reopened=bpy.context.scene
        if reopened.unit_settings.length_unit!="MILLIMETERS" or {o.name for o in reopened.objects} != set(row["reprezentant"]):
            raise ValueError(f"Nesouhlas uložené scény {path}")
        for k,name in enumerate(row["reprezentant"]):
            mesh=reopened.objects[name].data
            co=np.empty(len(mesh.vertices)*3,dtype=np.float32)
            mesh.vertices.foreach_get("co",co)
            loops=np.empty(len(mesh.loops),dtype=np.int32)
            mesh.loops.foreach_get("vertex_index",loops)
            with np.load(folder/f"sit-{k}.npz") as src:
                if not np.allclose(co.reshape(-1,3),src["xyz"],atol=2e-7,rtol=0) or not np.array_equal(loops,src["loops"]):
                    raise ValueError(f"Změna geometrie v uloženém modelu {name}.")


def font_path(bold=False):
    candidates = [FONT/("segoeuib.ttf" if bold else "segoeui.ttf"),
                  Path("/usr/share/fonts/truetype/dejavu")/("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")]
    return next(p for p in candidates if p.exists())


def context_image(folder,work,row):
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    measure = read(folder/"mereni.json")
    out = Image.new("RGB",(1300,950),"white")
    draw=ImageDraw.Draw(out)
    def font(n,bold=False):
        return ImageFont.truetype(str(font_path(bold)),n)
    draw.text((40,26),f"ART{row['article_id']}   {row['nazev']}",fill="#163546",font=font(31,True))
    draw.text((42,88),f"P001   /   {row['variant'] or 'základní provedení'}   /   {row['version']}",
              fill="#48616c",font=font(22))
    draw.line((40,140,1260,140),fill="#cad6dc",width=2)
    draw.text((42,170),"Poloha v sestavě",fill="#183748",font=font(24,True))
    draw.text((580,170),"Díl a okolní součásti",fill="#183748",font=font(24,True))
    with Image.open(work/"sestava.png") as base:
        out.paste(base,(22,210),base.getchannel("A"))
    x0,y0,x1,y1=measure["okno"]
    cx,cy=(x0+x1)/2+22,(y0+y1)/2+210
    dx,dy=max(7,(x1-x0)/2+4),max(7,(y1-y0)/2+4)
    draw.rectangle((cx-dx,cy-dy,cx+dx,cy+dy),outline="#cf4618",width=3)
    with Image.open(folder/"okoli.png") as base, Image.open(folder/"zvyrazneni.png") as part:
        out.paste(base,(580,265),base.getchannel("A"))
        # Through-material tint makes a concealed screw or washer locatable.
        alpha=part.getchannel("A")
        contour=alpha.filter(ImageFilter.MaxFilter(5))
        out.paste("#bd400e",(580,265,1250,815),contour)
        out.paste(part,(580,265),alpha)
    draw.text((582,856),"Oranžové zvýraznění zahrnuje i zakryté plochy dílu.",fill="#48616c",font=font(19))
    out.save(folder/"umisteni.png")


def drawing(folder,row):
    from PIL import Image
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import ImageReader, simpleSplit
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen.canvas import Canvas
    import pypdfium2 as pdfium
    for name,bold in [("P001",False),("P001B",True)]:
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name,str(font_path(bold))))
    c=Canvas(str(folder/"vykres.pdf"),pagesize=A4,pageCompression=1)
    w,h=A4
    c.setTitle(f"ART{row['article_id']} – {row['nazev']}")
    ink,muted,rule=map(colors.HexColor,("#173546","#465c68","#9caeb7"))
    ext = read(folder/"mereni.json")["obrys_mm"]

    def words(x,y,text,size=9,bold=False,color=None):
        c.setFillColor(color or ink)
        c.setFont("P001B" if bold else "P001",size)
        c.drawString(x,y,text)

    def header():
        words(35,h-39,f"ART{row['article_id']}    /    {row['variant'] or 'základní provedení'}    /    {row['version']}",12,True)
        y=h-65
        for line in simpleSplit(row["nazev"],"P001B",16,w-70):
            words(35,y,line,16,True)
            y-=20
        c.setStrokeColor(rule)
        c.line(35,y+4,w-35,y+4)
        return y-15

    def dimension(x1,y1,x2,y2,label,vertical=False):
        c.setStrokeColor(muted)
        c.setLineWidth(.48)
        c.line(x1,y1,x2,y2)
        for x,y in [(x1,y1),(x2,y2)]:
            c.line(x-2.2,y-2.2,x+2.2,y+2.2)
        c.saveState()
        c.translate((x1+x2)/2,(y1+y2)/2)
        if vertical:
            c.rotate(90)
        c.setFont("P001",8)
        text_width=pdfmetrics.stringWidth(label,"P001",8)
        c.setFillColor(colors.white)
        c.rect(-text_width/2-2,2,text_width+4,10,fill=1,stroke=0)
        c.setFillColor(ink)
        c.drawCentredString(0,4,label)
        c.restoreState()

    def footer():
        words(35,25,"P001   ·   CAD   ·   jednotky mm   ·   projekce v osách sestavy",8,color=muted)
        words(w-65,25,f"{c.getPageNumber()}",8,color=muted)
    y=header()
    for name,label,_,ax1,ax2 in VIEWS:
        with Image.open(folder/(name+".png")) as opened:
            bbox=opened.getchannel("A").getbbox()
            if bbox is None:
                raise ValueError(f"Prázdný pohled {row['model']} {name}")
            im=opened.crop(bbox)
            if im.height > 1.4*im.width:
                im=im.transpose(Image.Transpose.ROTATE_90)
                ax1,ax2=ax2,ax1
                label+=" · otočeno o 90°"
            words(38,y-4,label,10,True)
            sx=min(415/im.width,126/im.height)
            iw,ih=im.width*sx,im.height*sx
            left=(w-iw)/2
            bottom=y-84-ih/2
            c.drawImage(ImageReader(im),left,bottom,iw,ih,mask="auto")
            c.setStrokeColor(rule)
            c.setLineWidth(.4)
            for x in (left,left+iw):
                c.line(x,bottom-1,x,bottom-18)
            for z in (bottom,bottom+ih):
                c.line(left+iw+1,z,left+iw+21,z)
            dimension(left,bottom-16,left+iw,bottom-16,f"{'XYZ'[ax1]}  {mm(ext[ax1])}")
            dimension(left+iw+19,bottom,left+iw+19,bottom+ih,f"{'XYZ'[ax2]}  {mm(ext[ax2])}",True)
        y-=184
    words(35,y,"Kóty X/Y/Z udávají celkovou obálku v montážní orientaci. Měřítko pohledů je proměnné.",9,color=muted)
    words(35,y-16,"Montážní parametry a omezení jsou na následujícím listu.",9,color=muted)
    footer()
    c.showPage()
    y=header()

    def block(title,content):
        nonlocal y
        lines=simpleSplit(phrase(content),"P001",10,w-78)
        if y<95:
            footer();c.showPage();y=header()
        words(35,y,title,11,True)
        y-=17
        for line in lines:
            if y<55:
                footer();c.showPage();y=header()
            words(38,y,line,10)
            y-=14
        y-=13

    block("Montážní rozhraní",row["rozhrani"])
    for label,value in row["koty"].items():
        block(label, value)
    block("Materiál",row["material"])
    block("Výroba",row["vyroba"])
    block("Rozměrový podklad", "P001 v montážní poloze. Zdrojové sítě: "+", ".join(row["reprezentant"]))
    block("Omezení",row.get("omezeni","Tolerance, které nejsou jednotlivě stanoveny, zůstávají otevřené. Zobrazené rozměry jsou geometrie CAD."))
    footer()
    c.save()
    with pdfium.PdfDocument(str(folder/"vykres.pdf")) as doc:
        if len(doc)<2:
            raise ValueError("Chybí výkresový list.")
        for page in doc:
            bitmap=page.render(scale=.65)
            try:
                extrema=bitmap.to_pil().convert("L").getextrema()
                if extrema[0]>125:
                    raise ValueError(f"Prázdný výkres {row['model']}")
            finally:
                bitmap.close()
                page.close()


def markdown(folder,row,source_hash,verified_on):
    dest,_=target(row)
    link=os.path.relpath(HERE/"vydat.py",dest).replace("\\","/")
    src=os.path.relpath(PRODUCT,dest).replace("\\","/")
    dims=read(folder/"mereni.json")["obrys_mm"]
    lines=[MARKER,f"# ART{row['article_id']} · {row['nazev']}","",
           f"Varianta **{row['variant'] or 'základní provedení'}** · konstrukční verze **{row['version']}**.","",
           "[Model jednoho kusu](model.blend) · [Kótovaný výkres](vykres.pdf) · [Umístění v sestavě](umisteni.png)","",
           "## Účel, orientace a rozhraní","",phrase(row.get("ucel",row["rozhrani"])),""]
    if row.get("ucel"):
        lines += [phrase(row["rozhrani"]),""]
    lines += [phrase(row.get("orientace","Osy X, Y, Z zachovávají směr os produktu P001. Počátek izolovaného modelu je ve středu jeho obálky.")),"",
              "## Rozměry a materiál","",
              "Rozměry obálky ve směrech X × Y × Z jsou "+" × ".join(mm(v) for v in dims)+" mm.",""]
    lines += [f"- {k} · {phrase(v)}" for k,v in row["koty"].items()]
    lines += ["",f"**Materiál.** {phrase(row['material'])}","",f"**Výroba.** {phrase(row['vyroba'])}","",
              "## Zdroj a ověření","",
              f"Geometrie pochází z [osobního produktu P001]({src}) v životní velikosti. SHA-256 zdroje `{source_hash}`. Ověřeno {verified_on}.","",
              "Reprezentant fyzického kusu: "+", ".join(f"`{n}`" for n in row["reprezentant"])+".","",
              "Znovunačtení uloženého modelu ověřilo počet sítí, jednotky a souřadnice vrcholů. "+
              phrase(row.get("omezeni","Výrobní tolerance a fyzické zkoušky zde nejsou doložené.")),"",
              f"[Generátor vydání]({link})",""]
    (folder/"popis.md").write_text("\n".join(lines),encoding="utf-8")


def publish_compatibility(family,rows):
    path=family/"compatibility.json"
    data=read(path) if path.exists() else {"schema_version":1,"article_id":rows[0]["article_id"],"compatible_with":[],"dependencies":[]}
    pairs=data["compatible_with"]
    fields=("variant","version","article_id","target_variant","min_version","before_version","interface")
    keys={tuple(pair.get(k) for k in fields):i for i,pair in enumerate(pairs)}
    for row in rows:
        for pair in row.get("compatible_with",[]):
            key=tuple(pair.get(k) for k in fields)
            if key in keys:
                pairs[keys[key]].update(pair)
            else:
                keys[key]=len(pairs)
                pairs.append(pair.copy())
    if not path.exists() or read(path)!=data:
        write_json(path,data)


def publish(work,records,mapping):
    families=defaultdict(list)
    for row in mapping["vydani"]:
        _,family=target(row)
        families[family].append(row)
    for i,row in enumerate(records):
        dest,family=target(row)
        dest.mkdir(parents=True,exist_ok=True)
        for filename in ("model.blend","vykres.pdf","umisteni.png","popis.md"):
            os.replace(work/str(i)/filename,dest/filename)
    for family in {target(row)[1] for row in records}:
        rows=families[family]
        publish_compatibility(family,rows)
        index=family/"README.md"
        if index.exists() and MARKER not in index.read_text(encoding="utf-8-sig"):
            continue
        previous=index.read_text(encoding="utf-8-sig") if index.exists() else ""
        lines=[]
        for row in rows:
            dest,_=target(row)
            if (dest/"model.blend").is_file():
                rel=os.path.relpath(dest/"popis.md",family).replace("\\","/")
                if f"({rel})" not in previous:
                    lines.append(f"- {row['variant'] or 'Základní provedení'} · {row['version']} · [karta, výkres a model]({rel})")
        if not index.exists():
            lines=[MARKER,f"# ART{rows[0]['article_id']} · {rows[0].get('rodina',rows[0]['nazev'])}","","## Vydané varianty","",*lines,"","[Kompatibilita](compatibility.json)",""]
            index.write_text("\n".join(lines),encoding="utf-8")
        elif lines:
            index.write_text(previous.rstrip()+"\n\n"+"\n".join(lines)+"\n",encoding="utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender",default=os.environ.get("BLENDER","blender"))
    parser.add_argument("--mapa",type=Path,default=HERE/"mapovani.json")
    parser.add_argument("--article",action="append",help="Vybrat pouze toto ID včetně úvodních nul.")
    parser.add_argument("--jen-overit",action="store_true",help="Vytvořit a ověřit balíčky pouze v dočasném adresáři.")
    parser.add_argument("--jen-kompatibilita",action="store_true",help="Aktualizovat jen kompatibilitu již vydaných variant.")
    args=parser.parse_args()
    mapping=read(args.mapa)
    records=prepare(mapping,args.article)
    before=hashlib.sha256(PRODUCT.read_bytes()).hexdigest()
    expected_hash=mapping.get("produkt_sha256")
    if expected_hash and before!=expected_hash.lower():
        raise ValueError("Produkt má jiný SHA-256 než ověřená mapa dílů.")
    if args.jen_kompatibilita:
        families=defaultdict(list)
        for row in records:
            dest,family=target(row)
            if not (dest/"model.blend").is_file():
                raise FileNotFoundError(dest/"model.blend")
            families[family].append(row)
        if not args.jen_overit:
            for family,rows in families.items():
                publish_compatibility(family,rows)
        print(f"Kompatibilita {len(records)} variant v {len(families)} rodinách.")
        return
    with tempfile.TemporaryDirectory(dir=HERE,prefix=".vydani-") as tmp:
        work=Path(tmp)
        write_json(work/"vydani.json",records)
        subprocess.run([args.blender,"-b","--python-exit-code","1","-P",str(Path(__file__).resolve()),
                        "--","--modely",tmp],check=True)
        for i,row in enumerate(records):
            folder=work/str(i)
            context_image(folder,work,row)
            drawing(folder,row)
            markdown(folder,row,before,date.today().isoformat())
        if before!=hashlib.sha256(PRODUCT.read_bytes()).hexdigest():
            raise ValueError("Zdrojový produkt se během vydání změnil.")
        if not args.jen_overit:
            publish(work,records,mapping)
    print(f"Ověřeno {len(records)} balíčků.",flush=True)


if __name__=="__main__":
    if "--modely" in sys.argv:
        blender_stage(Path(sys.argv[-1]))
    else:
        main()


