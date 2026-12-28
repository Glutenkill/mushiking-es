"""python3 parche_bps.py original.gba modificada.gba salida.bps  (adaptado de Wizardry Summoner)"""
import sys,zlib
def num(n):
    o=bytearray()
    while True:
        x=n&127;n>>=7
        if not n:o.append(x|128);return bytes(o)
        o.append(x);n-=1
def crea(a,b):
    o=bytearray(b'BPS1')+num(len(a))+num(len(b))+num(0);i=0
    while i<len(b):
        if i<len(a) and a[i]==b[i]:
            j=i
            while j<len(b) and j<len(a) and a[j]==b[j]:j+=1
            o+=num((j-i-1)<<2)
        else:
            k=u=i
            while k<len(b) and k-u<8:
                if k>=len(a) or a[k]!=b[k]:u=k
                k+=1
            j=u+1;o+=num((j-i-1)<<2|1)+b[i:j]
        i=j
    for x in(a,b):o+=zlib.crc32(x).to_bytes(4,'little')
    return bytes(o+zlib.crc32(o).to_bytes(4,'little'))
def aplica(a,p):
    q=4
    def rd():
        nonlocal q
        v=0;s=1
        while True:
            x=p[q];q+=1;v+=(x&127)*s
            if x&128:return v
            s<<=7;v+=s
    assert rd()==len(a);n=rd();rd();o=bytearray()
    while q<len(p)-12:
        x=rd();l=(x>>2)+1
        if x&3==0:o+=a[len(o):len(o)+l]
        else:o+=p[q:q+l];q+=l
    assert len(o)==n and zlib.crc32(o)==int.from_bytes(p[-8:-4],'little');return bytes(o)
if __name__=='__main__':
    a,b=(open(f,'rb').read() for f in sys.argv[1:3]);p=crea(a,b);assert aplica(a,p)==b
    open(sys.argv[3],'wb').write(p);print(len(p),'bytes. CRC32 %08X -> %08X'%(zlib.crc32(a),zlib.crc32(b)))
