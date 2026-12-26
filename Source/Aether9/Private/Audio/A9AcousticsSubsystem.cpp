// A9AcousticsSubsystem.cpp

#include "Audio/A9AcousticsSubsystem.h"

#include "AudioMixerBlueprintLibrary.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Environment/A9CabinSubsystem.h"
#include "Expedition/A9ExpeditionController.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Itv/A9ItvOrbit.h"
#include "Kismet/GameplayStatics.h"
#include "Mars/A9MarsLander.h"
#include "Moonbase/A9BaseSite.h"
#include "Player/A9RideShake.h"
#include "Production/A9WorksRoom.h"
#include "Sound/ReverbEffect.h"
#include "Sound/SoundAttenuation.h"
#include "Station/A9OrbitalStation.h"
#include "SubmixEffects/AudioMixerSubmixEffectEQ.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Acoustics, Log, All);

namespace
{
	const FName RoomTag(TEXT("A9Oda"));
	TAutoConsoleVariable<int32> CVarRoom(TEXT("a9.Yanki"), 1, TEXT("Oda yankısı: 0 kapalı, 1 açık."));
	FAutoConsoleCommandWithWorld CmdRoom(TEXT("a9.YankiDurum"), TEXT("Oda yankısının durumunu günlüğe yazar."), FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		const UA9AcousticsSubsystem* S = World ? World->GetSubsystem<UA9AcousticsSubsystem>() : nullptr;
		if (S) { UE_LOG(LogA9Acoustics, Display, TEXT("[A9] YANKI %s"), *S->State()); }
	}));
}

const A9Acoustics::FRoom& A9Acoustics::Room(ERoom R)
{
	// Hacim ve yüzey: Ay modülü için NASA'nın basınçlı hacmi (6,7 m3); ötekiler oyundaki odaların yaklaşık ölçüsü.
	// Yutma: boyalı sac 0,05; köpük, kumaş ve battaniye 0,4 ve üstü; odadaki karışıma göre seçildi (ölçüm değil).
	static const FRoom Table[] = {
		{ TEXT("yok"), 0.f, 0.f, 1.f, 1.f },
		{ TEXT("kabin"), 6.7f, 22.f, 0.42f, 0.55f },
		{ TEXT("seyir odası"), 70.f, 110.f, 0.22f, 0.60f },
		{ TEXT("üretim katı"), 130.f, 175.f, 0.11f, 0.80f },
		{ TEXT("ITV-01"), 140.f, 190.f, 0.26f, 0.62f },
		{ TEXT("istasyon"), 90.f, 150.f, 0.24f, 0.65f },
		{ TEXT("ARES kabini"), 11.f, 30.f, 0.34f, 0.60f },
		// Yeryüzü üssü: ölçüler yürünen alandan. Açık ağız ve kapı tam yutan yüzey sayılır (boyalı beton 0,03, açıklık 1).
		{ TEXT("brifing odası"), 69.f, 106.f, 0.16f, 0.62f },
		{ TEXT("koridor"), 106.f, 182.f, 0.07f, 0.70f },
		{ TEXT("tünel"), 630.f, 620.f, 0.06f, 0.62f },
		{ TEXT("Hangar B"), 15700.f, 4140.f, 0.09f, 0.48f },
		{ TEXT("Silo-4"), 19400.f, 4160.f, 0.11f, 0.45f },
		{ TEXT("beyaz oda"), 61.f, 106.f, 0.18f, 0.62f },
		{ TEXT("ateşleme odası"), 2700.f, 1520.f, 0.28f, 0.42f },
		{ TEXT("yemekhane"), 730.f, 640.f, 0.17f, 0.55f } };      // halı ve delikli tavan sesi yutar: 1,0 sn
	return Table[FMath::Clamp(static_cast<int32>(R), 0, static_cast<int32>(ERoom::Count) - 1)];
}

float A9Acoustics::Decay(const FRoom& R) { return R.Volume > 0.f ? 0.161f * R.Volume / (R.Surface * R.Absorb) : 0.f; }

float A9Acoustics::Wet(const FRoom& R)
{
	if (R.Volume <= 0.f) { return 0.f; }
	// Yaklaşık 1 m'den dinleyen kulak: yankı alanı 4/A, doğrudan alan 1/(4 pi r2).
	const float A = R.Surface * R.Absorb;
	return FMath::Clamp(FMath::Sqrt((4.f / A) / (4.f / A + 1.f / (4.f * PI))) * 0.55f, 0.f, 0.55f);
}

void A9Acoustics::Send(FSoundAttenuationSettings& S)
{
	S.bEnableReverbSend = true;
	S.ReverbSendMethod = EReverbSendMethod::Manual;
	S.ManualReverbSendLevel = 1.f;
}

