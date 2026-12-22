// GuidanceComputerComponent.cpp

#include "Spacecraft/GuidanceComputerComponent.h"

#include "Cockpit/BaseCockpitSwitch.h"
#include "Core/Aether9CVars.h"
#include "GameFramework/Actor.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Spacecraft/SpacecraftWarnings.h"

namespace
{
	constexpr int32 Verb_Display = 6;
	constexpr int32 Verb_Monitor = 16;
	constexpr int32 Verb_LoadR1 = 21;
	constexpr int32 Verb_LoadR2 = 22;
	constexpr int32 Verb_LoadR3 = 23;
	constexpr int32 Verb_LoadAll = 25;
	constexpr int32 Verb_ChangeProgram = 37;
	constexpr int32 Verb_RadarIncorporation = 57;

	constexpr int32 Noun_Velocity = 60;
	constexpr int32 Noun_Propellant = 61;
	constexpr int32 Noun_Braking = 63;
	constexpr int32 Noun_Approach = 64;
	constexpr int32 Noun_AltitudeCheck = 66;
	constexpr int32 Noun_LandingZone = 67;
	constexpr int32 Noun_Touchdown = 68;
	constexpr int32 Noun_LandingParams = 69;
}

UGuidanceComputerComponent::UGuidanceComputerComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UGuidanceComputerComponent::BeginPlay()
{
	Super::BeginPlay();

	if (AActor* Owner = GetOwner())
	{
		Systems = Owner->FindComponentByClass<UShipSystemsComponent>();
		Telemetry = Owner->FindComponentByClass<USpacecraftTelemetryComponent>();
		CautionWarning = Owner->FindComponentByClass<UCautionWarningComponent>();
		Flight = Owner->FindComponentByClass<USpacecraftFlightComponent>();
		if (ASpacecraftActor* Craft = Cast<ASpacecraftActor>(Owner))
		{
			Craft->OnTouchdown.AddUniqueDynamic(this, &UGuidanceComputerComponent::HandleTouchdown);
		}
	}

	NavRng.Initialize(FMath::Rand());

	LoadParams[0] = FMath::RoundToInt(DefaultTargetSinkRate * 10.f);
	LoadParams[1] = FMath::RoundToInt(DefaultLowGateAltitudeM);
	LoadParams[2] = FMath::RoundToInt(DefaultSinkLimit * 10.f);

	Program = InitialProgram;
	bWasPowered = IsPowered();
	if (bWasPowered)
	{
		switch (Program)
		{
		case 63: RequestProgramDisplay(Verb_Display, Noun_Braking); break;
		case 64: RequestProgramDisplay(Verb_Display, Noun_Approach); break;
		case 66: RequestProgramDisplay(Verb_Display, Noun_Velocity); break;
		default: break;
		}
	}
	RebuildDisplay();
}

bool UGuidanceComputerComponent::IsPowered() const
{
	return !Systems || Systems->IsBusAPowered();
}

// ---------------------------------------------------------------------------
// Tuş takımı
// ---------------------------------------------------------------------------

void UGuidanceComputerComponent::RegisterSwitch(ABaseCockpitSwitch* Switch)
{
	if (Switch && Switch->GetSwitchId().ToString().StartsWith(KeySwitchPrefix))
	{
		Switch->OnSwitchChanged.AddUniqueDynamic(this, &UGuidanceComputerComponent::HandleSwitchChanged);
	}
}

void UGuidanceComputerComponent::HandleSwitchChanged(ABaseCockpitSwitch* Switch, int32 NewPosition, float NormalizedValue)
{
	// Yaylı buton: yalnızca basış anı (konum > 0) tuş sayılır.
	if (!Switch || NewPosition <= 0)
	{
		return;
	}

	const FString Suffix = Switch->GetSwitchId().ToString().RightChop(KeySwitchPrefix.Len()).ToUpper();

	if (Suffix.Len() == 1 && FChar::IsDigit(Suffix[0]))
	{
		PressKey(EDSKYKey::Digit, Suffix[0] - TEXT('0'));
	}
	else if (Suffix == TEXT("VERB"))   { PressKey(EDSKYKey::Verb); }
	else if (Suffix == TEXT("NOUN"))   { PressKey(EDSKYKey::Noun); }
	else if (Suffix == TEXT("ENTR"))   { PressKey(EDSKYKey::Enter); }
	else if (Suffix == TEXT("CLR"))    { PressKey(EDSKYKey::Clear); }
	else if (Suffix == TEXT("RSET"))   { PressKey(EDSKYKey::Reset); }
	else if (Suffix == TEXT("PRO"))    { PressKey(EDSKYKey::Proceed); }
	else if (Suffix == TEXT("PLUS"))   { PressKey(EDSKYKey::Plus); }
	else if (Suffix == TEXT("MINUS"))  { PressKey(EDSKYKey::Minus); }
	else if (Suffix == TEXT("KEYREL")) { PressKey(EDSKYKey::KeyRelease); }
}

