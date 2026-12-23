// ShipSystemsComponent.h  (v2 — çift bara, 4 RCS grubu, panel aydınlatması, 90 sn yakıt rezervi)
// Yakıt, oksijen, batarya ve gövde ısısını gerçek zamanlı hesaplar; kokpit şalterlerini
// dinler ve sonuçları uçuş / telemetri bileşenlerine ve göstergelere dağıtır.
//
// Bağımlılık zinciri:
//   MAIN BUS A + batarya  ->  Bara A: aviyonik, CRT'ler, göstergeler, güdüm bilgisayarı, radar
//   MAIN BUS B + batarya  ->  Bara B: motor valfleri, RCS, oksijen devridaimi
//   Bara B + DESCENT ENGINE ARM + ana yakıt     ->  ana motor kullanılabilir
//   Bara B + en az bir RCS QUAD + RCS yakıtı    ->  RCS kullanılabilir (yetki = açık grup / 4)
//   Bara B + CABIN O2 RECIRC + tank             ->  oksijen pompası çalışıyor
//   Bara A + LANDING RADAR                      ->  iniş radarı enerjili
//
// Kokpit materyalleri bara durumunu Material Parameter Collection üzerinden okur;
// böylece tek tek Blueprint bağlamadan tüm ekranlar ve lambalar birlikte söner.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "ShipSystemsComponent.generated.h"

class ABaseCockpitSwitch;
class UMaterialParameterCollection;
class USpacecraftFlightComponent;
class USpacecraftTelemetryComponent;

