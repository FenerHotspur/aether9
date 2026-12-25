// g++ -std=c++17 -O2 -Wall -Wshadow -I Source/Aether9/Public Tools/a9_bisiklet_test.cpp -o /tmp/bis && /tmp/bis
#include "Expedition/A9BikeSim.h"
#include <cstdio>
#include <cmath>
using namespace A9Bike;
static int Bad=0; static void Say(bool b,const char*n,const char*f,double a=0,double c=0,double d=0){printf(b?"GECTI  %-38s ":"KALDI  %-38s ",n);printf(f,a,c,d);printf("\n");Bad+=!b;}
template<class F> static void Run(FState&S,FInput I,double T,F&&g){const double dt=1./240;for(int i=0;i<T*240;i++)Step(S,I,dt,g);}
int main(){
 auto Flat=[](int K){return [K](double x,double y,int&k){k=K;return Texture(K,x,y);};};
 auto Rms=[&](double v,int K,double&st,double&ln,double&wig){FState S;S.V=v;double a=0,b=0,p=0;int n=0;wig=0;FInput I;for(int i=0;i<240*30;i++){I.Pedal=S.V<v?.8:.0;Step(S,I,1./240,Flat(K));if(i>1200){a+=S.Steer*S.Steer;b+=S.Lean*S.Lean;n++;if(p*S.SteerRate<0)wig++;p=S.SteerRate;}}st=sqrt(a/n)*57.3;ln=sqrt(b/n)*57.3;wig/=50;};
 double s1,l1,w1,s2,l2,w2,s3,l3,w3;Rms(1.5,0,s1,l1,w1);Rms(3,0,s2,l2,w2);Rms(6,0,s3,l3,w3);
 Say(s1>s2*1.6&&s2>s3*1.6&&s1<16&&s1>2,"yavasta gidon cok, hizlida az oynar","%.1f / %.1f / %.2f derece (1,5 - 3 - 6 m/s)",s1,s2,s3);Say(l1<5&&l3<1.6,"yatma salinimi","%.1f / %.1f / %.2f derece",l1,l2,l3);printf("       gidon sallanma sikligi %.1f %.1f %.1f Hz\n",w1,w2,w3);
 {FState S;FInput I;I.Pedal=1;Run(S,I,60,Flat(0));double c=S.V;I.bSprint=1;Run(S,I,40,Flat(0));Say(c>5.3&&c<6.6&&S.V>7.8&&S.V<9.6,"duz yolda hiz","normal %.1f km/s, asilinca %.1f km/s",c*3.6,S.V*3.6);}
 {FState S;FInput I;I.Pedal=1;double t=0;while(S.V<4&&t<30){Step(S,I,1./240,Flat(0));t+=1./240;}Say(t>3&&t<9,"kalkis: 4 m/s","%.1f s",t);}
 {FState S;FInput I;I.Pedal=1;Run(S,I,40,Flat(4));double g=S.V;FState Q;Run(Q,I,40,Flat(3));Say(g<4.4&&Q.V<3.4&&Q.V>1.2,"cimen ve kum agirlasir","cimen %.1f, kum %.1f km/s",g*3.6,Q.V*3.6);}
 {FState S;S.V=6;FInput I;I.Brake=1;double t=0,d=0;while(S.V>.05&&t<10){Step(S,I,1./240,Flat(0));t+=1./240;d+=S.V/240;}Say(d>3&&d<5.5,"fren 6 m/s","%.1f m, %.1f s",d,t);}
 {FState S;S.V=5;FInput I;I.Pedal=.7;Run(S,I,3,Flat(0));I.Turn=.6;double mn=0,mx=0;double y0=S.Yaw;for(int i=0;i<240*3;i++){Step(S,I,1./240,Flat(0));if(i<140&&S.Steer<mn)mn=S.Steer;if(S.Lean>mx)mx=S.Lean;}double th=atan(S.V*S.V*tan(S.Steer)/Base/G);Say(mn<-.004,"ters gidon kendiliginden cikar","once %.2f derece saga, sonra sola",mn*57.3);Say(fabs(th-S.Lean)<.06&&S.Yaw>y0+.5,"virajda yatma hizi tutar","yatma %.1f, gereken %.1f derece, en cok %.1f",S.Lean*57.3,th*57.3,mx*57.3);}
 {double b[5];for(int k=0;k<5;k++){FState S;S.V=4;FInput I;I.Pedal=.9;Run(S,I,4,Flat(k));double q=0;for(int i=0;i<960;i++){Step(S,I,1./240,Flat(k));q+=S.Buzz;}b[k]=q/960;}Say(b[2]>b[0]*3&&b[4]>b[0]&&b[1]<b[2],"titresim: cakil > cimen > asfalt","asfalt %.1f, cakil %.1f, cimen %.1f m/s2",b[0],b[2],b[4]);printf("       beton %.1f kum %.1f\n",b[1],b[3]);}
 {auto Hole=[](double x,double y,int&k){k=0;double r=hypot(x-20,y)/.55;return r<1?-.05*(1-pow(r,6)):0.;};double h[2],dn[2];for(int j=0;j<2;j++){FState S;S.V=j?6:2;FInput I;I.Pedal=j?.9:.15;double m=0,lo=0;for(int i=0;i<240*(j?5:14);i++){S.Hit=0;Step(S,I,1./240,Hole);if(S.Hit>m)m=S.Hit;if(S.Head<lo)lo=S.Head;}h[j]=m;dn[j]=lo;}Say(h[1]>h[0]*1.05&&h[0]>15,"cukur vurur, hizda daha sert","%.0f -> %.0f m/s2, bas %.1f cm iner",h[0],h[1],-dn[0]*100);
  auto Curb=[](double x,double,int&k){k=x>10?1:0;return x>10?.10:0.;};FState S;S.V=3;FInput I;I.Pedal=.8;double m=0;for(int i=0;i<240*8;i++){S.Hit=0;Step(S,I,1./240,Curb);if(S.Hit>m)m=S.Hit;}Say(m>80&&S.X>11&&fabs(S.Lean)<.2,"kaldirim cikar, sert vurur","%.0f m/s2, hiz %.1f m/s",m,S.V);}
 {auto Hill=[](double x,double,int&k){k=0;return .06*x;};FState S;S.V=4;FInput I;I.Pedal=1;Run(S,I,40,Hill);double u=S.V;FState D;auto Dn=[](double x,double,int&k){k=0;return -.06*x;};D.V=2;FInput N;Run(D,N,30,Dn);Say(u>.9&&u<3.5&&D.V>9&&D.V<16,"yuzde 6 yokus ve inis","cikis %.1f, inis %.1f km/s",u*3.6,D.V*3.6);}
 {bool ok=1;for(int s=0;s<200&&ok;s++){FState S;FInput I;for(int i=0;i<240*60;i++){int t=i/180;I.Turn=2*Hash(s,t)-1;I.Pedal=Hash(s+500,t);I.Brake=Hash(s+900,t)>.85;I.bSprint=Hash(s+70,t)>.7;Step(S,I,1./240,Flat(s%5));if(!std::isfinite(S.X)||fabs(S.Lean)>.63||S.V>15)ok=0;}}Say(ok,"200 rastgele suruste devrilme/patlama yok","");}
 {double w=0,y=0;for(int s=0;s<12;s++){FState S;S.Clock=s*.37;S.Lean=.05;S.Yaw=.3;FInput I;I.Pedal=1;double m=0;for(int i=0;i<240*12;i++){Step(S,I,1./240,Flat(0));m=std::fmax(m,fabs(S.Yaw-.3));}w=std::fmax(w,m);y=std::fmax(y,fabs(S.Yaw-.3));}Say(w<.30&&y<.05,"kalkista yon korunur","en cok sapma %.1f, 12 s sonra %.1f derece",w*57.3,y*57.3);}
 {FState S;S.V=5;FInput I;I.Pedal=.8;I.Turn=.6;Run(S,I,3,Flat(0));double a=S.Yaw;I.Turn=0;Run(S,I,4,Flat(0));Say(fabs(S.Yaw-a)<.6&&fabs(S.Lean)<.06,"virajdan cikip duzelir","birakinca %.0f derece daha doner, yatma %.1f",(S.Yaw-a)*57.3,S.Lean*57.3);}
 printf("%s: %d hata\n",Bad?"KALDI":"GECTI",Bad);return Bad;}