void UGuidanceComputerComponent::PressKey(EDSKYKey Key, int32 Digit)
{
	if (!IsPowered())
	{
		return; // Enerjisiz bilgisayar tuşlara tepki vermez.
	}

	switch (Key)
	{
	case EDSKYKey::Verb:
	case EDSKYKey::Noun:
		// Operatör ekranı alır; program sonra ekran isterse KEY REL lambası yanar.
		bProgramOwnsDisplay = false;
		if (EntryField == EEntryField::Data)
		{
			EntryField = EEntryField::None; // yarım veri girişi iptal
			Entry.Reset();
			DataSign = 0;
		}
		CommitEntry();
		BeginField(Key == EDSKYKey::Verb ? EEntryField::Verb : EEntryField::Noun);
		break;

	case EDSKYKey::Digit:
		if (EntryField == EEntryField::None)
		{
			SetOperatorError(); // Önce VERB ya da NOUN seçilmeli.
		}
		else if (EntryField == EEntryField::Data)
		{
			if (DataSign == 0)
			{
				SetOperatorError(); // Veri girişinde önce + ya da -.
			}
			else if (Entry.Len() < 5)
			{
				Entry.AppendInt(FMath::Clamp(Digit, 0, 9));
			}
		}
		else if (Entry.Len() < 2)
		{
			Entry.AppendInt(FMath::Clamp(Digit, 0, 9));
		}
		break;

	case EDSKYKey::Plus:
	case EDSKYKey::Minus:
		if (EntryField == EEntryField::Data && DataSign == 0 && Entry.IsEmpty())
		{
			DataSign = (Key == EDSKYKey::Plus) ? 1 : -1;
		}
		else
		{
			SetOperatorError(); // İşaret yalnızca veri girişinin başında.
		}
		break;

	case EDSKYKey::Clear:
		Entry.Reset();
		if (EntryField == EEntryField::Data)
		{
			DataSign = 0;
		}
		break;

	case EDSKYKey::Enter:
		if (EntryField == EEntryField::Program)
		{
			const bool bValid = Entry.Len() == 2 && ValidPrograms.Contains(FCString::Atoi(*Entry));
			EntryField = EEntryField::None;
			const FString Typed = Entry;
			Entry.Reset();
			if (bValid)
			{
				SetProgram(FCString::Atoi(*Typed));
			}
			else
			{
				SetOperatorError();
			}
		}
		else if (EntryField == EEntryField::Data)
		{
			if (DataSign == 0 || Entry.IsEmpty())
			{
				SetOperatorError();
				break;
			}
			int32 Value = DataSign * FCString::Atoi(*Entry);
			if (LoadNoun == Noun_AltitudeCheck)
			{
				// N66: R1 bilgisayar irtifası (m) elle güncelleme, R2 radar ofset düzeltmesi (m).
				if (DataIndex == 0)
				{
					AgcAltitude = static_cast<float>(FMath::Clamp(Value, 0, 20000));
					bAgcNavValid = true;
				}
				else
				{
					RadarBiasCorrM = FMath::Clamp(Value, -5000, 5000);
				}
			}
			else
			{
				// N69 akla yatkın sınırlar: hedef alçalma -10..0 m/s, geçiş 20..2000 m, güvenli sınır -20..-1 m/s
				if (DataIndex == 0) { Value = FMath::Clamp(Value, -100, 0); }
				if (DataIndex == 1) { Value = FMath::Clamp(Value, 20, 2000); }
				if (DataIndex == 2) { Value = FMath::Clamp(Value, -200, -10); }
				LoadParams[DataIndex] = Value;
			}
			Entry.Reset();
			DataSign = 0;
			if (DataIndex < DataLastIndex)
			{
				++DataIndex; // V25: sıradaki kayıt
			}
			else
			{
				EntryField = EEntryField::None;
				Noun = LoadNoun;
				// N66 yüklemesinden sonra izleme sürer: pilot düzeltmenin etkisini görür.
				bMonitoring = (LoadNoun == Noun_AltitudeCheck);
				UpdateMonitor();
			}
		}
		else
		{
			if (!CommitEntry())
			{
				SetOperatorError();
			}
			else
			{
				ExecuteVerb();
			}
		}
		break;

	case EDSKYKey::Reset:
		bOperatorError = false;
		bRestartFlag = false;
		if (bProgramAlarm)
		{
			bProgramAlarm = false;
			OnProgramAlarmChanged.Broadcast(ActiveAlarmCode, false);
			ActiveAlarmCode = 0;
		}
		break;

	case EDSKYKey::Proceed:
		OnProceedPressed.Broadcast();
		break;

	case EDSKYKey::KeyRelease:
		if (bKeyReleasePending)
		{
			// Bekleyen program ekranını ver.
			ApplyDisplayRequest(PendingVerb, PendingNoun);
		}
		else if (bProgramOwnsDisplay)
		{
			// Ekranı programdan al, operatör girişine bırak.
			bProgramOwnsDisplay = false;
			bMonitoring = false;
			bRegistersValid = false;
			Verb = -1;
			Noun = -1;
		}
		break;
	}

	RebuildDisplay();
}

