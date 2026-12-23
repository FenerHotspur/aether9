// 210 günlük yolculuğun gerçek yolu: gün gün uzaklık, hız, itki. g++ -std=c++17 -O3 -I Source/Aether9/Public Tools/a9_od_yol.cpp -o /tmp/yol && /tmp/yol > Kaynak_Varliklar/Odyssey/yol.txt
#define A9_STANDALONE
#define AETHER9_API
#define TCHAR wchar_t
#define TEXT(x) L##x
#include "../Source/Aether9/Private/Operations/A9OrbitMath.cpp"
#include "../Source/Aether9/Private/Itv/A9ItvFlight.cpp"
#include <cstdio>
using namespace A9Orbit; using namespace A9Itv;
int main(){ const double D0=DaysFromDate(2033,4,15); FLeg b; double bs=1e9; for(double d=D0-12;d<=D0+12;d+=1)for(double x=2;x<=3.5;x+=.25)for(double c=2;c<=3.5;c+=.25){FLeg l=Fly(d,197,x,c,459e3,false); if(!l.bOk||l.MissKm>2e4)continue; double q=l.Chem+1.2*l.Xenon; if(q<bs){bs=q;b=l;}} FLeg L=b;
 int y,m,g; DateFromDays(L.Depart,y,m,g); fprintf(stderr,"kalkis %d-%d-%d vinf %.2f %.2f dv %.3f %.3f kim %.1f ks %.1f son %.1f sapma %.0f\n",y,m,g,L.VinfOut,L.VinfIn,L.DvOut,L.DvIn,L.Chem/1e3,L.Xenon/1e3,L.EndMass/1e3,L.MissKm);
 FMission M_; FLeg R; double e=1e9; const double Arr=L.Depart+197; for(double s=30;s<900;s+=10)for(double t=180;t<=400;t+=20)for(double v=.5;v<=3;v+=.5){FLeg l=Fly(Arr+s,t,v,.5,L.EndMass,true); if(!l.bOk||l.MissKm>4e5)continue; double q=l.Chem+l.Xenon; if(l.Chem<=160e3-L.Chem&&l.Xenon<=124e3-L.Xenon&&l.VinfIn<3.0&&s+t<e){e=s+t;R=l;}} if(R.bOk){DateFromDays(R.Depart,y,m,g);fprintf(stderr,"donus %d-%d-%d %.0f gun kim %.1f ks %.1f vinfin %.2f\n",y,m,g,R.Days,R.Chem/1e3,R.Xenon/1e3,R.VinfIn);} else fprintf(stderr,"donus yakiti yetmez\n");
 FV P,V=L.StartV,Pe,Ve,Pm,Vm,Pt,Vt,Va,Vb; Planet(EBody::Earth,L.Depart,P,Ve); Planet(EBody::Mars,L.Depart+197,Pt,Vt); Lambert(P,Pt,197*Day,MuSun,Va,Vb); FV Di=Sub(Vb,Vt); double Li=Len(Di); double vi=0; for(double c=2;c<=3.5;c+=.25){FLeg l=Fly(L.Depart,197,L.VinfOut,c,459e3,false); if(std::fabs(l.Chem-L.Chem)<1)vi=c;} FV Aim=Add(Vt,Di,(vi<Li?vi:Li)/Li); double Fl; double F=HallThrust(20,ElectricW,Fl); double M=459e3/std::exp(L.DvOut*1000/(ChemIsp*G0));
 for(int i=0;i<394;++i){ FV A=Steer(P,V,Pt,Aim,197*Day-i*Day/2); double u=Len(A)/(F/M/1000); if(u>1){A=Add({},A,1/u);u=1;} if(u<.02){A={};u=0;}
  if(i%2==0){double d=i*.5; Planet(EBody::Earth,L.Depart+d,Pe,Ve); Planet(EBody::Mars,L.Depart+d,Pm,Vm); FV U=Sub(V,Vm); double de=Len(Sub(P,Pe)),dm=Len(Sub(P,Pm)); double along=Dot(A,V)>=0?1:-1; DateFromDays(L.Depart+d,y,m,g); printf("%d %d-%02d-%02d %.3f %.3f %.2f %.3f %.0f %.1f\n",(int)d+10,y,m,g,de/1e6,dm/1e6,Len(V),Len(P)/149597870.7,u*100*along,M/1e3);}
  Step(P,V,A,Day/2); M-=Fl*u*Day/2; } }
