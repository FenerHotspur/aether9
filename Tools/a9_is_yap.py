import re,sys
s=open('/mnt/user-data/outputs/a9/FSR_Is133.bat',newline='').read();nl='\r\n' if '\r\n' in s else '\n'
KUR=sys.argv[1].split();TEST=sys.argv[2].split();no=sys.argv[3]
bas=s[:s.index('start "" /wait')];kuyruk=s[s.index('if exist Saved\\Eski_Asil (rd /S /Q Saved\\Screenshots'):]
b=[l for l in s.split(nl) if 'a9_kos.py a9_ys_kur.py' in l][0]
o=bas
for k in KUR: o+=b.replace('a9_ys_kur',k)+nl+'echo %s %%TIME%%>> %%D%%'%k+nl
for t in TEST:
    if t.startswith('@'): o+='set "MM=%M%"'+nl+'set "M=/Game/_Project/Maps/A9_Demo_Kokpit"'+nl+'call :kos %s 0 0'%t[1:]+nl+'set "M=%MM%"'+nl
    else: o+='call :kos %s 0 0'%t+nl
    o+='findstr /c:"Failed to compile Material" Saved\\Logs\\A9_ge_%s.log >NUL && echo MALZEME HATASI %s>> %%D%%'%(t.strip('@'),t.strip('@'))+nl
open('/mnt/user-data/outputs/a9/FSR_Is%s.bat'%no,'w',newline='').write(o+kuyruk)
