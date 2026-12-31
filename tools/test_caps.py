# Capital first, small after, on the BUILT rom with the game's own key handler, lookup, page switch and layouts.
# The rule: a name starts on the capitals; after the first letter the small page comes by itself; Caps still works and then
# stays; emptying the field brings the capitals back. The key under the frame must change with the page: pressing the same
# key twice gives "Aa". Scouting password (mode 1) and kana pages (5, 6) never switch by themselves, and the kana pages,
# mark keys included, must do exactly what the untouched patch does. Presses go through the game's button and stylus routines:
# B deletes without moving the frame and puts its own old sign back, which a test of the key handler alone doesn't see.
# usage: python -X utf8 tools/test_caps.py build/test.nds [src/en.nds]
import sys,struct,random
from unicorn import *; from unicorn.arm_const import *
from nds import NDS,B
import test_wide as T
from test_wide import Kb,R,SPR,LR,PC,MODE,CTX,OBJ,STOP,SP
K={55:dict(entry=0x211a640,st=0x40,page=0x50,len=MODE+8,text=MODE+12,sel=0x211a5d8,full=11,pad=0x211aa40,pen=(0x211b308,0x20,0x30)),38:dict(entry=0x211a530,st=0x48,page=0x58,len=OBJ+0x178,text=OBJ+0xf8,sel=0x211a4d8,full=99,pad=0x211a958,pen=(0x211b0b8,0x28,0x38))}
class Key(Kb):
    def __init__(s,rom,n,mode):
        super().__init__(rom,n,mode); s.k=K[n]; s.rom=rom
        if n==38: s.u.mem_write(0x2099f50,struct.pack('<I',0x2305000))
        s.u.hook_add(UC_HOOK_CODE,s.top,None,0x211afc8,0x211afc8) if n==38 else None
    def outside(s,a):                        # length of a text, width of a letter
        return len(bytes(s.u.mem_read(s.u.reg_read(R[0]),200)).split(b'\0')[0]) if a==0x2023e7c else 6 if a==0x2042b0c else 0
    def top(s,u,a,z,_):                      # sends the text to the top screen: test_profile looks at that
        u.reg_write(PC,u.reg_read(LR)); [u.reg_write(q,0xDEAD0000) for q in R[0:4]+R[12:]]
    def start(s,page):
        s.fresh(page); s.u.mem_write(MODE,struct.pack('<3I',0,s.mode,0)+bytes(24))
        w=bytearray(0x30*0x3c)
        for i,(a,b,on) in enumerate(((0,0,1),(0,1,page==0),(0,2,page==1),(0,9,1),(1,1,1),(1,2,0))): w[i*60:i*60+2]=bytes((a,b)); w[i*60+5]=on
        s.u.mem_write(CTX,bytes(0x24)+w+bytes(0x600))
        if s.n==55:
            for o,f in ((0x164,'DAKUTEN.TXT'),(0x170,'HANDAKU.TXT')):
                if f in s.p: s.u.mem_write(0x2318000+(o-0x164)*0x100,s.p[f]+bytes(4)); s.w(OBJ+o,0x2318000+(o-0x164)*0x100)
    def shown(s): v=s.u.mem_read(CTX+0x24,360); return [v[i*60+5] for i in range(6)]
    page=property(lambda s: s.r(OBJ+s.k['page']))
    text=property(lambda s: bytes(s.u.mem_read(s.k['text'],110)).split(b'\0')[0])
    def aim(s,x,y): s.go(s.k['sel'],STOP,r0=OBJ,r1=x,r2=y,r3=OBJ+s.k['st'])        # the frame goes to this key
    def press(s): s.go(s.k['entry'],STOP,r0=OBJ)
    def button(s,b): s.w(OBJ+8,4,0,0); s.go(s.k['pad'],STOP,r0=OBJ,r1=b)          # A 1, B 2, right 10, left 20, up 40, down 80
    def pen(s,x,y):                          # down and up on one key: the first visit moves the frame, the second types
        f,a,b=s.k['pen']; s.w(OBJ+8,4,0,0); s.u.mem_write(OBJ+b,bytes(16))
        for i in (0,1): s.go(s.k['sel'],STOP,r0=OBJ,r1=x,r2=y,r3=OBJ+(a,b)[i]); s.go(f,STOP,r0=OBJ)
    state=lambda s: struct.unpack('<3IH',s.u.mem_read(OBJ+s.k['st'],14))
