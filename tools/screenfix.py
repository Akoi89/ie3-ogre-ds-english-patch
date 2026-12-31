# Faults seen on screen, mostly in the wireless menus.
# 1. FONT12T (outline font of typed team names): two of its four drawing routines leave each glyph row after "advance" pixels, not after the
#    12 pixels a row takes. Japanese letters are all 12 wide, so it never showed there; the 2025 patch's narrower letters came out in pieces.
# 2. Two Teamshare messages (ov72) ran past x 232, where the text canvas ends: the rest was drawn into the picture of the Match button.
#    The popup centres without counting the one pixel between letters, so a line ends at 128 + width/2 + letters.
# 3. End Teamshare Mode? is one row now, so it sits at 0x40 like the other one-row questions, not at 0x38.
import struct,zlib
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from kbpatch import load
from nftr import Font
r=load('en'); ks=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def got(ov,a,n):
    if ov<0: p,_,b,_=struct.unpack_from('<4I',r.m,0x20); return r.m[p+a-b:p+a-b+n]
    t=struct.unpack_from('<I',r.m,0x50)[0]; e=struct.unpack_from('<8I',r.m,t+32*ov); return r.get(e[6])[a-e[1]:a-e[1]+n]
PATCH=[]
def put(ov,a,new): PATCH.append((ov,a,got(ov,a,len(new)),bytes(new)))
def asm(ov,a,s): put(ov,a,ks.asm(s,a)[0])
# rows skip = cell width - pixels read; the count now runs down in r2 / r0
asm(-1,0x206bf14,'''
 ldr r0,[sl,#4]
 ldr r0,[r0,#8]
 ldrb r0,[r0]
 subs r2,r0,fp
 ble 0x206bf50
 mov r1,#0xc0
 mov r0,#6
 asrs r5,r5,#2
 sub r6,r6,#2
 nop
 moveq r5,r1
 moveq r6,r0
 addeq sb,sb,#1
 subs r2,r2,#1
 bgt 0x206bf30''')
asm(-1,0x206c080,'''
 ldr r0,[sl,#4]
 ldr r0,[r0,#8]
 ldrb r0,[r0]
 subs r0,r0,r7
 ble 0x206c0b4
 asrs r5,r5,#2
 sub r6,r6,#2
 nop
 moveq r5,#0xc0
 moveq r6,#6
 addeq sb,sb,#1
 subs r0,r0,#1
 bgt 0x206c094''')
F=Font(r.get('data_iz/font/FONT12.NFTR'))
def end(l): return 128+sum(F.glyph(ord(c))[2] for c in l)/2+len(l)
for a,room,old,new in ((0x212326c,40,0x6fc7a836,'No teams to play against.'),
                       (0x21231fc,80,0xfa9b56b1,'You cannot play until you set\nyour team name and emblem.')):
    assert zlib.crc32(got(72,a,room).rstrip(b'\0'))==old and max(map(end,new.split('\n')))<=230; put(72,a,new.encode().ljust(room,b'\0'))
asm(72,0x211fe1c,'mov r3,#0x40')
assert PATCH[-1][2]==bytes(ks.asm('mov r3,#0x38')[0])
# 4. The field menu reads 19 bytes of the team title and adds no end mark, so a 19 or 20 letter title (Japanese ones stop at 18) ran on into
#    old memory: "The Hot-Blooded Boy" with a stray letter. Read the whole 32 byte record, whose last byte is always 0.
asm(0,0x20c9c3c,'mov r3,#0x20'); assert PATCH[-1][2]==bytes(ks.asm('mov r3,#0x13')[0])
# 5. Goal list of the result screen: "ET 1" and "ET2" stood against the minutes ("ET215 min."). Minutes three pixels right, "min" two, no full stop,
#    so the name stays clear. Names one pixel left (47): the last letter of "Tomahawk" fell on the next row.
for a,old,new in ((0x20e8ff4,0xec4ef983,b'ET1\0\0'),(0x20e900c,0xa8e0136e,b'min\0\0')): assert zlib.crc32(got(1,a,5))==old; put(1,a,new)
for a,old,new in ((0x20e8704,0xe,0x11),(0x20db820,0x13,0x16),(0x20db874,0x1b,0x1d),(0x20db8b8,0x30,0x2f)): asm(1,a,'mov r1,#%d'%new); assert PATCH[-1][2]==bytes(ks.asm('mov r1,#%d'%old)[0])
# 6. The answer to a wrong quiz answer (ov23) is copied by a loop with a fixed count, 23 bytes: the exact length of the Japanese line. The English
#    line needs 30 and came out as "That is the incorrect a". Copy 31; the buffer has 256.
asm(23,0x211b5ac,'mov r2,#0xf'); assert PATCH[-1][2]==bytes(ks.asm('mov r2,#0xb')[0])
if __name__=='__main__':
    for p in PATCH: print(p[0],hex(p[1]),len(p[3]))