USoundAttenuation* A9Acoustics::Near(const UObject* Context)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	UA9AcousticsSubsystem* S = W ? W->GetSubsystem<UA9AcousticsSubsystem>() : nullptr;
	return S ? S->GetNear() : nullptr;
}

USoundAttenuation* A9Acoustics::Around(const UObject* Context)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	UA9AcousticsSubsystem* S = W ? W->GetSubsystem<UA9AcousticsSubsystem>() : nullptr;
	return S ? S->GetAround() : nullptr;
}

float A9Acoustics::Faint(float Dark) { return FMath::SmoothStep(0.35f, 1.f, Dark); }

FString A9Acoustics::SelfTest()
{
	if (Faint(0.f) != 0.f || Faint(0.3f) != 0.f || Faint(1.f) != 1.f || Faint(0.6f) >= Faint(0.8f)) { return TEXT("bayılmada işitme"); }
	const float C = Decay(Room(ERoom::Cabin)), L = Decay(Room(ERoom::Lounge)), F = Decay(Room(ERoom::Works));
	if (!(C > 0.08f && C < 0.2f)) { return FString::Printf(TEXT("kabin %.2f"), C); }
	if (!(C < L && L < F && F < 1.6f)) { return FString::Printf(TEXT("sıra %.2f %.2f %.2f"), C, L, F); }
	const float B = Decay(Room(ERoom::Briefing)), H = Decay(Room(ERoom::Hall)), T = Decay(Room(ERoom::Tunnel)), G = Decay(Room(ERoom::Hangar)), D = Decay(Room(ERoom::Silo)), P = Decay(Room(ERoom::WhiteRoom));
	if (!(P < B && B < H && H < T && T < G && G < 8.f && D > T && D < 8.f)) { return FString::Printf(TEXT("yeryüzü %.2f %.2f %.2f %.2f %.2f %.2f"), P, B, H, T, G, D); }
	if (Decay(Room(ERoom::None)) != 0.f || Wet(Room(ERoom::None)) != 0.f) { return TEXT("boşlukta yankı"); }
	return FString();
}

bool UA9AcousticsSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9AcousticsSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9AcousticsSubsystem, STATGROUP_Tickables); }

USoundAttenuation* UA9AcousticsSubsystem::GetNear()
{
	if (!Shared)
	{
		Shared = NewObject<USoundAttenuation>(this);
		Shared->Attenuation.bAttenuate = true;
		Shared->Attenuation.bSpatialize = true;
		Shared->Attenuation.AttenuationShape = EAttenuationShape::Sphere;
		Shared->Attenuation.AttenuationShapeExtents = FVector(90.f);
		Shared->Attenuation.FalloffDistance = 900.f;
		A9Acoustics::Send(Shared->Attenuation);
	}
	return Shared;
}

USoundAttenuation* UA9AcousticsSubsystem::GetAround()
{
	if (!Own)
	{
		Own = NewObject<USoundAttenuation>(this);
		Own->Attenuation.bAttenuate = false;
		Own->Attenuation.bSpatialize = false;
		A9Acoustics::Send(Own->Attenuation);
	}
	return Own;
}

A9Acoustics::ERoom UA9AcousticsSubsystem::Where() const
{
	using A9Acoustics::ERoom;
	const UWorld* W = GetWorld();
	const UA9MenuSubsystem* Menu = W->GetSubsystem<UA9MenuSubsystem>();
	if (CVarRoom.GetValueOnGameThread() == 0 || (Menu && Menu->IsMenuOpen())) { return ERoom::None; }
	for (TActorIterator<AA9WorksRoom> It(W); It; ++It) { return ERoom::Works; }
	for (TActorIterator<AA9ItvOrbit> It(W); It; ++It) { if (It->IsOpen()) { return It->IsInside() ? ERoom::Itv : ERoom::None; } }
	for (TActorIterator<AA9MarsLander> It(W); It; ++It) { if (It->IsOpen()) { return It->View() == 1 || It->View() == 3 ? ERoom::Ares : ERoom::None; } }
	if (const AA9BaseSite* Site = AA9BaseSite::Find(W); Site && Site->IsSeated()) { return ERoom::Lounge; }
	if (const AA9OrbitalStation* S = AA9OrbitalStation::Find(W); S && S->IsInside()) { return ERoom::Station; }
	for (TActorIterator<AA9ExpeditionController> It(W); It; ++It) { if (const ERoom R = It->WalkRoom(); R != ERoom::None) { return R; } }
	const APlayerController* PC = W->GetFirstPlayerController();
	const UA9CabinSubsystem* Cabin = W->GetSubsystem<UA9CabinSubsystem>();
	if (PC && PC->PlayerCameraManager && Cabin && Cabin->IsBuilt() && FBox(FVector(-120, -130, 380), FVector(150, 130, 600)).IsInside(Cabin->GetFrame().InverseTransformPosition(PC->PlayerCameraManager->GetCameraLocation()))) { return ERoom::Cabin; }
	return ERoom::None;
}

