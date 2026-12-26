"""Baslikta ayni imzayla iki kez yazilmis uye islevlerini bulur (C2535). Kullanim: python3 -I Tools/a9_cift_uye.py"""
import re,glob,collections,sys
k=0
for f in glob.glob('Source/Aether9/Public/**/*.h',recursive=True):
    t=re.sub(r'//[^\n]*|/\*.*?\*/','',open(f,encoding='utf-8-sig').read(),flags=re.S)
    for par in re.split(r'\n(?=(?:class|struct)\s)',t):
        s=collections.Counter()
        for m in re.finditer(r'^\t(?:virtual |static )?[\w:<>*& ]+?[ *&](\w+)\(([^;{]*?)\)(?: const)?(?: override)?;',par,re.M):
            s[(m[1],re.sub(r'\s*=[^,]+|\b\w+(?=\s*(?:,|$))','',m[2]).replace(' ',''))]+=1
        for a,n in s.items():
            if n>1: print(f,a); k+=1
print('cift uye:',k); sys.exit(k>0)
