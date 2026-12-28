import sys
sys.path.insert(0,'.')
from objsrc import R,load
from gfxlib import unlz
from PIL import Image
v,p,io,oam=load('d4',1900)
P=[]
for i in range(16):
    c=p[0x200+2*(14*16+i)]|(p[0x200+2*(14*16+i)+1]<<8);P.append(((c&31)*8,((c>>5)&31)*8,((c>>10)&31)*8))
SPR=[(0,0,64,32),(64,0,64,32),(128,0,32,32)]+[(i*32,32,32,16) for i in range(5)]+[(i*32,48,32,8) for i in range(5)]
def render(o):
    d=unlz(R,o);im=Image.new('RGB',(160,56));t=0
    for x0,y0,w,h in SPR:
        tw=w//8
        for ty in range(h//8):
            for tx in range(tw):
                for y in range(8):
                    for x in range(8):
                        b=d[t*32+y*4+x//2] if False else d[(t+ty*tw+tx)*32+y*4+x//2];c=(b>>4) if x&1 else b&15
                        im.putpixel((x0+tx*8+x,y0+ty*8+y),P[c])
        t+=tw*(h//8)
    return im
if __name__=='__main__':
    L=[0x18cca00,0x18ccf64,0x18cd524,0x18cda8c]
    s=Image.new('RGB',(320,112))
    for i,o in enumerate(L):s.paste(render(o),((i%2)*160,(i//2)*56))
    s.resize((960,336),Image.NEAREST).save('/tmp/emu/x.png')