USTRUCT(BlueprintType)
struct FShipSystemsState
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Systems") float MainFuelKg = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float MainFuelFraction = 0.f;
	/** Referans (hover) itkisinde kalan yanma süresi, saniye. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float FuelSecondsRemaining = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float RCSFuelFraction = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float RCSFuelKg = 0.f;
	/** Arızalı (donmuş / sızdıran) RCS grubu sayısı. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") int32 RCSQuadsFailed = 0;

	/** Açık RCS grubu sayısı (0..4). */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") int32 RCSQuadsOpen = 0;
	/** 0..1: açık grup ve basınca göre RCS tepki oranı. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float RCSAuthority = 0.f;

	/** Bara A: ekranlar, göstergeler, bilgisayar, radar. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") bool bBusAPowered = false;
	/** Bara B: motor, RCS, oksijen pompası. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") bool bBusBPowered = false;
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float BatteryFraction = 0.f;
	/** Anlık toplam yük (Watt). Ampermetre için. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float PowerDrawWatts = 0.f;
	/** Bara B'nin yükü ve oksijen pompasının çektiği güç, W. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float BusBWatts = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float PumpWatts = 0.f;
	/** Pompa motorunun zorlanması: 1 = sağlam yatak. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float PumpDrag = 1.f;
	/** Bara B termik sigortasının ısısı: 1'de atar. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float BreakerHeat = 0.f;
	/** 0..1: panel arkası aydınlatma (Bara A yoksa 0). */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float BacklightLevel = 0.f;

	UPROPERTY(BlueprintReadOnly, Category = "Systems") bool bO2PumpRunning = false;
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float O2TankFraction = 0.f;
	/** Kabindeki karbondioksit kısmi basıncı, mmHg. Apollo: tasarım 3,8; sürekli en çok 7,6; acil durum sınırı 15. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float CabinCO2 = 1.f;
	/** 0..1. Kabin havasının kalitesi: karbondioksit ve oksijenin kötüsü. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float CabinO2Level = 1.f;

	/** °C. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float HullTempC = 20.f;

	/** kg. Kuru kütle + kalan yakıtlar. */
	UPROPERTY(BlueprintReadOnly, Category = "Systems") float TotalMassKg = 0.f;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnShipSystemsUpdated, const FShipSystemsState&, State);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnShipBoolStateChanged, bool, bActive);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnShipWarningChanged, FName, WarningId, bool, bActive);

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API UShipSystemsComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UShipSystemsComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Şalteri dinlemeye alır ve o anki konumunu uygular. İlgisiz şalterler yok sayılır. */
	UFUNCTION(BlueprintCallable, Category = "Systems|Switches")
	void RegisterSwitch(ABaseCockpitSwitch* Switch);

	// Şaltersiz (senaryo / test) kontrol
	UFUNCTION(BlueprintCallable, Category = "Systems|Switches") void SetMainBusA(bool bOn);
	UFUNCTION(BlueprintCallable, Category = "Systems|Switches") void SetMainBusB(bool bOn);
	UFUNCTION(BlueprintCallable, Category = "Systems|Switches") void SetO2Recirc(bool bOn);
	UFUNCTION(BlueprintCallable, Category = "Systems|Switches") void SetEngineArmed(bool bOn);
	UFUNCTION(BlueprintCallable, Category = "Systems|Switches") void SetRCSQuadOpen(int32 QuadIndex, bool bOpen);
	UFUNCTION(BlueprintCallable, Category = "Systems|Switches") void SetRadarEnabled(bool bOn);
	UFUNCTION(BlueprintCallable, Category = "Systems|Switches") void SetBacklight(float Level01);

	/**
	 * Kaynakları doğrudan ayarlar (görev başlangıcı, kayıttan dönüş). Negatif değer = dokunma.
	 */
	UFUNCTION(BlueprintCallable, Category = "Systems")
	void SetResourceLevels(float NewMainFuelKg, float NewRCSFuelKg, float NewO2TankKg, float NewBatteryWh);

	/**
	 * RCS grubu arızası (0..3). Arızalı grup tork üretmez ve valfi AÇIKSA yakıt sızdırır;
	 * pilot ilgili QUAD şalterini kapatarak kaybı durdurur.
	 */
	UFUNCTION(BlueprintCallable, Category = "Systems")
	void SetRCSQuadFailed(int32 QuadIndex, bool bFailed);

	UFUNCTION(BlueprintPure, Category = "Systems")
	bool IsRCSQuadFailed(int32 QuadIndex) const { return QuadIndex >= 0 && QuadIndex < 4 && bRCSQuadFailed[QuadIndex]; }

	/** Elektroniğin ısınma süresi (sn): vakum tüpleri için uzun, transistör için kısa. */
	UFUNCTION(BlueprintCallable, Category = "Systems")
	void SetElectronicsWarmupSeconds(float Seconds);

	/** Güneşte mi, gölgede mi? (Seviye/sekans belirler.) */
	UFUNCTION(BlueprintCallable, Category = "Systems|Thermal")
	void SetInSunlight(bool bNewInSunlight) { bInSunlight = bNewInSunlight; }

	UFUNCTION(BlueprintPure, Category = "Systems")
	const FShipSystemsState& GetState() const { return State; }
	/** Kabin havasını ilerletir (sınama da çağırır). */
	void AdvanceCabinAir(float Seconds);
	/** Tanktaki oksijen bu tüketimle kaç saat yeter. */
	float GetO2EnduranceHours() const { return O2ConsumptionKgPerSec > 0.f ? O2TankKg / O2ConsumptionKgPerSec / 3600.f : 0.f; }

	/**
	 * Bara sigortası atar (0 = A, 1 = B). Bara, pilot şalteri KAPALI'ya alıp yeniden AÇIK
	 * yapana kadar enerjisiz kalır (sigorta sıfırlama). bPermanent: jeneratör arızası, sıfırlanamaz.
	 */
	UFUNCTION(BlueprintCallable, Category = "Systems|Faults")
	void TripBus(int32 BusIndex, bool bPermanent = false);

	UFUNCTION(BlueprintPure, Category = "Systems|Faults")
	bool IsBusTripped(int32 BusIndex) const { return BusIndex == 0 ? bBusATripped : bBusBTripped; }

	/**
	 * Oksijen pompasının yatağı bozulur: motor zorlanır ve yarım dakikada To katı akım çekmeye başlar.
	 * Sigortayı bu fonksiyon attırmaz; yük anma değerini aşınca termik sigorta kendi atar. 1 = onarıldı.
	 */
	void WearPump(float To) { PumpDragTo = FMath::Max(1.f, To); }
	/** Yük, batarya ve termik sigorta: bu kadar saniye ilerlet. Sınama da bunu çağırır. */
	void AdvancePower(float Seconds);
	/** Bara B aşırı yükten attı ve henüz sıfırlanmadı. */
	bool WasOverload() const { return bBusBOverload; }

	/** Yeni deneme: atmış (kalıcı dâhil) bara sigortalarını eski hâline getirir. Şalter konumlarına dokunmaz. */
	UFUNCTION(BlueprintCallable, Category = "Systems|Power")
	void ResetBusTrips();

	UFUNCTION(BlueprintPure, Category = "Systems")
	bool IsBusAPowered() const { return State.bBusAPowered; }

	UFUNCTION(BlueprintPure, Category = "Systems")
	bool IsBusBPowered() const { return State.bBusBPowered; }

	/** 0..1: Bara A'nın yumuşatılmış parlaklığı (MPC_Cockpit.BusAGlow ile aynı değer). */
	UFUNCTION(BlueprintPure, Category = "Systems")
	float GetBusAGlow() const { return BusAGlow; }

	UFUNCTION(BlueprintPure, Category = "Systems")
	bool IsWarningActive(FName WarningId) const { return ActiveWarnings.Contains(WarningId); }

	// ---- Olaylar ----
	/** StateBroadcastHz hızında tüm değerler (göstergeler). */
	UPROPERTY(BlueprintAssignable, Category = "Systems")
	FOnShipSystemsUpdated OnSystemsUpdated;

	/** Bara A enerjisi geldi / gitti: ekranlar, göstergeler, iç aydınlatma. */
	UPROPERTY(BlueprintAssignable, Category = "Systems")
	FOnShipBoolStateChanged OnPowerStateChanged;

	/** Bara B enerjisi geldi / gitti: motor, RCS, pompa. */
	UPROPERTY(BlueprintAssignable, Category = "Systems")
	FOnShipBoolStateChanged OnEssentialBusChanged;

	/** Oksijen pompası çalışmaya başladı / durdu. */
	UPROPERTY(BlueprintAssignable, Category = "Systems")
	FOnShipBoolStateChanged OnO2PumpStateChanged;

	/** LOW_FUEL, RCS_PRESS_LOW, BATT_LOW, O2_LOW, HULL_TEMP (bkz. SpacecraftWarnings.h). */
	UPROPERTY(BlueprintAssignable, Category = "Systems")
	FOnShipWarningChanged OnWarningChanged;

