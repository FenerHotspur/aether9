# Eksik başlık avcısı: birleşik derlemede komşu dosyanın başlığı sayesinde geçen kaynaklar, yeni bir .cpp eklenince kırılır (28 Aralık 22:28, 11 dakikalık derleme boşa gitti). Derlemeden önce burada yakalanır.
#   python3 Tools/a9_basliklar.py
import re,os,glob,functools,sys
K='Source/Aether9/';H={};D={}
for f in glob.glob(K+'P*/**/*.h',recursive=True):
    s=open(f,encoding='utf-8',errors='ignore').read()
    for m in re.finditer(r'^\s*(?:class|struct)\s+(?:AETHER9_API\s+)?([UAF]A?9?\w+)\s*(?:final\s*)?(?::|\{|\n\{)',s,re.M): D.setdefault(m.group(1),f)
def bul(i,f):
    for k in(K+'Public/',K+'Private/',os.path.dirname(f)+'/'):
        if os.path.exists(k+i): return os.path.normpath(k+i)
@functools.lru_cache(None)
def ic(f):
    r={os.path.normpath(f)};y=[f]
    while y:
        g=y.pop()
        for i in re.findall(r'^\s*#include "([^"]+)"',open(g,encoding='utf-8',errors='ignore').read(),re.M):
            b=bul(i,g)
            if b and b not in r: r.add(b);y.append(b)
    return r
n=0
for f in sorted(glob.glob(K+'Private/**/*.cpp',recursive=True)):
    s=re.sub(r'//.*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"','',open(f,encoding='utf-8',errors='ignore').read());var=ic(f)
    for c in set(re.findall(r'(?:GetSubsystem<|Cast<|TActorIterator<|\b)([UA]A?9?\w+?)(?:>|::)',s)):
        if c in D and os.path.normpath(D[c]) not in var and not re.search(r'\b(?:class|struct)\s+(?:\w+_API\s+)?%s\s*(?::|\{)'%c,s): print(f[len(K):],c,D[c][len(K):]);n+=1
for f in glob.glob(K+'P*/**/*.h',recursive=True):      # başlığın içinde, yalnız adı bilinen sınıfın işaretçisi kullanılıyor mu
    s=re.sub(r'//.*','',open(f,encoding='utf-8',errors='ignore').read());var=ic(f)
    for c,m in re.findall(r'(?:TWeakObjectPtr|TObjectPtr)<(\w+)>\s+(\w+)',s):
        if c in D and os.path.normpath(D[c]) not in var and (re.search(r'\{[^{}\n]*\b%s\s*(?:=[^=]|->|\.Get\(\)->)'%m,s) or re.search(r'%s\.IsValid\(\)[^;\n]*\{'%m,s)): print('BASLIK',f[len(K):],c,m);n+=1
# motor sınıfı başka sınıfın üyesi olarak ileri bildirilmiş, burada üstünden -> ile işlev çağrılıyor (29 Aralık 04:49: UBoxComponent, 6 dakikalık derleme boşa gitti)
UYE={}
for f in glob.glob(K+'P*/**/*.h',recursive=True):
    t=re.sub(r'//.*','',open(f,encoding='utf-8',errors='ignore').read())
    for c,m in re.findall(r'TObjectPtr<(?:class\s+)?(U\w+Component)>\s+(\w+)\s*[;=]',t):
        if re.search(r'class\s+%s\s*;'%c,t) or 'class '+c in t: UYE.setdefault((c,m),f)
for f in sorted(glob.glob(K+'Private/**/*.cpp',recursive=True)):
    s=re.sub(r'//.*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"','',open(f,encoding='utf-8',errors='ignore').read());var=ic(f);inc=set()
    for g in var: inc|=set(re.findall(r'^\s*#include "([^"]+)"',open(g,encoding='utf-8',errors='ignore').read(),re.M))
    for (c,m),h in UYE.items():
        if h in var and re.search(r'It->%s\s*->|\w+->%s->'%(m,m),s) and not any(i.endswith('/'+c[1:]+'.h') for i in inc) and os.path.normpath(h)!=os.path.normpath(f.replace('Private','Public')[:-3]+'h'): print('MOTOR',f[len(K):],c,m);n+=1
print('eksik',n);sys.exit(n>0)

# Parantez dengesi (29 Aralık 2026, iş 134): fazla bir } yarım saatlik derlemeyi boşa çalıştırdı.
import glob as _g, re as _r
for _f in _g.glob('Source/Aether9/**/*.cpp', recursive=True) + _g.glob('Source/Aether9/**/*.h', recursive=True):
    _s = _r.sub(r'''//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])+\'''', '', open(_f, encoding='utf-8', errors='replace').read(), flags=_r.S)
    _d = [_s.count(a) - _s.count(b) for a, b in ('{}', '()', '[]')]
    if any(_d): print('PARANTEZ', _f, _d)
