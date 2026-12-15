"""Kontrola přímého motorového sedla v souřadnicích originálního STEP (mm, OCP)."""
from math import cos,sin,tau
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common,BRepAlgoAPI_Cut
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.GeomAbs import GeomAbs_Plane,GeomAbs_Cylinder
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_FACE,TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Ax2,gp_Dir,gp_Pnt


DIR=Path(__file__).resolve().parent.parent
bounds=run_path(str(DIR/"skripty/step-na-stl.py"))["bounds_mm"]


def cylinder(x,y,z,r,h):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,1,0)),r,h).Shape()


def shapes(shape,kind):
    it=TopExp_Explorer(shape,kind)
    while it.More():
        yield it.Current()
        it.Next()


def measure(shape,area=False):
    props=GProp_GProps()
    (BRepGProp.SurfaceProperties_s if area else BRepGProp.VolumeProperties_s)(shape,props)
    return props.Mass()


def run():
    with TemporaryDirectory() as temp,ZipFile(DIR.parent/"docs/navody/ake90-8-pohon-step.zip") as archive:
        step=archive.extract(archive.namelist()[0],temp)
        reader=STEPControl_Reader()
        assert reader.ReadFile(step)==IFSelect_RetDone
        reader.TransferRoots()
        cad=reader.OneShape()
    seat=cylinder(0,-16,0,63,6)
    seat=BRepAlgoAPI_Cut(seat,cylinder(0,-17,0,30,8)).Shape()
    centres=[(36.75*cos(i*tau/8),36.75*sin(i*tau/8)) for i in range(8)]
    for x,z in centres:
        seat=BRepAlgoAPI_Cut(seat,cylinder(x,-17,z,2.25,8)).Shape()
    seat_face=next(f for f in shapes(seat,TopAbs_FACE)
                   if bounds(f)[0][1]==bounds(f)[1][1]==-10)
    matched=set()
    contact=[]
    for raw in shapes(cad,TopAbs_FACE):
        face=TopoDS.Face(raw)
        surf=BRepAdaptor_Surface(face)
        if surf.GetType()==GeomAbs_Cylinder:
            cyl=surf.Cylinder()
            if abs(cyl.Radius()-1.65)<1e-5 and abs(cyl.Axis().Direction().Y())>.99999:
                loc=cyl.Location()
                for i,(x,z) in enumerate(centres):
                    if (loc.X()-x)**2+(loc.Z()-z)**2<1e-8:
                        matched.add(i)
        if surf.GetType()==GeomAbs_Plane and bounds(face)[0][1]==bounds(face)[1][1]==-10:
            area=measure(BRepAlgoAPI_Common(face,seat_face).Shape(),True)
            if area>.001:contact.append(area)
    solids=list(shapes(cad,TopAbs_SOLID))
    volume=sum(abs(measure(BRepAlgoAPI_Common(body,seat).Shape())) for body in solids)
    print("STEP",len(solids),"solids; M4 centres",len(matched),
          "overlap volume mm3",volume,"contact area mm2",sum(contact))
    assert len(matched)==8 and volume<.0001 and sum(contact)>1500


if __name__=="__main__":
    run()
