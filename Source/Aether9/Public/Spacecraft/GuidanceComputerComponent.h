// GuidanceComputerComponent.h
// A-9 DSKY: güdüm bilgisayarının tuş takımı ve ekran mantığı (Apollo DSKY'den esinli).
//
// 16 tuş: 0-9, VERB, NOUN, ENTR, CLR, RSET, PRO. Tuşlar SwitchId'si "DSKY_0".."DSKY_9",
// "DSKY_VERB", "DSKY_NOUN", "DSKY_ENTR", "DSKY_CLR", "DSKY_RSET", "DSKY_PRO" olan
// yaylı BaseCockpitSwitch butonlarıdır.
//
// Desteklenen girişler:
//   VERB 3 7 ENTR  n n ENTR   -> program değiştir (ör. V37E 63E = PROG 63)
//   VERB 1 6 NOUN 6 0 ENTR    -> izleme: R1 yatay hız (0.1 m/s), R2 düşey hız (0.1 m/s), R3 irtifa (m)
//   VERB 1 6 NOUN 6 1 ENTR    -> izleme: R1 ana yakıt %, R2 RCS %, R3 kalan yanma süresi (sn)
//   RSET                      -> OPR ERR ve PROG ALARM'ı siler
//   PRO                       -> "devam" onayı (sekanslar dinler)
//   VERB 0 6 NOUN n n ENTR    -> tek seferlik gösterim (programlar ekranı bununla ister)
//   VERB 2 1|2|3 NOUN 6 9 ENTR -> N69'un R1|R2|R3 kaydını yükle: + / - , en çok 5 hane, ENTR
//   VERB 2 5 NOUN 6 9 ENTR     -> N69'un üç kaydını sırayla yükle
//   KEY REL                   -> program ekranı tutuyorsa operatöre bırakır; program ekran
//                                istiyorsa (KEY REL lambası yanık) ekranı programa verir
//
// İsimler (NOUN):
//   60 yatay hız, düşey hız (0.1 m/s), irtifa (m)      61 ana yakıt %, RCS %, yanma süresi (sn)
//   63 irtifa (m), düşey hız (0.1 m/s), ana yakıt %    64 temasa süre (sn), düşey hız, irtifa
//   67 iniş bölgesi: zemin eğimi (0.1°), yatay hız (0.1 m/s), irtifa (m)   [O1]
//   68 iniş özeti: temas düşey hızı, yatay hız (0.1 m/s), kalan yakıt %
//   69 iniş parametreleri (yüklenebilir): P66 hedef alçalma hızı (0.1 m/s), P66 geçiş irtifası (m),
//      güvenli alçalma sınırı (0.1 m/s)
//
// İniş programları:
//   P63 frenleme -> radar irtifası HighGate altına inince P64 yaklaşma -> N69 R2 altına inince
//   P66 son iniş (gaz bilgisayarda: hedef alçalma hızını tutar, tetikler hedefi değiştirir)
//   -> temas sondası yüzeye değince CONTACT + motor kesme -> temas anında P68 ve N68 özeti.
//
// Tanınmayan giriş OPR ERR yakar. Program alarmı (1202) aktifken izleme donar.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "GuidanceComputerComponent.generated.h"

class ABaseCockpitSwitch;
class UShipSystemsComponent;
class USpacecraftTelemetryComponent;

UENUM(BlueprintType)
enum class EDSKYKey : uint8
{
	Digit,
	Verb,
	Noun,
	Enter,
	Clear,
	Reset,
	Proceed,
	Plus,
	Minus,
	KeyRelease
};

