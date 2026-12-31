def comp(d):
    # LZ10, greedy with hash chains; no distance-1 matches (safe for VRAM unpacking)
    n=len(d); o=bytearray([0x10,n&255,n>>8&255,n>>16]); H={}; p=0
    def add(i):
        if i+3<=n: H.setdefault(d[i:i+3],[]).append(i)
    while p<n:
        fp=len(o); o.append(0); f=0
        for b in range(8):
            if p>=n: break
            bl=0
            for q in reversed(H.get(d[p:p+3],())[-64:]):
                if p-q>4096: break
                if p-q<2: continue
                l=3
                while l<18 and p+l<n and d[q+l]==d[p+l]: l+=1
                if l>bl: bl,bq=l,q
                if l==18: break
            if bl>=3:
                x=(bl-3)<<12|(p-bq-1); o+=bytes([x>>8,x&255]); f|=0x80>>b
                for i in range(p,p+bl): add(i)
                p+=bl
            else: o.append(d[p]); add(p); p+=1
        o[fp]=f
    while len(o)%4: o.append(0)
    return bytes(o)
