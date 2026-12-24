# Ortak yüzey dili (oda kabukları ve makineler): kutu izdüşümlü yansıma, yakın plan aşınma, köşe kiri, kenar boya kalkması.
# Yansıma dokusu: Tools/a9_wr_pisir.py (sütun = bölme, satır = pürüz basamağı .12 .38 .64 .90; karekök, aralık 6).
RR='''struct RR{float3 tile(Texture2D P,SamplerState S,float2 uv,float b,float l){uv=clamp(uv,float2(.002,.004),float2(.998,.996));return P.SampleLevel(S,float2((b+uv.x)/4.,(l+uv.y)/4.),0).rgb;}
float3 s(Texture2D P,SamplerState S,float3 p,float3 d,float r){float b=clamp(floor((p.x+360.)/720.),0.,2.);float3 h=float3(354.,290.,150.);p=clamp(p-float3(720.*b,0.,150.),-h*.985,h*.985);d=normalize(d);d+=(1.-abs(sign(d)))*1e-4;float3 t=(sign(d)*h-p)/d;float3 q=normalize(p+d*min(t.x,min(t.y,t.z)));
float2 uv=float2(atan2(q.y,q.x)*.1591549+.5,acos(clamp(q.z,-1.,1.))*.3183099);float l=clamp((r-.12)/.26,0.,3.),l0=floor(l);float3 a=lerp(tile(P,S,uv,b,l0),tile(P,S,uv,b,min(l0+1.,3.)),l-l0);return a*a*6.;}
float2 ab(float r,float nv){float4 q=r*float4(-1.,-.0275,-.572,.022)+float4(1.,.0425,1.04,-.04);float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y;return float2(-1.04,1.04)*a+q.zw;}};RR rr;'''
# baskın eksen izdüşümü: tek örnek, türev elle (eksen değişiminde dikiş çizgisi olmaz)
EK='''float3 _b=abs(nw);bool _x=_b.x>_b.y&&_b.x>_b.z,_y=!_x&&_b.y>_b.z;float2 uv=_x?lp.yz:_y?lp.xz:lp.xy;float3 _dx=ddx(lp),_dy=ddy(lp);float2 gx=_x?_dx.yz:_y?_dx.xz:_dx.xy,gy=_x?_dy.yz:_y?_dy.xz:_dy.xy;uv.y=-uv.y;gx.y=-gx.y;gy.y=-gy.y;'''
NK='''float3 kn(float2 t){return 0;}'''
def ornek(m,t,ol,lp,vn,ad='W',lin=True,kay='0.'):         # baskın eksenden bir doku örneği (float4)
    S=unreal.MaterialSamplerType;o=m.n('TextureObject',texture=t,sampler_type=lin if not isinstance(lin,bool) else S.SAMPLERTYPE_LINEAR_COLOR if lin else S.SAMPLERTYPE_COLOR)
    return m.h(EK+'return W.SampleGrad(View.MaterialTextureBilinearWrapedSampler,(uv+%s)/%s,gx/%s,gy/%s);'%(kay,ol,ol,ol),unreal.CustomMaterialOutputType.CMOT_FLOAT4,lp=lp,nw=vn,W=o)
def normal(m,vn,**ka):                                     # ka: ad=(düğüm, güç); rg = normal
    kod=''.join('t+=(%s.rg*2.-1.)*%s;'%(k,g) for k,(_,g) in ka.items())
    return m.h('float2 t=0;'+kod+'t.y=-t.y;float3 n=normalize(nw),bb=abs(n);float3 d=bb.x>bb.y&&bb.x>bb.z?float3(0.,t.x,t.y):bb.y>bb.z?float3(t.x,0.,t.y):float3(t.x,t.y,0.);return normalize(n+d);',nw=vn,**{k:v for k,(v,_) in ka.items()})

def yuzey_doku(n,mx=2048):                                 # Kaynak_Varliklar/Yuzey/Doku (Tools/a9_yuzey.py) -> Production/Surface
    W=unreal.TextureAddress
    for e in 'CN':
        t=iceri(P+'Kaynak_Varliklar/Yuzey/Doku/T_YZ_%s_%s.png'%(n,e),'Surface','T_YZ_%s_%s'%(n,e))
        for a,v in dict(srgb=e=='C',compression_settings=TC.TC_BC7,compression_no_alpha=False,max_texture_size=mx,address_x=W.TA_WRAP,address_y=W.TA_WRAP).items(): t.set_editor_property(a,v)
        eal.save_loaded_asset(t);T[n+e]=t
