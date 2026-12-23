// A9CinematicDirector.h
// Oyun içi sinematikler: /Game/Aether9/Cinematics altındaki Level Sequence'leri gerçek görev olaylarında oynatır.
// Sekanslar yalnızca kamera taşır (Cine Camera, araca bağlı); uçuş, fizik ve kumanda sürer. Olay ve sonuç benzetimden gelir.
//
//  Orbit      yörünge başlangıcı (motor kapalı)          Ignition   yörünge freni başladı
//  Surface    yüzey sahnesine geçiş (2500 m)             Zarya      1202 alarmından sonraki 1957 sahnesi (gerçek Zarya-1 seti)
//  SoftLanding / HardLanding   temas kararından sonra; başarısız inişte hiçbiri oynamaz
//
// Atlama: Enter / Boşluk / A. CVar: a9.Sinematik 0|1     Konsol: a9.SinematikOynat <ad>

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9CinematicDirector.generated.h"

class ACineCameraActor;
class ALevelSequenceActor;
class ASpacecraftActor;
class UMaterialInstanceDynamic;
class UPointLightComponent;
class ULevelSequencePlayer;

UCLASS()
class AETHER9_API UA9CinematicDirector : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	static bool IsEnabled();

	/** Sekansı (gerçek saniye) gecikmeyle başlatır. Oyuncu gövde kamerasındaysa ya da menü açıksa oynamaz. */
	void Play(const FString& Name, float DelaySeconds = 0.f);
	/** Durdurur; görüş ve kamera kilidi eski haline döner. */
	void Stop(const TCHAR* Why);
	bool IsPlaying() const { return Player != nullptr; }
	bool IsBusy() const { return Player != nullptr || Delay >= 0.f; }
	/** Atlama tuşu (Enter / A) aynı anda başka bir eylemi tetiklemesin. */
	bool BlocksProceed() const { return IsBusy() || SkipGuard > 0.f; }
	FString GetPlaying() const { return Current; }
	int32 GetPlayedCount() const { return PlayedCount; }

	/** 1957 seti: sahne açıkken sabit poz değeri (EV100); yoksa 0. */
	/** Açılış filmi aynı 1957 setini kullanır: verilen yere kurar, verilen saate getirir. */
	void TickExternalZarya(const FVector& At, float Seconds);
	void EndExternalZarya();
	/** Panik anısı: seti pilotun üstünde kurar (varsa saatini ilerletir) ve döndürür. */
	AActor* TickMemorySet(float Seconds);

	float GetSetExposure() const { return SetActor.IsValid() ? 5.9f : 0.f; }

private:
	void Begin();
	void BuildZaryaSet();
	void TickZaryaSet(float RealDt);
	void DestroyZaryaSet();
	FTransform CraftFrame(ASpacecraftActor* Craft) const;

	UPROPERTY(Transient) TObjectPtr<ULevelSequencePlayer> Player;
	UPROPERTY(Transient) TObjectPtr<ALevelSequenceActor> SequenceActor;
	UPROPERTY(Transient) TArray<TObjectPtr<ACineCameraActor>> Cameras;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> SetMIDs;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> TubeLight;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> SunLight;
	TWeakObjectPtr<AActor> SetActor;
	TWeakObjectPtr<AActor> FrameActor;
	TWeakObjectPtr<AActor> SavedView;
	FString Pending;
	FString Current;
	float SkipGuard = 0.f;
	float Delay = -1.f;
	float Elapsed = 0.f;
	float Length = 0.f;
	int32 PlayedCount = 0;
};
