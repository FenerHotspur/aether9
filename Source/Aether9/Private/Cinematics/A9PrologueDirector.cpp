// A9PrologueDirector.cpp

#include "Cinematics/A9PrologueDirector.h"

#include "Camera/PlayerCameraManager.h"
#include "CineCameraActor.h"
#include "CineCameraComponent.h"
#include "Cinematics/A9CinematicDirector.h"
#include "Cinematics/A9FilmSubsystem.h"
#include "Cinematics/A9PrologueWidget.h"
#include "Components/AudioComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Environment/A9EarthSubsystem.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "LevelSequence.h"
#include "LevelSequenceActor.h"
#include "LevelSequencePlayer.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Particles/ParticleSystemComponent.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "MovieScene.h"
#include "MovieSceneObjectBindingID.h"
#include "Sound/SoundBase.h"
#include "Spacecraft/SpacecraftActor.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Prologue, Log, All);

namespace
{
	const TCHAR* Root = TEXT("/Game/Aether9/Cinematics/");
	const TCHAR* Section = TEXT("/Script/Aether9.Prologue");
	constexpr float ActStart[6] = { 0.f, 19.6f, 34.6f, 51.6f, 66.6f, 90.6f };
	// Set yerleşimi (cm, film seti çerçevesinde): setler birbirini görmez.
	const FVector PadAt(0, 0, 300000), EngineAt(0, 0, 600000), CabinAt(0, 0, -300000), SatelliteAt(0, 0, -600000);
	constexpr float CutPadWait = 28.4f, CutEngine = 37.6f, CutLaunch = 41.4f, CutControl3 = 45.0f, CutSurface = 74.4f, CutLast = 82.0f;
	constexpr float LiftOff = 42.7f;

	float Ramp(float A, float B, float T) { return FMath::SmoothStep(0.f, 1.f, FMath::Clamp((T - A) / FMath::Max(B - A, 0.001f), 0.f, 1.f)); }

	FAutoConsoleCommandWithWorldAndArgs CmdPrologue(TEXT("a9.Prolog"), TEXT("Açılış filmi: oynat | atla | git <sn> | sifirla | durum"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* World)
		{
			UA9PrologueDirector* D = World ? World->GetSubsystem<UA9PrologueDirector>() : nullptr;
			if (!D) { return; }
			const FString Op = A.Num() > 0 ? A[0] : TEXT("durum");
			if (Op == TEXT("oynat")) { if (UA9MenuSubsystem* M = World->GetSubsystem<UA9MenuSubsystem>()) { M->ActionWatchIntro(); } }
			else if (Op == TEXT("atla")) { D->Skip(); }
			else if (Op == TEXT("git") && A.Num() > 1) { D->Seek(FCString::Atof(*A[1])); }
			else if (Op == TEXT("sifirla")) { UA9PrologueDirector::SetWatched(false); }
			UE_LOG(LogA9Prologue, Display, TEXT("[A9] Prolog: %s"), *D->DebugState());
		}));
}

const TArray<FA9PrologueLine>& UA9PrologueDirector::Lines()
{
	// Süreler Tools/a9_prolog_ses.py çıktısından (zaman.json)
	static const TArray<FA9PrologueLine> L = {
		{ 9.00f, 12.42f, TEXT("In 1957, humanity looked up...") },
		{ 13.60f, 17.75f, TEXT("For the first time, the silence above our world was broken.") },
		{ 22.60f, 24.72f, TEXT("Nations became rivals.") },
		{ 25.60f, 27.69f, TEXT("Science became strategy.") },
		{ 28.80f, 31.38f, TEXT("And the heavens became the next frontier.") },
		{ 37.60f, 40.55f, TEXT("Every calculation carried a consequence.") },
		{ 41.60f, 43.57f, TEXT("Every launch carried a risk.") },
		{ 45.00f, 48.62f, TEXT("Every astronaut carried the weight of a world watching.") },
		{ 55.00f, 57.43f, TEXT("We learned to navigate the darkness.") },
		{ 58.80f, 62.85f, TEXT("To trust machines, instruments... and one another.") },
		{ 70.40f, 74.09f, TEXT("The Moon was no longer a distant light in the sky.") },
		{ 74.80f, 81.50f, TEXT("It was a place. A destination. A responsibility.") },
		{ 85.00f, 89.60f, TEXT("But reaching the Moon... was only the beginning.") } };
	return L;
}

const TArray<FA9PrologueClip>& UA9PrologueDirector::Clips()
{
	static const TArray<FA9PrologueClip> C = {
		{ 0.0f, 5.2f, 9, 0.0f },      // karanlıkta toz
		{ 5.2f, 14.4f, 1, 0.4f },     // Dünya'nın kenarında gün doğumu
		{ 19.6f, 28.4f, 3, 0.2f },    // görev kontrol
		{ 28.4f, 34.6f, 2, 3.4f },    // rampada bekleyen roket
		{ 45.0f, 51.6f, 4, 2.9f },    // eldiven kilidi
		{ 82.0f, 90.6f, 8, 0.9f } };  // Dünya'nın doğuşu
	return C;
}

UMediaTexture* UA9PrologueDirector::GetVideo() const
{
	if (Clip && Clip->HasPicture()) { return Clip->GetTexture(); }
	return OldClip && OldClip->HasPicture() ? OldClip->GetTexture() : nullptr;
}

