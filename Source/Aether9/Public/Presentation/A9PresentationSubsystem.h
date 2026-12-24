// A9PresentationSubsystem.h - önemli anların tek merkezi: olayları var olan sistemlerden okur, sıraya koyar, yazısını ve imzasını verir, müziği tehlikeye göre katmanlar.
// Hiçbir sistemi değiştirmez; yalnız okur. Menülere dokunmaz. Başka bir sistem doğrudan da haber verebilir: UA9PresentationSubsystem::Tell(...).
// CVar: a9.Sunum 0 kapalı | 1 sade (kayma, toz ve ışık yok) | 2 tam     a9.MuzikKatman 0|1     Konsol: a9.An <tür> [ad] | durum
#pragma once

#include "CoreMinimal.h"
#include "Presentation/A9Moment.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9PresentationSubsystem.generated.h"

class UA9MomentWidget;
class UAudioComponent;
class USoundBase;

UCLASS()
class AETHER9_API UA9PresentationSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return false; }

	/** Olay bildirir. Key boşsa tekrar denetimi yalnız süreyle yapılır. */
	static void Tell(const UObject* Context, EA9Moment Kind, const FString& Key, const FString& Title, const FString& Meta = FString(), const FString& Under = FString(), const TArray<FString>& Rows = TArray<FString>());
	/** İmza ya da katman çalıyor: radyo bu sürede kısılır. */
	static bool IsSounding(const UObject* Context);
	FString Debug() const;

private:
	/** Var olan sistemlerin görünen durumu; değişen şey olaydır. */
	struct FSeen
	{
		bool bValid = false;
		int32 Mission = -1, Phase = -1, Samples = 0, Experiments = 0, Finds = 0, Stage = 0, Repairs = 0, Marks = 0, MarsGood = 0, MarsTries = 0, Lab = 0, Faults = 0;
		uint32 Running = 0;
		TArray<uint8> Tech;
		bool bDebrief = false, bAlarm = false, bBase = false, bStation = false, bDrone = false, bMars = false, bFar = false;
	};
	void Watch();
	void NewPlace(const TCHAR* Id, const FString& Title, const FString& Meta);
	void Begin(const FA9MomentCard& C, double Now);
	void Score(float Dt);
	bool IsOpen() const;
	float Danger() const;
	USoundBase* Sound(const TCHAR* Name) const;

	UPROPERTY(Transient) TObjectPtr<UA9MomentWidget> Page;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Voice;
	UPROPERTY(Transient) TArray<TObjectPtr<UAudioComponent>> Layers;
	UPROPERTY(Transient) TArray<TObjectPtr<USoundBase>> Kept;      // önceden yüklenen imzalar
	TSharedPtr<struct FStreamableHandle> Loading;
	A9Moments::FQueue Queue;
	A9Moments::FScore Music;
	FSeen Was;
	double Now = 0.0, OpenSince = -1.0, AlarmSince = -1.0, StartAt = -1.0, VoiceEnds = 0.0;
	float Poll = 0.f, Gain = 1.f;
	int32 Session = 0;
};
