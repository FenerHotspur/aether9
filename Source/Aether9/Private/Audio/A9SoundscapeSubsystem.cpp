// A9SoundscapeSubsystem.cpp

#include "Audio/A9SoundscapeSubsystem.h"

#include "Audio/A9AcousticsSubsystem.h"
#include "AudioMixerBlueprintLibrary.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Environment/A9CabinSubsystem.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "Player/A9HelmetSubsystem.h"
#include "Player/AstronautPawn.h"
#include "Radio/A9RadioSubsystem.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "SubmixEffects/AudioMixerSubmixEffectDynamicsProcessor.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Sound, Log, All);

namespace
{
	const TCHAR* Section = TEXT("Aether9.Sound");
	enum EMachine { Fan, Oxygen, Coolant, Inverter, Gyro, Computer, Feed };
	/** Yer: kokpit çerçevesi, cm (X ileri, Y sağ, Z yukarı); pilotun gözü yaklaşık 72, -40, 522. Güç yükselme ve sönme süresi sn. */
	struct FMachine { const TCHAR* Wave; const TCHAR* Name; FVector At; float Volume, Up, Down; };
	const FMachine Table[] = {
		{ TEXT("SW_SS_Vantilator"), TEXT("vantilatör"), FVector(20, 15, 566), 0.30f, 3.5f, 6.0f },
		{ TEXT("SW_SS_O2Pompa"), TEXT("oksijen pompası"), FVector(-85, -48, 448), 0.34f, 1.2f, 1.0f },
		{ TEXT("SW_SS_Sogutma"), TEXT("soğutma pompası"), FVector(-88, 55, 430), 0.24f, 4.0f, 5.0f },
		{ TEXT("SW_SS_Evirici"), TEXT("evirici"), FVector(112, 74, 446), 0.10f, 0.3f, 0.15f },
		{ TEXT("SW_SS_Jiro"), TEXT("jiroskop"), FVector(126, 0, 462), 0.09f, 14.0f, 26.0f },
		{ TEXT("SW_SS_Bilgisayar"), TEXT("bilgisayar"), FVector(118, -12, 486), 0.07f, 0.4f, 0.1f },
		{ TEXT("SW_SS_Besleme"), TEXT("yakıt beslemesi"), FVector(-20, 0, 385), 0.30f, 0.25f, 0.35f } };
	const FVector Breakers(104, 86, 508), Contactor(-70, 70, 470);

	FAutoConsoleCommandWithWorldAndArgs CmdSound(TEXT("a9.Ses"), TEXT("Kokpit sesleri: durum | ariza baraA|baraB|pompa 0|1 | cikis 0|1 | gece 0|1 | alarm 0..10"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9SoundscapeSubsystem* S = World ? World->GetSubsystem<UA9SoundscapeSubsystem>() : nullptr;
			if (!S) { return; }
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			const int32 V = Args.Num() ? FCString::Atoi(*Args.Last()) : 0;
			if (A == TEXT("ariza") && Args.Num() > 2)
			{
				const APlayerController* PC = World->GetFirstPlayerController();
				const AAstronautPawn* P = PC ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr;
				for (AActor* X = P ? P->GetAttachParentActor() : nullptr; X; X = X->GetAttachParentActor())
				{
					if (UShipSystemsComponent* C = X->FindComponentByClass<UShipSystemsComponent>())
					{
						if (Args[1] == TEXT("baraA")) { C->SetMainBusA(V != 0); }
						else if (Args[1] == TEXT("baraB")) { C->SetMainBusB(V != 0); }
						break;
					}
				}
			}
			else if (A == TEXT("cikis")) { A9Sound::Get().Output = FMath::Clamp(V, 0, 1); S->Apply(); }
			else if (A == TEXT("gece")) { A9Sound::Get().Night = FMath::Clamp(V, 0, 1); S->Apply(); }
			else if (A == TEXT("alarm")) { A9Sound::Get().Alarm = FMath::Clamp(V, 0, 10); }
			UE_LOG(LogA9Sound, Display, TEXT("[A9] SES %s"), *S->State());
		}));
}

// ---------------------------------------------------------------------------
// Ayarlar
// ---------------------------------------------------------------------------