const TArray<FA9PrologueChapter>& UA9PrologueDirector::Chapters()
{
	static const TArray<FA9PrologueChapter> C = {
		{ 4.0f, 8.8f, TEXT("1957"), TEXT("THE BEGINNING OF THE SPACE AGE") },
		{ 20.0f, 25.0f, TEXT("1958\u20131961"), TEXT("THE RACE BEGINS") },
		{ 35.4f, 40.6f, TEXT("1962\u20131965"), TEXT("THE PRICE OF PROGRESS") },
		{ 52.2f, 57.4f, TEXT("1966\u20131968"), TEXT("THE UNKNOWN") },
		{ 67.2f, 72.6f, TEXT("1969"), TEXT("THE FRONTIER") } };
	return C;
}

bool UA9PrologueDirector::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return W && (W->WorldType == EWorldType::Game || W->WorldType == EWorldType::PIE);
}

TStatId UA9PrologueDirector::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9PrologueDirector, STATGROUP_Tickables); }

bool UA9PrologueDirector::HasBeenWatched()
{
	bool b = false;
	if (GConfig) { GConfig->GetBool(Section, TEXT("bWatched"), b, GGameUserSettingsIni); }
	return b;
}

void UA9PrologueDirector::SetWatched(bool bWatched)
{
	if (GConfig) { GConfig->SetBool(Section, TEXT("bWatched"), bWatched, GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni); }
}

bool UA9PrologueDirector::ShouldAutoPlay()
{
	int32 Force = -1;
	if (FParse::Value(FCommandLine::Get(), TEXT("A9Prolog="), Force)) { return Force == 1 || (Force == 2 && !HasBeenWatched()); }
	// Test koşuları ve editör menüyle başlar; oyuncu ilk açılışta filmi görür.
	if (GIsEditor || FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { return false; }
	return !HasBeenWatched();
}

void UA9PrologueDirector::Deinitialize()
{
	Player = nullptr;
	bPlaying = false;
	Super::Deinitialize();
}

float UA9PrologueDirector::GetPromptAlpha() const
{
	return SkipTime >= 0.f || Time > TitleTime ? 0.f : FMath::Clamp(PromptUntil - Time, 0.f, 1.f) * FMath::Clamp((Time - 1.5f) / 0.8f, 0.f, 1.f);
}

FString UA9PrologueDirector::DebugState() const
{
	const APlayerController* PC = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	int32 CamCount = 0;
	if (UWorld* W = GetWorld()) { for (TActorIterator<ACineCameraActor> It(W); It; ++It) { ++CamCount; } }
	const FTransform Now = [this]() { for (TActorIterator<ASpacecraftActor> It(GetWorld()); It; ++It) { return It->GetActorTransform(); } return FTransform::Identity; }();
	return FString::Printf(TEXT("oynuyor=%d t=%.2f perde=%d kamera=%d müzik=%d ses=%d izlendi=%d sayaç=%d duraklatma=%d video=%d eksik=%d görüş=%s arac=%s"), bPlaying ? 1 : 0, Time, CurrentAct + 1, CamCount,
		Music && Music->IsPlaying() ? 1 : 0, Voice && Voice->IsPlaying() ? VoiceIndex + 1 : 0, HasBeenWatched() ? 1 : 0, PlayCount, UGameplayStatics::IsGamePaused(GetWorld()) ? 1 : 0, GetVideo() && ClipIndex >= 0 ? Clips()[ClipIndex].No : 0, ClipMisses,
		PC && PC->GetViewTarget() ? (PC->GetViewTarget() == PC->GetPawn() ? TEXT("pilot") : *PC->GetViewTarget()->GetClass()->GetName()) : TEXT("yok"), *Now.GetLocation().ToCompactString());
}

FTransform UA9PrologueDirector::FrameFor(TCHAR Kind) const
{
	switch (Kind)
	{
	case 'C': return CraftCenter;
	case 'K': return CraftRoot;
	case 'W': return FTransform::Identity;
	default: return FTransform(StageOrigin);
	}
}

// ---------------------------------------------------------------------------
// Setler
// ---------------------------------------------------------------------------

UStaticMeshComponent* UA9PrologueDirector::AddPart(const TCHAR* Mesh, const FVector& At)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%sMeshes/%s.%s"), Root, Mesh, Mesh), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Prologue, Warning, TEXT("[A9] Prolog mesh yok: %s"), Mesh); return nullptr; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Stage);
	C->SetMobility(EComponentMobility::Movable);
	C->SetupAttachment(Stage->GetRootComponent());
	C->SetStaticMesh(M);
	C->SetRelativeLocation(At);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetLightingChannels(false, true, false);   // görev güneşi (75 000 lux) film setine vurmaz
	C->SetVisibility(false);
	C->RegisterComponent();
	for (int32 i = 0; i < C->GetNumMaterials(); ++i) { if (C->GetMaterial(i)) { Mids.Add(C->CreateDynamicMaterialInstance(i)); } }
	Parts.Add(FName(Mesh), C);
	return C;
}

