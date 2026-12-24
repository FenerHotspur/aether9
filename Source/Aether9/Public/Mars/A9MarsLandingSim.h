// A9MarsLandingSim.h
// Mars'a motorlu inişin fiziği ve kılavuzu; dünyadan bağımsız. SI birimleri: metre, saniye, kilogram, newton. Z yukarı.
// Kaynaklar ve sadeleştirmeler: Documentation/REALISM_REGISTER.md "Mars powered descent".
#pragma once

#include "CoreMinimal.h"
#include "A9MarsLandingSim.generated.h"

/** Oyuncunun kaydı. */
USTRUCT()
struct FA9MarsLandingRecord
{
	GENERATED_BODY()
	UPROPERTY() int32 Tries = 0;
	UPROPERTY() int32 Good = 0;
	/** En iyi iniş: işarete uzaklık, m; kalan yakıt, kg. -1 = yok. */
	UPROPERTY() float BestMiss = -1.f;
	UPROPERTY() float BestFuel = -1.f;
};

namespace A9MarsLanding
{
	constexpr double Gravity = 3.721, Dry = 26000.0, Tank = 8000.0, MaxThrust = 400000.0, Isp = 360.0, MinThrottle = 0.16;

	/** Autopilot: araç işarete iner, çubuk işareti kaydırır. Rate: araç alçalma hızını tutar, eğimi oyuncu verir. Hands: gaz da oyuncunun. */
	/** Abort: tam gaz, dik; alet yerden uzaklaşır. */
	enum class EMode : uint8 { Autopilot, Rate, Hands, Abort };
	enum class EEnd : uint8 { None, Safe, Hard, Lost, Aborted };

	struct FState
	{
		FVector P = FVector::ZeroVector, V = FVector::ZeroVector;
		FVector Up = FVector(0, 0, 1);       // itki ekseni
		double Yaw = 0.0;
		double Fuel = Tank, Throttle = 0.6, Clock = 0.0, Load = 0.0;
		FVector Target = FVector::ZeroVector;
		EMode Mode = EMode::Autopilot;
		double Sink = 5.0;                      // Rate: istenen alçalma, m/s
		double Lever = 0.5;                     // Hands: gaz kolu, 0-1
		bool bShort = false;                    // kılavuz işarete yetişemiyor
		double Mass() const { return Dry + Fuel; }
	};
	/** Tilt: ileri ve sağa istenen eğim, -1..1 (en çok 32 derece). Turn: -1..1. Gaz: -1..1. */
	struct FInput { FVector2D Tilt = FVector2D::ZeroVector; double Turn = 0.0, Gas = 0.0; };

	AETHER9_API double Density(double Height);
	/** Ground: aracın altındaki zemin yüksekliği. */
	AETHER9_API void Step(FState& S, const FInput& In, double Ground, const FVector& Wind, double Dt);
	/** Kalan yakıtla bu itkide saniye. */
	AETHER9_API double BurnTime(const FState& S);
	/** Değme anı: düşey, yatay hız (m/s), eğim ve zemin eğimi (derece). */
	AETHER9_API EEnd Judge(double Down, double Slide, double Lean, double Slope);
	AETHER9_API FState Fresh(const FVector& Target, const FVector& From);
	AETHER9_API bool SelfTest(FString& Out);
}
