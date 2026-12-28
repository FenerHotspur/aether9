// A9MediaSet.h
// Üste duran çalışan radyo ya da televizyon: açılır, kadranı elle çevrilir, bandı değişir, sesi kısılır. İstasyonlar Content/Data/Media/yayin.txt içindedir.
// Yayın dünyanın saatiyle akar: kapalıyken de sürer, açınca ortasından yakalanır; aynı istasyondaki iki alıcı aynı sözü söyler. Yalnız açıkken işler.
#pragma once

#include "Components/SceneComponent.h"
#include "CoreMinimal.h"
#include "A9MediaSet.generated.h"

class UAudioComponent;
class USoundBase;
class UStaticMeshComponent;

namespace A9Media
{
	struct FShow { TCHAR Kind = TEXT('S'); int32 From = 0, To = 0, Picture = 0; FString Said, English, Asset; bool bReal = false; };   // Kind A: arşiv kaydı (Said adı, English söylenen); bReal: kaynağı belli
	struct FStation { FString Id, Name; bool bTv = false; int32 Band = 0; double At = 0.0; TArray<FShow> Shows; };
	AETHER9_API const TArray<FStation>& Stations();
	/** Oyunun günü, YYYYMMDD. Üsteki sabah 16 Temmuz 1969'dur; sınama: a9.MedyaGun. */
	AETHER9_API int32 Today();
	/** Bandın iki ucu: AM kHz, kısa dalga MHz, TV kanalı. */
	AETHER9_API FVector2D Range(int32 Band);
	/** İstasyonun bu yerde duyulan gücü, 0-1. */
	AETHER9_API float Strength(const FStation& S, int32 Band, double At);
	/** Haber saatinde okunacak haber (1-10, Documentation/RADYO_HABERLERI.md). Görev, oyuncunun yaptığı işi böyle duyurur; bir sonraki haber saatinde çalar. */
	AETHER9_API void Tell(int32 No);
	AETHER9_API int32 Told();
	/** Yayının saati: harita değişince kaldığı yerden sürer. */
	AETHER9_API double Clock(const UWorld* W);
	/** Harita değişmek üzere. */
	AETHER9_API void Depart(const UWorld* W);
	/** O gün yayında olan parçalar. */
	AETHER9_API TArray<int32> OnAir(const FStation& S, int32 Day);
	/** Sınama: hata listesi, boşsa her şey yerinde. */
	AETHER9_API TArray<FString> Check();
}

UCLASS()
class AETHER9_API UA9MediaSet : public USceneComponent
{
	GENERATED_BODY()

public:
	UA9MediaSet();
	virtual void TickComponent(float Dt, ELevelTick Type, FActorComponentTickFunction* Tick) override;
	virtual void OnComponentDestroyed(bool bHierarchy) override;

	/** bBody: gövdesi de konur; değilse yalnız ekran (odanın modelindeki televizyona). */
	virtual void Build(bool bInTv, bool bBody, double InAt, int32 InBand, float InPower);
	virtual void Toggle();
	virtual void SetOn(bool bNow);
	bool IsOn() const { return bOn; }
	bool IsTv() const { return bTv; }
	/** Makaralı teyp mi (UA9TapeDeck). */
	virtual bool IsTape() const { return false; }
	/** Kadranı çevirir: -1..1, saniyede. Televizyonda her çağrı bir kanaldır. */
	virtual void Turn(float Way, float Dt);
	virtual void NextBand();
	/** Araç radyosunun hazır düğmesi: aynı bantta sıradaki istasyona atlar. */
	void NextPreset();
	/** Sınama: kadranı doğrudan koyar. */
	virtual void TuneTo(double InAt) { At = InAt; Place(); }
	double Dial() const { return At; }
	/** Araçta: ses göstergedeki tek hoparlörden ve sac kabinden geçer (A9CabSpeaker.h). Build'den hemen sonra, açılmadan önce. */
	void PutInCab();
	/** Her kare: devir, akü çökmesi (0-1), kulağa ulaşan tizin sınırı (Hz), dışarıya kalan ses, yayının o yerdeki gücü (0-1). */
	void Cab(float Rpm, float Sag, float Cut, float Out, float Reach);
	void SetVol(int32 V) { Vol = FMath::Clamp(V, 0, 10); Place(); }
	/** İstasyon düğmesi: ibre sıradaki yayına kayar, arada hışırtı ve ıslık duyulur. */
	void Slide();
	float Glow() const { return Warm; }
	/** Yolda harita değişti: lambalar zaten sıcaktır. */
	void Heat() { Warm = 1.f; }
	/** Çalan yayın ve o anki saniyesi (geçişte köprü için). */
	UAudioComponent* OnAirNow() const { return Talk; }
	double Playhead() const;
	virtual void Louder(int32 Way);
	/** Odanın ışığı (0-1.2). */
	void SetPower(float P);
	virtual FString State() const;
	/** En iyi duyulan istasyon, yoksa -1. */
	int32 Heard() const { return Best; }

protected:
	void Show(float Dt);
	void Place();
	UAudioComponent* Voice(USoundBase* S, float Level, bool bNoise = false);

	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Parts;     // gövde, ibre, ayar düğmesi, ses düğmesi, sinyal ibresi, ekran
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Talk;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Hiss;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Whistle;
	bool bTv = false, bOn = false;
	int32 Band = 0, Vol = 6, Best = -1, Now = -1, NowStation = -1, Picture = 0;
	double At = 1000.0;
	UPROPERTY(Transient) TObjectPtr<class USoundEffectSourcePresetChain> Through[2];
	UPROPERTY(Transient) TObjectPtr<class UA9CabEffectPreset> Speaker[2];
	double Aim = -1.0, Head = 0.0, HeadAt = 0.0;
	float CabOut = 1.f, CabReach = 1.f, SaidRpm = -1.f, SaidSag = -1.f, SaidCut = -1.f, SaidWeak = -1.f, SaidVol = -1.f;
	float Warm = 0.f, Power = 1.f, Signal = 0.f, Fading = 1.f, Meter = 0.f, Step = 0.f;
};