UPointLightComponent* UA9PrologueDirector::AddLight(const FVector& At, const FLinearColor& Color, float Candela, float Radius, float Source, bool bShadow)
{
	UPointLightComponent* L = NewObject<UPointLightComponent>(Stage);
	L->SetupAttachment(Stage->GetRootComponent());
	L->SetMobility(EComponentMobility::Movable);
	L->SetRelativeLocation(At);
	L->SetIntensityUnits(ELightUnits::Candelas);
	L->SetLightColor(Color);
	L->SetIntensity(Candela);
	L->SetAttenuationRadius(Radius);
	L->SetSourceRadius(Source);
	L->SetCastShadows(bShadow);
	L->SetLightingChannels(false, true, false);
	L->SetVisibility(false);
	L->RegisterComponent();
	return L;
}

void UA9PrologueDirector::BuildSets()
{
	UWorld* World = GetWorld();
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	SP.ObjectFlags |= RF_Transient;
	Stage = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, SP);
	if (!Stage) { return; }
	USceneComponent* R = NewObject<USceneComponent>(Stage);
	R->SetMobility(EComponentMobility::Movable);
	Stage->SetRootComponent(R);
	R->RegisterComponent();
	Stage->SetActorLocation(StageOrigin);

	AddPart(TEXT("SM_PR_Uydu"), SatelliteAt);
	AddPart(TEXT("SM_PR_Kontrol"), FVector::ZeroVector);
	AddPart(TEXT("SM_PR_Rampa"), PadAt);
	AddPart(TEXT("SM_PR_Roket"), PadAt);
	AddPart(TEXT("SM_PR_AlevTek"), PadAt);
	AddPart(TEXT("SM_PR_Duman"), PadAt);
	AddPart(TEXT("SM_PR_Motor"), EngineAt);
	AddPart(TEXT("SM_PR_Alev"), EngineAt);

	const FLinearColor Cold(0.62f, 0.76f, 1.f), Warm(1.f, 0.70f, 0.42f), Fire(1.f, 0.62f, 0.30f), Green(0.55f, 1.f, 0.72f);
	Lights.Add(TEXT("U1"), AddLight(SatelliteAt + FVector(900, 700, -60), Warm, 150000.f, 3000.f, 40.f));
	Lights.Add(TEXT("U2"), AddLight(SatelliteAt + FVector(-300, -500, 300), Cold, 5000.f, 2000.f, 80.f));
	Lights.Add(TEXT("K1"), AddLight(FVector(760, 0, 390), Green, 700.f, 1500.f, 180.f, true));       // harita duvarının ışığı
	Lights.Add(TEXT("K2"), AddLight(FVector(420, -760, 520), Warm, 300.f, 1100.f, 20.f));
	Lights.Add(TEXT("K3"), AddLight(FVector(60, 760, 520), Warm, 300.f, 1100.f, 20.f));
	Lights.Add(TEXT("K4"), AddLight(FVector(-500, -300, 540), Warm, 170.f, 1100.f, 20.f));
	Lights.Add(TEXT("R1"), AddLight(PadAt + FVector(-2500, -2300, 1700), Cold, 34000.f, 9000.f, 60.f, true));   // projektörler
	Lights.Add(TEXT("R2"), AddLight(PadAt + FVector(-2300, 2700, 1700), Warm, 22000.f, 9000.f, 60.f));
	Lights.Add(TEXT("R3"), AddLight(PadAt + FVector(3500, -200, 1700), Cold, 34000.f, 9000.f, 60.f));
	Lights.Add(TEXT("RF"), AddLight(PadAt + FVector(0, 0, -200), Fire, 0.f, 16000.f, 300.f));
	Lights.Add(TEXT("M1"), AddLight(EngineAt + FVector(-420, -380, 60), Cold, 18000.f, 1600.f, 40.f, true));
	Lights.Add(TEXT("M2"), AddLight(EngineAt + FVector(300, 420, 30), Warm, 9000.f, 1600.f, 40.f));
	Lights.Add(TEXT("MF"), AddLight(EngineAt + FVector(-60, 0, -330), Fire, 0.f, 2400.f, 90.f));

	// Ay: oyunun küresi, gerçek güneş yönüyle
	UStaticMesh* Ball = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/_Project/Orbit/SM_A9_Ay_Kure.SM_A9_Ay_Kure"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/_Project/Orbit/M_A9_Ay_Yorunge.M_A9_Ay_Yorunge"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (Ball && Mat)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Stage);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(R);
		C->SetUsingAbsoluteLocation(true);
		C->SetStaticMesh(Ball);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		MoonMid = UMaterialInstanceDynamic::Create(Mat, this);
		C->SetMaterial(0, MoonMid);
		C->SetVisibility(false);
		C->RegisterComponent();
		Parts.Add(TEXT("Ay"), C);
	}
}

void UA9PrologueDirector::DestroySets()
{
	if (UA9CinematicDirector* Cine = GetWorld()->GetSubsystem<UA9CinematicDirector>()) { Cine->EndExternalZarya(); }
	if (Stage) { Stage->Destroy(); Stage = nullptr; }
	Parts.Reset();
	Lights.Reset();
	Mids.Reset();
	MoonMid = nullptr;
}

