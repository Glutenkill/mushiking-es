import sys,glob,pickle
sys.path.insert(0,'/home/claude/w/gfx')
from gfxlib import unlz,stream_len
B=open(glob.glob('/home/claude/w/rom/*.gba')[0],'rb').read()
idx={};o=0x100000;S=[]
while o<len(B)-4:
    if B[o]==0x10 and B[o+3]==0 and B[o+2]<0x80:
        try:
            d=unlz(B,o);n=stream_len(B,o)
            if 64<=len(d)<=24000 and len(d)%32==0 and n>8 and n<len(d)+64:
                S.append((o,len(d),n))
                for t in range(len(d)//32):
                    k=bytes(d[t*32:t*32+32])
                    if len(set(k))>=2:idx.setdefault(k,[]).append((o,t))
                o+=n;continue
        except Exception:pass
    o+=1
pickle.dump((idx,S),open('/tmp/tidx2.pkl','wb'));print(len(S),len(idx))
