# Teamshare profile keyboard (overlay 38, top screen overlay 103): letters and numbers in place of the two kana pages.
# Same layouts as the name keyboard (keyart.py): page 0 capitals, page 1 small letters, Caps between them.
# This file is the code only: PATCH, in the same form as kbpatch.PATCH. The key pictures and layouts are data.
#
# Text is stored in one-byte letters. The box is 3 rows. WRAP puts a line feed (0x0a, which the game's own drawing
# understands) between rows, at a space if it can. The edited text itself (object+0xf8) holds no line feeds: they are
# added when it goes to the top screen (SEND) and when it is saved, and taken out again when the saved text is loaded.
import struct,sys
from nds import load
W=lambda *w: struct.pack('<%dI'%len(w),*w)
# --- code. 211a660..211a858 held the two kana mark keys (4242, 4343); both branches to it (211a5a0, 211a5e8) now skip.
# wrap(r0 to, r1 from): copies the text and puts 0x0a between rows. Returns the rows needed with breaks at spaces.
# If that is more than 3 the text is laid out again with breaks anywhere: an old kana text always fits that way.
WRAP=W(
        0xE92D4FF8, # 660 push {r3,r4,r5,r6,r7,r8,sb,sl,fp,lr}
        0xE1A09000, # 664 mov sb,r0   where to
        0xE1A0A001, # 668 mov sl,r1   where from
        0xE3A0B000, # 66c mov fp,0   0: break after spaces, else: rows found, break anywhere
        0xE1A04009, # 670 mov r4,sb
        0xE1A0500A, # 674 mov r5,sl
        0xE3A06000, # 678 mov r6,0   pen
        0xE3A07000, # 67c mov r7,0   just after the last space in this row, 0 = none
        0xE3A08001, # 680 mov r8,1   rows
        0xE5D50000, # 684 ldrb r0,[r5]
        0xE3500000, # 688 cmp r0,0
        0x0A000022, # 68c beq 0x211a71c
        0xE59F00A8, # 690 ldr r0,[pc,0xa8]
        0xE1A01005, # 694 mov r1,r5
        0xE5900000, # 698 ldr r0,[r0]
        0xEBFCA11A, # 69c bl 0x2042b0c   width of this letter
        0xE5D51000, # 6a0 ldrb r1,[r5]
        0xE0866000, # 6a4 add r6,r6,r0
        0xE3510020, # 6a8 cmp r1,0x20
        0x13A020D7, # 6ac movne r2,0xd7   letters end inside the box, with room for the frame
        0x03A020DC, # 6b0 moveq r2,0xdc   a space may hang over a little
        0xE1560002, # 6b4 cmp r6,r2
        0xDA000008, # 6b8 ble 0x211a6e0
        0xE3570000, # 6bc cmp r7,0
        0x11A04007, # 6c0 movne r4,r7   back to just after the space
        0x159D5000, # 6c4 ldrne r5,[sp]
        0xE3A0000A, # 6c8 mov r0,0xa
        0xE4C40001, # 6cc strb r0,[r4],1   new row
        0xE3A06000, # 6d0 mov r6,0
        0xE3A07000, # 6d4 mov r7,0
        0xE2888001, # 6d8 add r8,r8,1
        0xEAFFFFE8, # 6dc b 0x211a684
        0xE2866001, # 6e0 add r6,r6,1   one empty pixel between letters
        0xE4C41001, # 6e4 strb r1,[r4],1
        0xE2855001, # 6e8 add r5,r5,1
        0xE3510080, # 6ec cmp r1,0x80
        0x3A000004, # 6f0 blo 0x211a708
        0xE4D50001, # 6f4 ldrb r0,[r5],1   second byte
        0xE3500000, # 6f8 cmp r0,0
        0x02444001, # 6fc subeq r4,r4,1   half a letter at the end: dropped
        0x0A000005, # 700 beq 0x211a71c
        0xE4C40001, # 704 strb r0,[r4],1
        0xE3510020, # 708 cmp r1,0x20
        0x035B0000, # 70c cmpeq fp,0
        0x01A07004, # 710 moveq r7,r4
        0x058D5000, # 714 streq r5,[sp]   its source position waits in the r3 slot
        0xEAFFFFD9, # 718 b 0x211a684
        0xE5C40000, # 71c strb r0,[r4]
        0xE35B0000, # 720 cmp fp,0
        0x11A0000B, # 724 movne r0,fp
        0x18BD8FF8, # 728 popne {r3,r4,r5,r6,r7,r8,sb,sl,fp,pc}   rows of the word layout, more than 3
        0xE3580003, # 72c cmp r8,3
        0xD1A00008, # 730 movle r0,r8
        0xD8BD8FF8, # 734 pople {r3,r4,r5,r6,r7,r8,sb,sl,fp,pc}
        0xE1A0B008, # 738 mov fp,r8   once more, breaking anywhere
        0xEAFFFFCB, # 73c b 0x211a670
        0x02099F50, # 740 .word
        )
