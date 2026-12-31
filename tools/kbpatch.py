# ov55 keyboard: one-byte letters. Small ARM encoder via keystone if present, else fixed words.
import struct
from nds import load
W=lambda *w: struct.pack('<%dI'%len(w),*w)
r=load('en'); _t=struct.unpack_from('<I',r.m,0x50)[0]
_e=struct.unpack_from('<8I',r.m,_t+32*55); BASE=_e[1]; OV=r.get(_e[6])
def old(a,n): return OV[a-BASE:a-BASE+n]
def b(frm,to): return 0xEA000000|((to-frm-8)>>2)&0xffffff
def lit(a,rd,to): return 0xE59F0000|rd<<12|(to-a-8)
# delete: 211a978..211a988, loop body in 211b83c..211b850 (six heading pointers nothing reads after SEL).
# Walks from the start: a byte >= 0x80 begins a two-byte letter. Looking only at the byte before the end is wrong,
# because a second byte can be >= 0x80 too.
DEL=W(0xE5953008,            # ldr r3,[r5,#8]
      0xE3A00000,            # mov r0,#0
      b(0x211a980,0x211b83c),
      b(0x211a984,0x211b83c)&0x0fffffff|0xB0000000,  # blt loop
      b(0x211a988,0x211a9cc))
LOOP=W(0xE1A02000,           # mov r2,r0            start of this letter
      0xE19610D0,            # ldrsb r1,[r6,r0]
      0xE2800001,            # add r0,r0,#1
      0xE0400FC1,            # sub r0,r0,r1,asr #31
      0xE1500003,            # cmp r0,r3
      b(0x211b850,0x211a984))
# append: 211a9a4..211a9d4
APP=W(0xE5952008,            # a9a4 ldr r2,[r5,#8]
      0xE1D414BC,            # a9a8 ldrh r1,[r4,#0x4c]
      0xE7C61002,            # a9ac strb r1,[r6,r2]
      0xE2822001,            # a9b0 add r2,r2,#1
      0xE1A01421,            # a9b4 lsr r1,r1,#8
      0xE3510021,            # a9b8 cmp r1,#0x21
      0x17C61002,            # a9bc strbne r1,[r6,r2]
      0x12822001,            # a9c0 addne r2,r2,#1
      0xE3520010,            # a9c4 cmp r2,#16
      0xC2422002,            # a9c8 subgt r2,r2,#2    (two-byte letter at 15: refused)
      0xE5852008,            # a9cc str r2,[r5,#8]
      0xE1A00004,            # a9d0 mov r0,r4
      0xE7C67002)            # a9d4 strb r7,[r6,r2]
# file choice: 211b768..211b7d0
A=0x211b768; TB=A+48; ST=TB+28
KANA=b'/data_iz/DEBUG_BGM_LIST.txt\0'; assert len(KANA)==28
BG=[0x211d98c,0x211d944,0x211d968,0x211d968,0x211d9b0,0x211d9d4,0x211d9f8]
SEL=W(lit(A,5,0x211b838),    # ldr r5,=0x209a454
      0xE5955004,            # ldr r5,[r5,#4]
      0xE3550006,            # cmp r5,#6
      0x83A05000,            # movhi r5,#0
      0xE3550005,            # cmp r5,#5
      lit(A+20,0,0x211b834)&0x0fffffff|0x30000000,  # ldrlo r0,=MMName.SPF_
      0x228F0000|(ST-(A+24)-8), # addhs r0,pc,#..  (kana pages)
      0xE28410A4,            # add r1,r4,#0xa4
      0xEB000000|((0x20f316c-(A+32)-8)>>2)&0xffffff, # bl load
      0xE28F0000|(TB-(A+36)-8), # add r0,pc,#..
      0xE7900105,            # ldr r0,[r0,r5,lsl #2]
      b(A+44,0x211b7d0))+W(*BG)+KANA
