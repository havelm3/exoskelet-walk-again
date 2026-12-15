"""Integrální koncové dorazy pevného nosiče a pohyblivého unášeče X+."""
from pathlib import Path
from runpy import run_path
import re

import bpy
import bmesh


DIR=Path(__file__).resolve().parent.parent
# Neutral finger angle measured from the downward vertical toward +Y.
STATIONS=(("Kyčel",88,-1,60),("Koleno",-118,1,90))
HALF_FINGER=4.5
MEMBERS=("A | napojení na tuhou pánevní výztuhu","A | stehenní nosník mezi oběma klouby",
         "Holenní spojka X+ | koleno ke kotníku")


def install(scene,integration):
    fuse=integration["A"]["common"]["boolean"]
    def join(target,sector):
        fuse(target,sector,"UNION",solver="EXACT")
    for i,(label,a,sign,limit) in enumerate(STATIONS):
        tag=label+" IKO | "
        root=scene.objects[tag+"pevná osa"]
        move=scene.objects[tag+"pohyb"]
        stat,dist=(scene.objects[n] for n in MEMBERS[i:i+2])
        pf,pm=(integration["Parts"](root.users_collection[0],o) for o in (root,move))
        def part(p,name,x0,x1,r0,r1,first,last):
            return integration["sector"](p,tag+name,x0,x1,r0,r1,first,last,(.82,.38,.12,1))
        join(dist,part(pm,"integrální prst",6.5,12.8,37.5,68.5,a-HALF_FINGER,a+HALF_FINGER))
        for q,polarity in ((0,-sign),(limit,sign)):
            face=a+sign*q+polarity*HALF_FINGER
            lo,hi=sorted((face,face+polarity*10))
            # Base broadens into the existing rim at X29+. The axial arm turns
            # around the OD120 bearing and only enters the finger plane above R60.9.
            post=part(pf,"pevná čelist",6.4,32.4,60.9,69.5,lo,hi)
            join(post,part(pf,"pata čelisti",29.4,34,58.4,69.5,lo+.04,hi-.04))
            join(stat,post)
        root["Mechanický rozsah [°]"]=(0,limit)
        root["Čelní přímky dorazů [°]"]=(a-sign*HALF_FINGER,a+sign*(limit+HALF_FINGER))
        root.id_properties_ui("Úhel").update(min=0,max=limit,soft_min=0,soft_max=limit,
                            description="CAD dorazy. Kladná hodnota znamená flexi.")
        # Curves and moving links must saturate identically even if a script sets
        # the property beyond the slider range. These are geometry drivers only.
        bus=scene.objects["Signál "+("06" if i==0 else "04")+" | vratná smyčka "+label]
        for block in (move,bus.data):
            for f in block.animation_data.drivers:
                d=f.driver
                if any(v.targets[0].id==root and v.targets[0].data_path=='["Úhel"]' for v in d.variables):
                    d.expression=re.sub(r"\bq\b",f"min({limit},max(0,q))",d.expression)
        root.update_tag()
    # Retessellate small open seams on unioned carrier meshes. The largest
    # existing seam is a 2.5 × 0.59 mm strip at a mounting counterbore.
    for member in MEMBERS:
        mesh=scene.objects[member].data
        bm=bmesh.new();bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00000005)
        edges=[e for e in bm.edges if e.is_boundary]
        if edges:
            assert max(e.calc_length() for e in edges)<.003
            patches=bmesh.ops.holes_fill(bm,edges=edges,sides=0)["faces"]
            assert patches and max(p.calc_area() for p in patches)<.00000155
        assert all(e.is_manifold for e in bm.edges),member
        bm.to_mesh(mesh);bm.free();mesh.update()
    scene["Fyzické dorazy X+"]=True
    bpy.context.view_layer.update()
