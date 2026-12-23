# Astronot adaylari: Kaynak_Varliklar/Ekip/adaylar.txt -> A9CrewPeople.inl (C++ tablo) + Dil/ekip_kisi.txt. Portreler: "portre <klasor>" ile group_1..6.jpg -> T_EK_Portre.png
import sys,re
K='Kaynak_Varliklar/Ekip/adaylar.txt';P=[];cur=None
for no,l in enumerate(open(K,encoding='utf-8'),1):
    l=l.rstrip('\n')
    if not l or l[0]==';': continue
    if l[0]=='@':
        a=l[1:].split('|'); assert len(a)==12,(no,len(a)); assert re.fullmatch('[0-4]{10}',a[3]) and re.fullmatch('[1-4]{8}',a[4]),no
        cur=(a,[]);P.append(cur)
    else:
        x=l.split('|'); assert len(x)==3 and all(x),no; cur[1].append(x)
assert len(P)==24 and all(len(t)==6 for _,t in P)
q=lambda s:'TEXT("'+s.replace('\\','\\\\').replace('"','\\"')+'")'
o='// Tools/a9_ekip.py uretir; elle duzenleme. Kaynak: Kaynak_Varliklar/Ekip/adaylar.txt\n'
for a,t in P: o+='{ %s, %s, %s, "%s", "%s", %s, %s, %s, %s, %s, %s, %s, %s },\n'%(q(a[0]),a[1],q(a[2]),a[3],a[4],a[5],a[6],a[7],a[8],q(a[9]),a[10],a[11],', '.join(q(x[0]) for x in t))
open('Source/Aether9/Private/Crew/A9CrewPeople.inl','w',encoding='utf-8',newline='\n').write(o)
ad={}
for _,t in P:
    for x in t:
        assert ad.get(x[0],x)==x,x
        ad[x[0]]=x
open('Kaynak_Varliklar/Dil/ekip_kisi.txt','w',encoding='utf-8',newline='\n').write('; Tools/a9_ekip.py uretir (adaylar.txt)\n'+''.join('|'.join(x)+'\n' for x in ad.values()))
print(len(P),'aday',len(ad),'satir')
if len(sys.argv)>2 and sys.argv[1]=='portre':
    from PIL import Image
    Z=512;A=Image.new('L',(Z*6,Z*4))
    for g in range(6):
        im=Image.open('%s/group_%d.jpg'%(sys.argv[2],g+1)).convert('L');px=im.load();n=im.size[0]
        w=[sum(px[i,j] for j in range(0,n,8))/len(range(0,n,8)) for i in range(n)]
        m=n//2;l=m-1
        while w[l]>246: l-=1
        r=m
        while w[r]>246: r+=1
        s=0
        while w[s]>246: s+=1
        e=n-1
        while w[e]>246: e-=1
        for k in range(4):
            X=(s,l+1) if k%2==0 else (r,e+1);Y=(s,l+1) if k<2 else (r,e+1)
            c=im.crop((X[0]+3,Y[0]+3,X[1]-3,Y[1]-3)).resize((Z,Z),Image.LANCZOS);i=g*4+k
            A.paste(c,(i%6*Z,i//6*Z))
    A.convert('RGB').save('Kaynak_Varliklar/Ekip/T_EK_Portre.png');print('portre',A.size)