assert len(SEL)==0x211b7d0-A
# name field: 211b0b4..211b238. One letter centred in each 10-pixel box, 11 boxes (the field pictures have 11 boxes to match).
# From the first two-byte letter on the rest is drawn as Nintendo did (kana pages, an old kana team name).
# The two routines after it (211b158, 211b1e0) differed in one address and one number and are now one (ONE, TWO),
# which makes the room. STRL adds 5 to the length on the letter pages, so the game's "16 is full" comes at 11 letters.
FIELD=W(0xE5971064, # b4 ldr r1,[r7,#0x64]
        0xE3510000, # b8 cmp r1,#0
        0x0A000089, # bc beq 0x211b2e8
        0xE3A00000, # c0 mov r0,#0
        0xE3A02D15, # c4 mov r2,#0x540
        0xEBFBB1EB, # c8 bl 0x200787c
        0xE5980000, # cc ldr r0,[r8]
        0xE3A01002, # d0 mov r1,#2
        0xE1A02004, # d4 mov r2,r4
        0xEBFCA08C, # d8 bl 0x2043310
        0xE3A00003, # dc mov r0,#3
        0xE3A01000, # e0 mov r1,#0
        0xE5972064, # e4 ldr r2,[r7,#0x64]
        0xE3A03070, # e8 mov r3,#0x70
        0xE3A0C018, # ec mov ip,#0x18
        0xE88D100F, # f0 stm sp,{r0,r1,r2,r3,ip}
        0xE58D1014, # f4 str r1,[sp,#0x14]
        0xE58D1018, # f8 str r1,[sp,#0x18]
        0xE59F61F4, # fc ldr r6,[pc,#500]
        0xE1D600D0, # 100 ldrsb r0,[r6]
        0xE3500000, # 104 cmp r0,#0
        0x1355006E, # 108 cmpne r5,#110
        0x0A000013, # 10c beq 0x211b160
        0xE3500000, # 110 cmp r0,#0
        0xBA00000A, # 114 blt 0x211b144
        0xE58D001C, # 118 str r0,[sp,#0x1c]
        0xE5980000, # 11c ldr r0,[r8]
        0xE28D101C, # 120 add r1,sp,#0x1c
        0xEBFC9E78, # 124 bl 0x2042b0c
        0xE2600009, # 128 rsb r0,r0,#9
        0xE08510C0, # 12c add r1,r5,r0,asr #1
        0xE28D301C, # 130 add r3,sp,#0x1c
        0xEB00000E, # 134 bl 0x211b174
        0xE2866001, # 138 add r6,r6,#1
        0xE285500A, # 13c add r5,r5,#10
        0xEAFFFFEE, # 140 b 0x211b100
        0xE59F01A8, # 144 ldr r0,[pc,#424]
        0xE1A01005, # 148 mov r1,r5
        0xE5900004, # 14c ldr r0,[r0,#4]
        0xE1A03006, # 150 mov r3,r6
        0xE3500004, # 154 cmp r0,#4
        0x22811005, # 158 addhs r1,r1,#5
        0xEB000004, # 15c bl 0x211b174
        0xE5970064, # 160 ldr r0,[r7,#0x64]
        0xE3A01D15, # 164 mov r1,#0x540
        0xEBFB9D58, # 168 bl 0x20026d0
        0xE5C7405C, # 16c strb r4,[r7,#0x5c]
        0xEA00005C, # 170 b 0x211b2e8
        0xE5980000, # 174 ldr r0,[r8]
        0xE3A02006, # 178 mov r2,#6
        0xE590C000, # 17c ldr ip,[r0]
        0xE59CF008, # 180 ldr pc,[ip,#8]
        0xE92D4008, # 184 push {r3,lr}
        0xEBFC233B, # 188 bl 0x2023e7c
        0xE59F1160, # 18c ldr r1,[pc,#352]
        0xE5911004, # 190 ldr r1,[r1,#4]
        0xE3510005, # 194 cmp r1,#5
        0x32800005, # 198 addlo r0,r0,#5
        0xE8BD8008, # 19c pop {r3,pc}
        0xE59F5158, # 1a0 ldr r5,[pc,#344]
        0xE3A0600D, # 1a4 mov r6,#0xd
        0xEA000001, # 1a8 b 0x211b1b4
        0xE59F5148, # 1ac ldr r5,[pc,#328]
        0xE3A06006, # 1b0 mov r6,#6
        0xE2870090, # 1b4 add r0,r7,#0x90
        0xEBFF5F58, # 1b8 bl 0x20f2f20
        0xE5980000, # 1bc ldr r0,[r8]
        0xE1A01004, # 1c0 mov r1,r4
        0xE3A02004, # 1c4 mov r2,#4
        0xEBFCA050, # 1c8 bl 0x2043310
        0xE3A00003, # 1cc mov r0,#3
        0xE3A01002, # 1d0 mov r1,#2
        0xE3A02000, # 1d4 mov r2,#0
        0xE88D0001, # 1d8 stm sp,{r0}
        0xE58D0004, # 1dc str r0,[sp,#4]
        0xE58D1008, # 1e0 str r1,[sp,#8]
        0xE58D400C, # 1e4 str r4,[sp,#0xc]
        0xE58D2010, # 1e8 str r2,[sp,#0x10]
        0xE58D6014, # 1ec str r6,[sp,#0x14]
        0xE58D4018, # 1f0 str r4,[sp,#0x18]
        0xE1D709BE, # 1f4 ldrh r0,[r7,#0x9e]
        0xE1D729BC, # 1f8 ldrh r2,[r7,#0x9c]
        0xE5971094, # 1fc ldr r1,[r7,#0x94]
        0xE1A03180, # 200 lsl r3,r0,#3
        0xE1A00005, # 204 mov r0,r5
        0xE1A02182, # 208 lsl r2,r2,#3
        0xEBFF5BDC, # 20c bl 0x20f2184
        0xE5980000, # 210 ldr r0,[r8]
        0xEBFCA040, # 214 bl 0x204331c
        0xE1D729BC, # 218 ldrh r2,[r7,#0x9c]
        0xE1D719BE, # 21c ldrh r1,[r7,#0x9e]
        0xE5970094, # 220 ldr r0,[r7,#0x94]
        0xE5C740A0, # 224 strb r4,[r7,#0xa0]
        0xE0010192, # 228 mul r1,r2,r1
        0xE1A01281, # 22c lsl r1,r1,#5
        0xEBFB9D26, # 230 bl 0x20026d0
        0xEA00002B, # 234 b 0x211b2e8
        )
