# Archivo (SIL OFL) alt kümesine eksik Türkçe harfleri ekler: ş Ş ğ Ğ İ. Parçalar aynı yazı tipinin kendi glifleridir (ç'nin çengeli, i'nin noktası; kısa işareti yoksa kaydırılmış yay çizilir).
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cu2quPen import Cu2QuPen
import os
def kontur(gs,n):
    p=DecomposingRecordingPen(gs);gs[n].draw(p);o=[];c=[]
    for op,a in p.value:
        c.append((op,a))
        if op in('closePath','endPath'): o.append(c);c=[]
    return o
def sinir(cs):
    b=BoundsPen(None)
    for c in cs:
        for op,a in c: getattr(b,op)(*a)
    return b.bounds
def ciz(pen,cs,dx=0,dy=0):
    t=TransformPen(pen,(1,0,0,1,dx,dy))
    for c in cs:
        for op,a in c: getattr(t,op)(*a)
for f in sys.argv[1:]:
    T=TTFont(f);cm=T.getBestCmap();gs=T.getGlyphSet();G=T['glyf'];H=T['hmtx']
    ci=kontur(gs,cm[0xE7]);cb=kontur(gs,cm[ord('c')]);cu=kontur(gs,cm[0xC7]);cc=kontur(gs,cm[ord('C')])
    def cengel(tam,yalin):
        # taban çizgisinin altındaki kontur çengeldir; bitişikse ayrı glif aranır
        a=[k for k in tam if sinir([k])[3]<60]
        return a
    k1,k2=cengel(ci,cb),cengel(cu,cc)
    ced=k1 or k2
    if not ced and 0xB8 in cm: ced=kontur(gs,cm[0xB8])
    ii=kontur(gs,cm[ord('i')]);nokta=[max(ii,key=lambda k:sinir([k])[1])]
    umU=kontur(gs,cm[0xDC]);ust=sinir([max(umU,key=lambda k:sinir([k])[1])]);umg=kontur(gs,cm[0xFC]);altn=sinir([max(umg,key=lambda k:sinir([k])[1])])
    print(f,'cengel',len(ced),'nokta',sinir(nokta),'ust',ust,'alt',altn,'breve',0x2D8 in cm)
    if not ced: sys.exit('cengel bulunamadi')
    orta=lambda b:(b[0]+b[2])/2
    def ekle(kod,ad,taban,parca,dx,dy):
        pen=TTGlyphPen(None);q=Cu2QuPen(pen,1.0)
        b=kontur(gs,cm[ord(taban)]);ciz(q,b);ciz(q,parca,dx,dy)
        G[ad]=pen.glyph();H[ad]=(H[cm[ord(taban)]][0],0);G[ad].recalcBounds(G);H[ad]=(H[ad][0],G[ad].xMin)
        for t in T['cmap'].tables:
            if t.isUnicode(): t.cmap[kod]=ad
    s,S,g,Gg,I=[sinir(kontur(gs,cm[ord(x)])) for x in 'sSgGI']
    cx=orta(sinir(ced))
    ekle(0x15F,'scedilla','s',ced,orta(s)-cx,0);ekle(0x15E,'Scedilla','S',ced,orta(S)-cx,0)
    n=sinir(nokta);ekle(0x130,'Idotaccent','I',nokta,orta(I)-orta(n),ust[1]-n[1])
    def yay(w,h,k):
        # kısa işareti: dış ve iç parabol
        return [[('moveTo',((-w,h),)),('qCurveTo',((-w*0.92,0),(0,0))),('qCurveTo',((w*0.92,0),(w,h))),('lineTo',((w-k*1.05,h),)),('qCurveTo',((w*0.80-k*0.5,k),(0,k))),('qCurveTo',((-w*0.80+k*0.5,k),(-w+k*1.05,h))),('closePath',())]]
    kal=(n[2]-n[0])*0.62;boy=altn[3]-altn[1]
    ekle(0x11F,'gbreve','g',yay((g[2]-g[0])*0.30,boy*1.25,kal),orta(g),altn[1]-boy*0.05)
    ekle(0x11E,'Gbreve','G',yay((Gg[2]-Gg[0])*0.25,boy*1.25,kal),orta(Gg),ust[1]-boy*0.05)
    T.setGlyphOrder(T.getGlyphOrder() if 'gbreve' in T.getGlyphOrder() else T.getGlyphOrder()+['scedilla','Scedilla','Idotaccent','gbreve','Gbreve'])
    T['maxp'].numGlyphs=len(T.getGlyphOrder());T.save(f)