# send(r0 screen list, r1 message, r2 routine): the call at 211b0a8, with the wrapped text on the stack. The top screen
# copies the text before the call returns.
SEND=W(
        0xE92D4007, # 744 push {r0,r1,r2,lr}
        0xE24DD080, # 748 sub sp,sp,0x80
        0xE5911008, # 74c ldr r1,[r1,8]   the text
        0xE1A0000D, # 750 mov r0,sp
        0xEBFFFFC1, # 754 bl 0x211a660
        0xE28D3080, # 758 add r3,sp,0x80
        0xE8930007, # 75c ldm r3,{r0,r1,r2}   r0 r1 r2 as they came
        0xE581D008, # 760 str sp,[r1,8]
        0xE12FFF32, # 764 blx r2   the call that stood at 211b0a8
        0xE28DD08C, # 768 add sp,sp,0x8c
        0xE49DF004, # 76c pop {pc}
        )
# rest of delete: walks from the start, a byte >= 0x80 begins a two-byte letter
ERASE=W(
        0xE5943178, # 770 ldr r3,[r4,0x178]
        0xE28410F8, # 774 add r1,r4,0xf8
        0xE3A00000, # 778 mov r0,0
        0xE1A02000, # 77c mov r2,r0   start of this letter
        0xE191C0D0, # 780 ldrsb ip,[r1,r0]
        0xE2800001, # 784 add r0,r0,1
        0xE0400FCC, # 788 sub r0,r0,ip,asr 31
        0xE1500003, # 78c cmp r0,r3
        0xBAFFFFF9, # 790 blt 0x211a77c
        0xE5842178, # 794 str r2,[r4,0x178]
        0xE7C15002, # 798 strb r5,[r1,r2]
        0xE1A00004, # 79c mov r0,r4
        0xEB000208, # 7a0 bl 0x211afc8
        0xEA00001B, # 7a4 b 0x211a818   AUTO
        )
DEL=W(
        0xE5943178, # 85c ldr r3,[r4,0x178]
        0xE3530000, # 860 cmp r3,0
        0xDA000024, # 864 ble 0x211a8fc
        0xE59F00D8, # 868 ldr r0,[pc,0xd8]
        0xE3A01004, # 86c mov r1,4
        0xEBFC49BD, # 870 bl 0x202cf6c
        0xEAFFFFBD, # 874 b 0x211a770
        )
# append: refused with the game's own "full" sound (211a580) when the text would need a fourth row
APP=W(
        0xE5942178, # 894 ldr r2,[r4,0x178]
        0xE352006C, # 898 cmp r2,0x6c   108, as before
        0xAAFFFF37, # 89c bge 0x211a580
        0xE1D435B4, # 8a0 ldrh r3,[r4,0x54]
        0xE0841002, # 8a4 add r1,r4,r2
        0xE5E130F8, # 8a8 strb r3,[r1,0xf8]!   low byte only
        0xE5C15001, # 8ac strb r5,[r1,1]
        0xE24DD080, # 8b0 sub sp,sp,0x80
        0xE1A0000D, # 8b4 mov r0,sp
        0xE28410F8, # 8b8 add r1,r4,0xf8
        0xEBFFFF67, # 8bc bl 0x211a660
        0xE28DD080, # 8c0 add sp,sp,0x80
        0xE5942178, # 8c4 ldr r2,[r4,0x178]
        0xE3500003, # 8c8 cmp r0,3
        0xC0841002, # 8cc addgt r1,r4,r2
        0xC5C150F8, # 8d0 strbgt r5,[r1,0xf8]   take it back
        0xCAFFFF29, # 8d4 bgt 0x211a580
        0xE2822001, # 8d8 add r2,r2,1
        0xE5842178, # 8dc str r2,[r4,0x178]
        0xE59F0060, # 8e0 ldr r0,[pc,0x60]
        0xE3A01001, # 8e4 mov r1,1
        0xEBFC499F, # 8e8 bl 0x202cf6c
        0xE1A00004, # 8ec mov r0,r4
        0xEB0001B4, # 8f0 bl 0x211afc8
        0xEAFFFFC7, # 8f4 b 0x211a818   AUTO
        )
