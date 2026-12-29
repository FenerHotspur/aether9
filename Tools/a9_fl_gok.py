# FLORIDA'NIN GÖĞÜ, Unreal varlıkları: MPC_FL_Hava (bütün Florida'nın okuduğu sayılar), RT_FL_Gok (göğün küçük haritası), malzemeler. a9_fl_kur.py çağırır; yalnız /Game/Florida altına yazar.
# Sayıları her karede AA9Sky (Source/Aether9/Private/Florida/A9Sky.cpp) yazar; metinler a9_fl_gokhlsl.py'dedir.
import importlib,sys
if P+'Tools' not in sys.path: sys.path.insert(0,P+'Tools')
import a9_fl_gokhlsl as GH;importlib.reload(GH)
HVEK=('GunYon','AyYon','Isik','IsikRenk','Disk','Dolgu','Yer','GokKat','Bulut','Bulut2','Yildiz','Ev')      # A9Sky.cpp ile aynı adlar
HKIS=dict(gy='GunYon',ay='AyYon',iy='Isik',ir='IsikRenk',gr='Disk',ga='Dolgu',za='Yer',kat='GokKat',bl='Bulut',bl2='Bulut2',yz='Yildiz',ev='Ev')
def hava_mpc():
    y='/Game/Florida/Hava/MPC_FL_Hava';m=eal.load_asset(y) if eal.does_asset_exist(y) else at.create_asset('MPC_FL_Hava','/Game/Florida/Hava',unreal.MaterialParameterCollection,unreal.MaterialParameterCollectionFactoryNew())
    if [str(v.get_editor_property('parameter_name')) for v in m.get_editor_property('vector_parameters')]!=list(HVEK):
        L=[]
        for k in HVEK: v=unreal.CollectionVectorParameter();v.set_editor_property('parameter_name',k);v.set_editor_property('default_value',unreal.LinearColor(0.,0.,1.,0.));L.append(v)
        m.set_editor_property('vector_parameters',L);eal.save_loaded_asset(m,False)
    return m
