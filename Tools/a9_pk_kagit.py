_st=rng.bit_generator.state
# Atlasın boş yerleri: odada yaşayanların kâğıtları. a9_pk_doku.py içinden çalışır (k: cairo, al: alfa). El yazısı: Caveat (OFL). Kişiler ve kurum hayali.
def ely(t,x,y,b,r='#22304A',aci=0,o=0):
    k.save();k.translate(x,y);k.rotate(math.radians(aci));k.select_font_face('Caveat',c.FONT_SLANT_NORMAL,c.FONT_WEIGHT_BOLD);k.set_font_size(b);k.set_source_rgb(*rgb(r));k.move_to(-k.text_extents(t)[2]*o,0);k.show_text(t);k.restore()
def kag(ad,x,y,w,h,r,sat=0,leke=1):                       # kâğıt: kenarı koyulaşmış, lekeli
    yer(ad,x,y,w,h);dik(x,y,w,h,r,.5+.9/2);k.save();k.rectangle(x,y,w,h);k.clip()
    for q in range(5): k.set_source_rgba(.45,.33,.15,.05);k.arc(x+rng.uniform(0,w),y+rng.uniform(0,h),rng.uniform(10,60),0,7);k.fill()
    for q in range(8): k.set_source_rgba(.25,.17,.08,.035);k.set_line_width(2+q*3);k.rectangle(x,y,w,h);k.stroke()
    if leke>1: k.set_source_rgba(.35,.20,.08,.45);k.set_line_width(4);k.arc(x+w*.7,y+h*.78,min(w,h)*.17,.4,6.1);k.stroke()
    if sat: k.set_source_rgba(.25,.35,.55,.35);k.set_line_width(1.2);[(k.move_to(x+6,y+q),k.line_to(x+w-6,y+q),k.stroke()) for q in range(sat,h,sat)]
    k.set_source_rgba(1,1,1,.10);k.set_line_width(3);k.move_to(x,y+h*.5);k.line_to(x+w,y+h*.5);k.stroke();k.restore()
kag('NOT1',4,140,190,190,'#D9C35C');[ely(t,16,178+i*36,34,aci=-2) for i,t in enumerate(('Pump 2 hums','above 40 %.','Not a fault.','          K.'))]
kag('NOT2',4,340,190,190,'#D8D3C2');[ely(t,16,376+i*36,34,'#7A1F1A',aci=1) for i,t in enumerate(('Nozzle 3:','8 min warm','up FIRST','every time'))]
kag('NOT3',1540,1822,200,200,'#C9D3A0');[ely(t,1552,1862+i*38,36,aci=-1) for i,t in enumerate(('The tomatoes','drink more','than I do','     - M.'))]
kag('LISTE',204,140,236,390,'#DAD5C4',leke=2);yazi('SHIFT CHECK',322,166,30)
for i,t in enumerate(('Cabin pressure','Oxygen tank level','Water filter','Heat loop','Tool count','Air filter','Fire bottle','Floor clear')):
    y=196+i*38;k.set_source_rgb(*rgb('#23272B'));k.set_line_width(2);k.rectangle(216,y,18,18);k.stroke();yazi(t,244,y+9,24,o=0)
    if i!=4: k.set_source_rgb(*rgb('#22304A'));k.set_line_width(3.4);k.move_to(217,y+9);k.line_to(224,y+17);k.line_to(238,y-5);k.stroke()
