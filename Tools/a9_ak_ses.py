# AĞIR KURTARMA'nın sözleri ve buharı -> Florida/AgirKurtarma/gorev/ses/SW_AK_*.wav.   python3 Tools/a9_ak_ses.py
# Sesler yerel kokoro (Apache-2.0) ile okunur: kurgusal insanlar; hiçbir gerçek kişi taklit edilmez. Yayından önce yapay ses olarak beyan edilir.
# Elden ele: "Eddie" ve "RuthBurasiDort" sözlerinin başı bir kulakta (telsiz ya da kendi ağzı), sonu öbür insanın kulağındadır; kesme anı A9Recovery.cpp'deki 1,7 ve 5,2 saniyedir.
s_=open('/home/claude/aether9/Tools/a9_so_ses.py',encoding='utf-8').read();BAS=s_[:s_.index("if 'konusma' not in")]
import re,os
K0='/home/claude/aether9/Kaynak_Varliklar/Florida/AgirKurtarma/gorev/ses/';os.makedirs(K0,exist_ok=True)
exec(BAS);O=K0;from scipy.io import wavfile
def yaz(ad,x,tepe): x=np.asarray(x,float);x=x/np.abs(x).max()*tepe;wavfile.write(O+'SW_AK_%s.wav'%ad,SR,(x*32767).astype('int16'))
from kokoro_onnx import Kokoro
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');v=K.get_voice_style
KIM=dict(Earl=(v('am_onyx')*.40+v('am_adam')*.35+v('am_santa')*.25,.87),Gus=(v('am_onyx')*.65+v('am_fenrir')*.35,.93),Eddie=(v('am_liam')*.6+v('am_puck')*.4,1.02),Ruth=(v('af_kore')*.55+v('af_sarah')*.45,.95),Walt=(v('am_michael')*.5+v('am_adam')*.5,.88),Hal=(v('am_echo')*.55+v('am_eric')*.45,.98),Dot=(v('af_sarah')*.35+v('bf_emma')*.65,.96),Nora=(v('af_bella')*.5+v('af_nicole')*.5,.97),Evi=(v('af_aoede')*.55+v('bf_isabella')*.45,.90))
# (kim, yol, söz): yol r telsiz, d yüz yüze; '|' kesme anı: iki yanı ayrı yoldan duyulur
S=dict(EarlSaat=('Earl','d',"I was up. ... I was only letting you finish."),
 EarlKahve=('Earl','d',"First cup. ... The rest of the day is negotiable."),
 EarlTulumba=('Earl','d',"Come on. You are older than me, and you complain less."),
 EarlTavuk=('Earl','d',"Ladies. One at a time. ... Nobody listens to me before seven."),
 EarlBostan=('Earl','d',"Tomatoes. ... Do not do anything until I am back."),
 EarlGazete=('Earl','d',"Rain on Tuesday. Rocket on Wednesday. ... I know which one the corn is reading about."),
 EarlBisiklet=('Earl','d',"Gus wants me at eight. The bicycle does not ride itself. ... I have asked."),
 EarlMotor=('Earl','d',"Gus wants me at eight. She starts on the second kick. ... Never the first. It is a matter of principle."),
 EarlYol=('Earl','d',"There she is. Tallest thing on the coast, and they let a farmer drive it."),
 EarlPark=('Earl','d',"Stay. ... Good girl."),
 EarlKilit=('Earl','d',"Lock it, Earl. It is a harbor, not a church."),
 EarlVinc=('Earl','d',"Gloves, then the ladder. In that order. Every morning since fifty one."),
 Gunaydin=('Gus','r',"Morning. ... That is a rocket engine. Nobody has dropped one yet. I would like to keep it that way."),
 KancaIpucu=('Gus','r',"Bring the hook over the ring. Small moves. She swings slower than you think."),
 Kancada=('Gus','r',"Hooked. Straight up. Nice and easy."),
 DorseIpucu=('Gus','r',"Over the trailer now. Let her stop swinging before you set her down."),
 Yumurta=('Gus','r',"Like an egg."),
 Dislerim=('Gus','r',"I felt that one in my teeth. ... We will write it down."),
 Eddie=('Gus','r|d',"Eddie. Chain her down.|She is all yours."),
 DortZincir=('Gus','d',"Four chains. Pull until they stop complaining."),
 ZincirIpucu=('Gus','d',"Chain is on the deck. Hook it, then work the lever. Three clicks, at least."),
 Saglam=('Gus','d',"That will hold. Out along the quay, left at the end, left again on the causeway. ... And check your truck. She has been crying on my floor."),
 HortumIpucu=('Gus','d',"Air hose first. Then wind the legs up. Otherwise you are just sitting in a parked truck."),
 RuthKahve=('Ruth','r',"Halcyon Four, this is Ruth at the gate. I have coffee, and I have a form. Take your time with the engine. Hurry with the form."),
 HavaDurumu=('Ruth','r',"Four, a fisherman just called. He says your truck is making its own weather."),
 Dur=('Eddie','d',"No. No, no, no. ... Okay. Get her off the road while she still rolls."),
 TakozIpucu=('Eddie','d',"Chocks. Behind the back wheels. Eight tons does not need a hill to get ideas."),
 TelsizIpucu=('Eddie','d',"Better call Ruth."),
 RuthBurasiDort=('Eddie','d|r',"Ruth, this is Four. She boiled over. I am on the causeway with a rocket engine and|half a sandwich. Send Walt."),
 Walt=('Ruth','r',"Walt, you heard him. He is just up the road from you. ... Bring the long chain. And lunch."),
 WaltTelefon=('Ruth','t',"Walt. You heard him on the radio, do not pretend you did not. He is up on the causeway, with a rocket engine and no truck. ... Bring the long chain. And lunch."),
 WaltKabul=('Walt','k',"I was just about to do nothing, Ruth. ... I am on my way."),
 GarajIpucu=('Walt','k',"Seven is right there, where she always is. Get in, old man."),
 WaltIpucu=('Ruth','r',"Walt, follow the steam. You cannot miss it. The whole county can see it."),
 OnumeGec=('Eddie','r',"I see you. Pull up right in front of me, close, and we will drag my truck out of the way."),
 AyakIpucu=('Eddie','d',"Legs down first, then the air hose, then the pin. In that order. I did it in the other order once."),
 PimIpucu=('Eddie','d',"Now the pin. It is right under the neck. Pull like you mean it."),
 PimAcik=('Eddie','d',"Pin is out. She is standing on her own feet. Hook the chain on my bumper."),
 FrenBosta=('Eddie','d',"Brake is off. Take me forward, slow. I will steer. ... It is all I have left."),
 CekIpucu=('Eddie','d',"A little more. The trailer needs room for your back end."),
 Yeter=('Eddie','d',"That is good. That is good! Now go around, and back under her."),
 GeriIpucu=('Eddie','r',"Straight back. Slow. When it goes clunk, stop."),
 PimOturdu=('Eddie','d',"That was the clunk. Hose, then legs. She is yours now."),
 Uyuyan=('Eddie','r',"Drive like somebody is asleep back there."),
 BeyazCizgi=('Ruth','r',"I see you, Walt. Through the gate, then left. Stop on the white line. Pull the brake, and breathe."),
 Imza=('Ruth','d',"Sign here. And here. ... And here, for the fisherman. He wants it known that he saw it first."),
 Dinle=('Ruth','d',"Listen. ... Hear that? That is the other half of your day."),
 # 4b: meteorolog Dot. Balon, açıölçer, dört okuma.
 DotGiris=('Dot','k',"Everybody asks the sky for favours. ... I ask it for numbers."),
 DotDolum=('Dot','k',"Gas on, until she lifts the little weight. Then off. More is not better. More is only sooner."),
 DotBirak=('Dot','k',"There. Now she wants to leave. Everybody does, in July."),
 DotDurbun=('Dot','k',"Into the glass, Dot. Keep the cross on her. Write it down at every bell."),
 DotIyi=('Dot','r',"Crane One, this is weather. I had her all the way up. Light on the ground, stronger above the trees, and it turns right as you climb. Come in with your nose to it."),
 DotKotu=('Dot','r',"Crane One, this is weather. I lost her in the glass. ... Call it windy, from somewhere. Come in slow, and mind my trees."),
 # 5. ve 6. sahne: vinç helikopteri. h: kulaklıktaki iç hat.
 HalGeldi=('Hal','r',"Halcyon gate, Crane One. I have one very large, very empty cone. Where would you like it?"),
 RuthKoni=('Ruth','r',"Crane One, Ruth. Yellow ring, west of the white line. ... Please miss my car."),
 HalKendi=('Hal','h',"Thirty feet of nothing on a rope. My wife says I should have been a dentist."),
 HalIpucu=('Hal','h',"Slow down early. She keeps going after we stop. Everything I have ever hung under here does."),
 HalAsili=('Hal','h',"That is as good as my end gets. Nora, she is yours. Talk to me."),
 NoraAldi=('Nora','h',"I have the load. ... Hold still up there, dentist."),
 NoraIpucu=('Nora','h',"Down easy. Wait for the swing, then let her sit in the middle of it."),
 NoraKacti=('Nora','h',"That is grass, not a ring. Up a little. We try again, and nobody writes it down."),
 NoraOturdu=('Nora','h',"She is on the ring. Rope is slack. ... Let her go."),
 NoraYumusak=('Nora','h',"Did you feel that? ... No. That is how you know."),
 RuthSon=('Ruth','r',"Two pieces in one morning, and both of them still in one piece. ... Coffee is on me. Bring the form."),
 # 7. sahne, BAY 3: Evi Alia (ses C, sahip 28 Aralık 16:05). Sayılar hep aynı hızla.
 EviSayi0=('Evi','d',"Zero."),
 EviSayi1=('Evi','d',"One."),
 EviSayi2=('Evi','d',"Two."),
 EviSayi3=('Evi','d',"Three."),
 EviSayi4=('Evi','d',"Four."),
 EviSayi5=('Evi','d',"Five."),
 EviSayi6=('Evi','d',"Six."),
 EviSayi7=('Evi','d',"Seven."),
 EviSayi8=('Evi','d',"Eight."),
 EviSayi9=('Evi','d',"Nine."),
 EviNokta=('Evi','d',"Point."),
 EviGiris=('Evi','d',"Hello, big one. Everybody had an opinion about you today. ... I would like to hear yours."),
 EviKutu=('Evi','d',"First the box. People have opinions. The box has a needle."),
 EviYumusak=('Evi','d',"That is nothing. I have had worse from an elevator."),
 EviOrta=('Evi','d',"A knock. A small one. ... I will write it down, so it stays small."),
 EviSert=('Evi','d',"Hm. ... Somebody met a pothole. The pothole won."),
 EviVinc=('Evi','d',"That one is the crane. ... Eight tons, and a nervous hand."),
 EviYol=('Evi','d',"That one is the road. Something ran out in front of you. ... Or you were thinking about lunch."),
 EviUclar=('Evi','d',"Now the leads. One, two, three. The needle should come up, near ten."),
 EviIpucu=('Evi','d',"Touch the lead, and wait for the needle. It is shy. It is not wrong."),
 EviBir=('Evi','d',"Good."),
 EviIki=('Evi','d',"Good."),
 EviUc=('Evi','d',"And good. ... Three out of three. I do not trust it, but I believe it."),
 EviAcik=('Evi','d',"No. ... You came out on the road, and you did not tell anybody. Push it home. Then we ask again."),
 EviGeri=('Evi','d',"There you are. ... We will not tell the others."),
 EviFis=('Evi','d',"White slip, it goes up. Pink slip, it waits. I only sign what I have seen."),
 EviBeyaz=('Evi','d',"Accepted."),
 EviPembe=('Evi','d',"Hold. ... They will be angry for a day. I can live with a day."),
 EviSoru=('Evi','d',"Did something happen on the road?"),
 # 28 Aralık 16:07, sahip: "radyo direktifleri, şoförün kendi kendine konuşması, birden bir geyiğin geçmesi". k: kabinde, kendi kendine.
 Yol1=('Ruth','r',"Halcyon Four, Ruth. Quay to the end, then left, and follow the water. If you are driving in the water, you have gone too far."),
 Yol2=('Ruth','r',"Left again now, Four, onto the causeway road. After that it is straight. Even you cannot get lost on straight."),
 Yol3=('Ruth','r',"Four, right at the highway, then the first left. ... The other left, if you are holding the map like last time."),
 EddieKendi1=('Eddie','k',"Okay. Eight tons behind me. ... My mother asked if I work with rockets. I said, mostly with straps."),
 EddieKendi2=('Eddie','k',"Look at that. The whole lagoon, and nobody up but me and the pelicans. ... They do not have a form to sign."),
 EddieKendi3=('Eddie','k',"Come on, old girl. You are a little warm. I am a little warm. We do not have to talk about it."),
 Geyik1=('Eddie','k',"Whoa. Whoa, whoa! ... Good morning to you too."),
 Geyik2=('Eddie','k',"Wait for it. There is never just one. ... There she is. Late, like my sister."),
 GeyikKorna=('Eddie','k',"That is right. Eight tons, coming through. Go tell your friends."),
 ZincirDinle=('Eddie','k',"Hear that? That is a chain with an opinion. ... I should get out and pull her tight."),
 WaltKendi1=('Walt','k',"Lunch, she says. ... Nobody ever calls Walt because the day went well."),
 WaltKendi2=('Walt','k',"Thirty one years I have been driving toward smoke. ... Nice morning for it."),
 WaltKendi3=('Walt','k',"Sleep well back there, big fella. Walt has got you."),
 Yol4=('Ruth','r',"All the way down this road, Walt. The gate is open. The coffee is almost still warm."),
 # ertesi sabah, kendi evinin telefonu
 SabahRuth=('Ruth','t',"Good morning. Ruth, from the gate. ... While you were asleep, six people moved a rocket engine. Everybody signed for it. ... Now it is yours."),
 SabahPano=('Ruth','t',"There is a board on the wall in Bay Three, with your name on top. Most of the lamps are dark. Come and look, when you have had your coffee. ... It is not going anywhere without you."),
 # Eddie garajda, yüz yüze (29 Aralık 05:35): yanına gidilince ya da E ile. Ağzı bu sesten oynar (a9_agiz.py). Söz saate, havaya ve görevde olana göre seçilir (A9People.cpp).
 EdSabah=('Eddie','d',"Morning. ... I would shake your hand, but you look like you like your shirt."),
 EdYine=('Eddie','d',"You again. Good. ... I was about to start talking to the carburetor."),
 EdYagmur=('Eddie','d',"Hear that? ... That is the only wash this truck ever gets."),
 EdGece=('Eddie','d',"Walt says go home. ... Home does not have a radio this good."),
 EdSicak=('Eddie','d',"Ninety in the shade. ... And the shade is under a truck."),
 EdKurtuldu=('Eddie','d',"She stopped in time, you know. Tractor Four. ... One new hose, and she forgives everybody."),
 EdYandi=('Eddie','d',"Boiled dry. ... I told her I was sorry. She does not need sorry. She needs an engine."),
 EdBakma=('Eddie','d',"Something on my face? ... Besides the usual."))
