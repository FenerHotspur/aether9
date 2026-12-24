// Kokpit için önceden hesaplanmış ışık aktarımı: her sondada, her uzak ışık yönü için küresel harmonik (L1) ışınım. BVH + yol izleme.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <pthread.h>
typedef struct{float x,y,z;}V;
static V sub(V a,V b){return(V){a.x-b.x,a.y-b.y,a.z-b.z};}static V add(V a,V b){return(V){a.x+b.x,a.y+b.y,a.z+b.z};}static V mul(V a,float s){return(V){a.x*s,a.y*s,a.z*s};}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static V cr(V a,V b){return(V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}static V nrm(V a){return mul(a,1.f/sqrtf(dot(a,a)+1e-20f));}
typedef struct{V a,e1,e2,n;float al;}Tri;typedef struct{V lo,hi;int l,r,s,c;}Node;
static Tri*T;static int*I;static V*C;static Node*N;static int nn=0,nt;
static void box(Node*n){n->lo=(V){1e9,1e9,1e9};n->hi=(V){-1e9,-1e9,-1e9};for(int i=n->s;i<n->s+n->c;i++){Tri*t=T+I[i];V p[3]={t->a,add(t->a,t->e1),add(t->a,t->e2)};for(int k=0;k<3;k++){if(p[k].x<n->lo.x)n->lo.x=p[k].x;if(p[k].y<n->lo.y)n->lo.y=p[k].y;if(p[k].z<n->lo.z)n->lo.z=p[k].z;if(p[k].x>n->hi.x)n->hi.x=p[k].x;if(p[k].y>n->hi.y)n->hi.y=p[k].y;if(p[k].z>n->hi.z)n->hi.z=p[k].z;}}}
static int ax;static int cmp(const void*a,const void*b){float p=((float*)&C[*(int*)a])[ax],q=((float*)&C[*(int*)b])[ax];return p<q?-1:p>q;}
static int build(int s,int c){int k=nn++;Node n;n.s=s;n.c=c;n.l=n.r=-1;box(&n);if(c>4){V d=sub(n.hi,n.lo);ax=d.x>d.y?(d.x>d.z?0:2):(d.y>d.z?1:2);qsort(I+s,c,sizeof(int),cmp);n.l=build(s,c/2);n.r=build(s+c/2,c-c/2);}N[k]=n;return k;}
static float hitb(Node*n,V o,V i,float t){float a=(n->lo.x-o.x)*i.x,b=(n->hi.x-o.x)*i.x,l=fminf(a,b),h=fmaxf(a,b);a=(n->lo.y-o.y)*i.y;b=(n->hi.y-o.y)*i.y;l=fmaxf(l,fminf(a,b));h=fminf(h,fmaxf(a,b));a=(n->lo.z-o.z)*i.z;b=(n->hi.z-o.z)*i.z;l=fmaxf(l,fminf(a,b));h=fminf(h,fmaxf(a,b));return h>=fmaxf(l,0)&&l<t?l:1e30f;}
static int trace(V o,V d,float*tm,int any){V i={1/(d.x+1e-12f),1/(d.y+1e-12f),1/(d.z+1e-12f)};int st[64],sp=0,b=-1;st[sp++]=0;while(sp){Node*n=N+st[--sp];if(hitb(n,o,i,*tm)>1e29f)continue;if(n->l<0){for(int k=n->s;k<n->s+n->c;k++){Tri*t=T+I[k];V p=cr(d,t->e2);float det=dot(t->e1,p);if(fabsf(det)<1e-9f)continue;float f=1/det;V s=sub(o,t->a);float u=f*dot(s,p);if(u<0||u>1)continue;V q=cr(s,t->e1);float v=f*dot(d,q);if(v<0||u+v>1)continue;float h=f*dot(t->e2,q);if(h>.02f&&h<*tm){*tm=h;b=I[k];if(any)return b;}}}else{float a=hitb(N+n->l,o,i,*tm),c=hitb(N+n->r,o,i,*tm);if(a<c){if(c<1e29f)st[sp++]=n->r;if(a<1e29f)st[sp++]=n->l;}else{if(a<1e29f)st[sp++]=n->l;if(c<1e29f)st[sp++]=n->r;}}}return b;}
#define OC 12
static int GX,GY,GZ,PATHS;static V G0,GS;static float*Ind,*Dir;static unsigned char*Ok;static int sgnb;
static void oct(V d,float*u,float*v){float s=fabsf(d.x)+fabsf(d.y)+fabsf(d.z);float a=d.x/s,b=d.y/s;if(d.z<0){float c=(1-fabsf(b))*(a>=0?1:-1),e=(1-fabsf(a))*(b>=0?1:-1);a=c;b=e;}*u=a*.5f+.5f;*v=b*.5f+.5f;}
static int bin(V d){float u,v;oct(d,&u,&v);int a=u*OC,b=v*OC;if(a>OC-1)a=OC-1;if(b>OC-1)b=OC-1;return b*OC+a;}
typedef struct{unsigned long long s;}Rn;static float rnd(Rn*r){r->s^=r->s<<13;r->s^=r->s>>7;r->s^=r->s<<17;return(r->s>>40)*(1.f/16777216.f);}
// pencereler: iki ön yamuk (iç cam x=136) ve üst pencere
static void pane(Rn*r,V*p,V*n,float*pdf){float a0=.5f*(32+56)*58,at=25*17,s=2*a0+at,q=rnd(r)*s;if(q<at){*p=(V){30-12.5f+25*rnd(r),-45-8.5f+17*rnd(r),571};*n=(V){0,0,1};}else{float sg=q<at+a0?-1:1,z,y;for(;;){float a=rnd(r);y=14+56*rnd(r);z=a;float lo=24+(14-24)*a,hi=56+(70-56)*a;if(y>=lo&&y<=hi)break;}*p=(V){137.5f,sg*y,474+58*z};*n=(V){1,0,0};}*pdf=1.f/s;}
static float nee(Rn*r,V x,V*w){V p,n;float pd;pane(r,&p,&n,&pd);V d=sub(p,x);float r2=dot(d,d);d=mul(d,1/sqrtf(r2));float c=dot(d,n);if(c<.03f)return 0;float t=600;*w=d;if(trace(x,d,&t,1)>=0)return 0;return c/(r2*pd);}
static V cosd(Rn*r,V n){float a=6.2831853f*rnd(r),u=rnd(r),s=sqrtf(u);V t=fabsf(n.x)>.7f?(V){0,1,0}:(V){1,0,0},b=nrm(cr(n,t));t=cr(b,n);return nrm(add(add(mul(b,s*cosf(a)),mul(t,s*sinf(a))),mul(n,sqrtf(1-u))));}
static int next=0;static pthread_mutex_t mx=PTHREAD_MUTEX_INITIALIZER;
static void*work(void*z){int P=GX*GY*GZ;for(;;){pthread_mutex_lock(&mx);int k=next++;pthread_mutex_unlock(&mx);if(k>=P)return 0;Rn r={0x9E3779B97F4A7C15ull*(k+1)};int ix=k%GX,iy=k/GX%GY,iz=k/GX/GY;V o={G0.x+GS.x*ix,G0.y+GS.y*iy,G0.z+GS.z*iz};float*A=Ind+(size_t)k*OC*OC*4,*D=Dir+(size_t)k*OC*OC*4;int back=0,near_=0,miss=0;
 for(int i=0;i<PATHS;i++){V w;float g=nee(&r,o,&w);if(g>0){float*d=D+bin(w)*4;d[0]+=g;d[1]+=g*w.x;d[2]+=g*w.y;d[3]+=g*w.z;}
  float c=1-2*rnd(&r),a=6.2831853f*rnd(&r),s=sqrtf(1-c*c);V d0={s*cosf(a),s*sinf(a),c},d=d0,x=o;float th=12.566371f;
  for(int b=0;b<5;b++){float t=1e9f;int h=trace(x,d,&t,0);if(h<0){if(!b)miss++;break;}Tri*q=T+h;V n=q->n;if(!b){if(dot(n,d)*sgnb>0)back++;if(t<2.5f)near_++;}if(dot(n,d)>0)n=mul(n,-1);x=add(add(x,mul(d,t)),mul(n,.05f));float al=q->al;g=nee(&r,x,&w);float cs=dot(n,w);if(g>0&&cs>0){float f=th*al*cs*g/3.14159265f;if(f>4000)f=4000;float*e=A+bin(w)*4;e[0]+=f;e[1]+=f*d0.x;e[2]+=f*d0.y;e[3]+=f*d0.z;}th*=al;if(b>1){float pc=al<.2f?.2f:al;if(rnd(&r)>pc)break;th/=pc;}d=cosd(&r,n);}}
 for(int i=0;i<OC*OC*4;i++){A[i]/=PATHS;D[i]/=PATHS;}Ok[k]=!(back>PATHS*.45f||near_>PATHS*.55f||miss>PATHS*.5f);}
}
int main(int c,char**v){FILE*f=fopen("tri.bin","rb");fread(&nt,4,1,f);T=malloc(nt*sizeof(Tri));I=malloc(nt*4);C=malloc(nt*sizeof(V));N=malloc(2*nt*sizeof(Node));for(int i=0;i<nt;i++){float q[10];fread(q,4,10,f);V a={q[0],q[1],q[2]},b={q[3],q[4],q[5]},d={q[6],q[7],q[8]};T[i].a=a;T[i].e1=sub(b,a);T[i].e2=sub(d,a);T[i].n=nrm(cr(T[i].e1,T[i].e2));T[i].al=q[9];I[i]=i;C[i]=mul(add(add(a,b),d),1/3.f);}fclose(f);build(0,nt);
 GX=atoi(v[1]);GY=atoi(v[2]);GZ=atoi(v[3]);PATHS=atoi(v[4]);G0=(V){-74,-104,376};V g1={138,104,556};GS=(V){(g1.x-G0.x)/(GX-1),(g1.y-G0.y)/(GY-1),(g1.z-G0.z)/(GZ-1)};size_t P=(size_t)GX*GY*GZ;Ind=calloc(P*OC*OC*4,4);Dir=calloc(P*OC*OC*4,4);Ok=calloc(P,1);
 Rn r={77};int b=0;for(int i=0;i<4000;i++){float cc=1-2*rnd(&r),a=6.28f*rnd(&r),s=sqrtf(1-cc*cc);V d={s*cosf(a),s*sinf(a),cc},o={60,0,490};float t=1e9;int h=trace(o,d,&t,0);if(h>=0)b+=dot(T[h].n,d)>0?1:-1;}sgnb=b>0?-1:1;printf("yon %d\n",b);
 pthread_t t[4];for(int i=0;i<4;i++)pthread_create(t+i,0,work,0);for(int i=0;i<4;i++)pthread_join(t[i],0);
 f=fopen("out.bin","wb");fwrite(Ind,4,P*OC*OC*4,f);fwrite(Dir,4,P*OC*OC*4,f);fwrite(Ok,1,P,f);fclose(f);int k=0;for(size_t i=0;i<P;i++)k+=Ok[i];printf("gecerli %d / %zu\n",k,P);}
