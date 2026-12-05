// RadioComponent.h
// Telsiz ve görev kontrol diyalogları. Her satır şu sırayla çalar:
//   açılış tonu (klik/bip) -> cızırtı yükselir -> ses (telsiz işlemcisinden geçer)
//   -> kapanış tonu + squelch kuyruğu -> cızırtı söner
// Satırlar kuyruğa alınır; üst üste binmez.
//
// Altyazı ekrana kendiliğinden çizilmez: On Line Started / Finished olayları metni
// verir. Blueprint onu ya telsiz konsolundaki ekranda (kokpit içi) akıtır ya da
// yalnızca ayarlarda açıksa erişilebilirlik altyazısı olarak gösterir.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/DataTable.h"
#include "RadioComponent.generated.h"

class UAudioComponent;
class UShipSystemsComponent;
class USoundBase;

/** Telsiz satırı (DataTable satır yapısı). */
USTRUCT(BlueprintType)
struct FRadioLine : public FTableRowBase
{
	GENERATED_BODY()

	/** Konuşan (ör. "KRASNOGRAD", "AETHER 9"). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio")
	FText Speaker;

	/** Altyazı / konsol metni. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio", meta = (MultiLine = "true"))
	FText Text;

	/** Ses kaydı. Boşsa satır yalnızca metin olarak, tahmini sürede "çalar". */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio")
	TObjectPtr<USoundBase> Voice;

	/** Doğru: yer kontrolden geliyor (telsiz işlemi + tonlar). Yanlış: astronotun kendi sesi (kask içi, tonsuz). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio")
	bool bFromGround = true;

	/** Sinyal kalitesi 0..1: düşükse cızırtı artar, ses kesilir (yörünge geçişi sonu, anten sorunu). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float SignalQuality = 0.85f;

	/**
	 * 0..1: yer istasyonunun mikrofonuna sızan ortam sesi (ör. yağmur ve rüzgâr).
	 * Ses, telsiz işlemcisinin İÇİNDE ve cızırtının arkasında duyulur; vakum kuralını
	 * bozmaz, çünkü kaynağı Dünya'daki mikrofondur. Yalnızca yer kontrol satırlarında.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float GroundAmbience = 0.f;

	/** Satırdan önce bekleme (sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio", meta = (ClampMin = "0.0"))
	float PreDelay = 0.f;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnRadioLineEvent, FName, LineId, const FRadioLine&, Line);

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API URadioComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	URadioComponent();

	/** Satırı kuyruğa ekler. Tablo ya da satır yoksa false. */
	UFUNCTION(BlueprintCallable, Category = "Radio")
	bool PlayLine(FName LineId);

	/** Kuyruğu boşaltır ve çalan satırı keser (zaman sıçraması, güç kesintisi). */
	UFUNCTION(BlueprintCallable, Category = "Radio")
	void StopAll();

	UFUNCTION(BlueprintCallable, Category = "Radio")
	void SetLineTable(UDataTable* InTable) { LineTable = InTable; }

	/** Çalan ya da bekleyen satır var mı? */
	UFUNCTION(BlueprintPure, Category = "Radio")
	bool IsBusy() const { return bTransmitting || Queue.Num() > 0; }

	/** Konuşma başladı: metni konsolda / altyazıda göster. */
	UPROPERTY(BlueprintAssignable, Category = "Radio")
	FOnRadioLineEvent OnLineStarted;

	UPROPERTY(BlueprintAssignable, Category = "Radio")
	FOnRadioLineEvent OnLineFinished;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio")
	TObjectPtr<UDataTable> LineTable;

	/**
	 * Telsiz ses işlemcisi (MetaSound Source: MS_Radio_Voice). Parametreleri:
	 * Voice (WaveAsset), SignalQuality (float), GroundAmbience (float). Boşsa kayıt işlenmeden çalınır.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio|Audio")
	TObjectPtr<USoundBase> RadioVoiceProcessor;

	/** Döngülü cızırtı yatağı (MS_Radio_Static). Parametresi: Level (float 0..1). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio|Audio")
	TObjectPtr<USoundBase> StaticLoop;

	/** Yayın başı tonu (kısa bip + klik). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio|Audio")
	TObjectPtr<USoundBase> OpenTone;

	/** Yayın sonu tonu + squelch kuyruğu. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio|Audio")
	TObjectPtr<USoundBase> CloseTone;

	/** Açılış tonundan sonra sesin başlamasına kadar geçen süre (sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio|Audio", meta = (ClampMin = "0.0"))
	float OpenToneLead = 0.28f;

	/** İki satır arasındaki en kısa boşluk (sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio", meta = (ClampMin = "0.0"))
	float GapBetweenLines = 0.6f;

	/** Sesi olmayan satırlar için karakter başına süre (sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio", meta = (ClampMin = "0.01"))
	float SecondsPerCharacter = 0.065f;

	/** Telsiz Bara A'dan beslenir; enerjisizken gelen satırlar duyulmaz ama senaryo ilerler. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Radio")
	bool bRequiresPower = true;

private:
	void StartNextLine();
	void BeginVoice();
	void FinishLine();
	bool IsPowered() const;
	void SetStaticLevel(float Level);

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> VoiceAudio;

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> StaticAudio;

	UPROPERTY(Transient)
	TObjectPtr<UShipSystemsComponent> Systems;

	TArray<FName> Queue;
	FName CurrentLineId = NAME_None;
	FRadioLine CurrentLine;
	bool bTransmitting = false;
	bool bCurrentAudible = false;

	FTimerHandle StageTimer;
};
