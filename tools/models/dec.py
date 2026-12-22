import bpy,sys,numpy as np
d=np.load(sys.argv[1]);bpy.ops.wm.read_factory_settings(use_empty=True)
P=d['P'];U=d['U'];T=d['T'];_,ix,inv=np.unique(np.round(P,4),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();Q=inv[T];ok=(Q[:,0]!=Q[:,1])&(Q[:,1]!=Q[:,2])&(Q[:,0]!=Q[:,2]);Q=Q[ok];TT=T[ok]
_,k=np.unique(np.sort(Q,1),axis=0,return_index=True);Q=Q[k];TT=TT[k]
me=bpy.data.meshes.new('m');me.from_pydata(P[ix].tolist(),[],Q.tolist());uv=me.uv_layers.new();uv.data.foreach_set('uv',U[TT.ravel()].ravel().astype('f4'));o=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(o)
m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,int(d['n'])/len(Q));dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg).to_mesh();e.calc_loop_triangles();uv=e.uv_layers[0].data;K={};A=[[],[],[]];F=[]
for t in e.loop_triangles:
    f=[]
    for l,v in zip(t.loops,t.vertices):
        c=uv[l].uv;k=(v,round(c[0],4),round(c[1],4))
        if k not in K: K[k]=len(K);A[0].append(e.vertices[v].co[:]);A[1].append(e.vertices[v].normal[:]);A[2].append(c[:])
        f.append(K[k])
    F.append(f)
np.savez(sys.argv[2],P=A[0],N=A[1],U=A[2],T=F)
