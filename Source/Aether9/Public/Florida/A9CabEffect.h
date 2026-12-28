// A9CabEffect.h : A9CabSpeaker.h'yi motorun ses kaynağına takan kabuk. Yayın, hışırtı ve ıslık kanallarının üçü de aynı hoparlörden geçer.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9CabSpeaker.h"
#include "Sound/SoundEffectSource.h"
#include "A9CabEffect.generated.h"

USTRUCT(BlueprintType)
struct FA9CabEffectSettings
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, Category = Radyo) float Vol = 0.6f;
	UPROPERTY(EditAnywhere, Category = Radyo) float Rpm = 0.f;
	UPROPERTY(EditAnywhere, Category = Radyo) float Sag = 0.f;
	UPROPERTY(EditAnywhere, Category = Radyo) float Cut = 20000.f;
	UPROPERTY(EditAnywhere, Category = Radyo) float Weak = 0.f;
	UPROPERTY(EditAnywhere, Category = Radyo) int32 Kind = 0;
};

class FA9CabEffect : public FSoundEffectSource
{
public:
	virtual void Init(const FSoundEffectSourceInitData& Data) override;
	virtual void OnPresetChanged() override;
	virtual void ProcessAudio(const FSoundEffectSourceInputData& In, float* Out) override;
private:
	FA9CabSpeaker Cab;
	TArray<float> Mono;
	int32 Channels = 1;
};

UCLASS()
class AETHER9_API UA9CabEffectPreset : public USoundEffectSourcePreset
{
	GENERATED_BODY()
public:
	EFFECT_PRESET_METHODS(A9CabEffect)
	UPROPERTY(EditAnywhere, Category = Radyo) FA9CabEffectSettings Settings;
};
