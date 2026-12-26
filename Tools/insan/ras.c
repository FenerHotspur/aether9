// ortografik/perspektif sonrası ekran üçgenleri -> üçgen no + ağırlık
#include <math.h>
void ras(int nt,const float*v,int W,int H,int*id,float*z,float*b){ // v: nt*3*(x,y,derinlik)
 for(int i=0;i<W*H;i++){id[i]=-1;z[i]=1e30f;}
 for(int t=0;t<nt;t++){const float*p=v+9*t;float x0=p[0],y0=p[1],x1=p[3],y1=p[4],x2=p[6],y2=p[7];float a=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(a)<1e-9f)continue;
  int X0=fmaxf(0,floorf(fminf(x0,fminf(x1,x2))-.5f)),X1=fminf(W-1,ceilf(fmaxf(x0,fmaxf(x1,x2)))),Y0=fmaxf(0,floorf(fminf(y0,fminf(y1,y2))-.5f)),Y1=fminf(H-1,ceilf(fmaxf(y0,fmaxf(y1,y2))));
  for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float px=x+.5f,py=y+.5f;float w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/a,w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/a,w0=1-w1-w2;if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;
   float d=w0*p[2]+w1*p[5]+w2*p[8];int i=y*W+x;if(d<z[i]){z[i]=d;id[i]=t;b[3*i]=w0;b[3*i+1]=w1;b[3*i+2]=w2;}}}}
