# Runs the Teamshare profile keyboard of a ROM in an emulated CPU, with the game's own code and font:
#   buttons 211a958 and touch 211b0b8 -> key handler -> send -> top screen (overlay 103) -> font drawing,
#   Confirm, save, load, and the settings card that shows a saved profile (overlay 113).
# Only sound, windows, cache and screen changes are left out (STUB). Every step is compared with a model written here.
#   python -X utf8 tools/test_profile.py build/test.nds
#   ... --png FILE            also draws the box as the font code painted it
import sys,struct,random,time
from unicorn import *; from unicorn.arm_const import *
from nds import NDS,B
from ndscode import blz
from ssd import lz10
from sfp import rd
P='data_iz/pic2d/menu/MMProfd.SPF_'
OBJ,MGR,VT,TOP,VIEW,FONT,FILE,DATA,BUF,STOP=0x2200000,0x2201000,0x2201800,0x2202000,0x2203000,0x2204000,0x2210000,0x2230000,0x2260000,0x22f0000
SP=0x23e0000; SAVE=0x20a0bb4
STUB={0x202cf6c,0x20026d0,0x20f6584,0x20f6530,0x20f6e8c,0x20f5da0,0x20f6084,0x20f60f8,0x20f6510,0x20460a8,0x2041d9c,0x2041ef0,0x2041eac,0x20f2184}
REG=[globals()['UC_ARM_REG_R%d'%i] for i in range(13)]; KEEP=REG[4:12]
class Rom:
    def __init__(s,path):
        s.r=NDS(path); s.t=struct.unpack_from('<I',s.r.m,0x50)[0]
    def get(s,p): return s.r.get(p)
    def mod(s,n):
        if n<0: a,_,base,z=struct.unpack_from('<4I',s.r.m,0x20); d=bytearray(s.r.m[a:a+z]); p=d.find(bytes.fromhex('2106c0de')); ce=struct.unpack_from('<I',d,p-8)[0]; d=d[:0x4000]+blz(d[0x4000:ce-base]) if ce else d
        else:
            e=struct.unpack_from('<8I',s.r.m,s.t+32*n); base=e[1]; d=bytearray(s.r.get(e[6]))
            if e[7]>>24&1: d=bytearray(blz(d[:e[7]&0xffffff]))
        return base,bytes(d)