/** CRT'de gösterilecek alanlar. Boş dize = sönük hane. */
USTRUCT(BlueprintType)
struct FDSKYDisplay
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "DSKY") bool bPowered = false;
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") FString Prog;
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") FString Verb;
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") FString Noun;
	/** İşaret + 5 hane, ör. "+00123". */
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") FString R1;
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") FString R2;
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") FString R3;
	/** Bilgisayar veri güncellerken kısa süre yanar. */
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") bool bCompActivity = false;
	/** Program ekran istiyor ama operatör ekranı tutuyor: KEY REL ile verilir. */
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") bool bKeyRelease = false;
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") bool bOperatorError = false;
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") bool bProgramAlarm = false;
	/** Giriş beklenirken VERB/NOUN haneleri yanıp söner. */
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") bool bAwaitingInput = false;
	/** ALT: iniş radarı irtifa verisi yok ya da makullük testinden geçmedi. */
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") bool bAltFlag = false;
	/** RESTART: bilgisayar enerji kaybından sonra yeniden başladı (RSET ile söner). */
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") bool bRestart = false;
	/** Radar güncellemeleri V57 ile kesildi. */
	UPROPERTY(BlueprintReadOnly, Category = "DSKY") bool bRadarInhibited = false;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnDSKYDisplayChanged, const FDSKYDisplay&, Display);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnGuidanceProgramChanged, int32, Program);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnGuidanceProgramAlarm, int32, AlarmCode, bool, bActive);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnGuidanceProceed);

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API UGuidanceComputerComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UGuidanceComputerComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** DSKY_ ile başlayan şalterleri dinlemeye alır; diğerleri yok sayılır. */
	UFUNCTION(BlueprintCallable, Category = "DSKY")
	void RegisterSwitch(ABaseCockpitSwitch* Switch);

	/** Tuş basışı. Digit için 0..9. */
	UFUNCTION(BlueprintCallable, Category = "DSKY")
	void PressKey(EDSKYKey Key, int32 Digit = 0);

	/** Program alarmı tetikler (ör. 1202). RSET ile silinir. */
	UFUNCTION(BlueprintCallable, Category = "DSKY")
	void TriggerProgramAlarm(int32 AlarmCode = 1202);

	/** Programı doğrudan ayarlar (sekanslar için). */
	UFUNCTION(BlueprintCallable, Category = "DSKY")
	void SetProgram(int32 NewProgram);

	/** Program adına ekran ister (ör. 16, 60). Operatör ekranı tutuyorsa KEY REL lambası yanar. */
	UFUNCTION(BlueprintCallable, Category = "DSKY")
	void ShowProgramDisplay(int32 InVerb, int32 InNoun);

	/** Derece: aracın altındaki zeminin eğimi (N67 R1). Yüzey menzil dışındaysa -1. */
	UFUNCTION(BlueprintPure, Category = "Descent")
	float GetSurfaceSlopeDeg() const;

	UFUNCTION(BlueprintPure, Category = "DSKY")
	int32 GetProgram() const { return Program; }

	UFUNCTION(BlueprintPure, Category = "DSKY")
	bool IsProgramAlarmActive() const { return bProgramAlarm; }

	UFUNCTION(BlueprintPure, Category = "DSKY")
	const FDSKYDisplay& GetDisplay() const { return Display; }

	// ---- İniş ----
	/** P66'da gaz bilgisayardadır (hedef alçalma hızı tutulur). */
	UFUNCTION(BlueprintPure, Category = "Descent")
	bool HasThrottleAuthority() const;

	/** P66 otomatik gazı: 0..1 gaz kolu değeri döndürür. */
	UFUNCTION(BlueprintCallable, Category = "Descent")
	float UpdateAutoThrottle(float DeltaTime);

	/** P66 hedef alçalma hızını değiştirir (m/s; + = daha yavaş alçal). Pilotun ROD düğmesi. */
	UFUNCTION(BlueprintCallable, Category = "Descent")
	void NudgeTargetSinkRate(float DeltaMetersPerSecond);

	UFUNCTION(BlueprintPure, Category = "Descent")
	float GetTargetSinkRate() const { return LoadParams[0] * 0.1f; }

	/** Temas sondası ya da temas motoru kesti; yeni program seçilene kadar gaz sıfırdır. */
	UFUNCTION(BlueprintPure, Category = "Descent")
	bool IsEngineStopLatched() const { return bEngineStopLatched; }

	/** İniş durumunu temizler (test / yeniden deneme). Programı değiştirmez. */
	UFUNCTION(BlueprintCallable, Category = "Descent")
	void ResetDescent();

	// ---- Seyir (durum vektörü) ----
	/** m. Bilgisayarın İRTİFA TAHMİNİ (ataletsel + radar katılımı). Faz geçişleri bunu kullanır. */
	UFUNCTION(BlueprintPure, Category = "Navigation")
	float GetAgcAltitude() const { return AgcAltitude; }

	UFUNCTION(BlueprintPure, Category = "Navigation")
	bool IsNavigationValid() const { return bAgcNavValid; }

	/** m. Düzeltilmiş radar irtifası − bilgisayar irtifası (N66 R3). */
	UFUNCTION(BlueprintPure, Category = "Navigation")
	float GetDeltaH() const { return DeltaH; }

	UFUNCTION(BlueprintPure, Category = "Navigation")
	bool IsRadarIncorporationEnabled() const { return bRadarIncorporation; }

	/** V57 ile aynı: radar verisinin durum vektörüne katılması. */
	UFUNCTION(BlueprintCallable, Category = "Navigation")
	void SetRadarIncorporation(bool bEnabled);

	/** İzlenen isim (V06/V16), izleme yoksa -1. Arıza yönetmeni okur. */
	UFUNCTION(BlueprintPure, Category = "DSKY")
	int32 GetMonitoredNoun() const { return bMonitoring ? Noun : -1; }

	UFUNCTION(BlueprintPure, Category = "DSKY")
	bool IsPoweredUp() const { return IsPowered(); }

	/** Zorluk: başlangıç durum vektörü hatası (irtifa oranı) ve ivmeölçer sapması (m/s). */
	UFUNCTION(BlueprintCallable, Category = "Navigation")
	void SetNavigationErrors(float ErrorFraction, float VelocityBias) { StateVectorErrorFraction = ErrorFraction; VelocityBiasMax = VelocityBias; }

	UFUNCTION(BlueprintPure, Category = "Descent")
	float GetHighGateAltitude() const { return HighGateAltitudeM; }

	UFUNCTION(BlueprintPure, Category = "Descent")
	float GetLowGateAltitude() const { return static_cast<float>(LoadParams[1]); }

	UPROPERTY(BlueprintAssignable, Category = "DSKY")
	FOnDSKYDisplayChanged OnDisplayChanged;

	UPROPERTY(BlueprintAssignable, Category = "DSKY")
	FOnGuidanceProgramChanged OnProgramChanged;

	UPROPERTY(BlueprintAssignable, Category = "DSKY")
	FOnGuidanceProgramAlarm OnProgramAlarmChanged;

	/** PRO tuşuna basıldı. */
	UPROPERTY(BlueprintAssignable, Category = "DSKY")
	FOnGuidanceProceed OnProceedPressed;

