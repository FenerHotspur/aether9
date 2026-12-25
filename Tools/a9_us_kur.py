# Ay üssü varlık hattı: malzemeler, modeller, telsiz. Tekrar çalıştırılabilir. Rapor: Saved/A9_US_Kur.json
# UnrealEditor-Cmd ... -ExecutePythonScript=Tools/a9_us_kur.py
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0]);exec('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_US_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Moonbase/';KM=P+'Kaynak_Varliklar/Moonbase/Modeller/'
YANSI_GUC=1.8;exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/a9_yansima.py',encoding='utf-8').read())   # odaların lamba ve oda yansıması
@adim('Us malzemeleri')
def _():
    # basılan kabuk: Kesim = basılan katman (kesirli). Son kordon hâlâ sıcaktır (Sicak).
    m=Mat('M_MB_Baski','Materials',blend_mode=unreal.BlendMode.BLEND_MASKED);uv=m.n('TextureCoordinate');lp=m.n('LocalPosition') if hasattr(unreal,'MaterialExpressionLocalPosition') else m.n('WorldPosition')
    K=m.sp('Kesim',9999);SI=m.sp('Sicak',0);KD='float y=1.-uv.y;float s=floor(y)+saturate(uv.x);'
    m.cik(m.h(GUR+KD+'float a=q.b(lp*.035),b=q.n(lp*.9),d=q.n(lp*3.4),kat=q.n(float3(floor(y)*3.7,1.,2.)),kat2=q.n(float3(floor(y)*1.31,lp.x*.006,lp.y*.006+4.));float3 c=lerp(float3(.060,.057,.052),float3(.132,.126,.115),a*.45+b*.25+d*.30);c*=.62+.42*kat+.22*kat2;'
        # yaş: her kordonun üstünde toz, altında gölge; dipten yükselen toprak; ısı farkından kılcal çatlak; reçineyle yamanmış yerler; iniş aracının egzozundan is
        'float f=frac(lp.z/20.+.02);c=lerp(c,float3(.155,.149,.138),smoothstep(.72,.98,f)*(.30+.5*a));c*=1.-.45*smoothstep(.16,.0,f);'
        'float dip=saturate(1.-lp.z/(150.+130.*q.n(lp*.02)));c=lerp(c,float3(.098,.094,.087)*(.8+.4*d),dip*.75);'
        'float3 w=lp*.017+float3(q.n(lp*.05),q.n(lp*.05+7.),q.n(lp*.05+3.))*.9;float ck=abs(q.n(w)-.5);float ck2=abs(q.n(w*2.3+5.)-.5);float ca=(1.-smoothstep(.0,.012,ck))*smoothstep(.45,.62,q.n(lp*.011+2.))+(1.-smoothstep(.0,.010,ck2))*smoothstep(.58,.70,q.n(lp*.016+9.))*.7;c*=1.-.80*saturate(ca);'
        'float3 hc=floor(lp/float3(96.,96.,62.)+float3(.3,.7,.1)),hl=frac(lp/float3(96.,96.,62.)+float3(.3,.7,.1))-.5;float hr=frac(sin(dot(hc,float3(12.9,78.2,37.7)))*43758.5);float he=max(abs(hl.z)*1.25,max(abs(hl.x),abs(hl.y)));float ya=step(.955,hr)*(1.-smoothstep(.40,.405,he));c=lerp(c,float3(.150,.145,.135)*(.7+.5*b),ya*.9);c*=1.-.6*step(.955,hr)*smoothstep(.385,.40,he)*(1.-smoothstep(.405,.425,he));c*=1.-.55*smoothstep(.62,.80,q.b(lp*.012+11.))*(1.-dip);return c;',uv=uv,lp=lp),'MP_BASE_COLOR')
    m.cik(m.n('Constant',r=.92),'MP_ROUGHNESS');m.cik(m.h(KD+'return Kesim-s;',M1,uv=uv,Kesim=K),'MP_OPACITY_MASK');m.m.set_editor_property('opacity_mask_clip_value',0.)
    m.cik(m.h(KD+'float d=max(0.,Kesim-s);return Sicak*(float3(1.,.30,.05)*1.5*exp(-d*26.)+float3(.5,.05,.005)*.5*exp(-d*7.))'+PE+';',uv=uv,Kesim=K,Sicak=SI),'MP_EMISSIVE_COLOR');m.bit()
    lit('M_MB_Ic','float3 m=normalize(cross(ddx(lp),ddy(lp))+1e-6);float g=.90+.12*q.n(lp*.03);g*=.94+.08*q.n(lp*.6);if(abs(m.z)>.7&&lp.z<60.){float2 t=abs(frac(lp.xy/60.)-.5);float d=smoothstep(.485,.497,max(t.x,t.y));float s=q.n(lp*float3(.02,.02,1.))*.6+q.n(lp*float3(.11,.11,1.))*.4;return lerp(float3(.21,.215,.185),float3(.33,.31,.265),smoothstep(.42,.68,s))*(1.-.6*d)*(.86+.2*q.n(lp*.9));}if(abs(m.z)>.7)return float3(.56,.545,.50)*g;float u=abs(m.x)>abs(m.y)?lp.y:lp.x;float v=lp.z-30.;float a=abs(frac(u/92.)-.5),b=abs(v-104.);float de=smoothstep(.4905,.4965,a)+(1.-smoothstep(.5,1.1,b));float per=frac(u/92.)*92.;float2 r=float2(min(per,92.-per)-5.,fmod(abs(v)+4.,26.)-13.);float vi=1.-smoothstep(.55,1.,length(r));float3 c=v<104.?float3(.235,.255,.205):float3(.60,.575,.51);float cz=smoothstep(.69,.74,q.n(lp*.17)*.55+q.n(lp*1.1)*.45)*(v<104.?1.:.35);c=lerp(c,float3(.40,.39,.36),cz*.6);c*=1.-.22*smoothstep(.5,.85,q.n(float3(lp.xy*.09,lp.z*.012)));c=lerp(c,c*.72,smoothstep(30.,0.,v));return c*g*(1.-.72*saturate(de))*(1.-.45*vi);',0.,'.62',two=True);lit('M_MB_Toprak','return lerp(float3(.105,.102,.097),float3(.185,.18,.17),q.b(lp*.12)*.6+q.n(lp*1.9)*.4);',0.,'.97')
    for ad,renk,g in(('M_MB_Isik','float3(1.,.93,.80)','1.35'),):
        m=Mat(ad,'Materials',shading_model=UL);m.cik(m.h('return %s*(.05+Guc*%s)'%(renk,g)+PE+';',Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_MB_Ekran','Materials',shading_model=UL);uv=m.n('TextureCoordinate');lp=m.n('LocalPosition') if hasattr(unreal,'MaterialExpressionLocalPosition') else m.n('WorldPosition')
    m.cik(m.h(GUR+'float r=lp.z/2.1;float l=step(.34,frac(r))*step(frac(r),.62);float t=step(q.n(float3(floor(r),floor((lp.x+lp.y)/1.4),floor(lp.x*.02+lp.y*.02))),.56);return (float3(.02,.05,.035)+float3(.16,.78,.42)*l*t)*(.04+Guc*.75)'+PE+';',lp=lp,Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
    m=Mat('M_MB_Cam','Materials',shading_model=UL,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True);n=m.n('VertexNormalWS');v=m.n('CameraVectorWS')
    m.cik(m.h('float f=pow(1.-saturate(abs(dot(normalize(n),normalize(v)))),3.);return lerp(float3(.015,.022,.026),float3(.20,.24,.26),f)'+PE+';',n=n,v=v),'MP_EMISSIVE_COLOR');m.cik(m.h('return .10+.42*pow(1.-saturate(abs(dot(normalize(n),normalize(v)))),3.);',M1,n=n,v=v),'MP_OPACITY');m.bit()
    m=Mat('M_MB_Bitki','Materials',blend_mode=unreal.BlendMode.BLEND_MASKED,two_sided=True);uv=m.n('TextureCoordinate');lp=m.n('LocalPosition') if hasattr(unreal,'MaterialExpressionLocalPosition') else m.n('WorldPosition')
    YA='float2 p=float2(uv.x,1.-uv.y);p.y=saturate(p.y);float m=0.;for(int i=0;i<7;i++){float a=(i-3)*.30;float2 c=float2(.5,.02);float2 d=float2(sin(a),cos(a));float2 r=p-c;float t=dot(r,d);float w=dot(r,float2(d.y,-d.x));float L=.62+.36*frac(sin(i*7.3)*43.);m=max(m,step(abs(w),.085*sin(saturate(t/L)*3.1416)+.004)*step(0.,t)*step(t,L));}'
    m.cik(m.h(GUR+'float k=q.n(lp*.06);return lerp(float3(.030,.105,.018),float3(.13,.23,.035),k)*(.6+.6*(1.-uv.y));',uv=uv,lp=lp),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.7),'MP_ROUGHNESS');m.cik(m.h(YA+'return m-.5;',M1,uv=uv),'MP_OPACITY_MASK');m.m.set_editor_property('opacity_mask_clip_value',0.);m.bit()
@adim('Us modelleri')
def _():
    Y={k:eal.load_asset(EX+'Materials/M_'+k) for k in('EX_Alu','EX_Folyo','EX_Beyaz','EX_Panel','EX_Koyu','EX_Turuncu','EX_Cam','EX_Tel','EX_Tas_1')};KP=lambda n:eal.load_asset(G+'Materials/'+n) if eal.does_asset_exist(G+'Materials/'+n) else None
    for k,n in(('EX_Beyaz','MI_KP_Panel_Us'),('EX_Folyo','MI_KP_Folyo_Us')): Y[k]=KP(n) or Y[k]
    R['eksik']=[k for k,v in Y.items() if not v]
    modeller(KM,'M_','MB_',Y)
    # içinde yürünen parçalar: üçgen çarpışması (yalnız yürüyene karşı sorgulanır)
    for f in sorted(os.listdir(KM)):
        n=f[:-4]
        if not any(k in n for k in('_Kabuk','_Modul','Kapak','Kasa_','Gunes')): continue
        x=eal.load_asset(G+'Meshes/'+n);b=x.get_editor_property('body_setup');b.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(x,False);R.setdefault('carpisma',[]).append(n)
@adim('Us telsizi')
def _():
    R['ses']=[];S=P+'Kaynak_Varliklar/08_Ses/Telsiz/';D='/Game/_Project/Audio/A9/Telsiz'
    for f in sorted(os.listdir(S)):
        if not(f.startswith('SW_A9_T_MB_') and f.endswith('.wav')): continue
        t=unreal.AssetImportTask()
        for k,v in dict(filename=S+f,destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);R['ses'].append([f,bool(eal.load_asset(D+'/'+f[:-4]))])
R['bitti']=True;kaydet()
