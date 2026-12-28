#include "Florida/A9Ears.h"
#include "Gamepad/A9Gamepad.h"
#include "Florida/A9Birds.h"

#include "AudioMixerBlueprintLibrary.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Async/Async.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/GameViewportClient.h"
#include "ImageCore.h"
#include "ImageUtils.h"
#include "UnrealClient.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/ReverbEffect.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "TimerManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Ears, Log, All);

namespace A9EarsHere
{
	constexpr float Speed = 34300.f, Reach = 12000.f;      // cm/s, cm
	const FName Tag(TEXT("A9Kulak"));
}

UA9Ears* UA9Ears::Get(const UObject* Context) { const UWorld* W = Context ? Context->GetWorld() : nullptr; return W ? W->GetSubsystem<UA9Ears>() : nullptr; }

bool UA9Ears::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return W && W->IsGameWorld() && W->GetOutermost()->GetName().Contains(TEXT("/Game/Florida/")) && Super::ShouldCreateSubsystem(Outer);
}

TStatId UA9Ears::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9Ears, STATGROUP_Tickables); }

void UA9Ears::Deinitialize()
{
	if (GetWorld()) { UGameplayStatics::DeactivateReverbEffect(this, A9EarsHere::Tag); }
	Super::Deinitialize();
}

void UA9Ears::Make()
{
	if (Close) { return; }
	auto New = [this](float Core, float Fall, float WetNear, float WetFar)
	{
		USoundAttenuation* N = NewObject<USoundAttenuation>(this); FSoundAttenuationSettings& A = N->Attenuation;
		A.bAttenuate = A.bSpatialize = true; A.AttenuationShapeExtents = FVector(Core); A.FalloffDistance = Fall; A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.dBAttenuationAtMax = -48.f;
		A.bAttenuateWithLPF = true; A.LPFRadiusMin = Fall * 0.12f; A.LPFRadiusMax = Fall; A.LPFFrequencyAtMin = 20000.f; A.LPFFrequencyAtMax = 2200.f;      // hava tizi yutar
		A.bEnableReverbSend = true; A.ReverbSendMethod = EReverbSendMethod::Linear; A.ReverbWetLevelMin = WetNear; A.ReverbWetLevelMax = WetFar; A.ReverbDistanceMin = Core; A.ReverbDistanceMax = FMath::Min(Fall, 2500.f);
		A.bEnableOcclusion = false;      // engeli Strike kendi ölçer: motorun ışını kapının kendi kanadına takılıp her kapıyı boğuyordu
		return N;
	};
	Close = New(160.f, 4200.f, 0.30f, 0.90f); Wide = New(300.f, 30000.f, 0.35f, 1.f);
	Wall = New(100.f, 1000.f, 0.5f, 0.5f); { FSoundAttenuationSettings& A = Wall->Attenuation; A.bAttenuate = false; A.bAttenuateWithLPF = false; }      // yansımanın gücü ve tizi yolundan hesaplanır
	Mine = New(100.f, 1000.f, 0.7f, 0.7f); { FSoundAttenuationSettings& A = Mine->Attenuation; A.bAttenuate = A.bSpatialize = A.bAttenuateWithLPF = false; }
}

FVector UA9Ears::Ear() const
{
	const APlayerController* P = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	return P && P->PlayerCameraManager ? P->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
}

/** 0-7 yanlar, 8-11 yukarı çapraz, 12 yukarı, 13 aşağı. */
FVector UA9Ears::Way(int32 i)
{
	if (i < 8) { return FRotator(3.0, i * 45.0, 0.0).Vector(); }
	if (i < 12) { return FRotator(48.0, (i - 8) * 90.0 + 45.0, 0.0).Vector(); }
	return i == 12 ? FVector::UpVector : FVector::DownVector;
}