A9Sound::FSettings& A9Sound::Get()
{
	static FSettings S;
	static bool bRead = false;
	if (!bRead)
	{
		bRead = true;
		if (GConfig && !FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit")))
		{
			GConfig->GetInt(Section, TEXT("Output"), S.Output, GGameUserSettingsIni);
			GConfig->GetInt(Section, TEXT("Alarm"), S.Alarm, GGameUserSettingsIni);
			GConfig->GetInt(Section, TEXT("Night"), S.Night, GGameUserSettingsIni);
		}
		S.Output = FMath::Clamp(S.Output, 0, 1); S.Alarm = FMath::Clamp(S.Alarm, 0, 10); S.Night = FMath::Clamp(S.Night, 0, 1);
	}
	return S;
}

void A9Sound::Save()
{
	if (!GConfig || FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { return; }
	const FSettings& S = Get();
	GConfig->SetInt(Section, TEXT("Output"), S.Output, GGameUserSettingsIni);
	GConfig->SetInt(Section, TEXT("Alarm"), S.Alarm, GGameUserSettingsIni);
	GConfig->SetInt(Section, TEXT("Night"), S.Night, GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
}

float A9Sound::Alarm() { return Get().Alarm / 8.f; }

FString A9Sound::Label(int32 Row)
{
	const FSettings& S = Get();
	switch (Row)
	{
	case 0: return S.Output ? TEXT("Speakers") : TEXT("Headphones");
	case 1: return S.Alarm ? FString::Printf(TEXT("%d"), S.Alarm) : FString(TEXT("Off"));
	default: return S.Night ? TEXT("Evening") : TEXT("Full");
	}
}

void A9Sound::Step(int32 Row, int32 Dir)
{
	FSettings& S = Get();
	if (Row == 0) { S.Output = 1 - S.Output; }
	else if (Row == 1) { S.Alarm = FMath::Clamp(S.Alarm + (Dir < 0 ? -1 : 1), 0, 10); }
	else { S.Night = 1 - S.Night; }
	Save();
}

float A9Sound::HeadShadow(const FVector& Look, const FVector& ToSound)
{
	const float D = static_cast<float>(FVector::DotProduct(Look.GetSafeNormal(), ToSound.GetSafeNormal()));   // 1 önde, -1 arkada
	return 4200.f * FMath::Pow(4.3f, FMath::Clamp((D + 1.f) * 0.75f, 0.f, 1.f));   // 4,2 kHz .. 18 kHz
}

// ---------------------------------------------------------------------------

bool UA9SoundscapeSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9SoundscapeSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9SoundscapeSubsystem, STATGROUP_Tickables); }

void UA9SoundscapeSubsystem::Deinitialize()
{
	if (Night && bNight) { UAudioMixerBlueprintLibrary::RemoveMasterSubmixEffect(this, Night); bNight = false; }
	Super::Deinitialize();
}

float UA9SoundscapeSubsystem::Bed(const UObject* Context)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	const UA9SoundscapeSubsystem* S = W ? W->GetSubsystem<UA9SoundscapeSubsystem>() : nullptr;
	return S && S->Holder ? 0.35f : 1.f;
}

