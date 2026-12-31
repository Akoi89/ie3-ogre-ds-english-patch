# Key layouts (the FCODE files) of the two letter pages, and the maps of the frame round the selected key. The key
# pictures were drawn from game art and that step is not included here.
import struct
TOG,DEL,SPC='\x01','\x02',' '
# One keyboard like a computer's: number row, three letter rows that step half a key each, Caps and a space bar.
# Two pages, Caps goes from one to the other: page 0 (opens) has the capitals and a lit Caps key, page 1 the small letters.
# A key is (row, first cell, cells, sign). Row 5 stays empty: the picture shows the five rows 8 pixels lower, so the block
# sits in the middle (kbpatch TOUCH and GEOM, profkb the same). No two keys side by side may have the same sign.
def keys(rows):
    K=[(y,c+2*i,2,k) for y,c,s in rows for i,k in enumerate(s)]
    return K+[(0,23,3,DEL),(2,0,5,TOG),(4,8,12,SPC)]
UP =keys([(0,3,'1234567890'),(1,4,'QWERTYUIOP+'),(2,5,'ASDFGHJKL:'),(3,6,'ZXCVBNM()'),(4,6,'*'),(4,20,'=;')])
LOW=keys([(0,3,'1234567890'),(1,4,'qwertyuiop-'),(2,5,"asdfghjkl'"),(3,6,'zxcvbnm,.'),(4,6,'&'),(4,20,'!?')])
def grid(K):
    g=[[None]*26 for _ in range(6)]
    for y,x,n,k in K:
        assert g[y][x:x+n]==[None]*n and (not x or g[y][x-1]!=k) and (x+n>25 or g[y][x+n]!=k),(y,x,k); g[y][x:x+n]=[k]*n
    return g
def fcode(g):
    o=b''
    for r in g:
        for k in r: o+=b'  ' if k is None else b'AA' if k==TOG else b'DD' if k==DEL else k.encode()+b'!'
    return o+b'\r\n'
# The frame round the selected key. Nintendo's picture (NEDN_C00, SRD_C60) is a map of 4 by 4 tiles, the four corners in the
# middle. The wide keys get wider maps of the same tiles, one after the other: width w starts at entry 20*(w-4).
def frames(src):
    h=list(struct.unpack_from('<8I',src)); assert h==[3,32,32,64,32,96,64,128] and struct.unpack_from('<16H',src,64)==(0,)*5+(1,0x401,0,0,0x801,0xc01)+(0,)*5
    m=[0]*256
    for w in (4,5,7,14):
        o=20*(w-4)+w; m[o+1],m[o+w-2],m[o+w+1],m[o+2*w-2]=1,0x401,0x801,0xc01
    n=2*len(m)-h[4]; h[4]+=n; h[5]+=n; h[7]+=n
    return struct.pack('<8I',*h)+src[32:64]+struct.pack('<256H',*m)+src[96:]
PAGES={'NEDN_BG02.PAC':(UP,1),'NEDN_BG03.PAC':(LOW,0),'NEDN_BG06.PAC':(LOW,0)}   # BG06 (team name) is not shown any more
codes=lambda p: fcode(grid(p[0]))
