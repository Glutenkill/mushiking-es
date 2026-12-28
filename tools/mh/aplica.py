"""python3 aplica.py guion.csv guion/*.txt  -> rellena 'espanol' (también en las entradas repetidas)"""
import csv,sys,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from inserta import encode,ajusta,unesc
R=list(csv.DictReader(open(sys.argv[1],encoding='utf-8-sig')));I={r['id']:r for r in R}
T={}
for f in sys.argv[2:]:
    for l in open(f,encoding='utf-8'):
        l=l.rstrip('\n')
        if l:
            k,v=l.split('|',1);T[I[k]['japones']]=v
for r in R:
    if r['japones'] in T:r['espanol']=T[r['japones']]
w=csv.DictWriter(open(sys.argv[1],'w',newline='',encoding='utf-8-sig'),R[0].keys());w.writeheader();w.writerows(R)
code=re.compile(r'\\t[cs]\d|\*[csSk]\d|\*y|\*n')
mal=[]
for j,v in T.items():
    if v=='<vacio>':continue
    a,b=j.split('\\n'),v.split('\\n')
    if len(a)!=len(b):mal.append(('saltos',v))
    if sorted(code.findall(j))!=sorted(code.findall(v)):mal.append(('códigos',v))
    mal+=[('largo',x) for x in b if len(code.sub('',x))>36]
    av=[];ajusta(unesc(v),av);encode(unesc(v))
    mal+=[('hueco',v)]*bool(av)
print(len(T),'traducciones;',sum(1 for r in R if r['espanol']),'entradas con español')
for m in mal:print(m)