STRL,ONE,TWO=0x211b184,0x211b1ac,0x211b1a0
bl=lambda f,t: b(f,t)|0x01000000
assert len(FIELD)==0x211b238-0x211b0b4
# After a key, a full field moves the cursor to Confirm unless the key was 4141, 4242 or 4343. The original never had a
# full field after delete (4444); with the 11 letter limit it can (a saved name of 12 to 16 letters), so 4444 joins them.
CURSOR=W(0xE1D414BC,         # a9f4 ldrh r1,[r4,#0x4c]
         0xE0210421,         # a9f8 eor r0,r1,r1,lsr #8   low byte 0 when both bytes are the same
         0xE31000FF,         # a9fc tst r0,#0xff          (carry is still set by the cmp at a9ec)
         0x02400C41,         # aa00 subeq r0,r0,#0x4100
         0x03500C03,         # aa04 cmpeq r0,#0x300
         0x83A00003,         # aa08 movhi r0,#3
         0x85840040,         # aa0c strhi r0,[r4,#0x40]
         0xE8BD83F8)         # aa10 pop {r3-r9,pc}
# Down looks under the right half of the key, not the left (the rows are slanted). The kana pages have no slant: no change.
SLANT=[(a,W(0xE2871001)) for a in (0x211aad8,0x211ab28)]   # add r1,r7,#1 for mov r1,r7
assert all(old(a,4)==W(0xE1A01007) for a,_ in SLANT)
# Caps and the space bar. The frame round the selected key was 4 cells wide for a key of 2 (one empty cell each side); now
# it is the key's width + 2, with the maps of keyart.frames. The rows of the letter pages also sit 8 pixels lower than the
# kana rows. Both only for modes below 5: the kana pages (friend code, cinema password) are as Nintendo made them.
# Modes: 0 player's name, 1 scouting password, 2 team name, 3 team name again (starts from the old one), 4 a password (set
# nowhere), 5 friend code, 6 cinema password. The team name had a page of its own without a switch key, NEDN_BG06. It now
# has the same two pages as the player's name. Names open on the capitals, the scouting password on the small letters,
# which every official one has. The code that showed BG06 (211c7fc..211c887) is free: GEOM and STORE live there.
# GEOM: r0 object -> r0 x, r1 y, r2 width of the frame, r3 place of its map
GEOM=W( # 23 words
        0xE59FC3E4, # 800 ldr ip,LIT(0x211cbec)
        0xE59CC004, # 804 ldr ip,[ip,#4]
        0xE1D034BC, # 808 ldrh r3,[r0,#0x4c]
        0xE5901048, # 80c ldr r1,[r0,#0x48]
        0xE5900044, # 810 ldr r0,[r0,#0x44]
        0xE27CC004, # 814 rsbs ip,ip,#4
        0x33A03000, # 818 movlo r3,#0
        0xE1A01081, # 81c lsl r1,r1,#1
        0xE2A11006, # 820 adc r1,r1,#6
        0xE2800002, # 824 add r0,r0,#2
        0xE3A02004, # 828 mov r2,#4
        0xE2433C21, # 82c sub r3,r3,#0x2100
        0xE3530020, # 830 cmp r3,#0x20
        0x03A0200E, # 834 moveq r2,#14
        0xE2433A02, # 838 sub r3,r3,#0x2000
        0xE3530041, # 83c cmp r3,#0x41
        0x03A02007, # 840 moveq r2,#7
        0xE3530FD1, # 844 cmp r3,#0x344
        0x03A02005, # 848 moveq r2,#5
        0xE0823102, # 84c add r3,r2,r2,lsl #2
        0xE1A03183, # 850 lsl r3,r3,#3
        0xE24330A0, # 854 sub r3,r3,#160
        0xE12FFF1E, # 858 bx lr
        )
