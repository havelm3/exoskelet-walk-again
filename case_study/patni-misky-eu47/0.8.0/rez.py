import bpy,numpy as np
s=bpy.context.scene
def geom(o):
    m=o.data;m.calc_loop_triangles();P=np.asarray(o.matrix_world);v=np.array([i.co[:] for i in m.vertices])@P[:3,:3].T+P[:3,3];return 1000*v,np.array([i.vertices[:] for i in m.loop_triangles])
def section(v,f,z):
    tri=v[f];rr=tri[(tri[:,:,2].min(1)<=z)&(tri[:,:,2].max(1)>z)];hits=[]
    for b in rr:
        for i,j in ((0,1),(1,2),(2,0)):
            p,q=b[i],b[j]
            if (p[2]<=z<q[2]) or (q[2]<=z<p[2]):hits.append(p+(q-p)*(z-p[2])/(q[2]-p[2]))
    if not hits:return None
    h=np.array(hits);return np.round([h.min(0),h.max(0),(h.min(0)+h.max(0))/2],2).tolist()
if __name__=='__main__':
    for o in s.objects:
        if 'X−' in o.name or o.type!='MESH':continue
        if any(k in o.name for k in ('Holenní spojka','Pouzdro |','Výsuvná lišta','nosná čelist','šroub dělené','nosným přípojem','nosný pás','opěrná hlava na vn')):
            v,f=geom(o);print(o.name,np.round(v.min(0),1),np.round(v.max(0),1),flush=True)
            if 'Holenní spojka' in o.name:
                for z in range(170,461,10):
                    print(z,section(v,f,z))
