// A9DroneSim.h
// Keşif araçlarının uçuş kuralları: Ay'da gaz iticisi, Mars'ta pervane. Dünya bilmez, resim çizmez; metre, saniye, Z yukarı.
// Dayanak ve sınırlar: Documentation/REALISM_REGISTER.md, "Planetary drones".
#pragma once

#include "CoreMinimal.h"

namespace A9Drone
{
	enum class EAuto : uint8 { Manual, Home, Route, Land };
	enum class ECam : uint8 { Optical, Thermal, Night, Minerals, Count };

	struct FSpec
	{
		const TCHAR* Id;
		const TCHAR* Name;
		const TCHAR* What;
		bool bMars;
		bool bReady;          // uçurulabilir; değilse COMING SOON
		double Mass;          // kg, dolu
		double Gas;           // kg itici gaz (Ay)
		double Isp;           // s
		double Thrust;        // N, en çok
		double Disk;          // m2, pervane alanı (Mars)
		double Battery;       // Wh
		double Idle;          // W, elektronik
		double Drag;          // m2, Cd x A
		double Speed, Climb;  // m/s
		double Tilt, Rate;    // derece, derece/s
		double Zoom;          // en büyük optik yakınlaştırma
		int32 Shots;          // bellek, kare
	};
	constexpr int32 Count = 8;
	AETHER9_API const FSpec* Fleet();

	struct FAir { double G = 1.62; double Rho = 0.0; double TempC = 0.0; FVector Wind = FVector::ZeroVector; };
	/** Mars havası: yoğunluk yüzeyde 0.017 kg/m3 dolayı, sıcaklık güneşin yüksekliğine bağlı. */
	AETHER9_API FAir Mars(double SunUp, const FVector& Wind);

	struct FState
	{
		FVector P = FVector::ZeroVector, V = FVector::ZeroVector, Up = FVector::UpVector;
		double Yaw = 0.0, Thrust = 0.0, Gas = 0.0, Energy = 0.0;     // derece, N, kg, Wh
		double Watts = 0.0, Clock = 0.0, Ground = 0.0, Harm = 0.0;
		FVector Home = FVector::ZeroVector;
		TArray<FVector> Route;                                       // z: yerden yükseklik
		int32 Next = 0;
		EAuto Auto = EAuto::Manual;
		bool bFlying = false, bBroken = false, bTouched = false;
		double Signal = 1.0, Silent = 0.0;
		bool bReserve = false;
		double Altitude() const { return P.Z - Ground; }
	};
	struct FInput { FVector Move = FVector::ZeroVector; double Turn = 0.0; bool bLift = false, bLand = false, bHome = false, bRoute = false; };

	AETHER9_API FState Fresh(const FSpec& S, const FVector& Home);
	/** Ground: aracın altındaki zemin, m. */
	AETHER9_API void Step(FState& S, const FSpec& A, const FAir& Air, const FInput& In, double Ground, double Dt);
	/** Asılı kalma süresi, s: Ay'da roket denklemi, Mars'ta pil. */
	AETHER9_API double HoverTime(const FState& S, const FSpec& A, const FAir& Air);
	AETHER9_API double RotorWatts(const FSpec& A, const FAir& Air, double Thrust);
	/** Yerel telsiz: uzaklık ve arazinin örtmesi. 0-1. */
	AETHER9_API double Link(double Metres, bool bHidden);
	/** Dünya'ya tek yön ışık süresi, s. */
	AETHER9_API double EarthDelay(bool bMars, double AuFromEarth);
	/** Yüzey sıcaklığı kestirimi, santigrat: güneşin yüzeye geliş açısından. */
	AETHER9_API double SkinC(bool bMars, double CosSun);
	AETHER9_API bool Test(FString& Out);
}