# the frame round the selected key is as wide as the key: see GEOM, STORE, MOVE and OPEN in kbpatch.py. No kana pages here.
GEOM=W( # 19 words
        0xE1D035B4, # 7a8 ldrh r3,[r0,#0x54]
        0xE5901050, # 7ac ldr r1,[r0,#0x50]
        0xE590004C, # 7b0 ldr r0,[r0,#0x4c]
        0xE1A01081, # 7b4 lsl r1,r1,#1
        0xE2811007, # 7b8 add r1,r1,#7
        0xE2800002, # 7bc add r0,r0,#2
        0xE3A02004, # 7c0 mov r2,#4
        0xE2433C21, # 7c4 sub r3,r3,#0x2100
        0xE3530020, # 7c8 cmp r3,#0x20
        0x03A0200E, # 7cc moveq r2,#14
        0xE2433A02, # 7d0 sub r3,r3,#0x2000
        0xE3530041, # 7d4 cmp r3,#0x41
        0x03A02007, # 7d8 moveq r2,#7
        0xE3530FD1, # 7dc cmp r3,#0x344
        0x03A02005, # 7e0 moveq r2,#5
        0xE0823102, # 7e4 add r3,r2,r2,lsl #2
        0xE1A03183, # 7e8 lsl r3,r3,#3
        0xE24330A0, # 7ec sub r3,r3,#160
        0xE12FFF1E, # 7f0 bx lr
        )
STORE=W( # 9 words
        0xE597C1C8, # 7f4 ldr ip,[r7,#0x1c8]
        0xE083300C, # 7f8 add r3,r3,ip
        0xE59CC00C, # 7fc ldr ip,[ip,#0xc]
        0xE083300C, # 800 add r3,r3,ip
        0xE586305C, # 804 str r3,[r6,#0x5c]
        0xE286C030, # 808 add ip,r6,#0x30
        0xE88C0007, # 80c stm ip,{r0,r1,r2}
        0xE3A04001, # 810 mov r4,#1
        0xE12FFF1E, # 814 bx lr
        )
MOVE=W( # 10 words
        0xE1A00007, # 58c mov r0,r7
        0xEBFFF884, # 590 bl GEOM38
        0xE59F60C0, # 594 ldr r6,LIT(0x211c65c)
        0xE3A04030, # 598 mov r4,#0x30
        0xE1D6C2B4, # 59c ldrh ip,[r6,#0x24]
        0xE35C0C09, # 5a0 cmp ip,#0x900
        0x0BFFF892, # 5a4 bleq STORE38
        0xE286603C, # 5a8 add r6,r6,#0x3c
        0xE2544001, # 5ac subs r4,r4,#1
        0x1AFFFFF9, # 5b0 bne again
        )
OPEN=W( # 13 words
        0xE1A0000A, # bc4 mov r0,sl
        0xEBFFF6F6, # bc8 bl GEOM38
        0xE1CD01B4, # bcc strh r0,[sp,#0x14]
        0xE1CD11B6, # bd0 strh r1,[sp,#0x16]
        0xE1CD21B8, # bd4 strh r2,[sp,#0x18]
        0xE59B000C, # bd8 ldr r0,[fp,#0xc]
        0xE08B0000, # bdc add r0,fp,r0
        0xE0800003, # be0 add r0,r0,r3
        0xE58D0028, # be4 str r0,[sp,#0x28]
        0xE3A01000, # be8 mov r1,#0
        0xE3A02004, # bec mov r2,#4
        0xE1A00000, # bf0 mov r0,r0
        0xE1A00000, # bf4 mov r0,r0
        )
