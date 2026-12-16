"""Run in Blender's background Python. Measure the four rigid configurations of P001."""
import hashlib
import json
import runpy
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

OUT = Path(__file__).resolve().parent
PRODUCT = OUT.parents[2] / "product" / "michal-havelec-0.8.0"
BASELINE = PRODUCT / "design/zdroje/pred-prevzetim-c"
SOURCE = PRODUCT.parent / "michal-havelec-0.7.0" / "overit.py"
Q = runpy.run_path(str(SOURCE))
ZERO = (0, 0, 0)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def point(v):
    return [round(float(x), 5) for x in v]


def nearest(cal, a, b):
    """Bidirectional vertex-to-face minimum in world millimetres."""
    best = float("inf")
    for obj, target in ((a, b), (b, a)):
        mat = np.asarray(obj.matrix_world)
        vertices = 1000 * (cal.local[obj.name] @ mat[:3, :3].T + mat[:3, 3])
        tree = cal.tree(target, ZERO)
        lo, hi, _ = cal.bounds(target, ZERO)
        lower = np.linalg.norm(np.maximum(0, np.maximum(lo - vertices, vertices - hi)), axis=1)
        for i in np.argsort(lower):
            if lower[i] > best + .0001:
                break
            v = vertices[i]
            p, _, _, d = tree.find_nearest(v, best if np.isfinite(best) else 1.e8)
            if p is not None and d < best:
                best = d
                pair = [point(v), point(p)] if obj == a else [point(p), point(v)]
    return dict(mm=best, body_mm=pair)


def set_pose(scene, ctrl, pose):
    for side, angles in zip(("X+", "X−"), pose):
        for key, angle in zip(("Kyčel", "Koleno", "Kotník"), angles):
            ctrl[f"{side} {key} °"] = angle
    ctrl.update_tag()
    bpy.context.view_layer.update()
    for side, angles in zip(("X+", "X−"), pose):
        for key, angle, sign in zip(("Kyčel", "Koleno", "Kotník"), angles, (-1, 1, 1)):
            assert abs(np.rad2deg(scene.objects[f"{side} | osa {key}"].rotation_euler.x) - sign * angle) < .001


def rigid_frame(obj):
    while obj:
        anim = obj.animation_data
        if obj.constraints or anim and (anim.action or anim.nla_tracks or
                any(d.data_path not in {"hide_render", "hide_viewport"} for d in anim.drivers)):
            return obj.name
        obj = obj.parent
    return None


def measure_pair(cal, a, b, bounds_intersect, fixed_cache, frames):
    # Objects with one rigid parent move together. Store contact witnesses
    # in the beam's local frame and transform them back for each pose.
    key = (a.name, b.name)
    if key in fixed_cache:
        crossing, distance, local = fixed_cache[key]
        result = dict(mm=distance)
        if local is not None:
            m = np.asarray(a.matrix_world)
            result["body_mm"] = [point(v) for v in 1000 * (local @ m[:3, :3].T + m[:3, 3])]
        return crossing, result
    crossing = bounds_intersect and cal.overlap(a, b)
    result = dict(mm=0.) if crossing else nearest(cal, a, b)
    if frames[a.name] == frames[b.name]:
        local = None
        if "body_mm" in result:
            m = np.linalg.inv(np.asarray(a.matrix_world))
            local = (np.asarray(result["body_mm"]) / 1000) @ m[:3, :3].T + m[:3, 3]
        fixed_cache[key] = (crossing, result["mm"], local)
    return crossing, result


