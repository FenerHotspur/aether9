# Dönüm noktası filmleri (11-13: 24 Aralık, 14-18: 25 Aralık, 19-21: 26 Aralık videoları). Üçüncü değişken verilirse yalnız o numaradan sonrakiler üretilir. Ses, marka ve karışım a9_film_uret.py ile aynıdır; müzikleri kendilerine özeldir.
# Kullanım: python a9_film_donum.py <kokoro.onnx> <voices.bin>
import os
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "a9_film_uret.py"); _s = open(_p, encoding="utf-8").read()
_i = _s.index("\nF = [\n"); _j = _s.index("\ndef soyle(")
_s = _s[:_i] + '''
F = [
 ("2383b46e", "STAGING", -15, [(.7, "One engine has given all it had.", .84), (3.7, "A ring of sparks, and it is gone.", .84), (6.9, "The next one carries on alone.", .82)], [], "kademe"),
 ("fbe0daf5t", "FIRST LIGHT ON THE MOON", 2, [(.6, "For four billion years, nobody lit a lamp here.", .84), (4.3, "Tonight, one window.", .78), (7.2, "And then another.", .78)], [], "isik"),
 ("026ee2aa", "DEPARTURE", -15, [(.8, "There is no last call.", .82), (3.4, "The engines come on, and the cities slide away.", .84), (7.3, "Next stop, Mars.", .80)], [], "yola"),
 ("64a3549ft", "TOUCHDOWN", -9, [(.8, "The air is thin here. It barely holds you.", .84), (5.9, "The dust settles.", .80), (8.0, "Somebody is here.", .78)], [], "mars"),
 ("e1f16338", "HOME", -9, [(.5, "Three circles, and the sea.", .82), (5.0, "The metal is still hot.", .82), (8.1, "Welcome home.", .78)], [], "ev"),
 ("287019dc", "ONE STEP", -10, [(.6, "The last rung.", .80), (5.3, "The ground takes the shape of a boot.", .84), (8.2, "And keeps it.", .78)], [], "adim"),
 ("3b05c130", "RED GROUND", -9, [(.7, "Seven months, for one small ladder.", .84), (4.9, "Here, the sand moves by itself.", .84), (7.6, "And the sunset is blue.", .84)], [], "kizil"),
 ("b778d802", "FIRST FIRE", -10, [(.4, "Wet snow, and a few warm lamps.", .88), (5.0, "Nobody here has done this before.", .84), (8.2, "It climbs.", .78)], [], "ates"),
 ("c1ea2612", "FIRST WATER", -9, [(.7, "This ice is older than anyone who ever felt thirsty.", .84), (5.2, "One drop.", .78), (7.6, "Then another.", .78)], [], "su"),
 ("b7ea2612", "A POINT OF LIGHT", -9, [(.7, "Everyone he knows is behind his thumb.", .82), (4.9, "The house. The road. The porch light.", .80), (8.3, "Still on.", .76)], [], "nokta"),
 ("a5ea2612", "MARS ORBIT", -9, [(.7, "Two hundred days, and then it fills the window.", .84), (5.2, "Nobody says anything.", .80), (7.6, "Nobody has to.", .80)], [], "yorunge")]''' + _s[_j:]
_s = _s.replace('    G[tur]();', '''    G["kademe"] = lambda: (alt(38.89, .055), yay((77.8, 116.5), -.5, 4.6, 380, .050, 1.5, 1.2), yay((103.8, 155.6, 233.1), 4.6, 10.6, 760, .070, 2.0), can(622.3, 3.6, .016))
    G["isik"] = lambda: (alt(32.7, .035), yay((130.8, 196), 1.9, 10.6, 420, .036, 3), yay((164.8, 246.9, 329.6), 6.4, 10.6, 900, .060, 2.4), can(659.3, 2.1, .022), can(987.8, 6.6, .020))
    G["yola"] = lambda: (alt(41.2, .06), yay((82.4, 123.5, 185), -.5, 5.2, 440, .055, 3), yay((98, 146.8, 220, 370), 4.8, 10.6, 1000, .090, 3.4, 1.8), can(740, .9, .014), can(554.4, 8.1, .018))
    G["mars"] = lambda: (alt(38.89, .055), yay((77.8, 116.5), -.5, 5.6, 380, .050, 1.8, 1.6), yay((92.5, 138.6, 207.7), 5.4, 10.6, 700, .062, 2.4), can(554.4, 7.7, .018))
    G["ev"] = lambda: (alt(36.71, .05), yay((73.4, 110, 146.8), -.5, 5, 420, .050, 1.5), yay((98, 146.8, 185, 293.7), 4.2, 10.6, 1000, .085, 3, 1.6), can(587.3, 4.4, .016), can(740, 7.8, .020))
    G["adim"] = lambda: (alt(36.71, .035), yay((146.8, 220), 4.9, 10.6, 460, .050, 2.2, 1.4), yay((185, 293.7, 329.6), 7.2, 10.6, 900, .055, 2.2), can(440, .5, .014), can(740, 5.1, .020), can(880, 8.0, .016))
    G["kizil"] = lambda: (alt(34.65, .05), yay((69.3, 103.8), -.5, 6.2, 360, .045, 1.8, 1.8), yay((138.6, 207.7, 261.6), 6.0, 10.6, 820, .075, 2.4, 1.4), can(415.3, 3.0, .012), can(622.3, 7.9, .020))
    G["ates"] = lambda: (alt(41.2, .055), yay((82.4, 123.5), .8, 6, 340, .045, 1.4, 1.6), yay((82.4, 164.8, 196, 246.9), 3.6, 10.6, 780, .080, 2.8, 1.4), can(493.9, .4, .012), can(659.3, 7.8, .018))
    G["su"] = lambda: (alt(36.71, .035), yay((146.8, 220), 1.2, 6.2, 420, .034, 2.4, 1.4), yay((185, 277.2, 370), 5.4, 10.6, 860, .058, 2.4), can(880, 5.1, .024), can(1108.7, 7.5, .020))
    G["nokta"] = lambda: (alt(32.7, .045), yay((65.4, 98, 155.6), -.5, 5.2, 360, .044, 2.4, 1.6), yay((130.8, 196, 246.9, 329.6), 4.8, 10.6, 780, .070, 3.0, 1.6), can(659.3, .6, .014), can(523.3, 8.2, .024))
    G["yorunge"] = lambda: (alt(34.65, .06), yay((69.3, 103.8, 155.6), -.5, 5.6, 420, .052, 3.0, 1.4), yay((92.5, 138.6, 207.7, 311.1), 5.0, 10.6, 940, .080, 2.6, 1.6), can(622.3, 7.9, .018))
    G[tur]();''').replace("enumerate(F, 1)", "enumerate(F, 11)").replace('"filmler.json"', '"filmler_donum.json"').replace("os.path.abspath(__file__)", repr(_p))
import sys as _y
if len(_y.argv) > 3:      # yalnız yenileri üret, eskilerin kaydını koru
    _n = int(_y.argv[3]); _s = _s.replace("for i, (kod, ad, db, sat, tel, tur) in enumerate(F, 11):", "R = [q for q in json.load(open(os.path.join(K, 'filmler_donum.json'), encoding='utf-8')) if q['no'] < %d]\n    for i, (kod, ad, db, sat, tel, tur) in enumerate(F[%d:], %d):" % (_n, _n - 11, _n))
exec(compile(_s, _p, "exec"))
