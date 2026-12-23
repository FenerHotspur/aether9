// ShipSystemsComponent.cpp  (v2)

#include "Spacecraft/ShipSystemsComponent.h"

#include "Cockpit/BaseCockpitSwitch.h"
#include "GameFramework/Actor.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Spacecraft/SpacecraftWarnings.h"

namespace
{
	/** Standart yerçekimi (m/s²); özgül itki hesabı için. */
	constexpr float StandardGravity = 9.80665f;

	const FName Param_BusAPower(TEXT("BusAPower"));
	const FName Param_BusAGlow(TEXT("BusAGlow"));
	const FName Param_Backlight(TEXT("Backlight"));
	const FName Param_EmergencyLights(TEXT("EmergencyLights"));
}

UShipSystemsComponent::UShipSystemsComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

void UShipSystemsComponent::BeginPlay()
{
	Super::BeginPlay();

	if (AActor* Owner = GetOwner())
	{
		Flight = Owner->FindComponentByClass<USpacecraftFlightComponent>();
		TelemetryComponent = Owner->FindComponentByClass<USpacecraftTelemetryComponent>();
	}

	MainFuelKg = FMath::Clamp(InitialMainFuelKg, 0.f, MainFuelCapacityKg);
	RCSFuelKg = FMath::Clamp(InitialRCSFuelKg, 0.f, RCSFuelCapacityKg);
	BatteryWh = FMath::Clamp(InitialBatteryWh, 0.f, BatteryCapacityWh);
	O2TankKg = FMath::Clamp(InitialO2TankKg, 0.f, O2TankCapacityKg);
	BacklightDial = FMath::Clamp(InitialBacklight, 0.f, 1.f);

	State.HullTempC = InitialHullTempC;
	State.CabinO2Level = 1.f;

	RefreshDerivedState();
}

// ---------------------------------------------------------------------------
// Şalterler
// ---------------------------------------------------------------------------

void UShipSystemsComponent::RegisterSwitch(ABaseCockpitSwitch* Switch)
{
	if (!Switch)
	{
		return;
	}

	Switch->OnSwitchChanged.AddUniqueDynamic(this, &UShipSystemsComponent::HandleSwitchChanged);

	// Şalterin o anki konumunu da uygula (sahne "soğuk" ya da "sıcak" başlayabilir).
	HandleSwitchChanged(Switch, Switch->GetPosition(), Switch->GetNormalizedValue());
}

void UShipSystemsComponent::HandleSwitchChanged(ABaseCockpitSwitch* Switch, int32 NewPosition, float NormalizedValue)
{
	if (!Switch)
	{
		return;
	}

	const FName Id = Switch->GetSwitchId();
	const bool bOn = NewPosition > 0;

	const int32 QuadIndex = RCSQuadSwitchIds.IndexOfByKey(Id);

	if (Id == MainBusASwitchId)          { bBusASwitch = bOn; if (!bOn && !bBusAPermanent) { bBusATripped = false; } }
	else if (Id == MainBusBSwitchId)     { bBusBSwitch = bOn; if (!bOn && !bBusBPermanent) { bBusBTripped = bBusBOverload = false; } }
	else if (Id == EngineArmSwitchId)    { bEngineArmSwitch = bOn; }
	else if (Id == O2RecircSwitchId)     { bO2RecircSwitch = bOn; }
	else if (Id == RadarSwitchId)        { bRadarSwitch = bOn; }
	else if (Id == BacklightSwitchId)    { BacklightDial = FMath::Clamp(NormalizedValue, 0.f, 1.f); }
	else if (QuadIndex >= 0 && QuadIndex < 4) { bRCSQuadOpen[QuadIndex] = bOn; }
	else
	{
		return; // Bu bileşenin ilgilenmediği bir şalter
	}

	RefreshDerivedState();
}

void UShipSystemsComponent::SetMainBusA(bool bOn)     { bBusASwitch = bOn; if (!bOn && !bBusAPermanent) { bBusATripped = false; } RefreshDerivedState(); }
void UShipSystemsComponent::SetMainBusB(bool bOn)     { bBusBSwitch = bOn; if (!bOn && !bBusBPermanent) { bBusBTripped = bBusBOverload = false; } RefreshDerivedState(); }

