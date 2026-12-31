# Last build step for pictures: drop tiles no map entry uses from the end of every sprite piece and picture.
# In the Japanese game the tile count is always the highest tile in the map + 1. The game makes room by the map but copies
# every tile, so an unused tail overwrites the next piece (broken popups and Help screen).
import sys
import struct,numpy as np
from ssd import lz10; from sfp import rd; from lzc import comp; from donor import put
def spare(x):
    # bytes of unused tiles at the end of piece x
    if len(x)<32: return 0
    h=struct.unpack_from('<8I',x); T=32 if h[2]<=32 else 64
    if h[0]!=3 or not 0<h[4]<=len(x)-h[3] or not 0<h[6]<=len(x)-h[5] or h[6]%T: return 0
    return max(0,h[6]-T*(int((np.frombuffer(x,'<u2',h[4]//2,h[3])&1023).max())+1))
def cut(x):
    d=spare(x)
    if not d: return x
    h=list(struct.unpack_from('<8I',x)); e=h[5]+h[6]; h[6]-=d; h[7]-=d; return struct.pack('<8I',*h)+x[32:e-d]+x[e:]
# Also merges repeated tiles where the 2025 patch stored every cell as its own tile (Yes/No window of MPSPrd: 280 tiles, Japanese 33).
# Only for pieces that grew and whose Japanese version has no repeats: a picture with repeats may be one the game writes into.
import nds; _J=None
FL=((slice(None),slice(None)),(slice(None),slice(None,None,-1)),(slice(None,None,-1),slice(None)),(slice(None,None,-1),slice(None,None,-1)))
def cells(x):
    h=struct.unpack_from('<8I',x); T=32 if h[2]<=32 else 64
    if len(x)<32 or h[0]!=3 or not 0<h[4]<=len(x)-h[3] or not 0<h[6]<=len(x)-h[5] or h[6]%T: return None
    t=np.frombuffer(x,np.uint8,h[6],h[5]).reshape(-1,T); t=np.stack([t&15,t>>4],2) if T==32 else t
    return h,np.frombuffer(x,'<u2',h[4]//2,h[3]),t.reshape(-1,8,8)
def merge(x,flips):
    # same picture, each tile once (mirrored copies too if flips)
    h,m,t=cells(x); T={}; ts=[]; at={}
    for i in dict.fromkeys(int(v)&1023 for v in m):
        for f in range(4 if flips else 1):
            q=t[i][FL[f]].tobytes()
            if q in T: at[i]=(T[q],f); break
        else: T[t[i].tobytes()]=len(ts); at[i]=(len(ts),0); ts.append(t[i])
    mm=np.array([at[int(v)&1023][0]|(int(v)&0xfc00)^at[int(v)&1023][1]<<10 for v in m],'<u2'); q=np.array(ts,np.uint8).reshape(-1)
    px=(q[::2]|q[1::2]<<4).tobytes() if h[2]<=32 else q.tobytes(); e=h[5]+h[6]; H=list(h); H[6]=len(px); H[7]-=h[6]-len(px)
    o=bytearray(struct.pack('<8I',*H)+x[32:h[5]]+px+x[e:]); o[h[3]:h[3]+2*len(m)]=mm.tobytes(); o=bytes(o)
    _,m2,t2=cells(o); assert all((t[a&1023][FL[a>>10&3]]==t2[b&1023][FL[b>>10&3]]).all() and a>>12==b>>12 for a,b in zip(m.tolist(),m2.tolist())); return o
def slim(x,j):
    a,b=cells(x),cells(j) if len(j)>=32 else None
    if not a or not b or len(a[1])<1 or (a[1]&1023).max()>=len(a[2]) or len(a[2])<=len(b[2]) or len(merge(j,True))<len(j): return x
    y=merge(x,bool((b[1]&0xc00).any())); return y if len(y)<len(x) else x
def fit(k,n,x):
    global _J
    if _J is None: _J=nds.load('jp')
    if k not in _J.byname: return cut(x)
    if 'MMQuit' in k and 'PADN_B' in n: return cut(x)   # three buttons of one size in both versions; merged they would differ
    if (k,'') not in _C:
        b=lz10(_J.get(k)); _C[k,'']=b
        if k.endswith('.SPF_'): _C.update({(k,m):b[o:o+s] for m,o,s,_ in rd(b)})
    return slim(cut(x),_C[k,n]) if (k,n) in _C else cut(x)
_C={}
def files(get,names):
    # get(name) = the file as it will be built; returns {name: new packed file} for the files that change
    out={}
    for k in names:
        if 'MGMap' in k or not k.lower().endswith(('.spf_','.pac_')): continue
        b=lz10(get(k))
        if k.endswith('.SPF_'):
            P={n:b[o:o+s] for n,o,s,_ in rd(b) if n.endswith('PAC')}
            new={n:y for n,x in P.items() if len(x)>=32 for y in [fit(k,n,x)] if y!=x}
            if not new: continue
            v=put(b,new)
        else:
            v=fit(k,'',b)
            if v is b or v==b: continue
        c=comp(v); assert lz10(c)==v; out[k]=c
    return out
if __name__=='__main__':
    import nds; R=nds.NDS(sys.argv[1]); print('files with unused tiles:',[k.split('/')[-1] for k in files(R.get,R.byname)])
    import struct as S; P=[]
    for k in R.byname:
        if k.endswith('.pkh') and '/pic' in k and k[:-1]+'b' in R.byname:
            h,b=R.get(k),R.get(k[:-1]+'b')
            for p in range(0x30,len(h)-11,12):
                i,o,z=S.unpack_from('<III',h,p); d=b[o:o+z]
                if z>31 and o+z<=len(b):
                    try: d=lz10(d) if d[0]==16 else d
                    except Exception: continue
                    if spare(d): P.append((k.split('/')[-1],i,spare(d)//32))
    print('pack entries with unused tiles:',len(P),P[:5])