class M:
    def __init__(s,rom,top):
        s.u=u=Uc(UC_ARCH_ARM,UC_MODE_ARM); u.mem_map(0x2000000,0x400000); s.snd=[]; s.gl=[]
        for n in (-1,16,38,top): u.mem_write(*rom.mod(n))
        s.font=rom.get('data_iz/font/FONT12.NFTR'); u.mem_write(FILE,s.font)
        for a in STUB: u.hook_add(UC_HOOK_CODE,s.stub,None,a,a)
        u.hook_add(UC_HOOK_CODE,s.glyph,None,0x2042b4c,0x2042b4c)
        s.w32(FONT,0x208ffec); s.w32(FONT+0x14,1,1); s.w32(0x2099f50,FONT); s.call(0x2018288,FONT+4,FILE)
        pcs={n.split('/')[-1]:(o,z) for x in [lz10(rom.get(P))] for n,o,z,e in rd(x)}; x=lz10(rom.get(P)); s.pc={n:x[o:o+z] for n,(o,z) in pcs.items()}
        a=DATA; s.at={}
        for n in ('FCODE0.TXT','FCODE1.TXT','FCODE2.TXT','FCODECK.TXT','NGWORD.TXT'): s.at[n]=a; u.mem_write(a,s.pc[n]+bytes(4)); a+=len(s.pc[n])+7&~3
        s.ng=[w for w in s.pc['NGWORD.TXT'].split(b'\r\n') if w]; s.ngt=a; a+=4*len(s.ng)
        for i,w in enumerate(s.ng): u.mem_write(a,w+b'\0'); s.w32(s.ngt+4*i,a); a+=len(w)+1
        assert a<BUF
    def w32(s,a,*v): s.u.mem_write(a,struct.pack('<%dI'%len(v),*[x&0xffffffff for x in v]))
    def r32(s,a): return struct.unpack('<i',s.u.mem_read(a,4))[0]
    def cs(s,a,n=256): return bytes(s.u.mem_read(a,n)).split(b'\0')[0]
    def stub(s,u,a,z,_):
        if a==0x202cf6c: s.snd.append(u.reg_read(REG[1]))
        for r in (1,2,3,12): u.reg_write(REG[r],0xDEAD0000)
        u.reg_write(REG[0],0); u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    def glyph(s,u,a,z,_):
        sp=u.reg_read(UC_ARM_REG_SP); c,wp,h,x,y=struct.unpack('<IIiii',u.mem_read(sp,20)); l,_,t=struct.unpack('<3b',u.mem_read(wp,3)); s.gl.append((x,y,t,h,u.reg_read(REG[3])))
    def call(s,a,*args,stack=(),until=None,regs=()):
        u=s.u; sp=SP-4*len(stack); u.mem_write(SP-0x600,b'\xa5'*0x600); u.mem_write(SP,b'\x5a'*64)
        if stack: s.w32(sp,*stack)
        for i in range(13): u.reg_write(REG[i],0x1110000+i)
        for r,v in regs: u.reg_write(REG[r],v)
        for i,v in enumerate(args): u.reg_write(REG[i],v)
        u.reg_write(UC_ARM_REG_SP,sp); u.reg_write(UC_ARM_REG_LR,STOP); u.emu_start(a,until or STOP,count=30000000)
        assert u.reg_read(UC_ARM_REG_PC)==(until or STOP) and u.reg_read(UC_ARM_REG_SP)==sp and bytes(u.mem_read(SP,64))==b'\x5a'*64,('did not return',hex(a),hex(u.reg_read(UC_ARM_REG_PC)))
        if not until: assert [u.reg_read(r) for r in KEEP]==[0x1110000+i for i in range(4,12)],'registers lost'
        return u.reg_read(REG[0])
# ---- the model
def widths(font): # advance of each code, read from the file by itself
    o={}; m=[]; p=font.find(b'HDWC'); 
    while p>=0:
        a,b=struct.unpack_from('<HH',font,p+8)
        for i in range(a,b+1): o[i]=font[p+16+3*(i-a)+2]
        p=font.find(b'HDWC',p+4)
    C={}; p=font.find(b'PAMC')
    while p>=0:
        a,b,k=struct.unpack_from('<HHI',font,p+8); q=p+20
        if k==0: C.update({c:struct.unpack_from('<H',font,q)[0]+c-a for c in range(a,b+1)})
        elif k==1: C.update({c:struct.unpack_from('<H',font,q+2*(c-a))[0] for c in range(a,b+1)})
        else: C.update(struct.unpack_from('<HH',font,q+2+4*i) for i in range(struct.unpack_from('<H',font,q)[0]))
        p=font.find(b'PAMC',p+4)
    return {c:o[g] for c,g in C.items() if g!=0xffff}
def split(t):
    o=[]; i=0
    while i<len(t): n=2 if t[i]>=0x80 else 1; o.append(t[i:i+n]); i+=n
    return o
def layout(t,W):
    L=split(t); w=[W[int.from_bytes(c,'big')] for c in L]
    def go(words):
        rows=[]; a=0
        while True:
            x=0; i=a
            while i<len(L) and x+w[i]<=(220 if L[i]==b' ' else 215): x+=w[i]+1; i+=1
            if i==len(L): return rows+[L[a:]]
            if words and b' ' in L[a:i]: i=max(k for k in range(a,i) if L[k]==b' ')+1
            rows.append(L[a:i]); a=i
    r=go(1); return b'\n'.join(b''.join(q) for q in (r if len(r)<=3 else go(0))),len(r)
