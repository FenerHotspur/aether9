// A9FilmSubsystem.h
// Video dosyaları (Content/Movies): dokuz anlatımlı AETHER9 filmi ve onların sessiz klipleri.
//
//  - UA9MediaSlot : tek video yuvası (Media Player + Media Texture + isteğe bağlı ses). Açma eşzamansızdır, oyun beklemez.
//  - Tam ekran film: menüden Film Archive ya da inişten Dünya'ya dönüşe geçiş. Atlanabilir; dosya açılmazsa akış sürer.
//  - Kutu içi klip: görev brifingi ve arşiv ön izlemesi. Sessiz, döngülü.
//  - Açılış filmi (UA9PrologueDirector) aynı yuvaları kullanır.
//  - Aynı anda en çok iki yuva açıktır; kullanılmayan kapatılır (kod çözücü ve bellek boşa durmaz).
//
// CVar: a9.Filmler 0|1 (geçiş filmleri)     Konsol: a9.Film oynat <no>|atla|durum

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9FilmSubsystem.generated.h"

class UMediaPlayer;
class UMediaSoundComponent;
class UMediaTexture;

struct FA9Film { int32 No; const TCHAR* Title; const TCHAR* Summary; };

UCLASS()
class AETHER9_API UA9MediaSlot : public UObject
{
	GENERATED_BODY()

public:
	/** Content/Movies/<File>. Offset: başlangıç saniyesi. Ses istenirse Owner üstünde bir bileşen kurulur. */
	bool Open(const FString& File, float Offset, bool bLoop, AActor* SoundOwner = nullptr);
	void Play();
	void Close();
	/** Her kare çağrılır: açılınca başlangıç anına sarar, istenmişse oynatır. */
	void Update();
	bool IsReady() const;
	bool HasFailed() const;
	/** İlk kare geldi mi? (öncesinde doku siyahtır) */
	bool HasPicture() const { return bPicture; }
	bool IsFinished() const;
	float GetTime() const;
	float GetDuration() const;
	const FString& GetFile() const { return FileName; }
	/** Oynatıcının ham durumu: takılan bir açılışın sebebini günlüğe yazmak için. */
	FString Describe() const;
	UMediaTexture* GetTexture() const { return Texture; }

private:
	UPROPERTY(Transient) TObjectPtr<UMediaPlayer> Player;
	UPROPERTY(Transient) TObjectPtr<UMediaTexture> Texture;
	UPROPERTY(Transient) TObjectPtr<UMediaSoundComponent> Sound;
	FString FileName;
	float StartAt = 0.f;
	double OpenedAt = 0.0;
	bool bWantPlay = false;
	bool bSeeked = false;
	bool bStarted = false;
	bool bPicture = false;
	bool bLooping = false;
};

/** Tam ekran film: görüntü oranı korunur, kenarlar siyah. */
UCLASS()
class AETHER9_API UA9FilmWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Videoyu oranını bozmadan alana sığdırır. */
	static void PaintVideo(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geo, UMediaTexture* Texture, float Alpha);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bParentEnabled) const override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
};

UCLASS()
class AETHER9_API UA9FilmSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return true; }

	static const TArray<FA9Film>& All();
	/** Görev kimliğine uygun brifing klibi. */
	static int32 ForMission(const FString& MissionId);
	static bool TransitionsEnabled();
	static FString FilmFile(int32 No) { return FString::Printf(TEXT("A9_Film_%02d.mp4"), No); }
	static FString ClipFile(int32 No) { return FString::Printf(TEXT("A9_Klip_%02d.mp4"), No); }

	/** Tam ekran oynatır; bitince, atlanınca ya da açılamazsa Done çağrılır. Oyun bu sürede duraklar. */
	bool PlayFilm(int32 No, TFunction<void()> Done);
	/** Dönüm noktası filmi: oyun her açıldığında en çok bir kez, atlanabilir; a9.Filmler 0 iken hiç. */
	static void PlayOnce(UWorld* World, int32 No);
	void SkipFilm();
	bool IsPlaying() const { return Film != nullptr; }
	float GetFade() const { return Fade; }
	float GetElapsed() const { return Elapsed; }
	UMediaTexture* GetFilmTexture() const;

	/** Menü kutusu: klibi açar (aynı klip açıksa dokunmaz) ve dokusunu döndürür; görüntü henüz yoksa null. */
	UMediaTexture* ShowInset(int32 No);
	void HideInset();
	FString DebugState() const;

private:
	void Finish(const TCHAR* Why);
	bool OpenFilm(bool bWithSound);

	UPROPERTY(Transient) TObjectPtr<UA9MediaSlot> Film;
	UPROPERTY(Transient) TObjectPtr<UA9MediaSlot> Inset;
	UPROPERTY(Transient) TObjectPtr<UA9FilmWidget> Widget;
	UPROPERTY(Transient) TObjectPtr<AActor> SoundActor;
	TFunction<void()> OnDone;
	int32 FilmNo = 0;
	int32 InsetNo = 0;
	int32 Played = 0;
	float Elapsed = 0.f;
	float Fade = 1.f;
	float SkipAt = -1.f;
	float MaxGap = 0.f;
	/** Görüntü gelmeden geçen süre ve kaçıncı açılış: takılan oynatıcı oyuncuyu siyah ekranda bırakmasın. */
	float Stalled = 0.f;
	int32 Attempt = 0;
	bool bWasPaused = false;
};