/** Yüzeyin sesi yutan payı. Yaprak ve ot yutar, tuğla ve sac geri yollar (oda akustiği tablolarındaki orta bant değerlerine yakın). */
float UA9Ears::SoakOf(const UPrimitiveComponent* C)
{
	if (!C) { return 1.f; }
	const UStaticMeshComponent* M = Cast<UStaticMeshComponent>(C);
	if (!M || !M->GetStaticMesh()) { return 0.35f; }      // arazi
	const FString N = M->GetStaticMesh()->GetName();
	for (const TCHAR* K : { TEXT("Agac"), TEXT("Tree"), TEXT("Palm"), TEXT("Bush"), TEXT("Plant"), TEXT("Grass"), TEXT("Foliage"), TEXT("Oak"), TEXT("Cali") }) { if (N.Contains(K)) { return 0.75f; } }
	return 0.08f;
}

FVector2f UA9Ears::Soil(const FVector& At)
{
	constexpr int32 Side1 = 2016;      // Tools/a9_es_ses_zemin.py ile aynı kare: köşe (-700, -1316) m, 1 m aralık
	if (!bGround)
	{
		bGround = true;
		if (GetWorld()->GetOutermost()->GetName().Contains(TEXT("EskiSehir")) && (!FFileHelper::LoadFileToArray(Ground, *(FPaths::ProjectContentDir() + TEXT("Data/A9_ES_Zemin.bin"))) || Ground.Num() != Side1 * Side1)) { Ground.Reset(); UE_LOG(LogA9Ears, Error, TEXT("[A9] EKSIK VERI A9_ES_Zemin.bin")); }
	}
	const int32 X = FMath::FloorToInt32(At.X * 0.01 + 700.0), Y = FMath::FloorToInt32(At.Y * 0.01 + 1316.0);
	if (!Ground.Num() || X < 0 || Y < 0 || X >= Side1 || Y >= Side1) { return FVector2f::ZeroVector; }
	const uint8 B = Ground[Y * Side1 + X]; return FVector2f((B >> 4) / 15.f, (B & 15) / 15.f);
}

void UA9Ears::Tick(float Dt)
{
	Super::Tick(Dt);
	Make();
	if (!Reel.IsEmpty()) { const double T = FPlatformTime::Seconds() - ReelAt; if (T >= ReelNext && !FScreenshotRequest::IsScreenshotRequested()) { ReelNext = FMath::Max(ReelNext + 1.0 / 15.0, T); FScreenshotRequest::RequestScreenshot(TEXT("A9Film"), false, false); } }
	if (Quiet > 0.f) { Quiet -= Dt; } else { CalmNow = FMath::Min(1.f, CalmNow + Dt / 14.f); }      // tehlike geçince önce biri, sonra hepsi
	if ((Beat -= Dt) > 0.f) { return; }
	Beat = 0.05f;
	const FVector E = Ear(); if (E.IsZero()) { return; }
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Kulak), true); if (const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0)) { Q.AddIgnoredActor(P); TArray<AActor*> On; P->GetAttachedActors(On); Q.AddIgnoredActors(On); }
	for (int32 k = 0; k < 2; ++k)
	{
		FRay& R = Ray[Next]; FHitResult H;
		R.bHit = GetWorld()->LineTraceSingleByChannel(H, E, E + Way(Next) * A9EarsHere::Reach, ECC_Visibility, Q);
		R.Far = R.bHit ? FMath::Max(H.Distance, 20.f) : A9EarsHere::Reach; R.At = H.ImpactPoint; R.Normal = H.ImpactNormal; R.Soak = R.bHit ? SoakOf(H.GetComponent()) : 1.f;
		Next = (Next + 1) % Rays;
	}
	if (!bOff) { Room(); }
}

