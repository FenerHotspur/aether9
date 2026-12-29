# FLORIDA'NIN GÖĞÜ, gölgelendirici metinleri: a9_fl_gok.py (Unreal malzemeleri) ve Tools/testler/gok_oniz.py (konteynerde aynı metinle önizleme) kullanır.
# Vektör bileşenleri tek tek yazılır (.x .y .z): metin hem HLSL hem C++ olarak derlenir. Hava sayıları A9SunSim.h ile aynıdır.
HA='''struct HA{
float3 gec(float alt,float sz){float R=6371000.+alt;float B=R*sz;float D=B*B-R*R+6431000.*6431000.;if(B<0.&&B*B-R*R+6371000.*6371000.>0.)return float3(0.,0.,0.);float L=-B+sqrt(max(D,0.));float a=0.;float m=0.;float o=0.;
for(int i=0;i<8;i++){float t0=L*float(i*i)/64.;float t1=L*float((i+1)*(i+1))/64.;float t=.5*(t0+t1);float h=sqrt(R*R+t*t+2.*R*t*sz)-6371000.;float s=t1-t0;a+=exp(-h/8000.)*s;m+=exp(-h/1200.)*s;o+=max(0.,1.-abs(h-25000.)/15000.)*s;}
return exp(float3(5.802e-6,13.558e-6,33.1e-6)*(-a)-float3(4.0e-6,4.0e-6,4.0e-6)*m-float3(.650e-6,1.881e-6,.085e-6)*o);}
float3 gok(float3 v,float3 S){float R=6371002.;float mu=dot(v,S);float vz=max(v.z,.002);float B=R*vz;float L=-B+sqrt(B*B-R*R+6431000.*6431000.);float pr=.0596831*(1.+mu*mu);float pm=.1193662*(1.-.6084)*(1.+mu*mu)/(2.6084*pow(1.6084-1.56*mu,1.5));float a=0.;float m=0.;float o=0.;float3 c=float3(0.,0.,0.);
for(int i=0;i<20;i++){float t0=L*float(i*i)/400.;float t1=L*float((i+1)*(i+1))/400.;float t=.5*(t0+t1);float s=t1-t0;float3 p=float3(v.x*t,v.y*t,R+vz*t);float r=length(p);float h=r-6371000.;float sz=dot(p,S)/r;float xr=exp(-h/8000.);float xm=exp(-h/1200.);float xo=max(0.,1.-abs(h-25000.)/15000.);a+=xr*s*.5;m+=xm*s*.5;o+=xo*s*.5;
float3 tv=exp(float3(5.802e-6,13.558e-6,33.1e-6)*(-a)-float3(4.0e-6,4.0e-6,4.0e-6)*m-float3(.650e-6,1.881e-6,.085e-6)*o);float ms=.046*saturate((sz+.10)/.35)+.022*exp(56.*min(sz,0.));float3 br=float3(5.802e-6,13.558e-6,33.1e-6)*xr;float bm=3.6e-6*xm;c+=tv*s*((br*pr+float3(bm,bm,bm)*pm)*gec(h,sz)+(br+float3(bm,bm,bm))*float3(.70,.98,1.48)*ms);a+=xr*s*.5;m+=xm*s*.5;o+=xo*s*.5;}return c;}
float2 uv(float3 d){float el=asin(clamp(d.z,-1.,1.));return float2(atan2(d.y,d.x)*.15915494+.5,.5-.5*sign(el)*sqrt(abs(el)*.63661977));}
float3 yon(float2 u){float k=1.-2.*u.y;float el=sign(k)*k*k*1.5707963;float az=(u.x-.5)*6.2831853;return float3(cos(el)*cos(az),cos(el)*sin(az),sin(el));}
};HA H;'''
# göğün küçük haritası: güneşin ve Ay'ın saçtığı ışık + gecenin kendi ışıması. Ufkun altı: uzaktaki toprağın pusu
LUT=HA+'''float3 d=H.yon(uv);float al=d.z;d.z=max(d.z,.004);d=normalize(d);float3 c=H.gok(d,normalize(float3(gy.x,gy.y,gy.z)))*kat.x;{float gg=dot(c,float3(.3,.59,.11));c=lerp(c,float3(gg*.62,gg*.86,gg*1.55),kat.z*.62);}
if(kat.y>.000001)c+=H.gok(d,normalize(float3(ay.x,ay.y,ay.z)))*kat.y;
c+=float3(.0066,.0090,.0160)*kat.z*(1.+1.6*exp(-d.z*5.));
float kp=saturate(kat.w);float g=dot(c,float3(.3,.59,.11));c=lerp(c,float3(g,g,g)*float3(.92,.98,1.06),kp*.80)*(1.-.45*kp);
return max(c*lerp(1.,.62,saturate(-al*6.)),float3(0.,0.,0.));'''
# bulut: kabarık yaz bulutu 1000-2600 m; tabanı düz, tepesi kabarcıklı. kume(): o noktanın üstündeki bulutun kalınlığı (0-1)
BUL='''struct BU{
float kume(float2 p,float4 b){float a=nt.SampleLevel(sm,p*(1./11000.)+float2(b.y,b.z)*1.2727,0.).x;float e=nt.SampleLevel(sm,p*(1./4700.)+float2(b.y,b.z)*2.9787,0.).x;float k=a*.68+e*.32;return saturate((k-(1.-b.x*.72-.13))/(.20+.24*b.x));}
float nc(float3 q){float z=frac(q.z)*64.;float a=floor(z);float f=z-a;float b=a+1.;if(b>63.5)b=0.;float x=frac(q.x)*60.+2.;float y=frac(q.y)*60.+2.;float2 u=float2((x+64.*(a-8.*floor(a/8.)))/512.,(y+64.*floor(a/8.))/512.);float2 v=float2((x+64.*(b-8.*floor(b/8.)))/512.,(y+64.*floor(b/8.))/512.);return lerp(n3.SampleLevel(sm,u,0.).x,n3.SampleLevel(sm,v,0.).x,f);}
float yog(float2 p,float h,float4 b,float in_){float t=kume(p,b);if(t<=0.)return 0.;float3 q=float3(p.x*(1./1900.)+b.y*7.3684,p.y*(1./1900.)+b.z*7.3684,h*.80);float o=nc(q);if(in_>.5){float wa=nc(q*.47+float3(.3,.7,h*.5))-.5;t=min(kume(p+float2(wa*900.,(o-.5)*700.)*saturate(h*3.),b),t*1.6+.15);o=o*.66+nc(q*3.1)*.34;}float tp=sqrt(t)*(.30+.70*b.w);return saturate((tp-h-(1.-o)*(.10+.50*tp)*saturate(h*7.))/.13)*saturate(h*14.)*saturate(t*9.-.6);}
};BU B;'''
KUBBE=HA+BUL+'''float3 d=normalize(wp-cam);float2 u=H.uv(d);float3 g=lt.SampleLevel(sm,u,0.);float3 s=g;float3 gs=normalize(float3(gy.x,gy.y,gy.z));float3 as=normalize(float3(ay.x,ay.y,ay.z));float up=smoothstep(-.004,.004,d.z);
if(yz.y>.001&&d.z>-.01){float sd=-d.y*.8780+d.z*.4787;float hc=d.z*.8780+d.y*.4787;float ha=atan2(-d.x,hc);float ra=yz.x-ha;float2 yu=float2(frac(ra*.15915494),.5-asin(clamp(sd,-1.,1.))*.31830989);float ti=.82+.18*sin(tm*(5.+3.*frac(yu.x*917.))+yu.x*4000.+yu.y*2300.);float3 st=yt.SampleLevel(sm,yu,0.);s+=st*st.y*yz.y*6.5*lerp(1.,ti,exp(-d.z*2.5))*exp(-.24/max(d.z+.03,.03))*up;}
float mu=dot(d,gs);float r=acos(clamp(mu,-1.,1.))/.004660;float dk=saturate((1.04-r)/.08);s+=float3(gr.x,gr.y,gr.z)*dk*(.45+.55*sqrt(max(1.-r*r*.98,0.)))*26.*up;s+=float3(gr.x,gr.y,gr.z)*(.10*exp(-r*.35)+.022*exp(-r*.055))*up;
float am=acos(clamp(dot(d,as),-1.,1.))/.004720;if(am<1.15&&yz.z>0.){float3 X=normalize(cross(as,float3(0.,0.,1.)));float3 Y=cross(X,as);float2 q=float2(dot(d,X),dot(d,Y))/.004720;float z=sqrt(max(1.-dot(q,q),0.));float3 n=normalize(X*q.x+Y*q.y-as*z);float li=saturate(dot(n,gs)*6.);float ko=nt.SampleLevel(sm,q*.045+float2(.31,.62),0.).x;s=s*(1.-saturate((1.03-am)/.06)*.0)+float3(1.,.95,.86)*(li+.012)*(.62+.38*smoothstep(.35,.65,ko))*yz.z*saturate((1.03-am)/.06)*up;}
if(d.z>.012){float R=6371000.;float b0=R*d.z;float t0=-b0+sqrt(b0*b0+2.*R*1000.);float t1=-b0+sqrt(b0*b0+2.*R*(1000.+1600.*(.30+.70*bl.w)));
float cz=-b0+sqrt(b0*b0+2.*R*8500.);float2 cp=float2(d.x,d.y)*cz;float ci=nt.SampleLevel(sm,float2(cp.x*.86+cp.y*.5,(-cp.x*.5+cp.y*.86)*3.2)*(1./52000.)+float2(bl.y,bl.z)*.6,0.).z;float ca=pow(smoothstep(.48,1.,ci),1.7)*.26*bl2.x*exp(-cz/120000.);s=lerp(s,float3(ir.x,ir.y,ir.z)*(.42+1.1*pow(saturate(mu*.5+.5),12.))+g*.6,ca);
if(bl.x>.01&&t0<75000.){t1=min(t1,t0+14000.);float dt=(t1-t0)/20.;float j=frac(52.9829189*frac(px.x*.06711056+px.y*.00583715)+fr*.618034);float tr=1.;float3 c=float3(0.,0.,0.);float3 L=normalize(float3(iy.x,iy.y,max(iy.z,.12)));float ml=dot(d,L);float ph=.55+1.35*pow(saturate(ml*.5+.5),7.)+2.2*pow(saturate(ml),60.);float3 ip=float3(ir.x,ir.y,ir.z);float td=0.;float tw=0.;
for(int i=0;i<20;i++){float t=t0+dt*(float(i)+j);float2 p=float2(cam.x,cam.y)*.01+float2(d.x,d.y)*t;float h=(d.z*t+t*t/(2.*R)-1000.)/1600.;if(h<0.||h>1.||tr<.02)continue;float y=B.yog(p,h,bl,1.);if(y<.004)continue;
float od=0.;for(int k=1;k<4;k++){float l=float(k*k)*75.;od+=B.yog(p+float2(L.x,L.y)*l,h+L.z*l/1600.,bl,0.)*float(2*k-1)*75.;}
float is_=exp(-od*.0085)*.80+exp(-od*.0016)*.20;float a=1.-exp(-y*dt*.0075);float3 e=ip*is_*ph*(.80+.45*y)+float3(ga.x,ga.y,ga.z)*(.50+.62*h)+float3(za.x,za.y,za.z)*(1.-h)*.42;c+=e*a*tr;td+=t*a*tr;tw+=a*tr;tr*=1.-a;}
if(tw>.001){float uz=exp(-(td/tw)/26000.);float3 cc=c/tw;s=lerp(s,lerp(g,cc,uz),(1.-tr)*saturate((d.z-.012)*40.));}}}
return max(s,float3(0.,0.,0.))*nit;'''
# yere düşen gölge: ışık işlevi, 0-1
GOLGE=BUL+'''float3 L=normalize(float3(iy.x,iy.y,max(iy.z,.10)));float2 p=float2(wp.x,wp.y)*.01+float2(L.x,L.y)/L.z*(1150.-wp.z*.01);float k=B.kume(p,bl);return lerp(1.,.20,smoothstep(.05,.60,k)*bl2.y);'''
# yüzeyler: gökten ve yerden gelen ışık, uzaklıkta ufkun rengine karışma. c: yüzeyin rengi; ga gök dolgusu, za yer yansıması; lt göğün haritası
# gece göz rengi ayırt etmez: ağaçlar gece yarısı da zümrüt yeşiliydi (ge2, 29 Aralık). Lamba ışığı ayrı yoldan gelir, onun rengi kalır
YUZ=HA+'''float3 v_=wp-cam;float uz_=length(v_);float T=exp(-uz_/bl2.z);float3 pd=normalize(float3(v_.x,v_.y,uz_*.016));float3 pus=lt.SampleLevel(sm,H.uv(pd),0.);float3 am=float3(ga.x,ga.y,ga.z)*(.55+.45*nw.z)+float3(za.x,za.y,za.z)*(.62-.38*nw.z);float3 ys_=float3(0.,0.,0.);c=lerp(c,dot(c,float3(.30,.59,.11))*float3(.90,1.,1.12),saturate(.62*ev.z+.22*bl2.w));
[branch]if(bl2.w>.004){float isl=bl2.w*(.30+.70*smoothstep(.10,.75,nw.z))*(ga.w>1.?smoothstep(ga.w*.7,ga.w,uz_):1.);c*=lerp(float3(1.,1.,1.),float3(.52,.54,.58),isl);
float gp_=GOLP;float go=gp_*smoothstep(.975,.998,nw.z)*smoothstep(.67,.83,nt.SampleLevel(sm,wp.xy*.00052,0.).x*.78+nt.SampleLevel(sm,wp.xy*.0031,0.).x*.22+bl2.w*.10)*(1.-.75*smoothstep(3500.,14000.,uz_))*(1.-saturate((c.y-max(c.x,c.z))*24.));float3 kn=normalize(lerp(nw,float3(0.,0.,1.),go*.9));float3 vn_=v_/max(uz_,1.);float nv_=saturate(-dot(vn_,kn));float3 rr_=vn_+2.*nv_*kn;
float hal=0.;if(yz.w>.01&&uz_<800.){float2 hp=wp.xy*.115;float2 hh=floor(hp);float2 hf=frac(hp)-.5;float hr=frac(sin(dot(hh,float2(127.1,311.7)))*43758.5453);float hz=frac(View.GameTime*1.6+hr);float hd=length(hf-(hr-.5)*.4);hal=smoothstep(.07,.0,abs(hd-hz*.34))*(1.-hz)*(1.-hz)*yz.w*go*(1.-uz_/800.);}
float fr_=.025+.975*pow(1.-nv_,5.);ys_=lt.SampleLevel(sm,H.uv(normalize(float3(rr_.x,rr_.y,max(rr_.z,.02)))),0.)*fr_*isl*lerp(.05+.25*gp_,1.,go)+hal*float3(ga.x,ga.y,ga.z)*.30;}'''

