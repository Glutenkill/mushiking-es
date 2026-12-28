import glob,struct,sys
d=open(__import__('os').environ['ROM'],'rb').read()
def dis(a,o):
    r=lambda b:(o>>b)&7
    t=o>>11
    if t<3: return f"{['lsl','lsr','asr'][t]} r{r(0)},r{r(3)},#{(o>>6)&31}"
    if t==3: return f"{'sub' if o&0x200 else 'add'} r{r(0)},r{r(3)},{'#' if o&0x400 else 'r'}{r(6)}"
    if t<8: return f"{['mov','cmp','add','sub'][t-4]} r{r(8)},#{o&255:#x}"
    if o>>10==0x10: return f"{'and eor lsl lsr asr adc sbc ror tst neg cmp cmn orr mul bic mvn'.split()[(o>>6)&15]} r{r(0)},r{r(3)}"
    if o>>10==0x11: return f"{['add','cmp','mov','bx'][(o>>8)&3]} r{(o&7)|((o>>4)&8)},r{(o>>3)&15}"
    if t==9:
        p=((a+4)&~3)+(o&255)*4; return f"ldr r{r(8)},={struct.unpack_from('<I',d,p)[0]:#x}"
    if o>>12==5: return f"{'str strh strb ldrsb ldr ldrh ldrb ldrsh'.split()[(o>>9)&7]} r{r(0)},[r{r(3)},r{r(6)}]"
    if o>>13==3:
        b=(o>>12)&1;l=(o>>11)&1; return f"{'ldr' if l else 'str'}{'b' if b else ''} r{r(0)},[r{r(3)},#{((o>>6)&31)*(1 if b else 4):#x}]"
    if o>>12==8: return f"{'ldrh' if o&0x800 else 'strh'} r{r(0)},[r{r(3)},#{((o>>6)&31)*2:#x}]"
    if o>>12==9: return f"{'ldr' if o&0x800 else 'str'} r{r(8)},[sp,#{(o&255)*4:#x}]"
    if o>>12==10: return f"add r{r(8)},{'sp' if o&0x800 else 'pc'},#{(o&255)*4:#x}"
    if o>>8==0xb0: return f"add sp,#{'-' if o&0x80 else ''}{(o&127)*4:#x}"
    if o>>12==11: return f"push/pop {o&0x1ff:09b} {'pop' if o&0x800 else 'push'}"
    if o>>12==12: return f"{'ldm' if o&0x800 else 'stm'} r{r(8)},{o&255:08b}"
    if o>>12==13:
        s=o&255; s-=256 if s>127 else 0
        return f"b{'eq ne cs cc mi pl vs vc hi ls ge lt gt le al swi'.split()[(o>>8)&15]} {a+4+s*2:x}"
    if t==28:
        s=o&0x7ff; s-=0x800 if s>0x3ff else 0; return f"b {a+4+s*2:x}"
    if t==30:
        n=struct.unpack_from('<H',d,a+2)[0]; s=o&0x7ff; s-=0x800 if s>0x3ff else 0
        return f"bl {a+4+(s<<12)+((n&0x7ff)<<1):x}"
    return '' if t==31 else hex(o)
def run(a,b):
    for x in range(a,b,2):
        s=dis(x,struct.unpack_from('<H',d,x)[0])
        if s:print(f"{x:x} {s}")
if __name__=='__main__': run(int(sys.argv[1],16),int(sys.argv[2],16))
