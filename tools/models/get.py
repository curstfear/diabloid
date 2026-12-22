# get.py -p ассет...  превью;  get.py -l ассет...  список файлов;  get.py ассет[:подстрока,подстрока] ... скачать
import json,sys,os,re,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
P={}
for n in ['polyhaven','opengameart','ambientcg']:
    for k,v in json.load(open(f'mir/plan/{n}.json'))['assets'].items(): P[k]=(v['repo'],v['meta'])
B='https://raw.githubusercontent.com/zuujis-cc0/'
def raw(r,p): return urllib.request.urlopen(B+r+'/HEAD/'+urllib.parse.quote(p,safe='/'),timeout=50).read()
def man(r):
    f=f'man/{r}.tsv'
    if not os.path.exists(f): os.makedirs('man',exist_ok=True);open(f,'wb').write(raw(r,'MANIFEST.tsv'))
    return [(l.split('\t')[0],int(l.split('\t')[1])) for l in open(f).read().splitlines()[1:]]
def one(a,ext):
    r=P[a][0]
    for e in ext:
        try: d=raw(r,f'previews/{a}.{e}'); os.makedirs('prev',exist_ok=True); open(f'prev/{a}.{e}','wb').write(d); return a
        except Exception: pass
    return a+' НЕТ ПРЕВЬЮ'
if __name__=='__main__':
    m=sys.argv[1]; L=sys.argv[2:] if m in('-p','-l') else sys.argv[1:]
    with ThreadPoolExecutor(16) as ex:
        if m=='-p': print('; '.join(x for x in ex.map(lambda a:one(a,['png','jpg','webp']),L) if 'НЕТ' in x)); sys.exit()
        list(ex.map(man,{P[a.split(':')[0]][0] for a in L}))
        J=[]
        for a in L:
            a,_,flt=a.partition(':');r,meta=P[a];F=[(p,s) for p,s in man(r) if p.startswith(a+'/')]
            if flt: F=[(p,s) for p,s in F if any(re.search(q,p) for q in flt.split(','))]
            print(f'== {a} [{r}] {meta.get("authors")} {sum(s for _,s in F)//1024}К')
            if m=='-l': print('\n'.join(f'   {s//1024}К {p[len(a)+1:]}' for p,s in F[:26]))
            else: J+=[(r,p) for p,s in F]
        def dl(j):
            r,p=j;o='a/'+p
            if os.path.exists(o): return
            for t in range(3):
                try: d=raw(r,p);break
                except Exception as e: err=e
            else: return print('ОШИБКА',p,err)
            os.makedirs(os.path.dirname(o),exist_ok=True);open(o,'wb').write(d)
        list(ex.map(dl,J))