void UGuidanceComputerComponent::BeginField(EEntryField Field)
{
	EntryField = Field;
	Entry.Reset();
}

bool UGuidanceComputerComponent::CommitEntry()
{
	if (EntryField == EEntryField::None || EntryField == EEntryField::Program || EntryField == EEntryField::Data)
	{
		return true; // Yazılacak bir şey yok.
	}

	if (Entry.Len() != 2)
	{
		// Eksik giriş: alanı bırak, eski değer korunur. Boşsa hata sayılmaz.
		const bool bEmpty = Entry.IsEmpty();
		EntryField = EEntryField::None;
		Entry.Reset();
		return bEmpty;
	}

	const int32 Value = FCString::Atoi(*Entry);
	if (EntryField == EEntryField::Verb)
	{
		Verb = Value;
	}
	else
	{
		Noun = Value;
	}

	EntryField = EEntryField::None;
	Entry.Reset();
	return true;
}

bool UGuidanceComputerComponent::IsDisplayNoun(int32 InNoun)
{
	return InNoun == Noun_Velocity || InNoun == Noun_Propellant || InNoun == Noun_Braking
		|| InNoun == Noun_Approach || InNoun == Noun_AltitudeCheck || InNoun == Noun_LandingZone
		|| InNoun == Noun_Touchdown || InNoun == Noun_LandingParams;
}

void UGuidanceComputerComponent::ExecuteVerb()
{
	switch (Verb)
	{
	case Verb_ChangeProgram:
		// Program numarası NOUN hanelerine yazılır, ENTR ile onaylanır.
		bMonitoring = false;
		BeginField(EEntryField::Program);
		break;

	case Verb_Display:
	case Verb_Monitor:
		if (IsDisplayNoun(Noun))
		{
			bMonitoring = true;
			MonitorAccumulator = 1.f / FMath::Max(MonitorRefreshHz, 0.2f); // Hemen ilk okumayı yap
			UpdateMonitor();
		}
		else
		{
			bMonitoring = false;
			SetOperatorError();
		}
		break;

	case Verb_LoadR1:
	case Verb_LoadR2:
	case Verb_LoadR3:
	case Verb_LoadAll:
		if (Noun != Noun_LandingParams && Noun != Noun_AltitudeCheck)
		{
			SetOperatorError(); // Yalnızca N66 ve N69 yüklenebilir.
			break;
		}
		if (Noun == Noun_AltitudeCheck && Verb == Verb_LoadR3)
		{
			SetOperatorError(); // N66 R3 (ΔH) hesaplanır, yüklenmez.
			break;
		}
		LoadNoun = Noun;
		bMonitoring = false;
		DataIndex = (Verb == Verb_LoadAll) ? 0 : Verb - Verb_LoadR1;
		DataLastIndex = (Verb == Verb_LoadAll) ? (Noun == Noun_AltitudeCheck ? 1 : 2) : DataIndex;
		DataSign = 0;
		BeginField(EEntryField::Data);
		UpdateMonitor(); // mevcut değerler görünsün
		break;

	case Verb_RadarIncorporation:
		// V57: radar güncellemelerine izin ver / kes (değiştir). Ekran bozulmaz.
		SetRadarIncorporation(!bRadarIncorporation);
		break;

	default:
		bMonitoring = false;
		SetOperatorError();
		break;
	}
}

