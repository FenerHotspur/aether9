// A9VisorDust.h
// Ay yürüyüşünde vizöre yapışan toz ve elle silme (sahibin isteği, 2026-12-24). Doku sahibinindir (Kaynak_Varliklar/Alet/Toz).
// Dayanak: Apollo mürettebatı regolitin elektrikle yapıştığını, silinince camı çizdiğini bildirdi. Bu yüzden silmek görüşü açar ama ince çizik bırakır; tam temizlik üste yapılır.
#pragma once

#include "Components/StaticMeshComponent.h"
#include "CoreMinimal.h"
#include "A9VisorDust.generated.h"

UCLASS()
class AETHER9_API UA9VisorDust : public UStaticMeshComponent
{
	GENERATED_BODY()

public:
	UA9VisorDust();
	bool Setup(float FovDeg);
	/** Metre yol, zıplama ya da kazı: Amount 1 = bütün cam örtülür. */
	void Add(float Amount);
	void Wipe();
	bool IsWiping() const { return WipeT >= 0.f; }
	void Step(float Dt, const FVector& ToSun, const FVector& Forward, bool bSunlit, float Effort = 0.f);      // Effort: giysinin ısı yükü 0-1, buğuyu yavaşça getirir
	/** Üste girince fırçalanır: toz gider, çizik kalır. */
	void Brush() { for (float& V : Cells) { V *= 0.12f; } bChanged = true; }
	float Mean() const;
	/** Çatlak: 0 yok, 1 en geniş. At: camdaki yeri (0-1). Yama: 0-1, beyaz bant. */
	void SetCrack(float Amount, const FVector2D& At, float Patch);
	float Scratch = 0.f;

	static constexpr int32 W = 64;
	static constexpr int32 H = 36;

private:
	void Upload();
	UPROPERTY(Transient) TObjectPtr<class UTexture2D> Mask;
	UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> Glass;
	TArray<float> Cells;
	float WipeT = -1.f, Sun = 0.f, Fog = 0.f;
	int32 Pass = 0;
	bool bChanged = true;
};
