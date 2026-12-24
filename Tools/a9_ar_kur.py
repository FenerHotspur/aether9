# Ay arabası (ikinci model) ve ay tozlu, aşınmış malzemeleri. Rapor: Saved/A9_AR_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read();exec(_e.split("@adim('Dunya malzemeleri')")[0])
exec(('def modeller('+_e.split('def modeller(')[1].split("@adim(")[0]).replace("if not f.endswith('.fbx'): continue","if not(f.endswith('.fbx') and f.startswith(('SM_EX_Arac','SM_EX_Ds'))): continue"))
def kaydet(): json.dump(R,open(P+'Saved/A9_AR_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G=EX
# Toz: tekerleğin savurduğu ay tozu alta ve üste bakan yüzlere oturur; elin değdiği yerde boya kalkar. TB = tozun eriştiği yükseklik, cm.
TOZ='float up=saturate(nw.z);float al=saturate(1.05-lp.z/%s);float n=q.b(lp*.05),n2=q.n(lp*.55),n3=q.n(lp*2.3+4.),n4=q.n(lp*6.1+9.);float t=saturate(al*(.42+.85*n)+up*(.20+.38*n)-.16+.16*(n3-.5));float kp=smoothstep(.655,.675,n2*.42+n3*.34+n4*.24+.10*n);'
def toz(ad,renk,metal,puruz,boya=True,tb='105.',ek='',mask=None,two=False):
    a=dict(two_sided=two)
    if mask: a['blend_mode']=unreal.BlendMode.BLEND_MASKED
    m=Mat(ad,'Materials',**a);T=TOZ%tb;g=dict(lp=m.n('LocalPosition'),nw=m.n('VertexNormalWS'),uv=m.n('TextureCoordinate'))
    m.cik(m.h(GUR+T+'float3 c=float3(%s)*(.80+.28*n+.12*n3);%s%sc=lerp(c,c*float3(.55,.50,.44),smoothstep(.45,.8,n)*.4);return lerp(c,float3(.108,.102,.095)*(.82+.34*n4),t*.93);'%(renk,'c=lerp(c,float3(.38,.38,.37),kp);' if boya else '',ek),**g),'MP_BASE_COLOR')
    m.cik(m.h(GUR+T+'return %s*(1.-t);'%('max(%f,kp*.9)'%metal if boya else '%f'%metal),M1,**g),'MP_METALLIC');m.cik(m.h(GUR+T+'return lerp(%s,.96,t);'%puruz,M1,**g),'MP_ROUGHNESS')
    if mask: m.cik(m.h(GUR+mask,M1,**g),'MP_OPACITY_MASK')
    m.m.set_editor_property('used_with_instanced_static_meshes',True);m.bit()
@adim('Araba malzemeleri')
def _():
    toz('M_EX_ArAlu','.44,.44,.43',.95,'.34+.22*n3',False);toz('M_EX_ArKrem','.50,.485,.43',0.,'.52+.16*n3');toz('M_EX_ArTuruncu','.40,.125,.024',0.,'.48+.18*n3',two=True);toz('M_EX_ArKoyu','.030,.030,.031',0.,'.55',False)
    toz('M_EX_ArKumas','.40,.375,.295',0.,'.92',False,ek='c*=.82+.30*abs(sin(lp.x*9.)*sin(lp.y*9.+lp.z*9.));');toz('M_EX_ArFolyo','.78,.47,.15',1.,'.24+.34*n3',False,ek='c*=.72+.5*n4;')
    toz('M_EX_ArBant','.42,.42,.43',.55,'.40+.2*n3',False,ek='c*=.85+.2*q.n(float3(lp.xy*3.,1.));');toz('M_EX_ArHarita','.56,.53,.43',0.,'.80',False,ek='float3 hp=lp*.16;float kt=abs(frac(q.b(hp)*9.)-.5);c=lerp(c,float3(.30,.19,.10),(1.-smoothstep(.05,.13,kt))*.6);float2 gr=abs(frac(lp.xy/4.)-.5);c=lerp(c,float3(.12,.18,.26),smoothstep(.475,.49,max(gr.x,gr.y))*.55);')
    toz('M_EX_ArTel','.36,.36,.36',.9,'.42',False,two=True,mask='float2 a=float2(uv.x+uv.y,uv.x-uv.y)/.0135;float2 d=abs(frac(a)-.5);float fw=max(fwidth(a.x),fwidth(a.y));float w=.13+fw*.35;return max(step(.5-w,max(d.x,d.y)),smoothstep(.55,.95,fw));')
@adim('Basilmis duvar ve kapilar: eskitme')
def _():
    global G
    # kırık baskı parçası (saçılan malzeme) ve yapı kabuğu; kabuğun tarifi a9_us_kur.py içindedir
    toz('M_EX_ArBeton','.115,.110,.100',0.,'.95',False,tb='60.',ek='c*=.7+.5*n4;')
    G='/Game/Aether9/Moonbase/';_u=open(_p+'Tools/a9_us_kur.py',encoding='utf-8').read().split("@adim('Us malzemeleri')\ndef _():\n")[1].split("    lit('M_MB_Ic'")[0]
    import textwrap;exec(textwrap.dedent(_u),globals())
    for ad,sc,vc in(('MI_KP_Panel_Us',dict(Kir=1.7,TozBoy=190.,TozRenk=.55,Zemin=.32,Puruz=.60),(.245,.232,.200)),('MI_KP_Gumus_Us',dict(Toz=1.,TozBoy=150.,TozRenk=.6,Zemin=.24),(.60,.60,.58))):
        x=eal.load_asset(G+'Materials/'+ad)
        if not x: R['hata'].append(ad);continue
        for k,v in sc.items(): mel.set_material_instance_scalar_parameter_value(x,k,float(v))
        mel.set_material_instance_vector_parameter_value(x,'Renk',unreal.LinearColor(*vc,1.));mel.update_material_instance(x);R.setdefault('kapi',[]).append([ad,eal.save_loaded_asset(x)])
    G=EX
@adim('Araba modelleri')
def _():
    modeller(KX+'Modeller/','M_','EX_')
    for y_ in ('/Game/Aether9/Expedition/Materials/M_EX_Koyu','/Game/Aether9/Immersion/Materials/M_IM_KabloBeyaz'):   # örneklenmiş çizilen yerler var
        x=eal.load_asset(y_)
        if x and not x.get_editor_property('used_with_instanced_static_meshes'): x.set_editor_property('used_with_instanced_static_meshes',True);mel.recompile_material(x);R.setdefault('bayrak',[]).append([y_,eal.save_loaded_asset(x)])
@adim('Toprak seti ve kaya')
def _():
    global G
    G='/Game/Aether9/Moonbase/'
    for ad,kod in(('M_MB_Set','float a=q.b(lp*.022),b=q.n(lp*.30),d=q.n(lp*1.7),e=q.n(lp*5.5);float3 c=lerp(float3(.062,.060,.056),float3(.122,.118,.110),a*.45+b*.30+d*.25);float cak=smoothstep(.66,.72,q.n(lp*.55+7.)*.6+d*.4);c=lerp(c,c*(.45+1.3*e),cak*.9);float kr=smoothstep(.72,.75,q.n(lp*.21+13.)*.7+e*.3);c=lerp(c,float3(.16,.155,.145)*(.6+.7*d),kr*.8);c*=.80+.40*e;return c;'),
                  ('M_MB_Kaya','float a=q.b(lp*.06),b=q.n(lp*.45),d=q.n(lp*2.6);float3 c=lerp(float3(.105,.102,.098),float3(.235,.228,.215),a*.5+b*.3+d*.2);c=lerp(c,float3(.33,.32,.30),smoothstep(.80,.86,d)*.5);float t=saturate(nw.z*1.1-.25)*(.5+.7*a);return lerp(c,float3(.130,.126,.119),saturate(t)*.8);')):
        m=Mat(ad,'Materials');m.m.set_editor_property('used_with_instanced_static_meshes',True);g=dict(lp=m.n('LocalPosition'),nw=m.n('VertexNormalWS'))
        m.cik(m.h(GUR+kod,**g),'MP_BASE_COLOR');m.cik(m.n('Constant',r=.97),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.15),'MP_SPECULAR');m.bit()
    exec(('def _md('+_e.split('def modeller(')[1].split("@adim(")[0]).replace("if not f.endswith('.fbx'): continue","if not(f.endswith('.fbx') and f.startswith(('SM_MB_Set','SM_MB_Kaya'))): continue"),globals());_md(P+'Kaynak_Varliklar/Moonbase/Modeller/','M_','MB_')
@adim('Giysi: ay tozu ve asinma')
def _():
    # Kömür grisi toz dizden aşağıyı örter (TozRenk koyulaşır), kumaşta kir ve sararma artar, eldiven ve serit solar.
    for ad,sc,vc in(('Kumas',dict(Kir=1.0,TozRenk=.40,Zemin=.42),(.275,.262,.232)),('Eldiven',dict(Kir=1.2,TozRenk=.40),(.128,.126,.120)),('Seri',dict(Kir=.9,TozRenk=.42),(.235,.070,.018)),('Lastik',dict(Kir=1.2,TozRenk=.40),None),('Beyaz',dict(Kir=.9,TozRenk=.42,Puruz=.55),(.285,.272,.240))):
        x=eal.load_asset('/Game/Aether9/Moonbase/Crew/Materials/MI_MR_'+ad)
        for k,v in sc.items(): mel.set_material_instance_scalar_parameter_value(x,k,float(v))
        if vc: mel.set_material_instance_vector_parameter_value(x,'Renk',unreal.LinearColor(*vc,1.))
        mel.update_material_instance(x);R.setdefault('giysi',[]).append([ad,eal.save_loaded_asset(x)])
R['bitti']=True;kaydet()
