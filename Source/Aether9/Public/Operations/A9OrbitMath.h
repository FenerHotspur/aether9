// A9OrbitMath.h
// Görev merkezinin hesabı: gezegen konumları, iki cisim yörüngesi, Lambert çözümü, roket denklemi, hesap makinesi.
// Oyun dünyasına ve uçuş fiziğine dokunmaz. Motor dışında da derlenir: Tools/a9_oc_hesap_test.cpp aynı dosyayı bilinen değerlerle sınar.
// Birimler: km, km/s, saniye, gün (J2000'den), derece.
#pragma once

#ifndef A9_STANDALONE
#include "CoreMinimal.h"
#endif

namespace A9Orbit
{
	constexpr double MuSun = 1.32712440018e11, MuEarth = 398600.4418, MuMoon = 4902.800, MuMars = 42828.37;
	constexpr double EarthR = 6378.137, MoonR = 1737.4, MarsR = 3396.2, MoonDist = 384400.0, AU = 149597870.7, G0 = 9.80665;
	constexpr double MoonDays = 27.321661, Day = 86400.0, Pi = 3.14159265358979323846;

	struct FV { double X = 0.0, Y = 0.0, Z = 0.0; };
	AETHER9_API double Len(const FV& A);
	AETHER9_API FV Sub(const FV& A, const FV& B);

	enum class EBody : unsigned char { Mercury, Venus, Earth, Mars, Jupiter, Count };
	AETHER9_API const TCHAR* BodyName(EBody B);
	AETHER9_API double BodyAU(EBody B);
	/** Takvim: J2000 = 1 Ocak 2000 12:00. */
	AETHER9_API double DaysFromDate(int Year, int Month, int DayOfMonth);
	AETHER9_API void DateFromDays(double Days, int& Year, int& Month, int& DayOfMonth);
	/** Güneş merkezli konum ve hız (JPL yaklaşık elemanları, 1800-2050). */
	AETHER9_API void Planet(EBody B, double Days, FV& P, FV& V);
	/** Ay'ın Dünya çevresindeki açısı, derece (ortalama hareket). */
	AETHER9_API double MoonAngle(double Days);

	/** Verilen sürede P1'den P2'ye giden yörünge (tek tur, ileri yön). */
	AETHER9_API bool Lambert(const FV& P1, const FV& P2, double Seconds, double Mu, FV& V1, FV& V2);
	AETHER9_API bool Propagate(const FV& P, const FV& V, double Seconds, double Mu, FV& OutP, FV& OutV);

	AETHER9_API double Circular(double Mu, double R);
	/** Dairesel yörüngeden, sonsuzda Vinf bırakarak ayrılmak ya da yakalanmak. */
	AETHER9_API double Escape(double Mu, double R, double Vinf);

	struct FMoonTrip { bool bOk = false; double Days = 0.0, Tli = 0.0, Loi = 0.0, Total = 0.0, Lead = 0.0, StartV = 0.0, A = 0.0, E = 0.0, Sweep = 0.0; };
	/** Dünya yörüngesinden Ay yörüngesine; Ay'ın çekimi yalnız varışta hesaba katılır (yamalı konik). */
	AETHER9_API FMoonTrip MoonTrip(double Days, double ParkKm = 185.0, double LunarKm = 110.0);
	AETHER9_API double LongestMoonTrip(double ParkKm = 185.0);

	struct FMarsTrip { bool bOk = false; double Depart = 0.0, Days = 0.0, C3 = 0.0, VinfOut = 0.0, VinfIn = 0.0, Out = 0.0, In = 0.0, Total = 0.0; FV P1, V1, P2; };
	/** FromMoon: Ay yörüngesinden (Dünya'nın çekimi dahil), yoksa 185 km Dünya yörüngesinden. */
	AETHER9_API FMarsTrip MarsTrip(double Depart, double Days, bool bFromMoon = false);
	/** Aralıktaki en ucuz gidiş. */
	AETHER9_API FMarsTrip BestMars(double From, double To, bool bFromMoon = false);
	AETHER9_API double Synodic(double T1, double T2);
	AETHER9_API double HohmannDays(double R1, double R2, double Mu);

	/** Yakıt: Dv km/s, Isp s, bitiş kütlesi. */
	AETHER9_API double Propellant(double Dv, double Isp, double EndMass);
	AETHER9_API double DeltaV(double Isp, double StartMass, double EndMass);

	/** Son iniş: H0 m, V0 m/s aşağı; motor Burn metrede açılır, ivmesi Acc m/s². Dönüş: zemine değme hızı (0 = durdu), OutStop durduğu yükseklik. */
	AETHER9_API double Landing(double H0, double V0, double Burn, double Acc, double& OutStop);
	AETHER9_API double LandingBurn(double H0, double V0, double Acc);

	/** Hesap makinesi: + - * / ^ ( ) sqrt sin cos tan asin acos atan ln log exp, pi. Açı derece. */
	AETHER9_API bool Calculate(const TCHAR* Text, double& Out);
}
