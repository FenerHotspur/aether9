# CEP DEFTERLERİ (Unreal): açık defter modelleri, sayfa ve kapak malzemeleri, üç dilde el yazısı -> /Game/Florida/Defter.   Rapor: Saved/A9_DF_Kur.json
#   py Tools/a9_kos.py a9_df_kur.py      Kaynak: Kaynak_Varliklar/Florida/Defter/cikti (Tools/defter/doku.py, model.py). Oyunda: UA9Notebook
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_DF_Kur'))
import sys,os
sys.path.insert(0,P+'Tools/defter');from kisiler import KISI
KD=KF+'Defter/cikti/';FD='Defter';S=unreal.MaterialSamplerType;TC=unreal.TextureCompressionSettings;F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;F4=unreal.CustomMaterialOutputType.CMOT_FLOAT4;MD={}
def dk(n): return unreal.load_asset(G+FD+'/'+n)
@adim('Defter dokuları')
def _():
    for ad in KISI:
        for y in('Kap','Sayfa','Yazi_EN','Yazi_DA','Yazi_TR'):
            n='T_DF_%s_%s'%(ad,y);t=iceri(KD+n+'.png',FD,n)
            for k,v in dict(srgb='Yazi' not in y,compression_settings=TC.TC_BC7,max_texture_size=2048,lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): t.set_editor_property(k,v)
            eal.save_loaded_asset(t,False)
@adim('Defter malzemeleri')
def _():
    for tur in('Kap','Sayfa'):
        m=MatF('M_DF_'+tur,FD,two_sided=True);wp,cam,cv=m.n('WorldPosition'),m.n('CameraPositionWS'),m.n('CameraVectorWS');uv=m.n('TextureCoordinate');vc=m.n('VertexColor');nw=m.n('PixelNormalWS');ko=m.n('ScalarParameter',parameter_name='Kapali',default_value=0.)
        tx=m.n('TextureObjectParameter',parameter_name='Resim',texture=dk('T_DF_Eddie_'+tur),sampler_type=S.SAMPLERTYPE_COLOR)
        if tur=='Sayfa':
            # R yazı, G üstünü çizme. Satır, dokunun yüksekliğinden bulunur; yeni satır soldan sağa yazılır
            ya=m.n('TextureObjectParameter',parameter_name='Yazi',texture=dk('T_DF_Eddie_Yazi_EN'),sampler_type=S.SAMPLERTYPE_LINEAR_COLOR);q=[m.n('ScalarParameter',parameter_name=a,default_value=v) for a,v in(('Ust',.115),('Ara',.074),('Sol',.535),('Yazilan',6.),('Cizilen',0.),('CizYeni',-1.),('CizPay',1.))];kl=m.n('VectorParameter',parameter_name='Kalem',default_value=unreal.LinearColor(.036,.034,.038,1.))
            x=m.h('''float4 a=t.Sample(tSampler,uv);float2 e=float2(1./2048.,0.);float3 w=y.Sample(ySampler,uv).rgb;float i=floor((uv.y-ust+ara*.72)/ara);
float s=uv.x<.5?0.:(i<floor(yazilan)?1.:(i==floor(yazilan)?1.-smoothstep(-.012,.012,uv.x-lerp(sol,.99,frac(yazilan))):0.));float c=i<0.||i>15.||uv.x<.5?0.:fmod(floor(cizilen/exp2(i)),2.);if(i==cyeni)c*=1.-smoothstep(-.012,.012,uv.x-lerp(sol,.99,cpay));
float k=max(w.r*s,w.g*c);return float4(lerp(a.rgb,kl.rgb,saturate(k)),k);''',F4,t=tx,y=ya,uv=uv,ust=q[0],ara=q[1],sol=q[2],yazilan=q[3],cizilen=q[4],cyeni=q[5],cpay=q[6],kl=kl)
            c=m.h('return x.rgb*lerp(.42,1.,v);',x=x,v=(vc,'R'));m.cik(m.h('return .90-.34*saturate(x.a);',F1,x=x),'MP_ROUGHNESS')
            nm=m.h('float2 e=float2(1.2/2048.,0.);float3 L=float3(.3,.59,.11);float a=dot(t.Sample(tSampler,uv).rgb,L),b=dot(t.Sample(tSampler,uv+e.xy).rgb,L),d=dot(t.Sample(tSampler,uv+e.yx).rgb,L);return normalize(float3((a-b)*1.7,(a-d)*1.7,1.));',t=tx,uv=uv)
        else:
            x=m.h('return t.Sample(tSampler,uv);',F4,t=tx,uv=uv);c=m.h('return x.rgb*lerp(.30,1.,v);',x=x,v=(vc,'R'));m.cik(m.h('return x.a;',F1,x=x),'MP_ROUGHNESS')
            nm=m.h('float2 e=float2(1.2/2048.,0.);float3 L=float3(.3,.59,.11);float a=dot(t.Sample(tSampler,uv).rgb,L),b=dot(t.Sample(tSampler,uv+e.xy).rgb,L),d=dot(t.Sample(tSampler,uv+e.yx).rgb,L);return normalize(float3((a-b)*2.6,(a-d)*2.6,1.));',t=tx,uv=uv)
        m.cik(nm,'MP_NORMAL');m.cik(m.n('Constant',r=.28),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC')
        # çatı altında gökten gelen ışık azalır; gece kâğıt, göz alışınca seçilecek kadar okunur
        isikla(m,c,wp,cam,nw,yan='float gu=dot(am,float3(.3,.59,.11));yan_=-c*am*.55*ko+c*max(0.,.030-gu)*float3(.80,.90,1.10);',gol='0.',ko=ko);m.bit();eal.save_loaded_asset(m.m,False);MD[tur]=m.m
@adim('Defter modelleri')
def _():
    for ad,q in KISI.items():
        M={}
        for tur in('Kap','Sayfa'):
            n='MI_DF_%s_%s'%(ad,tur);yol=G+FD+'/'+n;mi=eal.load_asset(yol) if eal.does_asset_exist(yol) else at.create_asset(n,G+FD,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew());mel.set_material_instance_parent(mi,MD[tur]);mel.set_material_instance_texture_parameter_value(mi,'Resim',dk('T_DF_%s_%s'%(ad,tur)))
            if tur=='Sayfa':
                mel.set_material_instance_texture_parameter_value(mi,'Yazi',dk('T_DF_%s_Yazi_EN'%ad))
                for a,v in(('Ust',q['ust']),('Ara',q['ara']),('Sol',.5+q['sol'])): mel.set_material_instance_scalar_parameter_value(mi,a,v)
                mel.set_material_instance_vector_parameter_value(mi,'Kalem',unreal.LinearColor(*q.get('kalem',(.036,.034,.038)),1.))
            mel.update_material_instance(mi);eal.save_loaded_asset(mi,False);M[tur]=mi
        for p in('Sag','Sol','Sirt'):
            n='SM_DF_%s_%s'%(ad,p);x=model(KD+n+'.fbx',n,FD,M['Kap'],False);L=list(x.get_editor_property('static_materials'));Y=[]
            for s in L:
                y=str(s.get_editor_property('imported_material_slot_name'));s.set_editor_property('material_interface',M['Sayfa' if 'Sayfa' in y else 'Kap']);Y.append(y)
            x.set_editor_property('static_materials',L);eal.save_loaded_asset(x,False);b=x.get_bounds().box_extent;R.setdefault('model',{})[n]=[Y,round(b.x,2),round(b.y,2),round(b.z,2)]
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
