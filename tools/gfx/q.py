import sys,pickle,collections
sys.path.insert(0,'/home/claude/w/gfx')
from objsrc import load,objs
idx,S=pickle.load(open('/tmp/tidx.pkl','rb'))
pfx,fr=sys.argv[1],int(sys.argv[2]);y0,y1=int(sys.argv[3]),int(sys.argv[4])
v=open('/home/claude/w/gfx/dumps/%s_%d.vram'%(pfx,fr),'rb').read()
for r in objs(pfx,fr,y0,y1):
    i,y,x,w,h,t,pb,src=r
    if src:continue
    c=collections.Counter()
    for tt in range(w//8*h//8):
        k=bytes(v[0x10000+(t+tt)*32:0x10000+(t+tt)*32+32])
        for o,_ in idx.get(k,[]):c[o]+=1
    print(i,y,x,w,h,t,[(hex(o),n) for o,n in c.most_common(2)])
