import sys,glob,pickle,struct
sys.path.insert(0,'/home/claude/w/gfx')
from ui import *
R=open(glob.glob('/home/claude/w/rom/*.gba')[0],'rb').read()
L=pickle.load(open('/tmp/lz.pkl','rb'))
_c={}
def dec(o):
    if o not in _c:_c[o]=unlz(R,o)
    return _c[o]
SH={(0,0):(1,1),(0,1):(2,2),(0,2):(4,4),(0,3):(8,8),(1,0):(2,1),(1,1):(4,1),(1,2):(4,2),(1,3):(8,4),(2,0):(1,2),(2,1):(1,4),(2,2):(2,4),(2,3):(4,8)}
def objs(pfx,f,ymin=0,ymax=160):
    v,p,io,oam=load(pfx,f);out=[]
    for i in range(128):
        a0,a1,a2=struct.unpack_from('<3H',oam,i*8)
        if (a0>>8)&3==2 or (a0>>13)&1:continue
        y=a0&255;x=a1&511
        if not(ymin<=y<ymax):continue
        w,h=SH[(a0>>14,a1>>14)];t=a2&1023
        blob=v[0x10000+t*32:0x10000+t*32+w*h*32]
        src=[]
        for o,n,_ in L:
            d=dec(o);j=d.find(blob[:64])
            if j>=0:src.append((hex(o),j))
        out.append((i,y,x,w*8,h*8,t,a2>>12,src[:3]))
    return out
if __name__=='__main__':
    for r in objs(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])):print(r)
