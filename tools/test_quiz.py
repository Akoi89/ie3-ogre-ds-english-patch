# usage: python -X utf8 tools/test_quiz.py build/test.nds
# Runs the routine that makes the seven messages of the team quiz (overlay 23, 211b384). Some are copied with a fixed count, so a longer line
# than the Japanese one gets cut. Every message must be a whole line of the overlay; the first three have a name or a number filled in and are only printed.
import sys,struct
import nds; from ndscode import code
from unicorn import *; from unicorn.arm_const import *
r=nds.NDS(sys.argv[1]); C=code(r); t=struct.unpack_from('<I',r.m,0x50)[0]; bad=0; OBJ,SP=0x2380000,0x23f0000
for case in range(7):
    u=Uc(UC_ARCH_ARM,UC_MODE_ARM); u.mem_map(0x2000000,0x400000); u.mem_map(0x3000000,0x10000); u.mem_write(struct.unpack_from('<I',r.m,0x28)[0],bytes(C['arm9']))
    for n in (16,23): u.mem_write(struct.unpack_from('<8I',r.m,t+32*n)[1],bytes(C['ov%d'%n]))
    u.mem_write(OBJ+0xf0,struct.pack('<BBH',3,1,0xd26)); u.mem_write(SP-0x1000,b'\xcc'*0x1000)
    for q,v in ((UC_ARM_REG_SP,SP),(UC_ARM_REG_R0,OBJ),(UC_ARM_REG_R1,case)): u.reg_write(q,v)
    u.emu_start(0x211b384,0x211b63c,count=200000); assert u.reg_read(UC_ARM_REG_PC)==0x211b63c
    s=bytes(u.mem_read(u.reg_read(UC_ARM_REG_SP)+0xb,0x100)).split(b'\0')[0]; ok=case<3 or len(s)>5 and s+b'\0' in bytes(C['ov23']); bad+=not ok
    print(case,'ok ' if ok else 'CUT',ascii(s.decode('cp932','replace')))
print('bad',bad); sys.exit(bad>0)