void UGuidanceComputerComponent::SetRadarIncorporation(bool bEnabled)
{
	bRadarIncorporation = bEnabled;
	RebuildDisplay();
}

void UGuidanceComputerComponent::SetOperatorError()
{
	bOperatorError = true;
}

// ---------------------------------------------------------------------------
// Ekran sahipliği (KEY REL)
// ---------------------------------------------------------------------------

void UGuidanceComputerComponent::RequestProgramDisplay(int32 InVerb, int32 InNoun)
{
	const bool bOperatorBusy = EntryField != EEntryField::None || (!bProgramOwnsDisplay && Verb >= 0);
	if (bOperatorBusy)
	{
		// Operatörün ekranını ezme: KEY REL lambası yanar, istek bekler.
		bKeyReleasePending = true;
		PendingVerb = InVerb;
		PendingNoun = InNoun;
		return;
	}
	ApplyDisplayRequest(InVerb, InNoun);
}

void UGuidanceComputerComponent::ApplyDisplayRequest(int32 InVerb, int32 InNoun)
{
	bKeyReleasePending = false;
	PendingVerb = PendingNoun = -1;
	EntryField = EEntryField::None;
	Entry.Reset();
	DataSign = 0;
	Verb = InVerb;
	Noun = InNoun;
	bProgramOwnsDisplay = true;
	bMonitoring = true;
	MonitorAccumulator = 0.f;
	UpdateMonitor();
}

// ---------------------------------------------------------------------------
// Program ve alarm
// ---------------------------------------------------------------------------

void UGuidanceComputerComponent::SetProgram(int32 NewProgram)
{
	NewProgram = FMath::Clamp(NewProgram, 0, 99);
	if (NewProgram != Program)
	{
		const int32 OldProgram = Program;
		Program = NewProgram;

		// P68'den yeni bir programa geçiş: iniş mandalları temizlenir.
		if (OldProgram == 68 && Program != 68)
		{
			ResetDescent();
		}

		switch (Program)
		{
		case 63: RequestProgramDisplay(Verb_Display, Noun_Braking); break;
		case 64: RequestProgramDisplay(Verb_Display, Noun_Approach); break;
		case 66: ThrottleIntegral = 0.f; RequestProgramDisplay(Verb_Display, Noun_Velocity); break;
		case 68: RequestProgramDisplay(Verb_Display, Noun_Touchdown); break;
		default: break;
		}
		OnProgramChanged.Broadcast(Program);
	}
	RebuildDisplay();
}

void UGuidanceComputerComponent::ShowProgramDisplay(int32 InVerb, int32 InNoun)
{
	if (!IsDisplayNoun(InNoun))
	{
		return;
	}
	RequestProgramDisplay(InVerb, InNoun);
	RebuildDisplay();
}

float UGuidanceComputerComponent::GetSurfaceSlopeDeg() const
{
	FVector Location, Normal;
	float DistanceM = 0.f;
	if (!Telemetry || !Telemetry->GetSurfacePoint(Location, Normal, DistanceM))
	{
		return -1.f;
	}
	const FVector Up = Flight ? -Flight->GetGravityDirection() : FVector::UpVector;
	return FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(static_cast<float>(FVector::DotProduct(Normal.GetSafeNormal(), Up)), -1.f, 1.f)));
}

