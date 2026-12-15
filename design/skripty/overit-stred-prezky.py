"""Kontrola čelního středu přezky a odebrání právě jednoho celku skenu."""
from hashlib import sha256
from pathlib import Path
import bmesh
import bpy
import numpy as np

D = Path(__file__).resolve().parent.parent
SCAN = "FIT pánev | plášť s místními výřezy"


def islands(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    remaining = set(bm.verts)
    result = {}
    while remaining:
        seed = remaining.pop()
        group = [seed]
        for vert in group:
            for edge in vert.link_edges:
                nxt = edge.other_vert(vert)
                if nxt in remaining:
                    remaining.remove(nxt)
                    group.append(nxt)
        shapes = {v: tuple(np.round(o.matrix_world @ v.co, 7)) for v in group}
        faces = {f for v in group for f in v.link_faces}
        coords = np.array(sorted(shapes.values()))
        checksum = sha256(coords.tobytes())
        for face in sorted(tuple(sorted(shapes[v] for v in f.verts)) for f in faces):
            checksum.update(np.asarray(face).tobytes())
        result[checksum.hexdigest()] = (len(group), len(faces), np.vstack((coords.min(0),coords.max(0)))*1000)
    bm.free()
    return result


def measure():
    s = bpy.context.scene
    result = {}
    for tag in ("P", "L"):
        shell = s.objects["Bedra | pevná výztuha křídla " + tag]
        # Interpolate bottom/top of saved 61x17 wing grid at the 144° sewing station.
        index = (144-1)*60/151
        i = int(index)
        def edge(j):
            verts = shell.data.vertices
            point = verts[i*17+j].co.lerp(verts[(i+1)*17+j].co,index-i)
            return (shell.matrix_world @ point).z * 1000
        low, high = edge(0), edge(16)
        def center(o):
            return np.mean([o.matrix_world @ v.co for v in o.data.vertices],axis=0)[2]*1000
        buckle = center(s.objects["Bedra | spona " + tag])
        anchor = center(s.objects["Bedra | přední kotvicí nášivka " + tag])
        web = s.objects["Bedra | přední tahový popruh " + tag]
        station = np.asarray([web.matrix_world @ v.co for v in web.data.vertices]).reshape(-1,4,3).mean(axis=1)[:,2]*1000
        result[tag] = (buckle,anchor,(low+high)/2,station.min(),station.max())
    return result, islands(s.objects[SCAN])


current, keep = measure()
archive = D / "archiv/osazena-strana-pred-zvednutim-prezky.blend"
assert sha256(archive.read_bytes()).hexdigest()=="6e8619c395294ec01b3d2c0dc4d2d67e1fbc003bb8f2e1ae21d0dbae0cca36ce"
bpy.ops.wm.open_mainfile(filepath=str(archive))
before, old = measure()
assert len(keep)==4 and set(keep) < set(old) and len(old)==5
removed = old[(set(old)-set(keep)).pop()]
assert removed[0]==5534 and abs(removed[2][1,2]-870)<.01,removed
for side,(height,anchor,mid,lower,upper) in current.items():
    assert max(abs(height-mid),abs(anchor-mid),upper-lower)<.05
    print("SPOJ",side,"před",np.round(before[side],3),"po",np.round(current[side],3),flush=True)
print("ODSTRANĚN SKEN",removed[0],"vrcholů",removed[1],"stěn, rozsah XYZ mm",np.round(removed[2],2),"zbylé čtyři sítě mají shodné povrchy",flush=True)