protected:
	virtual void BeginPlay() override;

	// ---- Şalter kimlikleri (BaseCockpitSwitch::SwitchId ile eşleşir) ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Switches")
	FName MainBusASwitchId = TEXT("MainBusA");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Switches")
	FName MainBusBSwitchId = TEXT("MainBusB");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Switches")
	FName EngineArmSwitchId = TEXT("DescentEngineArm");

	/** Sırayla QUAD 1..4. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Switches")
	TArray<FName> RCSQuadSwitchIds = { FName(TEXT("RCSQuad1")), FName(TEXT("RCSQuad2")), FName(TEXT("RCSQuad3")), FName(TEXT("RCSQuad4")) };

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Switches")
	FName O2RecircSwitchId = TEXT("CabinO2Recirc");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Switches")
	FName RadarSwitchId = TEXT("LandingRadar");

	/** Döner kadran; normalize konumu parlaklık olarak okunur. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Switches")
	FName BacklightSwitchId = TEXT("InstrumentBacklight");

	// ---- Kokpit materyalleri ----
	/**
	 * Kokpit materyallerinin okuduğu koleksiyon (MPC_Cockpit). Skaler parametreler:
	 * BusAPower (0/1), BusAGlow (yumuşak 0..1, fosfor sönümü), Backlight (0..1),
	 * EmergencyLights (Bara A yokken 1).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Materials")
	TObjectPtr<UMaterialParameterCollection> CockpitParameterCollection;

	/** BusAGlow'un güç gelince / gidince değişim hızı (1/sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Materials", meta = (ClampMin = "0.1"))
	float GlowRiseSpeed = 1.2f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Materials", meta = (ClampMin = "0.1"))
	float GlowFallSpeed = 3.5f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Materials", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float InitialBacklight = 0.6f;

	// ---- Kütle ve yakıt ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Fuel", meta = (ClampMin = "1.0"))
	float DryMassKg = 6800.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Fuel", meta = (ClampMin = "1.0"))
	float MainFuelCapacityKg = 8200.f;

	/** Sahne başlangıcındaki ana yakıt. Dikey dilim inişin son evresinde başlar. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Fuel", meta = (ClampMin = "0.0"))
	float InitialMainFuelKg = 1400.f;

	/** Özgül itki (saniye). Tüketim = İtki / (Isp · g0). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Fuel", meta = (ClampMin = "1.0"))
	float MainEngineIspSeconds = 311.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Fuel", meta = (ClampMin = "0.1"))
	float RCSFuelCapacityKg = 280.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Fuel", meta = (ClampMin = "0.0"))
	float InitialRCSFuelKg = 180.f;

	/** RCS tam yoğunlukta ateşlerken kg/sn. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Fuel", meta = (ClampMin = "0.0"))
	float RCSMaxFlowKgPerSec = 0.55f;

	/** Arızalı ve valfi açık her RCS grubunun sızdırdığı yakıt (kg/sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Fuel", meta = (ClampMin = "0.0"))
	float RCSLeakKgPerSec = 0.4f;

	/** RCS basıncı düşükken tepki oranı çarpanı ("dönüş tepkileri ağırlaşır"). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Fuel", meta = (ClampMin = "0.1", ClampMax = "1.0"))
	float RCSLowPressureAuthority = 0.55f;

	// ---- Güç ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Power", meta = (ClampMin = "1.0"))
	float BatteryCapacityWh = 22000.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Power", meta = (ClampMin = "0.0"))
	float InitialBatteryWh = 9000.f;

	/** Bara A enerjiliyken sabit yük: aviyonik, ekranlar, aydınlatma. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Power", meta = (ClampMin = "0.0"))
	float BusABaseLoadWatts = 950.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Power", meta = (ClampMin = "0.0"))
	float RadarLoadWatts = 320.f;

	/** Bara B enerjiliyken sabit yük: valf ısıtıcıları, röleler. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Power", meta = (ClampMin = "0.0"))
	float BusBBaseLoadWatts = 150.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Power", meta = (ClampMin = "0.0"))
	float O2PumpLoadWatts = 180.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Power", meta = (ClampMin = "0.0"))
	float EngineArmLoadWatts = 260.f;

	/** Açık her RCS grubu başına. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Power", meta = (ClampMin = "0.0"))
	float RCSQuadLoadWatts = 40.f;

	/** Bara B sigortasının anma gücü. Bütün cihazlar açıkken yük 750 W'tır; pay az bırakılmıştır (tasarım değeri). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Power", meta = (ClampMin = "1.0"))
	float BusBRatingWatts = 900.f;

	/** Termik sigortanın zaman sabiti, sn. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Power", meta = (ClampMin = "1.0"))
	float BreakerSeconds = 20.f;

	// ---- Oksijen ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Oxygen", meta = (ClampMin = "0.1"))
	float O2TankCapacityKg = 22.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Oxygen", meta = (ClampMin = "0.0"))
	float InitialO2TankKg = 14.f;

	/** Pompa çalışırken tanktan çekilen kg/sn (iki kişilik mürettebat + kaçak). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Oxygen", meta = (ClampMin = "0.0"))
	float O2ConsumptionKgPerSec = 0.00004f;

	/** Kabin: 6,7 m3, 34,5 kPa saf oksijen, 294 K, iki kişi. Kişi başına günde 0,84 kg oksijen alınır, 1,0 kg karbondioksit verilir. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Oxygen", meta = (ClampMin = "1.0"))
	float CabinVolumeM3 = 6.7f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Oxygen", meta = (ClampMin = "0"))
	int32 CrewCount = 2;
	/** Fan havayı bu sürede bir kez lityum hidroksit filtresinden geçirir (dakikada yaklaşık 1 m3). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Oxygen", meta = (ClampMin = "1.0"))
	float CabinTurnoverSeconds = 400.f;

	// ---- Isı ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Thermal")
	float InitialHullTempC = 35.f;

	/** Güneşte denge sıcaklığı (°C). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Thermal")
	float SunlitEquilibriumC = 110.f;

	/** Gölgede denge sıcaklığı (°C). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Thermal")
	float ShadowEquilibriumC = -120.f;

	/** Tam gazda motorun dengeye eklediği ısı (°C). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Thermal")
	float EngineHeatC = 85.f;

	/** Enerjili elektroniğin dengeye eklediği ısı (°C). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Thermal")
	float ElectronicsHeatC = 18.f;

	/** Isıl zaman sabiti (sn). Büyük = gövde yavaş ısınır/soğur. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Thermal", meta = (ClampMin = "1.0"))
	float ThermalTimeConstant = 240.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Thermal")
	float HullTempWarningHighC = 150.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Thermal")
	float HullTempWarningLowC = -90.f;

	// ---- Uyarı eşikleri ----
	/** LOW FUEL: referans itkide bu kadar saniyelik yakıt kaldığında yanar. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Warnings", meta = (ClampMin = "1.0"))
	float LowFuelReserveSeconds = 90.f;

	/** Rezerv süresinin hesaplandığı itki oranı (hover ≈ 0.3). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Warnings", meta = (ClampMin = "0.05", ClampMax = "1.0"))
	float FuelReserveReferenceThrust = 0.3f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Warnings", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float RCSPressLowFraction = 0.15f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Warnings", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float BatteryLowFraction = 0.15f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems|Warnings", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float CabinO2LowLevel = 0.6f;

	/** OnSystemsUpdated yayın hızı (Hz). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Systems", meta = (ClampMin = "1.0", ClampMax = "60.0"))
	float StateBroadcastHz = 10.f;

private:
	UFUNCTION()
	void HandleSwitchChanged(ABaseCockpitSwitch* Switch, int32 NewPosition, float NormalizedValue);

	/** Şalter + kaynak durumundan türeyen bayrakları hesaplar ve bağımlılara iletir. */
	void RefreshDerivedState();
	void UpdateWarnings();
	void SetWarning(FName WarningId, bool bActive);
	void UpdateMaterialParameters(float DeltaTime);
	float GetReferenceFuelFlow() const;
	float FullCabinO2Kg() const;

	UPROPERTY(Transient)
	TObjectPtr<USpacecraftFlightComponent> Flight;

	UPROPERTY(Transient)
	TObjectPtr<USpacecraftTelemetryComponent> TelemetryComponent;

	FShipSystemsState State;

	// Şalter konumları
	bool bBusASwitch = false;
	bool bBusBSwitch = false;
	bool bBusATripped = false;
	bool bBusBTripped = false;
	bool bBusAPermanent = false;
	bool bBusBPermanent = false;
	bool bBusBOverload = false;
	float PumpDragTo = 1.f;
	bool bO2RecircSwitch = false;
	bool bEngineArmSwitch = false;
	bool bRadarSwitch = false;
	bool bRCSQuadOpen[4] = { false, false, false, false };
	bool bRCSQuadFailed[4] = { false, false, false, false };
	float BacklightDial = 0.6f;

	// Kaynaklar
	float MainFuelKg = 0.f;
	float RCSFuelKg = 0.f;
	float BatteryWh = 0.f;
	float O2TankKg = 0.f;
	float CabinO2Kg = 0.f;

	bool bInSunlight = true;
	bool bDerivedStateInitialized = false;
	float BusAGlow = 0.f;

	TSet<FName> ActiveWarnings;
	float BroadcastAccumulator = 0.f;
};
