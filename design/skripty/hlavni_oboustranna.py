"""Převzetí schválené oboustranné mechaniky do hlavní sestavy."""
from math import radians
from pathlib import Path
import bpy
from mathutils import Euler

DIR=Path(__file__).resolve().parent.parent
STUDY=DIR/"studie/studie-usazeni-nohy.blend"
MASTER=DIR/"hlavni-model/osazena-strana.blend"
ARCHIVE=DIR/"archiv/osazena-strana-jednostranna-archiv.blend"
CONTROL="Sestava | ovládání obou nohou"
ANGLES=("Kyčel ručně °","Koleno ručně °","Kotník ručně °")
FIGURE="Zobrazit figurínu"


def prop_driver(driver,name,ctrl,key):
    var=driver.variables.new();var.name=name;var.targets[0].id=ctrl
    var.targets[0].data_path='["'+key+'"]'


def build():
    if Path(bpy.data.filepath).resolve()!=STUDY.resolve():
        bpy.ops.wm.open_mainfile(filepath=str(STUDY))
    s=bpy.context.scene
    ctrl=s.objects["FIT X+ | ovládání studie"]
    assert s.objects.get("FIT pánev | plášť s místními výřezy")
    assert s.objects.get("FIT X− | Kyčel IKO | AKE90-8 | originální STEP") and ARCHIVE.is_file()
    s.frame_set(1)
    ctrl.name=CONTROL
    ctrl.animation_data.action=None
    s.timeline_markers.clear()
    ctrl["Ukázka"]=0;ctrl["Póza rámu"]=-1;ctrl["Póza těla"]=0
    ctrl.id_properties_ui("Póza rámu").update(description="−1 ruční úhly. 0 stoj, 1 mezifáze, 2 hlubší poloha.")
    ctrl.id_properties_ui("Póza těla").update(description="Poloha orientační figuríny. 0 stoj, 1 mezifáze, 2 hlubší poloha.")
    ctrl["Použití"]="Póza rámu −1 používá níže uvedené ruční úhly. Obě strany pracují synchronně."
    for name,lo,hi in zip(ANGLES,(0,0,-10),(60,90,10)):
        ctrl[name]=0.;ctrl.id_properties_ui(name).update(min=lo,max=hi,description="Společný úhel obou stran ve stupních.")
    ctrl[FIGURE]=False
    body=s.objects["Figurína | tělo 1700 mm"]
    for path in ("hide_viewport","hide_render"):
        d=body.driver_add(path).driver;prop_driver(d,"ukaz",ctrl,FIGURE);d.expression="not ukaz"
    for idx,obj in enumerate((s.objects["Kyčel IKO | pevná osa"],s.objects["Koleno IKO | pevná osa"],
                             s.objects["Kotník X+ | osa pasivního kloubu"],s.objects["FIT X+ | posun rámu vůči stojné noze"])):
        for f in obj.animation_data.drivers:
            if f.data_path not in ('["Úhel"]',"rotation_euler","location"):continue
            d=f.driver;old=d.expression
            if idx<3:prop_driver(d,"rucne",ctrl,ANGLES[idx])
            manual=("max(0,min(rucne,60))","max(0,min(rucne,90))","radians(max(-10,min(rucne,10)))","0")[idx]
            d.expression=f"({manual}) if m<0 else ({old})"
    source_collection=ctrl.users_collection[0]
    source_collection.name="Sestava | ovládání a vazby"
    analysis=bpy.data.collections.new("Studie | orientační značky");s.collection.children.link(analysis)
    for o in list(source_collection.objects):
        if o.name.startswith("FIT |"):
            analysis.objects.link(o);source_collection.objects.unlink(o)
    analysis.hide_viewport=True;analysis.hide_render=True
    s.name="Exoskelet | oboustranná hlavní sestava"
    s["Schválená konfigurace"]="Kyčle a kolena X+/X−, čtyři manžety na každé noze, pánevní výztuha a chráněné napájení."
    s["Zdroj sestavy"]="studie-usazeni-nohy.blend"
    from runpy import run_path
    run_path(str(DIR/'skripty/zadni_baterie.py'))['install'](s,ctrl,body)
    run_path(str(DIR/'skripty/vnitrni_kryty.py'))['install'](s,ctrl)
    run_path(str(DIR/'skripty/rizeni_android.py'))['install'](s,ctrl)
    run_path(str(DIR/'skripty/zadova_operka.py'))['install'](s,ctrl)
    run_path(str(DIR/'skripty/stit_torza.py'))['install'](s,ctrl)
    run_path(str(DIR/'skripty/bederni_pas.py'))['install'](s,ctrl)
    run_path(str(DIR/'skripty/pevny_trup.py'))['install'](s,ctrl,body)
    ctrl.update_tag();bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT");ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=="VIEW_3D":
                sp=a.spaces.active;sp.overlay.show_overlays=False
                v=sp.region_3d;v.view_location=(.004,.055,.71);v.view_distance=2.45
                v.view_rotation=Euler((radians(80),0,radians(-19))).to_quaternion();v.view_perspective="ORTHO"
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),compress=True)


if __name__=="__main__":build()
