from rig import *
MP={'pelvis':'hips','spine_01':'spine','spine_02':'chest','Head':'head'}
for s in 'lr': MP.update({f'upperarm_{s}':f'upperarm.{s}',f'lowerarm_{s}':f'lowerarm.{s}',f'hand_{s}':f'hand.{s}',f'thigh_{s}':f'upperleg.{s}',f'calf_{s}':f'lowerleg.{s}',f'foot_{s}':f'foot.{s}',f'ball_{s}':f'toes.{s}'})
def loadg(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),b[28+n:]
class Src:
    def __init__(s,f):
        from anims import acc,interp
        s.acc,s.interp=acc,interp;s.j,s.b=loadg(f);j=s.j;N=j['nodes'];s.par={c:i for i,x in enumerate(N) for c in x.get('children',[])};sk=j['skins'][0];ib=acc(j,s.b,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        s.id={N[i]['name']:i for i in sk['joints']};s.rest={N[i]['name']:np.linalg.inv(m) for i,m in zip(sk['joints'],ib)};s.an={a['name']:a for a in j['animations']}
        J={'root':np.zeros(3)};r=lambda n:s.rest[n][:3,3].copy();J.update(hips=r('pelvis'),spine=r('spine_01'),chest=r('spine_02'),head=r('Head'))
        for q in 'lr': J.update({f'upperarm.{q}':r(f'upperarm_{q}'),f'lowerarm.{q}':r(f'lowerarm_{q}'),f'wrist.{q}':r(f'hand_{q}'),f'upperleg.{q}':r(f'thigh_{q}'),f'lowerleg.{q}':r(f'calf_{q}'),f'foot.{q}':r(f'foot_{q}'),f'toes.{q}':r(f'ball_{q}')})
        s.leg=(J['upperleg.l'][1]);s.B=finish(J);s.pel=r('pelvis')
    def clip(s,name,t0=0,t1=None,fps=24,inplace=True):
        a=s.an[name];N=s.j['nodes'];tr={};mx=0
        for c in a['channels']:
            q=a['samplers'][c['sampler']];k=s.acc(s.j,s.b,q['input'])[:,0];v=s.acc(s.j,s.b,q['output']);mx=max(mx,k[-1])
            if q.get('interpolation')=='CUBICSPLINE': v=v.reshape(len(k),3,-1)[:,1]
            tr[(c['target']['node'],c['target']['path'])]=(k,v)
        t1=mx if t1 is None else min(t1,mx);n=max(2,int(round((t1-t0)*fps))+1);T=np.linspace(t0,t1,n);loc={}
        for i,x in enumerate(N):
            R=np.tile(np.eye(4),(n,1,1));q=x.get('rotation',[0,0,0,1]);qs=s.interp(T,*tr[(i,'rotation')],True) if (i,'rotation') in tr else np.tile(q,(n,1));ts=s.interp(T,*tr[(i,'translation')]) if (i,'translation') in tr else np.tile(x.get('translation',[0,0,0]),(n,1));sc=x.get('scale',[1,1,1])
            for f in range(n): R[f,:3,:3]=q2m(qs[f])*np.array(sc)
            R[:,:3,3]=ts;loc[i]=R
        W={}
        def w(i):
            if i not in W: W[i]=w(s.par[i])@loc[i] if i in s.par else loc[i]
            return W[i]
        out={};rw={'root':np.tile(np.eye(3),(n,1,1))}
        for u,b in MP.items():
            D=w(s.id[u])[:,:3,:3];D=D/np.linalg.norm(D,axis=1,keepdims=True);R0=s.rest[u][:3,:3];R0=R0/np.linalg.norm(R0,axis=0);rw[b]=D@R0.T@s.B[b][:3,:3]
        for q in 'lr':
            a0=s.B['wrist.'+q][:3,:3];h=rw['hand.'+q];l=rw['lowerarm.'+q]@s.B['lowerarm.'+q][:3,:3].T@a0;rw['wrist.'+q]=l
            rw['handslot.'+q]=h@s.B['hand.'+q][:3,:3].T@s.B['handslot.'+q][:3,:3]
        tt=T-t0
        for b in BN[1:]:
            L=rw[PAR[b]].transpose(0,2,1)@rw[b];out[b]=(tt,np.array([m2q(x) for x in L]))
        p=w(s.id['thigh_l'])[:,:3,3]/2+w(s.id['thigh_r'])[:,:3,3]/2;p=p*(.93*K/s.leg);
        if inplace: 
            for ax in (0,2):
                d=np.linspace(p[0,ax],p[-1,ax],n);p[:,ax]-=d
        out['@']=(tt,p);return out
def extra(CL):
    A=Src('moor/animations/UAL1.glb');B=Src('moor/animations/UAL2.glb');print('UAL1',{k:round(max(A.acc(A.j,A.b,q['input'])[-1,0] for q in a['samplers'][:1]),2) for k,a in A.an.items()})
    print('UAL2',{k:round(max(B.acc(B.j,B.b,q['input'])[-1,0] for q in a['samplers'][:1]),2) for k,a in B.an.items()})
    for n,(S,c,*r) in PICK(A,B).items(): CL[n]=S.clip(c,*r)
def PICK(A,B): return {'Idle':(A,'Idle_Loop'),'Running_A':(A,'Jog_Fwd_Loop'),'Running_B':(A,'Sprint_Loop'),'Walking_A':(A,'Walk_Loop'),'Walking_D_Skeletons':(B,'Zombie_Walk_Fwd_Loop'),'Z_Idle':(B,'Zombie_Idle_Loop'),'Z_Scratch':(B,'Zombie_Scratch'),'Sword_Idle':(A,'Sword_Idle'),'Sword_A':(B,'Sword_Regular_A'),'Sword_B':(B,'Sword_Regular_B'),'Sword_C':(B,'Sword_Regular_C'),'Hit_Chest':(A,'Hit_Chest'),'Death01':(A,'Death01'),'Hook':(B,'Melee_Hook')}