def overview(rows):
    results = {}
    for variant in "ABCD":
        states = [p["varianty"][variant] for p in rows]
        critical = min(range(len(rows)), key=lambda i: states[i]["nejmensi_vule"]["mm"])
        clamp_delta = max(abs(m["mm"] - r["varianty"]["A"]["objimky"][k]["mm"])
                          for r in rows for k, m in r["varianty"][variant]["objimky"].items())
        results[variant] = dict(
            pruniky_unikatni=len({tuple(p) for st in states for p in st["pruniky"]}),
            nove_pruniky_unikatni=len({tuple(p) for st in states for p in st["nove_pruniky"]}),
            pocet_poloh_s_novym_prunikem=sum(bool(st["nove_pruniky"]) for st in states),
            pocet_poloh_se_ztratou_dotyku_objimky=sum(bool(st["ztracene_dotyky_objimek"]) for st in states),
            max_abs_zmena_mezery_objimky_vuci_A_mm=clamp_delta,
            nejtěsnější_poloha=rows[critical]["poloha"], index_poloha=critical,
            nejmensi_vule=states[critical]["nejmensi_vule"])
    return results


def intersection_pairs(obj, center):
    """Canonical pairs of triangles stored in original local millimetres."""
    xyz = Q["vertices"](obj).astype(float) * 1000
    obj.data.calc_loop_triangles()
    triangles = [t.vertices[:] for t in obj.data.loop_triangles]
    tree = BVHTree.FromPolygons((xyz-center).tolist(), triangles, all_triangles=True, epsilon=0.)
    pairs = []
    for i, j in tree.overlap(tree):
        if i >= j or set(triangles[i]).intersection(triangles[j]):
            continue
        faces = [tuple(sorted(tuple(xyz[v]) for v in triangles[f])) for f in (i, j)]
        pairs.append(tuple(sorted(faces)))
    return pairs


def knee_checks(beams, cal):
    build = runpy.run_path(str(OUT/"sestavit.py"))
    sections = build["section"]
    stations = np.arange(573.2,653.21,2.)
    results = []
    for side, sign in (("X+",1),("X−",-1)):
        key = ("stehno",side)
        reference = beams["A"][key]
        vertices,faces = build["geometry"](reference)
        # Compare actual material at and below the fixed flange, in both directions.
        original_vertices = vertices[vertices[:,2]<=573.0001]
        reference_tree = cal.tree(reference,ZERO)
        current = {}
        for variant in "BC":
            obj = beams[variant][key]
            v,f = build["geometry"](obj)
            t = cal.tree(obj,ZERO)
            end_error = max(max(t.find_nearest(p)[3] for p in original_vertices),
                            max(reference_tree.find_nearest(p)[3] for p in v[v[:,2]<=573.0001]))
            assert end_error < .001,(obj.name,end_error)
            current[variant] = p = np.array([sections(v[f],z).mean(0) for z in stations])
            projections = {}
            for name,col,factor in (("celni_XZ",0,sign),("bocni_YZ",1,1)):
                steps = np.diff(p[:,col])*factor
                turns = np.diff(np.rad2deg(np.arctan2(steps,np.diff(stations))))
                significant = np.sign(turns[np.abs(turns)>.01])
                count = int(np.sum(significant[1:]!=significant[:-1]))
                assert steps.min()>-.001 and count==0,(obj.name,name,steps.min(),turns)
                projections[name] = dict(zmeny_znamenka_krivosti=count,nejvetsi_zpetny_krok_mm=round(max(0.,-float(steps.min())),6),
                                          nejmensi_a_nejvetsi_zmena_tecny_deg=[round(float(turns.min()),5),round(float(turns.max()),5)])
            results.append(dict(strana=side,varianta=variant,z_od_do_mm=[573.2,653.2],krok_mm=2.,pocet_rezu=len(p),
                                prah_uhlu_deg=.01,projekce=projections,max_odchylka_spolecneho_rozhrani_mm=round(end_error,6)))
        # Both routes share the complete ~68 mm root transition. The additional bow
        # only begins above it, and still reaches its specified amplitude.
        delta=np.linalg.norm(current["B"]-current["C"],axis=1)
        assert delta[stations<=639.2].max()<.001
        for r in results[-2:]:
            r["max_rozdil_B_C_do_z_639_2_mm"]=round(float(delta[stations<=639.2].max()),6)
    return results