# yağmur: kamerayı saran küre; bakış ışını dört dik silindirle kesişir, sahne derinliğiyle örtülür (eski üssün M_EX_Yagis'ı, Florida'nın göğüyle aydınlanır). ga.w: çatı altında kuru yarıçap
YAGMUR='''float3 d=normalize(wp-cam);float yat=max(length(d.xy),.02);float az=atan2(d.y,d.x)*.1591549;float top=0.;float t=View.GameTime;float du=ga.w*.01;
[unroll]for(int i=0;i<4;i++){float R=i==0?1.1:i==1?3.2:i==2?8.5:22.;float s=R/yat;if(R<du)continue;float gor=smoothstep(s*100.-15.,s*100.+15.,Dz/max(dot(d,View.ViewForward),.05));if(gor<.01)continue;
float3 p=d*s;float N=i==0?64.:i==1?150.:i==2?330.:620.;float x=az*N+p.z*(.05+.10*gr.w)*N/(6.28*R);float hx=floor(x);float r1=frac(sin(dot(float2(hx,i*7.+1.),float2(127.1,311.7)))*43758.5453);
float hiz=8.2+r1*1.6;float boy=1.7+.5*i;float z=((p.z+cam.z*.01)+t*hiz)/boy+r1*13.;float hz=floor(z);float r2=frac(sin(dot(float2(hx+.5,hz),float2(269.5,183.3)))*43758.5453);float r3=frac(sin(dot(float2(hx+3.7,hz+9.),float2(113.5,271.9)))*43758.5453);
float2 u=float2(frac(x)-.2-.6*r2,frac(z)-.25-.5*r3);float g=2.*3.14159*R/N;float w=max(.0021,R*.00095);float k=smoothstep(w,0.,abs(u.x*g))*smoothstep(.5,0.,abs(u.y)*boy/(.16+.05*i))*.50;k*=step(r3,.30+.45*yz.w)*exp(-abs(p.z)/(R*5.));top+=k*gor;}
return top*(float3(ga.x,ga.y,ga.z)*1.25+float3(ir.x,ir.y,ir.z)*.10+.012*ev.z)*yz.w*17000.;'''
