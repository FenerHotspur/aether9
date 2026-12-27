# Resimli envanter sayfası (Aşama 1). python3 -I Tools/a9_envanter_galeri.py <Envanter klasörü> <tablo.xlsx> <çıktı.html>
import sys,os,io,json,base64,re
from PIL import Image
from openpyxl import load_workbook
E,X,C=sys.argv[1:4];AD={'Aether9':'oyun','CityPark deposu':'citypark','CitySample deposu':'citysample'}
R={}
for k in AD.values():
    p=f'{E}/{k}.jsonl'
    if os.path.exists(p):
        for l in open(p,encoding='utf-8'):
            d=json.loads(l)
            if d.get('r'): R[(k,d['p'])]=f"{E}/{k}_resim/{d['r']}"
W=load_workbook(X,read_only=True)['Envanter'];it=W.iter_rows(values_only=True);B=next(it);o=[]
i={b:n for n,b in enumerate(B)}
for r in it:
    p=f"{r[i['Klasör']]}/{r[i['Ad']]}";f=R.get((AD[r[i['Proje']]],p))
    if not f or not os.path.exists(f): continue
    try: im=Image.open(f).convert('RGB');im.thumbnail((112,112))
    except Exception: continue
    b=io.BytesIO();im.save(b,'JPEG',quality=62);o.append([r[i['Ad']],r[i['Tür']],r[i['Klasör']],r[i['Proje']],r[i['Sınıf']],1 if r[i['Korumalı (Ay/Mars)']] else 0,r[i['Çalışma durumu']],r[i['Üçgen']] or 0,r[i['Ölçü (cm)']] or '',base64.b64encode(b.getvalue()).decode()])
H='''<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aether9 varlık galerisi</title><style>
:root{color-scheme:light dark;--z:light-dark(#f4f2ec,#14171a);--y:light-dark(#fff,#1e2327);--m:light-dark(#20262b,#e9e6df);--s:light-dark(#5d666d,#9aa4ab);--v:light-dark(#a4481f,#e08a5b)}
*{box-sizing:border-box}body{margin:0;background:var(--z);color:var(--m);font:15px/1.45 system-ui,sans-serif}header{position:sticky;top:0;background:var(--z);padding:12px 14px;border-bottom:1px solid var(--s);z-index:2}h1{font-size:18px;margin:0 0 8px}
.f{display:flex;flex-wrap:wrap;gap:8px}input,select{font:inherit;color:inherit;background:var(--y);border:1px solid var(--s);border-radius:6px;padding:8px;min-width:0}input{flex:1 1 180px}select{flex:1 1 130px}#n{color:var(--s);margin-top:6px}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(148px,1fr));gap:10px;padding:14px}article{background:var(--y);border-radius:8px;padding:8px;overflow:hidden}img{width:100%;aspect-ratio:1;object-fit:contain;background:#30363b;border-radius:5px}b{display:block;font-size:13px;overflow-wrap:anywhere;margin-top:6px}small{color:var(--s);display:block;overflow-wrap:anywhere}.k{color:var(--v);font-weight:600}button{font:inherit;margin:0 14px 24px;padding:10px 16px;border-radius:6px;border:1px solid var(--s);background:var(--y);color:inherit}</style></head><body>
<header><h1>Aether9 varlık galerisi</h1><div class="f"><input id="a" placeholder="Ad ya da klasör ara" aria-label="Ara"><select id="p" aria-label="Proje"><option value="">Bütün projeler</option></select><select id="t" aria-label="Tür"><option value="">Bütün türler</option></select><select id="s" aria-label="Sınıf"><option value="">Bütün sınıflar</option></select></div><div id="n"></div></header><main id="g"></main><button id="d">Daha fazla göster</button>
<script>const V=__V__;const $=i=>document.getElementById(i);for(const[i,k]of[['p',3],['t',1],['s',4]])for(const v of[...new Set(V.map(x=>x[k]))].sort())$(i).add(new Option(v,v));let L=[],k=0;
function ek(){const f=document.createDocumentFragment();for(const x of L.slice(k,k+120)){const a=document.createElement('article'),m=new Image();m.loading='lazy';m.alt='';m.src='data:image/jpeg;base64,'+x[9];const b=document.createElement('b');b.textContent=x[0];a.append(m,b);for(const s of[x[1]+(x[7]?' · '+x[7].toLocaleString('tr')+' üçgen':''),x[8]?x[8]+' cm':'',x[2],x[4]+' · '+x[6]])if(s){const e=document.createElement('small');e.textContent=s;a.append(e)}if(x[5]){const e=document.createElement('small');e.className='k';e.textContent='Korumalı: Ay / Mars / uzay';a.append(e)}f.append(a)}$('g').append(f);k+=120;$('d').hidden=k>=L.length}
function su(){const q=$('a').value.toLocaleLowerCase('tr');L=V.filter(x=>(!q||(x[0]+x[2]).toLocaleLowerCase('tr').includes(q))&&(!$('p').value||x[3]==$('p').value)&&(!$('t').value||x[1]==$('t').value)&&(!$('s').value||x[4]==$('s').value));k=0;$('g').textContent='';$('n').textContent=L.length.toLocaleString('tr')+' resimli varlık';ek()}
for(const i of['a','p','t','s'])$(i).addEventListener('input',su);$('d').onclick=ek;su()</script></body></html>'''
open(C,'w',encoding='utf-8').write(H.replace('__V__',json.dumps(o,ensure_ascii=False).replace('</','<\\/')));print(len(o),'resim',os.path.getsize(C)/1e6,'MB')