import sys;YENI=[a for a in S if 'hepsi' in sys.argv or not os.path.exists(K0+'SW_AK_Soz_%s.wav'%a)]
def soyle(kim,m):
    st,h=KIM[kim];o=[]
    for c in re.split(r'(?<=[.!?])\s+',m):
        if c=='...': o.append(np.zeros(int(24000*.55)));continue
        s,q=K.create(c,voice=st,speed=h,lang='en-us');e=np.where(np.abs(s)>.008)[0];o+=[s[max(e[0]-200,0):e[-1]+1500],np.zeros(int(q*.16))]
    x=resample_poly(np.concatenate(o),2,1);return x/np.sqrt((x[np.abs(x)>.01]**2).mean())*.16
def yol(x,y,bas=True,son=True):
    n=len(x)
    if y=='k':      # kabinde kendi kendine: sac tavan ve cam hemen geri verir, gövde alçakları biraz toplar
        x=sosfilt(butter(2,95,'high',fs=SR,output='sos'),x);z=np.concatenate([x,np.zeros(1200)]);w=sosfilt(butter(1,2600,'low',fs=SR,output='sos'),x)
        for d,g in((.0031,.24),(.0052,-.17),(.0083,.12),(.0127,.07)): k=int(d*SR);z[k:k+len(w)]+=g*w
        return z
    if y=='h':      # pilot kulaklığının iç hattı: dudak mikrofonu, dar bant, altta kabinin uğultusu
        x=sosfilt(butter(3,[260,4300],'band',fs=SR,output='sos'),x);x=np.tanh(x*2.6)*.33;q=int(.05*SR);h=f_(rg.normal(0,1,n+2*q),180,1400);o=np.zeros(n+2*q);o[q:q+n]=x;return o+h/h.std()*.006
    if y=='t':      # karbon mikrofonlu masa telefonu: 300-3400 Hz, hafif bozulma, hattın uğultusu; telsiz tıkırtısı yoktur
        x=sosfilt(butter(4,[320,3300],'band',fs=SR,output='sos'),x);x=np.tanh(x*2.2)*.34;t=np.arange(n)/SR;h=f_(rg.normal(0,1,n),500,3000);return x+h/h.std()*.0022+.0016*np.sin(2*np.pi*120*t)
    if y=='d':      # açık havada bir iki metre: yakın, tok; çok kısa yer yansıması
        x=sosfilt(butter(2,90,'high',fs=SR,output='sos'),x);d=int(.0065*SR);z=np.concatenate([x,np.zeros(d)]);z[d:]+=.16*sosfilt(butter(1,3500,'low',fs=SR,output='sos'),x);return z*1.05
    for _ in range(2): x=sosfilt(butter(3,[420,2900],'band',fs=SR,output='sos'),x)
    x=np.tanh(x*3.4)*.32;p,q=(SR//7 if bas else 0),(SR//4 if son else 0);h=f_(rg.normal(0,1,n+p+q),400,3200);h/=h.std();o=np.zeros(n+p+q);o[p:p+n]=x;z=np.full(len(o),.010)
    if bas: z[:int(.05*SR)]=.07
    if son: z[-int(.22*SR):-int(.05*SR)]=.09;z[-int(.05*SR):]=0
    return o+h*z
KES=dict(Eddie=2.22,RuthBurasiDort=4.96);SU={}
for ad,(kim,y,m) in S.items():
    if ad not in YENI: continue
    if '|' in y:
        a,b=[yol(soyle(kim,c),yy,k==0,k==1) for k,(c,yy) in enumerate(zip(m.split('|'),y.split('|')))];n=int(KES[ad]*SR);print(ad,'ilk yari %.2f sn, kesme %.2f'%(len(a)/SR,KES[ad]))
        if len(a)>n: a=resample_poly(a,1,1)[:0] if 0 else __import__('scipy.signal',fromlist=['resample']).resample(a,n) if len(a)<n*1.12 else a
        a=np.pad(a,(0,max(0,n-len(a))));x=np.concatenate([a,np.zeros(int(.10*SR)),b])
    else: x=yol(soyle(kim,m),y)
    yaz('Soz_'+ad,x,.72);SU[ad]=len(x)/SR
# buhar: kaputun kenarından kaçan; döngü, dikişsiz (uç bindirme)
n=SR*4;h=rg.normal(0,1,n+SR);a=f_(h,900,9000);b=f_(h,3000,14000);g=1+.16*np.interp(np.arange(n+SR),np.arange(0,n+SR+4000,4000),rg.normal(0,1,(n+SR)//4000+2)[:len(np.arange(0,n+SR+4000,4000))]);x=(a/a.std()*.6+b/b.std()*.4)*g;c=np.linspace(0,1,SR);x[:SR]=x[:SR]*np.sqrt(c)+x[n:n+SR]*np.sqrt(1-c);yaz('Buhar',x[:n],.45) if 'hepsi' in sys.argv else None
print({k:round(t,1) for k,t in SU.items()})
