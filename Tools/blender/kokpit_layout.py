# Aether9 kokpit v3 - YERLESIM (dis gövdeyle ayni koordinat): Blender metre, +X ileri, +Y SOL (komutan/CDR), +Z yukari.
# Dis govde (build_exterior.py) olculeri: kabin sekizgen merkez (0.75,0,4.55) R=1.17 (TAHMIN ~92 in),
# kabin x 0.15..1.25, on pah 1.25..1.45 (kapak R*0.80), pencereler x=1.45 yuzunde, kapak (hatch) z 3.62..4.42.
# Kural: hicbir ic parca dis kabugun disina tasmaz (kokpit_sigma_testi ile dogrulanir).
import math
WALL = 0.05                     # kabuk + yalitim (TAHMIN)
CAB_C = (0.75, 0.0, 4.55); CAB_R = 1.17; RI = CAB_R - WALL       # ic yaricap 1.12
X_BACK, X_RING, X_CAP = 0.15, 1.25, 1.45 - WALL                    # ic on yuz x=1.40
RI_CAP = 0.80 * RI
Z_FLOOR = 3.66                  # zemin (kapak esigi 3.62 ile hizali)
Z_CEIL = CAB_C[2] + RI*math.cos(math.radians(22.5))                # 5.585
EYE_H = 1.56                    # zemine gore goz (giysili, kemerle asagi cekilmis; TAHMIN)
EYE_CDR = (0.72, 0.40, Z_FLOOR + EYE_H)
EYE_LMP = (0.72, -0.40, Z_FLOOR + EYE_H)
# dis pencere trapezleri (build_exterior ile birebir): (y_ust_ic, y_ust_dis, y_alt_dis, y_alt_ic), z_ust, z_alt
WIN = {"ust_z": 5.32, "alt_z": 4.74, "y_ust": (0.14, 0.70), "y_alt": (0.24, 0.56)}
HATCH = {"y": (-0.40, 0.40), "z": (3.62, 4.43)}
# PANEL TANIMLARI: ad: (y0, y1, z0, z1, egim_derece (ust one yatik), derinlik, icerik, tur)
#  tur: TARIHI = Apollo LM'de karsiligi olan;  KURGU = Aether9 alternatif tarih eklemesi
PANELS = {
 "P1_CDR_Ana":     (0.08, 0.82, 4.45, 4.72, 18, 0.20, "FDAI-1, capraz gosterge, irtifa/hiz serit gostergesi, uyari lamba matrisi, ANA ALARM", "TARIHI (LM panel 1)"),
 "P1_CDR_Alt":     (0.42, 0.80, 4.12, 4.45, 12, 0.34, "CRT osiloskop (sol)", "KURGU (LM'de CRT yok)"),
 "P2_LMP_Ana":     (-0.82, -0.08, 4.45, 4.72, 18, 0.20, "FDAI-2, RCS/itki gostergeleri (4), uyari lamba matrisi, ANA ALARM", "TARIHI (LM panel 2)"),
 "P2_LMP_Alt":     (-0.80, -0.42, 4.12, 4.45, 12, 0.34, "CRT osiloskop (sag)", "KURGU"),
 "P3_Orta_Kolon":  (-0.12, 0.12, 4.72, 5.04, 8, 0.14, "gorev zamanlayici (davul sayac), olay zamanlayici, ABORT / ABORT STAGE korumali dugmeler, 2 doner secici", "TARIHI (LM panel 1/3 islevleri)"),
 "P4_DSKY":        (-0.12, 0.12, 4.46, 4.68, 32, 0.18, "DSKY: 14 durum lambasi, EL ekran (PROG/VERB/NOUN + 3x5 hane), 19 tus", "TARIHI (LM panel 4)"),
 "P5_CDR_Alt_Dis": (0.42, 0.68, 3.88, 4.08, 25, 0.16, "aydinlatma reostalari (4 bakelit dugme), 6 toggle, olcum saati", "TARIHI (LM panel 5)"),
 "P6_LMP_Alt_Dis": (-0.68, -0.42, 3.88, 4.08, 25, 0.16, "DEDA tus takimi (16 tus) + 6 hane ekran", "TARIHI (LM panel 6, AGS)"),
}
SIDE = {   # yan duvarlar: (x0, x1, z0, z1, duvar, icerik)
 "P11_CDR_Sigorta_Ust": (0.35, 1.18, None, None, "+Y ust capraz faset", "4 sira x 16 devre kesici + sira etiketleri", "TARIHI (LM panel 11)"),
 "P8_CDR_Yan":          (0.30, 1.18, 4.18, 4.95, "+Y yan duz duvar", "3 sira x 14 devre kesici + korumali piroteknik salterler (8) + ses paneli", "TARIHI (LM panel 8/11/12)"),
 "P16_LMP_Sigorta_Ust": (0.35, 1.18, None, None, "-Y ust capraz faset", "4 sira x 16 devre kesici", "TARIHI (LM panel 16)"),
 "P14_LMP_Yan":         (0.30, 1.18, 4.18, 4.95, "-Y yan duz duvar", "EPS: 2 voltmetre, 12 toggle, 6 talkback (berber diregi gostergesi), 3 sira x 10 kesici", "TARIHI (LM panel 14)"),
}
OTHER = {
 "ACA_CDR": ((0.92, 0.16, 4.34), "donus kumanda kolu (sag el)", "TARIHI"),
 "TTCA_CDR": ((0.92, 0.68, 4.34), "itki/oteleme kolu (sol el)", "TARIHI"),
 "ACA_LMP": ((0.92, -0.64, 4.34), "donus kumanda kolu", "TARIHI"),
 "TTCA_LMP": ((0.92, -0.16, 4.34), "itki/oteleme kolu", "TARIHI"),
 "AOT": ((1.18, 0.0, 5.42), "hizalama optik teleskopu (orta tavan)", "TARIHI"),
 "Kenetlenme_Penceresi": ((0.30, 0.45, Z_CEIL), "ust pencere (CDR basi ustu)", "TARIHI"),
 "Tunel_Kapagi": ((-0.30, 0.0, 5.60), "ust kenetlenme kapagi (orta bolum tavani)", "TARIHI"),
 "Motor_Kapagi": ((-0.35, 0.0, Z_FLOOR), "kalkis motoru kapagi (doghouse), orta bolum zemini", "TARIHI"),
 "ECS_Arka_Duvar": ((-0.78, 0.0, 4.5), "ECS: LiOH kanisterleri, su ayirici, valfler, korugeli hortumlar", "TARIHI"),
 "Ayak_Kilitleri": ((0.72, 0.40, Z_FLOOR), "cirt-cirt ayak pedleri + kemer kablo makaralari (oturak yok)", "TARIHI"),
}
PENCERE_KUYUSU = "Dis pencere ust-dis koseleri on kapak yuzunun disina tasiyor (cam x=1.42, pah yuzeyi x~1.29). Cozum: camdan kabin icine x=1.18'e uzanan trapez pencere kuyusu (LM pencereleri de gomuluydu)."
