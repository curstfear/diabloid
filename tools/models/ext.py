# извлекает из исходника меш (упрощённый) с весами по костям источника -> npz. запуск: ext.py job.json
import sys,json,os,numpy as np,bpy,bmesh,mathutils
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True);e=f.rsplit('.',1)[1].lower()
    {'fbx':lambda:bpy.ops.import_scene.fbx(filepath=f),'glb':lambda:bpy.ops.import_scene.gltf(filepath=f),'gltf':lambda:bpy.ops.import_scene.gltf(filepath=f),'obj':lambda:bpy.ops.wm.obj_import(filepath=f),'blend':lambda:bpy.ops.wm.open_mainfile(filepath=f)}[e]()
def run(J):
    load(os.path.abspath(J['src']));S=bpy.context.scene
    for o in bpy.data.objects:
        if o.type=='ARMATURE': o.data.pose_position='REST'; o.animation_data_clear()
    arm=next((o for o in bpy.data.objects if o.type=='ARMATURE'),None)
    joints={b.name.split(':')[-1]:list(arm.matrix_world@b.head_local) for b in arm.data.bones} if arm else {}
    tails={b.name.split(':')[-1]:list(arm.matrix_world@b.tail_local) for b in arm.data.bones} if arm else {}
    objs=[o for o in S.objects if o.type=='MESH' and o.name not in J.get('skip',[]) and (not J.get('only') or any(q in o.name for q in J['only']))]
    out=dict(P=[],N=[],U=[],T=[],M=[],W=[]);mats=[];gn=[];nv=0;tris0=0
    rat=J.get('ratios',{})
    tot=sum(sum(len(p.vertices)-2 for p in o.data.polygons)*rat.get(o.name,1) for o in objs)
    for o in objs:
        if o.name not in bpy.context.view_layer.objects: continue
        o.hide_set(False);o.hide_viewport=False
        for m in list(o.modifiers):
            if m.type!='ARMATURE': o.modifiers.remove(m)
        o.modifiers.clear()
        me=o.data
        if me.shape_keys:
            kv=[v.co.copy() for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices];o.shape_key_clear();me=o.data
            for v,c in zip(me.vertices,kv): v.co=c
        if me.users>1: o.data=me=me.copy()
        bm=bmesh.new();bm.from_mesh(me)
        dm=[i for i,m in enumerate(me.materials) if m and m.name in J.get('dropmat',[])]
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in dm],context='FACES')
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=J.get('weld',1e-5)/max(1e-9,abs(o.matrix_world.to_scale()[0])));bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
        n=len(me.polygons);tris0+=n;r=min(1,J.get('tris',1e9)/tot*rat.get(o.name,1))
        if r<.99:
            d=o.modifiers.new('d','DECIMATE');d.ratio=r;d.use_collapse_triangulate=True
            if J.get('sym'): d.use_symmetry=True;d.symmetry_axis='X'
        dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
        if hasattr(me,'corner_normals'): cn=np.array([c.vector[:] for c in me.corner_normals])
        if J.get('smooth',1): 
            vn=np.array([v.normal[:] for v in me.vertices])
        uvl=me.uv_layers[J['uv']] if J.get('uv') and J['uv'] in me.uv_layers else me.uv_layers[0]
        uv=np.array([l.uv[:] for l in uvl.data]);mw=np.array(o.matrix_world);nm=np.linalg.inv(mw[:3,:3]).T
        vp=np.array([v.co[:] for v in me.vertices])@mw[:3,:3].T+mw[:3,3]
        vg={g.index:g.name.split(':')[-1] for g in o.vertex_groups};vw=[{vg[g.group]:g.weight for g in v.groups if g.group in vg and g.weight>1e-3} for v in me.vertices]
        key={};
        mk=[]
        for m in me.materials: 
            q=m.name if m else '-'; 
            if q not in mats: mats.append(q)
            mk.append(mats.index(q))
        if not mk:
            if '-' not in mats: mats.append('-')
            mk=[mats.index('-')]
        flip=np.linalg.det(mw[:3,:3])<0
        for t in me.loop_triangles:
            mi=mk[min(t.material_index,len(mk)-1)];ids=[]
            for l,v in zip(t.loops,t.vertices):
                sm=J.get('smooth',1);nn=vn[v] if sm==2 else cn[l]
                k=(v,mi,round(uv[l][0],4),round(uv[l][1],4))+(() if sm==2 else tuple(np.round(nn,1)))
                if k not in key:
                    key[k]=nv;nv+=1;out['P'].append(vp[v]);q=nm@nn;out['N'].append(q/(np.linalg.norm(q)+1e-9));out['U'].append(uv[l]);out['M'].append(mi);out['W'].append(vw[v])
                ids.append(key[k])
            out['T'].append(ids[::-1] if flip else ids)
    nm=sorted({k for w in out['W'] for k in w});W=np.zeros((nv,len(nm)),np.float32)
    for i,w in enumerate(out['W']):
        for k,x in w.items(): W[i,nm.index(k)]=x
    if len(nm): W/=np.maximum(W.sum(1,keepdims=True),1e-6)
    np.savez_compressed(J['out'],P=np.array(out['P'],np.float32),N=np.array(out['N'],np.float32),U=np.array(out['U'],np.float32),T=np.array(out['T'],np.int32),M=np.array(out['M'],np.int32),W=W,bones=np.array(nm),mats=np.array(mats),jn=np.array(list(joints)),jp=np.array(list(joints.values()),np.float32),jt=np.array(list(tails.values()),np.float32))
    for i,n in J.get('images',{}).items():
        im=bpy.data.images[i];im.filepath_raw=os.path.abspath(n);im.file_format='PNG';im.save()
    P=np.array(out['P']);print('#',os.path.basename(J['out']),'трис',tris0,'->',len(out['T']),'верш',nv,'мат',mats,'габ',np.round(P.min(0),2),np.round(P.max(0),2),flush=True)
if __name__=='__main__':
    for J in json.load(open(sys.argv[1])): 
        try: run(J)
        except Exception as e:
            import traceback;print('# ОШ',J['out'],traceback.format_exc()[-600:])