protected:
	virtual void BeginPlay() override;

	/** Tuş şalterlerinin kimlik ön eki. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY")
	FString KeySwitchPrefix = TEXT("DSKY_");

	/** Geçerli program numaraları. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY")
	TArray<int32> ValidPrograms = { 0, 63, 64, 66, 68 };

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY", meta = (ClampMin = "0", ClampMax = "99"))
	int32 InitialProgram = 63;

	/** İzleme (VERB 16) yenileme hızı (Hz). Dönemin donanımı gibi ağır. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY", meta = (ClampMin = "0.2", ClampMax = "10.0"))
	float MonitorRefreshHz = 1.f;

	/** COMP ACTY lambasının her güncellemede yanık kaldığı süre (sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY", meta = (ClampMin = "0.0"))
	float CompActivityFlashTime = 0.18f;

	// ---- İniş ----
	/** P63 -> P64 geçişi: radar irtifası (m). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Descent", meta = (ClampMin = "10.0"))
	float HighGateAltitudeM = 500.f;

	/** N69 varsayılanları: R1 hedef alçalma hızı (m/s), R2 P66 geçiş irtifası (m), R3 güvenli sınır (m/s). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Descent")
	float DefaultTargetSinkRate = -1.0f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Descent", meta = (ClampMin = "5.0"))
	float DefaultLowGateAltitudeM = 150.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Descent")
	float DefaultSinkLimit = -5.0f;

	/** SINK RATE uyarısının sönmesi için hızın sınırın bu kadar üstüne çıkması gerekir (m/s). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Descent", meta = (ClampMin = "0.0"))
	float SinkWarningHysteresis = 0.5f;

	/** İniş programları bu irtifanın üstünde görülünce "kurulur" (yerde doğan aracı yok sayar). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Descent", meta = (ClampMin = "1.0"))
	float DescentArmAltitudeM = 10.f;

	/** Temas sondası boyu: ayakların altında (m). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Descent", meta = (ClampMin = "0.0"))
	float ContactProbeLengthM = 1.7f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Descent")
	bool bAutoEngineStopOnContact = true;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Descent")
	bool bP66AutoThrottle = true;

	// ---- Seyir hataları ----
	/** Başlangıç durum vektörü hatası: irtifanın bu oranı kadar (rastgele işaret). 0 = kusursuz. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Navigation", meta = (ClampMin = "0.0", ClampMax = "0.5"))
	float StateVectorErrorFraction = 0.06f;

	/** m/s: ivmeölçer sapmasından irtifa hızı hatası (en fazla; rastgele). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Navigation", meta = (ClampMin = "0.0"))
	float VelocityBiasMax = 0.25f;

	/** 1/sn: radar katılım kazancı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Navigation", meta = (ClampMin = "0.0"))
	float RadarIncorporationGain = 0.6f;

	/** Makullük testi: |ΔH| bu sınırı aşarsa radar verisi reddedilir: max(Min, Oran × irtifa). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Navigation", meta = (ClampMin = "1.0"))
	float ReasonablenessMinM = 25.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Navigation", meta = (ClampMin = "0.0"))
	float ReasonablenessFraction = 0.12f;

	/** P66 gaz denetimi: oransal ve integral kazanç (gaz / (m/s)). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Descent")
	float AutoThrottleKp = 0.12f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Descent")
	float AutoThrottleKi = 0.04f;

private:
	enum class EEntryField : uint8 { None, Verb, Noun, Program, Data };

	UFUNCTION()
	void HandleSwitchChanged(ABaseCockpitSwitch* Switch, int32 NewPosition, float NormalizedValue);

	void BeginField(EEntryField Field);
	/** Yarım kalan girişi alana yazar. Geçersizse false. */
	bool CommitEntry();
	void ExecuteVerb();
	void UpdateMonitor();
	void SetOperatorError();
	void RebuildDisplay();
	void RequestProgramDisplay(int32 InVerb, int32 InNoun);
	void ApplyDisplayRequest(int32 InVerb, int32 InNoun);
	void UpdateDescent(float DeltaTime);
	void SetCaution(FName WarningId, bool bActive);
	bool IsDescentProgram() const { return Program == 63 || Program == 64 || Program == 66; }
	static bool IsDisplayNoun(int32 InNoun);

	UFUNCTION()
	void HandleTouchdown(float VerticalSpeed, float HorizontalSpeed);
	bool IsPowered() const;

	static FString FormatRegister(int32 Value);
	static FString FormatTwoDigits(int32 Value);

	UPROPERTY(Transient)
	TObjectPtr<UShipSystemsComponent> Systems;

	UPROPERTY(Transient)
	TObjectPtr<USpacecraftTelemetryComponent> Telemetry;

	FDSKYDisplay Display;

	int32 Program = 0;
	int32 Verb = -1; // -1 = boş
	int32 Noun = -1;
	int32 Registers[3] = { 0, 0, 0 };
	bool bRegistersValid = false;

	EEntryField EntryField = EEntryField::None;
	FString Entry;

	bool bMonitoring = false;
	bool bOperatorError = false;
	bool bProgramAlarm = false;
	int32 ActiveAlarmCode = 0;

	bool bWasPowered = false;
	float MonitorAccumulator = 0.f;
	float CompActivityRemaining = 0.f;

	// Veri girişi (V21/22/23/25)
	int32 DataIndex = 0;
	int32 DataLastIndex = 0;
	int32 DataSign = 0; // 0 = işaret yok, +1 / -1

	// N69: R1 hedef alçalma (0.1 m/s), R2 geçiş irtifası (m), R3 güvenli sınır (0.1 m/s)
	int32 LoadParams[3] = { -10, 150, -50 };

	// Ekran sahipliği
	bool bProgramOwnsDisplay = false;
	bool bKeyReleasePending = false;
	int32 PendingVerb = -1;
	int32 PendingNoun = -1;

	// İniş
	bool bDescentArmed = false;
	bool bContactProbe = false;
	bool bEngineStopLatched = false;
	bool bLanded = false;
	float ThrottleIntegral = 0.f;
	float SinkNudgeAccumulator = 0.f;
	int32 TouchdownSummary[3] = { 0, 0, 0 };

	// Seyir
	void UpdateNavigation(float DeltaTime);
	bool bAgcNavValid = false;
	float AgcAltitude = 0.f;
	float AgcVelBias = 0.f;
	float DeltaH = 0.f;
	int32 RadarBiasCorrM = 0;
	bool bRadarIncorporation = true;
	bool bAltFlag = false;
	bool bRestartFlag = false;
	bool bRadarDataAccepted = false;
	int32 LoadNoun = -1;
	FRandomStream NavRng;

	UPROPERTY(Transient)
	TObjectPtr<class UCautionWarningComponent> CautionWarning;

	UPROPERTY(Transient)
	TObjectPtr<class USpacecraftFlightComponent> Flight;
};