void UGuidanceComputerComponent::TriggerProgramAlarm(int32 AlarmCode)
{
	bProgramAlarm = true;
	ActiveAlarmCode = AlarmCode;

	// Gerçekteki gibi: alarm kodu R1'de görünür.
	Registers[0] = AlarmCode;
	Registers[1] = 0;
	Registers[2] = 0;
	bRegistersValid = true;

	OnProgramAlarmChanged.Broadcast(AlarmCode, true);
	RebuildDisplay();
}

// ---------------------------------------------------------------------------
// İniş
// ---------------------------------------------------------------------------

void UGuidanceComputerComponent::SetCaution(FName WarningId, bool bActive)
{
	if (CautionWarning && CautionWarning->IsWarningActive(WarningId) != bActive)
	{
		CautionWarning->SetWarning(WarningId, bActive);
	}
}

void UGuidanceComputerComponent::ResetDescent()
{
	bDescentArmed = false;
	bAgcNavValid = false;
	RadarBiasCorrM = 0;
	bAltFlag = false;
	bContactProbe = false;
	bEngineStopLatched = false;
	bLanded = false;
	ThrottleIntegral = 0.f;
	SetCaution(Aether9Warnings::Contact, false);
	SetCaution(Aether9Warnings::SinkRate, false);
}

bool UGuidanceComputerComponent::HasThrottleAuthority() const
{
	return bP66AutoThrottle && Program == 66 && IsPowered() && !bEngineStopLatched && !bLanded && bDescentArmed;
}

void UGuidanceComputerComponent::NudgeTargetSinkRate(float DeltaMetersPerSecond)
{
	if (FMath::IsNearlyZero(DeltaMetersPerSecond))
	{
		return;
	}
	// Kesirli birikim: 0.1 m/s adımlarla.
	SinkNudgeAccumulator += DeltaMetersPerSecond * 10.f;
	const int32 Steps = FMath::TruncToInt(SinkNudgeAccumulator);
	if (Steps != 0)
	{
		SinkNudgeAccumulator -= Steps;
		LoadParams[0] = FMath::Clamp(LoadParams[0] + Steps, -100, 0);
	}
}

float UGuidanceComputerComponent::UpdateAutoThrottle(float DeltaTime)
{
	if (!Flight || !Telemetry)
	{
		return 0.f;
	}

	const FSpacecraftTelemetry& T = Telemetry->GetTelemetry();
	const float MaxThrust = FMath::Max(Flight->GetMaxMainThrustN(), 1.f);
	const float GravityMps2 = Flight->GetGravityAccel() * 0.01f;
	const float CosTilt = FMath::Max(FMath::Cos(FMath::DegreesToRadians(T.TiltDeg)), 0.5f);
	const float Hover = Flight->GetCurrentMass() * GravityMps2 / MaxThrust / CosTilt;

	const float Error = GetTargetSinkRate() - T.VerticalSpeed; // + = fazla hızlı alçalıyoruz
	ThrottleIntegral = FMath::Clamp(ThrottleIntegral + Error * DeltaTime, -5.f, 5.f);
	return FMath::Clamp(Hover + AutoThrottleKp * Error + AutoThrottleKi * ThrottleIntegral, 0.f, 1.f);
}

void UGuidanceComputerComponent::HandleTouchdown(float VerticalSpeed, float HorizontalSpeed)
{
	if (!bDescentArmed || bLanded)
	{
		return; // Yerde doğan aracın ilk teması iniş sayılmaz.
	}

	bLanded = true;
	if (bAutoEngineStopOnContact)
	{
		bEngineStopLatched = true;
	}
	SetCaution(Aether9Warnings::Contact, true);
	SetCaution(Aether9Warnings::SinkRate, false);

	TouchdownSummary[0] = FMath::RoundToInt(VerticalSpeed * 10.f);
	TouchdownSummary[1] = FMath::RoundToInt(HorizontalSpeed * 10.f);
	TouchdownSummary[2] = Systems ? FMath::RoundToInt(Systems->GetState().MainFuelFraction * 100.f) : 0;

	SetProgram(68);
}

