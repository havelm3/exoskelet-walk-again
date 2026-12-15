"""Measure the two small cover fasteners at explosion zero and save an actual mesh section for the figure."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from overit import *
def main():
    report=read(D/'overeni.json')
    assert digest(OUT/'sestava.blend')==report['new_sha']
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'sestava.blend'));sc=bpy.context.scene
    control=next(o for o in sc.objects if 'Rozpad' in o)
    assert control['Rozpad']==control['Kyčel °']==0
    measurements=[]; section={}
    direction=np.array([1.,0,0])
    for bolt in members(sc,'030','X+'):
        verts,_=geom(bolt);p=center(verts);p[0]=min(verts[:,0])-1
        obs={i:min(members(sc,i,'X+'),key=lambda ob:np.linalg.norm(center(geom(ob)[0])[1:]-p[1:])) for i in ('030','028','029','045','048')}
        bv={k:tree(*geom(o)) for k,o in obs.items()}
        def ray(i,offset,d):return intersections(bv[i],p+offset,d,30.)
        seat=[ray(i,[0,1.58,.01],direction) for i in ['030','048','028','029','045']]
        hole=ray('028',[0,.01,0],direction)[0];tip=ray('030',[0,.01,0],direction)[-1]
        radii=[];gaps=[]
        for xx in np.linspace(3.2,4.7,12):
            for ang in .13+np.arange(101)*math.tau/101:
                d=[0,math.cos(ang),math.sin(ang)]
                radial=ray('028',[xx,0,0],d)[0];male=ray('030',[xx,0,0],d)[0]
                radii.append(radial);gaps.append(radial-male)
        # Within a single azimuth the female radius stays constant along the screw axis.
        along=[ray('028',[xx,0,0],[0,1,0])[0] for xx in np.linspace(3.2,4.7,18)]
        result=dict(sroub=bolt.name,patka=obs['028'].name,film=obs['029'].name,
            mezera_pod_hlavou_mm=round(seat[1][0]-seat[0][1],4),zasunuti_mm=round(tip-seat[2][0],4),
            rezerva_ke_dnu_mm=round(hole-tip,4),prekryv_cel_clony_a_patky_mm=round(seat[1][1]-seat[2][0],4),
            film_mm=round(seat[3][1]-seat[3][0],4),mezery_pod_filmem_mm=[round(seat[3][0]-seat[2][1],4),round(seat[4][0]-seat[3][1],4)],
            prumer_pilotu_mm=[round(2*min(radii),4),round(2*max(radii),4)],zmena_polomeru_podel_osy_mm=round(np.ptp(along),4),
            radialni_mezera_bok_sroubu_pilot_mm=[round(min(gaps),4),round(max(gaps),4)])
        assert abs(result['mezera_pod_hlavou_mm'])<.001 and abs(result['zasunuti_mm']-2.1)<.001 and abs(result['rezerva_ke_dnu_mm']-.8)<.001
        assert np.ptp(along)<.001 and min(gaps)<-.19
        measurements.append(result)
        if '.001' in bolt.name:
            for i,b in bv.items():
                intervals=[]
                for y in np.linspace(-4.3,4.3,431):
                    hits=ray(i,[0,y,.003],direction)
                    if len(hits)%2:hits.append(31)
                    intervals.append([round(y,4),[[round(a-1,4),round(z-1,4)] for a,z in zip(hits[::2],hits[1::2])]])
                section[i]=intervals
    dump(D/'dosednuti-drobnych-dilu.json',dict(sha256=report['new_sha'],rozpad=0,kycel_stupne=0,hlavy=measurements))
    dump(D/'.pracovni/rez-sroubem.json',section)
if __name__=='__main__':main()

