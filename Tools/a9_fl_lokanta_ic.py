# COUNTDOWN DINER'IN İÇİ, yeni harita: a9_ln_oda.py'nin (eski haritanın lokantası, korunur) aynısı; dokunulan parçaları ayrı -> Kaynak_Varliklar/Florida/Lokanta/T_LL_Esya.png, /tmp/t/ll.blend, parca.json
#   python3 Tools/a9_fl_lokanta_ic.py;  python3 Tools/a9_oda_pisir.py ll pisir 48
import json,os
R0='/home/claude/aether9/';S_=open(R0+'Tools/a9_ln_oda.py',encoding='utf-8').read();KL=R0+'Kaynak_Varliklar/Florida/Lokanta/'
def dg(a,b,n=1):
    global S_
    if a not in S_: raise SystemExit('YOK: '+a[:90])
    S_=S_.replace(a,b) if n==0 else S_.replace(a,b,n)
dg('.replace("Paket/Bar/","Paket/Lokanta/").replace("T_BA_Esya","T_LN_Esya")','.replace("Paket/Bar/","Florida/Lokanta/").replace("T_BA_Esya","T_LL_Esya")')
dg('"SM_LN_Oda").replace("M_AO_Esya","M_LN_Esya").replace("/tmp/t/ao.blend","/tmp/t/ln.blend")','"SM_LL_Oda").replace("M_AO_Esya","M_LL_Esya").replace("/tmp/t/ao.blend","/tmp/t/ll.blend").replace("l=me.uv_layers.new(name=\'UV0\')","at=me.attributes.new(\'parca\',\'INT\',\'FACE\');pn=np.zeros(len(F),np.int32);[pn.__setitem__(slice(*p[\'yuz\']),i+1) for i,p in enumerate(PR)];at.data.foreach_set(\'value\',pn);l=me.uv_layers.new(name=\'UV0\')")')
dg("/tmp/t/ln_isik.json","/tmp/t/ll_isik.json")
# hareketli parçalar (a9_ye_ev.py'deki düzen)
i=S_.index("# ---- kabuk: taban");S_=S_[:i]+"""
PR=[]
def dunya(p,X,Y,Z,a): r=don(a)@np.array(p,float);return [float(r[0]+X),float(r[1]+Y),float(r[2]+Z)]
def par(ad,tur,X,Y,Z,a,m,e,mik,fn,**k):
    f0=len(F);yer(fn,X,Y,Z,a);PR.append(dict(ad=ad,tur=tur,yuz=[f0,len(F)],m=dunya(m,X,Y,Z,a),e=dunya(e,0,0,0,a),mik=mik,**k))
"""+S_[i:]
# kapı kanadı artık gerçekten açılır (SM_FL_LnKapi): odadaki durağan kanat çıkar, çıkış yazısı kalır
i=S_.index("for x_ in(-.44,.44): ku((DK+x_");j=S_.index("res('cikis'",i);S_=S_[:i]+S_[j:]
# tabureler: gövde yerinde, minder parça; oturan tezgâha döner
dg("tor((0,0,.64),(0,0,1),[(0,.175,'celik'),(.05,.185,'celik'),(.052,.180),(.10,.175),(.118,.13),(.122,.002)],'deri',24)","0")
dg("for x in TB: yer(tabure_,x,.20)","for i_,x in enumerate(TB): yer(tabure_,x,.20);par('Tabure%d'%i_,'Koltuk',x,.20,0,0.,(0,0,.64),(0,1,0),0,lambda:tor((0,0,.64),(0,0,1),[(0,.175,'celik'),(.05,.185,'celik'),(.052,.180),(.10,.175),(.118,.13),(.122,.002)],'deri',24))")
# bölmelerin minderi
dg("ku((x+yon*.02,ym,.44),(.52,L,.12),'deri');ku((x-yon*.22","par('Bolme%d'%len([p for p in PR if p['ad'][:5]=='Bolme']),'Koltuk',x,ym,0,0.,(0,0,.44),(yon,0,0),0,lambda:ku((yon*.02,0,.44),(.52,L,.12),'deri'));ku((x-yon*.22")
# yazar kasa: üst gövde durağan, altında çekmece
dg("ku((3.02,.95,1.14),(.36,.38,.22),'gri')","ku((3.02,.95,1.20),(.36,.38,.10),'gri');[ku((3.02+s_*.17,.95,1.09),(.02,.38,.12),'gri') for s_ in(1,-1)];ku((3.02,.95,1.035),(.36,.38,.01),'gri');par('Kasa','Cekmece',3.02,.95,1.09,0.,(0,0,0),(0,-1,0),.24,lambda:(ku((0,-.185,0),(.31,.012,.10),'gri'),ku((0,.0,-.045),(.31,.36,.008),'gri'),[ku((s_*.151,0,-.01),(.008,.36,.07),'gri') for s_ in(1,-1)],ku((0,.18,-.01),(.31,.008,.07),'gri'),[ku((x_,-.09,-.02),(.006,.17,.05),'siyah') for x_ in(-.075,0,.075)],[ku((x_,.08,-.036),(.055,.13,.008),'kagit') for x_ in(-.11,-.037,.037,.11)],tor((0,-.192,0),(0,-1,0),[(0,.012),(.012,.012),(.013,.001)],'pirinc',10)))")
# müzik kutusu: basılan düğmeler; çalınca içi canlanır
dg("yer(kutu_,MX_,MY_,0,math.pi/2)","yer(kutu_,MX_,MY_,0,math.pi/2);par('Plak','Plak',MX_,MY_,0,math.pi/2,(0,.31,.90),(0,1,0),0,lambda:[ku((-.27+.06*i,.365,.835),(.034,.016,.020),'beyaz' if i%2 else 'kirmizi') for i in range(10)])")
# kumbaralı telefonun ahizesi
dg("boru([(.115,.19,1.47),(.115,.205,1.38),(.115,.19,1.29)],.018,'siyah',8);[tor((.115,.175,z),(0,1,0),[(0,.030),(.035,.028),(.036,.001)],'siyah',12) for z in(1.475,1.285)]","0")
dg("yer(ankes,HX,1.15,0,math.pi/2);","yer(ankes,HX,1.15,0,math.pi/2);par('Telefon','Telefon',HX,1.15,0,math.pi/2,(.115,.17,1.38),(1,0,0),-24,lambda:(boru([(.115,.19,1.47),(.115,.205,1.38),(.115,.19,1.29)],.018,'siyah',8),[tor((.115,.175,z),(0,1,0),[(0,.030),(.035,.028),(.036,.001)],'siyah',12) for z in(1.475,1.285)]));")
# ışık düğmesi: kapının içeriden sağında
i=S_.index("print('köşe'");S_=S_[:i]+"ku((1.90,-HY+.006,1.22),(.075,.012,.12),'beyaz');par('LmbSalon','Lamba',1.90,-HY+.012,1.22,0.,(0,0,0),(1,0,0),34,lambda:ku((0,.006,0),(.012,.016,.028),'beyaz'),oda=0)\nfor p_ in PR: p_['e']=[round(v,5) for v in p_['e']]\njson.dump(PR,open('%sparca.json','w'),indent=0)\n"%KL+S_[i:]
if 'import json' not in S_: S_='import json\n'+S_
exec(compile(S_,'ll','exec'))
