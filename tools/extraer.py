"""python3 extraer.py rom.gba salida.csv"""
import sys,struct,re,csv
d=open(sys.argv[1],'rb').read()
P={}
for i in range(0,len(d),4):
    v=struct.unpack_from('<I',d,i)[0]
    if 0x8000000<=v<0xA000000:P.setdefault(v-0x8000000,[]).append(i)
kana=re.compile(rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96])')
def sin_kana(s):   # solo kanji, signos o cifras
    return any(ord(c)>0x3000 for c in s) and all(c in '\n*csnky0123' or (ord(c)>=0x3000 and not ('\uff61'<=c<='\uff9f' or '\ue000'<=c<='\uf8ff')) for c in s)
rows=[]
for t in sorted(P):
    if not(0x370000<=t<0x4a0000 or 0x8b0000<=t<0x8c0000):continue
    e=d.find(b'\0',t,t+600)
    if e<=t:continue
    b=d[t:e]
    try:s=b.decode('cp932')
    except UnicodeDecodeError:continue
    if not(kana.search(b) or sin_kana(s)):continue
    x=s.replace('\\','\\\\').replace('\n','\\n').replace('\t','\\t')
    x=re.sub(r'[\x00-\x1f]',lambda m:'\\x%02x'%ord(m[0]),x)
    rows.append(('%06X'%t,' '.join('%06X'%p for p in P[t]),len(b),x,''))
with open(sys.argv[2],'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['id','punteros','bytes','japones','espanol']);w.writerows(rows)
print(len(rows),'entradas,',len({r[3] for r in rows}),'distintas')
