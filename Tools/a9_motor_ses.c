/* Aether9 - engine sound from the working cycle of the engine, cylinder by cylinder (interior, driver's ear).
 * gcc -O3 -march=native -ffast-math a9_motor_ses.c -lm -o motor ; ./motor <engine 0 six,1 V8,2 diesel> <mode> <rpm> <load> <cycles> out.f32
 * mode 0: seamless loop of <cycles> engine cycles; mode 1: starter, catch, flare, idle; mode 2: switch off, run down.
 * Pressure: compression p V^1.32, Wiebe heat release, choked/unchoked blowdown through the valve. Pipes: delay lines
 * with a reflecting open end and muffler volumes. Block, body and valve gear: modal resonators struck by those forces. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define SR 96000.0
#define MAXD 4096
typedef struct {const char*n;int cyl;double fire[8];int bank[8];double vd,cr,runner[2],pipe,tail,idle;int diesel;double gearT;} Eng;
static const Eng E[3]={
 {"six",6,{0,480,240,600,120,360},{0,0,0,0,0,0},0.00066,9.0,{.55,.55},2.6,1.1,700,0,34},
 {"v8",8,{0,90,180,270,360,450,540,630},{0,1,1,0,1,0,0,1},0.00080,8.0,{.62,.74},3.4,1.4,600,0,42},   /* cross-plane: uneven pulses per bank */
 {"diesel",6,{0,480,240,600,120,360},{0,0,0,0,0,0},0.00210,16.5,{.70,.70},2.2,0.9,600,1,56}};
