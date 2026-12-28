import struct,sys
from PIL import Image
def load(pfx,f):
    vram=open('%s_%d.vram'%(pfx,f),'rb').read();pal=open('%s_%d.pal'%(pfx,f),'rb').read()
    io=struct.unpack('<48H',open('%s_%d.io'%(pfx,f),'rb').read());oam=open('%s_%d.oam'%(pfx,f),'rb').read()
    return vram,pal,io,oam
def col(pal,i):
    v=pal[i*2]|pal[i*2+1]<<8
    return ((v&31)*255//31,((v>>5)&31)*255//31,((v>>10)&31)*255//31)
def bg(vram,pal,cnt,n=0):
    cb=((cnt>>2)&3)*0x4000;sb=((cnt>>8)&31)*0x800;d8=cnt>>7&1;sz=cnt>>14
    W=256 if sz in(0,2) else 512;H=256 if sz in(0,1) else 512
    im=Image.new('RGBA',(W,H),(0,0,0,0));px=im.load()
    for ty in range(H//8):
        for tx in range(W//8):
            # screen block layout
            blk=(tx//32)+(ty//32)*(2 if W==512 else 1)
            e=struct.unpack_from('<H',vram,sb+blk*0x800+((ty%32)*32+tx%32)*2)[0]
            t=e&0x3ff;hf=e>>10&1;vf=e>>11&1;pb=e>>12
            for y in range(8):
                for x in range(8):
                    yy=7-y if vf else y;xx=7-x if hf else x
                    if d8:
                        c=vram[cb+t*64+yy*8+xx];
                        if c: px[tx*8+x,ty*8+y]=col(pal,c)+(255,)
                    else:
                        v=vram[cb+t*32+yy*4+xx//2];c=(v>>4) if xx&1 else v&15
                        if c: px[tx*8+x,ty*8+y]=col(pal,pb*16+c)+(255,)
    return im
if __name__=='__main__':
    pfx,f=sys.argv[1],int(sys.argv[2])
    vram,pal,io,oam=load(pfx,f)
    for n in range(3):
        bg(vram,pal,io[4+n]).save('/tmp/emu/%s_%d_bg%d.png'%(pfx,f,n))
