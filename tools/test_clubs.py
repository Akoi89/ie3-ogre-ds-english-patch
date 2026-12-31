# runs the player-card code of a ROM for every school and club name: prints the two rows. python tools/test_clubs.py build/test.nds
import sys,struct
import nds; from unicorn import *; from unicorn.arm_const import *
from ndscode import code
R=nds.NDS(sys.argv[1]); m=R.m; t=struct.unpack_from('<I',m,0x50)[0]; e=struct.unpack_from('<8I',m,t+32*50); ov=R.get(e[6])
assert not e[7]>>24&1
arm=code(nds.load('en'))['arm9']; sch,clb=R.get('data_iz/logic/schinfo.dat'),R.get('data_iz/logic/clubinfo.dat')
bad=0
def run(kind,i):
    u=Uc(UC_ARCH_ARM,UC_MODE_ARM); u.mem_map(0x2000000,0x400000); u.mem_write(0x2000000,arm); u.mem_write(e[1],ov)
    S,C,O,P,SP=0x2300000,0x2301000,0x2302000,0x2303000,0x2310000
    u.mem_write(S,sch); u.mem_write(C,clb); u.mem_write(P+0x4d,bytes([i if kind=='s' else 0])); u.mem_write(O+0xe8,struct.pack('<H',5 if kind=='s' else 0x200)); u.mem_write(O+0xea,bytes([i])); u.mem_write(O+0x364,struct.pack('<I',C)); u.mem_write(O+0x370,struct.pack('<I',S))
    for r,v in ((UC_ARM_REG_R0,P),(UC_ARM_REG_R4,S),(UC_ARM_REG_R5,C),(UC_ARM_REG_R6,0),(UC_ARM_REG_R7,O),(UC_ARM_REG_R10,0x1234),(UC_ARM_REG_R11,0x5678),(UC_ARM_REG_SP,SP)): u.reg_write(r,v)
    u.emu_start(0x211ca04,0x211cac4,count=5000); assert u.reg_read(UC_ARM_REG_PC)==0x211cac4 and u.reg_read(UC_ARM_REG_SP)==SP and u.reg_read(UC_ARM_REG_R7)==O and u.reg_read(UC_ARM_REG_R6)==0 and u.reg_read(UC_ARM_REG_R10)==0x1234
    p=struct.unpack('<2I',u.mem_read(SP+0x38,8)); return [bytes(u.mem_read(q,0x80)).split(b'\0')[0].decode('cp932','replace') if q else None for q in p]
from nftr import *
for kind,d in (('s',sch),('c',clb)):
    for i in range(1,len(d)//32):
        n=d[i*32:i*32+20].split(b'\0')[0].decode('cp932','replace'); a,b=run(kind,i)
        if a is None: 
            hidden=kind=='s' and not d[i*32+0x13]; bad+=bool(n and not hidden)      # that byte tells the game to show no school name
            if n: print(kind,i,'the game never shows this one:' if hidden else 'MISSING',n)
            continue
        ok=(a+b==n and not b) or (a+' '+b==n); bad+=not ok
        if b or not ok: print(kind,i,'ok ' if ok else 'BAD',repr(a),repr(b))
print('bad',bad); sys.exit(bad>0)