void UA9Ears::Room()
{
	static const float Heavy[Rays] = { .5f, .5f, .5f, .5f, .5f, .5f, .5f, .5f, 1.f, 1.f, 1.f, 1.f, 2.5f, 0.f };
	float Sky = 0.f, All = 0.f, Path = 0.f, Soak = 0.f;
	for (int32 i = 0; i < Rays; ++i)
	{
		All += Heavy[i]; Sky += Heavy[i] * FMath::SmoothStep(600.f, 2500.f, Ray[i].Far);
		Path += FMath::Min(Ray[i].Far, 6000.f); Soak += FMath::Lerp(Ray[i].Soak, 1.f, FMath::SmoothStep(3000.f, 9000.f, Ray[i].Far));      // uzak duvar odanın değil, yansımanın işidir
	}
	OpenNow = FMath::FInterpTo(OpenNow, Sky / All, 0.05f, 4.f);
	const float L = Path / Rays * 0.01f, A = FMath::Clamp(Soak / Rays + 0.04f, 0.05f, 0.97f);
	Decay = FMath::FInterpTo(Decay, FMath::Clamp(0.0403f * L / -FMath::Loge(1.f - A), 0.15f, 1.5f), 0.05f, 3.f);
	Wet = FMath::FInterpTo(Wet, FMath::Lerp(0.55f, 0.05f, OpenNow), 0.05f, 3.f);
	if ((Turn -= 0.05f) > 0.f || (FMath::Abs(Decay - SetDecay) < 0.12f * SetDecay && FMath::Abs(Wet - SetWet) < 0.05f)) { return; }
	Turn = 0.4f; SetDecay = Decay; SetWet = Wet; Side ^= 1;
	UReverbEffect* E = Air[Side] = NewObject<UReverbEffect>(this);
	E->DecayTime = Decay; E->DecayHFRatio = FMath::Clamp(1.05f - A, 0.3f, 0.85f); E->Gain = 0.32f; E->GainHF = 0.75f; E->Density = 0.9f; E->Diffusion = 0.88f;
	E->ReflectionsGain = 0.4f; E->ReflectionsDelay = FMath::Clamp(L * 0.01f / 3.43f, 0.002f, 0.08f); E->LateGain = 0.9f; E->LateDelay = FMath::Clamp(L * 0.01f / 1.7f, 0.004f, 0.08f);
	UGameplayStatics::ActivateReverbEffect(this, E, A9EarsHere::Tag, 0.5f, Wet, 0.4f);      // evin kendi odaları (öncelik 1) önce gelir
}

void UA9Ears::Later(USoundBase* S, const FVector& At, float Volume, float Pitch, float Wait, float Cut, USoundAttenuation* A)
{
	auto Go = [this, Snd = TWeakObjectPtr<USoundBase>(S), At, Volume, Pitch, Cut, Fall = TWeakObjectPtr<USoundAttenuation>(A)]()
	{
		if (!Snd.IsValid()) { return; }
		if (UAudioComponent* C = UGameplayStatics::SpawnSoundAtLocation(this, Snd.Get(), At, FRotator::ZeroRotator, Volume, Pitch, 0.f, Fall.Get())) { if (Cut > 0.f) { C->SetLowPassFilterEnabled(true); C->SetLowPassFilterFrequency(Cut); } }
	};
	if (Wait < 0.012f) { Go(); return; }
	FTimerHandle H; GetWorld()->GetTimerManager().SetTimer(H, FTimerDelegate::CreateWeakLambda(this, MoveTemp(Go)), Wait, false);
}

