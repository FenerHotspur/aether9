import cv2,numpy as np,rasterio
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
K='/home/claude/kaynak_cografya/';G=np.nan_to_num(np.load('/tmp/dem.npy'));N=2017
def pafta(f):
    with rasterio.open(K+f) as d:
        o=np.zeros((3,N,N),'uint8')
        for i in range(3): reproject(rasterio.band(d,i+1),o[i],dst_transform=from_origin(537950,3142700,1,1),dst_crs='EPSG:26917',resampling=Resampling.bilinear)
    return np.moveaxis(o,0,2)
a=pafta('FL_Cape_Canaveral_345395_1976_24000_geo.tif');b=pafta('FL_Cape_Canaveral_345394_1951_24000_geo.tif');np.save('/tmp/gt/p76.npy',a);np.save('/tmp/gt/p51.npy',b)
m=cv2.medianBlur(a,9).astype('f');m=cv2.GaussianBlur(m,(0,0),3);r,g,bl=m[...,0],m[...,1],m[...,2]
# koyu yeşil = orman / sık çalılık;  açık sarı-yeşil = açıklık;  beyaz = kum, yapı;  mavi = su
or_=((g<118)&(g>r*.98)&(g>bl*1.12)).astype('f');or_=cv2.GaussianBlur(or_,(0,0),2)
ku=((r>205)&(g>205)&(bl>150)).astype('f');su=((bl>r*1.15)&(bl>g*.98)).astype('f')
v=np.dstack([su*255,or_*255,ku*255]).astype('u1');cv2.imwrite('/tmp/gt/sinif.jpg',cv2.resize(v,(1000,1000),interpolation=cv2.INTER_AREA));np.save('/tmp/gt/orman.npy',or_);print(or_.mean(),ku.mean(),su.mean())
