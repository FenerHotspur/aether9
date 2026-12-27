// MAY şirketinin sınaması: g++ -O2 -std=c++17 Tools/a9_may_sirket_test.cpp -o /tmp/may && /tmp/may
#include "../Source/Aether9/Public/Expedition/A9MaySim.h"
#include <cstdio>
#include <initializer_list>
using namespace A9MayCo;
int main()
{
	int Bad=0; auto Must=[&](bool b,const char* n){ if(!b){++Bad;printf("KALDI %s\n",n);} };
	// 1. her yerden her yere yol
	FStop S[Depots+Clients+1]; const char* N[Depots+Clients+1]; for(int i=0;i<Depots;++i){S[i]=Home(i);N[i]="garaj";} for(int i=0;i<Clients;++i){S[Depots+i]=Client(i).Stop;N[Depots+i]=Client(i).Name;} S[Depots+Clients]=Rack();N[Depots+Clients]="rampa";
	FPose At[Depots+Clients+1];const int M=Depots+Clients+1; for(int i=0;i<M;++i) if(i<Depots) At[i]=FCompany::Park(i);
	for(int i=Depots;i<M;++i){FPath P=Route(At[0],S[0],S[i]);printf("%-32s %5.0f m, %d parca, son %.2f %.2f %.0f\n",N[i],P.Len,P.N,P.End.X,P.End.Y,P.End.Yaw);Must(P.N>0,N[i]);At[i]=P.End;}
	double Jump=0; int None=0; for(int i=0;i<M;++i)for(int j=0;j<M;++j){if(i==j)continue;FPath P=Route(At[i],S[i],S[j]);if(!P.N){++None;printf("yol yok %s -> %s\n",N[i],N[j]);continue;}
		Must(std::hypot(P.End.X-At[j].X,P.End.Y-At[j].Y)<0.06,"varis ayni yer");FPose L=P.At(0);for(double s=.5;s<P.Len;s+=.5){FPose Q=P.At(s);double d=std::hypot(Q.X-L.X,Q.Y-L.Y);if(d>Jump)Jump=d;L=Q;}}
	Must(!None,"butun yollar");Must(Jump<.501,"yol surekli");printf("yol yok %d, en buyuk adim %.3f\n",None,Jump);
	// 2. on gun
	FCompany C;double T=0;double Dry[Clients]={};double Lost=0;double Fuel0=C.Rail;for(int i=0;i<Clients;++i)Fuel0+=C.Stock[i];(void)Fuel0;double Still[3]={};
	double Mst=0;for(;C.Hour<6+24*30;T+=.5){FPose B[3];for(int i=0;i<3;++i)B[i]=C.Truck[i].At;C.Tick(.5);for(int i=0;i<3;++i){double d=std::hypot(C.Truck[i].At.X-B[i].X,C.Truck[i].At.Y-B[i].Y);if(d>Mst)Mst=d;Still[i]=d<1e-6?Still[i]+.5:0;if(Still[i]==3600)printf("takildi kamyon %d hal %d hedef %d kim %d tut %d yer %.1f %.1f yon %.0f yuk %.0f\n",i,C.Truck[i].State,C.Truck[i].Goal,C.Truck[i].Who,C.Truck[i].bHold,C.Truck[i].At.X,C.Truck[i].At.Y,C.Truck[i].At.Yaw,C.Truck[i].Cargo);}
		for(int i=0;i<Clients;++i)if(C.Stock[i]<=0)Dry[i]+=.5*Clock/3600;for(int a=0;a<3;++a)for(int b=a+1;b<3;++b){if(std::hypot(C.Truck[a].At.X-C.Truck[b].At.X,C.Truck[a].At.Y-C.Truck[b].At.Y)<2.4){if(!int(Lost*2)%40||Lost<3)printf("ust uste t %.0f: %d hal %d (%.1f %.1f %.0f) yan %.1f v %.1f | %d hal %d (%.1f %.1f %.0f) yan %.1f v %.1f\n",T,a,C.Truck[a].State,C.Truck[a].At.X,C.Truck[a].At.Y,C.Truck[a].At.Yaw,C.Truck[a].Pass,C.Truck[a].V,b,C.Truck[b].State,C.Truck[b].At.X,C.Truck[b].At.Y,C.Truck[b].At.Yaw,C.Truck[b].Pass,C.Truck[b].V);Lost+=.5;}}}
	printf("30 gun = %.1f gercek saat; adim en cok %.2f m; ust uste %.1f s\n",T/3600,Mst,Lost);
	for(int i=0;i<Depots;++i){auto&D=C.Depot[i];printf("garaj %d kasa %.0f gelir %.0f yakit %.0f ucret %.0f arac %.0f kira %.0f | teslim %d gec %d km %.0f gun %.0f\n",i,D.Cash,D.In,D.OutFuel,D.OutPay,D.OutTruck,D.Fixed,D.Done,D.Late,C.Truck[i].Km,D.DayNet);Must(D.Done>10,"teslimat");Must(D.Cash>4200,"kar");}
	for(int i=0;i<Clients;++i)printf("%-32s %6.0f / %6.0f L, kuru %.1f saat\n",Client(i).Name,C.Stock[i],Client(i).Full,Dry[i]);
	printf("firlatma %d, erteleme %d, rampa %.0f\n",C.Launches,C.Slips,C.Rail);Must(C.Launches>4,"firlatma");
	printf(Bad?"SONUC: %d KALDI\n":"SONUC: GECTI\n",Bad);return Bad;
}
