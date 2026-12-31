# The wide keys (Caps, delete, space bar) of the BUILT rom, with the game's own code: the frame round every key is exactly as
# wide as the key's picture and sits on it, a touch anywhere on a key picks that key, and the keyboard opens on the right page
# and key. The kana pages (modes 5 and 6) must do what the untouched patch does. usage: test_wide.py rom [src\en.nds]
import sys,struct,random
from unicorn import *; from unicorn.arm_const import *
from nds import NDS,B
from ssd import lz10
from sfp import rd
R=[UC_ARM_REG_R0+i for i in range(13)]; SPR,LR,PC,CPSR=UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC,UC_ARM_REG_CPSR
MODE,CTX,OBJ,PACK,STOP,SP=0x209a454,0x209f5c0,0x2300000,0x2310000,0x2302000,0x2380000
bad=0
def check(ok,*what):
    global bad
    if not ok:
        bad+=1
        if bad<12: print('   WRONG:',*what)
class Kb:
    # addresses: frame after a move (from, to), frame when the window is made (from, the call), touch routine, first key (from, to)
    A={55:dict(obj=4,x=0x44,code=0x4c,pac=0xec,move=(0x211c3ac,0x211c3d4),make=(0x211c994,0x211ca00),mk=dict(obj=6,pac=5,at=0x20),touch=0x211af80,first=(0x211cde0,0x211cdfc),st=0x40),
       38:dict(obj=7,x=0x4c,code=0x54,pac=0x1c8,move=(0x211c58c,0x211c5b4),make=(0x211cbc4,0x211cc2c),mk=dict(obj=10,pac=11,at=0x14),touch=0x211ae74,first=(0x211cf08,0x211cf1c),st=0x48)}
    def __init__(s,rom,n,mode):
        r=NDS(rom); t=struct.unpack_from('<I',r.m,0x50)[0]; s.n=n; s.mode=mode; s.a=Kb.A[n]; s.u=u=Uc(UC_ARCH_ARM,UC_MODE_ARM); u.mem_map(0x1f00000,0x600000)
        for k in (16,n): e=struct.unpack_from('<8I',r.m,t+32*k); u.mem_write(e[1],bytes(r.get(e[6]))); s.base,s.end=e[1],e[1]+e[2]
        s.eng=struct.unpack_from('<8I',r.m,t+32*16)[1:3]
        p='data_iz/pic2d/menu/MMProfd.SPF_' if n==38 else 'data_iz/DEBUG_BGM_LIST.txt' if mode>4 and rom.replace('\\','/').split('/')[-1]!='en.nds' else 'data_iz/pic2d/menu/MMName.SPF_'
        b=lz10(r.get(p)); s.p={q.split('/')[-1]:b[o:o+z] for q,o,z,e in rd(b)}
        pages=['FCODE0.TXT','FCODE1.TXT','FCODE2.TXT']; s.at={}; a=PACK
        for k in pages+['NEDN_C00.PAC' if n==55 else 'SRD_C60.PAC']: s.at[k]=a; u.mem_write(a,s.p[k]); a+=len(s.p[k])+35&~31
        s.cur=s.at[k]; s.u.mem_write(MODE,struct.pack('<2I',0,mode)); s.fc=[s.at[k] for k in pages]; s.call_=None
        def hook(u,a,z,_):
            if s.base<=a<s.end or s.eng[0]<=a<sum(s.eng): return
            v=s.outside(a)
            for q in R[1:4]+R[12:]: u.reg_write(q,0xDEAD0000)
            u.reg_write(R[0],v); u.reg_write(PC,u.reg_read(LR))
        u.hook_add(UC_HOOK_CODE,hook)
    outside=lambda s,a: 0                    # what a routine outside the two overlays answers
    def w(s,a,*v): s.u.mem_write(a,struct.pack('<%dI'%len(v),*[q&0xffffffff for q in v]))
    def r(s,a,n=1): v=struct.unpack('<%dI'%n,s.u.mem_read(a,4*n)); return v[0] if n==1 else v
    def fresh(s,page):
        s.u.mem_write(OBJ,bytes(0x800)); s.w(OBJ,0x211d784 if s.n==55 else 0); look=0x211a580 if s.n==55 else 0x211a480
        ip=s.r(look)&0xfff; k=s.r(look+8)&0xff; p=s.r(look+16)&0xfff; s.w(OBJ+ip,page); [s.w(OBJ+(k+i)*12+p,a) for i,a in enumerate(s.fc)]; s.w(OBJ+s.a['pac'],s.cur)
    def go(s,a,to,**regs):
        for q in R: s.u.reg_write(q,random.getrandbits(32))
        s.u.reg_write(SPR,SP); s.u.reg_write(LR,STOP)
        for k,v in regs.items(): s.u.reg_write(UC_ARM_REG_R0+int(k[1:]),v)
        s.u.emu_start(a,to,count=100000); assert s.u.reg_read(PC)==to,hex(s.u.reg_read(PC))
    def cell(s,page,x,y): return struct.unpack_from('<H',s.p['FCODE%d.TXT'%page],2*(26*y+x))[0]
    def move(s,page,x,y): # -> x,y,w,h and map of the frame window, after a move
        s.fresh(page); s.w(OBJ+s.a['x'],x,y); s.u.mem_write(OBJ+s.a['code'],struct.pack('<H',s.cell(page,x,y)))
        T=bytearray(random.randbytes(0x30*0x3c)); me=random.randrange(0x30)
        for i in range(0x30):
            q=(0,9) if i==me else random.choice([(0,0),(0,1),(0,2),(1,9),(0,8),(0,7)]); T[i*60:i*60+2]=bytes(q)
        struct.pack_into('<3I',T,me*60+0xc,99,99,4); struct.pack_into('<I',T,me*60+0x18,4); struct.pack_into('<I',T,me*60+0x38,s.cur+64)
        s.u.mem_write(CTX,bytes(0x24)+T+bytes(0x600)); f,to=s.a['move']; o=s.a['obj']
        keep={q:random.getrandbits(32) for q in (8,9,10,11)}; s.go(f,to,**{'r%d'%o:OBJ,'r5':9 if s.n==55 else 0},**{'r%d'%k:v for k,v in keep.items()})
        N=bytearray(s.u.mem_read(CTX+0x24,len(T))); g=N[me*60:me*60+60]; same=bytearray(g)
        for i,z in ((0xc,12),(0x38,4)): same[i:i+z]=T[me*60+i:me*60+i+z]
        check(same==T[me*60:me*60+60],'other fields of the frame changed',(page,x,y)); N[me*60:me*60+60]=T[me*60:me*60+60]; check(N==T,'another window changed',(page,x,y))
        check(s.u.reg_read(SPR)==SP and s.u.reg_read(R[o])==OBJ and all(s.u.reg_read(R[k])==v for k,v in keep.items()),'registers')
        if s.n==38: check(s.u.reg_read(R[5])==0,'r5')
        return struct.unpack_from('<4I',g,0xc)+(struct.unpack_from('<I',g,0x38)[0],)
    def make(s,page,x,y):
        s.fresh(page); s.w(OBJ+s.a['x'],x,y); s.u.mem_write(OBJ+s.a['code'],struct.pack('<H',s.cell(page,x,y))); f,to=s.a['make']; k=s.a['mk']; s.u.mem_write(SP,b'\x55'*0x40)
        s.go(f,to,**{'r%d'%k['obj']:OBJ,'r%d'%k['pac']:s.cur,'r8':1}); d=bytes(s.u.mem_read(SP+k['at'],24)); v=struct.unpack_from('<8H',d)
        check(v[4:]==(0,)*4 and d[16]==0 and s.u.reg_read(R[1])==0 and s.u.reg_read(R[2])==0 and s.u.reg_read(R[3])==9 and s.u.reg_read(R[0])==CTX,'call that makes the frame',v)
        return v[:4]+struct.unpack_from('<I',d,20)
    def touch(s,page,px,py):
        s.fresh(page); s.w(OBJ+0xc,0)
        T=bytearray(0x30*0x3c); T[0:4]=bytes((0,1,1,1)); struct.pack_into('<8I',T,0xc,3,7,26,12,0,0,207,95); s.u.mem_write(CTX,bytes(0x24)+T+bytes(0x600))
        s.w(OBJ+0x600,0xdead,0,0,0); s.go(s.a['touch'],STOP,r0=OBJ,r1=px,r2=py,r3=OBJ+0x600); return struct.unpack('<3IH',s.u.mem_read(OBJ+0x600,14))
    def first(s,page):
        s.fresh(page); f,to=s.a['first']; s.go(f,to,r4=OBJ,r6=OBJ); return struct.unpack('<3IH',s.u.mem_read(OBJ+s.a['st'],14))
    def rows(s): # keys as (first cell, row, cells)
        out=[]
        for pg in range(2 if s.mode<5 else 2):
            for y in range(6):
                x=0
                while x<26:
                    n=1
                    while x+n<26 and s.cell(pg,x+n,y)==s.cell(pg,x,y): n+=1
                    if s.cell(pg,x,y)!=0x2020: out.append((pg,x,y,n))
                    x+=n
        return out
