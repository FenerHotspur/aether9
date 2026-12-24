// A9ItvYard.h
// ITV-01'in Ay yörüngesinde yapımı: sekiz parça, üç yakıt yükü, altı deneme. Kayıt üs kaydının (FA9BaseRecord) içindedir, ayrı kayıt sistemi yoktur.
// Parçalar ve kütleler Documentation/ITV01_RESEARCH.md; ücret ve süreler oyunun kendi tahminidir.
#pragma once

#include "CoreMinimal.h"
#include "A9ItvYard.generated.h"

struct FA9BaseRecord;

/** Alanlar yalnız eklenir. */
USTRUCT()
struct AETHER9_API FA9ItvRecord
{
	GENERATED_BODY()
	UPROPERTY() int32 Joined = 0;          // birleşen parça, 0..8
	UPROPERTY() int32 Loads = 0;           // alınan yakıt yükü, 0..3
	UPROPERTY() int32 Tests = 0;           // geçen denemeler, bit başına bir
	UPROPERTY() uint8 Step = 0;            // A9Yard::EStep
	UPROPERTY() float Hours = 0.f;         // bu adımda geçen saat
	UPROPERTY() int32 Test = -1;           // süren deneme
	UPROPERTY() float TestHours = 0.f;
	UPROPERTY() float MoonMetalKg = 0.f;   // kafese giren yerel metal
	UPROPERTY() float MoonLoxKg = 0.f;     // tanklara giren yerel oksijen
	UPROPERTY() int32 ByHand = 0;          // oyuncunun kendi birleştirdiği parça
	UPROPERTY() float BestMs = 0.f;        // en yumuşak temas, m/s
	UPROPERTY() double FanSince = 0.0;     // yaşam destek fanının takıldığı üs saati
	UPROPERTY() uint8 FanStage = 0;        // 0 iyi, 1 duman, 2 alev, 3 durdu (A9ItvFire.cpp)
};

namespace A9Yard
{
	enum class EStep : uint8 { Idle, Flying, Waiting, Arm };
	constexpr int32 Pieces = 8, LoadCount = 3, TestCount = 6;
	constexpr float FlightHours = 130.f, ArmHours = 30.f, TankHours = 12.f;

	struct FPiece { const TCHAR* Name; const TCHAR* What; float Tonnes, Cost; double Front, Back; };
	struct FLoad { const TCHAR* Name; const TCHAR* What; float Tonnes, Cost; };
	struct FTest { const TCHAR* Name; const TCHAR* What; float Hours; };
	AETHER9_API const FPiece* Piece();
	AETHER9_API const FLoad* Load();
	AETHER9_API const FTest* Test();

	/** Tersane açık mı; boş metin = açık. */
	AETHER9_API FString Closed(const FA9BaseRecord& B);
	/** Sıradaki uçuşun ücreti; yerel metal ve oksijen düşer. */
	AETHER9_API float NextCost(const FA9BaseRecord& B);
	AETHER9_API FString NextName(const FA9BaseRecord& B);
	AETHER9_API FString CanOrder(const FA9BaseRecord& B);
	AETHER9_API bool Order(FA9BaseRecord& B);
	AETHER9_API FString CanTest(const FA9BaseRecord& B, int32 T);
	AETHER9_API bool StartTest(FA9BaseRecord& B, int32 T);
	AETHER9_API void Tick(FA9BaseRecord& B, float H, TArray<FString>& News);
	AETHER9_API bool Ready(const FA9BaseRecord& B);
	AETHER9_API float Tonnes(const FA9BaseRecord& B);
	AETHER9_API FString StateText(const FA9BaseRecord& B);

	/** Parçayı elle birleştirme. Birimler m ve m/s; X yaklaşma ekseni, sıfır = temas. */
	struct FJoin
	{
		FVector P = FVector(-26.0, 1.9, -1.2), V = FVector(0.12, 0.0, 0.0);
		float Gas = 0.f;                    // harcanan hız değişimi, m/s
	};
	enum class EContact : uint8 { None, Joined, TooFast, OffCentre };
	constexpr double Push = 0.045, MaxClose = 0.15, MaxSide = 0.12, MaxSlide = 0.04;
	/** Go: -1..1 isteği. Yana itiş bırakılınca iticiler kaymayı durdurur; ileri hız kalır. */
	AETHER9_API EContact Fly(FJoin& J, const FVector& Go, float Dt);
	/** Elle (temas hızı verilir) ya da kolla birleşme. */
	AETHER9_API void Join(FA9BaseRecord& B, float ContactMs, TArray<FString>& News);

	AETHER9_API bool SelfTest(FString& Out);
}
