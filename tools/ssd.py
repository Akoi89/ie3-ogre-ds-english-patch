from nds import *
import re
def lz10(d):
    if d[0]!=0x10: return bytes(d)
    n=d[1]|d[2]<<8|d[3]<<16; o=bytearray(); p=4
    while len(o)<n:
        f=d[p]; p+=1
        for b in range(8):
            if len(o)>=n: break
            if f&(0x80>>b):
                x=d[p]<<8|d[p+1]; p+=2; l=(x>>12)+3; q=(x&0xfff)+1
                if q>len(o): raise ValueError('bad backref')
                for _ in range(l): o.append(o[-q])
            else: o.append(d[p]); p+=1
    return bytes(o)
def pack(r,base):
    h=r.get(base+'.pkh'); b=r.get(base+'.pkb'); out={}
    st=struct.unpack_from('<I',h,0x10)[0]
    for p in range(0x30,len(h)-11,12):
        i,o,s=struct.unpack_from('<III',h,p)
        if i==0 and s==0: continue
        out[i]=(o,s,b[o:o+s])
    return out
