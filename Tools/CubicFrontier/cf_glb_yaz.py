import numpy as np, json, struct, glob, os
IN="/mnt/user-data/outputs/cf_npz"; OUT="/mnt/user-data/outputs/cf_glb"; os.makedirs(OUT,exist_ok=True)
def lin(c): return np.where(c<=0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
for f in sorted(glob.glob(IN+"/*.npz")):
    name=os.path.basename(f)[:-4]; d=np.load(f); v=d["v"].astype(np.float32); c=d["c"].astype(np.float32)
    # Z-up (m) -> glTF Y-up: (x, y, z) -> (x, z, -y)
    p=np.stack([v[:,0],v[:,2],-v[:,1]],1).astype(np.float32)
    col=c.copy(); col[:,:3]=lin(col[:,:3])
    nq=len(v)//4; b=np.arange(nq,dtype=np.uint32)*4
    idx=np.stack([b,b+1,b+2,b,b+2,b+3],1).ravel().astype(np.uint32)
    # flat normals
    q=p.reshape(-1,4,3); n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)
    nrm=np.repeat(n,4,axis=0).astype(np.float32)
    blobs=[p.tobytes(),nrm.tobytes(),col.tobytes(),idx.tobytes()]
    offs=[];o=0
    for bl in blobs: offs.append(o); o+=len(bl)
    buf=b"".join(blobs)
    g={"asset":{"version":"2.0","generator":"Aether9 Cubic Frontier voxel gen"},
       "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"name":name,"mesh":0}],
       "materials":[{"name":"M_CF_Voxel","pbrMetallicRoughness":{"metallicFactor":0,"roughnessFactor":0.9}}],
       "meshes":[{"name":name,"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"COLOR_0":2},"indices":3,"material":0}]}],
       "buffers":[{"byteLength":len(buf)}],
       "bufferViews":[{"buffer":0,"byteOffset":offs[0],"byteLength":len(blobs[0]),"target":34962},
                      {"buffer":0,"byteOffset":offs[1],"byteLength":len(blobs[1]),"target":34962},
                      {"buffer":0,"byteOffset":offs[2],"byteLength":len(blobs[2]),"target":34962},
                      {"buffer":0,"byteOffset":offs[3],"byteLength":len(blobs[3]),"target":34963}],
       "accessors":[{"bufferView":0,"componentType":5126,"count":len(p),"type":"VEC3","min":p.min(0).tolist(),"max":p.max(0).tolist()},
                    {"bufferView":1,"componentType":5126,"count":len(p),"type":"VEC3"},
                    {"bufferView":2,"componentType":5126,"count":len(p),"type":"VEC4"},
                    {"bufferView":3,"componentType":5125,"count":len(idx),"type":"SCALAR"}]}
    js=json.dumps(g).encode(); js+=b" "*((4-len(js)%4)%4); buf+=b"\0"*((4-len(buf)%4)%4)
    out=struct.pack("<III",0x46546C67,2,12+8+len(js)+8+len(buf))+struct.pack("<II",len(js),0x4E4F534A)+js+struct.pack("<II",len(buf),0x004E4942)+buf
    open(f"{OUT}/{name}.glb","wb").write(out)
print(os.listdir(OUT))
