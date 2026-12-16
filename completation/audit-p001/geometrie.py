"""Read-only geometric catalog audit. Run with Blender --background --python-exit-code 1 --python."""
import hashlib
import itertools
import json
import subprocess
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import closest_point_on_tri

OUT=Path(__file__).resolve().parent
CAT=OUT.parent
ROOT=CAT.parent
PROD=ROOT/"product/michal-havelec-0.8.0"
CASES=ROOT/"case_study"
TOL=.005
BASE_COMMIT="9fb3c79cfd4bca26f2f95d2296283b3eeee17524"
SNAPSHOTS={"produkt":PROD/"sestava.blend","070":PROD.parent/"michal-havelec-0.7.0/sestava.blend",
           "E370":PROD/"design/zdroje/pred-prevzetim-c/sestava.blend","D821":PROD/"design/zdroje/pred-prevzetim-bederniho-pasu-c/sestava.blend"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rel(p):
    return p.relative_to(ROOT).as_posix()


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


class Shape:
    def __init__(self,v,f):
        self.v=v
        self.f=f
        t=v[f]
        norm=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
        self.area=norm.sum()/2
        self.center=np.average(t.mean(1),axis=0,weights=norm)
        self.size=np.ptp(v,axis=0)
        self.v=v-self.center
        self.axes=np.linalg.eigh(self.v.T@self.v)[1]
        self.hash=hashlib.sha256(self.v.round(5).astype("<f8").tobytes()+f.astype("<i4").tobytes()).hexdigest()
        self.poly=None

    @classmethod
    def from_blender(cls,obj):
        mesh=obj.data
        mesh.calc_loop_triangles()
        v=np.empty(len(mesh.vertices)*3,np.float32)
        mesh.vertices.foreach_get("co",v)
        f=np.empty(len(mesh.loop_triangles)*3,np.int32)
        mesh.loop_triangles.foreach_get("vertices",f)
        m=np.asarray(obj.matrix_world,dtype=float)
        p=cls(1000*(v.reshape(-1,3)@m[:3,:3].T+m[:3,3]),f.reshape(-1,3))
        # Preserve polygon loops before Blender triangulates them. Changing the
        # diagonal of a slightly warped quad does not change the stored CAD polygon.
        loops=[]
        for face in mesh.polygons:
            ids=tuple(face.vertices)
            i=ids.index(min(ids))
            ids=ids[i:]+ids[:i]
            loops.append(min(ids,ids[:1]+ids[:0:-1]))
        p.poly=hashlib.sha256(repr(sorted(loops)).encode()).hexdigest()
        return p

    @classmethod
    def joined(cls,parts):
        if len(parts)==1:
            return parts[0]
        offset=0
        fs=[]
        for p in parts:
            fs.append(p.f+offset)
            offset+=len(p.v)
        return cls(np.vstack([p.v+p.center for p in parts]),np.vstack(fs))


def cloud(p):
    tri=p.v[p.f]
    # Every vertex, edge midpoint and triangle centroid; no internal triangulation requirement.
    return np.unique(np.vstack((p.v,tri.mean(1),((tri+np.roll(tri,1,axis=1))/2).reshape(-1,3))).round(7),axis=0)


def fallback_distance(shape,q):
    # BVH arithmetic can miss thin triangles even close to their edges. Verify
    # the remaining native triangles whose AABB intersects the tolerance cube.
    if not hasattr(shape,"tri_bounds"):
        ts=shape.v[shape.f]
        shape.tri_bounds=ts.min(1)-TOL,ts.max(1)+TOL
    lo,hi=shape.tri_bounds
    near=shape.v[shape.f[np.all((lo<=q)&(hi>=q),axis=1)]]
    return min((np.linalg.norm(np.asarray(closest_point_on_tri(q,*tri))-q) for tri in near),default=1e6)


def surface_test(x,y,r):
    aligned=x.v@r
    if len(x.v)==len(y.v):
        error=float(np.linalg.norm(aligned-y.v,axis=1).max())
        if error<TOL:
            ids=np.arange(len(aligned))
        else:
            target=KDTree(len(y.v))
            for i,v in enumerate(y.v):
                target.insert(v,i)
            target.balance()
            nearest=[target.find(v) for v in aligned]
            error=max(row[2] for row in nearest)
            ids=np.array([row[1] for row in nearest]) if error<TOL else None
        if ids is not None and len(set(ids))==len(ids):
            fa=set(map(tuple,np.sort(ids[x.f],axis=1)))
            fb=set(map(tuple,np.sort(y.f,axis=1)))
            if fa==fb:
                return error
            # Only triangles with changed diagonals need a geometric test. All
            # matching triangles have a whole-surface bound from corresponding vertices.
            if len(fa^fb)<200:
                # Common indexed CAD polygons retain their identity even with
                # other diagonals. Record the measured triangulation discrepancy.
                limit=.05 if x.poly and x.poly==y.poly and np.array_equal(ids,np.arange(len(ids))) else TOL
                va=np.empty_like(aligned)
                va[ids]=aligned
                for missing,opposite,src,dst in ((fa-fb,y.f,va,y.v),(fb-fa,ids[x.f],y.v,va)):
                    ts=dst[opposite]
                    lo,hi=ts.min(1)-limit,ts.max(1)+limit
                    for face in missing:
                        tri=src[list(face)]
                        for p in [*tri,*((tri+np.roll(tri,1,axis=0))/2),tri.mean(0)]:
                            near=ts[np.all((lo<=p)&(hi>=p),axis=1)]
                            d=min((np.linalg.norm(np.asarray(closest_point_on_tri(p,*t))-p) for t in near),default=1e6)
                            if d>limit:
                                return None
                            error=max(error,d)
                return float(error)
    norms=[]
    for a,b,rot in ((x,y,r),(y,x,r.T)):
        bv=BVHTree.FromPolygons(b.v.tolist(),b.f.tolist(),all_triangles=True)
        for q in a.v[::max(1,len(a.v)//37)]@rot:
            if bv.find_nearest(q,TOL)[0] is None and fallback_distance(b,q)>TOL:
                return None
        # Identical connectivity plus aligned vertices certifies the whole triangle surfaces.
        if a.f.shape==b.f.shape and len(a.v)==len(b.v) and np.array_equal(a.f,b.f):
            dist=float(np.linalg.norm(a.v@rot-b.v,axis=1).max())
            if dist<TOL:
                norms.append(dist)
                continue
        coords=cloud(a)@rot
        target=np.unique(b.v.round(6),axis=0)
        tree=KDTree(len(target))
        for i,v in enumerate(target):
            tree.insert(v,i)
        tree.balance()
        worst=0.
        for q in coords:
            near=bv.find_nearest(q,TOL)
            dist=near[3] if near[0] is not None else tree.find(q)[2]
            if dist>TOL:
                dist=fallback_distance(b,q)
                if dist>TOL:
                    return None
            worst=max(worst,dist)
        norms.append(worst)
    return max(norms)


def compare(x,y):
    if abs(x.area-y.area)>max(.02,.0015*y.area):
        return None
    transforms=[np.eye(3)]
    if len(x.v)==len(y.v):
        u,_,vt=np.linalg.svd(x.v.T@y.v)
        transforms.insert(0,u@np.diag([1,1,np.linalg.det(u@vt)])@vt)
    for signs in itertools.product((1.,-1.),repeat=3):
        transforms.append(x.axes@np.diag(signs)@y.axes.T)
        for perm in itertools.permutations(range(3)):
            transforms.append(np.eye(3)[list(perm)]@np.diag(signs))
    seen=set()
    for r in transforms:
        key=tuple(r.round(6).ravel())
        if key in seen or np.linalg.det(r)<.999:
            continue
        seen.add(key)
        if max(abs(np.ptp(x.v@r,axis=0)-y.size))>.025:
            continue
        error=surface_test(x,y,r)
        if error is not None:
            return round(error,6)
    return None


def source_rows():
    paths=[
        CASES/"holen-p001/0.1.0/data.json",
        CASES/"kycel-p001/0.3.0/soupis.json",
        CASES/"uchyceni-trupu/0.1.0/pozice.json",
        CASES/"uchyceni-trupu/0.2.0/pozice.json",
    ]
    rows={}
    for path in paths:
        data=read(path)
        for row in data.get("pieces",[]) if isinstance(data,dict) else data:
            art=row.get("i",row.get("id"))
            variant=row.get("k",row.get("variant"))
            group=tuple(row["source"])
            rows.setdefault((art,variant,group),[]).append(rel(path))
    return rows


def exterior(x,y):
    """Compare first exterior hits from six directions; internal interfaces cannot be first hits."""
    rotations=[]
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1.,-1.),repeat=3):
            r=np.eye(3)[list(perm)]@np.diag(signs)
            if np.linalg.det(r)>.99:
                delta=np.ptp(x.v@r,axis=0)-y.size
                rotations.append((max(abs(delta)),r))
    minimum=min(q for q,_ in rotations)
    if minimum>max(5.,max(y.size)*.15):
        return dict(min_max_odchylka_obalky_mm=round(minimum,4),stav="odlišná obálka")
    target=y.v-(y.v.max(0)+y.v.min(0))/2
    target_tree=BVHTree.FromPolygons(target.tolist(),y.f.tolist(),all_triangles=True)

    def cast(v,src_tree,grid):
        ext=np.maximum(np.ptp(v,axis=0),y.size)/2
        axis0=np.eye(3)
        ds=[]
        miss=0
        witness=None
        worst=-1.
        for k in range(3):
            h,l=(k+1)%3,(k+2)%3
            for u in np.linspace(-.97,.97,grid)*ext[h]:
                for w in np.linspace(-.97,.97,grid)*ext[l]:
                    for sign in (-1,1):
                        pos=axis0[h]*u+axis0[l]*w+sign*(ext[k]+1.)*axis0[k]
                        d=-sign*axis0[k]
                        a=src_tree.ray_cast(pos,d)[3]
                        b=target_tree.ray_cast(pos,d)[3]
                        if a is None or b is None:
                            miss+=int((a is None)!=(b is None))
                        else:
                            error=abs(a-b)
                            ds.append(error)
                            if error>worst:
                                worst=error
                                witness=dict(osa=k,smer=int(-sign),produkt=(pos+a*d).round(3).tolist(),katalog=(pos+b*d).round(3).tolist())
        arr=np.array(ds)
        return dict(spolecne=len(ds),pouze_jedna_silueta=miss,do_002_mm=int((arr<=.02).sum()),
                    median_mm=round(float(np.median(arr)),5),p95_mm=round(float(np.percentile(arr,95)),5),
                    max_mm=round(worst,5),kriticky_paprsek=witness) if ds else dict(spolecne=0,pouze_jedna_silueta=miss,do_002_mm=0)

    best=None
    for gap,r in rotations:
        if gap>minimum+.025:
            continue
        v=x.v@r
        v-=(v.max(0)+v.min(0))/2
        tree=BVHTree.FromPolygons(v.tolist(),x.f.tolist(),all_triangles=True)
        coarse=cast(v,tree,5)
        score=(coarse["spolecne"]-coarse["do_002_mm"]+coarse["pouze_jedna_silueta"],coarse.get("p95_mm",1e6),coarse.get("max_mm",1e6))
        if best is None or score<best[0]:
            best=(score,v,tree,r)
    _,v,tree,r=best
    return dict(obalky_produkt_katalog_mm=[np.ptp(v,axis=0).round(4).tolist(),y.size.round(4).tolist()],
                min_max_odchylka_obalky_mm=round(minimum,4),rotace=r.astype(int).tolist(),
                mrizka_na_pohled=[17,17],**cast(v,tree,17))


def catalog():
    composers=defaultdict(list)
    for path in sorted(CAT.glob("sestava-*/*/composer.json")):
        d=read(path)
        for c in d["components"]:
            if c.get("model"):
                composers[(path.parent/c["model"]).resolve()].append((rel(path),c))
    tracked=subprocess.check_output(["git","ls-tree","-r","--name-only",BASE_COMMIT,"--","completation"],cwd=ROOT,text=True,encoding="utf-8").splitlines()
    paths=sorted(ROOT/p for p in tracked if p.endswith("/model.blend") and p.split("/")[1][:3].isdigit() and int(p.split("/")[1][:3])<=94)
    refs={}
    for path in paths:
        ident=path.relative_to(CAT).parts[0][:3]
        bpy.ops.wm.open_mainfile(filepath=str(path))
        meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
        if not meshes:
            raise ValueError(path)
        variant=next((x[1]["variant"] for x in composers[path]),None)
        if not variant:
            variant=path.parts[path.parts.index("varianty")+1] if "varianty" in path.parts else "spolecna"
        version=next((x[1]["version"] for x in composers[path]),None)
        if version is None:
            version=path.parts[path.parts.index("revize")+1] if "revize" in path.parts else str(meshes[0].get("Revize","0.1.0"))
        ref=dict(artikl=ident,varianta=variant,revize=version,model=rel(path),model_sha256=digest(path),site=[o.name for o in meshes],
                 composer=[c for c,_ in composers[path]])
        shape=Shape.joined([Shape.from_blender(o) for o in meshes])
        ref.update(rozmery_mm=shape.size.round(4).tolist(),vrcholy=len(shape.v),plocha_mm2=round(shape.area,3))
        refs[rel(path)]=(ref,shape)
    return refs


def historical_summary(out):
    def evidence(rows,groups):
        hits=defaultdict(set)
        for r in rows:
            for m in r["shody"]:
                hits[m["model"]].add(r["objekt"])
            for m in r.get("vnejsi_povrch",[]):
                # The exterior grid alone can miss small bores. For a single
                # part there are no assembly interfaces to explain added area.
                if m.get("spolecne",0) and m["pouze_jedna_silueta"]==0 and m["max_mm"]<.02 and m["min_max_odchylka_obalky_mm"]<.02 and m["relativni_odchylka_plochy"]<.0015:
                    hits[m["model"]].add(r["objekt"])
        for g in groups:
            for m in g["shody"]:
                hits[m["model"]].add(" + ".join(g["objekty"]))
            for m in g["vnejsi_povrch"]:
                if m.get("spolecne",0)>0 and m.get("pouze_jedna_silueta")==0 and m.get("max_mm",100)<.02 and m["min_max_odchylka_obalky_mm"]<.02:
                    hits[m["model"]].add(" + ".join(g["objekty"]))
        return hits
    active=evidence(out["pozice"],out["skupiny"])
    historic=defaultdict(dict)
    for ver,snapshot in out["historie"].items():
        for model,names in evidence(snapshot["pozice"],snapshot["skupiny"]).items():
            if model not in active:
                historic[model][ver]=sorted(names)
    return [dict(model=k,historicke_pozice=historic[k]) for k in sorted(historic)]


def main():
    refs=catalog()
    rows=source_rows()
    paths_by_id=defaultdict(list)
    for path,(ref,_) in refs.items():
        paths_by_id[ref["artikl"]].append(path)
    assert set(paths_by_id)=={f"{n:03}" for n in range(1,95)}
    out=dict(datum="2026-12-16",vychozi_commit_katalogu=BASE_COMMIT,zdroje={},katalog=[r for r,_ in refs.values()],
        metoda="Délky v mm. Produkt a izolované modely jsou čteny v neutrální uložené světové poloze. SHA je z centrovaných světových vrcholů na 0,00001 mm a indexů triangulace. Shoda vyžaduje vlastní rotaci bez změny měřítka nebo zrcadlení a povrchovou odchylku do 0,005 mm oběma směry. Při shodné topologii se kontrolují odpovídající vrcholy, jinak vrcholy, středy hran a těžiště všech trojúhelníků. Předvýběr používá plochu, osy a šířky. Selhání registrace samo nevylučuje shodu. Rozměry jsou světový osový box. Podobná geometrie sama neurčuje zaměnitelnost ani účel.",pozice=[],skupiny=[],historie={})
    tested={}
    external={}
    for version,path in SNAPSHOTS.items():
        out["zdroje"][version]=dict(soubor=rel(path),sha256=digest(path))
        bpy.ops.wm.open_mainfile(filepath=str(path))
        objs={o.name:o for o in bpy.context.scene.objects if o.type=="MESH"}
        pieces={n:Shape.from_blender(o) for n,o in objs.items()}
        findings={n:dict(objekt=n,geometrie_sha256=p.hash,rozmery_mm=p.size.round(4).tolist(),
            deklarovany_artikl=objs[n].get("Artikl"),deklarovana_varianta=objs[n].get("Varianta"),
            shody=[],kandidati=[],skupiny=[],zdrojove_role=[]) for n,p in pieces.items()}
        groups=[]
        memberships=defaultdict(set)
        for (art,variant,names),sources in rows.items():
            for n in names:
                if n in objs:
                    memberships[n].add((art,variant))
                    findings[n]["zdrojove_role"].append(dict(artikl=art,varianta=variant,zdroj=sources))
            if not all(n in objs for n in names):
                continue
            if len(names)==1:
                continue
            p=Shape.joined([pieces[n] for n in names])
            possible=[k for k in paths_by_id[art] if refs[k][0]["varianta"]==variant]
            matches=[]
            for k in possible:
                key=(p.hash,k)
                if key not in tested:
                    tested[key]=compare(p,refs[k][1])
                if tested[key] is not None:
                    matches.append(dict(model=k,max_mm=tested[key]))
            measured=[]
            if art in {"030","034","047","051","091","093"}:
                for k in possible:
                    key=(p.hash,k)
                    if key not in external:
                        external[key]=exterior(p,refs[k][1])
                    measured.append(dict(model=k,**external[key]))
            g=dict(artikl=art,varianta=variant,objekty=names,zdroj=sources,shody=matches,
                   rozmery_mm=p.size.round(4).tolist(),vnejsi_povrch=measured)
            ix=len(groups)
            groups.append(g)
            for n in names:
                findings[n]["skupiny"].append(ix)
        for n,p in pieces.items():
            rec=findings[n]
            semantic=memberships[n].copy()
            if rec["deklarovany_artikl"]:
                semantic.add((str(rec["deklarovany_artikl"]).zfill(3),str(rec["deklarovana_varianta"])))
            for k,(ref,y) in refs.items():
                known=(ref["artikl"],ref["varianta"]) in semantic
                if not known and abs(p.area-y.area)>max(.02,.0015*y.area):
                    continue
                key=(p.hash,k)
                if key not in tested:
                    tested[key]=compare(p,y)
                err=tested[key]
                if err is not None:
                    m=dict(artikl=ref["artikl"],varianta=ref["varianta"],model=k,max_mm=err,
                        metoda="stejné původní polygony; jiná triangulace" if err>TOL else "obousměrná geometrická shoda")
                    if rec["deklarovany_artikl"]=="002" and known:
                        u,_,vt=np.linalg.svd(p.v.T@y.v)
                        r=u@np.diag([1,1,np.linalg.det(u@vt)])@vt
                        a=set(map(tuple,np.sort(p.f,axis=1)))
                        b=set(map(tuple,np.sort(y.f,axis=1)))
                        m["dukaz_polygonu"]=dict(vrcholu=len(p.v),shodne_puvodni_polygonove_smycky=p.poly==y.poly,
                            produkt_smycky_sha256=p.poly,katalog_smycky_sha256=y.poly,
                            max_odchylka_odpovidajicich_vrcholu_mm=round(float(np.linalg.norm(p.v@r-y.v,axis=1).max()),7),
                            trojuhelniku=len(a),zmenene_trojuhelniky_v_produktu=len(a-b),zmenene_trojuhelniky_v_katalogu=len(b-a))
                    rec["shody" if known else "kandidati"].append(m)
                elif known and (not rec["skupiny"] or rec["deklarovany_artikl"]):
                    rec["kandidati"].append(dict(artikl=ref["artikl"],varianta=ref["varianta"],model=k,max_mm=None))
                    if version!="produkt" and ref["artikl"] in ("045","081"):
                        if key not in external:
                            external[key]=exterior(p,y)
                        rec.setdefault("vnejsi_povrch",[]).append(dict(model=k,relativni_odchylka_plochy=abs(p.area-y.area)/y.area,**external[key]))
        if version=="produkt":
            out["pozice"]=list(findings.values())
            out["skupiny"]=groups
        else:
            out["historie"][version]=dict(pocet_siti=len(objs),skupiny=groups,pozice=[
                dict(objekt=n,geometrie_sha256=r["geometrie_sha256"],shody=r["shody"],kandidati=r["kandidati"],skupiny=r["skupiny"],**({"vnejsi_povrch":r["vnejsi_povrch"]} if "vnejsi_povrch" in r else {}))
                for n,r in findings.items()])
        print("AUDIT",version,len(pieces),len(groups),flush=True)
    out["historicky_potvrzene_modely_bez_dnesni_potvrzene_pozice"]=historical_summary(out)
    out["metoda"]+=" Výjimka pro shodné vstupní polygony i odpovídající vrcholy do 0,005 mm: vyčíslena změna triangulovaného povrchu při alternativních diagonálách do 0,05 mm. Vnější kontrola skupin sleduje první zásahy z ±X/Y/Z na mřížce 17×17 v každém pohledu. Vnitřní dělicí plochy jsou skryté, přístupné kapsy a hlavy šroubů zůstávají v měření. Shodné paprsky nejsou důkazem shody celého objemu. Historický přehled bere zdrojově podloženou úplnou shodu nebo shodu všech vnějších paprsků a obálky do 0,02 mm bez nesouhlasu siluet; nepřítomnost takové shody v dnešní sestavě sama o sobě neurčuje stav vydání."
    (OUT/"geometrie.json").write_text(json.dumps(out,ensure_ascii=False,separators=(",",":"),default=float)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()