FULL=108
class Kb(M):
    def open(s,saved=b''):                              # as the screen does when it starts
        u=s.u; u.mem_write(OBJ,bytes(0x400)); u.mem_write(TOP,bytes(0x200)); u.mem_write(SAVE-16,b'\x77'*16+saved+bytes(0x80-len(saved))+b'\x77'*16)
        s.w32(MGR,VT); s.w32(VT+0x3c,0x2041df8); s.w32(MGR+8,0,0); s.w32(MGR+0x18,0,0); s.w32(MGR+0x24,0x1f); s.w32(MGR+0x30,0x20); s.w32(MGR+0x84,TOP); s.w32(TOP,s.topvt,MGR)
        s.w32(OBJ+4,MGR,4); s.w32(OBJ+0x48,1,0,0); s.w32(OBJ+0x234,s.at['FCODE0.TXT']); s.w32(OBJ+0x240,s.at['FCODE1.TXT']); s.w32(OBJ+0x24c,s.at['FCODE2.TXT'])
        s.w32(OBJ+0x27c,s.at['FCODECK.TXT'],len(s.pc['FCODECK.TXT'])); s.w32(OBJ+0x180,s.ngt,len(s.ng))
        s.call(0x211ce20,until=0x211ce6c,regs=((4,OBJ),(6,0))); s.call(0x211a4d8,OBJ,0,0,OBJ+0x48); s.call(0x211afc8,OBJ)
    text=lambda s: s.cs(OBJ+0xf8,128)
    key=lambda s,x,y: s.call(0x211a480,OBJ,x,y)
    def button(s,b): s.snd.clear(); s.call(0x211a958,OBJ,b)
    def touch(s,x,y):                                   # stylus down and up on one key
        s.snd.clear()
        s.u.mem_write(OBJ+0x38,bytes(16))
        for a in (0x28,0x38): s.snd.clear(); s.call(0x211a4d8,OBJ,x,y,OBJ+a); s.call(0x211b0b8,OBJ)
    def find(s,code):
        for pg in (0,1):
            f=s.pc['FCODE%d.TXT'%pg]
            for y in range(6):
                for x in range(26):
                    if struct.unpack_from('<H',f,2*(26*y+x))[0]==code: return pg,x,y
    def page(s,p):
        if s.r32(OBJ+0x58)!=p: s.touch(*s.find(0x4141)[1:]); assert s.r32(OBJ+0x58)==p,'page key'
    def hit(s,ch): p,x,y=s.find(0x2100|ch if ch!=32 else 0x2120); s.page(p); s.touch(x,y)
    def draw(s,blink=0):                                # top screen of the keyboard
        s.gl.clear(); s.w32(TOP+0x10,1,BUF); s.u.mem_write(TOP+0x1c,struct.pack('<HH',30,7)); s.w32(TOP+0xe4,0 if blink else 15); s.call(0x21250c0,TOP); return list(s.gl)
def inside(gl,h): return not [q for q in gl if q[0]<0 or q[1]<0 or q[0]+q[2]>q[4] or q[1]+q[3]>h]
class Card(M):
    def show(s,t,rows=(28,6)):
        s.gl.clear(); s.u.mem_write(VIEW,bytes(0x600)); s.w32(VIEW+0x5c,1,BUF); s.u.mem_write(VIEW+0x68,struct.pack('<HH',*rows)); s.u.mem_write(DATA+0x8000,t+b'\0')
        s.u.mem_write(BUF-64,b'\x33'*64); n=rows[0]*rows[1]*32; s.u.mem_write(BUF+n,b'\x33'*4096); s.call(0x2125550,VIEW,0,DATA+0x8000,0x4c,stack=(0x92,0,0))
        assert bytes(s.u.mem_read(BUF-64,64))==b'\x33'*64 and bytes(s.u.mem_read(BUF+n,4096))==b'\x33'*4096,'painted outside the box'
        return list(s.gl)