void UA9AcousticsSubsystem::Deinitialize()
{
	if (bEar && Ear) { UAudioMixerBlueprintLibrary::RemoveMasterSubmixEffect(this, Ear); bEar = false; }
	Super::Deinitialize();
}

void UA9AcousticsSubsystem::Ears(float DeltaTime)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	const UA9RideShake* Ride = PC && PC->PlayerCameraManager ? Cast<UA9RideShake>(PC->PlayerCameraManager->FindCameraModifierByClass(UA9RideShake::StaticClass())) : nullptr;
	const float Want = Ride && !(Menu && Menu->IsMenuOpen()) ? A9Acoustics::Faint(1.f - Ride->GetAwake()) : 0.f;
	EarNow = FMath::FInterpConstantTo(EarNow, Want, DeltaTime, 1.4f);
	if (EarNow <= 0.f)
	{
		if (bEar) { UAudioMixerBlueprintLibrary::RemoveMasterSubmixEffect(this, Ear); bEar = false; EarSet = -1.f; UE_LOG(LogA9Acoustics, Display, TEXT("[A9] KULAK açıldı")); }
		return;
	}
	if (bEar && FMath::Abs(EarNow - EarSet) < 0.02f) { return; }
	if (!Ear) { Ear = NewObject<USubmixEffectSubmixEQPreset>(this); }
	// Tizden pese doğru kapanır. Tam bayılmada yalnız göğüste duyulan alçak gürleme kalır.
	FSubmixEffectSubmixEQSettings Q;
	static const float Hz[4] = { 700.f, 1900.f, 5000.f, 12000.f }, Db[4] = { -16.f, -30.f, -42.f, -42.f };
	for (int32 i = 0; i < 4; ++i)
	{
		FSubmixEffectEQBand B;
		B.bEnabled = true;
		B.Frequency = Hz[i];
		B.Bandwidth = 1.9f;
		B.GainDb = Db[i] * EarNow;
		Q.EQBands.Add(B);
	}
	Ear->SetSettings(Q);
	EarSet = EarNow;
	if (!bEar) { UAudioMixerBlueprintLibrary::AddMasterSubmixEffect(this, Ear); bEar = true; UE_LOG(LogA9Acoustics, Display, TEXT("[A9] KULAK boğuluyor")); }
}

void UA9AcousticsSubsystem::Tick(float DeltaTime)
{
	if (GetWorld()->HasBegunPlay()) { Ears(DeltaTime); }
	Poll -= DeltaTime;
	if (Poll > 0.f || !GetWorld()->HasBegunPlay()) { return; }
	Poll = 0.25f;
	const A9Acoustics::ERoom Next = Where();
	if (Next == Now) { return; }
	Now = Next;
	if (Now == A9Acoustics::ERoom::None) { UGameplayStatics::DeactivateReverbEffect(this, RoomTag); }
	else
	{
		if (Effects.Num() == 0) { Effects.SetNum(static_cast<int32>(A9Acoustics::ERoom::Count)); }
		TObjectPtr<UReverbEffect>& E = Effects[static_cast<int32>(Now)];
		const A9Acoustics::FRoom& R = A9Acoustics::Room(Now);
		if (!E)
		{
			// İlk yansıma: ortalama serbest yol 4V/S, sesin hızı 343 m/s.
			const float Path = 4.f * R.Volume / R.Surface / 343.f;
			E = NewObject<UReverbEffect>(this);
			E->Density = FMath::Clamp(R.Volume / 120.f, 0.35f, 1.f);
			E->Diffusion = 0.92f;
			E->Gain = 0.32f;
			E->GainHF = 0.72f;
			E->DecayTime = FMath::Max(A9Acoustics::Decay(R), 0.1f);
			E->DecayHFRatio = R.Bright;
			E->ReflectionsGain = 0.30f;
			E->ReflectionsDelay = FMath::Clamp(Path, 0.001f, 0.3f);
			E->LateGain = 1.1f;
			E->LateDelay = FMath::Clamp(Path * 1.6f, 0.001f, 0.1f);
			E->AirAbsorptionGainHF = 0.994f;
		}
		UGameplayStatics::ActivateReverbEffect(this, E, RoomTag, 10.f, A9Acoustics::Wet(R), 0.6f);
	}
	UE_LOG(LogA9Acoustics, Display, TEXT("[A9] YANKI %s"), *State());
}

FString UA9AcousticsSubsystem::State() const
{
	const A9Acoustics::FRoom& R = A9Acoustics::Room(Now);
	return FString::Printf(TEXT("yer %s, sönme %.2f sn, pay %.2f"), R.Name, A9Acoustics::Decay(R), A9Acoustics::Wet(R));
}