void UA9Ears::Strike(USoundBase* S, const FVector& At, float Volume, float Pitch, float Loud, USoundAttenuation* Reach)
{
	if (!S) { return; }
	Make();
	if (bOff) { UGameplayStatics::PlaySoundAtLocation(this, S, At, FRotator::ZeroRotator, Volume, Pitch, 0.f, Reach ? Reach : Loud > 0.55f ? Wide.Get() : Close.Get()); return; }
	const float D = static_cast<float>(FVector::Dist(At, Ear()));
	if (D < 150.f && !Reach) { A9Gamepad::Kick(this, 0.42f * FMath::Clamp(Volume, 0.f, 1.f) * (1.f - 0.4f * D / 150.f), Loud > 0.2f ? 0.09f : 0.045f, Loud > 0.2f); }      // kol boyunda dokunulan şey elde de duyulur; şiddeti Seçenekler'deki titreşim ayarına bağlıdır
	// Arada duvar varsa ses boğuk gelir. Kol boyundaki şeyle kulak arasında duvar olmaz.
	float Cut = 0.f;
	if (!Reach && D > 350.f)
	{
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9KulakDuvar), true); if (const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0)) { Q.AddIgnoredActor(P); }
		FHitResult H; if (GetWorld()->LineTraceSingleByChannel(H, Ear(), At, ECC_Visibility, Q) && H.Distance < D - 90.f) { Cut = 1100.f; Volume *= 0.5f; }
	}
	Later(S, At, Volume, Pitch, D / A9EarsHere::Speed, Cut, Reach ? Reach : Loud > 0.55f ? Wide.Get() : Close.Get());
	// Ağır vuruşun alt sesi yönsüzdür ve uzağa gitmez; korna ile çan vuruş değildir.
	if (Loud > 0.2f && Loud < 0.8f && Reach == nullptr && D < 900.f) { if (USoundBase* Low = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Florida/Araclar/Ses/SW_FL_Alt_%d"), FMath::RandRange(1, 3)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, Low, Volume * Loud * 0.7f * (1.f - D / 900.f), FMath::FRandRange(0.92f, 1.08f)); } }
	Echo(S, At, Volume, Pitch, Loud);
}

void UA9Ears::Self(USoundBase* S, float Volume, float Pitch)
{
	if (!S) { return; }
	Make(); UGameplayStatics::PlaySoundAtLocation(this, S, Ear(), FRotator::ZeroRotator, Volume, Pitch, 0.f, Mine);
}

void UA9Ears::Echo(USoundBase* S, const FVector& At, float Volume, float Pitch, float Loud)
{
	if (!S || Loud <= 0.f || bOff) { return; }
	Make();
	const FVector E = Ear(); const float D = static_cast<float>(FVector::Dist(At, E));
	if (Loud > 0.35f) { AA9Birds::Scare(this, At, 2500.f + 16000.f * Loud * Loud); }      // kuşlar da duyar
	if (Loud > 0.4f && D < 6000.f) { CalmNow = FMath::Min(CalmNow, 1.f - Loud * FMath::Clamp(1.f - D / 6000.f, 0.f, 1.f)); Quiet = FMath::Max(Quiet, 2.f + 5.f * Loud); }
	if (OpenNow < 0.25f) { return; }      // kapalı yerde yansımaları odanın yankısı taşır
	struct FBack { float Wait, Gain, Cut; int32 i; }; TArray<FBack, TInlineAllocator<8>> Back;
	for (int32 i = 0; i < 8; ++i)
	{
		const FRay& R = Ray[i]; if (!R.bHit || R.Soak > 0.3f || R.Normal.Z > 0.5) { continue; }
		const float Way1 = static_cast<float>(FVector::Dist(At, R.At) + FVector::Dist(R.At, E)), Wait = (Way1 - D) / A9EarsHere::Speed;
		if (Wait < 0.03f || Wait > 0.7f) { continue; }      // 30 ms'den erkeni kulak ayrı duymaz
		Back.Add({ Wait + D / A9EarsHere::Speed, Volume * Loud * (1.f - R.Soak) * FMath::Clamp(700.f / Way1, 0.02f, 0.5f) * FMath::Lerp(0.35f, 1.f, Shell), FMath::Clamp(9000.f - Way1 * 0.7f, 1500.f, 7000.f) * FMath::Lerp(0.35f, 1.f, Shell), i });
	}
	Back.Sort([](const FBack& A, const FBack& B) { return A.Gain > B.Gain; });
	TArray<int32, TInlineAllocator<3>> Used; Last.Reset();
	for (const FBack& B : Back)
	{
		if (Used.Num() >= 3 || B.Gain < 0.012f) { break; }
		if (Used.ContainsByPredicate([&](int32 u) { const int32 d = FMath::Abs(u - B.i); return FMath::Min(d, 8 - d) < 2; })) { continue; }      // yan yana iki ışın aynı duvardır
		Used.Add(B.i); ++Echoes; Later(S, Ray[B.i].At, B.Gain, Pitch, B.Wait, B.Cut, Wall);
		Last += FString::Printf(TEXT(" [%.0f m %.0f ms %.1f dB %.0f Hz]"), Ray[B.i].Far * 0.01f, B.Wait * 1000.f, 20.f * FMath::LogX(10.f, B.Gain / FMath::Max(Volume, 0.01f)), B.Cut);
	}
	if (Told++ < 60) { UE_LOG(LogA9Ears, Display, TEXT("[A9] YANSIMA %s:%s"), *S->GetName(), Last.IsEmpty() ? TEXT(" yakinda duvar yok") : *Last); }
}

void UA9Ears::Off(bool b)
{
	bOff = b; if (b) { UGameplayStatics::DeactivateReverbEffect(this, A9EarsHere::Tag); } SetDecay = SetWet = -1.f; Turn = 0.f; CalmNow = 1.f; Quiet = 0.f;
}

void UA9Ears::Film(const FString& Name)
{
	const FString Dir = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()) + TEXT("Ses/");
	if (Name.IsEmpty())
	{
		if (Reel.IsEmpty()) { return; }
		UAudioMixerBlueprintLibrary::StopRecordingOutput(this, EAudioRecordingExportType::WavFile, Reel, Dir); UGameViewportClient::OnScreenshotCaptured().Remove(Shutter); Reel.Reset(); return;
	}
	Reel = Name; ReelNext = 0.0;
	Shutter = UGameViewportClient::OnScreenshotCaptured().AddWeakLambda(this, [this, Dir](int32 X, int32 Y, const TArray<FColor>& C)
	{
		if (Reel.IsEmpty()) { return; }
		const FString To = FString::Printf(TEXT("%s%s_%07d.jpg"), *Dir, *Reel, FMath::RoundToInt32((FPlatformTime::Seconds() - ReelAt) * 1000.0));
		Async(EAsyncExecution::ThreadPool, [To, X, Y, Px = C]() { FImageUtils::SaveImageByExtension(*To, FImageView(Px.GetData(), X, Y), 82); });
	});
	UAudioMixerBlueprintLibrary::StartRecordingOutput(this, 120.f); ReelAt = FPlatformTime::Seconds();
}

