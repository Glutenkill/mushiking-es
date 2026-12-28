import sys
sys.path.insert(0,'.')
from objsrc import R,load
from gfxlib import unlz
from PIL import Image
def dec(d):
    im=Image.new('P',(40,16));px=im.load()
    for t in range(10):
        if t<8:X=(t%4)*8;Y=(t//4)*8
        else:X=32;Y=(t-8)*8
        for y in range(8):
            for x in range(8):
                b=d[t*32+y*4+x//2];px[X+x,Y+y]=(b>>4) if x&1 else b&15
    return im
if __name__=='__main__':
    v,p,io,oam=load('y',2600)
    P=[]
    for i in range(16):
        c=p[0x200+2*(9*16+i)]|(p[0x200+2*(9*16+i)+1]<<8);P.append(((c&31)*8,((c>>5)&31)*8,((c>>10)&31)*8))
    L=[0x99ebd0,0x99ec9c,0x99ed5c,0x99ee24,0x99eedc]
    sh=Image.new('RGB',(40,16*5))
    for j,o in enumerate(L):
        im=dec(unlz(R,o));px=im.load()
        for y in range(16):
            for x in range(40):sh.putpixel((x,j*16+y),P[px[x,y]])
    sh.resize((400,800),Image.NEAREST).save('/tmp/emu/x.png')
