# Player card (ov50): school and club names over two rows. The game kept 11 letters, dropped one and put the rest below; this breaks at the last space
# that leaves 12 letters or fewer on the first row. Both old copy blocks become one routine. r6 is 0, both buffers are cleared before.
import struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from kbpatch import load
A,E=0x211ca40,0x211cac4
SRC='''
 add sb,sp,#0x1c8
 add r5,sp,#0x148
 str sb,[sp,#0x38]
 mov r8,#12
loop: ldrb r0,[r4,r8]
 cmp r8,#12
 cmpeq r0,#0
 cmpne r0,#0x20
 beq copy
 subs r8,r8,#1
 bne loop
 mov r8,#12
 b copy
 nop
 cmp r5,#0
 ldrbne r1,[r7,#0xea]
 cmpne r1,#0
 beq #0x211cac4
 ldr r0,[r7,#0x364]
 add r4,r0,r1,lsl #5
 b #0x211ca40
copy: mov r0,sb
 mov r1,r4
 add r2,r8,#1         
 bl #0x2014cc8
 ldrb r0,[r4,r8]!
 cmp r0,#0x20
 addeq r4,r4,#1
 mov r0,r5
 mov r1,r4
 mov r2,#20
 bl #0x2014cc8
 str r5,[sp,#0x3c]
'''
code=bytes(Ks(KS_ARCH_ARM,KS_MODE_ARM).asm(SRC,A)[0]); assert len(code)==E-A,(len(code),E-A)
def old():
    r=load('en'); t=struct.unpack_from('<I',r.m,0x50)[0]; e=struct.unpack_from('<8I',r.m,t+32*50); return r.get(e[6])[A-e[1]:E-e[1]]
PATCH=[(50,A,old(),code)]
