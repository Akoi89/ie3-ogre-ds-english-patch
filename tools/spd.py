# the .SPL/.SPD menu picture packs of the RPG half: list, unpack
import sys; import nds,struct
from ssd import lz10
def entries(r,k):
    l=r.get(k+'.SPL'); d=r.get(k+'.SPD'); p=0x20; first=struct.unpack_from('<I',l,0x20)[0]; o=[]
    while p<first:
        nm,sz,sec,_=struct.unpack_from('<4I',l,p); p+=16
        n=l[nm:l.index(b'\0',nm)].decode(); o.append((n,sz,sec,d[sec*32:sec*32+sz]))
    return o
def dec(c):
    "piece -> (index bitmap, palette RGB, boxes)"
    import numpy as np
    n,o,sz,po,ps,mo,ms,_=struct.unpack_from('<8I',c)
    cnt,wc,hc=(ms-8)//8,c[mo+2],c[mo+3] # byte 0 is the number of colours used
    w=8<<wc
    a=np.frombuffer(c,np.uint8,sz,o)
    fmt=c[mo+4]; h=sz*(2 if fmt==3 else 4)//w # 3 = 4 bits a pixel, 2 = 2 bits; the height code can be one step too big
    if fmt==3: a=np.stack([a&15,a>>4],1).reshape(-1)
    elif fmt==2: a=np.stack([a&3,a>>2&3,a>>4&3,a>>6],1).reshape(-1)
    assert a.size==w*h,(a.size,w,h,fmt)
    p=np.frombuffer(c,'<u2',ps//2,po).astype(int)
    pal=np.stack([(p>>s&31)*255//31 for s in (0,5,10)],1).astype(np.uint8)
    box=[struct.unpack_from('<4H',c,mo+8+8*i) for i in range(cnt)]
    return a.reshape(h,w),pal,box
