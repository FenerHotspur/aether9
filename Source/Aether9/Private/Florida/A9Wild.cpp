#include "Florida/A9Wild.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Sky.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Wild, Log, All);

bool UA9Wild::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer); if (!Super::ShouldCreateSubsystem(Outer) || !W || !W->IsGameWorld()) { return false; }
	return W->GetOutermost()->GetName().Contains(TEXT("L_A9_Florida_3km"));
}
TStatId UA9Wild::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9Wild, STATGROUP_Tickables); }

USoundBase* UA9Wild::Sound(const FString& N)
{
	if (TObjectPtr<USoundBase>* S = Bank.Find(N)) { return S->Get(); }
	USoundBase* S = LoadObject<USoundBase>(nullptr, *(TEXT("/Game/Florida/Doga/Ses/SW_DG_") + N), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!S) { UE_LOG(LogA9Wild, Error, TEXT("[A9] EKSIK SES: SW_DG_%s"), *N); }
	Bank.Add(N, S); return S;
}

USoundAttenuation* UA9Wild::Range(double Full, double Fall, double Dull)
{
	USoundAttenuation* R = NewObject<USoundAttenuation>(this); FSoundAttenuationSettings& A = R->Attenuation; A.bAttenuate = A.bSpatialize = true; A.AttenuationShapeExtents = FVector(Full); A.FalloffDistance = static_cast<float>(Fall);
	A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.dBAttenuationAtMax = -50.f; A.bAttenuateWithLPF = true; A.LPFRadiusMin = static_cast<float>(Full); A.LPFRadiusMax = static_cast<float>(Fall); A.LPFFrequencyAtMin = 15000.f; A.LPFFrequencyAtMax = static_cast<float>(Dull);
	return R;
}

void UA9Wild::Say(const FString& N, const FVector& At, float Volume, float Pitch, USoundAttenuation* A)
{
	if (USoundBase* S = Sound(N)) { UGameplayStatics::PlaySoundAtLocation(this, S, At, FRotator::ZeroRotator, Volume, Pitch, 0.f, A); }
}

bool UA9Wild::Wet(const FVector& Ear, double Near, double Far, FVector& Out) const
{
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Yaban), false); double Best = 1.0e9;
	for (int32 i = 0; i < 14; ++i)
	{
		const double W = FMath::FRandRange(0.0, UE_TWO_PI), R = FMath::FRandRange(Near, Far); const FVector T(Ear.X + FMath::Cos(W) * R, Ear.Y + FMath::Sin(W) * R, 0.0); FHitResult H;
		if (!GetWorld()->LineTraceSingleByChannel(H, T + FVector(0, 0, 4000.0), T - FVector(0, 0, 3000.0), ECC_Pawn, Q)) { continue; }
		// deniz düzeyi 0: 1,1 m'den alçak zemin ıslak ot, sıfırın altı sudur (kıyısından öter)
		if (H.ImpactPoint.Z < 110.0 && H.ImpactPoint.Z > -260.0) { const double D = FMath::Abs(H.ImpactPoint.Z - 15.0); if (D < Best) { Best = D; Out = FVector(T.X, T.Y, FMath::Max(H.ImpactPoint.Z, 0.0) + 12.0); } }
	}
	return Best < 1.0e8;
}

