import sys
sys.path.insert(0,'.')
from objsrc import load,R
from PIL import Image
v,p,io,oam=load('w',3390)
pal=[((p[0x200+2*(5*16+i)]|(p[0x200+2*(5*16+i)+1]<<8))) for i in range(16)]
pal=[((c&31)*8,((c>>5)&31)*8,((c>>10)&31)*8) for c in pal]
def tiles(a,n,w):
    h=n//w;im=Image.new('RGB',(w*8,h*8))
    for t in range(n):
        for y in range(8):
            for x in range(8):
                b=R[a+t*32+y*4+x//2];c=(b>>4) if x&1 else b&15
                im.putpixel(((t%w)*8+x,(t//w)*8+y),pal[c] if c else (80,0,80))
    return im
def rec(a):
    im=Image.new('RGB',(160,16),(80,0,80));o=a;x=0
    for w in (4,4,4,4,2,1):
        s=tiles(o,w*2,w);im.paste(s,(x,0));x+=w*8;o+=w*2*32
    return im
def sheet(a0,N,out):
    sh=Image.new('RGB',(160*2,16*((N+1)//2)))
    for i in range(N):
        sh.paste(rec(a0+i*1216),((i//((N+1)//2))*160,(i%((N+1)//2))*16))
    sh.resize((sh.width*2,sh.height*2),Image.NEAREST).save(out)
if __name__=='__main__':
    sheet(int(sys.argv[1],16),int(sys.argv[2]),'/tmp/emu/s.png')
