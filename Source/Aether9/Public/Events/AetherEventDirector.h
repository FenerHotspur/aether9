// AetherEventDirector.h
// Yüzeydeki olayların sırası ve temposu. Karar saniyede dört kez zamanlayıcıyla verilir, Tick yoktur.
// Fırtına, üs arızası gibi benzetimden doğan olayları kendisi üretmez, yalnız kaydeder ve zincirini kurar (fırtına -> telsiz kesintisi).
// Seçim tohumludur: aynı tohum ve aynı dünya aynı olayı verir. a9.Olay durum | basla <ad> | bitir | tohum <n>; a9.Olaylar 0 kapatır.
#pragma once

#include "CoreMinimal.h"
#include "Events/AetherEventTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "AetherEventDirector.generated.h"

class AA9SurfaceAstronaut;

/** Tempo kuralı: dünyadan bağımsız, sınanabilir. */
struct AETHER9_API FAetherPacing
{
	float Tension = 0.f;
	double Clock = 0.0, QuietUntil = 150.0;       // ilk iki buçuk dakika hiçbir şey olmaz
	TMap<FName, double> Last;
	FRandomStream Dice{ 1969 };

	void Step(float Dt) { Clock += Dt; Tension = FMath::Max(0.f, Tension - Dt / 420.f); }
	bool Fits(const UAetherEventDefinition& D, const FAetherWorldContext& C) const;
	const UAetherEventDefinition* Pick(const TArray<TObjectPtr<UAetherEventDefinition>>& All, const FAetherWorldContext& C);
	void Begin(const UAetherEventDefinition& D) { Last.Add(D.Id, Clock); Tension = FMath::Min(1.f, Tension + D.Tension); }
	void End(const UAetherEventDefinition& D) { QuietUntil = FMath::Max(QuietUntil, Clock + D.Breath); }
};

UCLASS()
class AETHER9_API UAetherEventDirectorSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	DECLARE_MULTICAST_DELEGATE_TwoParams(FOnEvent, FName, bool);
	/** Ad, başladı mı (bitti = false). */
	FOnEvent OnEvent;

	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;

	bool Start(FName Id);
	void Finish(bool bSolved);
	/** Kalıcı geçmişe yazar; en çok 40 kayıt. */
	void Remember(const TCHAR* What, int32 Value);
	const FAetherWorldContext& Context() const { return Now; }
	FString DebugText() const;
	void Seed(int32 N) { Pace.Dice.Initialize(N); }
	/** Telsiz yolunu zayıflatır: 1 = etkisiz. Radyo okur. */
	static float Jam(const UWorld* World);
	static TArray<TObjectPtr<UAetherEventDefinition>> Defaults(UObject* Outer);
	static bool SelfTest(FString& Out);

private:
	void Think();
	void Gather();
	void Run(float Dt);
	void Tell(const TCHAR* T, float Seconds = 8.f) const;
	void Sound(const TCHAR* Name, float Volume) const;

	UPROPERTY(Transient) TArray<TObjectPtr<UAetherEventDefinition>> All;
	UPROPERTY(Transient) TObjectPtr<UAetherEventDefinition> Live;
	TWeakObjectPtr<AA9SurfaceAstronaut> Who;
	FAetherWorldContext Now;
	FAetherPacing Pace;
	FTimerHandle Timer;
	float Age = 0.f, JamLeft = 0.f, JamTo = 1.f;
	int32 Stage = 0, FoundWas = 0;
	bool bStormTold = false;
	double Flight = 0.0;
};