void UA9PrologueDirector::UpdateSets()
{
	if (!Stage) { return; }
	const float T = Time;
	auto Show = [this](const TCHAR* N, bool b) { if (TObjectPtr<UStaticMeshComponent>* C = Parts.Find(FName(N))) { if (*C && (*C)->IsVisible() != b) { (*C)->SetVisibility(b); } } };
	auto Lamp = [this](const TCHAR* N, bool b, float Candela = -1.f) { if (TObjectPtr<UPointLightComponent>* L = Lights.Find(FName(N))) { if ((*L)->IsVisible() != b) { (*L)->SetVisibility(b); } if (Candela >= 0.f) { (*L)->SetIntensity(Candela); } } };
	const bool bSat = T < ActStart[1];
	const bool bControl = (T >= ActStart[1] && T < CutPadWait) || (T >= CutControl3 && T < ActStart[3]);
	const bool bPad = (T >= CutPadWait && T < ActStart[2]) || (T >= CutLaunch && T < CutControl3);
	const bool bEngine = T >= CutEngine && T < CutLaunch;
	const bool bCabin = T >= ActStart[2] && T < CutEngine;
	const bool bMoon = T >= 62.4f && T < ActStart[5] && !(T >= CutSurface && T < CutLast);
	Show(TEXT("SM_PR_Uydu"), bSat);
	Show(TEXT("SM_PR_Kontrol"), bControl);
	for (const TCHAR* N : { TEXT("SM_PR_Rampa"), TEXT("SM_PR_Roket"), TEXT("SM_PR_AlevTek"), TEXT("SM_PR_Duman") }) { Show(N, bPad); }
	Show(TEXT("SM_PR_Motor"), bEngine);
	Show(TEXT("SM_PR_Alev"), bEngine);
	Show(TEXT("Ay"), bMoon);
	Lamp(TEXT("U1"), bSat); Lamp(TEXT("U2"), bSat);
	const float Hum = 1.f + 0.05f * FMath::Sin(T * 23.f) * FMath::Sin(T * 7.1f);
	Lamp(TEXT("K1"), bControl, 700.f * Hum); Lamp(TEXT("K2"), bControl); Lamp(TEXT("K3"), bControl); Lamp(TEXT("K4"), bControl);
	Lamp(TEXT("R1"), bPad); Lamp(TEXT("R2"), bPad); Lamp(TEXT("R3"), bPad);
	Lamp(TEXT("M1"), bEngine); Lamp(TEXT("M2"), bEngine);

	// Güç: motor sahnesinde 38.3'te ateşleme; rampada kesme anında alev var, 42.7'de kalkış
	float Power = 0.f;
	if (bPad) { Power = Ramp(CutLaunch - 0.5f, CutLaunch + 0.9f, T); }
	if (bEngine) { Power = Ramp(38.3f, 39.4f, T); }
	const float Flick = 0.90f + 0.10f * FMath::PerlinNoise1D(T * 19.f);
	if (bPad)
	{
		const float Up = 0.5f * 520.f * FMath::Square(FMath::Max(T - LiftOff, 0.f));
		const FVector At = PadAt + FVector(0, 0, 160.f + Up);
		Parts[TEXT("SM_PR_Roket")]->SetRelativeLocation(At);
		Parts[TEXT("SM_PR_AlevTek")]->SetRelativeLocation(At);
		Parts[TEXT("SM_PR_AlevTek")]->SetRelativeScale3D(FVector(FMath::Max(Power, 0.02f) * (0.94f + 0.06f * Flick), FMath::Max(Power, 0.02f) * (0.94f + 0.06f * Flick), FMath::Max(Power, 0.02f)));
		if (TObjectPtr<UPointLightComponent>* L = Lights.Find(TEXT("RF"))) { (*L)->SetRelativeLocation(At + FVector(0, 0, -420.f)); }
		Lamp(TEXT("RF"), Power > 0.01f, 90000.f * Power * Flick);
	}
	else { Lamp(TEXT("RF"), false); }
	if (bEngine)
	{
		Parts[TEXT("SM_PR_Alev")]->SetRelativeScale3D(FVector(1.f, 1.f, FMath::Max(Power, 0.02f)));
		Lamp(TEXT("MF"), Power > 0.01f, 16000.f * Power * Flick);
	}
	else { Lamp(TEXT("MF"), false); }
	if (bSat && Parts.Contains(TEXT("SM_PR_Uydu")) && Parts[TEXT("SM_PR_Uydu")])
	{
		// Uydu Dünya'nın önünden yavaşça geçer ve döner.
		Parts[TEXT("SM_PR_Uydu")]->SetRelativeLocationAndRotation(SatelliteAt + FVector(560, 250.f - 26.f * (T - 3.f), 70.f - 5.f * (T - 3.f)), FRotator(18.f + T * 1.5f, 40.f + T * 7.f, 24.f));
	}
	for (UMaterialInstanceDynamic* M : Mids)
	{
		if (!M) { continue; }
		M->SetScalarParameterValue(TEXT("Saat"), T);
		M->SetScalarParameterValue(TEXT("Guc"), Power * Flick);
		M->SetScalarParameterValue(TEXT("Gerilim"), Ramp(CutControl3, CutControl3 + 1.f, T));
	}
	UA9CinematicDirector* Cine = GetWorld()->GetSubsystem<UA9CinematicDirector>();
	if (Cine)
	{
		if (bCabin) { Cine->TickExternalZarya(StageOrigin + CabinAt, T - ActStart[2] + 2.4f); }
		else if (T >= CutEngine) { Cine->EndExternalZarya(); }
	}

	// Ay küresi: pencerede büyür, sonra kareyi doldurur, son planda ufuk olur (hep kamera çerçevesine göre, gerçek güneşle)
	if (bMoon && Parts.Contains(TEXT("Ay")) && Parts[TEXT("Ay")])
	{
		UStaticMeshComponent* C = Parts[TEXT("Ay")];
		FVector D; float Ang;
		if (T < ActStart[4]) { D = FRotator(1.f, 3.f, 0.f).Vector(); Ang = FMath::Lerp(8.f, 10.5f, (T - 62.4f) / 4.2f); }
		else if (T < CutSurface) { D = FRotator(-21.f, 96.f, 0.f).Vector(); Ang = FMath::Lerp(33.f, 37.f, (T - ActStart[4]) / 7.8f); }
		else { D = FRotator(-62.f, 112.f, 0.f).Vector(); Ang = 58.f; }
		const double Radius = 2.0e7, Dist = Radius / FMath::Sin(FMath::DegreesToRadians(Ang));
		const double MeshR = FMath::Max(C->GetStaticMesh()->GetBounds().BoxExtent.X, 1.0);
		if (MoonMid)
		{
			// Yörüngedeki Ay küresiyle aynı parlaklık hesabı (UA9StoryLoopSubsystem::UpdateMoon)
			FVector ToSun(-0.80, -0.56, 0.21);
			float Lux = 0.f;
			for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
			{
				const ULightComponent* L = It->GetLightComponent();
				if (L && L->IsVisible() && L->Intensity > Lux) { Lux = L->Intensity; ToSun = -It->GetActorForwardVector(); }
			}
			MoonMid->SetVectorParameterValue(TEXT("SunDir"), FLinearColor(static_cast<float>(ToSun.X), static_cast<float>(ToSun.Y), static_cast<float>(ToSun.Z), 0.f));
			MoonMid->SetScalarParameterValue(TEXT("Brightness"), 0.10f * Lux / UE_PI);
			MoonMid->SetScalarParameterValue(TEXT("Ambient"), 0.0004f * Lux / UE_PI);
			MoonMid->SetScalarParameterValue(TEXT("DetailTiling"), T < ActStart[4] ? 60.f : 120.f);
		}
		C->SetWorldScale3D(FVector(Radius / MeshR));
		C->SetWorldLocationAndRotation(CraftCenter.GetLocation() + D * Dist, FRotator(12.f, 205.f + (T - 60.f) * 0.10f, 8.f));
	}

	// Dünya
	if (UA9EarthSubsystem* Earth = GetWorld()->GetSubsystem<UA9EarthSubsystem>())
	{
		if (T < ActStart[1]) { Earth->SetCinematic(FRotator(-52.f, -4.f, 0.f).Vector(), 96.f, FRotator(2.f - 0.22f * T, 34.f, 0.f).Vector(), 14.f + T * 0.12f, 1.f); }
		else if (T < CutSurface) { Earth->SetCinematicHidden(); }
		else if (T < CutLast) { Earth->SetCinematic(FRotator(6.5f, -23.f, 0.f).Vector(), 3.4f, FVector::ZeroVector, 40.f, 0.f); }
		else { Earth->SetCinematic(FRotator(6.0f + 0.10f * (T - CutLast), 112.f, 0.f).Vector(), 3.6f, FVector::ZeroVector, 0.f, 0.f); }
	}
	// Ay arazisi yalnız yüzey planında görünür
	const bool bTerrain = T >= CutSurface && T < CutLast;
	if (bTerrain != bTerrainShown)
	{
		bTerrainShown = bTerrain;
		for (const TWeakObjectPtr<AActor>& A : HiddenTerrain) { if (A.IsValid()) { A->SetActorHiddenInGame(!bTerrain); } }
	}
}

