#include <math.h>
// saydamlık sınamalı üçgen çizimi: v nt*3*(x,y,d), uv nt*3*2, a: HxW saydamlık (0-255), var olan z ile yarışır
void ras2(int nt,const float*v,const float*uv,const unsigned char*a,int tw,int th,float esik,int W,int H,int*id,float*z,float*b){
 for(int t=0;t<nt;t++){const float*p=v+9*t,*q=uv+6*t;float x0=p[0],y0=p[1],x1=p[3],y1=p[4],x2=p[6],y2=p[7];float A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(A)<1e-9f)continue;
  int X0=fmaxf(0,floorf(fminf(x0,fminf(x1,x2))-.5f)),X1=fminf(W-1,ceilf(fmaxf(x0,fmaxf(x1,x2)))),Y0=fmaxf(0,floorf(fminf(y0,fminf(y1,y2))-.5f)),Y1=fminf(H-1,ceilf(fmaxf(y0,fmaxf(y1,y2))));
  for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float px=x+.5f,py=y+.5f;float w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/A,w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/A,w0=1-w1-w2;if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;
   float d=w0*p[2]+w1*p[5]+w2*p[8];int i=y*W+x;if(d>=z[i])continue;float U=w0*q[0]+w1*q[2]+w2*q[4],V=w0*q[1]+w1*q[3]+w2*q[5];int tx=(int)(U*tw),ty=(int)(V*th);if(tx<0||ty<0||tx>=tw||ty>=th)continue;if(a[ty*tw+tx]<esik*255)continue;
   z[i]=d;id[i]=t;b[3*i]=w0;b[3*i+1]=w1;b[3*i+2]=w2;}}}