def mount_inventory(parts, stations):
    expected = {}
    for row in stations:
        roles = {"vidlice": row["vidlice"], "celist": row["celist"], "kazeta": row["soucastka"]}
        for field, role in (("pripoje", "pripoj"), ("sverne_srouby", "sverny")):
            for bolt in row[field]:
                name = bolt["sroub"]
                direction = next(short for token, short in (("přední", "predni"), ("zadní", "zadni")) if token in name)
                roles[f"{direction}_{role}"] = name
        assert len(roles) == 7
        expected.update({(row["strana"], row["stanice"], role): name for role, name in roles.items()})
    assert len(parts) == len(expected) == 56
    topology = {}
    for obj in parts:
        key = (obj["Strana C"], obj["Stanice C"], obj["Role C"])
        assert expected.pop(key) == obj["Původní protikus"], obj.name
        assert bpy.context.scene.objects[obj["Původní protikus"]].parent == obj.parent, obj.name
        origin = (Q["vertices"](obj).astype(float)*1000).mean(0)
        topology[obj.name] = dict(puvodni=obj["Původní protikus"], strana=key[0], stanice=key[1], role=key[2],
            komponenty_a_nemanifold_hrany=Q["mesh_check"](obj), samopruniky=len(intersection_pairs(obj, origin)))
    assert not expected
    return topology


def mount_checks(cal, parts, objects, bounds, frames, cache, normal):
    # Each new part versus every other mesh in configuration C, including the
    # other 55 new parts. Eliminate symmetric duplicates by their array index.
    assert len(objects) == 562 and objects[:len(parts)] == parts
    low, high = (np.array([bounds[o.name][i] for o in objects]) for i in (0, 1))
    allowed = {frozenset(pair) for pair in (
        ("vidlice", "predni_pripoj"), ("vidlice", "zadni_pripoj"),
        ("vidlice", "predni_sverny"), ("vidlice", "zadni_sverny"))}
    pairs = 0
    contacts = []
    engaged = set()
    for i, a in enumerate(parts):
        pairs += len(objects)-i-1
        dist = np.linalg.norm(np.maximum(0, np.maximum(low[i]-high[i+1:], low[i+1:]-high[i])), axis=1)
        for j in np.flatnonzero(dist <= .0101):
            b = objects[i+1+j]
            crossing, measure = measure_pair(cal, a, b, dist[j] == 0, cache, frames)
            if not crossing and measure["mm"] >= .01:
                continue
            same_station = (a["Strana C"], a["Stanice C"]) == (b.get("Strana C"), b.get("Stanice C"))
            thread = same_station and frozenset((a["Role C"], b.get("Role C"))) in allowed
            if crossing and thread:
                bolt = b if a["Role C"] == "vidlice" else a
                engaged.add(bolt.name)
            contacts.append(dict(par=[a.name, b.name], puvodni_par=[normal[a.name], normal.get(b.name, b.name)],
                prunik=bool(crossing), zavitovy_par=thread, **measure))
    assert pairs == 29876
    return dict(pocet_paru=pairs, kontakty=contacts,
                chybejici_zaber_M4=sorted(o.name for o in parts if o["Role C"] not in ("vidlice", "celist", "kazeta") and o.name not in engaged),
                nepovolene_pruniky=[c["par"] for c in contacts if c["prunik"] and not c["zavitovy_par"]])


