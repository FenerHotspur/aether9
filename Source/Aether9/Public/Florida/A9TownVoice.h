// A9TownVoice.h : eski şehrin sesi. Her ses, onu çıkaran şeyin olduğu yerdedir ve tek göğü (A9Sky) dinler: neon karanlıkta yanar, ip rüzgârla çarpar, çan saati vurur.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9TownVoice.generated.h"

class AA9Sky;
class UAudioComponent;
class USoundAttenuation;
class USoundWave;

USTRUCT(BlueprintType)
struct FA9Voice
{
	GENERATED_BODY()
	/** Surekli: hep çalar. Gece: karanlıkta yanar. Ruzgar: rüzgâr estikçe vurur. Sicak: sac ısınıp soğurken gıcırdar. Saat: saat başı vurur. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") FName Kind;
	/** Sürekli seslerde ilki çalar; vuruşlarda sırayla değişir. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") TArray<TObjectPtr<USoundWave>> Waves;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") FVector At = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") float Level = 0.5f;
	/** Duyulduğu uzaklık, cm. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") float Range = 2500.f;
};

UCLASS()
class AETHER9_API AA9TownVoice : public AActor
{
	GENERATED_BODY()
public:
	AA9TownVoice();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	FString Report() const;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") TArray<FA9Voice> Voices;

private:
	void Strike(int32 I, float Level, float Pitch);
	UPROPERTY(Transient) TArray<TObjectPtr<UAudioComponent>> Loops;
	UPROPERTY(Transient) TArray<TObjectPtr<USoundAttenuation>> Reach;
	TArray<float> Wait;
	TArray<int32> Struck;
	int32 LastHour = -1, Toll = 0;
	float TollIn = 0.f;
};