static unsigned long long rs=88172645463325252ULL;
static double rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (double)(rs>>11)/9007199254740992.0*2-1;}
typedef struct{double b[MAXD];int n,w;}Dl; static double dl(Dl*d,double x){double y=d->b[d->w];d->b[d->w]=x;if(++d->w>=d->n)d->w=0;return y;}
static void dn(Dl*d,double s){memset(d,0,sizeof*d);d->n=(int)(s*SR);if(d->n<2)d->n=2;if(d->n>MAXD)d->n=MAXD;}
typedef struct{double a1,a2,g,y1,y2;}Md; static void mi(Md*m,double f,double t60,double g){double r=pow(.001,1/(t60*SR)),w=2*M_PI*f/SR;m->a1=2*r*cos(w);m->a2=-r*r;m->g=g*sin(w);m->y1=m->y2=0;}
static double mt(Md*m,double x){double y=m->a1*m->y1+m->a2*m->y2+m->g*x;m->y2=m->y1;m->y1=y;return y;}
static double lp(double*s,double x,double f){double a=1-exp(-2*M_PI*f/SR);*s+=a*(x-*s);return *s;}
int main(int c,char**v){
 const Eng*e=&E[atoi(v[1])];int mode=atoi(v[2]);double rpm0=atof(v[3]),load0=atof(v[4]);int cyc=atoi(v[5]);rs+=(unsigned)(rpm0*7+load0*1000+mode*77+e->cyl);
 long L=(long)(cyc*120.0/rpm0*SR/2+.5)*2,warm=mode?0:L,fade=(long)(2*120.0/rpm0*SR),N;double dth0=mode?0:cyc*720.0/L;
 if(mode==0)N=warm+L+fade;else N=(long)((mode==1?3.4:1.9)*SR);
 const int C=8;float*o=calloc(N*C,sizeof(float));   /* exhaust, body, intake, block, valve gear, air, gears+fan, starter */
 double cs=560,ca=345;                                   /* m/s in hot exhaust, in intake air */
 Dl rf[2],rb[2],pf,pb,tf,tb,in_f,in_b;for(int i=0;i<2;i++){dn(&rf[i],e->runner[i]/cs);dn(&rb[i],e->runner[i]/cs);}
 dn(&pf,e->pipe/cs);dn(&pb,e->pipe/cs);dn(&tf,e->tail/480);dn(&tb,e->tail/480);dn(&in_f,.42/ca);dn(&in_b,.42/ca);
 Md blk[7],val[5],bod[8],stm[3];
 double bf[7]={410,690,980,1460,2050,2900,4100};for(int i=0;i<7;i++)mi(&blk[i],bf[i]*(e->diesel?.86:1),.016+.010/(i+1),1.0/(1+.35*i));
 double vf[5]={1850,2700,3650,5200,7400};for(int i=0;i<5;i++)mi(&val[i],vf[i],.007+.004*(i==1),1.0/(1+.3*i));
 double df[8]={38,57,83,118,167,236,318,455};for(int i=0;i<8;i++)mi(&bod[i],df[i]*(e->cyl==8?.88:1),.030-.002*i,1.0/(1+.18*i));
 for(int i=0;i<3;i++)mi(&stm[i],(double[]){1250,2300,3900}[i],.01,1);
 double P[8],q[8],cf[8],tick[16],lastp[8],mv=0,mv2=0;for(int i=0;i<8;i++){P[i]=1;q[i]=1;cf[i]=1+.05*rnd();lastp[i]=1;}
 for(int i=0;i<16;i++)tick[i]=.7+.3*rnd();
 double th=0,s1=0,s2=0,s3=0,s4=0,s5=0,s6=0,s7=0,s8=0,s9=0,dc=0,fan=0,rpm=mode==1?0:rpm0,catchT=1.05,mf=0,prevT=0;int nc=e->cyl;
 double A=.0011*(e->vd/.00066);
 for(long t=0;t<N;t++){
  double sec=t/SR,load=load0,fire=1,crank=0;
  if(mode==1){ /* starter turns the crank ~190 rpm, slowed by each compression; the first cylinders catch one after another */
   if(sec<catchT){double tgt=e->diesel?170:195;rpm+=(tgt*(1+.30*sin(th*M_PI/180*nc/2.0))*(sec>.06)-rpm)*(1-exp(-1/(SR*.03)));fire=sec>catchT-.22?.45:0;crank=sec>.05;load=.35;}
   else {double u=sec-catchT,tg=rpm0*(1+.95*exp(-pow((u-.42)/.34,2)));rpm+=(tg-rpm)*(1-exp(-1/(SR*.13)));fire=u<.25?.7:1;crank=u<.10;load=.18+.5*exp(-u*3);} }
  if(mode==2){double cut=.10;if(sec>cut){fire=0;rpm-=(rpm0/.85+rpm0*.25*sin(th*M_PI/180*nc/2.0))/SR;if(rpm<0)rpm=0;}load=.12;}
  double d=mode?rpm*6/SR:dth0;double old=th;th+=d;
  double ex[2]={0,0},in=0,kn=0,tq=0,vt=0,lift=0;
  double thr=e->diesel?1.0:.30+.70*load;                 /* manifold pressure, bar: closed throttle ~.3 */
  for(int k=0;k<nc;k++){
   double a=fmod(th-e->fire[k]+1440,720),pa=fmod(old-e->fire[k]+1440,720);
   if(a<pa){double var=e->diesel?.03:(.05+.13*(1-load)*(rpm<1000));q[k]=fire*cf[k]*(1+var*rnd());if(mode&&fire<1&&rnd()>0&&fire<.8)q[k]*=.15;}
   double V=1/(e->cr-1)+.5*(1-cos(a*M_PI/180)+.14*(1-cos(2*a*M_PI/180))); double pa_V=1/(e->cr-1)+.5*(1-cos(pa*M_PI/180)+.14*(1-cos(2*pa*M_PI/180)));
   /* a=0: TDC firing; exhaust 130..375; intake 345..585; compression to 720 */
   double p=P[k]*pow(pa_V/V,1.32);
   double st=e->diesel?4:-18,du=e->diesel?46:58,x=a>360?a-720:a,px=x-d;
   if(x>st&&x<st+du){double z=(x-st)/du,z0=fmax((px-st)/du,0);double w=e->diesel?1.2:2.2;double dq=exp(-5*pow(z0,w))-exp(-5*pow(z,w));
     double heat=(e->diesel?(.25+1.75*load)*3.1:thr*7.2)*q[k];
     if(e->diesel){double pre=z<.10?(1-cos(2*M_PI*z/.10))*.5*d*.13*(1.15-.4*load):0;dq=dq*.72+pre;}
     p+=heat*dq*.32/V*1.0;}
   if(a>128&&a<378){double l=pow(sin(M_PI*(a-128)/250),1.4);double dp=p-1.03;double fl=l*(dp>0?(p>1.9?p*.58:sqrt(fmax(dp*p,0))*.62):-sqrt(-dp)*.5);
     p-=fl*A*3300/(V*SR*.012)*.12;if(p<.9&&a<340)p=.9;ex[e->bank[k]]+=fl*(1+.10*rnd()*fmin(fabs(fl),1.5));lift+=fabs(fl);}
   if(a>345&&a<588){double l=pow(sin(M_PI*(a-345)/243),1.3);double dp=thr-p;p+=dp*l*(1-exp(-900/SR));double vp=sin(a*M_PI/180);in+=l*fmax(vp,0)*(.35+.65*thr)*(rpm/2600)+l*dp*.22;}
   if(p<.12)p=.12;if(p>120)p=120;
   kn+=(p-lastp[k])*(e->diesel?1:.55);lastp[k]=p;P[k]=p;
   tq+=(p-1)*sin(a*M_PI/180)*(1+.25*cos(a*M_PI/180));
   /* valve closings and lash: four small blows per cylinder and cycle */
   double ev[4]={128,378,345,588};for(int j=0;j<4;j++)if(pa<ev[j]&&a>=ev[j]&&a-pa<90)vt+=tick[(k*2+(j>1))&15]*(j&1?1:.45)*(1+.25*rnd());
  }
  /* exhaust: runners -> collector -> pipe -> muffler (two volumes) -> tail pipe */
  double col=0,back=dl(&pb,s9);double y[2];int nb=e->bank[1]||e->cyl==8?2:1;
  for(int b=0;b<nb;b++){double r=dl(&rb[b],mf);y[b]=dl(&rf[b],ex[b]*.5+r*.72);col+=y[b];}
  col/=nb;mf=lp(&s1,-.42*col+.5*back,5200);
  double pi=dl(&pf,lp(&s2,col*.8-.2*back,4200));
  double m1=lp(&s3,pi,760),m2=lp(&s4,m1,1100);double leak=pi-lp(&s5,pi,900);
  s9=.35*pi-.25*m1;                                       /* what the muffler sends back */
  double tl=dl(&tf,m2*1.6+leak*.12+.0);double te=dl(&tb,-.82*lp(&s6,tl,2600));double tail=tl+te*.6;
  double hiss=lp(&s7,rnd(),3400)*lift*.035;
  dc+=(tail-dc)*(2*M_PI*14/SR);double exo=tail-dc;
  /* intake: open carburettor under the engine cover, quarter-wave neck */
  double ir=dl(&in_b,-.70*in_f.b[in_f.w]);double ia=dl(&in_f,in+ir*.55);double iy=lp(&s8,ia,1500);double id=iy-prevT;prevT+=id*(2*M_PI*30/SR);
  double turb=rnd()*fabs(in)*.05;
  /* structure: pressure rise strikes the block, torque ripple shakes the body */
  double bk=0;for(int i=0;i<7;i++)bk+=mt(&blk[i],kn);
  double va=0;for(int i=0;i<5;i++)va+=mt(&val[i],vt*(.35+.65*sqrt(rpm/2500)));
  mv+=(tq-mv)*(2*M_PI*8/SR);double rip=lp(&mv2,tq-mv,260);double bo=0;for(int i=0;i<8;i++)bo+=mt(&bod[i],rip+exo*2.0);
  /* gears and fan */
  double g=sin(th*M_PI/180*e->gearT)*(.5+.5*load)+.4*sin(2*th*M_PI/180*e->gearT+.7);
  double fn=lp(&fan,rnd(),700)*pow(rpm/2200,1.6)*(1+.5*sin(th*M_PI/180*4));
  double sm=0;if(crank){double w=fmod(th*133/9.0,360)*M_PI/180;double hit=pow(.5+.5*sin(w*1),6);sm=.5*mt(&stm[0],hit*(.6+.3*rnd()))+.4*mt(&stm[1],hit*(1+.4*rnd()))+.3*mt(&stm[2],rnd()*hit)+.10*sin(sec*2*M_PI*rpm*133/9/60.*1.0);}
  else for(int i=0;i<3;i++)mt(&stm[i],0);
    double w=1;if(mode==1&&sec<.012)w=sec/.012;if(mode==2)w=fmin(1,(1.9-sec)/.25);
  double ch[8]={exo,bo,id,bk,va,turb*(.4+load)+hiss,g*.12+fn,sm};for(int i=0;i<C;i++)o[t*C+i]=(float)(ch[i]*w);
 }
 FILE*f=fopen(v[6],"wb");
 if(mode==0){for(long i=0;i<fade;i++){double w=.5-.5*cos(M_PI*i/fade);for(int k=0;k<C;k++)o[(warm+i)*C+k]=o[(warm+i)*C+k]*w+o[(warm+L+i)*C+k]*(1-w);}fwrite(o+warm*C,4,L*C,f);}
 else fwrite(o,4,N*C,f);
 fclose(f);return 0;}
