// A9RadioSubsystem.h
// Gemideki ve üsteki radyo: bant çalar, kadran, bağlantı durumu, seviyeler. Görev telsizinden (LandingGuide) tamamen ayrıdır;
// telsiz konuşurken radyo kısılır. Hiçbir zaman kendiliğinden açılmaz; internete yalnız oyuncu kendi listesindeki bir istasyonu açınca bağlanır.
#pragma once

#include "CoreMinimal.h"
#include "Radio/A9RadioCatalog.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "A9RadioSubsystem.generated.h"

class FA9WebStream;
class USoundWaveProcedural;
class UA9RadioWidget;
class UAudioComponent;

/** Dünya ile radyo yolu: görev iletişim simülasyonundan yalnız okur, onu değiştirmez. */
struct FA9Uplink
{
	float Quality = 1.f;         // 0..1
	FString Route;               // "Direct Earth uplink", "Lunar relay", ...
};

UCLASS()
class AETHER9_API UA9RadioSubsystem : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	virtual void Tick(float Dt) override;
	virtual bool IsTickable() const override { return bReady; }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9RadioSubsystem, STATGROUP_Tickables); }
	static UA9RadioSubsystem* Get(const UObject* Context);

	void SetOn(bool bNow);
	bool IsOn() const { return bOn; }
	/** Görünen istasyonlar arasında gezer (tarihsel kipte dünya istasyonları yoktur). */
	void Tune(int32 Direction);
	void SetStation(int32 Index);
	int32 GetStation() const { return Station; }
	const FA9RadioStation& Current() const { return A9Radio::Stations()[Station]; }
	const FA9RadioTrack* NowPlaying() const;
	void NextTrack(int32 Direction = 1);
	bool CanPlay(int32 Index) const;
	/** Kart için kısa durum: "ON AIR", "NO SIGNAL FROM EARTH", "NOT LICENSED FOR THIS GAME" ... */
	FString Status() const;
	const FA9Uplink& Link() const { return Uplink; }
	TArray<int32> Visible() const;

	/** İnternet yayınının durumu: "connecting", "no connection" ya da açıklaması. */
	FString StreamNote() const;
	bool IsStreaming() const { return bStreaming; }
	/** 0 radyo, 1 görev müziği, 2 ortam, 3 görev telsizi, 4 kask nefesi. 0..10 */
	int32 GetLevel(int32 Which) const { return Level[Which]; }
	void StepLevel(int32 Which, int32 Direction);
	/** Başka sistemler için çarpan. */
	static float Ambient(const UObject* Context);
	static float Comm(const UObject* Context);
	/** Kask içindeki nefes; 0 kapalı. */
	static float Breath(const UObject* Context);
	bool IsFavorite(int32 Index) const { return Favorites.Contains(FString(A9Radio::Stations()[Index].Id)); }
	void ToggleFavorite();
	void StorePreset(int32 Slot);
	void RecallPreset(int32 Slot);
	const TArray<FString>& GetPresets() const { return Presets; }

	bool bHistorical = false;    // 1957-1969 kipi: modern istasyonlar listede yok
	bool bDuck = true;           // kalkış, iniş ve telsizde kıs
	bool bMissionMusic = false;  // ana göre özgün müzik; varsayılan kapalı
	void SaveSettings() const;
	/** Kariyer uçuşları 1957-1969'da geçer: kip ne olursa olsun modern istasyon gelmez. */
	bool IsHistoricalNow() const;

	void TogglePanel();
	bool IsPanelOpen() const;
	void OpenSite() const;
	float GetHeard() const { return Heard; }

private:
	void LoadSettings();
	void Play(const FA9RadioTrack* T, float From = 0.f);
	void StopAll(float Fade);
	void StartStream(const FString& Source);
	void TickStream(float Dt);
	void TickLink();
	FString Moment() const;
	bool InFlight() const;

	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Now;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Before;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Noise;
	UPROPERTY(Transient) TObjectPtr<UA9RadioWidget> Panel;
	bool bReady = false;
	bool bOn = false;
	int32 Station = 0;
	int32 Track = 0;
	int32 Level[5] = { 6, 5, 10, 10, 5 };
	TSharedPtr<FA9WebStream> Web;
	UPROPERTY(Transient) TObjectPtr<USoundWaveProcedural> WebWave;
	FString WebSource;
	bool bStreaming = false;
	int32 WebTries = 0;
	float WebWait = 0.f;
	TArray<FString> Favorites, Presets;
	FA9Uplink Uplink;
	float ViewHeld = 0.f;
	float LinkIn = 0.f;
	float Duck = 1.f;
	float Burst = 0.f;           // kadran çevrilirken parazit, s
	float Left = 0.f;            // parçanın kalan süresi
	float Heard = 0.f;           // çıkıştaki seviye (gösterge için)
	FString LastMoment;
	bool bMomentPlaying = false;
	double PeriodClock = 0.0;
};