void UShipSystemsComponent::TripBus(int32 BusIndex, bool bPermanent)
{
	if (BusIndex == 0) { bBusATripped = true; bBusAPermanent = bPermanent; }
	else               { bBusBTripped = true; bBusBPermanent = bPermanent; }
	UE_LOG(LogTemp, Log, TEXT("Aether9: Bara %s sigortası attı%s"), BusIndex == 0 ? TEXT("A") : TEXT("B"), bPermanent ? TEXT(" (kalıcı)") : TEXT(""));
	RefreshDerivedState();
}
void UShipSystemsComponent::ResetBusTrips()
{
	bBusATripped = bBusAPermanent = false;
	bBusBTripped = bBusBPermanent = bBusBOverload = false;
	State.PumpDrag = PumpDragTo = 1.f; State.BreakerHeat = 0.f;      // yeni araç
	State.CabinCO2 = 1.f; CabinO2Kg = FullCabinO2Kg();      // yeni deneme: temiz kabin
	RefreshDerivedState();
}
void UShipSystemsComponent::SetO2Recirc(bool bOn)     { bO2RecircSwitch = bOn;  RefreshDerivedState(); }
void UShipSystemsComponent::SetEngineArmed(bool bOn)  { bEngineArmSwitch = bOn; RefreshDerivedState(); }
void UShipSystemsComponent::SetRadarEnabled(bool bOn) { bRadarSwitch = bOn;     RefreshDerivedState(); }

void UShipSystemsComponent::SetRCSQuadOpen(int32 QuadIndex, bool bOpen)
{
	if (QuadIndex >= 0 && QuadIndex < 4)
	{
		bRCSQuadOpen[QuadIndex] = bOpen;
		RefreshDerivedState();
	}
}

void UShipSystemsComponent::SetResourceLevels(float NewMainFuelKg, float NewRCSFuelKg, float NewO2TankKg, float NewBatteryWh)
{
	if (NewMainFuelKg >= 0.f) { MainFuelKg = FMath::Min(NewMainFuelKg, MainFuelCapacityKg); }
	if (NewRCSFuelKg >= 0.f)  { RCSFuelKg = FMath::Min(NewRCSFuelKg, RCSFuelCapacityKg); }
	if (NewO2TankKg >= 0.f)   { O2TankKg = FMath::Min(NewO2TankKg, O2TankCapacityKg); }
	if (NewBatteryWh >= 0.f)  { BatteryWh = FMath::Min(NewBatteryWh, BatteryCapacityWh); }
	RefreshDerivedState();
}

void UShipSystemsComponent::SetRCSQuadFailed(int32 QuadIndex, bool bFailed)
{
	if (QuadIndex >= 0 && QuadIndex < 4)
	{
		bRCSQuadFailed[QuadIndex] = bFailed;
		RefreshDerivedState();
	}
}

void UShipSystemsComponent::SetElectronicsWarmupSeconds(float Seconds)
{
	GlowRiseSpeed = 1.f / FMath::Max(Seconds, 0.05f);
}

void UShipSystemsComponent::SetBacklight(float Level01)
{
	BacklightDial = FMath::Clamp(Level01, 0.f, 1.f);
	RefreshDerivedState();
}

// ---------------------------------------------------------------------------
// Türetilmiş durum
// ---------------------------------------------------------------------------