def letters(rom,n,mode,trials=250):
    s=Key(rom,n,mode); auto=mode!=1; rnd=random.Random(mode*7+n); keys=[k for k in s.rows()]; presses=flips=same=bs=pads=0
    for t in range(trials):
        page=0 if auto else 1; s.start(page); text=b''; xy=None
        for i in range(40):
            q=rnd.random()
            if q>.85 and xy:                                                # D-pad: wherever it goes, the sign belongs to the key
                was=s.state()[0]; s.button(rnd.choice((0x10,0x20,0x40,0x80))); st=s.state(); pads+=1     # full name: the frame is on Confirm (3)
                if st[0]!=1: s.aim(*xy)
                else: T.check((st[1:3]!=xy or was!=1) and st[3]==s.cell(page,*st[1:3]),'D-pad',n,mode,xy,st); xy=st[1:3]
                continue
            if q<.35 and xy: pass                                           # the same key again, without moving
            elif q<.55: xy=rnd.choice([(x,y) for p,x,y,w in keys if p==page and s.cell(p,x,y)==0x4444])
            elif q<.65: xy=rnd.choice([(x,y) for p,x,y,w in keys if p==page and s.cell(p,x,y)==0x4141])
            else: xy=rnd.choice([(x,y) for p,x,y,w in keys if p==page])
            moved=s.state()[:3]!=(1,*xy); same+=not moved; c=s.cell(page,*xy); before=page; presses+=1; how=rnd.random()
            if how<.25: c=0x4444; s.aim(*xy) if moved else None; s.button(2); bs+=1
            elif how<.5: s.pen(*xy)
            else: s.aim(*xy) if moved else None; s.button(1)
            if c==0x4141: page^=1
            else:
                if c==0x4444: new=text[:-1]
                else: new=text+bytes([c&255]) if len(text)<s.k['full'] else text
                if new!=text and auto: page={0:0,1:1}.get(len(new),page)     # empty: capitals, one letter: small, else as it is
                text=new
            flips+=page!=before and c!=0x4141
            T.check(s.text==text and s.r(s.k['len'])==len(text),'text',n,mode,s.text,text)
            T.check(s.page==page,'page',n,mode,(before,hex(c),text),s.page,page)
            T.check(s.shown()==[1,page==0,page==1,1,1,0],'pictures',n,mode,s.shown(),page)
            st=s.state(); T.check(st[1:]==(*xy,s.cell(s.page,*xy)),'key under the frame',n,mode,st,xy,hex(s.cell(s.page,*xy)))
            if s.page!=page: break
    print(' overlay',n,'mode',mode,'presses',presses,'| same key again',same,'| B button',bs,'| D-pad',pads,'| switched by itself',flips)
    if auto:
        s.start(0); s.aim(4,1)
        for i in range(4): s.press()
        T.check(s.text==b'Qqqq','four times Q',s.text); s.start(0); s.aim(4,1); [s.button(b) for b in (1,1,2,2,1,1)]; T.check(s.text==b'Qq','typed, B to empty, typed again',s.text)
        s.start(0); s.aim(4,1); s.press(); s.aim(0,2); s.press(); s.aim(4,1); s.press(); s.press(); T.check(s.text==b'QQQ','Caps after the first letter stays',s.text)
def kana(rom,src,mode,trials=80):
    a,b=[Key(q,55,mode) for q in (rom,src)]; rnd=random.Random(mode); keys=a.rows(); n=marks=0; T.check(a.p==b.p,'kana files')
    for t in range(trials):
        [k.start(0) for k in (a,b)]
        for i in range(40):
            pg=b.page; q=rnd.random(); want=(0x4242,0x4343) if q<.45 else (0x4444,) if q<.55 else (0x4141,) if q<.6 else None
            x,y=rnd.choice([(x,y) for p,x,y,w in keys if p==pg and (want is None or b.cell(p,x,y) in want)]); m0=b.text
            how=rnd.random()
            for k in (a,b): k.aim(x,y); k.button(2) if how<.2 else k.pen(x,y) if how<.5 else k.button(1)
            n+=1; marks+=b.cell(pg,x,y) in (0x4242,0x4343) and m0!=b.text
            T.check((a.text,a.page,a.state(),a.shown(),a.r(MODE+8))==(b.text,b.page,b.state(),b.shown(),b.r(MODE+8)),'kana differs',mode,m0,hex(b.cell(pg,x,y)),a.text,b.text,a.page,b.page)
    print(' kana mode',mode,'presses',n,'| marks set',marks,'| same as',src)
if __name__=='__main__':
    random.seed(3); rom=sys.argv[1]; src=sys.argv[2] if len(sys.argv)>2 else B+'src/en.nds'; print(rom)
    [letters(rom,55,m) for m in (0,1,2,3,4)]; letters(rom,38,0); [kana(rom,src,m) for m in (5,6)]; print('wrong:',T.bad); sys.exit(T.bad>0)