STORE=W( # 9 words
        0xE594C0EC, # 860 ldr ip,[r4,#0xec]
        0xE083300C, # 864 add r3,r3,ip
        0xE59CC00C, # 868 ldr ip,[ip,#0xc]
        0xE083300C, # 86c add r3,r3,ip
        0xE585305C, # 870 str r3,[r5,#0x5c]
        0xE285C030, # 874 add ip,r5,#0x30
        0xE88C0007, # 878 stm ip,{r0,r1,r2}
        0xE3A06001, # 87c mov r6,#1
        0xE12FFF1E, # 880 bx lr
        )
# after a move: the window with id 9 on screen 0 gets x, y, width and map
MOVE=W( # 10 words
        0xE1A00004, # 3ac mov r0,r4
        0xEB000112, # 3b0 bl GEOM55
        0xE59F5094, # 3b4 ldr r5,LIT(0x211c450)
        0xE3A06030, # 3b8 mov r6,#0x30
        0xE1D5C2B4, # 3bc ldrh ip,[r5,#0x24]
        0xE35C0C09, # 3c0 cmp ip,#0x900
        0x0B000125, # 3c4 bleq STORE55
        0xE285503C, # 3c8 add r5,r5,#0x3c
        0xE2566001, # 3cc subs r6,r6,#1
        0x1AFFFFF9, # 3d0 bne again
        )
# the same when the window is made
OPEN=W( # 12 words
        0xE1A00006, # 994 mov r0,r6
        0xEBFFFF98, # 998 bl GEOM55
        0xE595400C, # 99c ldr r4,[r5,#0xc]
        0xE0854004, # 9a0 add r4,r5,r4
        0xE0844003, # 9a4 add r4,r4,r3
        0xE1CD02B0, # 9a8 strh r0,[sp,#0x20]
        0xE1CD12B2, # 9ac strh r1,[sp,#0x22]
        0xE1CD22B4, # 9b0 strh r2,[sp,#0x24]
        0xE3A00004, # 9b4 mov r0,#4
        0xE3A01000, # 9b8 mov r1,#0
        0xE1A00000, # 9bc mov r0,r0
        0xE1A00000, # 9c0 mov r0,r0
        )
# touch: from the pixel to the cell
TOUCH=W( # 16 words
        0xEB00000A, # fe8 bl LETTERS
        0xE1A071A7, # fec lsr r7,r7,#3
        0xE2C77007, # ff0 sbc r7,r7,#7
        0xE0877FA7, # ff4 add r7,r7,r7,lsr #31
        0xE1A070C7, # ff8 asr r7,r7,#1
        0xE1A041A4, # ffc lsr r4,r4,#3
        0xE2444003, # 000 sub r4,r4,#3
        0xE1A00006, # 004 mov r0,r6
        0xE1A01004, # 008 mov r1,r4
        0xE1A02007, # 00c mov r2,r7
        0xEBFFFD5A, # 010 bl LOOK
        0xEA000003, # 014 b 0x211b028
        0xE59FC2D4, # 018 ldr ip,LIT(0x211b2f4)
        0xE59CC004, # 01c ldr ip,[ip,#4]
        0xE35C0005, # 020 cmp ip,#5
        0xE12FFF1E, # 024 bx lr
        )
# first key: Q on the letter pages, cell 0,0 on the kana pages
START=W( # 7 words
        0xEBFFF88C, # de0 bl LETTERS
        0x33A01004, # de4 movlo r1,#4
        0x23A01000, # de8 movhs r1,#0
        0xE1A02121, # dec lsr r2,r1,#2
        0xE1A00004, # df0 mov r0,r4
        0xE2843040, # df4 add r3,r4,#0x40
        0xEBFFF5F6, # df8 bl SELECT
        )