void UShipSystemsComponent::RefreshDerivedState()
{
	const bool bBatteryOk = BatteryWh > 0.f;
	const bool bNewBusA = bBusASwitch && bBatteryOk && !bBusATripped;
	const bool bNewBusB = bBusBSwitch && bBatteryOk && !bBusBTripped;
	const bool bNewPump = bNewBusB && bO2RecircSwitch && O2TankKg > 0.f;

	const bool bBusAChanged = !bDerivedStateInitialized || bNewBusA != State.bBusAPowered;
	const bool bBusBChanged = !bDerivedStateInitialized || bNewBusB != State.bBusBPowered;
	const bool bPumpChanged = !bDerivedStateInitialized || bNewPump != State.bO2PumpRunning;

	State.bBusAPowered = bNewBusA;
	State.bBusBPowered = bNewBusB;
	State.bO2PumpRunning = bNewPump;
	State.BacklightLevel = bNewBusA ? BacklightDial : 0.f;
	bDerivedStateInitialized = true;

	// RCS: açık grup sayısı ve basınç tepki oranını belirler.
	int32 QuadsOpen = 0;
	int32 QuadsWorking = 0; // açık VE sağlam
	int32 QuadsFailed = 0;
	for (int32 Quad = 0; Quad < 4; ++Quad)
	{
		QuadsOpen += bRCSQuadOpen[Quad] ? 1 : 0;
		QuadsFailed += bRCSQuadFailed[Quad] ? 1 : 0;
		QuadsWorking += (bRCSQuadOpen[Quad] && !bRCSQuadFailed[Quad]) ? 1 : 0;
	}
	const bool bPressureLow = RCSFuelKg <= RCSFuelCapacityKg * RCSPressLowFraction;
	const bool bRCSAvailable = bNewBusB && QuadsWorking > 0 && RCSFuelKg > 0.f;

	State.RCSQuadsOpen = QuadsOpen;
	State.RCSQuadsFailed = QuadsFailed;
	State.RCSAuthority = bRCSAvailable
		? (static_cast<float>(QuadsWorking) / 4.f) * (bPressureLow ? RCSLowPressureAuthority : 1.f)
		: 0.f;

	// Bağımlı sistemler
	if (Flight)
	{
		Flight->SetMainEngineAvailable(bNewBusB && bEngineArmSwitch && MainFuelKg > 0.f);
		Flight->SetRCSAvailable(bRCSAvailable);
		Flight->SetRCSAuthority(State.RCSAuthority);
	}
	if (TelemetryComponent)
	{
		TelemetryComponent->SetRadarPowered(bNewBusA && bRadarSwitch);
	}

	if (bBusAChanged) { OnPowerStateChanged.Broadcast(bNewBusA); }
	if (bBusBChanged) { OnEssentialBusChanged.Broadcast(bNewBusB); }
	if (bPumpChanged) { OnO2PumpStateChanged.Broadcast(bNewPump); }
}

float UShipSystemsComponent::GetReferenceFuelFlow() const
{
	if (!Flight)
	{
		return 0.f;
	}
	// kg/s = İtki (N) / (Isp (s) · g0 (m/s²))
	return FuelReserveReferenceThrust * Flight->GetMaxMainThrustN() / (MainEngineIspSeconds * StandardGravity);
}

// ---------------------------------------------------------------------------
// Gerçek zamanlı hesap
// ---------------------------------------------------------------------------

void UShipSystemsComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	const float Throttle = Flight ? Flight->GetActualThrottle() : 0.f;
	const float RCSActivity = Flight ? Flight->GetRCSActivity() : 0.f;

	// ---- Yakıt ----
	if (Flight && Throttle > 0.f && MainFuelKg > 0.f)
	{
		const float MassFlow = Throttle * Flight->GetMaxMainThrustN() / (MainEngineIspSeconds * StandardGravity);
		MainFuelKg = FMath::Max(MainFuelKg - MassFlow * DeltaTime, 0.f);
	}
	if (RCSActivity > 0.f && RCSFuelKg > 0.f)
	{
		// Çalışan grup sayısı azaldıkça akış da azalır.
		RCSFuelKg = FMath::Max(RCSFuelKg - RCSActivity * State.RCSAuthority * RCSMaxFlowKgPerSec * DeltaTime, 0.f);
	}

	// Arızalı ve valfi açık gruplar yakıt sızdırır; şalter kapatılınca sızıntı durur.
	if (RCSFuelKg > 0.f)
	{
		int32 Leaking = 0;
		for (int32 Quad = 0; Quad < 4; ++Quad)
		{
			Leaking += (bRCSQuadFailed[Quad] && bRCSQuadOpen[Quad]) ? 1 : 0;
		}
		if (Leaking > 0)
		{
			RCSFuelKg = FMath::Max(RCSFuelKg - RCSLeakKgPerSec * static_cast<float>(Leaking) * DeltaTime, 0.f);
		}
	}

	// ---- Güç ----
	AdvancePower(DeltaTime);

	// ---- Oksijen ----
	if (State.bO2PumpRunning)
	{
		O2TankKg = FMath::Max(O2TankKg - O2ConsumptionKgPerSec * DeltaTime, 0.f);
	}
	AdvanceCabinAir(DeltaTime);

	// ---- Gövde ısısı: denge sıcaklığına üstel yaklaşım ----
	float EquilibriumC = bInSunlight ? SunlitEquilibriumC : ShadowEquilibriumC;
	EquilibriumC += EngineHeatC * Throttle;
	if (State.bBusAPowered)
	{
		EquilibriumC += ElectronicsHeatC;
	}
	const float ThermalAlpha = 1.f - FMath::Exp(-DeltaTime / FMath::Max(ThermalTimeConstant, 1.f));
	State.HullTempC = FMath::Lerp(State.HullTempC, EquilibriumC, ThermalAlpha);

	// ---- Tükenen kaynaklar zinciri düşürebilir (batarya bitti -> baralar düşer) ----
	RefreshDerivedState();

	// ---- Durum anlık görüntüsü ----
	const float ReferenceFlow = GetReferenceFuelFlow();

	State.MainFuelKg = MainFuelKg;
	State.MainFuelFraction = MainFuelKg / FMath::Max(MainFuelCapacityKg, 1.f);
	State.FuelSecondsRemaining = (ReferenceFlow > KINDA_SMALL_NUMBER) ? MainFuelKg / ReferenceFlow : 0.f;
	State.RCSFuelFraction = RCSFuelKg / FMath::Max(RCSFuelCapacityKg, 0.1f);
	State.RCSFuelKg = RCSFuelKg;
	State.BatteryFraction = BatteryWh / FMath::Max(BatteryCapacityWh, 1.f);
	State.O2TankFraction = O2TankKg / FMath::Max(O2TankCapacityKg, 0.1f);
	State.TotalMassKg = DryMassKg + MainFuelKg + RCSFuelKg;

	// Yakıt yandıkça araç hafifler; uçuş modeli aynı itkiyle daha çok ivme üretir.
	if (Flight)
	{
		Flight->SetCurrentMass(State.TotalMassKg);
		Flight->SetPropellantMass(MainFuelKg);
	}

	UpdateWarnings();
	UpdateMaterialParameters(DeltaTime);

	BroadcastAccumulator += DeltaTime;
	const float Interval = 1.f / FMath::Max(StateBroadcastHz, 1.f);
	if (BroadcastAccumulator >= Interval)
	{
		BroadcastAccumulator = FMath::Fmod(BroadcastAccumulator, Interval);
		OnSystemsUpdated.Broadcast(State);
	}
}