ely('1 short: 13 mm',222,520,24,'#7A1F1A',-3)
kag('CIZIM',450,140,400,270,'#27496E');k.set_source_rgba(.85,.9,.95,.85);k.set_line_width(2);k.rectangle(462,152,376,246);k.stroke()
for q in range(1,9): k.set_source_rgba(.8,.88,.95,.13);k.set_line_width(1);k.move_to(462+q*42,152);k.line_to(462+q*42,398);k.stroke();k.move_to(462,152+q*27);k.line_to(838,152+q*27);k.stroke()
k.set_source_rgba(.88,.93,.97,.9);k.set_line_width(2.4);k.arc(570,270,62,0,7);k.stroke();k.arc(570,270,40,0,7);k.stroke();k.arc(570,270,9,0,7);k.stroke()
for q in range(6): a=q*math.pi/3;k.arc(570+math.cos(a)*51,270+math.sin(a)*51,5,0,7);k.stroke()
k.rectangle(690,212,96,116);k.stroke();k.rectangle(706,232,64,76);k.stroke();k.set_line_width(1.2);[(k.move_to(a,b),k.line_to(p,q),k.stroke()) for a,b,p,q in((492,270,650,270),(570,190,570,352),(676,270,800,270),(690,345,786,345),(690,340,690,350),(786,340,786,350))];yazi('PUMP SEAL, 118 mm',650,380,24,'#DCE6EE');ely('use the soft one!',600,186,28,'#F0E3A0',-4)
kag('COCUK',860,140,160,200,'#DEDACB')                    # çocuk resmi: roket, ay, iki kişi
k.set_line_cap(c.LINE_CAP_ROUND)
def kal(P,r,w=5): k.set_source_rgb(*rgb(r));k.set_line_width(w);k.move_to(*P[0]);[k.line_to(*q) for q in P[1:]];k.stroke()
kal([(925,270),(922,205),(940,172),(958,206),(956,272),(925,270)],'#B0382E');kal([(922,268),(908,288),(927,280)],'#B0382E');kal([(956,268),(972,290),(953,280)],'#B0382E');kal([(932,284),(936,304),(941,288),(946,306),(950,286)],'#D98A22',6);k.set_source_rgb(*rgb('#2C5F9A'));k.set_line_width(4);k.arc(940,214,9,0,7);k.stroke();k.set_source_rgb(*rgb('#8C8C84'));k.arc(990,172,20,0,7);k.stroke();[(k.arc(980+q*9,166+q*7,3,0,7),k.stroke()) for q in(0,1)]
for x_ in(878,1000): k.set_source_rgb(*rgb('#2F7A45'));k.arc(x_,268,8,0,7);k.stroke();kal([(x_,277),(x_,304),(x_-8,322)],'#2F7A45',4);kal([(x_,304),(x_+8,322)],'#2F7A45',4);kal([(x_-11,290),(x_+11,284)],'#2F7A45',4)
ely('for papa',868,168,24,'#66418A',-6)
kag('TAKVIM',860,350,160,190,'#DAD5C4');dik(860,350,160,34,'#A62B22',.95);yazi('SOL COUNT',940,367,26,'#F0E9DA')
for i in range(35):
    x_,y_=870+(i%7)*21,392+(i//7)*28;yazi(str(i+1),x_+9,y_+10,16)
    if i<23: kal([(x_+1,y_+2),(x_+17,y_+18)],'#A62B22',2.2)
yer('FOTO',450,420,150,150);dik(450,420,150,150,'#D9D4C6',.5+.5/2);dik(460,430,130,104,'#8E8264',.5+.3/2)      # renksiz, hayali: kapı önünde üç kişinin gölgesi
dik(460,490,130,44,'#5C5138');[ (k.set_source_rgb(*rgb(r)),k.arc(x_,y_,b_,0,7),k.fill(),dik(x_-b_*1.3,y_+b_*.8,b_*2.6,b_*4.4,r)) for x_,y_,b_,r in((498,468,8,'#3A3024'),(526,464,9,'#2E261C'),(551,488,6,'#4A3D2C'))];ely('summer, home',470,560,24)
yer('BANT',610,420,230,40);dik(610,420,230,40,'#9A9C98',.5+.35/2);[dik(610+q*9,420,2,40,'#8B8D89') for q in range(26)]
yer('ILKYARDIM',610,470,100,100);dik(610,470,100,100,'#DAD8CF',.5+.5/2);dik(648,484,24,72,'#2F7A45');dik(624,508,72,24,'#2F7A45')
yer('YAMA',720,470,130,96);dik(720,470,130,96,'#B9BCBD',.12);[(k.set_source_rgb(*rgb('#6E7272')),k.arc(x_,y_,4,0,7),k.fill()) for x_ in(730,785,840) for y_ in(480,556)];ely('held since',740,512,26,'#1C1C1D');ely('sol 9',766,540,26,'#1C1C1D')
yer('POSTER',1540,262,240,304);dik(1540,262,240,304,'#C9B98C',.5+.8/2);dik(1552,274,216,196,'#A8442E',.5+.8/2)      # iş güvenliği afişi: kuşak bağlı anahtar
kal([(1590,440),(1690,330)],'#E8DFC4',18);k.set_source_rgb(*rgb('#E8DFC4'));k.set_line_width(15);k.arc(1705,314,22,.2,4.6);k.stroke();k.set_source_rgb(*rgb('#1D1D1F'));k.set_line_width(5);k.move_to(1590,440);k.curve_to(1640,480,1700,380,1760,460);k.stroke();yazi('A LOOSE TOOL',1660,496,36);yazi('IS A BULLET',1660,534,36,'#A8442E')
yer('SANDIK',520,1824,500,200);dik(520,1824,500,200,'#6E7365',.5+.7/2);yazi('A9  CARGO 014',770,1880,64,'#D9D4C6');yazi('THIS SIDE UP    HANDLE BY STRAPS',770,1950,34,'#D9D4C6');[dik(560+q*380,1980,60,8,'#D9D4C6') for q in(0,1)]
yer('KARTON',1030,1824,500,200);dik(1030,1824,500,200,'#9C7B52',.5+.9/2);yazi('FILTERS  x 24',1280,1890,58,'#3A2A18');yazi('KEEP DRY',1280,1955,38,'#3A2A18');[dik(1030,1824+q*8,500,1,'#93734B') for q in range(25)]
yer('KIR',1790,262,250,300)                              # yer lekesi: yağ izi (koyu levha üstünde görünür)
dik(1790,262,250,300,'#3A3D40',.5+.2/2)
rng.bit_generator.state=_st                              # aşınma dokuları eskisiyle aynı kalsın
