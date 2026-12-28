# UÇUŞ BAĞDAŞTIRICISI KONİSİ ve beşiği (Ağır Kurtarma 6. sahne; sahibin resimleri 04, 15). Yayımlanmış (NASA Saturn V basın kitleri): boy 8,53 m, üst çap 3,91 m, alt çap 6,60 m, 1.840 kg; alüminyum petek, sekiz levha.
# Kaldırma çerçevesi, kapak örtüleri ve beşik TASARIMDIR. İşaret yok, gerçek kurum amblemi yok.   python3 Tools/blender/a9_koni.py [bak] [cik]      -> AgirKurtarma/koni/SM_KN_{Koni,Besik}.fbx, A9_KN.json
import os,sys;_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_vh.py',encoding='utf-8').read();exec(_s[:_s.index('# ================================================= OMURGA')].replace('__file__',repr(_d+'/a9_vh.py')))
BO,R0,R1=8.53,3.30,1.955;rz=lambda z:R0+(R1-R0)*z/BO;MER=(0,0,4.)
L=[don('kn0',[(0,R0-.02),(0,R0+.045),(.10,R0+.045),(.12,rz(.12)+.004)]+[(z,rz(z)) for z in(1.,2.13,2.16,3.4,4.6,5.8,7.,8.2,BO-.12)]+[(BO-.10,R1+.05),(BO,R1+.05),(BO,R1-.02)],BE,96,'z'),don('kn1',[(BO-.004,R1),(BO-.05,1.2),(BO-.06,0)],'VH_Doseme',48,'z')]      # üst ağız branda ile kapalı
H=[]
for k in range(8):      # sekiz levha: ek şeridi, iki yanında perçin
    a=k*math.pi/4+math.pi/8;c,s=math.cos(a),math.sin(a);d=lambda z,t,e=.0:((rz(z)+e)*c-t*s,(rz(z)+e)*s+t*c,z)
    z0,z1=.14,BO-.14;L.append(bit('ks%d'%k,[d(z,t,e) for z in(z0,z1) for t,e in((-.055,.002),(-.055,.007),(.055,.007),(.055,.002))],[(0,1,5,4),(1,2,6,5),(2,3,7,6)],BE,duz=True));H+=[(d(z0,t,.007),d(z1,t,.007),(c,s,.15)) for t in(-.035,.035)]
for z in(2.145,):      # alttaki sabit, üstteki açılır levhaların ayrıldığı çember
    L.append(don('kc',[(z-.05,rz(z-.05)+.001),(z-.05,rz(z)+.016),(z+.05,rz(z)+.012),(z+.05,rz(z+.05)+.001)],TI,96,'z'))
L.append(percin('kp',H,.16,.0065,BE))
for k in range(4):      # kapaklar ve kırmızı koruyucu örtüler; menteşeler
    a=k*math.pi/2;c,s=math.cos(a),math.sin(a);f=lambda z,t,e:((rz(z)+e)*c-t*s,(rz(z)+e)*s+t*c,z)
    for z,w,h_,mt in((1.1,.42,.60,TI),(4.9,.24,.30,'VH_Kirmizi')): L.append(bit('kk%d%d'%(k,int(z)),[f(z+j*h_/2,i*w/2,e) for j in(-1,1) for i in(-1,1) for e in(.0,.022)],[(1,3,7,5),(0,1,5,4),(2,6,7,3),(4,5,7,6),(0,2,3,1)],mt,duz=True))
    L+=[kutu('km%d%d'%(k,q),(R0*0,0,0),(.001,.001,.001),TI) for q in()]
# kaldırma çerçevesi: haç, dört kulak, gergiler
for a in(math.pi/4,3*math.pi/4): c,s=math.cos(a),math.sin(a);L.append(boru('kh',[(-1.95*c,-1.95*s,BO+.10),(1.95*c,1.95*s,BO+.10)],.075,'VH_Sari',12))
for i in(-1,1):
    for j in(-1,1): L+=[kutu('kl',(i*1.32-.05,j*1.32-.09,BO+.10),(i*1.32+.05,j*1.32+.09,BO+.30),'VH_Sari',.02),boru('kv',[(i*1.39,j*1.39,BO+.10),(i*1.37,j*1.37,BO-.02)],.03,PO,8)]
L.append(don('kg',[(BO+.02,0),(BO+.02,.30),(BO+.19,.26),(BO+.19,0)],'VH_Sari',20,'z'));L.append(civata('kb',[((math.cos(q)*(R1+.03),math.sin(q)*(R1+.03),BO),(0,0,1)) for q in np.arange(40)*math.pi/20],.014,.012))
birles('Koni',L)
# beşik: 12 ayaklı çelik halka, lastik takozlar, dört kılavuz direk (tepesi beyaz-turuncu), üstünde hizalama oku
B=[don('b0',[(.42,R0-.22),(.42,R0+.22),(.56,R0+.22),(.56,R0-.22),(.42,R0-.22)],'VH_Sari',72,'z'),don('b1',[(.560,R0-.12),(.600,R0-.10),(.600,R0+.10),(.560,R0+.12)],'MP_Lastik',72,'z')]
for k in range(12):
    a=k*math.pi/6+math.pi/12;c,s=math.cos(a),math.sin(a);B+=[boru('ba',[((R0+u)*c,(R0+u)*s,z) for u,z in((0,.43),(0,.02))],.055,'VH_Sari',10),don('bp',[(0,0),(0,.16),(.022,.16),(.024,0)],PO,16,'z',((R0)*c,(R0)*s,0))]
    b=a+math.pi/6;B.append(boru('bg',[(R0*c,R0*s,.40),(R0*math.cos(b),R0*math.sin(b),.06)],.018,PO,6))
for k in range(4):
    a=k*math.pi/2+math.pi/4;c,s=math.cos(a),math.sin(a);r=R0+.50;B+=[boru('bd',[(r*c,r*s,0),(r*c,r*s,1.5),((r+.10)*c,(r+.10)*s,1.95)],.05,'VH_Sari',10),boru('bt',[((r+.10)*c,(r+.10)*s,1.95),((r+.14)*c,(r+.14)*s,2.16)],.052,TU,10),boru('bs',[(r*c,r*s,.49),((R0+.1)*c,(R0+.1)*s,.49)],.035,'VH_Sari',8)]
birles('Besik',B)
print('üçgen',{k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in PAR.items()})
if 'cik' in sys.argv:
    from a9_cikis import cikar
    CK=_d+'/../../Kaynak_Varliklar/Florida/AgirKurtarma/koni/';os.makedirs(CK,exist_ok=True);cikar(PAR,{'Koni':(['Koni'],(0,0,0),''),'Besik':(['Besik'],(0,0,0),'')},[],'KN',CK,'A9_KN.json',{},('MP_Cam',),14)
