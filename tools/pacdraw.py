import struct, numpy as np
from PIL import Image
def pac(b):
    c,pl,pz,mp,mz,tl,tz,mt=struct.unpack_from('<8I',b)
    p=np.frombuffer(b,'<u2',pz//2,pl); rgb=(np.stack([p&31,p>>5&31,p>>10&31],1)<<3).astype(np.uint8)
    m=np.frombuffer(b,'<u2',mz//2,mp); t=np.frombuffer(b,np.uint8,tz,tl)
    if pz<=32: t=np.stack([t&15,t>>4],1).ravel()
    return m,t.reshape(-1,8,8),rgb,b[mt:mt+32]
def img(b,w):
    m,t,rgb,meta=pac(b); h=-(-len(m)//w); im=np.zeros((h*8,w*8,4),np.uint8)
    t=t.astype(int)
    for i,v in enumerate(m):
        k=v&1023
        if k>=len(t): continue
        x=t[k]
        if v&1024:x=x[:,::-1]
        if v&2048:x=x[::-1]
        y0,x0=i//w*8,i%w*8; im[y0:y0+8,x0:x0+8,:3]=rgb[x%len(rgb)]; im[y0:y0+8,x0:x0+8,3]=np.where(x>0,255,0)
    return Image.fromarray(im)
