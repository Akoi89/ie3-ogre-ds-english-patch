# Runs the key handler of the BUILT rom (and of the untouched one) in an emulated CPU against a simple model.
import sys,struct,random
from unicorn import *; from unicorn.arm_const import *
def ov(path,n):
    m=open(path,'rb'); m.seek(0x40); h=struct.unpack('<6I',m.read(24)); m.seek(0x48); fat,_,ovt,_=struct.unpack('<4I',m.read(16))
    m.seek(ovt+32*n); e=struct.unpack('<8I',m.read(32)); m.seek(fat+8*e[6]); a,b=struct.unpack('<2I',m.read(8)); m.seek(a); return e[1],m.read(b-a)
def machine(path):
    base,code=ov(path,55); u=Uc(UC_ARCH_ARM,UC_MODE_ARM); u.mem_map(0x2000000,0x400000); u.mem_write(base,code)
    def hook(u,a,s,_):
        if base<=a<base+len(code): return
        lr=u.reg_read(UC_ARM_REG_LR)
        if a==0x2023e7c: # strlen-like call on the buffer
            p=u.reg_read(UC_ARM_REG_R0); n=0
            while u.mem_read(p+n,1)[0]: n+=1
            u.reg_write(UC_ARM_REG_R0,n)
        for r in (UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R12): u.reg_write(r,0xDEAD0000)
        u.reg_write(UC_ARM_REG_PC,lr)
    u.hook_add(UC_HOOK_CODE,hook); return u
S,OBJ,VT,STOP=0x209a454,0x2300000,0x2301000,0x2302000
ENTRY=int(sys.argv[2],16)
def press(u,code):
    u.mem_write(OBJ+0x4c,struct.pack('<H',code)); u.reg_write(UC_ARM_REG_SP,0x2380000); u.reg_write(UC_ARM_REG_R0,OBJ); u.reg_write(UC_ARM_REG_LR,STOP)
    u.emu_start(ENTRY,STOP,count=20000); assert u.reg_read(UC_ARM_REG_PC)==STOP,hex(u.reg_read(UC_ARM_REG_PC)); assert u.reg_read(UC_ARM_REG_SP)==0x2380000
def run(path,latin,trials,seed):
    MODE=5 if latin is False else 3 if latin is None else 0
    u=machine(path); R=random.Random(seed); bad=0; cur=0; maxlen=0; n=0
    for t in range(trials):
        u.mem_write(OBJ,bytes(0x400)); u.mem_write(OBJ,struct.pack('<I',VT)); u.mem_write(VT,struct.pack('<64I',*[0x2303000]*64)); u.mem_write(S,struct.pack('<3I',0,MODE,0)+bytes(16)+b'\0'+b'\x5a'*7)
        model=[]
        if latin is None:                       # mode 3 copies the saved name in: start from an old kana name
            model=[c.encode('cp932') for c in R.choice(['チーム','あゆむんば','ＡｚムンんーゆAb','ばばばばばばば!','ABCDEFGHIJKLMNOP','Inazuma Natio','ABCDEFGHIJKL'])]
            q=b''.join(model); u.mem_write(S+8,struct.pack('<i',len(q))); u.mem_write(S+12,q)
        for k in range(45):
            u.mem_write(OBJ+0x40,bytes(4)); hit=0
            if R.random()<.3: press(u,0x4444); model=model[:-1]
            else:
                lat=latin if latin is not None else R.random()<.5
                if lat: c=R.choice(b"abcXYZ019 !?.,'&*()=:;-+_^"); code=0x2100|c; b=bytes([c])
                else: b=R.choice('あゆうきがればー。アムンチんａ').encode('cp932'); code=b[0]|b[1]<<8
                if sum(map(len,model))<(16 if MODE>=5 else 11) and sum(map(len,model))+len(b)<=16: model.append(b); hit=1   # letter pages: 11 boxes
                press(u,code)
            want=b''.join(model); got=bytes(u.mem_read(S+12,24)); L=struct.unpack('<i',u.mem_read(S+8,4))[0]; n+=1; maxlen=max(maxlen,L)
            if got[:17].split(b'\0')[0]!=want or L!=len(want) or got[17:]!=b'\x5a'*7: bad+=1
            cur+=(struct.unpack('<i',u.mem_read(OBJ+0x40,4))[0]==3)!=(hit and len(want)>=(16 if MODE>=5 else 11))   # to Confirm when a letter fills it, never after delete
    return dict(presses=n,wrong=bad,wrong_cursor=cur,longest=maxlen)
p=sys.argv[1]; print(p); g=[run(p,True,60,1),run(p,False,60,2),run(p,None,150,3)]; print(' letters',g[0],'\n kana   ',g[1],'\n mixed  ',g[2]); sys.exit(any(q['wrong'] or q['wrong_cursor'] for q in g))
