# Kökleri oyuna hazırlar: /tmp/{ozgurluk,hayret,insanlik}.npz -> Kaynak_Varliklar/08_Ses/Dunya_Muzigi/*.ogg.  Üç tema da önce üretilmiş olmalı.
import json; from duzen import *
O = {}
for d, on in (('ozgurluk', 'OZG'), ('hayret', 'HAY'), ('insanlik', 'INS')):
    Z = np.load('/tmp/%s.npz' % d); t = np.abs(sum(Z[a].astype('f8') for a in Z)).max(); g = .80 / t      # temanın bütün kökleri birlikte taşmaz
    for a in Z: y = KOK + '%s_%s.ogg' % (on, a); yazdir(Z[a] * g, y, 5); O['%s_%s' % (on, a)] = dict(sn=round(len(Z[a]) / SR, 4), **lufs(y))
    print(d, 'kazanç %.2f' % g)
json.dump(O, open(KOK + 'olcum.json', 'w'), indent=1); print(json.dumps(O)[:1500])
