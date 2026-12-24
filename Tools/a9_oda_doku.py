# Mürettebat bölümü: uyku kabini, masa, tutamaklı pano ve duvar levhası dokuları. python3 Tools/a9_oda_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
_o=oku
# --- uyku kabini 205 x 130 x 85
i=_o('indoor_sleep_berth');o=duz(i,[(250,118),(1032,78),(1002,648),(268,814)],900,570)
q=duz(i,[(642,212),(752,196),(752,400),(642,412)],250,190);p=duz(i,[(768,212),(938,262),(934,478),(764,414)],260,190);c=duz(i,[(352,226),(636,206),(638,440),(352,482)],250,190);b=duz(i,[(352,530),(868,440),(884,500),(368,612)],600,190)
kaydet('Yatak',[(o,0,0),(ton(q),0,575),(ton(p),255,575),(c,520,575),(b,0,770)])
# --- masa: üst (sahibin tepsileri), deri
i=_o('living_mess_table_3seat');M=cv2.getPerspectiveTransform(np.array([(188,240),(530,131),(868,214),(604,340)],np.float32),np.array([[0,300],[300,0],[600,300],[300,600]],np.float32));t=cv2.warpPerspective(i,M,(600,600),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
d=duz(i,[(870,384),(1000,384),(1015,452),(868,452)],300,300);kaydet('Masa',[(t,0,0),(ton(d,(88,104,104)),610,0)])
# --- tutamaklı pano 110 x 76: anlamsız harfler gerçek yazıyla değişir; tutamak ayrı parçadır
i=_o('orbit_grabrail_panel');F=[(96,40),(1060,98),(1060,722),(108,806)];cv2.imwrite('/tmp/tut.jpg',duz(i,F,900,620));o=duz(i,F,900,620)
def T(x0,y0,x1,y1): sil(o,x0,y0,x1,y1,12,buyut=7)
T(586,80,790,175);T(506,444,602,474);[yaz(o,s,612,104+n*24,20,ank='lm') for n,s in enumerate(('HANDHOLD 04','CREW QUARTERS','LOAD LIMIT 110 KG'))];kaydet('Tutamak',[(o,0,0)])
# --- duvar levhası: bilgisayar dolabının yan yüzü
i=_o('indoor_mainframe_rack');w=ton(duz(i,[(618,132),(694,176),(692,740),(614,776)],512,1000));w=cv2.resize(w,(512,640));k=ton(_o('indoor_airlock_hatch')[790:930,812:880]);kaydet('Oda',[(w,0,0),(cv2.resize(k,(300,620),interpolation=cv2.INTER_CUBIC),520,0)])
