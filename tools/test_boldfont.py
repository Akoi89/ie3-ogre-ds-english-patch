# usage: test_boldfont.py ROM [fix]   (fix = put the patch in first)
# Runs the game's own four FONT12T drawing routines (whole class, from the ROM given) on every letter and compares with the font.
import sys,struct
import nds,ndscode,numpy as np; from nftr import Font
from unicorn import *; from unicorn.arm_const import *
r=nds.NDS(sys.argv[1]); p,_,b,n=struct.unpack_from('<4I',r.m,0x20); fb=r.get('data_iz/font/FONT12T.NFTR'); F=Font(fb)
u=Uc(UC_ARCH_ARM,UC_MODE_ARM); u.mem_map(0x2000000,0x400000); u.mem_map(0x3000000,0x100000); code=bytes(r.m[p:p+n]) if sys.argv[1].replace('\\','/').split('/')[-1]!='jp.nds' else ndscode.code(r)['arm9']; u.mem_write(b,code)
if 'fix' in sys.argv:
    import screenfix
    for ov,a,o,w in screenfix.PATCH:
        if ov<0: assert u.mem_read(a,len(o))==o; u.mem_write(a,w)
u.reg_write(UC_ARM_REG_CPSR,0xdf)
O,P1,P2,CG,W,G,D,ST,RET=0x3000000,0x3000100,0x3000200,0x3000300,0x3000400,0x3000800,0x3010000,0x3080000,0x30f0000
u.mem_write(O+4,struct.pack('<I',P1)); u.mem_write(P1+8,struct.pack('<I',CG)); u.mem_write(CG,bytes([F.cw,F.ch])+struct.pack('<H',F.sz)); u.mem_write(O+0x1c,bytes([2,3]))
# 206bdac: 4 bits a pixel, linear, stride r3 pixels; 206bf74: a byte a pixel, linear
def run(fn,c,x,y,H):
    i=F.idx(c); u.mem_write(G,fb[F.g+i*F.sz:F.g+(i+1)*F.sz]); u.mem_write(W,fb[F.w+3*(i-F.w0):F.w+3*(i-F.w0)+3]); u.mem_write(D,bytes(64*32)); u.mem_write(ST,struct.pack('<6I',1,W,H,x,y,0))
    for q,v in ((UC_ARM_REG_R0,O),(UC_ARM_REG_R1,G),(UC_ARM_REG_R2,D),(UC_ARM_REG_R3,64),(UC_ARM_REG_SP,ST),(UC_ARM_REG_LR,RET)): u.reg_write(q,v)
    u.emu_start(fn,RET,count=200000); assert u.reg_read(UC_ARM_REG_PC)==RET and u.reg_read(UC_ARM_REG_SP)==ST
    d=np.frombuffer(bytes(u.mem_read(D,64*32)),np.uint8)
    return np.stack([d&15,d>>4],1).reshape(-1,64)[:32] if fn==0x206bdac else d.reshape(32,64)
bad=tot=0; codes=sorted({c for a,e,t,q in F.cm if t<2 for c in range(a,e+1) if F.idx(c) is not None})
for c in codes:
    g,l,a=F.glyph(c); i=F.idx(c); l,w,a=struct.unpack_from('<bbb',fb,F.w+3*(i-F.w0))
    bits=np.unpackbits(np.frombuffer(fb,np.uint8,F.sz,F.g+i*F.sz))[:F.cw*F.ch*2].reshape(F.ch,F.cw,2); v=bits[...,0]*2+bits[...,1]
    for fn in (0x206bdac,0x206bf74):
        for x in (3,8):
            o=run(fn,c,x,5,F.ch); e=np.zeros((32,64),int); k=a-l; e[5:5+F.ch,x+l:x+l+k]=v[:,:k]; tot+=1
            if (o!=e).any():
                bad+=1
                if bad<4: print(hex(fn),hex(c),'\n'+'\n'.join(''.join('.123'[z] if z<4 else '?' for z in q[:22]) for q in o[4:19]))
print(len(codes),'letters',tot,'runs','bad',bad); sys.exit(bad>0)