class MatF(Mat):      # Florida'nın kendi parametreleri: h(..., mp=('ga','iy')) kısa adla bağlar
    def bit(s):      # kurucu grafiği her koşuda söküp yeniden kurar; derlenmeden kaydedilirse hava koleksiyonunun bağı kopar, gölge simsiyah olur (28 Aralık, es5). Değişmemiş malzeme de derlenir.
        k=SAYI['mal_ayni'];m=super().bit()
        if SAYI['mal_ayni']>k: mel.recompile_material(m)
        return m
    def mpc(s,k):
        if k not in HKIS: return super().mpc(k)
        if k not in s.c: e=s.n('CollectionParameter',collection=MPF);e.set_editor_property('parameter_name',HKIS[k]);s.c[k]=e
        return s.c[k]
    def h(oz_,code,out=M3,mp=(),**inp):
        import re
        W=dict(lt=RTG,nt=BT.get('Bulut'),n3=BT.get('Bulut3'),yt=BT.get('Yildiz'));mp=tuple(mp)+tuple(k for k in HKIS if re.search((r'\b%s\b' if k=='bl' else r'\b%s\.[xyzw]')%k,code) and k not in mp and k not in inp)
        for k,t in W.items():
            if re.search(r'\b%s\.SampleLevel'%k,code) and k not in inp:
                if 'T_'+k not in oz_.c: oz_.c['T_'+k]=oz_.n('TextureObject',texture=t,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if k=='yt' else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
                inp[k]=oz_.c['T_'+k]
        code=re.sub(r'(\w+\.SampleLevel\(sm,)','\\1',code);code=re.sub(r'(\b(?:lt|nt|n3|yt)\.SampleLevel\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))','\\1.rgb',code).replace('.rgb.x','.x').replace('.rgb.y','.y').replace('.rgb.z','.z')
        # struct içindeki işlevler dışarıdaki dokuyu göremez: dokular işleve makroyla değil, üye olarak verilir
        for ad,uy in(('BU',('nt','n3')),):
            if 'struct %s{'%ad in code: code=code.replace('struct %s{'%ad,'struct %s{SamplerState sm;%s'%(ad,''.join('Texture2D %s;'%k for k in uy))).replace('};BU B;','};BU B;B.sm=sm;'+''.join('B.%s=%s;'%(k,k) for k in uy))
        if '.SampleLevel(sm' in code or 'sm' in inp: code='SamplerState sm=View.MaterialTextureBilinearWrapedSampler;'+code
        return super().h(code,out,mp,**inp)
MPF=hava_mpc();BT={};R['hava']=[str(v.get_editor_property('parameter_name')) for v in MPF.get_editor_property('vector_parameters')]
for ad_,sr_,b_ in(('Bulut',False,512),('Bulut3',False,512),('Yildiz',True,4096)):
    t=iceri(KF+'Gok/T_FL_%s.png'%ad_,'Hava','T_FL_'+ad_)
    for k,v in dict(srgb=sr_,compression_settings=unreal.TextureCompressionSettings.TC_BC7 if ad_=='Bulut' else unreal.TextureCompressionSettings.TC_GRAYSCALE if ad_=='Bulut3' else unreal.TextureCompressionSettings.TC_DEFAULT,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS if ad_=='Bulut3' else unreal.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP,max_texture_size=b_,never_stream=True,address_x=unreal.TextureAddress.TA_WRAP,address_y=unreal.TextureAddress.TA_WRAP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t,False);BT[ad_]=t
_y='/Game/Florida/Hava/RT_FL_Gok';RTG=eal.load_asset(_y) if eal.does_asset_exist(_y) else at.create_asset('RT_FL_Gok','/Game/Florida/Hava',unreal.TextureRenderTarget2D,unreal.TextureRenderTargetFactoryNew())
for k,v in dict(render_target_format=unreal.TextureRenderTargetFormat.RTF_RGBA16F,size_x=256,size_y=128,address_x=unreal.TextureAddress.TA_WRAP,address_y=unreal.TextureAddress.TA_CLAMP,clear_color=unreal.LinearColor(.1,.15,.3,1.),auto_generate_mips=False).items(): RTG.set_editor_property(k,v)
eal.save_loaded_asset(RTG,False)
UL=dict(shading_model=unreal.MaterialShadingModel.MSM_UNLIT)
m=MatF('M_FL_GokHarita','Hava',**UL);m.cik(m.h(GH.LUT,uv=m.n('TextureCoordinate')),'MP_EMISSIVE_COLOR');m.bit()
m=MatF('M_FL_Gok','Hava',two_sided=True,**UL);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');tm_=m.n('Time')
m.cik(m.h(GH.KUBBE.replace('fr*.618034','float(View.StateFrameIndexMod8)*.618034'),wp=wp,cam=cam,px=m.n('PixelPosition') if hasattr(unreal,'MaterialExpressionPixelPosition') else m.h('return Parameters.SvPosition.xy;',unreal.CustomMaterialOutputType.CMOT_FLOAT2),tm=tm_,nit=m.n('Constant',r=17000.)),'MP_EMISSIVE_COLOR');m.bit()
m=MatF('M_FL_BulutGolge','Hava',material_domain=unreal.MaterialDomain.MD_LIGHT_FUNCTION);m.cik(m.h(GH.GOLGE,F1_ if 'F1_' in globals() else unreal.CustomMaterialOutputType.CMOT_FLOAT1,wp=m.n('WorldPosition')),'MP_EMISSIVE_COLOR');m.bit()
m=MatF('M_FL_Yagis','Hava',blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True,disable_depth_test=True,**UL);m.cik(m.h(GH.YAGMUR,wp=m.n('WorldPosition'),cam=m.n('CameraPositionWS'),Dz=m.n('SceneDepth')),'MP_EMISSIVE_COLOR');m.bit()
# yüzeylerin ortak ışığı. renk: malzemenin rengi (c); ek: kendi ışığı (yan). Doğrudan güneş aynı pusla kısılır: taban rengi T ile çarpılır
YUZEY=GH.YUZ+'float3 yan_=float3(0.,0.,0.);%sreturn (c*am*T%s+(yan_+ys_)*T+pus*(1.-T))*17000.;'
TABAN='float uz_=length(wp-cam);return c*lerp(1.,.55,bl2.w*(ga.w>1.?smoothstep(ga.w*.7,ga.w,uz_):1.))*exp(-uz_/bl2.z);'
# gol: su birikebilen yüzey payı (GOLP). Otta ve yaprakta su sızar, göllenmez; yolda ve kumda yer yer (yg1, 05:53: çayır göle dönmüştü)
def isikla(m,c,wp,cam,nw,yan='',carp='',gol='1.',**ek):
    m.cik(m.h(TABAN,c=c,wp=wp,cam=cam),'MP_BASE_COLOR');m.cik(m.h((YUZEY%(yan,carp)).replace('GOLP',gol),c=c,wp=wp,cam=cam,nw=nw,**ek),'MP_EMISSIVE_COLOR')