void UGuidanceComputerComponent::UpdateDescent(float DeltaTime)
{
	if (!Telemetry || bLanded || !IsDescentProgram())
	{
		SetCaution(Aether9Warnings::SinkRate, false);
		if (bAltFlag)
		{
			bAltFlag = false;
			SetCaution(Aether9Warnings::RadarData, false);
		}
		return;
	}

	const FSpacecraftTelemetry& T = Telemetry->GetTelemetry();

	// Kurma: aracın gerçekten uçtuğu (ataletsel ölçüm) – radar arızasından bağımsız.
	if (!bDescentArmed && T.TrueAltitude > DescentArmAltitudeM)
	{
		bDescentArmed = true;
	}
	if (!bDescentArmed)
	{
		return;
	}

	UpdateNavigation(DeltaTime);
	const float Alt = bAgcNavValid ? AgcAltitude : TNumericLimits<float>::Max();

	// Faz geçişleri (yalnızca alçalırken)
	if (Program == 63 && Alt < HighGateAltitudeM && T.VerticalSpeed < 0.f)
	{
		SetProgram(64);
	}
	else if (Program == 64 && Alt < static_cast<float>(LoadParams[1]) && T.VerticalSpeed < 0.f)
	{
		SetProgram(66);
	}

	// Güvenli alçalma sınırı: yaklaşma ve son inişte
	// Kolay modda yaklaşma (P64) hızlıdır: sınır gevşek, son inişte (P66) N69 değeri aynen geçerli.
	float Limit = LoadParams[2] * 0.1f;
	if (Program == 64 && Aether9CVars::IsEasyMode())
	{
		Limit = FMath::Min(Limit, -14.f);
	}
	const bool bSinkActive = CautionWarning && CautionWarning->IsWarningActive(Aether9Warnings::SinkRate);
	const float Threshold = bSinkActive ? Limit + SinkWarningHysteresis : Limit;
	SetCaution(Aether9Warnings::SinkRate, (Program == 64 || Program == 66) && T.VerticalSpeed < Threshold);

	// Temas sondası: ayakların ContactProbeLengthM altına uzanır (fiziksel; radardan bağımsız).
	if (!bContactProbe && T.TrueAltitude >= 0.f && T.TrueAltitude <= ContactProbeLengthM && T.VerticalSpeed < 0.f)
	{
		bContactProbe = true;
		SetCaution(Aether9Warnings::Contact, true);
		if (bAutoEngineStopOnContact)
		{
			bEngineStopLatched = true; // motor kesildi; araç son metreyi düşer
		}
	}
}

void UGuidanceComputerComponent::UpdateNavigation(float DeltaTime)
{
	const FSpacecraftTelemetry& T = Telemetry->GetTelemetry();
	const float TrueAlt = FMath::Max(T.TrueAltitude, 0.f);

	if (!bAgcNavValid)
	{
		// Durum vektörü başlatma: yer istasyonundan yüklenen konum, kusurlu.
		const float Sign = NavRng.FRand() < 0.5f ? -1.f : 1.f;
		const float ErrorFrac = StateVectorErrorFraction * (bRestartFlag ? 2.f : 1.f) * NavRng.FRandRange(0.5f, 1.f);
		AgcAltitude = TrueAlt * (1.f + Sign * ErrorFrac);
		AgcVelBias = NavRng.FRandRange(-VelocityBiasMax, VelocityBiasMax);
		bAgcNavValid = true;
	}

	// Ataletsel yayılım: IMU düşey hızı + ivmeölçer sapması
	AgcAltitude = FMath::Max(AgcAltitude + (T.VerticalSpeed + AgcVelBias) * DeltaTime, 0.f);

	// Radar katılımı ve makullük testi
	bRadarDataAccepted = false;
	if (T.bRadarLock)
	{
		const float Radar = T.RadarAltitude + static_cast<float>(RadarBiasCorrM);
		DeltaH = Radar - AgcAltitude;
		const float Limit = FMath::Max(ReasonablenessMinM, ReasonablenessFraction * AgcAltitude);
		bRadarDataAccepted = FMath::Abs(DeltaH) <= Limit;
		if (bRadarIncorporation && bRadarDataAccepted)
		{
			AgcAltitude += FMath::Clamp(RadarIncorporationGain * DeltaTime, 0.f, 1.f) * DeltaH;
		}
	}

	const bool bNewAlt = !bRadarDataAccepted;
	if (bNewAlt != bAltFlag)
	{
		bAltFlag = bNewAlt;
		SetCaution(Aether9Warnings::RadarData, bAltFlag);
		RebuildDisplay();
	}
}