bad=0; seen=set()
def check(ok,what,*more):
    global bad
    if not ok:
        bad+=1
        if what not in seen: seen.add(what); print('   WRONG:',what,*more)
    return ok
def main(path,png):
    t0=time.time(); rom=Rom(path); k=Kb(rom,103); c=Card(rom,113); W=widths(k.font)
    b,d=rom.mod(103); k.topvt=next(b+i-0x60 for i in range(0,len(d),4) if struct.unpack_from('<I',d,i)[0]==0x2124d08)
    import keyart; want=[keyart.codes(p) for p in list(keyart.PAGES.values())[:2]]
    if not check([k.pc['FCODE0.TXT'],k.pc['FCODE1.TXT']]==want,'the two pages are not the letter pages: opens on',k.pc['FCODE0.TXT'][:20].decode('cp932','replace')): return
    st=dict(presses=0,longest=0,rows=0)
    def state(model,kind=None,snd=None):
        t=k.text(); st['presses']+=1; st['longest']=max(st['longest'],len(t)); lay,n=layout(model,W); st['rows']=max(st['rows'],lay.count(b'\n')+1)
        check(t==model,'text',t,model); check(k.r32(OBJ+0x178)==len(model),'length',k.r32(OBJ+0x178),len(model)); check(k.cs(TOP+0x60)==lay,'text sent to the top screen',k.cs(TOP+0x60),lay)
        if (kind or snd) and len(model)<2: check(k.r32(OBJ+0x58)==len(model),'capitals when empty, small letters after the first',k.r32(OBJ+0x58),model)
        if kind: check(k.r32(OBJ+0x48)==kind,'cursor',k.r32(OBJ+0x48),kind)
        if snd: check(k.snd==[snd],'sound',k.snd,snd)
        check(bytes(k.u.mem_read(SAVE-16,16))+bytes(k.u.mem_read(SAVE+0x80,16))==b'\x77'*32,'bytes beside the save field')
    def room(model,ch): return len(model)<FULL and layout(model+ch,W)[1]<=3
    # 1 every key on both pages, by touch and by the A button
    k.open(); n=0
    for how in ('touch','button'):
        for pg in (0,1):
            k.page(pg); f=k.pc['FCODE%d.TXT'%pg]
            for y in range(6):
                for x in range(26):
                    v=struct.unpack_from('<H',f,2*(26*y+x))[0]
                    if v in (0x2020,0x4141,0x4444) or x and struct.unpack_from('<H',f,2*(26*y+x-1))[0]==v: continue
                    k.page(pg)                          # typing and deleting change the page by themselves
                    if how=='touch': k.touch(x,y)
                    else: k.w32(OBJ+0x48,1); k.call(0x211a4d8,OBJ,x,y,OBJ+0x48); k.button(1)
                    ch=bytes([v&255]); state(ch,1,1); n+=1; k.button(2); state(b'',1,4)
    print('  keys typed one by one:',n)
    # 2 walk the pad over the page: it never stops on a hole and reaches every key
    for pg in (0,1):
        k.open(); k.page(pg); reach=set(); todo=[(0,0)]
        while todo:
            x,y=todo.pop()
            for b in (0x10,0x20,0x40,0x80):
                k.w32(OBJ+0x48,1); k.call(0x211a4d8,OBJ,x,y,OBJ+0x48); k.button(b)
                if k.r32(OBJ+0x48)!=1: continue
                q=(k.r32(OBJ+0x4c),k.r32(OBJ+0x50)); check(k.key(*q)!=0x2020,'pad stops on a hole',q)
                if q not in reach: reach.add(q); todo.append(q)
        f=k.pc['FCODE%d.TXT'%pg]; keys={struct.unpack_from('<H',f,2*i)[0] for i in range(156)}-{0x2020}; got={k.key(*q) for q in reach}; check(got==keys,'keys the pad cannot reach',[hex(q) for q in keys-got])
        print('  pad reaches',len(got),'keys on page',pg)
    # 3 long texts to the limit and beyond, back to nothing, save and load, both boxes painted by the real font code
    R=random.Random(7); word=lambda a,lo,hi: bytes(R.choice(a) for _ in range(R.randint(lo,hi)))
    low=b'abcdefghijklmnopqrstuvwxyz'; allk=bytes(sorted({struct.unpack_from('<H',k.pc['FCODE%d.TXT'%p],2*i)[0]&255 for p in (0,1) for i in range(156)}-{0x20})); KANA='あいうえおがぱっゃアイウエオヴーン！？'.encode('cp932')
    def sentence(i):
        if i==0: return b"Hello! I love football and training with my friends every day after school. Let's play a match together soon! See you."
        if i==1: return b'W'*120
        if i==2: return b'@&%Wm'.replace(b'@',b'M').replace(b'%',b'w')*30
        if i==3: return b'i'*130
        if i==4: return b' '*130
        if i==5: return b'i '*70
        if i==6: return b'Wii '*40
        a=low if i%3 else allk; return b' '.join(word(a,1,R.choice((4,9,40))) for _ in range(60))[:150]
    paint=0; longs=[]
    def both(model,what):
        nonlocal paint
        lay=layout(model,W)[0]; n=len(split(model)); g=k.draw(); paint+=1; check(len(g)==n and inside(g,56),what+': keyboard box',len(g),n)
        g=k.draw(1); check(len(g)==n+1 and inside(g,56),what+': keyboard box with the text cursor',len(g),n+1)
        g=c.show(k.cs(SAVE,128)); check(len(g)==n and inside(g,48) and k.cs(SAVE,128)==lay,what+': settings card',len(g),n,g[-3:],lay,k.cs(SAVE,128))
    def confirm(model,what):
        k.w32(OBJ+0x48,3); k.button(1); check(k.r32(OBJ+0x10)==2,what+': Confirm refused'); k.w32(OBJ+0xc,2); k.w32(OBJ+0x60,15); k.call(0x211c034,OBJ); s=bytes(k.u.mem_read(SAVE,0x80)); check(s[127]==0 and len(s.split(b'\0')[0])<=111,'save field',s)
        both(model,what); st['presses']-=1; k.open(k.cs(SAVE,128)); state(model)
    for i in range(26):
        k.open(); m=b''; T=sentence(i); refused=0
        for ch in T:
            ch=bytes([ch]); ok=room(m,ch); k.hit(ch[0])
            if ok: m+=ch
            refused+=not ok; state(m,3 if ok and len(m)>=FULL else 1,1 if ok else 9)
            if R.random()<.05 and m: k.button(2); m=m[:-1]; state(m,None,4)
        check(refused>0,'never full',i); longs.append(len(m)); confirm(m,'text %d'%i)
        while m: k.touch(*k.find(0x4444)[1:]); m=m[:-1]; state(m,None,4)
        k.button(2); state(b''); confirm(b'','empty')
    print('  26 long texts, letters that fitted:',sorted(longs))
    # 4 old kana profiles (spaces were saved as 0x20) and kana with letters behind them
    for i in range(24):
        n=54 if i<6 else R.randint(0,54); L=[R.choice([KANA[j:j+2] for j in range(0,len(KANA),2)]) for _ in range(n)]; edited=b''.join(L)
        old=b''.join(b' ' if R.random()<(0,.1,.3)[i%3] else q for q in L); k.open(old); state(old); lay,_=layout(old,W); check(lay.count(b'\n')<=2,'old kana text needs a fourth row',old)
        g=k.draw(); check(len(g)==n and inside(g,56),'old kana text in the keyboard box'); g=c.show(old); check(len(g)==n,'old kana text on the card',len(g),n) if b' ' not in old else None
        m=old
        for _ in range(12):
            ch=bytes([R.choice(low+b' ')]); ok=room(m,ch); k.hit(ch[0]); m+=ch if ok else b''; state(m)
        if not any(w in m for w in k.ng): confirm(m,'kana and letters')
        while m: k.button(2); m=b''.join(split(m)[:-1]); state(m)
    # 5 the game's own word filter still works, and does not touch English
    w=next(w for w in k.ng if len(w)>=6); k.open(w); k.w32(OBJ+0x48,3); k.button(1); check(k.r32(OBJ+0x10)==1,'word filter'); print('  word filter: %d words, a kana one is still refused'%len(k.ng))
    print('  %(presses)d steps, longest text %(longest)d bytes, at most %(rows)d rows'%st,'; boxes painted',paint*3,'; %.0f s'%(time.time()-t0))
    # a save field full of anything still loads into 108 bytes, and the codes of the two mark keys do nothing
    for t in (b'a'*127,b'i '*63,KANA[:42]*3,b'a'+KANA[:42]*3,b'abc\n'*31):
        k.open(t); n=len(k.text()); check(n<=109 and k.r32(OBJ+0x178)==min(n,108) and len(k.cs(TOP+0x60))<=111,'overlong save',n,k.r32(OBJ+0x178)); g=k.draw(1); check(inside(g,56),'overlong save: keyboard box')
        while k.r32(OBJ+0x178):
            n=k.r32(OBJ+0x178); k.button(2)
            if not check(k.r32(OBJ+0x178)<n,'delete takes nothing off'): break
        check(k.text()==b'','overlong save: delete to nothing')
    k.open(b'abc')
    for v in (0x4242,0x4343): k.u.mem_write(OBJ+0x54,struct.pack('<H',v)); k.call(0x211a530,OBJ); state(b'abc')
    # 6 what a Japanese copy shows (its own code and font)
    try: jp=Rom(B+'src/jp.nds')
    except OSError: jp=None
    if jp:
        j=Card(jp,113); W2=widths(j.font); low=0; most=0
        for T in (b"Hello! I love football and training with my friends every day after school.",b'i'*FULL,b'Wii '*13):
            lay=layout(T,W)[0]; g=j.show(lay); low+=not inside(g,48); most=max(most,len(g)); print('  Japanese copy:',len(T),'letters sent,',len(g),'drawn, code 0x61 in its font:',0x61 in W2,', x',min(q[0] for q in g),'to',max(q[0]+q[2] for q in g),', y to',max(q[1]+q[3] for q in g))
    if png:
        from PIL import Image; import numpy as np
        def tiles(m,w,h): a=np.frombuffer(bytes(m.u.mem_read(BUF,w*h*32)),np.uint8); a=np.stack([a&15,a>>4],1).reshape(h,w,8,8).transpose(0,2,1,3).reshape(h*8,w*8); return np.where(a>0,0,235).astype(np.uint8)
        T=b"Hello! I love football and training with my friends every day. Let's play a match soon!"; k.open(T); k.draw(1); a=tiles(k,30,7); g=c.show(layout(T,W)[0]); q=tiles(c,28,6)
        o=np.full((56+8+48,240),128,np.uint8); o[:56]=a; o[64:112,:224]=q
        if jp: j.show(layout(T,W)[0]); o=np.vstack([o,np.full((8,240),128,np.uint8),np.pad(tiles(j,28,6),((0,0),(0,16)),constant_values=128)])
        Image.fromarray(o).resize((720,3*len(o)),0).save(png)
if __name__=='__main__':
    a=sys.argv[1:]; png=a[a.index('--png')+1] if '--png' in a else None
    print(a[0]); main(a[0],png); print('RESULT:','ok' if not bad else '%d wrong'%bad); sys.exit(bad>0)