// ---------------------------------------------------------------------------
// Perde (sekans) ve ses
// ---------------------------------------------------------------------------

void UA9PrologueDirector::EnterAct(int32 Act)
{
	LeaveAct();
	CurrentAct = Act;
	UWorld* World = GetWorld();
	const FString Path = FString::Printf(TEXT("%sSequences/LS_A9_PR_%d.LS_A9_PR_%d"), Root, Act + 1, Act + 1);
	ULevelSequence* Seq = LoadObject<ULevelSequence>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMovieScene* Scene = Seq ? Seq->GetMovieScene() : nullptr;
	if (!Scene) { UE_LOG(LogA9Prologue, Warning, TEXT("[A9] Prolog sekansı yok: %s"), *Path); return; }
	FMovieSceneSequencePlaybackSettings Settings;
	Settings.bAutoPlay = false;
	ALevelSequenceActor* OutActor = nullptr;
	Player = ULevelSequencePlayer::CreateLevelSequencePlayer(World, Seq, Settings, OutActor);
	SequenceActor = OutActor;
	if (!Player || !OutActor) { Player = nullptr; return; }
	for (int32 i = 0; i < Scene->GetPossessableCount(); ++i)
	{
		const FMovieScenePossessable& P = Scene->GetPossessable(i);
		if (P.GetParent().IsValid()) { continue; }
		TArray<FString> Bits;
		P.GetName().ParseIntoArray(Bits, TEXT("_"));
		const FTransform Frame = FrameFor(Bits.Num() > 0 && Bits[0].Len() > 0 ? Bits[0][0] : TCHAR('S'));
		const float EV = Bits.Num() > 1 ? FCString::Atof(*Bits[1]) * 0.1f : 0.f;
		// Kamera hareketi sekansta çerçeveye göredir: kamera bir taşıyıcıya bağlanır.
		FActorSpawnParameters SP;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		SP.ObjectFlags |= RF_Transient;
		AActor* Carrier = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, SP);
		ACineCameraActor* Cam = World->SpawnActor<ACineCameraActor>(ACineCameraActor::StaticClass(), Frame, SP);
		if (!Carrier || !Cam) { continue; }
		USceneComponent* R = NewObject<USceneComponent>(Carrier);
		R->SetMobility(EComponentMobility::Movable);
		Carrier->SetRootComponent(R);
		R->RegisterComponent();
		Carrier->SetActorTransform(Frame);
		Cam->AttachToActor(Carrier, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		UCineCameraComponent* CC = Cam->GetCineCameraComponent();
		CC->bConstrainAspectRatio = false;
		CC->FocusSettings.FocusMethod = ECameraFocusMethod::Disable;
		CC->Filmback.SensorWidth = 36.f;
		CC->Filmback.SensorHeight = 20.25f;
		FPostProcessSettings& PP = CC->PostProcessSettings;
		PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
		PP.bOverride_FilmGrainIntensity = true; PP.FilmGrainIntensity = 0.55f - 0.07f * Act;   // yıllar ilerledikçe film incelir
		PP.bOverride_VignetteIntensity = true; PP.VignetteIntensity = 0.75f;
		PP.bOverride_ColorSaturation = true; { const float S = 0.62f + 0.09f * Act; PP.ColorSaturation = FVector4(S, S, S, 1.f); }
		PP.bOverride_ColorContrast = true; PP.ColorContrast = FVector4(1.05f, 1.05f, 1.05f, 1.f);
		if (EV > 0.f)
		{
			PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = true;
			PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = EV;
			PP.AutoExposureBias = 0.f;
		}
		Cameras.Add(Cam);
		OutActor->SetBinding(FMovieSceneObjectBindingID(UE::MovieScene::FRelativeObjectBindingID(P.GetGuid())), { Cam }, false);
	}
	UE_LOG(LogA9Prologue, Display, TEXT("[A9] Prolog perde %d: %d kamera, t=%.2f"), Act + 1, Cameras.Num(), Time);
}