// ---------------------------------------------------------------------------
// Güncelleme
// ---------------------------------------------------------------------------

void UGuidanceComputerComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	bool bDirty = false;

	// Güç durumu değişti mi?
	const bool bPowered = IsPowered();
	if (bPowered != bWasPowered)
	{
		bWasPowered = bPowered;
		if (!bPowered)
		{
			// Enerji kesilince uçucu durum silinir; yeniden açılınca program yeniden girilmelidir.
			EntryField = EEntryField::None;
			Entry.Reset();
			DataSign = 0;
			bMonitoring = false;
			bRegistersValid = false;
			bOperatorError = false;
			bProgramOwnsDisplay = false;
			bKeyReleasePending = false;
			Verb = -1;
			Noun = -1;
			if (Program != 0)
			{
				Program = 0;
				OnProgramChanged.Broadcast(Program);
			}
			SetCaution(Aether9Warnings::SinkRate, false);
			// Durum vektörü silinir: yeniden enerjide daha kaba bir tahminle başlar.
			bAgcNavValid = false;
			bAltFlag = false;
			SetCaution(Aether9Warnings::RadarData, false);
		}
		else if (bDescentArmed)
		{
			bRestartFlag = true; // uçuşta yeniden enerji: RESTART lambası
		}
		bDirty = true;
	}

	if (bPowered)
	{
		UpdateDescent(DeltaTime);

		// COMP ACTY lambası
		if (CompActivityRemaining > 0.f)
		{
			CompActivityRemaining -= DeltaTime;
			if (CompActivityRemaining <= 0.f)
			{
				bDirty = true;
			}
		}

		// İzleme: alarm sırasında bilgisayar kilitlidir, değerler donar.
		if (bMonitoring && !bProgramAlarm)
		{
			MonitorAccumulator += DeltaTime;
			const float Interval = 1.f / FMath::Max(MonitorRefreshHz, 0.2f);
			if (MonitorAccumulator >= Interval)
			{
				MonitorAccumulator = FMath::Fmod(MonitorAccumulator, Interval);
				UpdateMonitor();
				CompActivityRemaining = CompActivityFlashTime;
				bDirty = true;
			}
		}
	}

	if (bDirty)
	{
		RebuildDisplay();
	}
}

void UGuidanceComputerComponent::UpdateMonitor()
{
	const FSpacecraftTelemetry* T = Telemetry ? &Telemetry->GetTelemetry() : nullptr;
	const FShipSystemsState* S = Systems ? &Systems->GetState() : nullptr;
	// Programlar bilgisayarın kendi irtifa tahminini gösterir (radar değil).
	const int32 AltM = bAgcNavValid ? FMath::RoundToInt(AgcAltitude) : ((T && T->bRadarLock) ? FMath::RoundToInt(T->RadarAltitude) : 0);

	bRegistersValid = true;
	switch (Noun)
	{
	case Noun_Velocity:
		if (!T) { bRegistersValid = false; break; }
		Registers[0] = FMath::RoundToInt(T->HorizontalSpeed * 10.f);
		Registers[1] = FMath::RoundToInt(T->VerticalSpeed * 10.f);
		Registers[2] = AltM;
		break;

	case Noun_Propellant:
		if (!S) { bRegistersValid = false; break; }
		Registers[0] = FMath::RoundToInt(S->MainFuelFraction * 100.f);
		Registers[1] = FMath::RoundToInt(S->RCSFuelFraction * 100.f);
		Registers[2] = FMath::RoundToInt(S->FuelSecondsRemaining);
		break;

	case Noun_Braking:
		if (!T) { bRegistersValid = false; break; }
		Registers[0] = AltM;
		Registers[1] = FMath::RoundToInt(T->VerticalSpeed * 10.f);
		Registers[2] = S ? FMath::RoundToInt(S->MainFuelFraction * 100.f) : 0;
		break;

	case Noun_Approach:
		if (!T) { bRegistersValid = false; break; }
		// Temasa süre: irtifa / alçalma hızı (alçalmıyorsa 99999).
		Registers[0] = (T->VerticalSpeed < -0.1f && AltM > 0) ? FMath::RoundToInt(static_cast<float>(AltM) / -T->VerticalSpeed) : 99999;
		Registers[1] = FMath::RoundToInt(T->VerticalSpeed * 10.f);
		Registers[2] = AltM;
		break;

	case Noun_AltitudeCheck:
		if (!T) { bRegistersValid = false; break; }
		Registers[0] = AltM;
		Registers[1] = T->bRadarLock ? FMath::RoundToInt(T->RadarAltitude) + RadarBiasCorrM : 0;
		Registers[2] = T->bRadarLock ? FMath::RoundToInt(DeltaH) : 0;
		break;

	case Noun_LandingZone:
	{
		if (!T) { bRegistersValid = false; break; }
		const float Slope = GetSurfaceSlopeDeg();
		Registers[0] = Slope >= 0.f ? FMath::RoundToInt(Slope * 10.f) : 99999;
		Registers[1] = FMath::RoundToInt(T->HorizontalSpeed * 10.f);
		Registers[2] = AltM;
		break;
	}

	case Noun_Touchdown:
		Registers[0] = TouchdownSummary[0];
		Registers[1] = TouchdownSummary[1];
		Registers[2] = TouchdownSummary[2];
		break;

	case Noun_LandingParams:
		Registers[0] = LoadParams[0];
		Registers[1] = LoadParams[1];
		Registers[2] = LoadParams[2];
		break;

	default:
		bRegistersValid = false;
		break;
	}
}

