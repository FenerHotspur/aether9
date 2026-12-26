# Arşivci Joan Hale (47): rehberin (41) bedeninden türetilir; yüzü, saçı ve elbisesi kendinindir. python3 Tools/a9_of_kadro.py  -> Ekip/Beden/Dokular/T_A9_47_{Yuz_BC,Tulum_BC,Yama}.png (depoya konmaz). Oyuna: Tools/a9_ao_kadro_kur.py (aok)
k=open('/home/claude/aether9/Tools/a9_ao_kadro.py',encoding='utf-8').read();i=k.index("YENI={");k=k[:i]+"YENI={'47':('41',[.120,.050,.028],(.95,0,.55,.85,.40))}\n"+k[k.index("k=open('/home/claude/aether9/Tools/a9_kadro_yuz.py'"):k.index("I,X=oku('T_A9_33_Tulum_BC.png')")]
exec(k)
for p in('Tulum_BC','Yama'):                                                 # elbise: haki yerine bordo; ten elleriyle aynıdır (a9_kadro_ten.py)
    I,X=oku('T_A9_41_%s.png'%p);J,Z=oku('T_A9_45_%s.png'%p);w=yum((np.abs(Z-X).max(2)-.05)/.05);L=X@np.float32((.3,.59,.11));yazd('T_A9_47_%s.png'%p,I,X*(1-w)+L[...,None]*np.float32((.60,.25,.27))*w);print(p,'boyanan %.2f'%w.mean())
