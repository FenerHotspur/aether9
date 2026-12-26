# Arşivci Joan Hale (47) ve danışmadaki Ruth (48): rehberin (41) bedeninden türetilir; yüzleri, saçları ve elbiseleri kendilerinindir. python3 Tools/a9_of_kadro.py  -> Ekip/Beden/Dokular/T_A9_4{7,8}_{Yuz_BC,Tulum_BC,Yama}.png (depoya konmaz). Oyuna: Tools/a9_ao_kadro_kur.py (aok)
k=open('/home/claude/aether9/Tools/a9_ao_kadro.py',encoding='utf-8').read();i=k.index("YENI={");k=k[:i]+"YENI={'47':('41',[.120,.050,.028],(.95,0,.55,.85,.40)),'48':('41',[.014,.011,.010],(1.05,0,.10,.55,.30)),'49':('33',[.115,.085,.060],(1.3,.55,.05,.9,.75))}\n"+k[k.index("k=open('/home/claude/aether9/Tools/a9_kadro_yuz.py'"):k.index("I,X=oku('T_A9_33_Tulum_BC.png')")]
exec(k)
for no,renk in(('47',(.60,.25,.27)),('48',(.30,.52,.44))):
    for p in('Tulum_BC','Yama'):                                             # elbise: haki yerine bordo, petrol yeşili; ten elleriyle aynıdır (a9_kadro_ten.py)
        I,X=oku('T_A9_41_%s.png'%p);J,Z=oku('T_A9_45_%s.png'%p);w=yum((np.abs(Z-X).max(2)-.05)/.05);L=X@np.float32((.3,.59,.11));yazd('T_A9_%s_%s.png'%(no,p),I,X*(1-w)+L[...,None]*np.float32(renk)*w);print(no,p,'boyanan %.2f'%w.mean())

I,X=oku('T_A9_33_Tulum_BC.png');l=X.mean(2);kr=X.max(2)-X.min(2);w=yum((l-.42)/.12)*yum((.11-kr)/.04);yazd('T_A9_49_Tulum_BC.png',I,X*(1-w)+X*np.float32((.46,.20,.19))*w);print('49 gömlek %.2f'%w.mean())      # 49: barmen Walt, bordo gömlek
