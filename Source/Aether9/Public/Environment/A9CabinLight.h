// A9CabinLight.h
// Kokpitte canlı seken ışık, Lumen olmadan. Işığın kabinde nasıl sektiği her güneş yönü için önceden hesaplandı (Tools/isik: yol izleme, 5 sekme);
// oyun yalnız o anki yönün payını harmanlar ve ekranda yüzey rengiyle çarpıp ekler. Kokpit modelleri ve malzemeleri değişmez.
// Kaynaklar: güneş (yalnız sekmeleri; doğrudan ışığı motor çizer) ve aşağıdaki gezegenin yüzeyinden pencereye vuran ışık.
//
// CVar: a9.KokpitIsik 0..2

#pragma once

#include "CoreMinimal.h"
#include "Async/Future.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9CabinLight.generated.h"

class APostProcessVolume;
class ULightComponent;
class UMaterialInstanceDynamic;
class UTexture2D;

UCLASS()
class AETHER9_API UA9CabinLight : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual void Deinitialize() override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return false; }
	bool IsReady() const { return MID != nullptr; }

private:
	struct FTable { int32 X = 0, Y = 0, Z = 0, Dirs = 0; FVector3f Low, High; TArray<FFloat16> Data; };
	bool Build();
	void Upload();
	/** Hedefe yumuşak geçiş; değişmiyorsa doku yeniden yüklenmez. */
	void Settle(float DeltaTime);
	/** Haritanın sabit dolgu ışıkları: gerçek seken ışık varken kısılır, dışarı çıkınca eski değerine döner. */
	void Fill(float Scale);

	TSharedPtr<const FTable, ESPMode::ThreadSafe> Table;
	TFuture<TArray<FVector4f>> Job;
	TArray<FVector4f> Goal, Now;
	UPROPERTY(Transient) TObjectPtr<APostProcessVolume> Volume;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> MID;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Texture;
	TArray<TPair<TWeakObjectPtr<ULightComponent>, float>> Fills;
	float FillNow = 1.f;
	/** Yerel dolgu ışıkları ekran boyu dört ayrı geçiş yerine aynı ışık haritasına yazılır: görüntü kartında yaklaşık 2 ms kazanç. */
	void FoldFills(bool bFold, const FTransform& Frame);
	TArray<TWeakObjectPtr<class UPointLightComponent>> Folded;
	TArray<FVector4f> FillTerm;
	float FoldSum = -1.f;
	bool bFolded = false;
	float Wait = 0.f;
	bool bFailed = false, bFirst = true, bStill = false;
	FVector4f LastKey = FVector4f(0.f, 0.f, 0.f, 0.f);
	FVector3f LastDown = FVector3f::ZeroVector;
};