void UA9PrologueDirector::LeaveAct()
{
	if (Player) { Player->Stop(); }
	Player = nullptr;
	if (SequenceActor) { SequenceActor->Destroy(); SequenceActor = nullptr; }
	for (ACineCameraActor* C : Cameras)
	{
		if (!C) { continue; }
		AActor* Carrier = C->GetAttachParentActor();
		C->Destroy();
		if (Carrier) { Carrier->Destroy(); }
	}
	Cameras.Reset();
	CurrentAct = -1;
}

void UA9PrologueDirector::SyncAudio(bool bForce)
{
	UWorld* World = GetWorld();
	auto Make = [World](USoundBase* S, float Volume) -> UAudioComponent*
	{
		UAudioComponent* A = S ? UGameplayStatics::CreateSound2D(World, S, Volume, 1.f, 0.f, nullptr, false, false) : nullptr;
		if (A) { A->bIsUISound = true; }     // oyun duraklatılmışken de çalar
		return A;
	};
	if (bForce)
	{
		if (Music) { Music->Stop(); Music = nullptr; }
		if (Voice) { Voice->Stop(); Voice = nullptr; }
		VoiceIndex = -1;
		ClipIndex = -2;   // sarmada klip yeniden konumlanır
		Music = Make(MusicClip, 0.85f);
		if (Music) { Music->Play(Time); }
	}
	const TArray<FA9PrologueLine>& L = Lines();
	for (int32 i = 0; i < L.Num(); ++i)
	{
		if (i > VoiceIndex && Time >= L[i].Start && Time < L[i].End)
		{
			VoiceIndex = i;
			if (Voice) { Voice->Stop(); Voice = nullptr; }     // iki anlatıcı üst üste binmez
			Voice = Make(VoiceClips.IsValidIndex(i) ? VoiceClips[i].Get() : nullptr, 1.f);
			if (Voice) { Voice->Play(FMath::Max(Time - L[i].Start, 0.f)); }
			UE_LOG(LogA9Prologue, Display, TEXT("[A9] Prolog anlatıcı %d: hedef %.2f, gerçek %.2f"), i + 1, L[i].Start, Time);
		}
	}
}

// ---------------------------------------------------------------------------
// Akış
// ---------------------------------------------------------------------------

