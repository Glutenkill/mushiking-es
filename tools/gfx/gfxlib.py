import struct,sys
sys.path.insert(0,'/home/claude/w')
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
def lzc(data):
    """Compresor LZ77 GBA (tipo 0x10) con análisis óptimo."""
    n=len(data);INF=1<<30
    # coste en bits: literal 9, copia 17
    best=[INF]*(n+1);best[0]=0;prev=[None]*(n+1)
    from collections import defaultdict
    h=defaultdict(list)
    for i in range(n):
        if best[i]==INF:continue
        # literal
        if best[i]+9<best[i+1]:best[i+1]=best[i]+9;prev[i+1]=(i,0,0)
        if i+3<=n:
            k=data[i:i+3]
            cand=h[k][-64:]
            bl=0;bd=0
            for j in reversed(cand):
                d=i-j
                if d>4096:break
                l=0
                while l<18 and i+l<n and data[j+l]==data[i+l]:l+=1
                if l>=3:
                    for ll in range(3,l+1):
                        if best[i]+17<best[i+ll]:best[i+ll]=best[i]+17;prev[i+ll]=(i,ll,d)
        h[data[i:i+3]].append(i) if i+3<=n else None
    # reconstruir
    toks=[];p=n
    while p>0:
        i,l,d=prev[p];toks.append((l,d,i));p=i
    toks.reverse()
    out=bytearray([0x10,n&255,n>>8&255,n>>16&255])
    for g in range(0,len(toks),8):
        grp=toks[g:g+8];flag=0;body=bytearray()
        for k,(l,d,i) in enumerate(grp):
            if l:
                flag|=0x80>>k;x=((l-3)<<12)|(d-1);body+=bytes([x>>8,x&255])
            else:body.append(data[i])
        out.append(flag);out+=body
    return bytes(out)
def unlz(b,o):
    n=b[o+1]|b[o+2]<<8|b[o+3]<<16;out=bytearray();p=o+4
    while len(out)<n:
        f=b[p];p+=1
        for i in range(8):
            if len(out)>=n:break
            if f&(0x80>>i):
                x=b[p]<<8|b[p+1];p+=2;l=(x>>12)+3;d=(x&0xfff)+1
                for _ in range(l):out.append(out[-d])
            else:out.append(b[p]);p+=1
    return bytes(out)
def tiles_to_img(d,groups,H):
    """groups: [(tile_inicio,ancho_px)] -> imagen P de índices, tiles 4bpp en orden 1D por sprite"""
    W=sum(w for _,w in groups);im=Image.new('P',(W,H));px=im.load();X=0
    for st,w in groups:
        tw=w//8;th=H//8
        for ty in range(th):
            for tx in range(tw):
                t=st+ty*tw+tx
                for y in range(8):
                    for x in range(8):
                        v=d[t*32+y*4+x//2];px[X+tx*8+x,ty*8+y]=(v>>4) if x&1 else v&15
        X+=w
    return im
def img_to_tiles(im,groups,H,size):
    px=im.load();d=bytearray(size);X=0
    for st,w in groups:
        tw=w//8;th=H//8
        for ty in range(th):
            for tx in range(tw):
                t=st+ty*tw+tx
                for y in range(8):
                    for x in range(0,8,2):
                        a=px[X+tx*8+x,ty*8+y];b=px[X+tx*8+x+1,ty*8+y]
                        d[t*32+y*4+x//2]=a|b<<4
        X+=w
    return bytes(d)
def font(name,size,var=None):
    f=ImageFont.truetype(name,size)
    if var:
        try:f.set_variation_by_name(var)
        except Exception as e:print('var',e)
    return f
def mask(text,f,W,H,x0=None,y0=0,arch=0,scale=4,tracking=0,shear=0):
    """máscara binaria del texto, con curvatura vertical opcional"""
    big=Image.new('L',(W*scale,H*scale),0);d=ImageDraw.Draw(big)
    bb=d.textbbox((0,0),text,font=f)
    tw=bb[2]-bb[0]
    x=(W*scale-tw)//2 if x0 is None else x0*scale
    d.text((x-bb[0],y0*scale-bb[1]),text,font=f,fill=255)
    if shear:
        big=big.transform(big.size,Image.AFFINE,(1,shear,-shear*big.size[1]/2,0,1,0),Image.BICUBIC)
    if arch:
        a=np.array(big);out=np.zeros_like(a)
        for cx in range(a.shape[1]):
            u=(cx/a.shape[1]-0.5)*2;sh=int(round(arch*scale*(1-u*u)))
            col=a[:,cx]
            if sh>=0:out[:a.shape[0]-sh,cx]=col[sh:]
            else:out[-sh:,cx]=col[:sh]
        big=Image.fromarray(out)
    return big.resize((W,H),Image.LANCZOS)

def stream_len(b,o):
    n=b[o+1]|b[o+2]<<8|b[o+3]<<16;c=0;p=o+4
    while c<n:
        f=b[p];p+=1
        for i in range(8):
            if c>=n:break
            if f&(0x80>>i):x=b[p]<<8|b[p+1];p+=2;c+=(x>>12)+3
            else:p+=1;c+=1
    return p-o
class Rom:
    def __init__(s,path):
        s.A=bytearray(open(path,'rb').read());s.free=0x1ff0000;s.streams={};s.orig=bytes(s.A)
    def stream(s,o):
        if o not in s.streams:s.streams[o]=bytearray(unlz(s.orig,o))
        return s.streams[o]
    def put(s,o,data,name=''):
        A=s.A;L=stream_len(s.orig,o);c=lzc(data)
        if len(c)<=L:
            A[o:o+L]=c+b'\0'*(L-len(c));print(name,hex(o),'en sitio',len(c),'/',L);return
        t=s.free;assert not any(A[t:t+len(c)]),'no libre'
        A[t:t+len(c)]=c;s.free=(t+len(c)+3)&~3
        v=struct.pack('<I',0x8000000+o);n=0;i=0
        while True:
            i=A.find(v,i)
            if i<0:break
            if i%4==0 and not (0x370000<=i<0x4a0000):
                A[i:i+4]=struct.pack('<I',0x8000000+t);n+=1
            i+=1
        print(name,hex(o),'reubicado a',hex(t),len(c),'>',L,'punteros',n)
    def flush(s):
        for o,d in s.streams.items():s.put(o,bytes(d),'tiles')
        s.streams={}
