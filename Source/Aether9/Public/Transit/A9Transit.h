// A9Transit.h
// Gezegenler arası ulaşım ağının hesap çekirdeği: "bu yük, bu gün, buradan oraya: ne kadar sürer, ne harcar?" sorusunun tek cevabı.
// Kendi fiziği yoktur: yollar A9OrbitMath ve A9ItvFlight'tan, araç sayıları uçuş simülasyonlarından gelir. Dünyayı ve kaydı bilmez.
// Zorluk bu dosyaya girmez: üç seviyede de aynı sayı çıkar (sahibin kuralı). Motor dışında da derlenir: Tools/a9_ulasim_test.cpp.
// Birimler: kg, km/s, gün (J2000'den).
#pragma once

#include "Operations/A9OrbitMath.h"

namespace A9Transit
{
	enum EStop : int { EarthBase, Meridian, LunarOrbit, MoonBase, MarsOrbit, MarsSite, StopCount };
	AETHER9_API const TCHAR* StopName(int Stop);

	enum EFuel : int { LaunchFuel, UpperFuel, ShipFuel, LanderFuel, Methalox, Xenon, FuelCount };   // roket; hidrojen-oksijen üst kademe; komuta gemisi; iniş aracı; metan-oksijen; ksenon
	AETHER9_API const TCHAR* FuelName(int Fuel);

	enum EWhy : int { Fine, SameStop, TooHeavy, NoWindow, BadTime };
	AETHER9_API const TCHAR* WhyText(int Why);

	/** Yolun iki komşu durak arasındaki parçası. */
	struct FLeg
	{
		int From = 0, To = 0;
		double Wait = 0.0, Days = 0.0;            // yola çıkmadan bekleme, yolculuk
		double Dv = 0.0;                          // km/s, bütün ateşlemeler
		double Fuel[FuelCount] = {};              // kg
	};
	constexpr int MaxLegs = StopCount;
	struct FQuote
	{
		int Why = SameStop;
		int Count = 0;
		FLeg Legs[MaxLegs];
		double Wait = 0.0, Days = 0.0, Dv = 0.0;
		double Fuel[FuelCount] = {};
		double Oxygen = 0.0, Food = 0.0, Water = 0.0;   // mürettebatın yolda harcadığı, kg (su geri kazanılmaz sayılır)
		double Kwh = 0.0;
		bool Ok() const { return Why == Fine; }
		double AllFuel() const { double S = 0.0; for (double F : Fuel) { S += F; } return S; }
	};
	struct FAsk
	{
		int From = EarthBase, To = MoonBase;
		double Day = 0.0;                         // yola çıkmak istenen gün
		double Cargo = 0.0;                       // kg
		int Crew = 3;
		double MoonDays = 3.0;                    // Dünya ile Ay arasındaki yolculuk; oyuncunun hesapladığı rota buraya girer
	};
	/** Komşu duraklar arasındaki yol; en çok MaxLegs. Dönüş: durak sayısı (uçlar dahil). */
	AETHER9_API int Path(int From, int To, int* Out);
	/** Bu parçanın taşıyabildiği en büyük yük, kg. */
	AETHER9_API double Limit(int From, int To);
	/** Yolun tamamının taşıyabildiği en büyük yük. */
	AETHER9_API double Limit(const FAsk& A);
	/** Mars parçaları gökyüzünde fırsat arar ve saniyeler sürer: oyun iş parçacığında değil, arka planda çağrılır. Ay ve Dünya yolları anında döner. */
	AETHER9_API FQuote Quote(const FAsk& A);

	/** Yolculuğun T anında (0..1) hangi parçada ve parçanın neresinde olunduğu. */
	AETHER9_API int Where(const FQuote& Q, double T, double& InLeg);
}
