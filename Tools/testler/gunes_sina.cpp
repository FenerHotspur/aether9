// g++ -O2 -std=c++17 -I Source/Aether9/Public/Florida Tools/testler/gunes_sina.cpp -o /tmp/gs/g && /tmp/gs/g      (karşılaştırma: Tools/testler/gunes_sina.py)
#include "A9SunSim.h"
#include <cstdio>
#include <initializer_list>
using namespace A9Sun;
int main(int c,char**v){
	if(c>1){int y,m,d;double h;while(std::scanf("%d %d %d %lf",&y,&m,&d,&h)==4){double T=Days(y,m,d,h),l;V3 s=Sun(T,28.6,-80.6),a=Moon(T,28.6,-80.6,l);std::printf("%.4f %.4f %.4f %.4f %.4f\n",Wrap(std::atan2(s.X,-s.Y)/Rad),std::asin(s.Z)/Rad,Wrap(std::atan2(a.X,-a.Y)/Rad),std::asin(a.Z)/Rad,l);}return 0;}
	for(double e:{70.,45.,20.,10.,5.,2.,0.,-3.,-6.,-10.,-15.}){V3 S{std::cos(e*Rad),0,std::sin(e*Rad)};C3 t=Through(2,std::sin(e*Rad)),f=SkyFill(S),z=Radiance({0,0,1},S),h=Radiance({0,1,.03},S),g=Radiance({std::cos(3*Rad),0,std::sin(3*Rad)},S);
		std::printf("%5.0f gunes %.3f %.3f %.3f | dolgu %.5f %.5f %.5f | tepe %.5f %.5f %.5f | ufuk yan %.5f %.5f %.5f | gunes yani %.4f %.4f %.4f\n",e,t[0],t[1],t[2],f[0],f[1],f[2],z[0],z[1],z[2],h[0],h[1],h[2],g[0],g[1],g[2]);}
	for(int m:{1,7}){for(int h=0;h<24;h+=3)std::printf("%.1f ",Heat(m,h));std::puts("");}
	std::printf("saat farki 16.7.1969 %.0f, 20.12.1969 %.0f, 26.4.1970 %.0f, 25.4.1970 %.0f\n",Zone(1969,7,16),Zone(1969,12,20),Zone(1970,4,26),Zone(1970,4,25));
}