void UGuidanceComputerComponent::RebuildDisplay()
{
	FDSKYDisplay NewDisplay;
	NewDisplay.bPowered = IsPowered();

	if (NewDisplay.bPowered)
	{
		NewDisplay.Prog = FormatTwoDigits(Program);

		// Giriş sırasında haneler yazılan rakamları gösterir.
		NewDisplay.Verb = (EntryField == EEntryField::Verb) ? Entry : (Verb >= 0 ? FormatTwoDigits(Verb) : FString());
		NewDisplay.Noun = (EntryField == EEntryField::Noun || EntryField == EEntryField::Program)
			? Entry
			: (Noun >= 0 ? FormatTwoDigits(Noun) : FString());

		if (bRegistersValid)
		{
			NewDisplay.R1 = FormatRegister(Registers[0]);
			NewDisplay.R2 = FormatRegister(Registers[1]);
			NewDisplay.R3 = FormatRegister(Registers[2]);
		}

		// Veri girişi: yüklenen kayıtta yazılanlar görünür (ör. "-12").
		if (EntryField == EEntryField::Data)
		{
			const FString Typed = (DataSign == 0) ? FString() : FString(DataSign > 0 ? TEXT("+") : TEXT("-")) + Entry;
			FString* Target = DataIndex == 0 ? &NewDisplay.R1 : (DataIndex == 1 ? &NewDisplay.R2 : &NewDisplay.R3);
			*Target = Typed;
		}

		NewDisplay.bCompActivity = CompActivityRemaining > 0.f;
		NewDisplay.bOperatorError = bOperatorError;
		NewDisplay.bProgramAlarm = bProgramAlarm;
		NewDisplay.bKeyRelease = bKeyReleasePending;
		NewDisplay.bAwaitingInput = EntryField != EEntryField::None;
		NewDisplay.bAltFlag = bAltFlag && bDescentArmed && IsDescentProgram();
		NewDisplay.bRestart = bRestartFlag;
		NewDisplay.bRadarInhibited = !bRadarIncorporation;
	}

	Display = NewDisplay;
	OnDisplayChanged.Broadcast(Display);
}

FString UGuidanceComputerComponent::FormatRegister(int32 Value)
{
	const int32 Magnitude = FMath::Min(FMath::Abs(Value), 99999);
	return FString::Printf(TEXT("%s%05d"), Value < 0 ? TEXT("-") : TEXT("+"), Magnitude);
}

FString UGuidanceComputerComponent::FormatTwoDigits(int32 Value)
{
	return FString::Printf(TEXT("%02d"), FMath::Clamp(Value, 0, 99));
}
