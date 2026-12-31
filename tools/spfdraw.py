# shared helpers to re-letter sprite pieces: read a piece as a picture of palette numbers, draw text, write it back
import sys
import nds,struct,numpy as np; from ssd import lz10; from sfp import rd; from nftr import Font; from pacdraw import pac; from PIL import Image
from donor import put
rom=nds.load('en'); F12,F8=[Font(rom.get('data_iz/font/%s.NFTR'%n)) for n in ('FONT12','FONT8')]
def path(f): return [k for k in rom.byname if k.endswith('/'+f+'.SPF_')][0]
def spf(f): return lz10(rom.get(path(f)))
def piece(f,p):
    b=spf(f); return next(b[o:o+s] for n,o,s,_ in rd(b) if n==p+'.PAC')
def read(x,w):
    # w = width in 8-pixel cells; returns (array of palette numbers, palette rgb)
    m,t,rgb,_=pac(x); a=np.zeros((-(-len(m)//w)*8,w*8),np.uint8)
    for i,v in enumerate(m):
        q=t[v&1023]; q=q[:,::-1] if v&1024 else q; q=q[::-1] if v&2048 else q; a[i//w*8:i//w*8+8,i%w*8:i%w*8+8]=q
    return a,rgb
def write(x,a,room=None):
    # packs the picture back into piece x; never uses more tiles than the original (room = other limit, say why in the caller)
    h=list(struct.unpack_from('<8I',x)); m0,t0,_,_=pac(x); T={}; ts=[]; m=[]
    if (t0[0]==0).all(): T[bytes(64)]=0; ts.append(np.zeros((8,8),np.uint8))
    for y in range(0,a.shape[0],8):
        for c in range(0,a.shape[1],8):
            q=a[y:y+8,c:c+8]; f=None
            for fl,v in ((0,q),(1024,q[:,::-1]),(2048,q[::-1]),(3072,q[::-1,::-1])):
                if v.tobytes() in T: f=T[v.tobytes()]|fl; break
            if f is None: f=T[q.tobytes()]=len(ts); ts.append(q)
            m.append(f)
    m=m[:len(m0)]; n=len(ts); lim=room or len(t0); assert n<=lim,('tiles',n,'limit',lim)
    # no padding: the game expects tile count == highest tile in the map + 1 (true for all 701 Japanese pieces)
    flat=np.array(ts,np.uint8).reshape(-1)
    px=(flat[::2]|flat[1::2]<<4).tobytes() if h[2]<=32 else flat.tobytes()
    base=int(m0[0])&0xf000; o=bytearray(x[:h[5]]); o[h[3]:h[3]+2*len(m)]=np.array([v|base for v in m],'<u2').tobytes()
    h[6]=len(px); h[7]=h[5]+len(px)-32; o[:32]=struct.pack('<8I',*h); return bytes(o)+px,n   # last header field = piece size without the 32-byte header
def line(F,s,tr=0,space=None):
    # the text as 0/1 rows, cut to its ink left and right; tr = extra pixels between letters
    x=4; o=np.zeros((F.ch,300),int)
    for c in s:
        if c==' ' and space is not None: x+=space; continue
        k=ord(c) if c!='→' else 0x81a8 if F.idx(0x81a8) is not None else 0x2192
        g,l,a=F.glyph(k); y=o[:,x+l:x+l+g.shape[1]]; np.maximum(y,g>0,out=y); x+=a+tr
    c=np.where(o.any(0))[0]; return o[:,c[0]:c[-1]+1]
def draw(a,g,x,y,col,shadow=(),outline=None):
    # g on picture a with its corner at x,y; shadow = list of (dx,dy,colour) drawn first; outline = colour all round
    ys,xs=np.where(g>0)
    if outline is not None: shadow=[(i,j,outline) for i in (-1,0,1) for j in (-1,0,1) if i or j]+list(shadow)
    for dx,dy,c in shadow: a[y+ys+dy,x+xs+dx]=c
    a[y+ys,x+xs]=col
def show(items,out,scale=2):
    # items: list of (label, array, rgb); saves one sheet, magenta where transparent
    ims=[]
    for n,a,rgb in items: c=rgb[a%len(rgb)].copy(); c[a==0]=(200,0,200); ims.append(Image.fromarray(c))
    W=max(i.width for i in ims)*scale; S=Image.new('RGB',(W,sum(i.height*scale+6 for i in ims)),(0,0,0)); y=0
    for i in ims: S.paste(i.resize((i.width*scale,i.height*scale),0),(0,y)); y+=i.height*scale+6
    S.save(out)
