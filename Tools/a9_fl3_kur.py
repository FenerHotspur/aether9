# 3 x 3 KM YENİ ŞEHİR (sahip, 28 Aralık 2026 04:00). a9_fl_kur.py ile aynı kurucu; yalnız arazi, zemin maskesi, çevre ve halkadaki yollar büyür. Ev, lokanta, yollar ve kasaba aynı koordinatta kalır.
#   UnrealEditor.exe Aether9.uproject -ExecCmds="py C:/.../Tools/a9_fl3_kur.py"      Rapor: Saved/A9_FL3_Kur.json      Harita: /Game/Florida/UcKm/Harita/L_A9_Florida_3km
# 2 x 2 km harita (/Game/Florida/Maps/L_A9_Florida) açılmaz ve değişmez: yenisi sınanana kadar oyun onu kullanır.
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_s=open(_p+'Tools/a9_fl_kur.py',encoding='utf-8').read()
def deg(a,b):
    global _s
    if a not in _s: raise RuntimeError('a9_fl_kur.py degismis: '+a[:70])
    _s=_s.replace(a,b)
deg("'A9_FL_Kur'","'A9_FL3_Kur'");deg("'/Game/Florida/Maps/L_A9_Florida'","'/Game/Florida/UcKm/Harita/L_A9_Florida_3km'");deg("AH='arazi_kasaba.r16'","AH='arazi_3km_rampa.r16'")
deg("iceri(KF+('T_FL_Zemin_Yollu.png' if YOLLU else 'T_FL_Zemin.png'),'Textures','T_FL_Zemin')","iceri(KF+'T_FL3_Zemin_Rampa.png','UcKm/Zemin','T_FL3_Zemin')");deg("compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=2048,address_x","compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=4096,address_x")
deg("MatF('M_FL_Zemin','Materials')","MatF('M_FL3_Zemin','UcKm/Zemin')");deg("(wp.xy*.01-float2(-700.,-1500.))/2017.","(wp.xy*.01-float2(-1150.,-1700.))/3025.");deg("max(float2(-700.,-1500.)-p,p-float2(1316.,516.))","max(float2(-1150.,-1700.)-p,p-float2(1874.,1324.))")
deg("cmd('a9.FlArazi %s%s 2017 -70000 -150000 15","cmd('a9.FlArazi %s%s 3025 -115000 -170000 15");deg("cmd('a9.FlArazi %scevre.r16 1009 %d %d 15","cmd('a9.FlArazi %scevre_3km.r16 1009 %d %d 15");deg("-70000-404*1008,-150000-404*1008","-115000-354*1008,-170000-354*1008")
deg("2*(int(round(y+1500))*2017+int(round(x+700)))","2*(int(round(y+1700))*3025+int(round(x+1150)))");deg("j_.load(open(KF+'yol_yer.json'))","{**j_.load(open(KF+'yol_yer.json')),**j_.load(open(KF+'yol3_yer.json'))}")
deg("iceri(KF+'Yol/%s.fbx'%ad,'Yol',ad)","iceri(KF+('Yol3/%s.fbx' if 'FL3' in ad else 'Yol/%s.fbx')%ad,'Yol',ad)");deg("D.get('en',65)","D.get('en',145)")
exec(compile(open(_p+'Tools/a9_fl_ot_ek.py',encoding='utf-8').read(),'a9_fl_ot_ek','exec'),globals());deg("@adim('Zemin malzemesi')","KLB='Bitki';ot_kur()\n@adim('Zemin malzemesi')")
exec(compile(_s,'a9_fl3_kur_ic','exec'),globals())