bool UA9SoundscapeSubsystem::Build()
{
	auto Load = [](const TCHAR* N) { return LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/_Project/Audio/A9/Makine/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); };
	USoundWave* W[Machines] = {};
	for (int32 i = 0; i < Machines; ++i) { W[i] = Load(Table[i].Wave); if (!W[i]) { bFailed = true; UE_LOG(LogA9Sound, Error, TEXT("[A9] EKSIK SES: %s"), Table[i].Wave); return false; } W[i]->bLooping = true; }
	static const TCHAR* const One[] = { TEXT("SW_SS_Role_1"), TEXT("SW_SS_Role_2"), TEXT("SW_SS_Role_3"), TEXT("SW_SS_Kesici"), TEXT("SW_SS_GucGitti") };
	for (int32 i = 0; i < 5; ++i) { Shots[i] = Load(One[i]); }
	Field = NewObject<USoundAttenuation>(this);
	FSoundAttenuationSettings& F = Field->Attenuation;
	F.bAttenuate = true;
	F.bSpatialize = true;
	F.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound;
	F.dBAttenuationAtMax = -26.f;
	F.AttenuationShape = EAttenuationShape::Sphere;
	F.AttenuationShapeExtents = FVector(55.0, 0.0, 0.0);
	F.FalloffDistance = 420.f;
	F.StereoSpread = 0.f;
	A9Acoustics::Send(F);
	FActorSpawnParameters SP;
	SP.ObjectFlags |= RF_Transient;
	Holder = GetWorld()->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, SP);
	if (!Holder) { bFailed = true; return false; }
	USceneComponent* Base = NewObject<USceneComponent>(Holder, TEXT("Kok"));
	Holder->SetRootComponent(Base);
	Base->SetMobility(EComponentMobility::Movable);
	Base->RegisterComponent();
	for (int32 i = 0; i < Machines; ++i)
	{
		UAudioComponent* C = NewObject<UAudioComponent>(Holder);
		C->bAutoActivate = false;
		C->bAutoDestroy = false;
		C->bAllowSpatialization = true;
		C->AttenuationSettings = Field;
		C->SetupAttachment(Base);
		C->SetRelativeLocation(Table[i].At);
		C->RegisterComponent();
		C->SetSound(W[i]);
		C->SetVolumeMultiplier(0.001f);
		C->SetLowPassFilterEnabled(true);
		C->SetLowPassFilterFrequency(18000.f);
		Loops[i] = C;
	}
	Apply();
	UE_LOG(LogA9Sound, Display, TEXT("[A9] Kokpit makineleri kuruldu: %d ses kaynağı"), Machines);
	return true;
}

void UA9SoundscapeSubsystem::Apply()
{
	const A9Sound::FSettings& S = A9Sound::Get();
	if (Field)
	{
		const ESoundSpatializationAlgorithm A = S.Output == 0 ? ESoundSpatializationAlgorithm::SPATIALIZATION_HRTF : ESoundSpatializationAlgorithm::SPATIALIZATION_Default;
		if (Field->Attenuation.SpatializationAlgorithm != A)
		{
			Field->Attenuation.SpatializationAlgorithm = A;
			for (UAudioComponent* C : Loops) { if (C && C->IsPlaying()) { C->Stop(); C->Play(); } }   // çalan ses yöntemini değiştirmez
		}
	}
	if (S.Night && !Night)
	{
		// Akşam: yüksek sesler bastırılır, kısık sesler biraz açılır.
		USubmixEffectDynamicsProcessorPreset* P = NewObject<USubmixEffectDynamicsProcessorPreset>(this);
		FSubmixEffectDynamicsProcessorSettings D;
		D.DynamicsProcessorType = ESubmixEffectDynamicsProcessorType::Compressor;
		D.ThresholdDb = -28.f; D.Ratio = 3.5f; D.KneeBandwidthDb = 10.f; D.AttackTimeMsec = 12.f; D.ReleaseTimeMsec = 260.f; D.LookAheadMsec = 3.f; D.OutputGainDb = 6.f;
		P->SetSettings(D);
		Night = P;
	}
	if (Night && (S.Night != 0) != bNight)
	{
		bNight = S.Night != 0;
		if (bNight) { UAudioMixerBlueprintLibrary::AddMasterSubmixEffect(this, Night); } else { UAudioMixerBlueprintLibrary::RemoveMasterSubmixEffect(this, Night); }
	}
}

void UA9SoundscapeSubsystem::Shot(int32 I, const FVector& At, float Volume, float Pitch)
{
	if (Shots[I] && Holder) { UGameplayStatics::SpawnSoundAttached(Shots[I], Holder->GetRootComponent(), NAME_None, At, EAttachLocation::KeepRelativeOffset, true, Volume * UA9RadioSubsystem::Ambient(this), Pitch, 0.f, Field); }
}

