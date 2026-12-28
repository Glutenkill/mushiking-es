"""Parches gráficos sobre una ROM ya generada: python3 patch.py entrada.gba salida.gba"""
import sys,struct,glob
from gfxlib import *
import sub
A=bytearray(open(sys.argv[1],'rb').read())
FREE=[0x1ff0000]
def stream_len(b,o):
    n=b[o+1]|b[o+2]<<8|b[o+3]<<16;c=0;p=o+4
    while c<n:
        f=b[p];p+=1
        for i in range(8):
            if c>=n:break
            if f&(0x80>>i):x=b[p]<<8|b[p+1];p+=2;c+=(x>>12)+3
            else:p+=1;c+=1
    return p-o
def put(o,data,name=''):
    L=stream_len(A,o);c=lzc(data)
    if len(c)<=L:
        A[o:o+L]=c+b'\0'*(L-len(c));print(name,hex(o),'en sitio',len(c),'/',L);return
    t=FREE[0];assert not any(A[t:t+len(c)]),'no libre'
    A[t:t+len(c)]=c;FREE[0]=(t+len(c)+3)&~3
    v=struct.pack('<I',0x8000000+o);n=0;i=0
    while True:
        i=A.find(v,i)
        if i<0:break
        if i%4==0 and not (0x370000<=i<0x4a0000) :
            A[i:i+4]=struct.pack('<I',0x8000000+t);n+=1;print('  puntero',hex(i))
        i+=1
    print(name,hex(o),'reubicado a',hex(t),len(c),'>',L,'punteros',n)
def pal(pp):
    out=[];[out.extend(c) for c in pp];return out
def toimg(arr,P):
    im=Image.fromarray(arr.astype(np.uint8),'P');im.putpalette(P+[0]*(768-len(P)));return im
# --- subtítulo ---
SUBG=[(0,64),(32,64),(64,64),(96,16),(104,8)]
def subtitle():
    W,H=216,32
    from scipy.ndimage import binary_dilation as dil
    text='EL CAMINO AL GRAN CAMPEÓN';fn='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
    size=19
    while True:
        f=font(fn,size*4);bb=ImageDraw.Draw(Image.new('L',(10,10))).textbbox((0,0),text,font=f)
        if (bb[2]-bb[0])/4<=W-22:break
        size-=0.5
    Hm=22
    m=np.array(mask(text,f,W-8,Hm,arch=1,shear=0.22))>110
    M=np.zeros((H,W),bool);M[0:Hm,4:W-4]=m
    s=np.ones((3,3),bool);D1=dil(M,s,1);D2=dil(M,s,2)
    out=np.zeros((H,W),np.uint8);out[D2]=4;out[D1]=1
    ys=np.nonzero(M.any(1))[0];y0,y1=ys.min(),ys.max();ramp=[13,13,14,14,12,15,15,11,9]
    for y in range(H):
        t=(y-y0)/max(1,y1-y0);i=min(len(ramp)-1,max(0,int(t*len(ramp))));out[y][M[y]]=ramp[i]
    out[M&~np.roll(M,1,0)]=10
    # crédito pequeño
    cf=font('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',8*4)
    cm=np.array(mask('Traducción: Glutenkill',cf,W,9,scale=4))>100
    C=np.zeros((H,W),bool);C[23:32,:]=cm
    # forzar altura: recortar al lienzo
    CD=dil(C,s,1)
    out[CD&(out==0)]=1;out[C]=10
    return out
D=subtitle()
im=toimg(D,pal(sub.PAL2));im.convert('RGB').resize((216*4,128),Image.NEAREST).save('/tmp/emu/sub_final.png')
SUBS=[0xa2fb94,0xa30458,0xa30d20,0xa315ec,0xa31eb4,0xa3277c,0xa33050,0xa33914,0xa341e4,0xa34ac4,0xa35394,0xa35c5c,0xa36530,0xa36e04,0xa376d8,0xa37fa4]
data=img_to_tiles(toimg(D,pal(sub.PAL2)),SUBG,32,0xd80)
for o in SUBS:put(o,data,'subtitulo')
# --- "Pulsa START" (sprites 32x16 x4) ---
def start():
    from scipy.ndimage import binary_dilation as dil
    W,H=128,16
    f=font('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat-Italic[wght].ttf',13*4,'ExtraBold Italic')
    m=np.array(mask('PULSA START',f,W-4,H-4,scale=4))>110
    M=np.zeros((H,W),bool);M[2:H-2,2:W-2]=m
    D1=dil(M,np.ones((3,3),bool),1)
    out=np.zeros((H,W),np.uint8);out[D1]=1;out[M]=4
    ys=np.nonzero(M.any(1))[0];out[M&(np.arange(H)[:,None]>=ys.max()-1)]=3
    return out
PP3=[(0,144,248),(0,32,0),(152,200,144),(208,232,200),(248,248,248)]+[(0,0,0)]*11
S=start();im=toimg(S,pal(PP3));im.convert('RGB').resize((640,80),Image.NEAREST).save('/tmp/emu/start_final.png')
put(0xa3ad88,img_to_tiles(im,[(i*8,32) for i in range(4)],16,0x400),'start')
open(sys.argv[2],'wb').write(A)
