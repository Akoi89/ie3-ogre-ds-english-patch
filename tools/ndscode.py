from nds import *
import re,json
def blz(d):
    d=bytearray(d); inc=struct.unpack_from('<I',d,len(d)-4)[0]
    if inc==0: return bytes(d)
    w=struct.unpack_from('<I',d,len(d)-8)[0]; hl=w>>24; cl=w&0xffffff
    end=len(d); out=bytearray(end+inc); out[:end]=d; src=end-hl; dst=end+inc; stop=end-cl
    while src>stop:
        src-=1; f=out[src]
        for b in range(8):
            if src<=stop: break
            if f&(0x80>>b):
                src-=2; x=out[src]|out[src+1]<<8; l=(x>>12)+3; o=(x&0xfff)+3
                for _ in range(l): dst-=1; out[dst]=out[dst+o]
            else: src-=1; dst-=1; out[dst]=out[src]
    return bytes(out)
def code(r):
    m=r.m; o,_,ram,sz=struct.unpack_from('<IIII',m,0x20); a=m[o:o+sz]; C={}
    # module params: find compressed end
    p=a.find(bytes.fromhex('2106c0de')); ce=struct.unpack_from('<I',a,p-8)[0] if p>0 else 0
    if ce: n=ce-ram; h=a[:0x4000]; a=a[:0x4000]+blz(a[0x4000:n])
    C['arm9']=a
    oo,os_=struct.unpack_from('<II',m,0x50)
    for i in range(os_//32):
        q=struct.unpack_from('<IIIIIIII',m,oo+32*i); s,t=r.ents[q[6]]; d=m[s:t]
        if q[7]>>24&1:
            d=blz(d[:q[7]&0xffffff])
        C['ov%d'%q[0]]=d
    return C