FString UA9Ears::State() const
{
	int32 Hits = 0; for (const FRay& R : Ray) { Hits += R.bHit; }
	return FString::Printf(TEXT("KULAK aciklik %.2f yanki %.2f sn guc %.2f | duvar %d/14 | canlilar %.2f | yansima %d | kabuk %.2f"), OpenNow, Decay, Wet, Hits, CalmNow, Echoes, Shell);
}

static FAutoConsoleCommandWithWorldAndArgs GA9Ears(TEXT("a9.Kulak"), TEXT("Sesin mekandaki durumu: a9.Kulak | vur (korna) | kayit | bitir <ad>"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	UA9Ears* E = W ? W->GetSubsystem<UA9Ears>() : nullptr; if (!E) { return; }
	const FString K = A.Num() ? A[0] : FString();
	if (K == TEXT("kayit")) { UAudioMixerBlueprintLibrary::StartRecordingOutput(W, 60.f); }      // karışım ölçülsün diye (ses dersi, kural 10)
	else if (K == TEXT("bitir")) { UAudioMixerBlueprintLibrary::StopRecordingOutput(W, EAudioRecordingExportType::WavFile, A.Num() > 1 ? A[1] : FString(TEXT("A9_Ses")), FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()) + TEXT("Ses/")); }
	else if (K == TEXT("kapat")) { E->Off(true); }
	else if (K == TEXT("ac")) { E->Off(false); }
	else if (K == TEXT("film")) { E->Film(A.Num() > 1 ? A[1] : FString()); }
	else if (K == TEXT("vur"))
	{
		const APlayerController* P = W->GetFirstPlayerController(); if (!P || !P->PlayerCameraManager) { return; }
		E->Strike(LoadObject<USoundBase>(nullptr, TEXT("/Game/Florida/Kamyonet/Ses/SW_MP_KapiKapa")), P->PlayerCameraManager->GetCameraLocation() + P->PlayerCameraManager->GetCameraRotation().Vector() * 150.0, 1.f, 1.f, 1.f);
	}
	UE_LOG(LogA9Ears, Display, TEXT("[A9] %s"), *E->State());
}));