void UShipSystemsComponent::AdvancePower(float Seconds)
{
	State.PumpDrag = FMath::FInterpConstantTo(State.PumpDrag, PumpDragTo, Seconds, 0.08f);
	State.PumpWatts = State.bO2PumpRunning ? O2PumpLoadWatts * State.PumpDrag : 0.f;
	const float LoadA = State.bBusAPowered ? BusABaseLoadWatts + (bRadarSwitch ? RadarLoadWatts : 0.f) : 0.f;
	State.BusBWatts = State.bBusBPowered ? BusBBaseLoadWatts + State.PumpWatts + (bEngineArmSwitch ? EngineArmLoadWatts : 0.f) + RCSQuadLoadWatts * static_cast<float>(State.RCSQuadsOpen) : 0.f;
	State.PowerDrawWatts = LoadA + State.BusBWatts;
	BatteryWh = FMath::Max(BatteryWh - State.PowerDrawWatts * Seconds / 3600.f, 0.f);

	// Termik sigorta: ısı akımın karesine gider, zaman sabitiyle yaklaşır. Kısa tepe attırmaz, süren aşırı yük attırır.
	State.BreakerHeat = FMath::Lerp(FMath::Square(State.BusBWatts / FMath::Max(BusBRatingWatts, 1.f)), State.BreakerHeat, FMath::Exp(-Seconds / FMath::Max(BreakerSeconds, 1.f)));
	if (State.BreakerHeat >= 1.f && State.bBusBPowered && !bBusBTripped)
	{
		UE_LOG(LogTemp, Display, TEXT("[A9] Bara B aşırı yükten attı: %.0f W (anma %.0f), pompa %.0f W"), State.BusBWatts, BusBRatingWatts, State.PumpWatts);
		bBusBOverload = true;
		TripBus(1, false);
	}
}

float UShipSystemsComponent::FullCabinO2Kg() const { return 34500.f * CabinVolumeM3 / (8.314f * 294.f) * 0.0320f; }

