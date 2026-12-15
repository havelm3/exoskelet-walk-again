"""Převede archiv výrobce s jedním STEP do STL v původních jednotkách."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from OCP.BRepBndLib import BRepBndLib
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.Bnd import Bnd_Box
from OCP.IFSelect import IFSelect_RetDone
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.STEPControl import STEPControl_Reader
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS


def bounds_mm(shape):
    bounds = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, bounds, False, False)
    return [tuple(round(x, 3) for x in p.Coord())
            for p in (bounds.CornerMin(), bounds.CornerMax())]


def report_y_cylinders(shape):
    explorer = TopExp_Explorer(shape, TopAbs_FACE)
    rows = set()
    while explorer.More():
        face = TopoDS.Face(explorer.Current())
        surface = BRepAdaptor_Surface(face)
        if surface.GetType() == GeomAbs_Cylinder:
            cylinder = surface.Cylinder()
            axis = cylinder.Axis()
            if abs(axis.Direction().Y()) > 0.99999:
                loc = axis.Location()
                low, high = bounds_mm(face)
                rows.add(tuple(round(v, 2) for v in (
                    loc.X(), loc.Z(), 2 * cylinder.Radius(), low[1], high[1],
                )))
        explorer.Next()
    for row in sorted(rows):
        print("Valec [X, Z, D, Ymin, Ymax] mm:", row)


def convert(archive, output, deflection, report_solids, report_cylinders, solid_index):
    with TemporaryDirectory() as tmp, ZipFile(archive) as source:
        (member,) = [name for name in source.namelist()
                     if Path(name).suffix.lower() in {".step", ".stp"}]
        step = Path(tmp) / "model.step"
        step.write_bytes(source.read(member))
        reader = STEPControl_Reader()
        if reader.ReadFile(str(step)) != IFSelect_RetDone or not reader.TransferRoots():
            raise RuntimeError(f"Nelze načíst STEP z {archive}")
        shape = reader.OneShape()

    if solid_index is not None:
        solids = TopExp_Explorer(shape, TopAbs_SOLID)
        for _ in range(1, solid_index):
            if not solids.More():
                break
            solids.Next()
        if solid_index < 1 or not solids.More():
            raise ValueError(f"Těleso {solid_index} v archivu není")
        shape = solids.Current()

    print("Obálka STEP [mm]:", bounds_mm(shape))
    if report_cylinders:
        report_y_cylinders(shape)
    if report_solids:
        solids = TopExp_Explorer(shape, TopAbs_SOLID)
        i = 0
        while solids.More():
            i += 1
            print(f"Těleso {i} [mm]:", bounds_mm(solids.Current()))
            solids.Next()
    if output is None:
        return
    mesh = BRepMesh_IncrementalMesh(shape, deflection, False, 0.3, True)
    if not mesh.IsDone():
        raise RuntimeError("Převod CAD povrchů na trojúhelníky selhal")
    writer = StlAPI_Writer()
    writer.ASCIIMode = False
    if not writer.Write(shape, str(output)):
        raise RuntimeError(f"Nelze uložit {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--deflection", type=float, default=0.1)
    parser.add_argument("--report-solids", action="store_true")
    parser.add_argument("--report-cylinders", action="store_true")
    parser.add_argument("--solid-index", type=int)
    args = parser.parse_args()
    convert(args.archive, args.output, args.deflection, args.report_solids,
            args.report_cylinders, args.solid_index)
