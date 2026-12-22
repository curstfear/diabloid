# анимации KayKit -> общий скелет: только повороты + перенос таза, пересчитанный под новую длину ног; часть клипов из UAL
import sys,os;os.chdir(os.path.dirname(os.path.abspath(__file__)))
from rig import *
b=gzip.open('b/anims_kk.glb.gz').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bin_=b[28+n:]
CT={5126:('<f4',4),5121:('u1',1),5122:('<i2',2),5120:('i1',1),5123:('<u2',2)};NC=dict(SCALAR=1,VEC3=3,VEC4=4,MAT4=16)
def acc(j,bin_,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t,s=CT[a['componentType']];c=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',s*c)
    x=np.frombuffer(bin_,'u1',st*(a['count']-1)+s*c,o);x=np.lib.stride_tricks.as_strided(x,(a['count'],s*c),(st,1)).copy().view(t).astype(float)
    if a.get('normalized'): x=np.maximum(x/{5120:127,5121:255,5122:32767,5123:65535}[a['componentType']],-1)
    return x
def interp(t,k,v,q=False):
    i=np.clip(np.searchsorted(k,t,'right')-1,0,max(0,len(k)-2));i2=np.minimum(i+1,len(k)-1);f=np.clip((t-k[i])/np.maximum(k[i2]-k[i],1e-6),0,1)[:,None];a,b=v[i],v[i2]
    if q: b=np.where((a*b).sum(1,keepdims=True)<0,-b,b)
    r=a+(b-a)*f
    return r/np.linalg.norm(r,axis=1,keepdims=True) if q else r
LEG=.93*K;H0=.519;RT=LEG/H0;CL={}
for a in j['animations']:
    tr={};
    for c in a['channels']: s=a['samplers'][c['sampler']];tr[(j['nodes'][c['target']['node']]['name'],c['target']['path'])]=(acc(j,bin_,s['input'])[:,0],acc(j,bin_,s['output']))
    dur=max(k[-1] for k,_ in tr.values());t=np.linspace(0,dur,max(2,int(round(dur*24))+1));out={}
    for (nm,p),(k,v) in tr.items():
        if p=='rotation' and nm in BN and nm not in('root',): out[nm]=(t,interp(t,k,v,True))
    hp=interp(t,*tr[('hips','translation')]);hr=out['hips'][1] if 'hips' in out else np.tile([0,0,0,1.],(len(t),1))
    up=np.stack([q2m(q)@[0,.113,0] for q in hr]);pos=(hp+up)*RT;out['@']=(t,pos);CL[a['name']]=out
if __name__=='__main__':
    G=Glb();ids={x:G.node(name=x) for x in BN};G.j['scenes'][0]['nodes']=list(ids.values());TA={}
    try:
        from ual import extra; extra(CL)
    except ImportError: pass
    for n,o in CL.items():
        ch=[];sa=[]
        for b_,(t,v) in o.items():
            tk=(len(t),round(float(t[-1]),4))
            if tk not in TA: TA[tk]=G.acc(t.astype('<f4')[:,None],'SCALAR',5126,mm=True)
            if b_=='@':
                if np.ptp(v,axis=0).max()<1e-4: v=v[[0,-1]];q=(2,tk[1]);TA.setdefault(q,G.acc(np.array([[0],[t[-1]]],'<f4'),'SCALAR',5126,mm=True));tk=q
                sa.append(dict(input=TA[tk],output=G.acc(v.astype('<f4'),'VEC3',5126)));pth='translation';nd=ids['hips']
            else:
                v=v.copy()
                for i in range(1,len(v)):
                    if v[i]@v[i-1]<0: v[i]*=-1
                if np.ptp(v,axis=0).max()<2e-3: v=v[[0,-1]];q=(2,tk[1]);TA.setdefault(q,G.acc(np.array([[0],[t[-1]]],'<f4'),'SCALAR',5126,mm=True)) if q not in TA else 0;tk=q
                sa.append(dict(input=TA[tk],output=G.acc(np.round(v*32767).astype('<i2'),'VEC4',5122,norm=True)));pth='rotation';nd=ids[b_]
            ch.append(dict(sampler=len(sa)-1,target=dict(node=nd,path=pth)))
        G.j['animations'].append(dict(name=n,channels=ch,samplers=sa))
    G.save('b/anims.glb.gz');print(len(CL),'клипов')
