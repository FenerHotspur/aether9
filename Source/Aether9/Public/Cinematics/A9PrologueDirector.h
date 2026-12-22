// A9PrologueDirector.h
// Açılış filmi "THE HUMAN FRONTIER" (1957-1969): beş perdelik, gerçek zamanlı, oyun motorunda.
//
//  - Kameralar beş ayrı Level Sequence'tedir (LS_A9_PR_1..5): her perde kendi başına düzenlenir. Kesme ve hareket sekanstan,
//    zaman ses saatinden gelir: sekans her kare ses zamanına konur, bu yüzden görüntü anlatıcıdan kaymaz.
//  - Kamera adı çerçeveyi ve pozu taşır: "<S|C|K|W>_<EV*10>_<ad>"  S = film seti, C = aracın dış ortası, K = kokpit, W = Ay yüzeyi.
//  - Oyun duraklatılmış durumda oynar: araç, yakıt, hikâye ve kayıt değişmez. Bitince her şey eski haline döner, ana menü açılır.
//  - İlk açılışta ya da menüden Watch Intro ile oynar; izlendiği GameUserSettings.ini'ye yazılır.
//
// Atlama: Enter / Boşluk / Esc / A / B / fare. Komut satırı: -A9Prolog=0|1. Konsol: a9.Prolog oynat|atla|git <sn>|sifirla|durum

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9PrologueDirector.generated.h"

class ACineCameraActor;
class ALevelSequenceActor;
class ULevelSequencePlayer;
class UAudioComponent;
class UA9PrologueWidget;
class UMaterialInstanceDynamic;
class UPointLightComponent;
class USoundBase;
class UStaticMeshComponent;
class UA9MediaSlot;
class UMediaTexture;

struct FA9PrologueLine { float Start; float End; const TCHAR* Text; };
/** Video plan: klip açılamazsa altındaki oyun içi plan (aynı sekansta) görünür. */
struct FA9PrologueClip { float Start; float End; int32 No; float Offset; };
struct FA9PrologueChapter { float Start; float End; const TCHAR* Year; const TCHAR* Title; };

UCLASS()
class AETHER9_API UA9PrologueDirector : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return true; }

	/** Bu açılışta kendiliğinden oynamalı mı? (ilk açılış ya da -A9Prolog=1) */
	static bool ShouldAutoPlay();
	static bool HasBeenWatched();
	static void SetWatched(bool bWatched);

	/** Varlıklar yoksa false döner ve menü normal açılır. */
	bool Start(bool bReplay);
	void Skip();
	/** Doğrulama: verilen saniyeye atlar (ses de oraya sarılır). */
	void Seek(float Seconds);
	bool IsPlaying() const { return bPlaying; }
	float GetTime() const { return Time; }
	float GetFade() const { return Fade; }
	float GetPromptAlpha() const;
	void NotifyInput() { PromptUntil = Time + 4.f; }
	FString DebugState() const;

	static const TArray<FA9PrologueLine>& Lines();
	static const TArray<FA9PrologueChapter>& Chapters();
	static const TArray<FA9PrologueClip>& Clips();
	/** Şu an gösterilen video; oyun içi planlarda null. */
	UMediaTexture* GetVideo() const;
	static constexpr float TitleTime = 91.6f;
	static constexpr float EndTime = 99.f;

private:
	void Finish(const TCHAR* Why);
	void BuildSets();
	void DestroySets();
	void EnterAct(int32 Act);
	void LeaveAct();
	void UpdateSets();
	void UpdateVideo();
	void SyncAudio(bool bForce);
	FTransform FrameFor(TCHAR Kind) const;
	UStaticMeshComponent* AddPart(const TCHAR* Mesh, const FVector& At);
	UPointLightComponent* AddLight(const FVector& At, const FLinearColor& Color, float Candela, float Radius, float Source, bool bShadow = false);

	UPROPERTY(Transient) TObjectPtr<AActor> Stage;
	UPROPERTY(Transient) TMap<FName, TObjectPtr<UStaticMeshComponent>> Parts;
	UPROPERTY(Transient) TMap<FName, TObjectPtr<UPointLightComponent>> Lights;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Mids;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> MoonMid;
	UPROPERTY(Transient) TObjectPtr<ULevelSequencePlayer> Player;
	UPROPERTY(Transient) TObjectPtr<ALevelSequenceActor> SequenceActor;
	UPROPERTY(Transient) TArray<TObjectPtr<ACineCameraActor>> Cameras;
	UPROPERTY(Transient) TObjectPtr<UA9PrologueWidget> Widget;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Music;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Voice;
	UPROPERTY(Transient) TArray<TObjectPtr<USoundBase>> VoiceClips;
	UPROPERTY(Transient) TObjectPtr<USoundBase> MusicClip;
	/** Şimdiki ve sıradaki klip (önceden açılır). */
	UPROPERTY(Transient) TObjectPtr<UA9MediaSlot> Clip;
	UPROPERTY(Transient) TObjectPtr<UA9MediaSlot> NextClip;
	UPROPERTY(Transient) TObjectPtr<UA9MediaSlot> OldClip;
	int32 ClipIndex = -1;
	int32 NextIndex = -1;
	int32 ClipMisses = 0;
	bool bVideoShown = false;
	TArray<TWeakObjectPtr<AActor>> HiddenTerrain;
	TArray<TWeakObjectPtr<USceneComponent>> FrozenFx;
	TWeakObjectPtr<AActor> SavedView;
	FVector StageOrigin = FVector::ZeroVector;
	FTransform CraftCenter;
	FTransform CraftRoot;
	FVector MoonOffset = FVector::ZeroVector;
	float Time = 0.f;
	float Fade = 1.f;
	float SkipTime = -1.f;
	float PromptUntil = 6.f;
	int32 CurrentAct = -1;
	int32 VoiceIndex = -1;
	int32 PlayCount = 0;
	bool bPlaying = false;
	bool bReplaying = false;
	bool bWasPaused = false;
	bool bTerrainShown = true;
};
