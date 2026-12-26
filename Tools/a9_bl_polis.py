# Port Halcyon polis arabasının tepe lambası ve kapı yazıları (gövde: SM_DV_Sedan, boya 7: siyah gövde, beyaz kapı ve tavan) -> Paket/Balik/SM_BL_Polis.fbx + T_BL_Polis.png.  python3 Tools/a9_bl_polis.py
import sys;sys.argv=['x','hic']
s=open('/home/claude/aether9/Tools/a9_hv_ucak.py',encoding='utf-8').read();exec(s[:s.index("def avci()")]);K=R_+'Paket/Balik/'
from PIL import Image,ImageDraw,ImageFont
import glob
FN=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Bold' in f and ('Sans' in f or 'sans' in f)][0];F_=lambda b:ImageFont.truetype(FN,b)
s=Is('Polis',1024,512);ortak(s);s.renk('mercek',(150,10,8),14)
im=Image.new('RGB',(620,300),(222,220,212));d=ImageDraw.Draw(im);d.text((310,60),'POLICE',font=F_(96),fill=(18,19,22),anchor='mm');d.text((310,270),'PORT HALCYON',font=F_(38),fill=(18,19,22),anchor='mm')
c=(310,180);kal=[(c[0]+x,c[1]+y) for x,y in((0,-64),(20,-52),(48,-56),(50,-10),(34,30),(0,58),(-34,30),(-50,-10),(-48,-56),(-20,-52))];d.polygon(kal,fill=(178,142,62),outline=(60,46,20));d.ellipse((c[0]-24,c[1]-32,c[0]+24,c[1]+16),fill=(30,56,92));d.line((c[0]-14,c[1]+4,c[0],c[1]-24,c[0]+14,c[1]+4),fill=(226,222,208),width=5)      # kalkan: rampadaki roketin sade işareti
t=np.asarray(im)[:,:,::-1].astype('f')*(1+.03*8*cv2.GaussianBlur(rg.normal(0,1,(300,620)).astype('f'),(0,0),7)[...,None]);s.koy('kapi',t,0,0,60)
for g in(1,-1):
    P=[(-1.20,g*.968,.50),(-1.92,g*.968,.50),(-1.92,g*.962,.848),(-1.20,g*.962,.848)];P=[P[1],P[0],P[3],P[2]] if g<0 else P;s.d(P,'kapi')
def don(x,z0,K_,ad,n=20): s.govde([(z0+h,r,-r,r) for h,r in K_],lambda P,N:[s.u(ad,.5,.5)]*4,uc=(1,1),n=n,us=2.,kapak=ad)
n0=len(s.V);don(0,0,[(0,.085),(.03,.085),(.04,.075)],'celik');don(0,0,[(.04,.070),(.09,.068),(.13,.055),(.155,.030),(.162,.004)],'mercek');s.V[n0:]=[(-2.12+z,y,1.375+x) for x,y,z in s.V[n0:]]
s.boru([(-2.12,-.42,1.392),(-2.12,.42,1.392)],.018,'celik',8)
import builtins
_w=cv2.imwrite;cv2.imwrite=lambda p,a:_w(p.replace('T_HV_','T_BL_'),a);s.yaz('SM_BL_Polis')