def art(s,page): # the page's picture: which pixels belong to a key
    import numpy as np
    from pacdraw import pac
    m,t,_,_=pac(s.p[('NEDN_BG02.PAC','NEDN_BG03.PAC')[page] if s.n==55 else ('SRD_W61.PAC','SRD_W62.PAC')[page]]); a=np.zeros((96,208),np.uint8)
    for i,v in enumerate(m):
        x=t[v&1023]; x=x[:,::-1] if v&1024 else x; x=x[::-1] if v&2048 else x; a[i//26*8:i//26*8+8,i%26*8:i%26*8+8]=x
    return a
def letters(rom,n,mode):
    s=Kb(rom,n,mode); K=s.rows(); wid={}; A=[art(s,p) for p in (0,1)]; t=0
    for pg,x,y,nn in K:
        want=(x+2,y*2+7,nn+2,4)
        for got,how in ((s.move(pg,x,y),'move'),(s.make(pg,x,y),'made')):
            check(got[:4]==want,how,(pg,x,y,nn),got[:4],want); w=got[2]; m=struct.unpack('<%dH'%(4*w),s.u.mem_read(got[4],8*w)); c=[0]*(4*w); c[w+1],c[2*w-2],c[2*w+1],c[3*w-2]=1,0x401,0x801,0xc01
            check(list(m)==c,how,'map',(pg,x,y,nn),m)
        # window at tile 3,7: the key's picture fills exactly the cells the frame encloses
        a=A[pg][y*16+8:y*16+24,x*8:(x+nn)*8]; k=(a!=9)
        check(k[4:12].any(0).all() or k[:,1:-2].any(0).all(),'picture narrower than the key',(pg,x,y,nn)); wid[nn]=wid.get(nn,0)+1
    for pg in (0,1):
        own={}
        for p,x,y,nn in K:
            if p==pg:
                for c in range(x,x+nn): own[c,y]=(1,x,y,s.cell(pg,x,y))
        free=A[pg].copy()
        for (c,y) in own: free[y*16+8:y*16+24,c*8:c*8+8]=9
        check((free==9).all(),'picture outside the keys',pg)
        for px in range(24,232,3):
            for py in list(range(56,152,3))+[63,64,79,80,143,144,151]:
                y=max(0,(py-64))//16 if py>=64 else 0; w=own.get(((px-24)//8,y),(0,0,0,0)); g=s.touch(pg,px,py); t+=1; check(g==w,'touch',pg,(px,py),g,w)
    f=s.first(0); check(f[:3]==(1,4,1) and f[3]==0x2100|ord('Q'),'first key',f); f=s.first(1); check(f[:3]==(1,4,1) and f[3]==0x2100|ord('q'),'first key',f)
    print(' overlay',n,'mode',mode,'keys',len(K),'by width',wid,'touches',t)
def kana(rom,src,mode):
    a,b=Kb(rom,55,mode),Kb(src,55,mode); assert a.p==b.p; K=a.rows(); t=0
    for pg,x,y,nn in K:
        check(a.move(pg,x,y)==b.move(pg,x,y),'kana move',(pg,x,y)); check(a.make(pg,x,y)==b.make(pg,x,y),'kana make',(pg,x,y))
    for pg in (0,1):
        check(a.first(pg)==b.first(pg),'kana first')
        for px in range(24,232,4):
            for py in range(56,152,4): t+=1; g=a.touch(pg,px,py); check(g==b.touch(pg,px,py),'kana touch',(pg,px,py),g)
    print(' kana mode',mode,'keys',len(K),'touches',t,'same as',src)
def opens(rom):  # which page the keyboard opens on, and which second page is loaded, by mode
    for mode in range(7):
        s=Kb(rom,55,mode); s.fresh(9); s.go(0x211cc50,0x211cc70,r0=MODE,r2=0,r4=OBJ,r7=0xabcd); check(s.u.reg_read(R[1])==0xabcd,'r1'); p=s.r(OBJ+0x50); r0=s.u.reg_read(R[0]); s.go(0x211bcf0,0x211bd0c,r4=OBJ); q=s.u.reg_read(R[2]); c=s.r(0x211c7fc)
        check(p==(mode==1) and q==4 and r0==OBJ and c==0xEA000021,'opening page',mode,p,q)
    print(' opens on capitals, the scouting password on small letters')
if __name__=='__main__':
    random.seed(5); rom=sys.argv[1]; src=sys.argv[2] if len(sys.argv)>2 else B+'src/en.nds'
    print(rom); opens(rom); [letters(rom,55,m) for m in (0,1,2,3,4)]; letters(rom,38,0); [kana(rom,src,m) for m in (5,6)]; print('wrong:',bad); sys.exit(bad>0)
