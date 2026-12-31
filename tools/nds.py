import struct,mmap,glob,hashlib,os
class NDS:
    def __init__(s,p):
        s.f=open(p,'rb'); s.m=mmap.mmap(s.f.fileno(),0,access=mmap.ACCESS_READ); m=s.m
        s.size=len(m)
        s.fnt,s.fntsz,s.fat,s.fatsz=struct.unpack_from('<IIII',m,0x40)
        s.ents=[struct.unpack_from('<II',m,s.fat+8*i) for i in range(s.fatsz//8)]
        s.names={}
        n=struct.unpack_from('<H',m,s.fnt+6)[0]
        def walk(d,pre):
            o,first,_=struct.unpack_from('<IHH',m,s.fnt+8*(d&0xfff)); p=s.fnt+o; i=first
            while m[p]:
                l=m[p]&0x7f; nm=m[p+1:p+1+l].decode('cp932','replace'); 
                if m[p]&0x80:
                    sub=struct.unpack_from('<H',m,p+1+l)[0]; p+=3+l; walk(sub,pre+nm+'/')
                else:
                    s.names[i]=pre+nm; i+=1; p+=1+l
        walk(0xf000,'')
        s.byname={v:k for k,v in s.names.items()}
    def get(s,n):
        a,b=s.ents[s.byname[n] if isinstance(n,str) else n]; return s.m[a:b]
# the folder above tools/: src/jp.nds, src/en.nds and build/test.nds are looked for there
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/'
def load(k): return NDS(B+'src/'+k+'.nds')