# Capital first, small after, as AUTO and AGAIN in kbpatch.py: length + page = 1 runs the game's own Caps switch
AUTO=W(
        0xE5940178, # 818 ldr r0,[r4,#0x178]   length
        0xE5941058, # 81c ldr r1,[r4,#0x58]    page: 0 capitals, 1 small
        0xE0800001, # 820 add r0,r0,r1
        0xE3500001, # 824 cmp r0,#1
        0x0AFFFF73, # 828 beq 0x211a5fc        the switch, after its sound
        0xEA000032, # 82c b 0x211a8fc
        0xE1A00004, # 830 mov r0,r4            after every switch: the sign of the key under the frame
        0xE594104C, # 834 ldr r1,[r4,#0x4c]
        0xE5942050, # 838 ldr r2,[r4,#0x50]
        0xEBFFFF0F, # 83c bl 0x211a480
        0xE1C405B4, # 840 strh r0,[r4,#0x54]
        0xEA00002C, # 844 b 0x211a8fc
        0xE1DA05B4, # 848 ldrh r0,[sl,#0x54]   end of the B button, see BBTN in kbpatch.py
        0xE59F1618, # 84c ldr r1,=0x4444       (word at 211ae6c)
        0xE1500001, # 850 cmp r0,r1
        0x01CA45B4, # 854 strheq r4,[sl,#0x54]
        0xE8BD8FF8, # 858 pop {r3-r8,sb,sl,fp,pc}
        )
OV38=[(0x211a660,WRAP),(0x211a744,SEND),(0x211a770,ERASE),(0x211a85c,DEL),(0x211a894,APP),
    (0x211a5a0,W(0xAA0000D5)), # bge 0x211a8fc: mark key 4242 does nothing
    (0x211a5e8,W(0x0A0000C3)), # beq 0x211a8fc: mark key 4343 does nothing
    (0x211b0a8,W(0xEBFFFDA5)), # bl 0x211a744: send
    (0x211c094,W(0xEBFFF971)), # bl 0x211a660: save
    (0x211a204,W(0xE350006C)), # cmp r0,0x6c: load at most 108 bytes
    (0x211a250,W(0xE350000A)), # cmp r0,0xa: load: line feeds are dropped, a space stays one byte
    (0x211a258,W(0xE1A00000)), # mov r0,r0: these two wrote the two-byte space
    (0x211a25c,W(0xE1A00000)), # mov r0,r0
    (0x211a9e8,W(0xE2861001)), # add r1,r6,1: down looks under the right half of the key, as in kbpatch SLANT
    (0x211aa18,W(0xE2861001)), # add r1,r6,1
    (0x211a7a8,GEOM),(0x211a7f4,STORE),(0x211a818,AUTO),(0x211a630,W(0xEA00007E)),(0x211a65c,W(0xEA000073)),(0x211acdc,W(0xEAFFFED9)),   # b 0x211a830 after a switch
    (0x211c58c,MOVE),(0x211cbc4,OPEN),
    (0x211af58,W(0xE2411008)), # sub r1,r1,8: touch, the key rows sit 8 pixels lower
    (0x211cf08,W(0xE3A01004)), # mov r1,4: opens on the Q
    (0x211cf10,W(0xE3A02001)), # mov r2,1
    ]
# top screen: room for 108 letters and 2 line feeds, and one drawing of the whole text instead of three 36-byte rows
OV103=[
    (0x2124d60,W(0xE3A02070)), # mov r2,0x70: copy of the message
    (0x212514c,W(0xE3A02070)), # mov r2,0x70: copy to draw
    (0x2125174,W(0xE28D8070)), # add r8,sp,0x70: draw that copy
    (0x2125194,W(0xE1A00000)), # mov r0,r0: no 36-byte row (r0 is r8 here)
    (0x212520c,W(0xEA000002)), # b 0x212521c: one round
    ]
_r=load('en')
def _patch(n,L):
    t=struct.unpack_from('<I',_r.m,0x50)[0]; e=struct.unpack_from('<8I',_r.m,t+32*n); ov=_r.get(e[6]); return [(n,a,ov[a-e[1]:a-e[1]+len(b)],b) for a,b in L]
PATCH=_patch(38,OV38)+_patch(103,OV103)
_s=sorted((o,a,a+len(b)) for o,a,_,b in PATCH); assert all(x[0]!=y[0] or x[2]<=y[1] for x,y in zip(_s,_s[1:]))
if __name__=='__main__':
    print(len(PATCH),'patches,',sum(len(p[3]) for p in PATCH),'bytes')
