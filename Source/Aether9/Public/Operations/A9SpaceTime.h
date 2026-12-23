// A9SpaceTime.h
// Tek saat, üç gezegen: bütün oyun zamanı "gün, J2000'den beri, UTC" (double) olarak tutulur; Ay ve Mars saatleri ondan hesaplanır.
// Hiçbir saat ayrı ilerlemez, bu yüzden aralarında kayma olamaz. Motor dışında da derlenir: Tools/a9_zaman_test.cpp.
// Mars: NASA GISS Mars24 algoritması (Allison ve McEwen 2000). Ay: ortalama hareket ve Cassini durumu, yaklaşık 1 derece.
#pragma once

#include "Operations/A9OrbitMath.h"

namespace A9Time
{
	constexpr double SolSeconds = 88775.244, SynodicMonth = 29.530588, MarsYearDays = 686.9725, SolsPerYear = 668.5921, LightKmS = 299792.458;
	/** TT - UTC, saniye. 2017'den beri 69,184; gelecekteki artık saniyeler bilinemez, sayılmaz. */
	AETHER9_API double TtMinusUtc(double Days);

	struct FMars
	{
		double Msd = 0.0, Mtc = 0.0;            // Mars gün sayısı; ana meridyende ortalama saat (0-24)
		double Mean = 0.0, True = 0.0;          // yerel ortalama ve gerçek güneş saati
		double Ls = 0.0, Dec = 0.0, SunAu = 0.0, Eot = 0.0;
		double SunUp = 0.0;                     // güneşin yüksekliği, derece
		double Rise = 0.0, Set = 0.0;           // yerel gerçek güneş saatiyle; güneş hiç doğmuyor ya da batmıyorsa ikisi eşit
		int Year = 0, SolOfYear = 0;            // Mars yılı (1 = 11 Nisan 1955), yılın günü (0'dan)
	};
	/** Doğu boylamı ve enlem, derece. */
	AETHER9_API FMars Mars(double Days, double LonEast, double Lat);
	/** Kuzey yarımkürenin mevsimi. */
	AETHER9_API const TCHAR* MarsSeason(double Ls);
	/** Yerel gün numarası: verilen boylamda gece yarısı artar. */
	AETHER9_API double LocalSol(double Days, double LonEast);

	struct FMoon
	{
		double SunLon = 0.0, SunLat = 0.0;      // güneşin tam tepede olduğu yer
		double SunUp = 0.0, SunAz = 0.0;        // yükseklik ve kuzeyden doğuya yön
		double Hour = 0.0;                      // yerel güneş saati, 0-24 (12 = öğle); bir saati 29,5 Dünya saatidir
		double Lit = 0.0, Age = 0.0;            // Dünya'dan görünen aydınlık oran, yeniaydan beri gün
	};
	AETHER9_API FMoon Moon(double Days, double LonEast, double Lat);
	/** Bir sonraki gün doğumu ya da batımı (düz ufuk, güneşin üst kenarı). 40 gün içinde yoksa -1. */
	AETHER9_API double NextMoonSun(double Days, double LonEast, double Lat, bool bRise);
	/** Bölgenin ufku: 36 yönde derece. Güneş ufkun üstündeyse 1, kısmen görünüyorsa arada, gölgede 0. */
	AETHER9_API double MoonLight(double Days, double LonEast, double Lat, const float* Horizon36);

	struct FLink
	{
		double Km = 0.0, OneWay = 0.0;          // saniye
		double SunAngle = 180.0;                // gökyüzünde Güneş'ten uzaklık, derece
		bool bBlocked = false, bPoor = false;   // Güneş arkasında: komut yok (2 dereceden yakın); 2-5 derece: yavaş
	};
	AETHER9_API FLink EarthMars(double Days);
	/** Dünya ile güneş çevresinde yoldaki bir gemi arasında; P km. */
	AETHER9_API FLink EarthTo(double Days, const A9Orbit::FV& P);
	/** Şimdi yollanan komutun varışı ve yanıtın dönüşü, gün. */
	AETHER9_API double Arrives(double Sent, double DistanceKm);
}
