// A9Lab.h
// SCI-02'nin altı deney birimi ve teleskobu (sahibin bilim paketi, 2026-12-24). Kurallar dünyadan bağımsızdır; yerleşim A9BaseLab.cpp'de.
// Süreler ve sonuçlar gerçek yöntemlerden gelir: Documentation/REALISM_REGISTER.md "Science laboratory".
#pragma once

#include "CoreMinimal.h"
#include "A9Lab.generated.h"

struct FA9BaseRecord;

USTRUCT()
struct FA9LabRecord
{
	GENERATED_BODY()
	/** Birim başına: çalışan deneyin geçen saati (-1 = boş). */
	UPROPERTY() float Run[8] = { -1.f, -1.f, -1.f, -1.f, -1.f, -1.f, -1.f, -1.f };
	UPROPERTY() int32 Done[8] = {};
	/** Son ölçüm (birimine göre). */
	UPROPERTY() float Last[8] = {};
};

namespace A9Lab
{
	enum EBench : int32 { Biology, Chemistry, Physics, Storage, Robotics, Botany, Telescope, Count };

	/** SCI-02 içinde birimin açısı (derece) ve merkezden uzaklığı (cm). */
	struct FBench { const TCHAR* Mesh; const TCHAR* Name; const TCHAR* Start; double Angle, Radius, Reach; float Hours; };
	AETHER9_API const FBench& Bench(int32 K);

	/** Boş = başlatılabilir. */
	AETHER9_API FString CanStart(const FA9BaseRecord& B, int32 K);
	AETHER9_API bool Start(FA9BaseRecord& B, int32 K);
	AETHER9_API bool IsReady(const FA9BaseRecord& B, int32 K);
	/** Biten deneyin sonucunu işler; dönüş sonucun cümlesi. */
	AETHER9_API FString Collect(FA9BaseRecord& B, int32 K);
	AETHER9_API void Tick(FA9BaseRecord& B, float Hours, bool bPower);

	/** 100 g topraktan hidrojenle indirgemede çıkabilecek en çok oksijen, gram: FeTiO3 + H2 -> Fe + TiO2 + H2O. */
	AETHER9_API double OxygenFromSoil(double TiO2Percent);
	/** Havası alınmış fanusta düşme süresi, saniye. */
	AETHER9_API double FallTime(double Metres, double Gravity);
	AETHER9_API bool SelfTest(FString& Out);
}
