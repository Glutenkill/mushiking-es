"""python3 inserta.py original.gba guion.csv salida.gba
Parchea la búsqueda de glifos, añade la letra de parejas e inserta la columna 'espanol'."""
import sys,csv,re,struct,zlib,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from asm import asm
from letra import build,byte,pixels,EXTRA
FONT,TAB,N=0x1e3ac58,0x8964f0,787
ROW0=563;BASE=ROW0*16;NEW=FONT+ROW0*1152;CODE=0x1ed904c;TEXT=(NEW+96*96//16*1152+0xfff)&~0xfff;END=0x1fe0100
CTRL=re.compile(r'(\t[cs]\d|\*[csSk]\d|\*y[１２]?|\*n|\n)')
def unesc(s): return re.sub(r'\\(x[0-9a-f]{2}|.)',lambda m:{'n':'\n','t':'\t','\\':'\\'}.get(m[1]) or chr(int(m[1][1:],16)),s)
def ajusta(s,avisos=None):
    """Evita huecos visibles: pasa signos o espacios al otro lado de un código de color o velocidad."""
    t=CTRL.split(s)
    for i in range(0,len(t)-1,2):
        if t[i+1][:2] not in ('*c','*s','*S','*y','\tc','\ts') or len(t[i])%2==0: continue
        j=i+2
        while j<len(t)-1 and t[j]=='' and t[j+1][:2] in ('*c','*s','*S','*y','\tc','\ts'): j+=2
        if t[j]=='' and (j==len(t)-1 or t[j+1]=='\n'): continue   # fin de línea: el relleno no se ve
        if t[j][:1] and t[j][0] in ' .,!?:;)»': t[i]+=t[j][0];t[j]=t[j][1:]
        elif t[i][-1] in ' ¡¿(«': t[i+2]=t[i][-1]+t[i+2];t[i]=t[i][:-1]
        elif avisos is not None: avisos.append(s)
    return t
def encode(s):
    if s[:1]=='^': return s[1].encode()+encode(s[2:])   # prefijo de 1 byte del juego
    F=build();o=b''
    for i,p in enumerate(ajusta(s)):
        if i&1: o+=p.encode('cp932');continue
        for j,q in enumerate(re.split(r'([△○◎・☆★αβγμ⑩\u3000]+)',p)):
            if j&1: o+=q.encode('cp932');continue
            for c in q:
                if c not in F: raise ValueError('sin glifo: %r en %r'%(c,s))
            if len(q)&1:q+=' '
            o+=bytes(byte(c) for c in q)
    return o
def font():
    F=build();G={byte(c):pixels(r) for c,r in F.items()};blank=pixels([])
    out=bytearray(96*96//16*1152)
    for a in range(96):
        for b in range(96):
            i=a*96+b;l=G.get(a+32,blank);r=G.get(b+32,blank)
            for y in range(12):
                px=l[y]+r[y];o=(i//16)*1152+y*96+(i%16)*6
                out[o:o+6]=bytes(px[x]|px[x+1]<<4 for x in range(0,12,2))
    return out
LOOKUP=f'''
 lsrs r1,r0,#8
 cmp r1,#0x80
 bhs 3f
 movs r2,#0xff
 ands r2,r0
 subs r1,#0x20
 blt 2f
 subs r2,#0x20
 blt 2f
 movs r3,#96
 muls r1,r3,r1
 adds r1,r1,r2
 ldr r0,={BASE}
 adds r0,r0,r1
 bx lr
3: push {{r4,r5}}
 ldr r1,={0x8000000+TAB:#x}
 movs r2,#0
 movs r5,#0
 mvns r5,r5
 ldr r3,={N}
4: ldrh r4,[r1]
 cmp r4,r0
 bne 5f
 movs r5,r2
5: adds r1,#2
 adds r2,#1
 cmp r2,r3
 blt 4b
 movs r0,r5
 pop {{r4,r5}}
 bx lr
2: movs r0,#0
 mvns r0,r0
 bx lr
.align 2
.ltorg
'''
def bl(a,t):
    v=t-(a+4);assert -0x400000<=v<0x400000
    return struct.pack('<HH',0xf000|(v>>12)&0x7ff,0xf800|(v>>1)&0x7ff)
VEN=0xf84c   # hueco que deja el primer bucle sustituido
def parche(R):
    assert not any(R[CODE:END]),'zona libre ocupada'
    code=asm(LOOKUP);R[CODE:CODE+len(code)]=code
    f=font();R[NEW:NEW+len(f)]=f
    # (dirección, bytes originales esperados al principio, antes, después, salto)
    sites=[(0xf840,'0125','ldrh r0,[r1]','adds r5,r0,#0',0xf872),
           (0xf8fa,'0123','ldrh r0,[r6]','adds r3,r0,#0\n adds r1,r7,#1\n mov r8,r1',0xf92e),
           (0xf9e4,'0127','ldrh r0,[r1]','adds r7,r0,#0\n adds r0,r6,#1\n mov r9,r0\n add r5,sp,#0x18',0xfa1a),
           (0xfa74,'0125','ldrh r0,[r1]','adds r5,r0,#0',0xfaa6)]
    for a,orig,pre,post,go in sites:
        assert R[a:a+2].hex()==orig,(hex(a),R[a:a+2].hex())
        x=asm(pre);y=asm(post);p=x+bl(a+len(x),VEN)+y
        here=a+len(p);p+=struct.pack('<H',0xe000|((go-(here+4))>>1)&0x7ff)
        R[a:a+len(p)]=p
    v=asm('ldr r3,[pc,#0]\n bx r3')+struct.pack('<I',0x8000000+CODE+1)
    R[VEN:VEN+len(v)]=v
def main(orig,guion,sal):
    A=open(orig,'rb').read();assert zlib.crc32(A)==0x7AC9FFBF,'ROM distinta'
    R=bytearray(A);parche(R);t=TEXT;n=mov=0;largas=[]
    for r in csv.DictReader(open(guion,encoding='utf-8-sig')):
        if not r['espanol']:continue
        jp,es=unesc(r['japones']),unesc('' if r['espanol']=='<vacio>' else r['espanol'])
        if r['id']!='386E54' and [c for c in CTRL.findall(jp) if c!='\n']!=[c for c in CTRL.findall(es) if c!='\n'] and sorted(c for c in CTRL.findall(jp) if c!='\n')!=sorted(c for c in CTRL.findall(es) if c!='\n'):
            raise ValueError('códigos distintos en '+r['id'])
        b=encode(es);o=int(r['id'],16);L=int(r['bytes']);n+=1
        assert A[o:o+L]==jp.encode('cp932'),r['id']
        if any(len(CTRL.sub('',l))>36 for l in es.split('\n')):largas.append(r['id'])
        if len(b)<=L:R[o:o+L]=b+b'\0'*(L-len(b))
        else:
            assert t+len(b)+1<END,'sin espacio';R[t:t+len(b)+1]=b+b'\0'
            for p in r['punteros'].split():
                p=int(p,16)
                if not (p<0x8c0000 or p>=0x1eb0000):
                    # zona de datos: sólo si está en una tabla (≥2 punteros a texto cerca)
                    def isp(v):
                        a=v-0x8000000;return 0x370000<=a<0x4a0000 or 0x8b0000<=a<0x8c0000
                    if sum(1 for q in range(p-32,p+36,4) if q!=p and isp(struct.unpack_from('<I',A,q)[0]))<2:continue
                assert struct.unpack_from('<I',R,p)[0]==0x8000000+o
                struct.pack_into('<I',R,p,0x8000000+t)
            t=(t+len(b)+4)&~3;mov+=1
    open(sal,'wb').write(R)
    print(n,'textos,',mov,'reubicados, líneas >36:',largas,'CRC32 %08X'%zlib.crc32(R))
if __name__=='__main__':main(*sys.argv[1:])