bool UA9PrologueDirector::Start(bool bReplay)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	if (bPlaying || !PC || !PC->GetPawn()) { return false; }
	ASpacecraftActor* Craft = nullptr;
	for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { Craft = *It; break; }
	if (!Craft || !LoadObject<ULevelSequence>(nullptr, *FString::Printf(TEXT("%sSequences/LS_A9_PR_1.LS_A9_PR_1"), Root), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		UE_LOG(LogA9Prologue, Warning, TEXT("[A9] Prolog varlıkları yok: menü doğrudan açılır"));
		return false;
	}
	bReplaying = bReplay;
	ClipIndex = NextIndex = -1;
	ClipMisses = 0;
	if (UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>()) { Story->SetEnabled(false); }
	bWasPaused = UGameplayStatics::IsGamePaused(World);
	UGameplayStatics::SetGamePaused(World, true);

	CraftRoot = Craft->GetActorTransform();
	FBox Box(ForceInit);
	TArray<AActor*> Attached;
	Craft->GetAttachedActors(Attached, true, true);
	for (const AActor* A : Attached)
	{
		if (!A || A->IsHidden() || A->IsA<APawn>()) { continue; }
		FVector O, E;
		A->GetActorBounds(true, O, E);
		if (E.Size() > 1.0 && E.Size() < 2000.0) { Box += FBox(O - E, O + E); }
	}
	CraftCenter = FTransform(Craft->GetActorQuat(), Box.IsValid ? Box.GetCenter() : Craft->GetActorLocation());
	StageOrigin = Craft->GetActorLocation() + FVector(0, 0, 6.0e6);

	HiddenTerrain.Reset();
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
	{
		const UStaticMeshComponent* C = It->GetStaticMeshComponent();
		if (C && C->GetStaticMesh() && !It->IsHidden() && C->GetStaticMesh()->GetPathName().Contains(TEXT("/Meshes/Ay/"))) { HiddenTerrain.Add(*It); }
	}
	bTerrainShown = true;

	// Duraklatılan anda havada kalan itici dumanı ve toz donup görünür: film boyunca gizlenir.
	FrozenFx.Reset();
	Attached.Add(Craft);
	for (AActor* A : Attached)
	{
		if (!A) { continue; }
		TInlineComponentArray<USceneComponent*> All(A);
		for (USceneComponent* S : All)
		{
			const bool bFx = S && (S->IsA<UFXSystemComponent>() || S->IsA<UInstancedStaticMeshComponent>());
			if (bFx && S->IsVisible()) { S->SetVisibility(false); FrozenFx.Add(S); }
		}
	}
	UE_LOG(LogA9Prologue, Display, TEXT("[A9] Prolog: %d efekt bileşeni gizlendi"), FrozenFx.Num());

	if (!MusicClip)
	{
		auto Snd = [](const FString& N) { return LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/_Project/Audio/A9/Prolog/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet); };
		MusicClip = Snd(TEXT("SW_A9_PR_Muzik"));
		VoiceClips.Reset();
		int32 Missing = MusicClip ? 0 : 1;
		for (int32 i = 1; i <= Lines().Num(); ++i) { USoundBase* S = Snd(FString::Printf(TEXT("SW_A9_PR_N%02d"), i)); VoiceClips.Add(S); Missing += S ? 0 : 1; }
		if (Missing > 0) { UE_LOG(LogA9Prologue, Warning, TEXT("[A9] Prolog: %d ses eksik, film altyazıyla sürer"), Missing); }
	}
	BuildSets();
	SavedView = PC->GetViewTarget();

	Widget = CreateWidget<UA9PrologueWidget>(PC, UA9PrologueWidget::StaticClass());
	if (Widget)
	{
		Widget->SetDirector(this);
		Widget->AddToViewport(80);
		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(Widget->TakeWidget());
		PC->FlushPressedKeys();
		PC->SetInputMode(Mode);
		PC->SetShowMouseCursor(false);
	}
	Time = 0.f; Fade = 1.f; SkipTime = -1.f; PromptUntil = 6.5f;
	bPlaying = true;
	++PlayCount;
	SyncAudio(true);
	UpdateSets();
	EnterAct(0);
	UE_LOG(LogA9Prologue, Display, TEXT("[A9] Prolog başladı (%s), arac=%s"), bReplay ? TEXT("tekrar") : TEXT("ilk açılış"), *CraftRoot.GetLocation().ToCompactString());
	return true;
}

void UA9PrologueDirector::Skip()
{
	if (!bPlaying || SkipTime >= 0.f || Time < 0.4f) { return; }
	SkipTime = 0.f;
	if (Music) { Music->FadeOut(0.7f, 0.f); }
	if (Voice) { Voice->FadeOut(0.4f, 0.f); }
}

void UA9PrologueDirector::Seek(float Seconds)
{
	if (!bPlaying) { return; }
	Time = FMath::Clamp(Seconds, 0.f, EndTime - 0.1f);
	SyncAudio(true);
}

void UA9PrologueDirector::UpdateVideo()
{
	const TArray<FA9PrologueClip>& L = Clips();
	int32 Want = -1, Next = -1;
	for (int32 i = 0; i < L.Num(); ++i)
	{
		if (Time >= L[i].Start && Time < L[i].End) { Want = i; }
		if (Next < 0 && L[i].Start > Time) { Next = i; }
	}
	auto Drop = [](TObjectPtr<UA9MediaSlot>& S) { if (S) { S->Close(); S = nullptr; } };
	if (Want != ClipIndex)
	{
		// Peş peşe iki klipte eskisi, yenisinin ilk karesi gelene kadar ekranda kalır: arada siyah kare olmaz.
		Drop(OldClip);
		OldClip = Clip;
		Clip = nullptr;
		ClipIndex = Want;
		if (Want < 0) { Drop(OldClip); }
		else
		{
			if (NextIndex == Want && NextClip) { Clip = NextClip; NextClip = nullptr; NextIndex = -1; }
			else
			{
				Clip = NewObject<UA9MediaSlot>(this);
				if (!Clip->Open(UA9FilmSubsystem::ClipFile(L[Want].No), L[Want].Offset + Time - L[Want].Start, false)) { Clip = nullptr; ++ClipMisses; }
			}
			if (Clip) { Clip->Play(); }
		}
	}
	// Sıradaki klip 4 sn önceden açılır (en çok iki kod çözücü birlikte).
	if (Next >= 0 && Next != NextIndex && L[Next].Start - Time < 4.f)
	{
		Drop(NextClip);
		NextIndex = Next;
		NextClip = NewObject<UA9MediaSlot>(this);
		if (!NextClip->Open(UA9FilmSubsystem::ClipFile(L[Next].No), L[Next].Offset, false)) { NextClip = nullptr; }
	}
	for (UA9MediaSlot* S : { Clip.Get(), NextClip.Get(), OldClip.Get() }) { if (S) { S->Update(); } }
	if (OldClip && Clip && Clip->HasPicture()) { Drop(OldClip); }
	// Video kareyi kapladığında 3B dünya çizilmez.
	const bool bShown = GetVideo() != nullptr;
	if (bShown != bVideoShown)
	{
		bVideoShown = bShown;
		if (UGameViewportClient* V = GetWorld()->GetGameViewport()) { V->bDisableWorldRendering = bShown; }
		UE_LOG(LogA9Prologue, Display, TEXT("[A9] Prolog t=%.2f: %s"), Time, bShown ? *FString::Printf(TEXT("video %d"), ClipIndex >= 0 ? L[ClipIndex].No : 0) : TEXT("oyun içi"));
	}
}

