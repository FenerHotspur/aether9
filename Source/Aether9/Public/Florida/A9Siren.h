// A9Siren.h : direkteki uyarı sireni (sahibin resmi ve isteği, 28 Aralık 2026 06:03). Ses, çarkın devrinden çıkar: perde delik sayısı x devirdir, kalkış ve iniş çarkın ataletidir.
// Her pazartesi öğle on ikide denenir (kasabalarda alışılmış deneme). Gerçek acil durum tonu ve sivil savunma amblemi yoktur.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Siren.generated.h"

class UAudioComponent;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9Siren : public AActor
{
	GENERATED_BODY()
public:
	AA9Siren();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Motoru bu kadar saniye çalıştırır; sonra çark kendi kendine durur. */
	void Run(float Seconds) { Left = Seconds; }
	bool Running() const { return Left > 0.f; }
	/** Çarkın devri, 1 = tam (3.100 devir/dakika). */
	float Turning() const { return static_cast<float>(W); }
	FString Report() const;

private:
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Pole;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Head;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Voice;
	float Left = 0.f, Yaw = 0.f, Pace = 0.f;
	double W = 0.0, LastHour = -1.0, Clock = 0.0; bool bScared = false;
	/** Ses yolda gecikir: duyulan devir ve yön, uzaklık / 343 m/s öncekidir. */
	struct FPast { float W = 0.f, Yaw = 0.f; };
	static constexpr int32 Keep = 256;
	FPast Past[Keep]; int32 Now = 0; double Mark = 0.0;
};
