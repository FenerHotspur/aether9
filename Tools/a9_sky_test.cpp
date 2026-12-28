// g++ -O2 -o /tmp/hs Tools/a9_sky_test.cpp && /tmp/hs      Vinç helikopteri uçuş sınaması
#include "../Source/Aether9/Public/Florida/A9SkySim.h"
#include <cstdio>
#include <initializer_list>
using namespace A9Sky64;
const double H=1./240;
FState Up0(){FState S;S.bRun=true;FInput I;double t=0;while(S.Rotor<.995&&t<90){Step(S,I,H);t+=H;}printf("devir tutma %.1f sn, motor %.0f kW\n",t,S.Engine/1e3);return S;}
void Run(FState&S,FInput I,double T){for(double t=0;t<T;t+=H)Step(S,I,H);}
void P(const char*n,const FState&S){printf("%-26s x%7.1f y%7.1f z%6.2f  hiz%5.1f w%6.2f  p%6.1f r%6.1f yaw%7.1f yr%5.2f  T/W%.2f ind%5.1f guc%4.0f dev%.3f kol%.2f halka%.2f kizak%d carp%.2f%s\n",n,S.X,S.Y,S.Z,Air(S),S.W,S.Pitch*57.3,S.Roll*57.3,S.Yaw*57.3,S.Yr,S.Thrust/(S.Kg*G),S.Inflow,S.Power/1e3,S.Rotor,S.Coll,S.Ring,S.Skids,S.Worst,S.bBroken?" KIRIK":"");}
int main(){
 for(double a:{1.,.5}){
  printf("=== yardim %.1f\n",a);FState S=Up0();FInput I;I.Assist=a;P("yerde",S);I.Lift=.5;Run(S,I,4);P("kalkis 4 sn",S);I.Lift=0;Run(S,I,8);P("asili 8 sn",S);
  double g=S.Power;I.Lift=1;Run(S,I,6);I.Lift=0;Run(S,I,8);P("yuksekte asili",S);printf("yer etkisi: %.0f -> %.0f kW\n",g/1e3,S.Power/1e3);
  I.Fore=1;Run(S,I,25);P("ileri tam 25 sn",S);I.Fore=.5;Run(S,I,20);P("ileri yarim",S);I.Side=1;Run(S,I,8);P("sola donus",S);I.Side=0;I.Fore=0;Run(S,I,20);P("birak 20 sn",S);
  I.Turn=1;Run(S,I,3);P("pedal sola 3 sn",S);I.Turn=0;Run(S,I,4);P("pedal birak",S);
  I.WindX=-6;I.WindY=4;Run(S,I,15);P("ruzgar",S);I.WindX=I.WindY=0;Run(S,I,10);
  I.Lift=-1;double t=0;while(S.Skids<2&&t<120){Step(S,I,H);t+=H;}Run(S,I,3);printf("inis %.0f sn ",t);P("indi",S);}
 FState S=Up0();FInput I;I.Assist=0;S.Z=200;S.Coll=.5;S.Inflow=9;I.Lift=0;
 for(double c:{.30,.42,.50,.60}){FState Q=S;Q.Coll=c;Run(Q,I,1.0);char b[40];sprintf(b,"yardimsiz kol %.2f",c);P(b,Q);}
 S=Up0();I.Assist=1;S.Z=220;S.Coll=.5;I.Lift=0;Run(S,I,5);I.Assist=.5;I.Lift=-1;for(int k=0;k<6;++k){Run(S,I,2);P("dik hizli inis",S);}
}
