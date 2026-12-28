import struct,sys
from PIL import Image
from lay import load,col
SZ={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
def sprites(oam):
    out=[]
    for i in range(128):
        a0,a1,a2,_=struct.unpack_from('<4H',oam,i*8)
        if a0>>8&3==2:continue  # disabled
        sh=a0>>14;sz=a1>>14;w,h=SZ[(sh,sz)] if sh<3 else (8,8)
        y=a0&255;x=a1&511
        if x>=256:x-=512
        if y>=160:y-=256
        out.append(dict(i=i,x=x,y=y,w=w,h=h,tile=a2&0x3ff,pb=a2>>12,d8=a0>>13&1,hf=a1>>12&1,vf=a1>>13&1,aff=a0>>8&1,prio=a2>>10&3,mode=a0>>10&3))
    return out
def render(vram,pal,oam,dispcnt):
    im=Image.new('RGBA',(240,160),(0,0,0,0));px=im.load()
    one=dispcnt>>6&1
    for s in sprites(oam):
        tw=s['w']//8;th=s['h']//8
        for ty in range(th):
            for tx in range(tw):
                sx=tw-1-tx if s['hf'] else tx;sy=th-1-ty if s['vf'] else ty
                t=s['tile']+(sy*tw+sx)*(2 if s['d8'] else 1) if one else s['tile']+sy*32+sx*(2 if s['d8'] else 1)
                base=0x10000+t*32
                for y in range(8):
                    for x in range(8):
                        xx=7-x if s['hf'] else x;yy=7-y if s['vf'] else y
                        if s['d8']:c=vram[base+yy*8+xx]if base+yy*8+xx<len(vram) else 0;ci=256+c if c else 0
                        else:
                            v=vram[base+yy*4+xx//2];c=(v>>4) if xx&1 else v&15;ci=256+s['pb']*16+c if c else 0
                        if ci:
                            X=s['x']+tx*8+x;Y=s['y']+ty*8+y
                            if 0<=X<240 and 0<=Y<160:px[X,Y]=col(pal,ci)+(255,)
    return im
if __name__=='__main__':
    pfx,f=sys.argv[1],int(sys.argv[2])
    v,p,io,o=load(pfx,f)
    im=render(v,p,o,io[0]);bgc=Image.new('RGBA',(240,160),(255,0,255,255));bgc.alpha_composite(im);bgc.resize((480,320),Image.NEAREST).save('/tmp/emu/%s_%d_obj.png'%(pfx,f))
    for s in sprites(o):print(s)