void UShipSystemsComponent::AdvanceCabinAir(float Seconds)
{
	// İdeal gaz: karbondioksit gerçekten önce tehlikeli olur (fan durunca saatte yaklaşık 5 mmHg); oksijen yaklaşık 43 saat yeter.
	const float Full = FullCabinO2Kg();
	if (CabinO2Kg <= 0.f && State.CabinO2Level >= 1.f) { CabinO2Kg = Full; }
	const float MolPerSec = CrewCount * 1.0f / 86400.f / 0.04401f;
	const float Rise = MolPerSec * 8.314f * 294.f / CabinVolumeM3 / 133.322f;      // mmHg/s
	if (State.bO2PumpRunning)
	{
		const float Rest = Rise * CabinTurnoverSeconds;
		State.CabinCO2 = Rest + (State.CabinCO2 - Rest) * FMath::Exp(-Seconds / CabinTurnoverSeconds);
		CabinO2Kg += (Full - CabinO2Kg) * (1.f - FMath::Exp(-Seconds / 60.f));
	}
	else
	{
		State.CabinCO2 += Rise * Seconds;
		CabinO2Kg = FMath::Max(0.f, CabinO2Kg - CrewCount * 0.84f / 86400.f * Seconds);
	}
	const float Co2 = State.CabinCO2 <= 7.6f ? 1.f : (State.CabinCO2 <= 15.f ? FMath::GetMappedRangeValueClamped(FVector2f(7.6f, 15.f), FVector2f(1.f, 0.6f), State.CabinCO2) : FMath::GetMappedRangeValueClamped(FVector2f(15.f, 60.f), FVector2f(0.6f, 0.f), State.CabinCO2));
	const float O2 = FMath::Clamp(CabinO2Kg / Full / 0.6f, 0.f, 1.f);              // 34,5 kPa saf oksijenin %60'ı deniz düzeyindeki oksijen basıncıdır
	State.CabinO2Level = FMath::Min(Co2, O2);
}

void UShipSystemsComponent::UpdateMaterialParameters(float DeltaTime)
{
	// Fosfor/akkor hissi: güç gelince yavaş ısınır, gidince hızlı ama anında değil söner.
	const float GlowTarget = State.bBusAPowered ? 1.f : 0.f;
	const float Speed = (GlowTarget > BusAGlow) ? GlowRiseSpeed : GlowFallSpeed;
	BusAGlow = FMath::FInterpConstantTo(BusAGlow, GlowTarget, DeltaTime, Speed);

	if (!CockpitParameterCollection)
	{
		return;
	}

	UKismetMaterialLibrary::SetScalarParameterValue(this, CockpitParameterCollection, Param_BusAPower, State.bBusAPowered ? 1.f : 0.f);
	UKismetMaterialLibrary::SetScalarParameterValue(this, CockpitParameterCollection, Param_BusAGlow, BusAGlow);
	UKismetMaterialLibrary::SetScalarParameterValue(this, CockpitParameterCollection, Param_Backlight, State.BacklightLevel * BusAGlow);
	UKismetMaterialLibrary::SetScalarParameterValue(this, CockpitParameterCollection, Param_EmergencyLights, State.bBusAPowered ? 0.f : 1.f);
}

// ---------------------------------------------------------------------------
// Uyarılar
// ---------------------------------------------------------------------------

void UShipSystemsComponent::UpdateWarnings()
{
	SetWarning(Aether9Warnings::LowFuel, State.FuelSecondsRemaining <= LowFuelReserveSeconds);
	SetWarning(Aether9Warnings::RCSPressLow, State.RCSFuelFraction <= RCSPressLowFraction);
	SetWarning(Aether9Warnings::BatteryLow, State.BatteryFraction <= BatteryLowFraction);
	SetWarning(Aether9Warnings::O2Low, State.CabinO2Level <= CabinO2LowLevel);
	SetWarning(Aether9Warnings::HullTemp, State.HullTempC >= HullTempWarningHighC || State.HullTempC <= HullTempWarningLowC);
	SetWarning(Aether9Warnings::BusAFail, bBusATripped);
	SetWarning(Aether9Warnings::BusBFail, bBusBTripped);
	SetWarning(Aether9Warnings::EngineThrust, Flight && Flight->GetThrustScale() < 0.99f && State.bBusBPowered);
}

void UShipSystemsComponent::SetWarning(FName WarningId, bool bActive)
{
	const bool bWasActive = ActiveWarnings.Contains(WarningId);
	if (bActive == bWasActive)
	{
		return;
	}

	if (bActive)
	{
		ActiveWarnings.Add(WarningId);
	}
	else
	{
		ActiveWarnings.Remove(WarningId);
	}

	OnWarningChanged.Broadcast(WarningId, bActive);
}
