# YÜRÜYÜŞ PAKETİNDEN ÖRNEK (Epic, Game Animation Sample 5.8; sahip 29 Aralık 03:56 "INDIR"; F:\Aether9_Hareket). Seçilen hareketlerin kemik yerleri 30 kare/sn okunur, laptopta kalır; depoya ve oyunun içine paketin kendisi girmez.
#   UnrealEditor-Cmd.exe F:\Aether9_Hareket\GameAnimationSample.uproject -run=pythonscript -script=<bu dosya>      -> Aether9\Saved\hareket\*.a9k + liste.json
import unreal,json,os,struct,traceback
C='C:/Users/Fener/Documents/Projelerim/Oyunlarim/Aether9/Saved/hareket/';os.makedirs(C,exist_ok=True);R=dict(hata=[],anim=[])
K='/Game/Characters/UEFN_Mannequin/Animations/'
AD=['Idle/M_Relaxed_Stand_Idle_Loop']+['Idle/M_Relaxed_Stand_Idle_Break_v%02d'%i for i in range(1,13)]+['Idle/M_Relaxed_Stand_Turn_%s_%s'%(a,y) for a in('045','090','180') for y in 'LR']
AD+=['Walk/M_Relaxed_Walk_Loop_F','Walk/M_Relaxed_Walk_Slope_up_Loop_F','Walk/M_Relaxed_Walk_Slope_down_Loop_F']+['Walk/M_Relaxed_Walk_%s_%sfoot'%(a,y) for a in('Start_F','Stop_F','Turn_090_L','Turn_090_R','Turn_180_L','Turn_180_R') for y in 'LR']
AD+=['LookAtPOI/LookAtPOI_test_relaxed_gesture_agree_v2','LookAtPOI/LookAtPOI_test_relaxed_gesture_disagree_v2','LookAtPOI/LookAtPOI_test_relaxed_gesture_come_on_in']
A=unreal.AnimPoseExtensions;W=unreal.AnimPoseSpaces.WORLD
def f7(t): p,q=t.translation,t.rotation;return(p.x,p.y,p.z,q.x,q.y,q.z,q.w)
try:
    for ad in AD:
        n=ad.rsplit('/',1)[1];s=unreal.load_asset(K+ad)
        if not s: R['hata'].append('yok '+ad);continue
        try:
            o=unreal.AnimPoseEvaluationOptions();o.set_editor_property('evaluation_type',unreal.AnimDataEvalType.RAW)
            sn=s.get_play_length();N=max(2,int(round(sn*30))+1);p=A.get_anim_pose_at_time(s,0.,o);B=[str(b) for b in A.get_bone_names(p)]
            B=[b for b in B if not b.startswith(('ik_','VB'))][:120];ref=[f7(A.get_ref_bone_pose(p,b,W)) for b in B];D=[]
            for i in range(N):
                p=A.get_anim_pose_at_time(s,min(sn,i/30.),o);D+=[f7(A.get_bone_pose(p,b,W)) for b in B]
            h=json.dumps(dict(ad=n,kemik=B,kare=N,sn=sn)).encode()
            with open(C+n+'.a9k','wb') as f: f.write(struct.pack('<I',len(h))+h);[f.write(struct.pack('<7f',*v)) for v in ref+D]
            R['anim'].append([n,N,round(sn,2),len(B),[round(x) for x in D[0][:3]],[round(x) for x in D[-len(B)][:3]]])
        except Exception: R['hata'].append(ad+' '+traceback.format_exc()[-500:])
        json.dump(R,open(C+'liste.json','w'),indent=0)
except Exception: R['hata'].append(traceback.format_exc()[-900:])
R['bitti']=True;json.dump(R,open(C+'liste.json','w'),indent=0)
