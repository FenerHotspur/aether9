#include "Florida/A9TownVoice.h"

#include "Components/AudioComponent.h"
#include "Components/SceneComponent.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Sky.h"
#include "HAL/IConsoleManager.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9TownVoice, Log, All);

AA9TownVoice::AA9TownVoice()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickInterval = 0.1f;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Kok"));
}

void AA9TownVoice::BeginPlay()
{
	Super::BeginPlay();
	for (int32 I = 0; I < Voices.Num(); ++I)
	{
		const FA9Voice& V = Voices[I];
		USoundAttenuation* N = NewObject<USoundAttenuation>(this); FSoundAttenuationSettings& A = N->Attenuation;
		A.bAttenuate = A.bSpatialize = true; A.AttenuationShapeExtents = FVector(120.f); A.FalloffDistance = V.Range;
		A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.dBAttenuationAtMax = -46.f;
		A.bAttenuateWithLPF = true; A.LPFRadiusMin = V.Range * 0.25f; A.LPFRadiusMax = V.Range; A.LPFFrequencyAtMin = 20000.f; A.LPFFrequencyAtMax = 2600.f;      // hava uzaktaki tizi yutar
		A.bEnableOcclusion = true; A.OcclusionTraceChannel = ECC_Visibility; A.bUseComplexCollisionForOcclusion = true; A.OcclusionLowPassFilterFrequency = 1400.f; A.OcclusionVolumeAttenuation = 0.55f; A.OcclusionInterpolationTime = 0.5f;
		Reach.Add(N); Loops.Add(nullptr); Struck.Add(0); Wait.Add(FMath::FRandRange(2.f, 9.f));
		if (V.Waves.Num() == 0 || !V.Waves[0]) { UE_LOG(LogA9TownVoice, Error, TEXT("[A9] KASABA SESI EKSIK: %d %s"), I, *V.Kind.ToString()); continue; }
		if (V.Kind != TEXT("Surekli") && V.Kind != TEXT("Gece")) { continue; }
		V.Waves[0]->bLooping = true;
		UAudioComponent* C = NewObject<UAudioComponent>(this);
		C->bAutoDestroy = false; C->SetupAttachment(RootComponent); C->SetWorldLocation(V.At); C->AttenuationSettings = N; C->SetSound(V.Waves[0]); C->SetVolumeMultiplier(V.Kind == TEXT("Gece") ? 0.f : V.Level); C->RegisterComponent();
		C->Play(FMath::FRandRange(0.f, 6.f)); Loops[I] = C;
	}
}

void AA9TownVoice::Strike(int32 I, float Level, float Pitch)
{
	const FA9Voice& V = Voices[I]; if (V.Waves.Num() == 0) { return; }
	if (USoundWave* W = V.Waves[Struck[I]++ % V.Waves.Num()]) { if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(W, V.At, V.Level * Level, Pitch, V.Kind == TEXT("Saat") ? 0.35f : 0.f, Reach[I]); } else { UGameplayStatics::PlaySoundAtLocation(this, W, V.At, FRotator::ZeroRotator, V.Level * Level, Pitch, 0.f, Reach[I]); } }
}

void AA9TownVoice::Tick(float Dt)
{
	Super::Tick(Dt);
	const AA9Sky* Sky = AA9Sky::Get(GetWorld()); if (!Sky) { return; }
	const float Wind = Sky->WindSpeed(), Night = Sky->Night();
	const int32 Hour = FMath::FloorToInt32(Sky->Hour) % 24;
	if (LastHour < 0) { LastHour = Hour; }
	// Çan yalnız akan saatte, bir saat dolunca çalar; konsol ya da uyku saati atlatırsa susar. Gece komşular uyur.
	if (Hour != LastHour) { const bool bFlowed = Hour == (LastHour + 1) % 24 && FMath::Frac(Sky->Hour) < 0.05; LastHour = Hour; if (bFlowed && Hour >= 7 && Hour <= 21) { Toll = Hour % 12 == 0 ? 12 : Hour % 12; TollIn = 0.f; } }
	TollIn -= Dt; const bool bToll = Toll > 0 && TollIn <= 0.f; if (bToll) { --Toll; TollIn = 2.6f; }
	for (int32 I = 0; I < Voices.Num(); ++I)
	{
		const FA9Voice& V = Voices[I];
		if (V.Kind == TEXT("Gece") && Loops[I]) { Loops[I]->SetVolumeMultiplier(V.Level * FMath::SmoothStep(0.25f, 0.6f, Night)); }
		else if (V.Kind == TEXT("Saat")) { if (bToll) { Strike(I, 1.f, 1.f); } }
		else if (V.Kind == TEXT("Ruzgar"))
		{
			if ((Wait[I] -= Dt) > 0.f) { continue; }
			const float K = FMath::Clamp((Wind - 1.2f) / 5.f, 0.f, 1.f);      // 1,2 m/s altında ip sallanmaz
			if (K > 0.f) { Strike(I, 0.35f + 0.65f * K * FMath::FRandRange(0.7f, 1.f), FMath::FRandRange(0.97f, 1.03f)); }
			Wait[I] = FMath::FRand() < 0.35f + 0.3f * K ? FMath::FRandRange(0.5f, 1.4f) : FMath::FRandRange(4.f, 14.f) / FMath::Max(0.35f, K);
		}
		else if (V.Kind == TEXT("Sicak"))
		{
			if ((Wait[I] -= Dt) > 0.f) { continue; }
			const float H = Sky->Hour, K = FMath::Max(FMath::Exp(-FMath::Square((H - 9.f) / 2.f)), FMath::Exp(-FMath::Square((H - 19.f) / 1.8f)));      // sac en çok sabah ısınırken ve akşam soğurken oynar
			if (K > 0.1f) { Strike(I, 0.5f + 0.5f * K, FMath::FRandRange(0.9f, 1.08f)); }
			Wait[I] = FMath::FRandRange(14.f, 40.f) / FMath::Max(0.3f, K);
		}
	}
}

FString AA9TownVoice::Report() const
{
	int32 Live = 0, Hits = 0; for (const TObjectPtr<UAudioComponent>& C : Loops) { Live += C && C->IsPlaying(); } for (int32 N : Struck) { Hits += N; }
	return FString::Printf(TEXT("KASABA SESI: %d kaynak, %d surekli caliyor, %d vurus, can kalan %d"), Voices.Num(), Live, Hits, Toll);
}

static FAutoConsoleCommandWithWorldAndArgs GTownVoice(TEXT("a9.EskiSes"), TEXT("Eski sehrin sesleri: durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* W)
{
	for (TActorIterator<AA9TownVoice> It(W); It; ++It) { UE_LOG(LogA9TownVoice, Display, TEXT("[A9] %s"), *It->Report()); }
}));
