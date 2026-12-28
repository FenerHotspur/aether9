# Kurucu betiği güvenle çalıştırır: betik düşerse editör açık kalıp sıradaki işleri bekletmez, hatayı yazar ve kapanır.   py Tools/a9_kos.py a9_so_kur.py
import sys,os,json,traceback,unreal
KOP_=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());KOS_=sys.argv[1]
try:
    sys.argv=[KOP_+'Tools/'+KOS_]+sys.argv[2:];__file__=KOP_+'Tools/'+KOS_;exec(compile(open(__file__,encoding='utf-8').read(),KOS_,'exec'),globals())
except SystemExit: pass
except BaseException:
    h=traceback.format_exc();unreal.log_error('[A9] BETIK DUSTU '+KOS_+'\n'+h)
    open(KOP_+'Saved/A9_Dustu.txt','a',encoding='utf-8').write(KOS_+'\n'+h+'\n')
    with open(KOP_+'Saved/A9_Gece.txt','a') as f: f.write('BETIK DUSTU '+KOS_+' '+h.strip().splitlines()[-1][:160]+'\n')
    unreal.SystemLibrary.quit_editor()
