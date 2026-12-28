import sys
sys.path.insert(0,'/home/claude/w/gfx')
from objsrc import R,load
from gfxlib import unlz
from PIL import Image
LAY=[(0,0,32,16),(32,0,32,16),(64,0,8,16),(0,16,32,8),(32,16,32,8),(64,16,8,8)]
def dec(d):
    im=Image.new('P',(72,24));px=im.load();t=0
    for X,Y,w,h in LAY:
        tw=w//8
        for ty in range(h//8):
            for tx in range(tw):
                for y in range(8):
                    for x in range(8):
                        b=d[(t+ty*tw+tx)*32+y*4+x//2];px[X+tx*8+x,Y+ty*8+y]=(b>>4) if x&1 else b&15
        t+=tw*(h//8)
    return im
def enc(im,d):
    px=im.load();t=0
    for X,Y,w,h in LAY:
        tw=w//8
        for ty in range(h//8):
            for tx in range(tw):
                for y in range(8):
                    for x in range(0,8,2):
                        d[(t+ty*tw+tx)*32+y*4+x//2]=px[X+tx*8+x,Y+ty*8+y]|px[X+tx*8+x+1,Y+ty*8+y]<<4
        t+=tw*(h//8)
if __name__=='__main__':
    v,p,io,oam=load('m9',18430)
    P=[]
    for i in range(16):
        c=p[0x200+2*(15*16+i)]|(p[0x200+2*(15*16+i)+1]<<8);P.append(((c&31)*8,((c>>5)&31)*8,((c>>10)&31)*8))
    S=[0x1e6ab24,0x1e6ac8c,0x1e6ade8,0x1e6af88]
    sh=Image.new('RGB',(72,24*4))
    for j,o in enumerate(S):
        im=dec(unlz(R,o));px=im.load()
        for y in range(24):
            for x in range(72):sh.putpixel((x,j*24+y),P[px[x,y]])
    sh.resize((432,576),Image.NEAREST).save('/tmp/emu/x.png')
