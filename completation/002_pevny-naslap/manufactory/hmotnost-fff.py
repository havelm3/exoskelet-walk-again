"""Odhad hmotnosti modelu a podpor z extruze označené PrusaSlicerem."""
import math,re,sys
from pathlib import Path
gcode=Path(sys.argv[1])
absolute=True;extr=0.;lastx=lasty=None;material={};kind=""
for line in gcode.read_text(encoding="utf-8").splitlines():
    if line.startswith(";TYPE:"):
        kind=line[6:].strip()
    cmd=line.partition(";")[0].split()
    if not cmd:continue
    c=cmd[0]
    if c=="M82":absolute=True
    if c=="M83":absolute=False
    if c not in ("G92","G1","G0"):continue
    fields={v[0]:float(v[1:]) for v in cmd[1:] if re.fullmatch(r"[EXY]-?\d+(?:\.\d+)?",v)}
    if c=="G92":
        extr=fields.get("E",extr);continue
    x=fields.get("X",lastx);y=fields.get("Y",lasty)
    if "E" in fields:
        e=fields["E"];d=(e-extr if absolute else e);extr=(e if absolute else extr+d)
        if d>0 and (x!=lastx or y!=lasty):material[kind]=material.get(kind,0.)+d
    lastx,lasty=x,y
factor=math.pi*(1.75/2)**2*1.27/1000
part=sum(q*factor for k,q in material.items() if not (k.startswith("Support") or "Skirt" in k or "Brim" in k))
support=sum(q*factor for k,q in material.items() if k.startswith("Support"))
print(f"XY extrusion mass estimate: net part {part:.2f} g, supports {support:.2f} g, all printed paths {sum(material.values())*factor:.2f} g.")