void UA9Wild::Tick(float Dt)
{
	Super::Tick(Dt);
	UWorld* W = GetWorld(); const APlayerController* PC = W->GetFirstPlayerController(); const APlayerCameraManager* Cam = PC ? PC->PlayerCameraManager.Get() : nullptr; const AA9Sky* Sky = AA9Sky::Get(W); if (!Cam || !Sky || W->GetTimeSeconds() < 3.0) { return; }
	if (!Small) { Small = Range(300.0, 9000.0, 1800.0); Big = Range(2500.0, 42000.0, 900.0); Vast = Range(60000.0, 400000.0, 500.0); }
	const FVector Ear = Cam->GetCameraLocation(); const UA9Ears* Ears = UA9Ears::Get(this); const float Calm = Ears ? Ears->Calm() : 1.f, Open = Ears ? FMath::Lerp(0.25f, 1.f, FMath::SmoothStep(0.05f, 0.6f, Ears->Open())) * Ears->Shell : 1.f;
	const float Dark = Sky->Night(), Up = static_cast<float>(Sky->SunHeight()), Hot = Sky->Celsius(); const double Hour = Sky->Hour;

	// Cırcır böceği: iki ayrı yönde, ot arasında; soğukta susar.
	for (int32 i = 0; i < 2; ++i)
	{
		if (!Cricket[i])
		{
			USoundWave* S = Cast<USoundWave>(Sound(TEXT("Circir"))); if (!S) { break; } S->bLooping = true; UAudioComponent* C = NewObject<UAudioComponent>(W->GetWorldSettings()); C->bAutoDestroy = false; C->bAllowSpatialization = true; C->AttenuationSettings = Small; C->SetSound(S); C->SetPitchMultiplier(i ? 1.04f : 0.97f); C->SetVolumeMultiplier(0.001f); C->RegisterComponentWithWorld(W); C->SetWorldLocation(Ear + FVector(i ? 900.0 : -1100.0, i ? 1300.0 : -700.0, -140.0)); C->Play(i * 7.3f); Cricket[i] = C;
		}
		if (FVector::Dist2D(Cricket[i]->GetComponentLocation(), Ear) > 3200.0) { const double A = FMath::FRandRange(0.0, UE_TWO_PI); Cricket[i]->SetWorldLocation(Ear + FVector(FMath::Cos(A) * 1700.0, FMath::Sin(A) * 1700.0, -140.0)); }
		Cricket[i]->SetVolumeMultiplier(FMath::Max(0.001f, 0.55f * Dark * Calm * Open * FMath::Clamp((Hot - 12.f) / 10.f, 0.f, 1.f)));
	}

	// Kurbağalar: her birinin kendi yeri, perdesi ve temposu var. Oyuncu 7 m'ye girince o kurbağa susar, uzaklaşınca yeniden başlar.
	if ((SeekIn -= Dt) <= 0.f)
	{
		SeekIn = 2.5f; Frog.RemoveAll([&](const FFrog& F) { return FVector::Dist2D(F.At, Ear) > 9500.0; });
		FVector P; if (Dark > 0.35f && Frog.Num() < 9 && Wet(Ear, 900.0, 6500.0, P)) { FFrog F; F.At = P; F.Kind = FMath::FRand() < 0.28f ? 1 : 0; F.Pitch = FMath::FRandRange(0.93f, 1.08f); F.Beat = F.Kind ? FMath::FRandRange(3.5f, 9.f) : FMath::FRandRange(2.3f, 3.1f); F.In = FMath::FRandRange(0.2f, 3.f); Frog.Add(F); }
	}
	Shy = Calm > 0.8f ? FMath::Min(Shy + Dt * 0.25f, 1.f) : 0.f;
	if (Dark > 0.2f) { for (FFrog& F : Frog)
	{
		if ((F.In -= Dt) > 0.f) { continue; } F.In = F.Beat * FMath::FRandRange(0.95f, 1.12f); if (Shy < 0.9f || FVector::Dist(F.At, Ear) < 700.0) { F.In += FMath::FRandRange(3.f, 7.f); continue; }
		if (FMath::FRand() < 0.10f) { F.In += FMath::FRandRange(4.f, 12.f); }      // ara verir
		Say(F.Kind ? FString::Printf(TEXT("DomuzKurbaga_%d"), FMath::RandRange(1, 3)) : FString::Printf(TEXT("AgacKurbaga_%d"), FMath::RandRange(1, 4)), F.At, (F.Kind ? 0.85f : 0.60f) * Open * Dark, F.Pitch, Small); ++Told[F.Kind];
	} }

	// Timsah: gün doğarken, suyun kıyısından, uzaktan. Seyrektir; o yıllarda azdı.
	if ((GatorIn -= Dt) <= 0.f) { GatorIn = FMath::FRandRange(150.f, 320.f); if (Hour > 4.8 && Hour < 8.5 && Up > -10.f && Calm > 0.8f && Call(TEXT("timsah"))) { ++Told[2]; } }
	// Balık kartalı: gündüz, suyun üstünde yükseklerde.
	if ((OspreyIn -= Dt) <= 0.f) { OspreyIn = FMath::FRandRange(70.f, 170.f); if (Up > 6.f && Calm > 0.7f && Call(TEXT("kartal"))) { ++Told[3]; } }
	// Uzak gök: temmuzda ikindi sıcağında karanın üstünde. Yağmur sistemi henüz yok; yalnız uzaktan duyulur.
	if ((ThunderIn -= Dt) <= 0.f) { ThunderIn = FMath::FRandRange(110.f, 260.f); if (Hour > 14.5 && Hour < 20.5 && Hot > 28.f) { Call(TEXT("gok")); } }
}

