// A9Wild.h : yabanın sesi (28 Aralık 2026). Gerçek kayıtlar (ABD Ulusal Parklar Servisi, kamu malı); her öten hayvanın dünyada bir yeri vardır.
//  Kurbağa ıslak yer arar, gece öter, yaklaşınca ve gürültüde susar. Timsah gün doğarken uzaktan böğürür. Balık kartalı gündüz kıyının üstündedir. Sıcak öğleden sonra uzakta gök gürler.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9FloridaSystem.h"
#include "A9Wild.generated.h"

class UAudioComponent;
class USoundAttenuation;
class USoundBase;

UCLASS()
class AETHER9_API UA9Wild : public UA9FloridaSystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	FString State() const;
	/** Sınama: o hayvanı hemen öttürür. */
	bool Call(const FString& Who);
	/** Görülen şimşeğin sesi: uzaklığıyla kısılır ve kalınlaşır. */
	void Clap(double Metres);

private:
	struct FFrog { FVector At = FVector::ZeroVector; float In = 0.f, Beat = 2.6f, Pitch = 1.f; int32 Kind = 0; };
	/** Çevrede ıslak yer: su kıyısı ya da su düzeyine yakın alçak zemin. */
	bool Wet(const FVector& Ear, double Near, double Far, FVector& Out) const;
	USoundBase* Sound(const FString& N);
	void Say(const FString& N, const FVector& At, float Volume, float Pitch, USoundAttenuation* A);
	USoundAttenuation* Range(double Full, double Fall, double Dull);
	TArray<FFrog> Frog;
	float SeekIn = 1.f, GatorIn = 40.f, OspreyIn = 25.f, ThunderIn = 90.f, Shy = 1.f;
	int32 Told[4] = { 0, 0, 0, 0 };
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Small;
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Big;
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Vast;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Cricket[2];
	UPROPERTY(Transient) TMap<FString, TObjectPtr<USoundBase>> Bank;
};
