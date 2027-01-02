"""Parches de interfaz (BG/sprites). python3 ui_patch.py entrada.gba salida.gba"""
import sys,glob,struct
from PIL import ImageFont
sys.path.insert(0,'/home/claude/w/gfx')
from ui import *
FONT_M='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
FONT_DJC='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
rom=Rom(sys.argv[1]);rom.orig=bytes(rom.A)
last=max(i for i in range(0x1ff0000,0x2000000,16) if any(rom.A[i:i+16]) ) if any(rom.A[0x1ff0000:0x2000000]) else 0x1ff0000
rom.free=(last+16+3)&~3 if last>0x1ff0000 else 0x1ff0000
print('libre desde',hex(rom.free))
TS=0x1afbf44                      # tileset BG1 de la pantalla de creación
ts=rom.stream(TS)
def tile_used_zero(i):return not any(ts[i*32:i*32+32])
FREE=[i for i in range(700,1000) if tile_used_zero(i)]
def alloc():
    return FREE.pop(0)
def tile_bytes(im,tx,ty):
    px=im.load();b=bytearray(32)
    for yy in range(8):
        for xx in range(0,8,2):b[yy*4+xx//2]=px[tx*8+xx,ty*8+yy]|px[tx*8+xx+1,ty*8+yy]<<4
    return bytes(b)
def set_line(mapo,col0,row0,im,pb):
    """im: imagen P (w*8 x h*8). Crea tiles nuevos y los pone en el mapa en (col0,row0)"""
    m=rom.stream(mapo);w,h=im.size[0]//8,im.size[1]//8
    for ty in range(h):
        for tx in range(w):
            tb=tile_bytes(im,tx,ty)
            if not any(tb):e=0
            else:
                i=alloc();ts[i*32:i*32+32]=tb;e=pb<<12|i
            struct.pack_into('<H',m,((row0+ty)*32+col0+tx)*2,e)
def hdr():
    st=Strip('n',900,1,0,0,30,3);src=locate(rom,st)[0];im=st.im.copy()
    rich(im,(10,1,152,17),[('CREAR PERSONAJE',4)],FONT_M,13,outline=1,shadow=7,var='ExtraBold',erase=15)
    apply_strip(rom,st,im,src)
def prompts():
    old=set()
    for mo in (0x1afe5ac,0x1af3770,0x1af39b0):
        m=rom.stream(mo)
        for r in (17,18):
            for c in range(32):
                e=struct.unpack_from('<H',m,(r*32+c)*2)[0]&0x3ff
                if e:old.add(e)
    for mo in (0x1afe5ac,0x1af3770,0x1af39b0):
        m=rom.stream(mo)
        for r in range(32):
            if r in (17,18):continue
            for c in range(32):
                e=struct.unpack_from('<H',m,(r*32+c)*2)[0]&0x3ff
                assert e not in old,('compartido',e,r,c)
    for i in sorted(old):ts[i*32:i*32+32]=bytes(32);FREE.insert(0,i)
    print('tiles liberados',len(old))
    for mapo,pcs in [(0x1afe5ac,[('Indica tu ',12),('sexo',6),('.',12)]),
                     (0x1af3770,[('Introduce tu ',12),('cumpleaños',6),('.',12)]),
                     (0x1af39b0,[('Introduce tu ',12),('nombre',6),('.',12)])]:
        im=Image.new('P',(224,16),0)
        rich(im,(0,0,224,16),pcs,FONT_M,12,outline=7,shadow=14,var='ExtraBold')
        set_line(mapo,1,17,im,15)
        m=rom.stream(mapo)
        for c in (0,29):
            for r in (17,18):struct.pack_into('<H',m,(r*32+c)*2,0)
def hints():
    bg={4:6,5:5,6:7,7:8,8:8,9:8,10:7,11:5,12:6}
    for o,t,x0 in [(0x18aa21c,'Cancelar',14),(0x18aa35c,'Aceptar',14),(0x18aa0c0,'Info',24),(0x18aa4a0,'Lista',31),(0x18aa5d4,'Estado',22),(0x1e6b2c0,'Ver.',24),(0x1e62a34,'Ir',19),(0x1e61b88,'Cancelar',14),(0x1e61e24,'Estado',22),(0x1e6a880,'Borrar',22),(0x1e6b164,'Licencia',18),(0x1e6b418,'Análisis',18)]:
        d=rom.stream(o);im=Image.new('P',(64,16));px=im.load()
        for s in range(2):
            for y in range(16):
                for x in range(32):
                    tt=s*8+(y//8)*4+x//8;q=d[tt*32+(y%8)*4+(x%8)//2];px[s*32+x,y]=(q>>4) if x&1 else q&15
        x1=max(x for x in range(64) if px[x,8]!=0)-2
        rich1(im,(x0,4,x1,13),[(t,14)],FONT_DJC,8,shadow=15,erase=lambda y:bg[y],align='c')
        for s in range(2):
            for y in range(16):
                for x in range(0,32,2):
                    tt=s*8+(y//8)*4+x//8;d[tt*32+(y%8)*4+(x%8)//2]=px[s*32+x,y]|px[s*32+x+1,y]<<4
        L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);c=lzc(bytes(d));assert len(c)<=L
        i=0;n=0
        while True:
            i=rom.orig.find(pat,i)
            if i<0:break
            rom.A[i:i+L]=c+bytes(L-len(c));n+=1;i+=1
        print('botón',t,'copias',n)
        del rom.streams[o]

def pestanas():
    import collections
    v,p,io,oam=load('k',1000)
    G={'123': [28278200, 28279100, 28279564, 28280444, 28281144, 28282024, 28282956, 28283836], 'ABC': [28278396, 28279296, 28279760, 28280640, 28281340, 28282220, 28283152], 'Hira': [28278612, 28279956, 28280840, 28281536, 28282420, 28283348], 'Kata': [28278868, 28280212, 28281792, 28282676, 28283604]}
    def lum(i):
        r,g,b=colr(p,256+7*16+i);return r*3+g*6+b
    for t,L_ in G.items():
        for o in L_:
            d=rom.stream(o);im=Image.new('P',(48,16));px=im.load()
            for y in range(16):
                for x in range(48):
                    tt=(y//8)*4+x//8 if x<32 else 8+(y//8)*2+(x-32)//8
                    q=d[tt*32+(y%8)*4+(x%8)//2];px[x,y]=(q>>4) if x&1 else q&15
            c=collections.Counter(px[x,y] for x in range(48) for y in range(16) if px[x,y]);ids=sorted(c,key=lum)
            out=ids[0];fill=max((i for i in c if i!=out),key=lambda i:(c[i]*(1+lum(i)/800)))
            for y in range(16):
                for x in range(48):px[x,y]=0
            rich1(im,(0,0,48,16),[(t,fill)],FONT_DJC,10,outline=out,cross=False,align='c')
            for y in range(16):
                for x in range(0,48,2):
                    tt=(y//8)*4+x//8 if x<32 else 8+(y//8)*2+(x-32)//8
                    d[tt*32+(y%8)*4+(x%8)//2]=px[x,y]|px[x+1,y]<<4
            L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);cz=lzc(bytes(d));assert len(cz)<=L,(t,len(cz),L)
            i=0;n=0
            while True:
                i=rom.orig.find(pat,i)
                if i<0:break
                rom.A[i:i+L]=cz+bytes(L-len(cz));n+=1;i+=1
            del rom.streams[o]
        print('pestaña',t,n)

def confirma():
    import collections
    v,p,io,oam=load('k',1200)
    for o in (0x1b03ae8,0x1b0405c):
        d=rom.stream(o);assert len(d)==4864,len(d)
        W,H=152,64;im=Image.new('P',(W,H));px=im.load()
        # lienzo: sprites 8(0,0) 9(64,0) 10/11(128,0) 12/13(128,32) ; fuente consecutiva
        parts=[(0,0,64,64,0),(64,0,64,64,2048),(128,0,16,32,4096),(144,0,8,32,4352),(128,32,16,32,4480),(144,32,8,32,4736)]
        def pos(w,h,x0,y0,off):
            for yy in range(h):
                for xx in range(w):
                    t=off//32+(yy//8)*(w//8)+xx//8;yield x0+xx,y0+yy,t*32+(yy%8)*4+(xx%8)//2,xx
        for x0,y0,w,h,off in parts:
            for X,Y,i,xx in pos(w,h,x0,y0,off):px[X,Y]=(d[i]>>4) if xx&1 else d[i]&15
        base=collections.Counter(px[x,y] for x in range(10,140) for y in range(8,56)).most_common(1)[0][0]
        r1=(36-20,79-70,150-20,96-70);r2=(48-20,99-70,150-20,116-70)
        cnt=collections.Counter(px[x,y] for x in range(r1[0],r1[2]) for y in range(r1[1],r1[3]) if px[x,y]!=base)
        ids=sorted(cnt,key=lambda i:sum(colr(p,256+13*16+i)))
        out=ids[0];fill=max(cnt,key=lambda i:(sum(colr(p,256+13*16+i))>600,cnt[i]))
        # naranja: color con R alto y G bajo
        org=None
        for i in range(16):
            r,g,b=colr(p,256+13*16+i)
            if r>200 and g<110 and b<110:org=i
        # cual boton lleva naranja
        c1=sum(1 for x in range(50-20,73-20) for y in range(99-70,116-70) if px[x,y]==org)
        c2=sum(1 for x in range(90-20,148-20) for y in range(99-70,116-70) if px[x,y]==org)
        print(hex(o),'base',base,'out',out,'fill',fill,'org',org,c1,c2)
        for x in range(r1[0],r1[2]):
            for y in range(r1[1],r1[3]):px[x,y]=base
        for x in range(r2[0],r2[2]):
            for y in range(r2[1],r2[3]):px[x,y]=base
        rich1(im,(r1[0],r1[1]+1,r1[2],r1[3]),[('¿Es correcto?',fill)],FONT_DJC,10,outline=out,cross=False,align='c')
        rich1(im,(30,r2[1],60,r2[3]),[('Sí',org if c1>c2 else fill)],FONT_DJC,10,outline=out,cross=False,align='c')
        rich1(im,(76,r2[1],r2[2],r2[3]),[('Repetir',fill if c1>c2 else org)],FONT_DJC,10,outline=out,cross=False,align='c')
        for x0,y0,w,h,off in parts:
            for X,Y,i,xx in pos(w,h,x0,y0,off):
                if xx&1:continue
                d[i]=px[X,Y]|px[X+1,Y]<<4
        L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);cz=lzc(bytes(d));assert len(cz)<=L,(len(cz),L)
        i=0;n=0
        while True:
            i=rom.orig.find(pat,i)
            if i<0:break
            rom.A[i:i+L]=cz+bytes(L-len(cz));n+=1;i+=1
        del rom.streams[o];print('confirma copias',n)

sys.path.insert(0,'/home/claude/w/mh')
from inserta import encode
REG=[("Empieza una partida usando","los datos 1."),("Empieza una partida usando","los datos 2."),("Empieza una partida usando","los datos 3."),
("Continúa la partida usando","los datos 1."),("Continúa la partida usando","los datos 2."),("Continúa la partida usando","los datos 3."),
("No hay datos guardados.","Puedes crear datos nuevos."),("Juega el modo historia."," "),
("Con el cable link, combate y","intercambia cartas Mushiking."),("Crea mazos con las cartas","Mushiking que has reunido."),
("Menú especial para disfrutar","aún más de Mushiking."),("Con el cable link puedes","combatir con tus amigos."),
("Con el cable link puedes","intercambiar cartas Mushiking."),("Consulta las cartas Mushiking","de todas las versiones."),
("Combate contra personajes que","venciste en el modo historia."),("Ponte a prueba con el","cuestionario Mushiking."),
("Ahora no puedes usar este menú."," ")]
def registros():
    for k,(a,b) in enumerate(REG):
        for base,t in ((0x8b48e8,a),(0x8b50e0,b)):
            e=encode(t);assert len(e)<=38,(t,len(e))
            o=base+k*40;rom.A[o:o+40]=e+bytes(40-len(e))
    for k,(a,b) in enumerate([("Consulta las cartas Mushiking","que has reunido."),("Crea mazos con las cartas","Mushiking que has reunido."),("Mira en el calendario el","programa de torneos Mushiking.")],1):
        for base,t in ((0x8b3bc8,a),(0x8b3da8,b)):
            e=encode(t);assert len(e)<=38
            o=base+k*40;rom.A[o:o+40]=e+bytes(40-len(e))
    print('registros',len(REG))

def mesdia():
    import pickle
    from ui import Strip as S
    st=S('x',600,2,17,0,7,2);src=locate(rom,st)[0];im=st.im.copy()
    for box,t in (((5,3,14,13),'M'),((43,3,53,13),'D')):
        rich1(im,box,[(t,1)],FONT_DJ,9,erase=4,align='c')
    apply_strip(rom,st,im,src)
def mesdia2():
    import collections
    for (tx,t) in ((14,'M'),(19,'D')):
        st=Strip('k',700,1,tx,6,2,2);src=locate(rom,st)[0];im=st.im.copy()
        px=im.load()
        c=collections.Counter(px[x,y] for x in range(16) for y in range(16) if px[x,y])
        pal=lambda i:sum(colr(st.p,st.pb(0,0)*16+i))
        dark=min(c,key=pal);white=max((i for i in c if i!=dark),key=lambda i:pal(i)*0+c[i])
        # interior: reborrar la zona del glifo y dibujar la letra
        rich1(im,(3,3,13,13),[(t,dark)],FONT_DJ,10,erase=white,align='c')
        apply_strip(rom,st,im,src)
        print('mesdia2',t,hex(src[0]))

def redraw(o,parts,pb,text,size,align='c',dark_out=True,box=None,font=None,dump=('dk',1150)):
    """Reescribe un flujo de sprites 16 px de alto (tiras de anchos `parts`) con texto nuevo."""
    import collections
    v,p,io,oam=load(*dump)
    d=rom.stream(o);W=sum(parts);im=Image.new('P',(W,16));px=im.load();d0=bytes(d)
    L_=[];t0=0;x0=0
    for w in parts:L_.append((x0,w,t0));t0+=w//8*2;x0+=w
    def tl(x,y):
        for xs,w,t in L_:
            if xs<=x<xs+w:
                tt=t+(y//8)*(w//8)+(x-xs)//8;return tt*32+(y%8)*4+((x-xs)%8)//2,(x-xs)&1
    for y in range(16):
        for x in range(W):
            i,h=tl(x,y);px[x,y]=(d[i]>>4) if h else d[i]&15
    lum=lambda i:sum(colr(p,256+pb*16+i))
    c=collections.Counter(px[x,y] for x in range(W) for y in range(16) if px[x,y])
    out=min(c,key=lum);fill=max((i for i in c if i!=out),key=lambda i:(lum(i)>300)*100000+c[i])
    L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L])
    for att in range(3):
        for y in range(16):
            for x in range(W):px[x,y]=0
        rich1(im,box or (0,0,W,16),[(text,fill)],font or FONT_DJC,size-att,outline=out if att<2 else None,cross=False,align=align)
        for y in range(16):
            for x in range(0,W,2):
                i,h=tl(x,y);d[i]=px[x,y]|px[x+1,y]<<4
        cz=lzc(bytes(d))
        if len(cz)<=L:break
    assert len(cz)<=L,(hex(o),len(cz),L)
    j=0;nr=0
    while True:
        j=rom.orig.find(d0,j)
        if j<0:break
        rom.A[j:j+len(d0)]=bytes(d);j+=1;nr+=1
    if nr:print('  copias raw',hex(o),nr)
    i=0
    while True:
        i=rom.orig.find(pat,i)
        if i<0:break
        rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
    del rom.streams[o]
def mazos():
    for k,o in enumerate((0x1a5bddc,0x1a5be88,0x1a5bf4c,0x1a5c008,0x1a5c0c4,0x1a5c180)):
        redraw(o,(32,),7,'Mazo %d'%(k+1),9)
    redraw(0x18c8a08,(32,32,16,8),15,'Crear mazo',12)
    redraw(0x18aea74,(32,16,8),11,'Bichos',10)
    redraw(0x18aeb38,(32,16,8),11,'Técnicas',10)
    D=('dm',1420)
    redraw(0x18b809c,(32,16),11,'Bichos',9,dump=D)
    redraw(0x107db78,(32,32,32,8),6,'Sin carta',11,dump=D)
    redraw(0x10792f4,(32,32,32,8),6,'Sin escanear',11,dump=D)
    redraw(0x18b8294,(32,16),5,'Afinidad',9,dump=D)
    print('mazos')

def popup_mazos():
    import collections
    v,p,io,oam=load('dk',1150)
    lum=lambda i:sum(colr(p,256+14*16+i))
    for o,sel in ((0x18b1bc4,0),(0x18b1ff4,2),(0x18b240c,1)):
        d=rom.stream(o);im=Image.new('P',(96,64));px=im.load()
        def pos(x,y):
            x0,w,t0=(0,64,0) if x<64 else (64,32,64)
            t=t0+(y//8)*(w//8)+(x-x0)//8;return t*32+(y%8)*4+((x-x0)%8)//2,(x-x0)&1
        for y in range(64):
            for x in range(96):
                i,h=pos(x,y);px[x,y]=(d[i]>>4) if h else d[i]&15
        rows=[(8,24),(24,40),(40,56)]
        bgc=collections.Counter(px[x,y] for x in range(12,84) for y in range(8,56)).most_common(1)[0][0]
        def stats(r):
            c=collections.Counter(px[x,y] for x in range(9,89) for y in range(*r) if px[x,y]!=bgc and px[x,y]);return c
        outl=min(stats(rows[0])+stats(rows[1]),key=lum)
        cs=stats(rows[sel]);orange=max((i for i in cs if i!=outl),key=lambda i:cs[i])
        other=stats(rows[(sel+1)%3]);white=max((i for i in other if i!=outl),key=lambda i:other[i])
        for r in rows:
            for x in range(9,89):
                for y in range(*r):px[x,y]=bgc
        for k,(r,t) in enumerate(zip(rows,('Personalizar','Borrar','Volver'))):
            rich1(im,(9,r[0],89,r[1]),[(t,orange if k==sel else white)],FONT_DJC,10,outline=outl,cross=False,align='l',dx=2)
        for y in range(64):
            for x in range(0,96,2):
                i,h=pos(x,y);d[i]=px[x,y]|px[x+1,y]<<4
        L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);cz=lzc(bytes(d));assert len(cz)<=L,(len(cz),L)
        i=0
        while True:
            i=rom.orig.find(pat,i)
            if i<0:break
            rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
        del rom.streams[o]
    print('popup mazos')

def confirmas():
    import collections
    v,p,io,oam=load('d4',1900)
    lum=lambda i:sum(colr(p,256+14*16+i))
    SPR=[(0,0,64,32),(64,0,64,32),(128,0,32,32)]+[(i*32,32,32,16) for i in range(5)]+[(i*32,48,32,8) for i in range(5)]
    def tiles():
        t=0
        for x0,y0,w,h in SPR:
            tw=w//8
            for ty in range(h//8):
                for tx in range(tw):
                    yield t+ty*tw+tx,x0+tx*8,y0+ty*8
            t+=tw*(h//8)
    for o,sel,l1 in ((0x18cca00,0,'¿Guardar?'),(0x18ccf64,1,'¿Guardar?'),(0x18cd524,0,'¿Borrar?'),(0x18cda8c,1,'¿Borrar?')):
        d=rom.stream(o);im=Image.new('P',(160,56));px=im.load()
        for t,X,Y in tiles():
            for y in range(8):
                for x in range(8):
                    b=d[t*32+y*4+x//2];px[X+x,Y+y]=(b>>4) if x&1 else b&15
        bgc=collections.Counter(px[x,y] for x in range(10,150) for y in range(6,47)).most_common(1)[0][0]
        c1=collections.Counter(px[x,y] for x in range(12,150) for y in range(6,28) if px[x,y]!=bgc)
        outl=min((i for i in c1 if i),key=lum);white=max((i for i in c1 if i!=outl and i),key=lum)
        c2=collections.Counter(px[x,y] for x in range(30,130) for y in range(30,46) if px[x,y]!=bgc and px[x,y]!=outl and px[x,y]!=white and px[x,y])
        orange=c2.most_common(1)[0][0]
        for y in range(6,47):
            for x in range(10,150):px[x,y]=bgc
        rich1(im,(10,8,150,28),[(l1,white)],FONT_DJC,11,outline=outl,cross=False,align='c')
        for k,(t,bx) in enumerate((('Sí',(24,70)),('No',(86,132)))):
            rich1(im,(bx[0],30,bx[1],46),[(t,orange if k==sel else white)],FONT_DJC,12,outline=outl,cross=False,align='c')
        for t,X,Y in tiles():
            for y in range(8):
                for x in range(0,8,2):d[t*32+y*4+x//2]=px[X+x,Y+y]|px[X+x+1,Y+y]<<4
        L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);cz=lzc(bytes(d));assert len(cz)<=L,(len(cz),L)
        i=0
        while True:
            i=rom.orig.find(pat,i)
            if i<0:break
            rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
        del rom.streams[o]
    print('confirmas')

def borrar_datos():
    import collections
    LAY=[(0,64,32,0,0),(32,64,32,64,0),(64,32,32,128,0),(80,8,32,160,0),(84,32,16,0,32),(92,32,16,32,32),(100,32,16,64,32),(108,32,16,96,32),(116,32,16,128,32),(124,8,16,160,32),(126,32,8,0,48),(130,32,8,32,48),(134,32,8,64,48),(138,32,8,96,48),(142,32,8,128,48)]
    for o,sel in ((0x1b14fd8,0),(0x1b15580,1)):
        d=bytearray(rom.stream(o));im=Image.new('P',(168,56));px=im.load()
        for t,w,h,X,Y in LAY:
            for yy in range(h):
                for xx in range(w):
                    k=t+(yy//8)*(w//8)+xx//8;b=d[k*32+(yy%8)*4+(xx%8)//2];px[X+xx,Y+yy]=(b>>4) if xx&1 else b&15
        BG,OUT,WH=12,5,14
        c2=collections.Counter(px[x,y] for x in range(30,140) for y in range(31,46) if px[x,y] not in (BG,OUT,WH,15,0))
        orange=3
        for y in range(8,46):
            for x in range(9,160):px[x,y]=BG
        rich1(im,(9,9,159,29),[('¿Borrar los datos?',WH)],FONT_DJC,11,outline=OUT,cross=False,align='c')
        for k,(t,bx) in enumerate((('Sí',(30,70)),('No',(90,130)))):
            rich1(im,(bx[0],30,bx[1],46),[(t,orange if k==sel else WH)],FONT_DJC,12,outline=OUT,cross=False,align='c')
        for t,w,h,X,Y in LAY:
            for yy in range(h):
                for xx in range(0,w,2):
                    k=t+(yy//8)*(w//8)+xx//8;d[k*32+(yy%8)*4+(xx%8)//2]=px[X+xx,Y+yy]|px[X+xx+1,Y+yy]<<4
        L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);cz=lzc(bytes(d));assert len(cz)<=L,(len(cz),L)
        i=0
        while True:
            i=rom.orig.find(pat,i)
            if i<0:break
            rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
        del rom.streams[o]
    print('borrar_datos')

def etiquetas_tipo():
    import collections
    from tag import dec
    v,p,io,oam=load('y',2600)
    lum=lambda i:sum(colr(p,256+9*16+i))
    for o,t in ((0x99ebd0,'Equilib.'),(0x99ec9c,'Ataque'),(0x99ed5c,'Defensa'),(0x99ee24,'S.Atq.'),(0x99eedc,'S.Defensa')):
        d=rom.stream(o);im=dec(d);px=im.load()
        c=collections.Counter(px[x,y] for x in range(4,36) for y in range(5,11))
        white=max((i for i in c if i),key=lum)
        bgc=max((i for i in c if i!=white),key=lambda i:c[i])
        for y in range(3,13):
            for x in range(2,38):px[x,y]=bgc
        rich1(im,(2,3,38,13),[(t,white)],FONT_DJC,7,outline=None,cross=False,align='c')
        for y in range(3,13):
            for x in range(2,38):
                if px[x,y]!=bgc:px[x,y]=white
        for tt in range(10):
            if tt<8:X=(tt%4)*8;Y=(tt//4)*8
            else:X=32;Y=(tt-8)*8
            for y in range(8):
                for x in range(0,8,2):d[tt*32+y*4+x//2]=px[X+x,Y+y]|px[X+x+1,Y+y]<<4
        L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);cz=lzc(bytes(d));assert len(cz)<=L,(hex(o),len(cz),L)
        i=0
        while True:
            i=rom.orig.find(pat,i)
            if i<0:break
            rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
        del rom.streams[o]
    print('etiquetas tipo')

def carteles_evento():
    import collections
    from sign import dec,enc
    v,p,io,oam=load('m9',18430)
    lum=lambda i:sum(colr(p,256+15*16+i))
    for o,xb,x0,x1,tx in ((0x1e6ade8,3,5,58,'¡EVENTO!'),(0x1e6af88,12,13,66,'¡EVENTO!'),(0x1e6ab24,3,5,58,'¡NUEVO!'),(0x1e6ac8c,12,13,66,'¡NUEVO!')):
        d=rom.stream(o);im=dec(d);px=im.load()
        bg=[px[xb,y] for y in range(24)]
        c=collections.Counter(px[x,y] for x in range(x0,x1) for y in range(3,18) if px[x,y]!=bg[y])
        outl=min(c,key=lum);fill=max(c,key=lum)
        for y in range(3,18):
            for x in range(x0,x1):px[x,y]=bg[y]
        rich1(im,(x0,3,x1,18),[(tx,fill)],FONT_DJC,11,outline=outl,cross=False,align='c')
        enc(im,d)
        L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);cz=lzc(bytes(d));assert len(cz)<=L,(hex(o),len(cz),L)
        i=0
        while True:
            i=rom.orig.find(pat,i)
            if i<0:break
            rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
        del rom.streams[o]
    print('carteles evento')

FONT_DJ='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def datos():
    import pickle
    LZ=pickle.load(open('/tmp/lz.pkl','rb'))
    ref=unlz(rom.orig,0x1b0b504)
    def pix(d,x,y):
        tt=(y//8)*4+x//8;q=d[tt*32+(y%8)*4+(x%8)//2];return (q>>4) if x&1 else q&15
    sig=[(x,y,pix(ref,x,y)) for y in range(4,14) for x in range(32)]
    n=0
    for o,sz,_ in LZ:
        if sz!=0x200:continue
        d=bytearray(unlz(rom.orig,o))
        if any(pix(d,x,y)!=v for x,y,v in sig):continue
        im=Image.new('P',(32,32));px=im.load()
        for y in range(32):
            for x in range(32):px[x,y]=pix(d,x,y)
        for x in range(32):
            for yy in (12,13,14):
                if x<12 or x>=22:px[x,yy]=0
        rich1(im,(2,3,31,14),[('Datos',13)],FONT_DJC,7,outline=15,cross=True,shadow=8,erase=0,align='c')
        for y in range(32):
            for x in range(0,32,2):
                tt=(y//8)*4+x//8;d[tt*32+(y%8)*4+(x%8)//2]=px[x,y]|px[x+1,y]<<4
        L=stream_len(rom.orig,o);c=lzc(bytes(d))
        if len(c)>L:print('no cabe',hex(o),len(c),L);continue
        rom.A[o:o+L]=c+bytes(L-len(c));n+=1
    print('datos',n)

def carteles():
    base=0x99c144
    CAP={-2:'¡Hab. especial!',-1:'¡Bien!',0:'¡Vaya!',1:'Empate',2:'¡Superhabilidad!',3:'¡Hab. final!',4:'¡Tu bicho!',5:'¡Tu 2.º bicho!',6:'Bicho rival',7:'2.º bicho rival'}
    for k,t in CAP.items():
        a=base+768*k
        im=Image.new('P',(96,16),0)
        rich(im,(0,0,96,16),[(t,2)],FONT_M,10,outline=15,var='ExtraBold',align='c',cross=False,erase=0,pad=2)
        for sp in range(3):
            for y in range(16):
                for x in range(0,32,2):
                    tt=sp*8+(y//8)*4+x//8
                    rom.A[a+tt*32+(y%8)*4+(x%8)//2]=im.getpixel((sp*32+x,y))|im.getpixel((sp*32+x+1,y))<<4
    print('carteles',len(CAP))
import pickle
rom.NAMES=pickle.load(open('/home/claude/w/gfx/names.pkl','rb'))
def nombres():
    import namepatch;namepatch.run(rom,rich1,FONT_DJC,lzc,stream_len,colr,load("b",4000)[1]);namepatch.raw(rom,rich1,FONT_DJC)
EPI=['Rey escarabajo','Guerrero plateado','General del Norte','Patas del terror','Gigante del Sur','Escarabajo fuerte','Pequeño rudo','Ciervo cornudo','Dios gigante','Luchador asiático','Cuerno fiable','Yelmo oxidado','Bicolor seductor','Escarabajo zancudo','Joya de África','Armadura dorada','Gigante elegante','Guardián de Borneo','Escarabajo fogoso','Gran mandíbula','Gema de África','Mandíbula temible','Tesoro de Bolivia','Príncipe del harén','Obrero patirrojo','Leyenda azul','Misterio de Brasil','Halcón naranja','Especial Dr. Neji','Especial Johnny','Especial del Instituto','Invitado especial','Invitado especial']
def epitetos():
    from PIL import Image
    import numpy as np
    EPX=['El mayor ciervo sierra','Kabuto gigante legendario','El gran ciervo más fuerte','El kabuto más fuerte de Asia','Tanque de terciopelo','Héroe de Japón','Cuerno milagroso','Ciervo del misterio','Ídolo de todos','El arma de Asia','Cara imponente','Guerrero sigiloso','Samurái de la sierra','Bello caballero']
    for i,t in [(k-14,x) for k,x in enumerate(EPX)]+list(enumerate(EPI)):
        for sz in (10,9,8,7):
            im=Image.new('P',(152,16),0)
            rich1(im,(0,0,152,16),[(t,4)],FONT_DJC,sz,outline=1,align='l')
            a=np.array(im)
            if not a[:,150:].any():break
        recb=bytearray();x=0
        for w in (4,4,4,4,2,1):
            for t_ in range(w*2):
                tx,ty=t_%w,t_//w
                for y in range(8):
                    for xx in range(0,8,2):
                        px0=x+tx*8+xx;py=ty*8+y
                        recb.append(int(a[py,px0])|(int(a[py,px0+1])<<4))
            x+=w*8
        assert len(recb)==1216
        rom.A[0x1062200+i*1216:0x1062200+(i+1)*1216]=recb
        if i==0:rom.A[0x106bec0:0x106bec0+1216]=recb
    print('epitetos')

def tabfix(o,text,alt=None):
    import collections
    v,p,io,oam=load('w',3390)
    d=rom.stream(o);d0=bytes(d)
    W,H,box=((32,16,(3,4,29,12)) if len(d)==256 else (64,32,(5,10,56,21)))
    tw=W//8
    def ix(x,y):return ((y//8)*tw+x//8)*32+(y%8)*4+(x%8)//2
    im=Image.new('P',(W,H));px=im.load()
    for y in range(H):
        for x in range(W):px[x,y]=(d[ix(x,y)]>>(4*(x&1)))&15
    x0,y0,x1,y1=box
    lum=lambda i:sum(colr(p,256+4*16+i))
    c=collections.Counter(px[x,y] for y in range(y0,y1) for x in range(x0,x1))
    bg=c.most_common(1)[0][0]
    fill=max(c,key=lum)
    for y in range(y0,y1):
        for x in range(x0,x1):px[x,y]=bg
    f=FONT_DJC
    for t in ([text]+([alt] if alt else [])):
        for sz in ((9,8) if W==64 else (8,7)):
            if ImageFont.truetype(f,sz).getlength(t)<=x1-x0-1:break
        else:continue
        break
    sh=2 if W==64 else None
    rich1(im,box,[(t,fill)],f,sz,outline=None,shadow=sh,align='c')
    for y in range(H):
        for x in range(0,W,2):
            d[ix(x,y)]=px[x,y]|px[x+1,y]<<4
    L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);cz=lzc(bytes(d))
    assert len(cz)<=L,(hex(o),len(cz),L)
    j=0
    while True:
        j=rom.orig.find(d0,j)
        if j<0:break
        rom.A[j:j+len(d0)]=bytes(d);j+=1
    i=0
    while True:
        i=rom.orig.find(pat,i)
        if i<0:break
        rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
    del rom.streams[o]
def icono(o,layout,Wc,Hc,pb,text,size,box,dump,font=None):
    import collections
    v,p,io,oam=load(*dump)
    d=rom.stream(o);d0=bytes(d)
    im=Image.new('P',(Wc,Hc));px=im.load();M={}
    for (x0,y0,w,h,off) in layout:
        for t in range(w//8*h//8):
            tx,ty=t%(w//8),t//(w//8)
            for y in range(8):
                for x in range(8):
                    i=off+t*32+y*4+x//2;px_=(x0+tx*8+x,y0+ty*8+y);M[px_]=(i,x&1)
                    px[px_]=(d[i]>>4) if x&1 else d[i]&15
    lum=lambda i:sum(colr(p,256+pb*16+i))
    c=collections.Counter(px[k] for k in M if px[k])
    out=min(c,key=lum);fill=max((i for i in c if i!=out),key=lambda i:(lum(i)>300)*100000+c[i])
    L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L])
    for att in range(3):
        for k in M:px[k]=0
        rich1(im,box,[(text,fill)],font or FONT_DJC,size-att,outline=out if att<2 else None,cross=False,align='c')
        for k,(i,h) in M.items():
            d[i]=(d[i]&0x0f|px[k]<<4) if h else (d[i]&0xf0|px[k])
        cz=lzc(bytes(d))
        if len(cz)<=L:break
    assert len(cz)<=L,(hex(o),len(cz),L)
    j=0
    while True:
        j=rom.orig.find(d0,j)
        if j<0:break
        rom.A[j:j+len(d0)]=bytes(d);j+=1
    i=0
    while True:
        i=rom.orig.find(pat,i)
        if i<0:break
        rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
    del rom.streams[o]

def _mask(t):return bytes((n!=0) for q in t for n in (q&15,q>>4))
def tiles_text(addrs,Wt,Ht,text,size,font=None,dx=0,vs=0,fill=None,out=9):
    import collections
    c=collections.Counter()
    for a in addrs:
        for q in rom.A[a:a+32]:
            for n in (q&15,q>>4):
                if n and n!=out:c[n]+=1
    f=fill or c.most_common(1)[0][0]
    im=Image.new('P',(Wt*8,Ht*8),0)
    rich1(im,(0,0,Wt*8,Ht*8),[(text,f)],font or FONT_DJC,size,outline=None,cross=False,align='c',dx=dx,vshift=vs)
    px=im.load()
    for k,a in enumerate(addrs):
        tx,ty=k%Wt,k//Wt
        for y in range(8):
            for x in range(0,8,2):
                rom.A[a+y*4+x//2]=px[tx*8+x,ty*8+y]|px[tx*8+x+1,ty*8+y]<<4
def hudtags():
    ref=[_mask(rom.orig[0x946c8c+32*i:0x946c8c+32*i+32]) for i in range(3)]
    n=0
    for a in range(0x946000,0x947400,4):
        if all(_mask(rom.orig[a+32*i:a+32*i+32])==ref[i] for i in range(3)):
            tiles_text([a,a+32,a+64],3,1,'Fza',8);n+=1
    tiles_text([0x946aac,0x946acc,0x946aec],3,1,'Fza',8)
    tiles_text([0x945b88,0x945ba8,0x945c48,0x945bc8,0x945be8,0x945c68],3,2,'Bicho',8,dx=0)
    print('hudtags',n)

PIL_T={52:'Combatir',53:'Conexión',54:'Elegir carta',55:'Elegir mazo',56:'Eliminatoria',57:'Combate Tag'}
def pildoras():
    import collections
    for k in range(52,64):
        t=PIL_T[52+(k-52)%6];o=rom.NAMES[k];d=rom.stream(o);d0=bytes(d)
        im=Image.new('P',(64,16));px=im.load()
        for y in range(16):
            for x in range(64):
                tt=(x//32)*8+(y//8)*4+(x%32)//8;q=d[tt*32+(y%8)*4+(x%8)//2];px[x,y]=(q>>4) if x&1 else q&15
        box=(6,3,58,13)
        c=collections.Counter(px[x,y] for y in range(box[1],box[3]) for x in range(box[0],box[2]))
        bg=c.most_common(1)[0][0]
        fills=[i for i,_ in c.most_common() if i!=bg]
        fill=fills[0] if fills else 1
        for y in range(box[1],box[3]):
            for x in range(box[0],box[2]):px[x,y]=bg
        for sz in (9,8,7):
            if ImageFont.truetype(FONT_DJC,sz).getlength(t)<=box[2]-box[0]-1:break
        rich1(im,box,[(t,fill)],FONT_DJC,sz,outline=None,align='c')
        for y in range(16):
            for x in range(0,64,2):
                tt=(x//32)*8+(y//8)*4+(x%32)//8;d[tt*32+(y%8)*4+(x%8)//2]=px[x,y]|px[x+1,y]<<4
        L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);cz=lzc(bytes(d))
        assert len(cz)<=L,(k,len(cz),L)
        i=0
        while True:
            i=rom.orig.find(pat,i)
            if i<0:break
            rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
        j=0
        while True:
            j=rom.orig.find(d0,j)
            if j<0:break
            rom.A[j:j+len(d0)]=bytes(d);j+=1
        del rom.streams[o]
    print('pildoras')

def quiz():
    import re,quizdata as Z
    JP=[l.split('|',1) for l in open('quizg.txt',encoding='utf-8').read().split('\n')]
    QJ=open('qu.txt',encoding='utf-8').read().split('\n')
    zf=str.maketrans('０１２３４５６７８９','0123456789')
    qmap={QJ[i]:Z.QL[i] for i in range(len(Z.QL))}
    n=bad=0
    for a,t in JP:
        a=int(a,16);es=None
        if a in Z.FR:es=Z.FR[a]
        elif re.match('^[１２３４]　',t):
            k=t[0].translate(zf);nm=t[2:]
            v=nm.translate(zf) if re.fullmatch('[０-９]+',nm) else Z.NM.get(nm)
            if v is None:print('sin nombre',hex(a),nm);bad+=1;continue
            es=k+' '+v
        elif t in qmap:es=qmap[t]
        elif t in Z.QX:es=Z.QX[t]
        else:
            m=re.match('^(.*)うまれのムシは、?\\n',t)
            if m:es=None
            if es is None:continue
        j=a
        while rom.orig[j]!=0:j+=1
        k2=j
        while k2<len(rom.orig) and rom.orig[k2]==0:k2+=1
        slot=k2-a-1
        es=es.replace('\\n','\n')
        try:e=encode(es)
        except Exception as ex:print('enc',hex(a),es,ex);bad+=1;continue
        if len(e)>slot:print('largo',hex(a),len(e),slot,es);bad+=1;continue
        rom.A[a:j]=bytes(j-a);rom.A[a:a+len(e)]=e;n+=1
    print('quiz',n,'errores',bad)

LUG=['Lab. Mushiking','Cuarto de Nebu','Sótano del lab','Mansión de Black','Mi casa','Tienda de cartas','Santuario','Escuela','Ciudad Haneda','Casa de Ryota','Casa de Yuko','Hospital','Refugio de Johnny','Sakaeya','Haneda Land','Parque Marino','Tech Arena']
def lugares():
    B=pickle.load(open('banners.pkl','rb'))
    for (o,n),t in zip(B,LUG):
        redraw(o,(32,32,32,16,8),10,t,11,dump=('q',18000))
    print('lugares')

def fechamap():
    import collections
    v,p,io,oam=load('q',18000)
    o=0x1e58938;d=rom.stream(o);d0=bytes(d);parts=(32,32,32,16)
    L_=[];t0=0;x0=0
    for w in parts:L_.append((x0,w,t0));t0+=w//8*2;x0+=w
    def tl(x,y):
        for xs,w,t in L_:
            if xs<=x<xs+w:
                tt=t+(y//8)*(w//8)+(x-xs)//8;return tt*32+(y%8)*4+((x-xs)%8)//2,(x-xs)&1
    im=Image.new('P',(112,16));px=im.load()
    for y in range(16):
        for x in range(112):
            i,h=tl(x,y);px[x,y]=(d[i]>>4) if h else d[i]&15
    bar=set(px[10,y] for y in range(16))|set(px[100,y] for y in range(16))
    cnt=collections.Counter();mask=[[px[x,y] not in bar and 14<x<98 for x in range(112)] for y in range(16)]
    cols=[x for x in range(112) if any(mask[y][x] for y in range(16))]
    # dos grupos
    g1=[x for x in cols if x<56];g2=[x for x in cols if x>=56]
    ref={y:px[12,y] for y in range(16)}
    for g in (g1,g2):
        for y in range(16):
            for x in range(min(g)-1,max(g)+2):
                if 14<x<98:
                    if px[x,y] not in bar:cnt[px[x,y]]+=1
                    px[x,y]=ref[y]
    c=cnt.most_common();fill=max(cnt,key=lambda i:sum(colr(p,256+9*16+i)));out=min(cnt,key=lambda i:sum(colr(p,256+9*16+i)))
    for g,t in ((g1,'M'),(g2,'D')):
        box=(min(g)-3,1,max(g)+4,15)
        rich1(im,box,[(t,fill)],FONT_DJC,11,outline=out,cross=False,align='c')
    for y in range(16):
        for x in range(0,112,2):
            i,h=tl(x,y);d[i]=px[x,y]|px[x+1,y]<<4
    L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);cz=lzc(bytes(d))
    assert len(cz)<=L,(len(cz),L)
    i=0
    while True:
        i=rom.orig.find(pat,i)
        if i<0:break
        rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
    del rom.streams[o];print('fechamap',min(g1),max(g1),min(g2),max(g2))

def cuadrados():
    rom.A[0x8d1000:0x8d1424]=bytes(0x424);print('cuadrados')
LISTB=['Ciervo sierra jirafa','Escarabajo Hércules','Gran ciervo Grandis','Escarabajo del Cáucaso','Escarabajo elefante','Gran ciervo volante','Cinco cuernos','Ciervo máscara','Ciervo volante menor','Ciervo de lomo rojo','Ciervo Miyama','Ciervo volante plano','Ciervo sierra','Ciervo rojo esbelto','Escarabajo rinoceronte','Cinco cuernos tailandés','Kabuto blanco Grant','Kabuto cuerno serrado','Elefante Actaeon','Ciervo gigante Palawan','Kabuto máscara','Ciervo asta Speciosus','Escarabajo Neptuno','Escarabajo Atlas','Kabuto pala Hirtus','Kabuto color óxido','Ciervo brill. Lacordaire','Ciervo cabeza pequeña','Ciervo brill. Tarandus','Ciervo dorado','Ciervo brill. Burmeister','Kabuto Mollenkampi','Kabuto enano','Ciervo Mandibularis','Escarabajo Centauro','Ciervo Maximus','Escarabajo Satán','Ciervo gigante Alcides','Ciervo brill. Imperialis','Hércules Ricky Blue','Elefante Anubis','Ciervo S. Fabricius','Kabuto Grant (ESP.)','Neptuno (ESP.)']
def lista_bichos():
    import numpy as np
    for i,t in enumerate(LISTB):
        for sz in (11,10,9,8):
            if ImageFont.truetype(FONT_DJC,sz).getlength(t)<=100:break
        im=Image.new('P',(104,16),0)
        rich1(im,(0,0,104,16),[(t,15)],FONT_DJC,sz,outline=12,cross=False,align='l')
        a=np.array(im);rec=bytearray();x0=0
        for w in (32,32,32,8):
            tw=w//8
            for t_ in range(tw*2):
                tx,ty=t_%tw,t_//tw
                for y in range(8):
                    for xx in range(0,8,2):
                        px0=x0+tx*8+xx;py=ty*8+y
                        rec.append(int(a[py,px0])|(int(a[py,px0+1])<<4))
            x0+=w
        assert len(rec)==832
        rom.A[0x106eabc+i*832:0x106eabc+(i+1)*832]=rec
    print('lista_bichos')

def cabecera(o,L_,R_):
    import collections
    v,p,io,oam=load('s1',1420)
    d=rom.stream(o);d0=bytes(d);parts=(32,32,32,16)
    TL=[];t0=0;x0=0
    for w in parts:TL.append((x0,w,t0));t0+=w//8*2;x0+=w
    def tl(x,y):
        for xs,w,t in TL:
            if xs<=x<xs+w:
                tt=t+(y//8)*(w//8)+(x-xs)//8;return tt*32+(y%8)*4+((x-xs)%8)//2,(x-xs)&1
    im=Image.new('P',(112,16));px=im.load()
    for y in range(16):
        for x in range(112):
            i,h=tl(x,y);px[x,y]=(d[i]>>4) if h else d[i]&15
    lum=lambda i:sum(colr(p,256+11*16+i))
    def style(x0,x1):
        c=collections.Counter(px[x,y] for y in range(16) for x in range(x0,x1) if px[x,y])
        out=min(c,key=lum);fill=max((i for i in c if i!=out),key=lambda i:(lum(i)>300)*100000+c[i])
        return fill,out
    sl=style(0,50);sr=style(64,112)
    for (x0,x1,txt,st) in ((0,50,L_,sl),(64,112,R_,sr)):
        for y in range(16):
            for x in range(x0,x1):px[x,y]=0
        for sz in (10,9,8):
            if ImageFont.truetype(FONT_DJC,sz).getlength(txt)<=x1-x0-3:break
        rich1(im,(x0,0,x1,16),[(txt,st[0])],FONT_DJC,sz,outline=st[1],cross=False,align='c')
    for y in range(16):
        for x in range(0,112,2):
            i,h=tl(x,y);d[i]=px[x,y]|px[x+1,y]<<4
    L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);cz=lzc(bytes(d))
    assert len(cz)<=L,(hex(o),len(cz),L)
    i=0
    while True:
        i=rom.orig.find(pat,i)
        if i<0:break
        rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
    del rom.streams[o]
def cabeceras():
    for o in (0x18ada20,0x18adc48,0x18ade44):cabecera(o,'Bichos','Técnicas')
    print('cabeceras')

def estacion(o,txt,x0=64):
    import collections
    v,p,io,oam=load('s1',1420)
    d=rom.stream(o);parts=(32,32,32,32,32,8)
    TL=[];t0=0;xx=0
    for w in parts:TL.append((xx,w,t0));t0+=w//8*2;xx+=w
    def tl(x,y):
        for xs,w,t in TL:
            if xs<=x<xs+w:
                tt=t+(y//8)*(w//8)+(x-xs)//8;return tt*32+(y%8)*4+((x-xs)%8)//2,(x-xs)&1
    W=168;im=Image.new('P',(W,16));px=im.load()
    for y in range(16):
        for x in range(W):
            i,h=tl(x,y);px[x,y]=(d[i]>>4) if h else d[i]&15
    lum=lambda i:sum(colr(p,256+7*16+i))
    c=collections.Counter(px[x,y] for y in range(16) for x in range(0,56) if px[x,y])
    fill=max(c,key=lambda i:(lum(i)>300)*100000+c[i]);out=min(c,key=lum)
    for y in range(16):
        for x in range(x0,W):px[x,y]=0
    sh=None
    mid=[i for i in c if i not in (fill,out)]
    L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L])
    for sz,ol in ((14,out),(13,out),(12,out),(11,out),(10,out),(9,out),(10,None),(9,None),(8,None)):
        for y in range(16):
            for x in range(x0,W):px[x,y]=0
        rich1(im,(x0,0,W,16),[(txt,fill)],FONT_DJC,sz,outline=ol,shadow=None,cross=False,align='l')
        for y in range(16):
            for x in range(0,W,2):
                i,h=tl(x,y);d[i]=px[x,y]|px[x+1,y]<<4
        cz=lzc(bytes(d))
        if len(cz)<=L:break
    assert len(cz)<=L,(hex(o),len(cz),L)
    i=0
    while True:
        i=rom.orig.find(pat,i)
        if i<0:break
        rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
    del rom.streams[o]
def estaciones():
    for o,t in ((0x1a34eec,'PRI.'),(0x1a35104,'VER.'),(0x1a353c4,'OTO.')):estacion(o,t)
    print('estaciones')

JT=['なし','ガンガンスマッシュ','ドラゴンアタック','ダンガン','ローリングスマッシュ','必殺ふうじ','最後の力','ブルロック','ローリングクラッチホールド','カワセミハッグ','ランニングカッター','あいこやぶり','必殺よこく','ローリングドライバー','サイドスクリュースロー','トルネードスロー','サイドロックボム','あせらせ','はんげきかいふく','ダイシャリン','デビルスリーパー','かいふく','ヒャクレツケン','クロスダイブ','サイクロンホイップ','ハヤテ','とくしゅふうじ','あいこボーナス','こうげきダウン','まもりアップ','あいの力','S・A・S','コンプリートスマッシュ','フォレストブリッジ','アースクエイクスロー','サブマリンアタック','ハヤブサ','スーパーダンガン','スーパーローリングスマッシュ','スーパーカワセミハッグ','スーパーランニングカッター','スーパートルネードスロー','スーパーサイドロックボム','スーパーダイシャリン','スーパーハヤテ','スーパーフォレストブリッジ','スーパーハヤブサ','ドラゴンアタック']
def tecnicas():
    import csv,quizdata as Z
    rows=list(csv.reader(open('/mnt/user-data/outputs/mushiking_guion_jp.csv',encoding='utf-8')))
    M={r[3]:r[4] for r in rows if len(r)>=5}
    def es(j):
        if j in Z.SK:return Z.SK[j]
        if j in M and M[j]:return M[j].replace('\n',' ')
        if j.startswith('スーパー') and j[4:] in M:return 'Super '+M[j[4:]]
        return None
    S=[o for o,sz,n in pickle.load(open('pool_lz.pkl','rb')) if sz==832]
    assert len(S)==48
    for o,j in zip(S,JT):
        if j in ('なし','S・A・S'):continue
        t=es(j)
        if not t:print('sin nombre',j);continue
        redraw(o,(32,32,32,8),5,t,10,align='l',dump=('s1',1420))
    print('tecnicas')
    for o in (0x18a5950,0x18a61f4):redraw(o,(32,32,8),13,'Técnica',11,align='l',dump=('s5',1520))
    redraw(0x18a5a8c,(32,32,8),13,'Vitalidad',11,align='l',dump=('s5',1520))

def presentacion():
    D=('w',3390)
    redraw(0x94ae4c,(32,),7,'Fuerza',9,dump=D)
    redraw(0x94b088,(32,16,8),8,'Hab. final',9,dump=D)
    redraw(0x9dbfb0,(8,32,24,8),8,'Superhab.',9,dump=D)
    redraw(0x1049c74,(32,32,32,8),6,'Nada',11,align='r',dump=D)
    for o in (0x8c9f14,0x8cada0,0x8cb3d0,0x8ca8e4):tabfix(o,'Técnica','Téc.')
    for o in (0x8ca01c,0x8cb4d8,0x8ca598,0x8caf1c,0x8cb648):tabfix(o,'Afinidad','Afin.')
    for o in (0x8ca408,0x8ca744,0x8cb7f4):tabfix(o,'Poder')
    redraw(0x94af30,(32,16,8),8,'Hab. final',9,dump=D)
    redraw(0x9dbdf8,(8,32,24,8),8,'Superhab.',9,dump=D)
    icono(0x94b62c,[(0,0,16,16,0),(16,0,8,16,128),(0,16,16,8,192),(16,16,8,8,256)],24,24,7,'Nada',8,(0,2,24,22),('x',3420))
    print('presentacion')

def afin_bg():
    import collections
    for o in (0x1893f38,0x1896818):
        d=rom.stream(o);d0=bytes(d);L=stream_len(rom.orig,o)
        W,H=56,16
        def ix(x,y):
            X=x+8;Y=y+8;return (((Y//8)*32)+X//8)*32+(Y%8)*4+(X%8)//2,(X&1)
        im=Image.new('P',(W,H));px=im.load()
        for y in range(H):
            for x in range(W):
                i,h=ix(x,y);px[x,y]=(d[i]>>4) if h else d[i]&15
        c=collections.Counter(px[x,y] for x in range(W) for y in range(H) if px[x,y])
        print('afin pal',c.most_common(4))
        out=max(c,key=lambda k:0);cols=[k for k,_ in c.most_common()]
        fill=cols[0] if False else max(c,key=lambda k:k) 
        # outline = most common darkest by guess: use most common; fill = second
        out_i=cols[0];fill_i=cols[1] if len(cols)>1 else cols[0]
        for att in range(3):
            for y in range(H):
                for x in range(W):px[x,y]=0
            rich1(im,(0,0,W,H),[('Afin.',fill_i)],FONT_DJC,11-att,outline=out_i,cross=False,align='c')
            for y in range(H):
                for x in range(0,W,2):
                    i,h=ix(x,y);d[i]=px[x,y]|px[x+1,y]<<4
            cz=lzc(bytes(d))
            if len(cz)<=L:break
        assert len(cz)<=L,(hex(o),len(cz),L)
        pat=bytes(rom.orig[o:o+L]);i=0
        while True:
            i=rom.orig.find(pat,i)
            if i<0:break
            rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
        del rom.streams[o]

def objtext(o,lay,W,H,text,size,minsz=7,dark=False,al='c',x0=0,force=None):
    import collections
    d=rom.stream(o);L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L])
    im=Image.new('P',(W,H));px=im.load()
    def loc(x,y):
        for t,w,h,X,Y in lay:
            if X<=x<X+w and Y<=y<Y+h:
                k=((y-Y)//8)*(w//8)+(x-X)//8
                return (t+k)*32+((y-Y)%8)*4+((x-X)%8)//2,(x-X)&1
    for y in range(H):
        for x in range(W):
            r=loc(x,y)
            if r:i,h_=r;px[x,y]=(d[i]>>4) if h_ else d[i]&15
    c=collections.Counter(px[x,y] for y in range(H) for x in range(x0,W) if px[x,y])
    cols=[k for k,_ in c.most_common()]
    print('objtext',hex(o),c.most_common(5))
    fill=cols[0];out=cols[1] if len(cols)>1 else None
    if dark:fill,out=out,fill
    if force:fill,out=force
    for att in range(12):
        for y in range(H):
            for x in range(x0,W):px[x,y]=0
        szz=max(6,size-att)
        while szz>6 and ImageFont.truetype(FONT_DJC,szz).getlength(text)>W-x0-3:szz-=1
        rich1(im,(x0,0,W,H),[(text,fill)],FONT_DJC,szz,outline=(out if att<5 else None),cross=False,align=al)
        for y in range(H):
            for x in range(x0,W,2):
                r=loc(x,y)
                if r:i,_=r;d[i]=px[x,y]|px[x+1,y]<<4
        cz=lzc(bytes(d))
        if len(cz)<=L:break
    assert len(cz)<=L,(hex(o),len(cz),L)
    i=0
    while True:
        i=rom.orig.find(pat,i)
        if i<0:break
        rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
    del rom.streams[o]

def nombres_grandes():
    import csv,quizdata as Z
    rows=list(csv.reader(open('/mnt/user-data/outputs/mushiking_guion_jp.csv',encoding='utf-8')))
    M={r[3]:r[4] for r in rows if len(r)>=5}
    def es(j):
        if j in Z.SK:return Z.SK[j]
        if j in M and M[j]:return M[j].replace('\n',' ')
        if j.startswith('スーパー') and j[4:] in M:return 'Super '+M[j[4:]]
        return None
    g=[o for o,sz,cl in pickle.load(open('/tmp/tidx.pkl','rb'))[1] if sz==832 and 0x18b8000<=o<0x18c3000]
    assert len(g)==96
    lay=[(0,32,16,0,0),(8,32,16,32,0),(16,32,16,64,0),(24,8,16,96,0)]
    bugs=LISTB+['Rinoceronte (ESP.)','Kabuto Maru','Rey (rinoceronte)']
    for i,o in enumerate(g):
        if 1<=i<=47:
            t=es(JT[i])
            if not t:print('sin nombre',JT[i]);continue
        elif i>=49:t=bugs[i-49]
        else:continue
        objtext(o,lay,104,16,t,12,al='l')
    print('nombres_grandes')


def rawtext(a,text,size=12,al='l'):
    import collections
    lay=[(0,32,16,0,0),(8,32,16,32,0),(16,32,16,64,0),(24,8,16,96,0)];W,H=104,16
    d=bytearray(rom.orig[a:a+832]);im=Image.new('P',(W,H));px=im.load()
    def loc(x,y):
        for t,w,h,X,Y in lay:
            if X<=x<X+w and Y<=y<Y+h:
                k=((y-Y)//8)*(w//8)+(x-X)//8
                return (t+k)*32+((y-Y)%8)*4+((x-X)%8)//2,(x-X)&1
    for y in range(H):
        for x in range(W):
            i,h_=loc(x,y);px[x,y]=(d[i]>>4) if h_ else d[i]&15
    c=collections.Counter(px[x,y] for y in range(H) for x in range(W) if px[x,y])
    cols=[k for k,_ in c.most_common()];fill=cols[0];out=cols[1] if len(cols)>1 else None
    for y in range(H):
        for x in range(W):px[x,y]=0
    szz=size
    while szz>6 and ImageFont.truetype(FONT_DJC,szz).getlength(text)>W-3:szz-=1
    rich1(im,(0,0,W,H),[(text,fill)],FONT_DJC,szz,outline=out,cross=False,align=al)
    for y in range(H):
        for x in range(0,W,2):
            i,_=loc(x,y);d[i]=px[x,y]|px[x+1,y]<<4
    rom.A[a:a+832]=d
RAWN=['Sin escanear','Ciervo sierra jirafa','Escarabajo Hércules','Gran ciervo Grandis','Escarabajo del Cáucaso','Escarabajo elefante','Gran ciervo volante','Cinco cuernos','Ciervo máscara','Ciervo volante menor','Ciervo de lomo rojo','Ciervo Miyama','Ciervo volante plano','Ciervo sierra','Ciervo rojo esbelto','Escarabajo rinoceronte','Cinco cuernos tailandés','Kabuto blanco Grant','Kabuto cuerno serrado','Elefante Actaeon','Ciervo gigante Palawan','Kabuto máscara','Ciervo asta Speciosus','Escarabajo Neptuno','Escarabajo Atlas','Kabuto pala Hirtus','Kabuto color óxido','Ciervo brill. Lacordaire','Ciervo cabeza pequeña','Ciervo brill. Tarandus','Ciervo dorado','Ciervo brill. Burmeister','Kabuto Mollenkampi','Kabuto enano','Ciervo Mandibularis','Escarabajo Centauro','Ciervo Maximus','Escarabajo Satán','Ciervo gigante Alcides','Ciervo brill. Imperialis','Hércules Ricky Blue','Elefante Anubis','Ciervo S. Fabricius','Kabuto Grant (ESP.)','Neptuno (ESP.)','Rinoceronte (ESP.)','Kabuto Maru','Rey (rinoceronte)','Escarabajo rinoceronte','Sin carta',None,'Sin cartas Mushi']
def tabla_cruda():
    a0=0x1078d3c
    for k,t in enumerate(RAWN):
        if t:rawtext(a0+(k-51)*832,t)
    print('tabla_cruda',len(RAWN))


def objlines(o,lay,W,H,lines,size=11,boxes=((0,1,168,18),(0,18,168,35)),x1=None):
    """lines: lista de textos (None = no tocar esa caja). x1: {indice: x inicial} para conservar icono."""
    import collections
    d=rom.stream(o);L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L])
    im=Image.new('P',(W,H));px=im.load()
    def loc(x,y):
        for t,w,h,X,Y in lay:
            if X<=x<X+w and Y<=y<Y+h:
                k=((y-Y)//8)*(w//8)+(x-X)//8
                return (t+k)*32+((y-Y)%8)*4+((x-X)%8)//2,(x-X)&1
    for y in range(H):
        for x in range(W):
            r=loc(x,y)
            if r:i,h_=r;px[x,y]=(d[i]>>4) if h_ else d[i]&15
    orig=[[px[x,y] for x in range(W)] for y in range(H)]
    c=collections.Counter(px[x,y] for y in range(H) for x in range(W) if px[x,y])
    cols=[k for k,_ in c.most_common()];fill=cols[0];out=cols[1] if len(cols)>1 else None
    x1=x1 or {}
    for att in range(10):
        for y in range(H):
            for x in range(W):
                keep=any(i in x1 and x<x1[i] and b[1]<=y<b[3] for i,b in enumerate(boxes))
                px[x,y]=orig[y][x] if keep else 0
        for i,(txt,b) in enumerate(zip(lines,boxes)):
            if txt is None:continue
            xs=x1.get(i,0)
            szz=max(6,size-att)
            while szz>6 and ImageFont.truetype(FONT_DJC,szz).getlength(txt)>b[2]-xs-2:szz-=1
            rich1(im,(xs,b[1],b[2],b[3]),[(txt,fill)],FONT_DJC,szz,outline=(out if att<6 else None),cross=False,align='l')
        for y in range(H):
            for x in range(0,W,2):
                r=loc(x,y)
                if r:i,_=r;d[i]=px[x,y]|px[x+1,y]<<4
        cz=lzc(bytes(d))
        if len(cz)<=L:break
    assert len(cz)<=L,(hex(o),len(cz),L)
    i=0
    while True:
        i=rom.orig.find(pat,i)
        if i<0:break
        rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
    del rom.streams[o]
RPS='ganas al piedra-papel-tijera'
CONDS=[(0x1046344,'Tras un empate,',RPS,None),(0x1046744,'Si estás a punto de perder,',RPS,None),(0x1046bc4,'Contra la habilidad rival,',RPS,None),
(0x10474fc,'En la cuenta de 10,','pulsa un botón de técnica',None),(0x10479cc,'Tras recibir una habilidad,',RPS,None),
(0x1047e68,'Tras recibir un ataque,',RPS,None),(0x104833c,'Contra técnicas con «!»,',RPS,None),
(0x10487f8,'Ganando varias veces seguidas,','sigue ganando',None),(0x1048bcc,None,'Ganas al piedra-papel-tijera',None),(0x1049880,None,None,None)]
CONDI=[0x1047024,0x1048ec8,0x10493a4]
def condiciones():
    lay=[(0,64,32,0,0),(32,64,32,64,0),(64,32,32,128,0),(80,8,32,160,0),(84,32,8,0,32),(88,32,8,32,32),(92,32,8,64,32),(96,32,8,96,32),(100,32,8,128,32),(104,8,8,160,32)]
    for o,a,b,_ in CONDS:
        if a is None and b is None:continue
        if a is None:objlines(o,lay,168,40,[None,b])
        else:objlines(o,lay,168,40,[a,b])
    for o in CONDI:objlines(o,lay,168,40,['Para usar la técnica, gana con','al piedra-papel-tijera'],x1={1:19})
    print('condiciones')


def objsides(o,lay,W,H,sides,size=9):
    import collections
    d=rom.stream(o);L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L])
    im=Image.new('P',(W,H));px=im.load()
    def loc(x,y):
        for t,w,h,X,Y in lay:
            if X<=x<X+w and Y<=y<Y+h:
                k=((y-Y)//8)*(w//8)+(x-X)//8
                return (t+k)*32+((y-Y)%8)*4+((x-X)%8)//2,(x-X)&1
    for y in range(H):
        for x in range(W):
            r=loc(x,y)
            if r:i,h_=r;px[x,y]=(d[i]>>4) if h_ else d[i]&15
    plan=[]
    for x0,x1,text in sides:
        c=collections.Counter(px[x,y] for y in range(H) for x in range(x0,x1) if px[x,y])
        cols=[k for k,_ in c.most_common()]
        # relleno = color mas claro entre los dos mas comunes de la zona central
        mid=collections.Counter(px[x,y] for y in range(7,12) for x in range(x0+2,x1-2) if px[x,y])
        fill=mid.most_common(1)[0][0];out=[k for k in cols if k!=fill][0]
        plan.append((x0,x1,text,fill,out))
    for x0,x1,text,fill,out in plan:
        for y in range(3,15):
            for x in range(x0,x1):px[x,y]=0
        szz=size
        while szz>6 and ImageFont.truetype(FONT_DJC,szz).getlength(text)>x1-x0-2:szz-=1
        rich1(im,(x0,2,x1,15),[(text,fill)],FONT_DJC,szz,outline=out,cross=False,align='c')
    for y in range(H):
        for x in range(0,W,2):
            r=loc(x,y)
            if r:i,_=r;d[i]=px[x,y]|px[x+1,y]<<4
    cz=lzc(bytes(d));assert len(cz)<=L,(hex(o),len(cz),L)
    i=0
    while True:
        i=rom.orig.find(pat,i)
        if i<0:break
        rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
    del rom.streams[o]
def cabeceras():
    lay=[(0,32,16,0,0),(8,32,16,32,0),(16,32,16,64,0),(24,16,16,96,0)]
    objtext(0x18a4f10,lay,112,16,'Detalle carta',14,al='l',dark=True)
    for o in (0x1a33f08,0x1a34560):objtext(o,lay,112,16,'Escanear carta',14,al='l',dark=True)
    for o in (0x18ada20,0x18adc48,0x18ade44):objsides(o,lay,112,16,[(0,47,'Bichos'),(64,112,'Técnicas')])
    lA=[(0,32,16,0,0),(8,32,16,32,0),(16,32,16,64,0),(24,32,16,96,0),(32,16,16,128,0)]
    objtext(0x18a5154,lA,144,16,'Escanear carta Mushi',14,al='l',dark=True)
    objtext(0x18aae54,lA,144,16,'Escanear carta técnica',14,al='l',dark=True)
    lC=[(0,32,16,0,0),(8,32,16,32,0),(16,32,16,64,0),(24,32,16,96,0),(32,32,16,128,0),(40,8,16,160,0)]
    SER={0x18aee3c:'Elige mazo y escanea',0x1a34cc0:'Versión de prueba',0x1a34eec:'2003 Primavera',0x1a35104:'2003 Verano limitada',0x1a353c4:'2003 Otoño H',0x1a35600:'2003 Otoño A',0x1a35858:'2004 Primera',0x1a35ad4:'2004 Verano limitada',0x1a35d88:'2004 Primera ampliada',0x1a360c0:'2004 Segunda',0x1a3633c:'100 millones de cartas',0x1a3662c:'2004 Segunda Plus',0x1a3691c:'2005 Primera',0x1a36b94:'2005 Primera Plus'}
    for o,t in SER.items():objtext(o,lC,168,16,t,14,al='l',dark=True)
    objtext(0x9cb094,lC,168,16,'Gran Campeón',14,al='l',dark=True,x0=44)
    print('cabeceras')


def victoria2():
    lay=[(0,32,16,0,0),(8,32,8,0,16)]
    import collections
    d0=rom.stream(0x1b20374);c=collections.Counter(n for q in d0 for n in (q&15,q>>4) if n);cl=[k for k,_ in c.most_common()];FV,OV=5,15
    print('victoria2 cols',c.most_common(4))
    SZV=max(m for m in range(8,24) if all(ImageFont.truetype(FONT_DJC,m).getlength(t)<=29 for t in ('¡VI','CTO','RIA')))
    for k,o in enumerate((0x1b20374,0x1b20474,0x1b20594,0x1b20688,0x1b20738,0x1b20838,0x1b20958,0x1b20a4c)):
        objtext(o,lay,32,24,['¡VI','CTO','RIA','!'][k%4],SZV if k%4!=3 else 24,force=(FV,OV))
    print('victoria2')
    victoria_fija()


def victoria_fija():
    lay=[(0,32,16,0,0),(8,32,8,0,16)]
    FV,OV=5,15
    CW,CH=84,24
    TW=int(__import__('os').environ.get('TW','66'))
    szz=max(m for m in range(8,24) if ImageFont.truetype(FONT_DJC,m).getlength('¡VICTORIA!')<=TW)
    cv=Image.new('P',(CW,CH));rich1(cv,(0,0,TW+2,CH),[('¡VICTORIA!',FV)],FONT_DJC,szz,outline=OV,cross=False,align='c')
    cpx=cv.load()
    for o,cx in ((0x1b20838,0),(0x1b20958,28),(0x1b20a4c,48)):
        d=bytearray(rom.stream(o));L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L])
        for t,w,h,X,Y in lay:
            for yy in range(h):
                for xx in range(0,w,2):
                    k=t+(yy//8)*(w//8)+xx//8
                    a=cpx[cx+X+xx,Y+yy] if cx+X+xx<CW else 0
                    b=cpx[cx+X+xx+1,Y+yy] if cx+X+xx+1<CW else 0
                    d[k*32+(yy%8)*4+(xx%8)//2]=a|b<<4
        cz=lzc(bytes(d));print('victoria_fija',hex(o),len(cz),L,szz)
        assert len(cz)<=L,(hex(o),len(cz),L)
        i=0
        while True:
            i=rom.orig.find(pat,i)
            if i<0:break
            rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
        del rom.streams[o]

def rawtiny(a,text,nt=4,size=8):
    import collections
    W,H=nt*8,8
    d=bytearray(rom.orig[a:a+nt*32]);im=Image.new('P',(W,H));px=im.load()
    for k in range(nt):
        for y in range(8):
            for x in range(8):
                q=d[k*32+y*4+x//2];px[k*8+x,y]=(q>>4) if x&1 else q&15
    c=collections.Counter(px[x,y] for y in range(H) for x in range(W) if px[x,y])
    cols=[k for k,_ in c.most_common() if k!=1] or [1];fill=cols[0];out=1 if c.get(1) and fill!=1 else None
    for y in range(H):
        for x in range(W):px[x,y]=0
    szz=size
    while szz>5 and ImageFont.truetype(FONT_DJC,szz).getlength(text)>W-1:szz-=1
    rich1(im,(0,0,W,H),[(text,fill)],FONT_DJC,szz,outline=out,cross=False,align='c')
    for k in range(nt):
        for y in range(8):
            for x in range(0,8,2):d[k*32+y*4+x//2]=px[k*8+x,y]|px[k*8+x+1,y]<<4
    rom.A[a:a+nt*32]=d
def etiquetas_campo():
    a0=0x9E8C14
    T=['Bloqueo','Apoyo','Contra','Especial','Aviso','Presión','Final','Bonus','Cura','Defensa','Empate','Caída']
    for i,t in enumerate(T):rawtiny(a0+i*128,t)
    T2=['Presión','Bloqueo','Bonus','Cura','Defensa','Empate','Caída']
    for i,t in enumerate(T2):rawtiny(a0+(12+i)*128,t)
    print('etiquetas_campo')

def hoja(o,items):
    """Parche sobre un flujo LZ visto como hoja de 32 teselas de ancho (1D lineal)."""
    import collections
    d=rom.stream(o);L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L]);nt=len(d)//32
    Wd=256;Hh=((nt+31)//32)*8
    def loc(x,y):
        t=(y//8)*32+x//8
        if t>=nt:return None
        return t*32+(y%8)*4+(x%8)//2,(x&1)
    im=Image.new('P',(Wd,Hh));px=im.load()
    for y in range(Hh):
        for x in range(Wd):
            r=loc(x,y)
            if r:i,h_=r;px[x,y]=(d[i]>>4) if h_ else d[i]&15
    for (x0,y0,x1,y1,text,size) in items:
        c=collections.Counter(px[x,y] for y in range(y0,y1) for x in range(x0,x1) if px[x,y])
        cols=[k for k,_ in c.most_common()]
        fill=cols[0];out=cols[1] if len(cols)>1 else None
        for y in range(y0,y1):
            for x in range(x0,x1):px[x,y]=0
        szz=size
        while szz>6 and ImageFont.truetype(FONT_DJC,szz).getlength(text)>(x1-x0)-1:szz-=1
        rich1(im,(x0,y0,x1,y1),[(text,fill)],FONT_DJC,szz,outline=out,cross=False,align='c')
    for y in range(Hh):
        for x in range(0,Wd,2):
            r=loc(x,y)
            if r:i,_=r;d[i]=px[x,y]|px[x+1,y]<<4
    cz=lzc(bytes(d))
    assert len(cz)<=L,(hex(o),len(cz),L)
    i=0
    while True:
        i=rom.orig.find(pat,i)
        if i<0:break
        rom.A[i:i+L]=cz+bytes(L-len(cz));i+=1
    del rom.streams[o]

def estado():
    hoja(0x1b17468,[(32,8,48,24,'D',11),(48,8,64,24,'M',11),(62,8,140,24,'Cartas libres',10),(168,8,190,24,'Vic.',9),(192,8,216,24,'Cmb.',9)])
    hoja(0x1b1122c,[(200,24,218,42,'M',11),(240,24,256,42,'D',11)])
    print('estado')

def resto_nombres():
    import csv,quizdata as Z
    rows=list(csv.reader(open('/mnt/user-data/outputs/mushiking_guion_jp.csv',encoding='utf-8')))
    M={r[3]:r[4] for r in rows if len(r)>=5}
    def es(j):
        if j in Z.SK:return Z.SK[j]
        if j in M and M[j]:return M[j].replace('\n',' ')
        if j.startswith('スーパー') and j[4:] in M:return 'Super '+M[j[4:]]
        return None
    LT=pickle.load(open('/tmp/tidx.pkl','rb'))[1]
    org=rom.orig
    def dl(o):
        d=org;n=int.from_bytes(d[o+1:o+4],'little');out=bytearray();p=o+4
        while len(out)<n:
            f=d[p];p+=1
            for i in range(8):
                if len(out)>=n:break
                if f&(0x80>>i):
                    a,b_=d[p],d[p+1];p+=2;l=(a>>4)+3;dd=((a&15)<<8|b_)+1
                    for _ in range(l):out.append(out[-dd])
                else:out.append(d[p]);p+=1
        return bytes(out)
    def mk(s):return [x for b in s for x in (b&15!=0,b>>4!=0)]
    C=[o for o,sz,cl in LT if sz==832 and 0x18b8000<=o<0x18c3000]
    CM={i:mk(dl(C[i])) for i in range(1,48)}
    lay=[(0,32,16,0,0),(8,32,16,32,0),(16,32,16,64,0),(24,8,16,96,0)]
    n=0
    Bs=[(o,cl) for o,sz,cl in LT if sz==832 and 0x1079000<=o<0x107dd00 and bytes(org[o:o+cl])==bytes(rom.A[o:o+cl])]
    Bm=[mk(dl(o)) for o,_ in Bs]
    sim=lambda x,y:sum(p==q for p,q in zip(x,y))/len(x)
    ids=list(range(1,48))
    # alineación monótona (DP) entre la lista B y los nombres JT 1..47
    NB,NJ=len(Bs),len(ids)
    SC=[[sim(Bm[b],CM[ids[j]]) for j in range(NJ)] for b in range(NB)]
    best=[[0]*(NJ+1) for _ in range(NB+1)];arr=[[None]*(NJ+1) for _ in range(NB+1)]
    for b in range(1,NB+1):
        for j in range(1,NJ+1):
            c=[(best[b-1][j-1]+SC[b-1][j-1],'d'),(best[b-1][j],'u'),(best[b][j-1],'l')]
            best[b][j],arr[b][j]=max(c)
    b,j=NB,NJ;asg={}
    while b>0 and j>0:
        k=arr[b][j]
        if k=='d':asg[b-1]=j-1;b-=1;j-=1
        elif k=='u':b-=1
        else:j-=1
    for bi,(o,_) in enumerate(Bs):
        if bi not in asg:print('B sin asignar',hex(o));continue
        jt=JT[ids[asg[bi]]]
        if SC[bi][asg[bi]]<0.5 or jt in ('なし','S・A・S'):print('B dudoso',hex(o),jt,round(SC[bi][asg[bi]],2));continue
        t=es(jt)
        if t:objtext(o,lay,104,16,t,12,al='l');n+=1
    objtext(0x107dddc,lay,104,16,'Sin técnicas',12,al='l')
    D={0x1904790:'Ciervo Didier',0x190494c:'Ciervo sierra Hasterti',0x1904b30:'Kabuto enano velludo',0x1904cd4:'Ciervo Fistameri',0x1904ecc:'Tres cuernos',0x1905084:'Ciervo pecho abultado',
       0x1905284:'Cuna Giratoria',0x1905424:'Ataque Zarpazo',0x190556c:'Golpe Inverso',0x19056d8:'Voltereta Ígnea',0x1905894:'Trampa Andina',0x1905a24:'Triple Suplex',0x1905bec:'Espejismo',
       0x1905d48:'Super Ataque Zarpazo',0x1905ed0:'Super Golpe Inverso',0x1906074:'Super Triple Suplex',0x1906260:'Super Espejismo'}
    for o,t in D.items():objtext(o,lay,104,16,t,12,al='l')
    rom.A[0x3850c0:0x3850cc]=b'Milagro\0\0\0\0\0'
    rom.A[0x3850cc:0x3850dc]=b'Cinco cuernos\0\0\0'
    print('resto_nombres',n)

def derrota():
    G=[(0,16,16,0,0),(4,8,16,16,0),(6,16,8,0,16)]
    objtext(0x1b23d78,G,24,24,'Cmb.',9)
    objtext(0x1b23e38,G,24,24,'Vic.',9)
    Z=[(0,32,16,0,0),(8,32,16,32,0),(16,32,16,64,0),(24,32,8,0,16),(28,32,8,32,16),(32,32,8,64,16)]
    objtext(0x1b1e0b8,Z,96,24,'¡Ánimo!',20)
    V=[(0,64,8,0,0),(8,64,8,0,8),(16,64,8,0,16)]
    objtext(0x1b1de58,V,64,24,'¡Victoria!',20)
    objtext(0x9cae04,[(0,32,16,0,0),(8,32,16,32,0),(16,32,16,64,0),(24,16,16,96,0),(28,8,16,112,0)],120,16,'Dr.NEBU Masters',14,x0=18,al='l')
    G3=[]
    for r in range(3):G3+=[(r*11,64,8,0,r*8),(r*11+8,16,8,64,r*8),(r*11+10,8,8,80,r*8)]
    for o in (0x1b1c1f0,0x1b1c4c0,0x1b1c7a8,0x1b1ca90,0x1b1cd7c,0x1b1d064,0x1b1d338,0x1b1d614,0x1b1d8e8,0x1b1db58):
        objtext(o,G3,88,24,'¡VICTORIA!',22)

def teclado_nombre():
    base=0x8b42ba
    j=bytes(rom.A[base:base+22])
    if j[:10]!='あいうえお'.encode('shift-jis'):
        print('teclado: fila no encontrada');return
    letras='ａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ'
    filas=[letras[i:i+5] for i in range(0,26,5)]
    for k,f in enumerate(filas):
        a=base+22*k
        t=(f.ljust(5,'　')+'　'*5).encode('shift-jis')
        assert len(t)==20
        rom.A[a:a+20]=t
    print('teclado',len(filas))


hdr();prompts();hints();registros();mesdia();datos();carteles();mesdia2();pestanas();mazos();popup_mazos();confirma();nombres();epitetos();presentacion();hudtags();pildoras();quiz();lugares();fechamap();cuadrados();lista_bichos();cabeceras();estaciones();tecnicas();confirmas();etiquetas_tipo();carteles_evento();afin_bg();derrota();nombres_grandes();estado();resto_nombres();tabla_cruda();condiciones();cabeceras();victoria2();etiquetas_campo();teclado_nombre();borrar_datos()
rom.flush()
open(sys.argv[2],'wb').write(rom.A)