def main():
    blend = OUT / "studie.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    scene = bpy.context.scene
    meshes = [o for o in scene.objects if o.type == "MESH"]
    beams = {v: {} for v in "ABCD"}
    others = []
    parts = []
    for obj in meshes:
        variant = obj.get("Studie varianta")
        if obj.get("Úchyt C"):
            parts.append(obj)
        elif variant in beams:
            key = (obj["Studie segment"], obj["Studie strana"])
            assert key not in beams[variant]
            beams[variant][key] = obj
        else:
            others.append(obj)
    original_mounts = {obj["Původní protikus"] for obj in parts}
    mount_alternatives = parts + [o for o in others if o.name in original_mounts]
    selector = scene.objects["Studie | výběr nosníku A až D"]
    visibility = {}
    for index, variant in enumerate("ABCD"):
        selector["Varianta"] = index
        selector.update_tag()
        bpy.context.view_layer.update()
        expected = {o.name for o in mount_alternatives if bool(o.get("Úchyt C")) == (variant == "C")}
        viewport = {o.name for o in mount_alternatives if not o.hide_viewport and not o.hide_get()}
        render = {o.name for o in mount_alternatives if not o.hide_render}
        assert len(expected) == 56 and viewport == render == expected, variant
        visibility[variant] = dict(viewport=len(viewport), render=len(render))
    # Evaluate all four display alternatives simultaneously in memory.
    for obj in mount_alternatives + [o for g in beams.values() for o in g.values()]:
        obj.driver_remove("hide_viewport")
        obj.hide_viewport = False
        obj.hide_set(False)
    assert len(others) == 558 and all(len(v) == 4 and v.keys() == beams["A"].keys() for v in beams.values())
    ctrl = next(o for o in scene.objects if o.name.startswith("P001 | ruční"))
    poses = [p["poloha"] for p in read(BASELINE / "kontrola.json")["polohy"]]
    assert len(poses) == 21
    stations = read(BASELINE / "nosne-soucasti.json")["stanice"]
    clamps = {tuple(sorted((row["nosnik"], row[k]))) for row in stations
              for k in ("vidlice", "celist")}
    cal = Q["Inspector"](meshes)
    for obj in meshes:
        obj.data.calc_loop_triangles()
        cal.faces[obj.name] = [t.vertices[:] for t in obj.data.loop_triangles]
    set_pose(scene, ctrl, [ZERO, ZERO])
    cal.reset()
    inventory = {}
    source_pairs = {}
    for variant, group in beams.items():
        for key, obj in group.items():
            ref = beams["A"][key]
            origin = (Q["vertices"](ref).astype(float) * 1000).mean(0)
            shared = intersection_pairs(obj, origin)
            if variant == "A":
                source_pairs[key] = set(shared)
            new_pairs = [pair for pair in shared if pair not in source_pairs[key]]
            # Probe both complete extreme end planes of A in the neutral world position.
            m = np.asarray(ref.matrix_world)
            v = 1000 * (cal.local[ref.name] @ m[:3, :3].T + m[:3, 3])
            ends = {}
            for label, z in (("dolni", v[:, 2].min()), ("horni", v[:, 2].max())):
                cap = v[np.abs(v[:, 2] - z) < .01]
                tree = cal.tree(obj, ZERO)
                ends[label] = dict(Z_mm=float(z), vzorky=len(cap), max_vzdal_simulovaneho_povrchu_mm=max(tree.find_nearest(p)[3] for p in cap))
            inventory[obj.name] = dict(varianta=variant, segment=key[0], strana=key[1], konce=ends,
                                       komponenty_a_nemanifold_hrany=Q["mesh_check"](obj),
                                       samopruniky=Q["SolidSections"](obj).self_intersections(obj),
                                       samopruniky_spolecny_pocatek=len(shared),
                                       nove_samopruniky_mimo_puvodni_trojice=len(new_pairs),
                                       nove_pary_lokalni_trojuhelniky_mm=new_pairs)
    result = dict(datum="2026-12-15", studie_sha256=hashlib.sha256(blend.read_bytes()).hexdigest(), pocet_siti_na_variantu=562,
                  metoda="BVH průsečíky povrchů; pár z A je referenční výskyt, nikoli důkaz zamýšleného kontaktu. Vůle je horní odhad minima ze všech vrcholů obou sítí na trojúhelníky protikusu. Rozlišení je nativní síť, bez převzorkování hran. Mezera pod 0,01 mm je klasifikována jako dotyk. Test nezachytí úplné vnoření uzavřených těles bez průsečíku povrchů. 21 diskrétních póz.",
                  nosniky=inventory, napojeni_nad_kolenem=knee_checks(beams,cal), polohy=[])
    result["uchyty_C"] = dict(viditelnost_uchytu=visibility, topologie=mount_inventory(parts, stations), polohy=[],
        povolene_pruniky="Pouze vidlice a jeden ze čtyř šroubů M4 téže konkrétní stanice a strany. Ostatní průniky se vykazují jako nepovolené.")
    other_c = [o for o in others if o.name not in original_mounts]
    fixed_cache = {}
    frames = {o.name: rigid_frame(o) for o in meshes}
    for idx, pose in enumerate(poses):
        set_pose(scene, ctrl, pose)
        for group in beams.values():
            for key, obj in group.items():
                assert np.allclose(obj.matrix_world, beams["A"][key].matrix_world, atol=1e-7, rtol=0), obj.name
        cal.reset()
        bounds = {o.name: cal.bounds(o, ZERO)[:2] for o in meshes}
        row = dict(index=idx, poloha=pose, varianty={})
        for variant, group in beams.items():
            normal = {obj.name: beams["A"][k].name for k, obj in group.items()}
            configuration = [*others, *group.values()]
            if variant == "C":
                normal.update({o.name: o["Původní protikus"] for o in parts})
                configuration = [*parts, *other_c, *group.values()]
                mounts = mount_checks(cal, parts, configuration, bounds, frames, fixed_cache, normal)
                result["uchyty_C"]["polohy"].append(dict(index=idx, poloha=pose, **mounts))
            seen, hits, contact = set(), set(), set()
            candidates = []
            for a in group.values():
                for b in configuration:
                    pair = tuple(sorted((normal[a.name], normal.get(b.name, b.name))))
                    if a == b or pair in seen:
                        continue
                    seen.add(pair)
                    la, ha = bounds[a.name]
                    lb, hb = bounds[b.name]
                    lower = float(np.linalg.norm(np.maximum(0, np.maximum(la-hb, lb-ha))))
                    candidates.append((lower, pair, a, b))
            best = None
            clamp_values = {}
            for lower, pair, a, b in sorted(candidates, key=lambda x: x[:2]):
                if pair not in clamps and best and lower > best["mm"] + .0001:
                    continue
                crossing, measurement = measure_pair(cal, a, b, lower == 0, fixed_cache, frames)
                if crossing:
                    hits.add(pair)
                if pair in clamps:
                    clamp_values[" / ".join(pair)] = measurement
                if measurement["mm"] < .01:
                    contact.add(pair)
                elif best is None or measurement["mm"] < best["mm"]:
                    best = dict(nosnik=a.name, protikus=b.name, **measurement)
            if variant == "A":
                reference_hits, reference_contact = hits, contact
            row["varianty"][variant] = dict(nejmensi_vule=best, pruniky=sorted(hits),
                nove_pruniky=sorted(hits-reference_hits), nove_dotyky=sorted(contact-reference_contact),
                ztracene_dotyky=sorted(reference_contact-contact), ztracene_dotyky_objimek=sorted((reference_contact-contact)&clamps),
                objimky=clamp_values, pocet_paru=len(seen))
        result["polohy"].append(row)
        print("Poloha", idx + 1, "/", len(poses), flush=True)
    result["souhrn"] = overview(result["polohy"])
    mounts = result["uchyty_C"]
    mounts["nepovolene_pruniky_unikatni"] = sorted({tuple(p) for r in mounts["polohy"] for p in r["nepovolene_pruniky"]})
    mounts["site_s_chybou"] = [name for name, info in mounts["topologie"].items()
                               if info["komponenty_a_nemanifold_hrany"] != [1, 0] or info["samopruniky"]]
    mounts["chybejici_zaber_M4_unikatni"] = sorted({n for r in mounts["polohy"] for n in r["chybejici_zaber_M4"]})
    mounts["splneno"] = not (mounts["site_s_chybou"] or mounts["nepovolene_pruniky_unikatni"] or mounts["chybejici_zaber_M4_unikatni"])
    assert result["studie_sha256"] == hashlib.sha256(blend.read_bytes()).hexdigest(), "Během výpočtu se změnil vstup."
    (OUT/"kontrola.json").write_text(json.dumps(result, indent=1, ensure_ascii=False)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