bool UA9Wild::Call(const FString& Who)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager || !Small) { return false; }
	const FVector Ear = PC->PlayerCameraManager->GetCameraLocation(); const UA9Ears* Ears = UA9Ears::Get(this); const float Open = Ears ? FMath::Lerp(0.25f, 1.f, FMath::SmoothStep(0.05f, 0.6f, Ears->Open())) * Ears->Shell : 1.f; FVector P;
	if (Who == TEXT("timsah")) { if (!Wet(Ear, 9000.0, 26000.0, P)) { return false; } Say(FString::Printf(TEXT("Timsah_%d"), FMath::RandRange(1, 3)), P, 1.f * Open, FMath::FRandRange(0.94f, 1.03f), Big); }
	else if (Who == TEXT("kartal")) { if (!Wet(Ear, 3000.0, 16000.0, P)) { return false; } P.Z += FMath::FRandRange(2500.0, 4500.0); Say(FString::Printf(TEXT("Kartal_%d"), FMath::RandRange(1, 3)), P, 0.7f * Open, FMath::FRandRange(0.96f, 1.04f), Big); }
	else if (Who == TEXT("gok")) { P = Ear + FVector(-FMath::FRandRange(180000.0, 320000.0), FMath::FRandRange(-150000.0, 150000.0), 90000.0); Say(FString::Printf(TEXT("Gok_%d"), FMath::RandRange(1, 2)), P, 1.f * Open, FMath::FRandRange(0.9f, 1.02f), Vast); }
	else { return false; }
	UE_LOG(LogA9Wild, Display, TEXT("[A9] YABAN %s: %.0f m uzakta"), *Who, FVector::Dist(P, Ear) * 0.01); return true;
}

void UA9Wild::Clap(double Metres)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager || !Vast) { return; } const UA9Ears* Ears = UA9Ears::Get(this); const float Open = Ears ? FMath::Lerp(0.25f, 1.f, FMath::SmoothStep(0.05f, 0.6f, Ears->Open())) : 1.f;
	const double A = FMath::FRandRange(0.0, 2.0 * UE_DOUBLE_PI); const FVector P = PC->PlayerCameraManager->GetCameraLocation() + FVector(FMath::Cos(A), FMath::Sin(A), 0.35) * FMath::Min(Metres * 100.0 * 0.4, 300000.0); const float Near = static_cast<float>(FMath::Clamp((9000.0 - Metres) / 6500.0, 0.0, 1.0));
	ThunderIn = FMath::FRandRange(110.f, 260.f); Say(FString::Printf(TEXT("Gok_%d"), FMath::RandRange(1, 2)), P, FMath::Lerp(0.55f, 1.3f, Near) * Open, FMath::Lerp(0.88f, 1.05f, Near), Vast);
}

FString UA9Wild::State() const { return FString::Printf(TEXT("YABAN kurbaga %d, oten agac %d domuz %d, timsah %d, kartal %d, sakin %.2f"), Frog.Num(), Told[0], Told[1], Told[2], Told[3], Shy); }

static FAutoConsoleCommandWithWorldAndArgs GWild(TEXT("a9.Yaban"), TEXT("Yaban sesi: a9.Yaban durum | timsah | kartal | gok"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	UA9Wild* G = W ? W->GetSubsystem<UA9Wild>() : nullptr; if (!G) { return; }
	if (A.Num() && A[0] != TEXT("durum")) { G->Call(A[0]); } UE_LOG(LogA9Wild, Display, TEXT("[A9] %s"), *G->State());
}));
