"""Ensambla Thumb ARMv4T con libLLVM (no hace falta binutils-arm)."""
import ctypes as C,glob,struct
L=C.CDLL(glob.glob('/usr/lib/*/libLLVM*.so*')[0])
for n in ('TargetInfo','Target','TargetMC','AsmPrinter','AsmParser'):getattr(L,'LLVMInitializeARM'+n)()
def f(n,res,*a):
    x=getattr(L,n);x.restype=res;x.argtypes=a;return x
P,S=C.c_void_p,C.c_char_p
def asm(src):
    m=f('LLVMModuleCreateWithName',P,S)(b'm')
    s=('.syntax unified\n.thumb\n'+src).encode()
    f('LLVMSetModuleInlineAsm2',None,P,S,C.c_size_t)(m,s,len(s))
    t=P();e=S();tr=b'thumbv4t-none-eabi'
    assert not f('LLVMGetTargetFromTriple',C.c_int,S,C.POINTER(P),C.POINTER(S))(tr,C.byref(t),C.byref(e)),e.value
    tm=f('LLVMCreateTargetMachine',P,P,S,S,S,C.c_int,C.c_int,C.c_int)(t,tr,b'arm7tdmi',b'',2,0,0)
    buf=P()
    assert not f('LLVMTargetMachineEmitToMemoryBuffer',C.c_int,P,P,C.c_int,C.POINTER(S),C.POINTER(P))(tm,m,1,C.byref(e),C.byref(buf)),e.value
    o=C.string_at(f('LLVMGetBufferStart',P,P)(buf),f('LLVMGetBufferSize',C.c_size_t,P)(buf))
    sh,=struct.unpack_from('<I',o,32);es,n,si=struct.unpack_from('<3H',o,46)
    H=[struct.unpack_from('<10I',o,sh+i*es) for i in range(n)]
    st=H[si][4]
    for h in H:
        if o[st+h[0]:o.index(b'\0',st+h[0])]==b'.text':return o[h[4]:h[4]+h[5]]
