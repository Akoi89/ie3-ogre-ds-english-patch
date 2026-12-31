# Moves the cursor over every key of the BUILT rom's keyboard pages with the game's own code (overlay 55, or 38) and
# compares each step with a plain model. usage: test_nav.py rom [plain]   (plain = the model without the slant: a slanted page must then fail)
import sys,struct
from unicorn import *; from unicorn.arm_const import *
from nds import NDS
from ssd import lz10
from sfp import rd
P=sys.argv[1]; r=NDS(P)
def overlay(n):
    t=struct.unpack_from('<I',r.m,0x50)[0]; e=struct.unpack_from('<8I',r.m,t+32*n); return e[1],bytes(r.get(e[6]))
def pages(path):
    b=lz10(r.get(path)); return {n.split('/')[-1]:b[o:o+s] for n,o,s,e in rd(b) if n.split('/')[-1] in ('FCODE0.TXT','FCODE1.TXT','FCODE2.TXT')}
OBJ,VT,CODE,STOP,SP=0x2300000,0x2301000,0x2310000,0x2302000,0x2380000
U,D,L,R=0x40,0x80,0x20,0x10
def tester(n):
    base,code=overlay(n); u=Uc(UC_ARCH_ARM,UC_MODE_ARM); u.mem_map(0x2000000,0x400000); u.mem_write(base,code)
    entry,look,sel,st,pad={55:(0x211aa40,0x211a580,0x211a5d8,0x40,None),38:(None,0x211a480,0x211a4d8,0x48,None)}[n]
    if entry is None:                                # start of the handler: the push before 211a9b0
        a=0x211a9b0
        while struct.unpack_from('<I',code,a-base)[0]!=0xE92D4FF8: a-=4
        entry=a
    def hook(u,a,s,_):
        if base<=a<base+len(code): return
        u.reg_write(UC_ARM_REG_R0,0); [u.reg_write(x,0xDEAD0000) for x in (UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R12)]; u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    u.hook_add(UC_HOOK_CODE,hook)
    def step(grid,state,x,y,key):
        u.mem_write(OBJ,bytes(0x800)); u.mem_write(CODE,grid); u.mem_write(OBJ,struct.pack('<I',VT))
        u.mem_write(VT+0xa8,struct.pack('<2I',sel,look)); u.mem_write(OBJ+8,struct.pack('<3I',4,0,0))
        ip=struct.unpack_from('<I',code,look-base)[0]&0xfff      # field that holds the page number (0 here)
        k=struct.unpack_from('<I',code,look-base+8)[0]&0xff; p=struct.unpack_from('<I',code,look-base+16)[0]&0xfff
        u.mem_write(OBJ+k*12+p,struct.pack('<I',CODE))
        ch=struct.unpack_from('<H',grid,(y*26+x)*2)[0]; u.mem_write(OBJ+st,struct.pack('<3IH',state,x,y,ch))
        u.reg_write(UC_ARM_REG_R0,OBJ); u.reg_write(UC_ARM_REG_R1,key); u.reg_write(UC_ARM_REG_SP,SP); u.reg_write(UC_ARM_REG_LR,STOP)
        u.emu_start(entry,STOP,count=20000); assert u.reg_read(UC_ARM_REG_PC)==STOP
        return struct.unpack('<3IH',u.mem_read(OBJ+st,14))
    return step
def model(g,x,y,key,slant):
    at=lambda x,y: g[y][x] if 0<=y<6 else None
    def snap(x,y):                                   # to the first cell of the key, however wide it is
        c=at(x,y)
        while x>0 and at(x-1,y)==c: x-=1
        return 1,x,y,c
    if key in (U,D):
        c=x+(slant and key==D); v=1 if key==D else -1; y2=y+v
        while 0<=y2<6 and at(c,y2)==0x2020: y2+=v
        return snap(c,y2) if 0<=y2<6 else None       # None: to Confirm or Back
    x2=x
    while 1:
        x2=(x2+(1 if key==R else -1))%26
        if at(x2,y) not in (0x2020,at(x,y)): return snap(x2,y)
def run(n,path,names,slant):
    step=tester(n); total=0
    for name,b in pages(path).items():
        if name not in names: continue
        g=[struct.unpack_from('<26H',b,y*52) for y in range(6)]; keys=[(x,y) for y in range(6) for x in range(26) if g[y][x]!=0x2020 and not(x and g[y][x-1]==g[y][x])]
        bad=0; seen={keys[0]}; todo=[keys[0]]; back=0
        for x,y in keys:
            for k in (U,D,L,R):
                got=step(b,1,x,y,k); want=model(g,x,y,k,slant)
                if want is None: ok=got[0] in (3,4)
                else: ok=got==want
                if not ok: bad+=1; print('  wrong',name,chr(g[y][x]&255),(x,y),hex(k),got,want)
        while todo:
            x,y=todo.pop()
            for k in (U,D,L,R):
                w=step(b,1,x,y,k)
                if w[0]==1 and w[1:3] not in seen: seen.add(w[1:3]); todo.append(w[1:3])
        for x,y in keys:                               # from Confirm and Back up onto the page and down onto it
            for s in (3,4):
                for k in (U,D): assert step(b,s,x,y,k)[0]==1 and step(b,s,x,y,k)[1:3] in keys
        line=lambda x,y,k: ''.join(chr(v[3]&255) for v in walk(step,b,x,y,k))
        print(' overlay',n,name,len(keys),'keys, wrong',bad,', reached',len(seen),'| down from the first key:',ascii(line(*keys[0],D))); total+=bad
    return total
def walk(step,b,x,y,k):
    s=(1,x,y,struct.unpack_from('<H',b,(y*26+x)*2)[0]); o=[s]
    while 1:
        s=step(b,1,s[1],s[2],k)
        if s[0]!=1: return o
        o.append(s)
if __name__=='__main__':
    slant=len(sys.argv)<3
    n=run(55,'data_iz/pic2d/menu/MMName.SPF_',('FCODE0.TXT','FCODE1.TXT','FCODE2.TXT'),slant)
    n+=run(55,'data_iz/DEBUG_BGM_LIST.txt',('FCODE0.TXT','FCODE1.TXT','FCODE2.TXT'),slant)
    n+=run(38,'data_iz/pic2d/menu/MMProfd.SPF_',('FCODE0.TXT','FCODE1.TXT'),slant); sys.exit(n>0)