void UA9SoundscapeSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World && World->HasBegunPlay() ? World->GetFirstPlayerController() : nullptr;
	const UA9CabinSubsystem* Cabin = World ? World->GetSubsystem<UA9CabinSubsystem>() : nullptr;
	if (bFailed || !PC || !PC->PlayerCameraManager || !Cabin || !Cabin->IsBuilt()) { return; }
	if (!Holder && !Build()) { return; }
	const float Dt = FMath::Min(DeltaTime, 0.1f);
	Clock += Dt;
	if ((bNight ? 1 : 0) != A9Sound::Get().Night || (Field && (Field->Attenuation.SpatializationAlgorithm == ESoundSpatializationAlgorithm::SPATIALIZATION_HRTF) != (A9Sound::Get().Output == 0))) { Apply(); }
	const FTransform Frame = Cabin->GetFrame();
	Holder->SetActorTransform(Frame);
	Retry -= Dt;
	if (!Ship.IsValid() && Retry <= 0.f)
	{
		Retry = 1.f;
		const APawn* P = PC->GetPawn();
		for (const AActor* X = P ? P->GetAttachParentActor() : nullptr; X && !Ship.IsValid(); X = X->GetAttachParentActor()) { Ship = X->FindComponentByClass<UShipSystemsComponent>(); }
	}
	const UShipSystemsComponent* Sys = Ship.Get();
	const USpacecraftFlightComponent* Flight = Sys && Sys->GetOwner() ? Sys->GetOwner()->FindComponentByClass<USpacecraftFlightComponent>() : nullptr;
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	const FVector Cam = PC->PlayerCameraManager->GetCameraLocation(), Look = PC->PlayerCameraManager->GetCameraRotation().Vector();
	const FVector Local = Frame.InverseTransformPosition(Cam);
	const bool bHear = Sys && !(Menu && Menu->IsMenuOpen()) && FBox(FVector(-120, -130, 380), FVector(150, 130, 600)).IsInside(Local);
	const bool bHelmet = UA9HelmetSubsystem::IsHelmetOn();

	// ---- gerçek durum -> her makinenin isteği (0..1) ve devri
	const FShipSystemsState S = Sys ? Sys->GetState() : FShipSystemsState();
	const float Throttle = Flight ? Flight->GetActualThrottle() : 0.f, Rcs = Flight ? Flight->GetRCSActivity() : 0.f;
	const float Volts = FMath::GetMappedRangeValueClamped(FVector2f(0.f, 0.15f), FVector2f(0.55f, 1.f), S.BatteryFraction);   // boşalan aküde motorlar yavaşlar
	const float Hot = FMath::GetMappedRangeValueClamped(FVector2f(40.f, 95.f), FVector2f(0.f, 1.f), S.HullTempC);
	const float Air = FMath::GetMappedRangeValueClamped(FVector2f(0.35f, 0.85f), FVector2f(1.f, 0.f), S.CabinO2Level);      // havasızlıkta pompa zorlanır
	const float Dry = S.MainFuelFraction < 0.06f ? 1.f - S.MainFuelFraction / 0.06f : 0.f;
	Unsteady = FMath::FInterpTo(Unsteady, 1.f + 0.22f * FMath::Sin(Clock * 5.1f) * FMath::Sin(Clock * 1.7f) + 0.10f * FMath::Sin(Clock * 13.3f), Dt, 9.f);
	float Want[Machines], Rate[Machines];
	Want[Fan] = S.bBusBPowered ? 1.f : 0.f;               Rate[Fan] = Volts;
	Want[Oxygen] = S.bO2PumpRunning ? 1.f : 0.f;          Rate[Oxygen] = Volts * (1.f + 0.18f * Air) * FMath::Lerp(1.f, Unsteady, Air) * FMath::Lerp(1.f, 0.72f * Unsteady, FMath::Clamp((S.PumpDrag - 1.f) * 0.5f, 0.f, 1.f));   // bozuk yatak: devir düşer ve dalgalanır
	Want[Coolant] = S.bBusBPowered ? 0.8f + 0.5f * Hot : 0.f; Rate[Coolant] = Volts * (1.f + 0.22f * Hot);
	Want[Inverter] = S.bBusAPowered || S.bBusBPowered ? 0.6f + FMath::Clamp(S.PowerDrawWatts / 2500.f, 0.f, 0.8f) : 0.f; Rate[Inverter] = 1.f;
	Want[Gyro] = S.bBusAPowered ? 1.f : 0.f;              Rate[Gyro] = 1.f;
	Want[Computer] = S.bBusAPowered ? 1.f : 0.f;          Rate[Computer] = 1.f;
	Want[Feed] = FMath::Clamp(Throttle > 0.01f ? 0.45f + 0.55f * Throttle : Rcs * 0.35f, 0.f, 1.f) * FMath::Lerp(1.f, FMath::Clamp(Unsteady * 1.4f - 0.4f, 0.1f, 1.3f), Dry); Rate[Feed] = 0.92f + 0.16f * Throttle;
	const float Gain = UA9RadioSubsystem::Ambient(this) * (bHelmet ? 0.55f : 1.f);
	for (int32 i = 0; i < Machines; ++i)
	{
		// Motorlar hemen durmaz: devir ve ses birlikte yükselir ve söner.
		const float Step = Dt / FMath::Max(0.05f, Want[i] > Level[i] ? Table[i].Up : Table[i].Down);
		Level[i] = i == Feed || i == Coolant ? FMath::FInterpTo(Level[i], Want[i], Dt, i == Feed ? 9.f : 1.2f) : FMath::FInterpConstantTo(Level[i], Want[i], 1.f, Step);
		UAudioComponent* C = Loops[i];
		const float V = bHear ? Level[i] * Table[i].Volume * Gain : 0.f;
		if (V > 0.002f && !C->IsPlaying()) { C->Play(FMath::FRand() * 6.f); }
		else if (V <= 0.002f && C->IsPlaying() && !bHear) { C->Stop(); }
		if (!C->IsPlaying()) { continue; }
		C->SetVolumeMultiplier(FMath::Max(V, 0.0001f));
		const bool bMotor = i != Inverter && i != Computer;
		Spin[i] = FMath::Clamp((bMotor ? FMath::Lerp(0.35f, 1.f, FMath::Min(Level[i], 1.f)) : 1.f) * Rate[i], 0.3f, 1.6f);
		C->SetPitchMultiplier(Spin[i]);
		const float Shade = A9Sound::HeadShadow(Look, Frame.TransformPosition(Table[i].At) - Cam);
		C->SetLowPassFilterFrequency(bHelmet ? FMath::Min(Shade, 1500.f) : Shade);
	}

	// ---- röleler: güç geldi, gitti, zayıfladı
	if (!Sys) { return; }
	if (!bFirst && bHear)
	{
		if (S.bBusAPowered != bWasA || S.bBusBPowered != bWasB)
		{
			Shot(3, Contactor, 0.55f, S.bBusAPowered != bWasA ? 1.06f : 0.94f);
			++Relays;
			const bool bLost = (bWasA && !S.bBusAPowered) || (bWasB && !S.bBusBPowered);
			if (bLost) { Shot(4, Contactor, 0.30f); }
			Chatter = FMath::Max(Chatter, bLost ? 0.5f : 1.1f);
		}
		const bool bWeak = (S.bBusAPowered || S.bBusBPowered) && S.BatteryFraction < 0.08f;
		if (bWeak || Chatter > 0.f)
		{
			Chatter -= Dt;
			if (FMath::FRand() < Dt * (bWeak ? 3.5f : 9.f)) { Shot(FMath::RandRange(0, 2), Breakers + FVector(0, 0, FMath::FRandRange(-18.f, 18.f)), FMath::FRandRange(0.10f, 0.24f), FMath::FRandRange(0.92f, 1.10f)); ++Relays; }
		}
	}
	bFirst = false;
	bWasA = S.bBusAPowered;
	bWasB = S.bBusBPowered;
}

FString UA9SoundscapeSubsystem::State() const
{
	FString T = FString::Printf(TEXT("kurulu %d araç %d çıkış %d akşam %d alarm %.2f röle %d |"), Holder ? 1 : 0, Ship.IsValid() ? 1 : 0, A9Sound::Get().Output, bNight ? 1 : 0, A9Sound::Alarm(), Relays);
	for (int32 i = 0; i < Machines; ++i) { T += FString::Printf(TEXT(" %s %.2f/%.2f%s"), Table[i].Name, Level[i], Spin[i], Loops[i] && Loops[i]->IsPlaying() ? TEXT("") : TEXT(" sessiz")); }
	return T;
}
