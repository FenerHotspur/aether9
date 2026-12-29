"""Files one of the owner's picture kits: copies, register rows, one EKSIKLER row.
python3 Tools/a9_paket_ekle.py <kit name> <phase> <target folder under Kaynak_Varliklar> "<EKSIKLER row without key>" src=name ..."""
import sys, csv, cv2, shutil, re, collections
kit, faz, hedef, satir, *dos = sys.argv[1:]
p = 'Documentation/SAHIBIN_PAKETLERI.csv'
r = list(csv.reader(open(p, encoding='utf-8-sig'))); n = int(r[-1][0])
if any(x[1] == kit for x in r): sys.exit('already filed')
for d in dos:
    s, ad = d.split('=')
    y = f'Kaynak_Varliklar/{hedef}/{ad}.jpg'; shutil.copy(s, y); im = cv2.imread(y); n += 1
    r.append([str(n), kit, ad + '.jpg', str(im.shape[1]), str(im.shape[0]), 'evet', f'{hedef}/{ad}.jpg', faz])
csv.writer(open(p, 'w', encoding='utf-8-sig', newline='')).writerows(r)
if satir == '-': sys.exit(print(len(r) - 1, 'pictures; no new row'))
f = 'Documentation/EKSIKLER.md'; t = open(f, encoding='utf-8').read().split('\n')
z = [(int(m.group(1)), i) for i, l in enumerate(t) if (m := re.match(r'\| Z(\d+) ', l))]
t.insert(z[-1][1] + 1, f'| Z{z[-1][0]+1} | {satir} |'); open(f, 'w', encoding='utf-8').write('\n'.join(t))
P = collections.Counter(x[1] for x in r[1:]); print(len(r) - 1, 'pictures', len(P), 'kits, row Z', z[-1][0] + 1)