void UA9PrologueDirector::Finish(const TCHAR* Why)
{
	UWorld* World = GetWorld();
	const float At = Time;
	bPlaying = false;
	LeaveAct();
	for (TObjectPtr<UA9MediaSlot>* S : { &Clip, &NextClip, &OldClip }) { if (*S) { (*S)->Close(); *S = nullptr; } }
	bVideoShown = false;
	if (UGameViewportClient* V = World->GetGameViewport()) { V->bDisableWorldRendering = false; }
	if (Music) { Music->Stop(); Music = nullptr; }
	if (Voice) { Voice->Stop(); Voice = nullptr; }
	APlayerController* PC = World->GetFirstPlayerController();
	if (PC)
	{
		AActor* Back = SavedView.IsValid() ? SavedView.Get() : static_cast<AActor*>(PC->GetPawn());
		PC->SetViewTargetWithBlend(Back, 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
	}
	DestroySets();
	for (const TWeakObjectPtr<AActor>& A : HiddenTerrain) { if (A.IsValid()) { A->SetActorHiddenInGame(false); } }
	HiddenTerrain.Reset();
	for (const TWeakObjectPtr<USceneComponent>& S : FrozenFx) { if (S.IsValid()) { S->SetVisibility(true); } }
	FrozenFx.Reset();
	if (UA9EarthSubsystem* Earth = World->GetSubsystem<UA9EarthSubsystem>()) { Earth->ClearCinematic(); }
	if (Widget) { Widget->RemoveFromParent(); Widget = nullptr; }
	UGameplayStatics::SetGamePaused(World, bWasPaused);
	SetWatched(true);
	bool bSame = false;
	for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { bSame = It->GetActorTransform().Equals(CraftRoot, 0.01); break; }
	UE_LOG(LogA9Prologue, Display, TEXT("[A9] Prolog bitti (%s, t=%.2f), görüş %s, araç aynı=%d"), Why, At, PC && PC->GetViewTarget() == PC->GetPawn() ? TEXT("pilotta") : TEXT("DÖNMEDİ"), bSame ? 1 : 0);
	if (UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>()) { Menu->ShowMenu(false); }
	else if (PC) { PC->SetInputMode(FInputModeGameOnly()); }
}

void UA9PrologueDirector::Tick(float DeltaTime)
{
	if (!bPlaying) { return; }
	const float Dt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 1.f);
	Time += Dt;
	if (Widget && !Widget->HasKeyboardFocus() && !Widget->HasAnyUserFocus()) { Widget->SetKeyboardFocus(); }
	if (SkipTime >= 0.f)
	{
		SkipTime += Dt;
		Fade = FMath::Max(Fade, FMath::Clamp(SkipTime / 0.6f, 0.f, 1.f));
		if (SkipTime > 0.7f) { Finish(TEXT("atlandı")); return; }
	}
	else
	{
		// Açılış karanlığı, perde geçişlerinde kısa kararma, son plandan siyaha
		Fade = 1.f - Ramp(1.2f, 3.6f, Time);
		for (int32 i = 1; i < 5; ++i) { Fade = FMath::Max(Fade, 1.f - FMath::Clamp(FMath::Abs(Time - ActStart[i]) / 0.55f, 0.f, 1.f)); }
		Fade = FMath::Max(Fade, Ramp(88.4f, 90.4f, Time));
		if (Time >= EndTime) { Finish(TEXT("tamamlandı")); return; }
	}
	SyncAudio(false);
	UpdateVideo();
	UpdateSets();
	int32 Act = 0;
	while (Act < 4 && Time >= ActStart[Act + 1]) { ++Act; }
	if (Time < ActStart[5] && Act != CurrentAct) { EnterAct(Act); }
	if (Player)
	{
		const float Local = FMath::Clamp(Time - ActStart[Act], 0.f, ActStart[Act + 1] - ActStart[Act] - 0.04f);
		FMovieSceneSequencePlaybackParams P(Local, EUpdatePositionMethod::Jump);
		Player->SetPlaybackPosition(P);
	}
	// Duraklatılmış oyunda motor kamerayı yenilemez: film kendi yeniletir.
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->UpdateCamera(Dt); }
}
