# Apollo 1 kabini (alternatif tarih): palet, göstergeler, uyarı tablosu, etiketler -> T_AP_Atlas.png (RGBA 2048). Panel düzeni 1967 Block I'in yaklaşık görünüşüdür, birebir kopya değildir. Alfa kuralı a9_sz_doku ile aynı.
import os,sys,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_sz_doku.py'),encoding='utf-8').read();exec(_s.split("dik(0,0,N,N,'#5A6B62',.81)")[0]);dik(0,0,N,N,'#8E9290',.81)
PALET=dict(PANEL=('#7F8583',.5+.55/2),PANEL2=('#6B7170',.5+.6/2),KREM=('#B9B7A8',.5+.6/2),GRI=('#8F9391',.5+.55/2),KOYU=('#2C2E2F',.5+.55/2),ALU=('#B6B8B8',.18),ALUK=('#606466',.26),SIYAH=('#1A1A1A',.5+.4/2),LASTIK=('#242424',.5+.85/2),
 DUVAR=('#8B908D',.5+.7/2),DUVAR2=('#747A78',.5+.7/2),KUMAS=('#A9A697',.5+.95/2),KAYIS=('#C6BFA6',.5+.9/2),SARI=('#C79A22',.5+.45/2),KIRMIZI=('#A32C20',.5+.45/2),NAYLON=('#B79F76',.5+.9/2),TURUNCU=('#B4622A',.5+.5/2),BEYAZ=('#D9D7CC',.5+.5/2),BETA=('#D4D2C6',.5+.9/2),ZEMIN=('#5D6160',.5+.8/2),MAVI=('#3A5F7C',.5+.5/2),DIS=('#E8E6DC',.95),KABLO=('#8A8570',.5+.7/2))
PX={}
for i,(a,(r,p)) in enumerate(PALET.items()): x,y=1536+(i%16)*32,1984+(i//16)*32-32;dik(x,y,32,32,r,p);PX[a]=((x+16)/N,1-(y+16)/N)
exec('D=384\n'+_s.split('\nD=384\n')[1].split("kadran(0,")[0])
kadran(0,'CABIN','PSIA',['0','5','10','15','20','25','30'],5,[(-135,-54,'#A32C20'),(0,27,'#4E8E4A'),(63,135,'#A32C20')])
kadran(1,'SUIT','PSIA',['0','5','10','15','20'],5);kadran(2,'O2 FLOW','LB/HR',['0','.2','.4','.6','.8','1.0'],4,[(81,135,'#C79A22')])
x,y,R=yuz(3)
for i in range(60): a=math.radians(i*6-90);u=i%5==0;ciz([(x+math.cos(a)*R*(.80 if u else .88),y+math.sin(a)*R*(.80 if u else .88)),(x+math.cos(a)*R*.95,y+math.sin(a)*R*.95)],w=6 if u else 2.4)
for i in range(12): a=math.radians(i*30-90);yazi(str(i or 12),x+math.cos(a)*R*.64,y+math.sin(a)*R*.64,44)
yazi('EST',x,y+R*.30,24,ar=1)
kadran(4,'CABIN TEMP','°F',['40','60','80','100','120'],4,[(-34,34,'#4E8E4A')]);kadran(5,'AC VOLTS','V',['90','100','110','120','130'],4,[(0,68,'#4E8E4A')]);kadran(6,'DC VOLTS','V',['20','25','30','35','40','45'],5,[(0,81,'#4E8E4A')])
# yönelim küresi: üst açık gri, alt siyah, çizgiler
X,Y,W,H=1536,0,512,256;dik(X,Y,W,H//2,'#B9BBB8',.5+.45/2);dik(X,Y+H//2,W,H//2,'#1C1D1E',.5+.45/2);[ciz([(X+i*W/24,Y),(X+i*W/24,Y+H)],'#6C6F6E',1.4) for i in range(25)];[ciz([(X,Y+i*H/12),(X+W,Y+i*H/12)],'#6C6F6E',1.4) for i in range(13)];[yazi('%d'%(i*3),X+i*W/12+6,Y+H/2-9,13,'#1C1D1E') for i in range(12)]
LAMBA=['CABIN PRESS','AC BUS 2','O2 FLOW HI','SUIT COMP','MAIN BUS A','MAIN BUS B','CREW ALERT','HATCH'];LP=[]
for i,t in enumerate(LAMBA):
    x,y=1536+(i%2)*256,272+(i//2)*100;dik(x,y,252,96,'#CFC9B4',.5+.5/2);yazi(t,x+126,y+48,31,'#1C1B18',ar=1);LP.append((x,y,252,96))
exec(_s[_s.index('def levha('):_s.index('P_={}')].replace("r='#59675F'","r='#3A3D3D'"));P_={}
for n,(x,y,w,h,L,o) in dict(HATCH_ESKI=(0,784,512,96,['INNER HATCH  RELEASE'],{}),HATCH_YENI=(0,884,512,96,['PUMP TO OPEN   →'],dict(r='#A32C20')),PRESS=(0,984,512,96,['PRESSURE EQUALIZE'],{}),COMM=(516,784,300,96,['COMM'],{}),LIGHT=(516,884,300,96,['LIGHTING'],{}),ECS=(516,984,300,96,['SUIT CIRCUIT'],{}),SCS=(820,784,420,96,['STABILIZATION'],{}),SPS=(820,884,420,96,['SERVICE PROP'],{}),EPS=(820,984,420,96,['ELECTRICAL POWER'],{}),RCS=(1244,784,288,96,['RCS CMD'],{}),CAUTION=(0,1084,900,80,['CAUTION / WARNING'],dict(r='#2C2E2F')),YAY=(0,1170,900,80,['GAS COUNTERBALANCE   DO NOT DISASSEMBLE'],dict(r='#C79A22',t='#1C1B18',b=26))).items(): levha(x,y,w,h,L,**o);P_[n]=(x,y,w,h)
CX,CY=1244,884;dik(CX,CY,288,380,'#DAD3BC',.97);yazi('PLUGS-OUT TEST',CX+144,CY+26,24,'#26241F',ar=2)
for i,t in enumerate(['1  SUIT LOOP CHECK','2  COMM CHECK','3  CABIN PRESS 16','4  POWER TRANSFER','5  HOLD  T-10','6  SIM LIFTOFF','','EGRESS:','   LEFT  CENTER  RIGHT']): yazi(t,CX+16,CY+66+i*34,20,'#26241F',o=0)
YK=dict(PALET=PX,N=N,D=D,LAMBA=LP,PLAKA=P_,KURE=(X,Y,W,H),LISTE=(CX,CY,288,380))
if __name__=='__main__': exec(_s.split("if __name__=='__main__':\n")[1].replace('\n    ','\n').strip().replace('Soyuz/Doku/T_SZ_','Apollo/Doku/T_AP_').replace('sz_atlas','ap_atlas'))
