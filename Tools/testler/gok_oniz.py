# Göğün önizlemesi: a9_fl_gokhlsl.py metinleri C++ olarak derlenir, saat saat resim çizilir (oyun resmi DEĞİLDİR).   python3 Tools/testler/gok_oniz.py [cikti.jpg]
import sys,re,subprocess,cv2,numpy as np;R='/home/claude/aether9/';sys.path.insert(0,R+'Tools');import a9_fl_gokhlsl as G
d=lambda s:re.sub(r'(?<![\w.])(\d*\.\d*(?:e-?\d+)?)(?![\w])',r'\1f',s)
for ad,k in(('Bulut',512),('Yildiz',4096),('Bulut3',512)): cv2.imread(R+'Kaynak_Varliklar/Florida/Gok/T_FL_%s.png'%ad)[...,::-1].tofile('/tmp/gs/%s.raw'%ad)
C=r'''
#include <initializer_list>
#include <cstdio>
#include <vector>
#include "A9SunSim.h"
#include "A9SkyState.h"
struct float2{float x=0,y=0;float2(){}float2(float a,float b):x(a),y(b){}};struct float3{float x=0,y=0,z=0;float3(){}float3(float a,float b,float c):x(a),y(b),z(c){}};struct float4{float x=0,y=0,z=0,w=0;float4(){}float4(float a,float b,float c,float d):x(a),y(b),z(c),w(d){}};
#define OP(o) inline float2 operator o(float2 a,float2 b){return{a.x o b.x,a.y o b.y};}inline float2 operator o(float2 a,float b){return{a.x o b,a.y o b};}inline float3 operator o(float3 a,float3 b){return{a.x o b.x,a.y o b.y,a.z o b.z};}inline float3 operator o(float3 a,float b){return{a.x o b,a.y o b,a.z o b};}
OP(+)OP(-)OP(*)OP(/)
inline float3&operator+=(float3&a,float3 b){a=a+b;return a;}
#define abs(x) fabsf(x)
#define F1(n,e) inline float n(float x){return e;}
F1(saturate,x<0?0:x>1?1:x)F1(frac,x-floorf(x))F1(sign,x>0?1:x<0?-1:0)
inline float max(float a,float b){return a>b?a:b;}inline float min(float a,float b){return a<b?a:b;}inline float3 max(float3 a,float3 b){return{max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}inline float clamp(float x,float a,float b){return min(max(x,a),b);}
inline float lerp(float a,float b,float t){return a+(b-a)*t;}inline float3 lerp(float3 a,float3 b,float t){return a+(b-a)*t;}inline float dot(float3 a,float3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}inline float dot(float2 a,float2 b){return a.x*b.x+a.y*b.y;}inline float length(float3 a){return sqrtf(dot(a,a));}inline float3 normalize(float3 a){return a/length(a);}inline float3 cross(float3 a,float3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float3 exp(float3 a){return{expf(a.x),expf(a.y),expf(a.z)};}inline float smoothstep(float a,float b,float x){x=saturate((x-a)/(b-a));return x*x*(3-2*x);}
#define exp(x) exp_(x)
inline float exp_(float x){return expf(x);}inline float3 exp_(float3 a){return{expf(a.x),expf(a.y),expf(a.z)};}
struct S{};S sm;struct T{int w,h;std::vector<float3>p;float3 SampleLevel(S,float2 u,float)const{float x=frac(u.x)*w-.5f,y=clamp(u.y,0,1e9f);if(w==h)y=frac(u.y);y=y*h-.5f;int i=(int)floorf(x),j=(int)floorf(y);float a=x-i,b=y-j;auto g=[&](int i,int j){i=(i%w+w)%w;j=w==h?(j%h+h)%h:j<0?0:j>=h?h-1:j;return p[j*w+i];};return lerp(lerp(g(i,j),g(i+1,j),a),lerp(g(i,j+1),g(i+1,j+1),a),b);}};
T nt,yt,lt,n3;void oku(T&t,const char*f,int w,int h,bool g){t.w=w;t.h=h;t.p.resize(w*h);std::vector<unsigned char>b(w*h*3);FILE*q=fopen(f,"rb");fread(b.data(),1,b.size(),q);fclose(q);for(int i=0;i<w*h;i++){float c[3];for(int k=0;k<3;k++){c[k]=b[i*3+k]/255.f;if(g)c[k]=powf(c[k],2.2f);}t.p[i]={c[0],c[1],c[2]};}}
float4 gy,ay,kat,bl,bl2,yz,ir,iy,ga,za,gr;
float3 lut(float2 uv){LUT_}
float3 kubbe(float3 wp,float3 cam,float2 px,float fr,float tm,float nit){KUBBE_}
float golge(float3 wp){GOLGE_}
float3 yer(float3 wp,float3 cam,float3 nw,float3 c){YUZ_ float g=golge(wp);float3 l=float3(ir.x,ir.y,ir.z)*max(iy.z,0.f)*g;return (c*am+c*l)*T+pus*(1.f-T);}
int main(int c,char**v){oku(nt,"/tmp/gs/Bulut.raw",512,512,false);oku(n3,"/tmp/gs/Bulut3.raw",512,512,false);oku(yt,"/tmp/gs/Yildiz.raw",4096,2048,true);double saat;float yaw,eg;int n=0;const int W=640,H_=360;
 while(scanf("%lf %f %f",&saat,&yaw,&eg)==3){A9Sun::FState q=A9Sun::Look(1969,7,16,saat);auto f=[](const double*a){return float4(a[0],a[1],a[2],a[3]);};gy=f(q.Sun);ay=f(q.Moon);kat=f(q.Sky);bl=f(q.Cloud);bl2=f(q.Cloud2);yz=f(q.Star);ir=f(q.LightRgb);iy=f(q.Light);ga=f(q.Fill);za=f(q.Ground);gr=f(q.Disc);
 lt.w=256;lt.h=128;lt.p.resize(256*128);
 #pragma omp parallel for
 for(int j=0;j<128;j++)for(int i=0;i<256;i++)lt.p[j*256+i]=lut(float2((i+.5f)/256,(j+.5f)/128));
 std::vector<unsigned char>o(W*H_*3);float cy=cosf(yaw*.01745329f),sy=sinf(yaw*.01745329f),ce=cosf(eg*.01745329f),se=sinf(eg*.01745329f);float3 F(cy*ce,sy*ce,se),Rr(-sy,cy,0),U=cross(F,Rr);
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<H_;y++)for(int x=0;x<W;x++){float3 s;for(int a=0;a<4;a++){float X=((x+.25f+.5f*(a&1))/W*2-1)*1.f,Y=(1-(y+.25f+.5f*(a>>1))/H_*2)*H_/W;float3 d=normalize(F+Rr*X+U*Y),cam(70000,10000,450);if(d.z<-.0006f){float t=450/-d.z;s+=yer(cam+d*t,cam,float3(0,0,1),float3(.30f,.29f,.16f));}else s+=kubbe(cam+d*2800000.f,cam,float2(x,y),a*.31f,0,1);}s=s*.25f;
  auto to=[](float v){v=v/1.33f*.80f;v=v*(2.51f*v+.03f)/(v*(2.43f*v+.59f)+.14f);return (unsigned char)(255*powf(saturate(v),1/2.2f)+.5f);};unsigned char*p=&o[(y*W+x)*3];p[2]=to(s.x);p[1]=to(s.y);p[0]=to(s.z);}
 char ad[64];sprintf(ad,"/tmp/gs/o%02d.raw",n++);FILE*g=fopen(ad,"wb");fwrite(o.data(),1,o.size(),g);fclose(g);printf("%5.2f gunes %.1f isik %.3f %.3f %.3f dolgu %.3f %.3f %.3f yer %.3f goz %.2f Safak %.2f bulut %.2f\n",saat,asin(q.Sun[2])*57.3,ir.x,ir.y,ir.z,ga.x,ga.y,ga.z,za.y,q.Eye,q.Night,q.Cloud[0]);}}
'''.replace('LUT_',d(G.LUT)).replace('KUBBE_',d(G.KUBBE)).replace('GOLGE_',d(G.GOLGE)).replace('YUZ_',d(G.YUZ))
open('/tmp/gs/o.cpp','w').write(C);subprocess.run('g++ -O3 -march=native -fopenmp -std=c++17 -w -I %sSource/Aether9/Public/Florida /tmp/gs/o.cpp -o /tmp/gs/o'%R,shell=True,check=True)
L=sys.argv[2].split('|') if len(sys.argv)>2 else ['6.8 0 8','7.6 -20 10','10 200 14','13 90 18','16.5 60 12','19 180 12','20.35 180 8','20.8 180 10','21.3 200 12','23.5 90 25']
print(subprocess.run('/tmp/gs/o',input='\n'.join(L),capture_output=True,text=True).stdout);I=[]
for i,l in enumerate(L): a=np.fromfile('/tmp/gs/o%02d.raw'%i,'u1').reshape(360,640,3).copy();cv2.putText(a,'saat '+l.split()[0],(8,20),0,.6,(0,255,255),1);I.append(a)
while len(I)%2: I.append(I[-1]*0)
cv2.imwrite(sys.argv[1] if len(sys.argv)>1 else '/tmp/gok.jpg',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]))
