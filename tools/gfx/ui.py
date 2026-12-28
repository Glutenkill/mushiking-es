"""Edición de gráficos de interfaz (tiras de tiles BG) a partir de volcados del emulador."""
import struct,sys,os,pickle
from gfxlib import *
sys.path.insert(0,'/home/claude/w')
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'dumps')
def load(pfx,f):
    r=lambda e:open('%s/%s_%d.%s'%(D,pfx,f,e),'rb').read()
    return r('vram'),r('pal'),struct.unpack('<48H',r('io')),r('oam')
def colr(pal,i):
    v=pal[i*2]|pal[i*2+1]<<8;return ((v&31)*255//31,((v>>5)&31)*255//31,((v>>10)&31)*255//31)
class Strip:
    def __init__(s,pfx,f,bg,tx,ty,tw,th):
        s.v,s.p,io,_=load(pfx,f);cnt=io[4+bg];s.cb=((cnt>>2)&3)*0x4000;sb=((cnt>>8)&31)*0x800
        s.tw,s.th=tw,th
        s.ents=[[struct.unpack_from('<H',s.v,sb+((ty+y)*32+tx+x)*2)[0] for x in range(tw)] for y in range(th)]
        s.allents=[struct.unpack_from('<H',s.v,sb+k*2)[0] for k in range(1024)]
        s.im=Image.new('P',(tw*8,th*8));px=s.im.load()
        for y in range(th):
            for x in range(tw):
                t=s.ents[y][x]&0x3ff
                for yy in range(8):
                    for xx in range(8):
                        q=s.v[s.cb+t*32+yy*4+xx//2];px[x*8+xx,y*8+yy]=(q>>4) if xx&1 else q&15
    def tid(s,x,y):return s.ents[y][x]&0x3ff
    def pb(s,x,y):return s.ents[y][x]>>12
    def unique(s):
        import collections
        c=collections.Counter(e&0x3ff for e in s.allents)
        return all(c[s.tid(x,y)]==1 for y in range(s.th) for x in range(s.tw))
    def rgb(s):
        out=Image.new('RGB',s.im.size);px=s.im.load();o=out.load()
        for y in range(s.th*8):
            for x in range(s.tw*8):
                o[x,y]=colr(s.p,s.pb(x//8,y//8)*16+px[x,y])
        return out
    def find_src(s,cands):
        t=s.tid(0,0);blob=s.v[s.cb+t*32:s.cb+t*32+32]
        for o in cands:
            d=unlz(ROM,o);i=d.find(blob)
            if i>=0:return o,i-t*32

LZL=None;DC={}
def locate(rom,st):
    """Busca el flujo LZ de origen de los tiles de la tira; devuelve (offset_flujo, base) con base = posición de tile 0"""
    global LZL
    if LZL is None:LZL=pickle.load(open('/tmp/lz.pkl','rb'))
    t=st.tid(0,0);blob=st.v[st.cb+t*32:st.cb+t*32+32]
    # varios tiles para desambiguar
    ts=[st.tid(x,y) for y in range(st.th) for x in range(st.tw)]
    hits=[]
    for o,n,_ in LZL:
        if n<0x400:continue
        d=DC.get(o)
        if d is None:d=DC[o]=unlz(rom.orig,o)
        i=d.find(blob)
        if i<0:continue
        base=i-t*32
        if base<0:continue
        ok=all(d[base+q*32:base+q*32+32]==st.v[st.cb+q*32:st.cb+q*32+32] for q in ts)
        if ok:hits.append((o,base))
    return hits
def apply_strip(rom,st,im,src):
    o,base=src;d=rom.stream(o)
    px=im.load()
    for y in range(st.th):
        for x in range(st.tw):
            t=st.tid(x,y)
            for yy in range(8):
                for xx in range(0,8,2):
                    a=px[x*8+xx,y*8+yy];b=px[x*8+xx+1,y*8+yy]
                    d[base+t*32+yy*4+xx//2]=a|b<<4
def txt(im,box,text,fname,size,fill,outline=None,shadow=None,var=None,shear=0,align='c',bold=0,arch=0,track=0,bgidx=None,erase=True):
    """Dibuja texto en indices dentro de box=(x0,y0,x1,y1) (inclusive/exclusivo)"""
    from scipy.ndimage import binary_dilation as dil
    x0,y0,x1,y1=box;W,H=x1-x0,y1-y0
    if erase and bgidx is not None:
        px=im.load()
        for y in range(y0,y1):
            for x in range(x0,x1):px[x,y]=bgidx
    inner=2 if outline is not None else 0
    s=size
    while True:
        f=font(fname,s*4,var);bb=ImageDraw.Draw(Image.new('L',(10,10))).textbbox((0,0),text,font=f)
        if (bb[2]-bb[0])/4<=W-2*inner-(1 if shadow is not None else 0) or s<=5:break
        s-=0.5
    mk=np.array(mask(text,f,W-2*inner,H-2*inner,scale=4,shear=shear,arch=arch))>110
    M=np.zeros((H,W),bool);M[inner:H-inner,inner:W-inner]=mk
    st=np.ones((3,3),bool)
    px=im.load()
    def put(m,idx):
        for y in range(H):
            for x in range(W):
                if m[y,x]:px[x0+x,y0+y]=idx
    if shadow is not None:
        sh=np.zeros_like(M);sh[1:,1:]=dil(M,st,1)[:-1,:-1] if outline is not None else M[:-1,:-1]
        put(sh,shadow)
    if outline is not None:put(dil(M,st,1),outline)
    put(M,fill)
    return s
FONTS={'mont':'/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat-Italic[wght].ttf',
 'anton':'/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',
 'dj':'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'}

def rich(im,box,pieces,fname,size,outline=None,shadow=None,var=None,align='l',cross=False,erase=None,pad=0,vshift=0,fit=True):
    """pieces=[(texto,idx_relleno)] en una línea; box=(x0,y0,x1,y1). erase=función(y)->idx o idx fijo."""
    from scipy.ndimage import binary_dilation as dil
    x0,y0,x1,y1=box;W,H=x1-x0,y1-y0;S=4
    px=im.load()
    if erase is not None:
        for y in range(y0,y1):
            for x in range(x0,x1):px[x,y]=erase(y) if callable(erase) else erase
    full=''.join(t for t,_ in pieces)
    ins=(2 if outline is not None else 0)+(1 if shadow is not None else 0)
    s=size
    while True:
        f=font(fname,int(s*S),var);tw=f.getlength(full)/S
        if not fit or tw<=W-ins-pad or s<=4:break
        s-=0.25
    asc,desc=f.getmetrics()
    big_h=H*S
    ref=ImageDraw.Draw(Image.new('L',(10,10))).textbbox((0,0),'Hxg',font=f)
    # centrado vertical por altura de caja con ascendentes/descendentes de la cadena
    bb=ImageDraw.Draw(Image.new('L',(10,10))).textbbox((0,0),full,font=f)
    th=bb[3]-bb[1];ty=(big_h-th)//2-bb[1]+vshift*S
    tx=0 if align=='l' else (W*S-int(tw*S))//2 if align=='c' else W*S-int(tw*S)
    tx+=(ins//2 if align=='l' else 0)*S if False else 0
    if align=='l':tx=int(ins*S/2)
    masks=[];xo=tx
    for t,fi in pieces:
        big=Image.new('L',(W*S,big_h),0);ImageDraw.Draw(big).text((xo,ty),t,font=f,fill=255)
        m=np.array(big.resize((W,H),Image.LANCZOS))>110;masks.append((m,fi));xo+=f.getlength(t)
    U=np.zeros((H,W),bool)
    for m,_ in masks:U|=m
    st=np.array([[0,1,0],[1,1,1],[0,1,0]],bool) if cross else np.ones((3,3),bool)
    def put(m,idx):
        ys,xs=np.nonzero(m)
        for y,x in zip(ys,xs):px[x0+x,y0+y]=idx
    if shadow is not None:
        sh=np.zeros_like(U);D=dil(U,st,1) if outline is not None else U
        sh[1:,1:]=D[:-1,:-1];put(sh,shadow)
    if outline is not None:put(dil(U,st,1),outline)
    for m,fi in masks:put(m,fi)
    return s

def rich1(im,box,pieces,fname,size,outline=None,shadow=None,align='l',cross=True,erase=None,vshift=0,dx=0):
    """texto 1-bit con hinting (para fuentes pequeñas)."""
    from scipy.ndimage import binary_dilation as dil
    x0,y0,x1,y1=box;W,H=x1-x0,y1-y0;px=im.load()
    if erase is not None:
        for y in range(y0,y1):
            for x in range(x0,x1):px[x,y]=erase(y) if callable(erase) else erase
    f=ImageFont.truetype(fname,size)
    full=''.join(t for t,_ in pieces)
    tw=int(round(f.getlength(full)))
    bb=ImageDraw.Draw(Image.new('1',(10,10))).textbbox((0,0),full,font=f)
    th=bb[3]-bb[1]
    ox=dx+(0 if align=='l' else (W-tw)//2 if align=='c' else W-tw);oy=(H-th)//2-bb[1]+vshift
    U=np.zeros((H,W),bool);ms=[];xo=ox
    for t,fi in pieces:
        im1=Image.new('1',(W+40,H+10),0);d=ImageDraw.Draw(im1);d.fontmode='1';d.text((xo,oy),t,font=f,fill=1)
        m=np.array(im1)[:H,:W];ms.append((m,fi));U|=m;xo+=f.getlength(t)
    st=np.array([[0,1,0],[1,1,1],[0,1,0]],bool) if cross else np.ones((3,3),bool)
    def put(m,idx):
        for y,x in zip(*np.nonzero(m)):px[x0+x,y0+y]=idx
    if shadow is not None:
        sh=np.zeros_like(U);D=dil(U,st,1) if outline is not None else U;sh[1:,1:]=D[:-1,:-1];put(sh,shadow)
    if outline is not None:put(dil(U,st,1),outline)
    for m,fi in ms:put(m,fi)
    return tw
