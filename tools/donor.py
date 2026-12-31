# pieces the 2025 patch translated in one sprite file and left Japanese in its twin in another file: copy them over
import sys; import nds,struct,hashlib,numpy as np
from ssd import lz10; from sfp import rd; from pacdraw import pac
SKIP=('STSIni_','TaikenIni')
r,j=nds.load('en'),nds.load('jp')
def load(rom): return {k:lz10(rom.get(k)) for k in rom.byname if k.endswith('.SPF_') and 'MGMap' not in k}
def pc(b): return {n:b[o:o+s] for n,o,s,p in rd(b) if n.endswith('PAC')}
def pix(x):
    # drawn content, so that pieces with another tile order still match
    m,t,rgb,meta=pac(x); a=np.array([ (t[v&1023][::-1] if v&2048 else t[v&1023])[:, ::-1 if v&1024 else 1] for v in m if (v&1023)<len(t)]); return hashlib.md5(a.tobytes()+rgb.tobytes()+str(len(m)).encode()).digest()
def put(b,new):
    # writes the pieces in `new` into sprite file b; all pieces laid out again in their order, 32-byte steps
    base=struct.unpack_from('<I',b,0x10)[0]; E=sorted(rd(b),key=lambda e:e[1]); o=bytearray(b[:E[0][1]])
    for n,a,s,p in E:
        d=new.get(n,b[a:a+s]); assert (len(o)-base)%32==0; struct.pack_into('<II',o,p+4,len(d),(len(o)-base)//32); o+=d
        if n!=E[-1][0]: o+=bytes(-(len(o)-base)%32)
    tail=E[-1][1]+E[-1][2]; return bytes(o)+b[tail:]
def find():
    E,J=load(r),load(j); D={}
    for k in E:
        e,q=pc(E[k]),pc(J[k])
        for n in q:
            if n in e and e[n]!=q[n]: D.setdefault(pix(q[n]),[]).append((k,n,e[n]))
    out={}
    for k in E:
        if any(s in k for s in SKIP): continue
        e,q=pc(E[k]),pc(J[k])
        for n in q:
            if n in e and e[n]==q[n] and pix(q[n]) in D: out.setdefault(k,{})[n]=D[pix(q[n])]
    return E,out
if __name__=='__main__':
    E,out=find(); s=0
    for k,v in out.items():
        print(k.split('/')[-1],{n:(d[0][0].split('/')[-1][:-5]+'/'+d[0][1],len(pc(E[k])[n]),len(d[0][2]),len({hashlib.md5(x[2]).digest() for x in d})) for n,d in v.items()}); s+=len(v)
    print('pieces',s)
    # does the packer give back the same file when nothing changes?
    bad=[k for k in E if put(E[k],{})!=E[k]]; print('files the packer does not reproduce:',len(bad),bad[:5])
    if bad: b=E[bad[0]]; c=put(b,{}); print(len(b),len(c),next(i for i in range(min(len(b),len(c))) if b[i]!=c[i]), b[:32].hex())
