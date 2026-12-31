import struct,numpy as np
class Font:
    def __init__(s,b):
        s.b=b; p=0x10; s.cm=[]; 
        while p<len(b)-8:
            g=b[p:p+4]; z=struct.unpack_from('<I',b,p+4)[0]
            if g==b'PLGC': s.cw,s.ch,s.sz,s.bl,s.mw,s.bpp,s.rot=struct.unpack_from('<BBHBBBB',b,p+8); s.g=p+16
            elif g==b'HDWC': s.w0,s.w1=struct.unpack_from('<HH',b,p+8); s.w=p+16
            elif g==b'PAMC':
                a,c,t,_,n=struct.unpack_from('<HHHHI',b,p+8); s.cm.append((a,c,t,p+20))
            if z==0: break
            p+=(z+3)&~3
    def idx(s,c):
        for a,e,t,q in s.cm:
            if t==2:
                n=struct.unpack_from('<H',s.b,q)[0]
                for i in range(n):
                    k,v=struct.unpack_from('<HH',s.b,q+2+4*i)
                    if k==c: return v
            elif a<=c<=e:
                v=struct.unpack_from('<H',s.b,q)[0]+c-a if t==0 else struct.unpack_from('<H',s.b,q+2*(c-a))[0]
                if v!=0xffff: return v
    def glyph(s,c):
        i=s.idx(c); 
        if i is None: raise KeyError(hex(c))
        bits=np.unpackbits(np.frombuffer(s.b,np.uint8,s.sz,s.g+i*s.sz))[:s.cw*s.ch*s.bpp].reshape(-1,s.bpp); v=bits.dot(1<<np.arange(s.bpp)[::-1]).reshape(s.ch,s.cw)
        l,w,a=struct.unpack_from('<bBB',s.b,s.w+3*(i-s.w0)); return v[:,:w],l,a
    def text(s,t):
        x=2; W=sum(s.glyph(ord(c))[2] for c in t)+8; o=np.zeros((s.ch,W),int)
        for c in t:
            g,l,a=s.glyph(ord(c)); y=o[:,x+l:x+l+g.shape[1]]; np.maximum(y,g[:,:y.shape[1]],out=y); x+=a
        c=np.where(o.any(0))[0]; return o[:,c[0]:c[-1]+1]
