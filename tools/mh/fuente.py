import glob,struct
from PIL import Image
d=open(__import__('os').environ['ROM'],'rb').read()
F,TB,N=0x1e3ac58,0x8964f0,0x313
codes=[d[TB+i*2:TB+i*2+2] for i in range(N)]
chars=[struct.unpack('<H',c)[0].to_bytes(2,'big').decode('cp932','replace') for c in codes]
rows=(N+15)//16
im=Image.new('L',(192,rows*12))
px=im.load()

vals=set()
for y in range(rows*12):
    for x in range(192):
        b=d[F+y*96+x//2]; v=(b>>4) if x&1 else b&15
        vals.add(v); px[x,y]=v
print(N,sorted(vals))
m={v:(255 if v==0 else max(0,200-i*60)) for i,v in enumerate(sorted(vals))}
im.point(lambda v:m.get(v,0)).crop((0,0,192,12*14)).resize((768,672),0).save('f.png')
print(''.join(chars))
