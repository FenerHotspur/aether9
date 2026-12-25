# Dönüm noktası filmleri (11-13: 24 Aralık, 14-15: 25 Aralık videoları). Üçüncü değişken verilirse yalnız o numaradan sonrakiler üretilir. Ses, marka ve karışım a9_film_uret.py ile aynıdır; müzikleri kendilerine özeldir.
# Kullanım: python a9_film_donum.py <kokoro.onnx> <voices.bin>
import os
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "a9_film_uret.py"); _s = open(_p, encoding="utf-8").read()
_i = _s.index("\nF = [\n"); _j = _s.index("\ndef soyle(")
_s = _s[:_i] + '''
F = [
 ("2383b46e", "STAGING", -15, [(.7, "One engine has given all it had.", .84), (3.7, "A ring of sparks, and it is gone.", .84), (6.9, "The next one carries on alone.", .82)], [], "kademe"),
 ("fbe0daf5t", "FIRST LIGHT ON THE MOON", 2, [(.6, "For four billion years, nobody lit a lamp here.", .84), (4.3, "Tonight, one window.", .78), (7.2, "And then another.", .78)], [], "isik"),
 ("026ee2aa", "DEPARTURE", -15, [(.8, "There is no last call.", .82), (3.4, "The engines come on, and the cities slide away.", .84), (7.3, "Next stop, Mars.", .80)], [], "yola"),
 ("17c1bf4et", "TOUCHDOWN", -9, [(.8, "The air is thin here. It barely holds you.", .84), (5.9, "The dust settles.", .80), (8.0, "Somebody is here.", .78)], [], "mars"),
 ("e1f16338", "HOME", -9, [(.5, "Three circles, and the sea.", .82), (5.0, "The metal is still hot.", .82), (8.1, "Welcome home.", .78)], [], "ev")]''' + _s[_j:]
_s = _s.replace('    G[tur]();', '''    G["kademe"] = lambda: (alt(38.89, .055), yay((77.8, 116.5), -.5, 4.6, 380, .050, 1.5, 1.2), yay((103.8, 155.6, 233.1), 4.6, 10.6, 760, .070, 2.0), can(622.3, 3.6, .016))
    G["isik"] = lambda: (alt(32.7, .035), yay((130.8, 196), 1.9, 10.6, 420, .036, 3), yay((164.8, 246.9, 329.6), 6.4, 10.6, 900, .060, 2.4), can(659.3, 2.1, .022), can(987.8, 6.6, .020))
    G["yola"] = lambda: (alt(41.2, .06), yay((82.4, 123.5, 185), -.5, 5.2, 440, .055, 3), yay((98, 146.8, 220, 370), 4.8, 10.6, 1000, .090, 3.4, 1.8), can(740, .9, .014), can(554.4, 8.1, .018))
    G["mars"] = lambda: (alt(38.89, .055), yay((77.8, 116.5), -.5, 5.6, 380, .050, 1.8, 1.6), yay((92.5, 138.6, 207.7), 5.4, 10.6, 700, .062, 2.4), can(554.4, 7.7, .018))
    G["ev"] = lambda: (alt(36.71, .05), yay((73.4, 110, 146.8), -.5, 5, 420, .050, 1.5), yay((98, 146.8, 185, 293.7), 4.2, 10.6, 1000, .085, 3, 1.6), can(587.3, 4.4, .016), can(740, 7.8, .020))
    G[tur]();''').replace("enumerate(F, 1)", "enumerate(F, 11)").replace('"filmler.json"', '"filmler_donum.json"').replace("os.path.abspath(__file__)", repr(_p))
import sys as _y
if len(_y.argv) > 3:      # yalnız yenileri üret, eskilerin kaydını koru
    _n = int(_y.argv[3]); _s = _s.replace("for i, (kod, ad, db, sat, tel, tur) in enumerate(F, 11):", "R = [q for q in json.load(open(os.path.join(K, 'filmler_donum.json'), encoding='utf-8')) if q['no'] < %d]\n    for i, (kod, ad, db, sat, tel, tur) in enumerate(F[%d:], %d):" % (_n, _n - 11, _n))
exec(compile(_s, _p, "exec"))
