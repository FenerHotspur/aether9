# özel düğüm kodunda girdi adını yeniden tanımlayan yerel değişken arar
import re,ast,sys,glob
for f in glob.glob('/home/claude/aether9/Tools/a9_*kur.py'):
    s=open(f,encoding='utf-8').read()
    for m in re.finditer(r"m\.h\(",s):
        i=m.end();d=1;j=i;q=None
        while j<len(s) and d:
            c=s[j]
            if q:
                if c=='\\': j+=1
                elif s.startswith(q,j): j+=len(q)-1;q=None
            elif s.startswith("'''",j) or s.startswith('"""',j): q=s[j:j+3];j+=2
            elif c in '\'"': q=c
            elif c in '([{': d+=1
            elif c in ')]}': d-=1
            j+=1
        b=s[i:j-1]
        try: t=ast.parse('h('+b+')').body[0].value
        except Exception: continue
        kod=''.join(n.value for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str) and len(n.value)>8)
        yer=set(re.findall(r"\bfloat[234]?\s+(\w+)\s*=",kod))
        for dd in re.findall(r"\bfloat[234]?\s+([^;(){}]*=[^;]*);",kod): yer|=set(re.findall(r",(\w+)=(?!=)",dd))
        g=[a.arg.lower() for a in t.keywords if a.arg];c={q for q in g if g.count(q)>1}
        if c: print('HARF',f.split('/')[-1],s[:m.start()].count('\n')+1,c)
        k={a.arg for a in t.keywords if a.arg}&yer
        if k: print(f.split('/')[-1],s[:m.start()].count('\n')+1,k)
