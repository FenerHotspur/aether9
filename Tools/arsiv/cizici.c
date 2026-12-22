#include <math.h>
#include <string.h>
// v: n*9 float (x right,y up,z toward viewer) in pixels; depth larger = nearer
void rast(const float*v,int n,int W,int H,float*D,float*N){
 for(int i=0;i<W*H;i++){D[i]=-1e9f;}
 for(int t=0;t<n;t++){const float*a=v+t*9,*b=a+3,*c=a+6;
  float ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],wx=c[0]-a[0],wy=c[1]-a[1],wz=c[2]-a[2];
  float nx=uy*wz-uz*wy,ny=uz*wx-ux*wz,nz=ux*wy-uy*wx,l=sqrtf(nx*nx+ny*ny+nz*nz);if(l<1e-9f)continue;
  if(nz<0){nx=-nx;ny=-ny;nz=-nz;} float area=ux*wy-uy*wx;if(fabsf(area)<1e-9f)continue;
  nx/=l;ny/=l;nz/=l;
  float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
  int X0=fmaxf(0,ceilf(x0-.5f)),X1=fminf(W-1,floorf(x1-.5f)),Y0=fmaxf(0,ceilf(y0-.5f)),Y1=fminf(H-1,floorf(y1-.5f));
  for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float px=x+.5f-a[0],py=y+.5f-a[1];
   float s=(px*wy-py*wx)/area,r=(ux*py-uy*px)/area;if(s<-1e-5f||r<-1e-5f||s+r>1.00001f)continue;
   float z=a[2]+s*uz+r*wz;int i=y*W+x;if(z>D[i]){D[i]=z;N[i*3]=nx;N[i*3+1]=ny;N[i*3+2]=nz;}}}
}
