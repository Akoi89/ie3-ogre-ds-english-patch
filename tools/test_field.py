# Runs the field drawing routine (overlay 55, 211b07c) of two ROMs in an emulated CPU and lists the calls it makes.
import sys,struct
sys.argv=[sys.argv[0]]+sys.argv[1:]
from unicorn import *; from unicorn.arm_const import *
import importlib.util
def ov(path,n):
    m=open(path,'rb'); m.seek(0x40); m.seek(0x48); fat,_,ovt,_=struct.unpack('<4I',m.read(16)); m.seek(ovt+32*n); e=struct.unpack('<8I',m.read(32)); m.seek(fat+8*e[6]); a,b=struct.unpack('<2I',m.read(8)); m.seek(a); return e[1],m.read(b-a)
S,OBJ,FONT,VT,STOP=0x209a454,0x2300000,0x2310000,0x2311000,0x2302000
def run(path,what,mode,text):
    base,code=ov(path,55); u=Uc(UC_ARCH_ARM,UC_MODE_ARM); u.mem_map(0x2000000,0x400000); u.mem_write(base,code); log=[]
    u.mem_write(S,struct.pack('<3I',0,mode,len(text))+text+bytes(17-len(text))); u.mem_write(0x2099f50,struct.pack('<I',FONT)); u.mem_write(FONT,struct.pack('<I',VT)); u.mem_write(VT,struct.pack('<16I',*[0x2320000+4*i for i in range(16)]))
    u.mem_write(OBJ+0xc,struct.pack('<I',what)); u.mem_write(OBJ+0x64,struct.pack('<I',0x2330000)); u.mem_write(OBJ+0x94,struct.pack('<IIHH',0x2340000,0,26,3))
    R=lambda r:u.reg_read(r)
    def hook(u,a,s,_):
        if base<=a<base+len(code): return
        lr=R(UC_ARM_REG_LR); r=[R(x) for x in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)]; sp=R(UC_ARM_REG_SP); st=struct.unpack('<7I',u.mem_read(sp,28)); ret=0xDEAD0000
        if a==0x2320008: log.append(('draw',r[1],r[2],bytes(u.mem_read(r[3],20)).split(b'\0')[0],st))
        elif a==0x2042b0c: t=bytes(u.mem_read(r[1],2)); assert t[1]==0; ret={ord('i'):1,ord('W'):7}.get(t[0],5)
        elif a==0x20f2184: log.append((hex(a),*r,st))
        elif a==0x20f2f20 or a==0x204331c: log.append((hex(a),r[0]))
        else: log.append((hex(a),*r[:3 if a in(0x200787c,0x2043310) else 2]))
        for x in (UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R12): u.reg_write(x,0xDEAD0000)
        u.reg_write(UC_ARM_REG_R0,ret); u.reg_write(UC_ARM_REG_PC,lr)
    u.hook_add(UC_HOOK_CODE,hook); keep=[UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8]
    for i,x in enumerate(keep): u.reg_write(x,0x1111*(i+1))
    u.reg_write(UC_ARM_REG_SP,0x2380000); u.reg_write(UC_ARM_REG_R0,OBJ); u.reg_write(UC_ARM_REG_LR,STOP); u.emu_start(0x211b07c,STOP,count=20000)
    assert R(UC_ARM_REG_PC)==STOP and R(UC_ARM_REG_SP)==0x2380000 and [R(x) for x in keep]==[0x1111*(i+1) for i in range(5)]
    return log,bytes(u.mem_read(OBJ,0x200))
if __name__=='__main__':
    old,new=sys.argv[1:3]; K='あいうえおかきく'.encode('cp932'); bad=0
    for what,mode,t in [(w,m,b'') for w in (1,2,3) for m in range(7)]+[(0,m,K[:2*n]) for m in (5,6) for n in range(1,9)]+[(0,3,K)]:
        a,b=run(old,what,mode,t),run(new,what,mode,t); bad+=a!=b
        if a!=b: print('DIFFERENT',what,mode,t,*a[0],'\n',*b[0],sep='\n ')
    print('kana pages and the three messages: differences',bad)
    for m,t in ((0,b'Wii Evans'),(4,b'backothenet'),(3,b'ABCDEFGHIJKLMNOP'),(1,b''),(3,b'Ab'+K[:4])):
        g=[q for q in run(new,0,m,t)[0] if q[0]=='draw']; print(m,t,len(g),[(q[1],q[2],q[3]) for q in g]); assert bool(g)==bool(t) and all(q[4]==(3,0,0x2330000,0x70,0x18,0,0) for q in g)
    sys.exit(bad>0)