WIDE=[(0x211c7fc,W(b(0x211c7fc,0x211c888))),(0x211c800,GEOM),(0x211c860,STORE),(0x211c3ac,MOVE),(0x211c994,OPEN),(0x211afe8,TOUCH),(0x211cde0,START),
    (0x211bd04,W(0xE3A02004)),   # mov r2,#4: the team name loads the same second page as the player's name
    (0x211cc58,W(0xE3500001,     # cmp r0,#1: opening page
                 0x03A02001,     # moveq r2,#1
                 0xE1A00000,
                 0xE5842050)),   # str r2,[r4,#0x50]
    (0x211cc6c,W(0xE1A00000))]
# Capital first, small after. When a letter was added or taken off: one letter there and the capitals
# showing, or none there and the small letters showing (length + page = 1 either way), and the game's own Caps switch at
# 211a710 runs. So a name starts with a capital and goes on small; Caps still works and then stays. Not for the scouting
# password (mode 1) nor the kana pages (5, 6). After any switch the key under the frame is looked up again: the game keeps
# its sign at +0x4c and would type the old page's letter when the same key is pressed twice.
# Room: the two kana mark keys had the same routine twice (211a774 table at +0x164, 211a870 table at +0x170). Now both use
# the first one, r8 says which (1 or 13, +0x163), and 211a878..211a95f is free.
MARKS=[(0x211a790,W(0xE0849008,     # add sb,r4,r8
                    0xE5999163)),   # ldr sb,[sb,#0x163]
       (0x211a7a8,W(0xE1A08007)),   # mov r8,r7          (r7 is 0)
       (0x211a870,W(0xE3A0800D,     # mov r8,#13
                    b(0x211a874,0x211a774)))]
AUTO=W(0xE12FFF31,           # a878 blx r1               the call that stood at 211a9e0
       0xE9950003,           # a87c ldmib r5,{r0,r1}     mode, length
       0xE5942050,           # a880 ldr r2,[r4,#0x50]    page: 0 capitals, 1 small
       0xE3E0301D,           # a884 mvn r3,#0x1d         every mode but 0, 2, 3 and 4
       0xE1180053,           # a888 tst r8,r3,asr r0     (r8 is 1)
       0x00811002,           # a88c addeq r1,r1,r2
       0x03510001,           # a890 cmpeq r1,#1
       b(0x211a894,0x211a710)&0x0fffffff,  # beq the Caps switch, after its sound
       b(0x211a898,0x211a9e4))
AGAIN=W(0xE1A00004,          # a89c mov r0,r4            after every switch: the sign of the key under the frame
        0xE5941044,          # a8a0 ldr r1,[r4,#0x44]
        0xE5942048,          # a8a4 ldr r2,[r4,#0x48]
        bl(0x211a8a8,0x211a580),
        0xE1C404BC,          # a8ac strh r0,[r4,#0x4c]
        b(0x211a8b0,0x211a9e4))
# The B button (211ae80) puts the delete sign at +0x4c for the call and its old sign back afterwards. After a switch that old
# sign is the other page's, so it only goes back when the delete sign is still there.
BBTN=W(0xE1DA04BC,           # a8b4 ldrh r0,[sl,#0x4c]
       0xE59F116C,           # a8b8 ldr r1,=0x4444       (word at 211aa2c)
       0xE1500001,           # a8bc cmp r0,r1
       0x01CA44BC,           # a8c0 strheq r4,[sl,#0x4c] (the word that stood at 211aea4)
       0xE8BD8FF8)           # a8c4 pop {r3-r8,sb,sl,fp,pc}
FIRST=MARKS+[(0x211a8b4,BBTN),(0x211aea4,W(b(0x211aea4,0x211a8b4))),(0x211a878,AUTO),(0x211a89c,AGAIN),(0x211a9e0,W(b(0x211a9e0,0x211a878))),(0x211a744,W(b(0x211a744,0x211a89c))),(0x211a770,W(b(0x211a770,0x211a89c)))]
PATCH=[(55,a,old(a,len(n)),n) for a,n in ((0x211a978,DEL),(0x211a9a4,APP),(0x211a9f4,CURSOR),(0x211b83c,LOOP),(A,SEL),(0x211b0b4,FIELD),(0x211b0a8,W(b(0x211b0a8,ONE))),(0x211b0ac,W(b(0x211b0ac,TWO))),
    (0x211a65c,W(bl(0x211a65c,STRL))),(0x211a9e8,W(bl(0x211a9e8,STRL))),*SLANT,*WIDE,*FIRST)]
if __name__=='__main__':
    import capstone
    md=capstone.Cs(capstone.CS_ARCH_ARM,0)
    for _,a,o,n in PATCH:
        for i in md.disasm(n[:48] if a==A else n,a): print(hex(i.address),i.mnemonic,i.op_str)
        print()
