import struct
def rd(x):
    # SFP: header, 16-byte entries (name offset, size, sector, 0) from 0x20, data at [0x10]+sector*32
    base=struct.unpack_from('<I',x,0x10)[0]; end=struct.unpack_from('<I',x,0x20)[0]; o=[]
    for p in range(0x20,end,16):
        n,s,k,_=struct.unpack_from('<4I',x,p)
        if not s: continue
        o.append((x[n:x.index(b'\0',n)].decode(),base+k*32,s,p))
    return o
