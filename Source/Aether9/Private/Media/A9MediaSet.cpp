// A9MediaSet.cpp

#include "Media/A9MediaSet.h"
#include "Media/A9Papers.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Florida/A9CabEffect.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"
#include "UI/A9Subtitle.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Media, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarDay(TEXT("a9.MedyaGun"), 0, TEXT("Yayınların günü, YYYYMMDD. 0: oyunun kendi günü (16 Temmuz 1969)."));
	enum { Body, Needle, Knob, VolKnob, MeterNeedle, Screen, PartCount };
	constexpr double Gap = 1.6;                                                // iki parça arası, s
	int32 GNews = 1;
	TMap<int32, FString> GNewsText;
	FString Sound(const A9Media::FStation& S, int32 i)
	{
		const A9Media::FShow& W = S.Shows[i];
		if (W.Kind == TEXT('H')) { return FString::Printf(TEXT("/Game/Florida/Radyo/SW_FR_Haber_%d.SW_FR_Haber_%d"), GNews, GNews); }
		if (W.Kind == TEXT('M') && W.Asset.StartsWith(TEXT("/"))) { return W.Asset + TEXT(".") + FPaths::GetBaseFilename(W.Asset); }      // yeni üssün parçaları kendi klasöründe
		if ((S.Id == TEXT("Calvin") || S.Id == TEXT("Wes")) && W.Kind == TEXT('S')) { return FString::Printf(TEXT("/Game/Florida/Radyo/SW_FR_%s_%d.SW_FR_%s_%d"), *S.Id, i, *S.Id, i); }
		const FString N = W.Kind == TEXT('M') ? W.Asset : W.Kind == TEXT('P') ? FString(TEXT("SW_MD_Saat")) : FString::Printf(TEXT("SW_MD_%s_%d"), *S.Id, i);
		return (W.Kind == TEXT('M') ? FString(TEXT("/Game/Aether9/Radio/")) : FString(TEXT("/Game/Aether9/Expedition/Audio/"))) + N + TEXT(".") + N;
	}
	USoundBase* Load(const FString& Path)
	{
		USoundBase* S = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		static TSet<FString> Told;
		if (!S && !Told.Contains(Path)) { Told.Add(Path); UE_LOG(LogA9Media, Error, TEXT("[A9] EKSIK SES: %s"), *Path); }
		return S;
	}
}

const TArray<A9Media::FStation>& A9Media::Stations()
{
	static const TArray<FStation> All = []()
	{
		TArray<FStation> L;
		TArray<FString> Rows;
		FFileHelper::LoadFileToStringArray(Rows, *(FPaths::ProjectContentDir() / TEXT("Data/Media/yayin.txt")));
		TArray<FString> More; if (FFileHelper::LoadFileToStringArray(More, *(FPaths::ProjectContentDir() / TEXT("Data/Media/yayin_florida.txt")))) { Rows.Append(More); }
		for (const FString& Row : Rows)
		{
			if (Row.IsEmpty() || Row[0] == TEXT('#')) { continue; }
			TArray<FString> P;
			Row.ParseIntoArray(P, TEXT("|"), false);
			if (Row[0] == TEXT('@'))
			{
				if (P.Num() < 5) { UE_LOG(LogA9Media, Error, TEXT("[A9] yayin.txt satiri eksik: %s"), *Row); continue; }
				FStation& S = L.AddDefaulted_GetRef();
				S.Id = P[0].Mid(1); S.bTv = P[1] == TEXT("T"); S.Band = FCString::Atoi(*P[2]); S.At = FCString::Atod(*P[3]); S.Name = P[4];
			}
			else if (Row[0] == TEXT('N')) { if (P.Num() >= 3) { GNewsText.Add(FCString::Atoi(*P[1]), P[2]); } }
			else if (L.Num())
			{
				FShow W;
				W.Kind = Row[0];
				if (W.Kind == TEXT('S') && P.Num() >= 5) { W.From = FCString::Atoi(*P[1]); W.To = FCString::Atoi(*P[2]); W.Picture = FCString::Atoi(*P[3]); W.Said = P[4]; W.English = P.Num() > 5 && !P[5].IsEmpty() ? P[5] : P[4]; }
				else if (W.Kind == TEXT('A') && P.Num() >= 6) { W.From = FCString::Atoi(*P[1]); W.To = FCString::Atoi(*P[2]); W.bReal = P[3] == TEXT("1"); W.English = P[4]; W.Said = P[5]; }
				else if (W.Kind == TEXT('M') && P.Num() >= 2) { W.Asset = P[1]; W.To = MAX_int32; }
				else if (W.Kind == TEXT('P') || W.Kind == TEXT('H')) { W.To = MAX_int32; }
				else { UE_LOG(LogA9Media, Error, TEXT("[A9] yayin.txt satiri eksik: %s"), *Row); continue; }
				L.Last().Shows.Add(MoveTemp(W));
			}
		}
		if (!L.Num()) { UE_LOG(LogA9Media, Error, TEXT("[A9] EKSIK DOSYA: Data/Media/yayin.txt")); }
		return L;
	}();
	return All;
}

void A9Media::Tell(int32 No)
{
	if (No < 1 || No > 10 || No == GNews) { return; }
	GNews = No; UE_LOG(LogA9Media, Display, TEXT("[A9] HABER %d: %s"), No, *GNewsText.FindRef(No));
}
int32 A9Media::Told() { return GNews; }

/** Yayının saati: dünyanın saatidir, harita değişince kaldığı yerden sürer (yoldaki yükleme de sayılır). */
namespace { double GShift = 0.0, GLeft = -1.0, GLeftAt = 0.0; TWeakObjectPtr<const UWorld> GLeftWorld; }
double A9Media::Clock(const UWorld* W)
{
	if (!W) { return 0.0; }
	if (GLeft >= 0.0 && GLeftWorld.Get() != W) { GShift = GLeft + FPlatformTime::Seconds() - GLeftAt - W->GetTimeSeconds(); GLeft = -1.0; }
	return GShift + W->GetTimeSeconds();
}
void A9Media::Depart(const UWorld* W) { GLeft = Clock(W); GLeftAt = FPlatformTime::Seconds(); GLeftWorld = W; }
static FAutoConsoleCommand GA9News(TEXT("a9.Haber"), TEXT("Haber saatinde okunacak haber, 1-10"), FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& A) { if (A.Num()) { A9Media::Tell(FCString::Atoi(*A[0])); } }));

int32 A9Media::Today() { const int32 D = CVarDay.GetValueOnGameThread(); return D > 0 ? D : 19690716; }

FVector2D A9Media::Range(int32 Band) { return Band == 0 ? FVector2D(540.0, 1600.0) : Band == 1 ? FVector2D(5.8, 18.2) : FVector2D(2.0, 13.0); }

float A9Media::Strength(const FStation& S, int32 Band, double At)
{
	if (S.Band != Band) { return 0.f; }
	const double W = Band == 0 ? 11.0 : Band == 1 ? 0.10 : 0.3, D = (At - S.At) / W;
	return static_cast<float>(FMath::Exp(-D * D));
}

TArray<int32> A9Media::OnAir(const FStation& S, int32 Day)
{
	TArray<int32> L;
	for (int32 i = 0; i < S.Shows.Num(); ++i) { if (Day >= S.Shows[i].From && Day <= S.Shows[i].To) { L.Add(i); } }
	return L;
}

TArray<FString> A9Media::Check()
{
	TArray<FString> Bad;
	if (Stations().Num() < 8) { Bad.Add(TEXT("istasyon az")); }
	for (const FStation& S : Stations())
	{
		const FVector2D R = Range(S.Band);
		if (S.At < R.X || S.At > R.Y) { Bad.Add(S.Id + TEXT(" kadranın dışında")); }
		if (!OnAir(S, 19690716).Num()) { Bad.Add(S.Id + TEXT(" o gün sessiz")); }
		for (int32 i = 0; i < S.Shows.Num(); ++i) { if (!Load(Sound(S, i))) { Bad.Add(FString::Printf(TEXT("%s %d sesi yok"), *S.Id, i)); } }
		for (const FStation& O : Stations()) { if (&O != &S && Strength(O, S.Band, S.At) > 0.02f) { Bad.Add(S.Id + TEXT(" ile ") + O.Id + TEXT(" üst üste")); } }
	}
	return Bad;
}

UA9MediaSet::UA9MediaSet()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
}

void UA9MediaSet::Build(bool bInTv, bool bBody, double InAt, int32 InBand, float InPower)
{
	bTv = bInTv; At = InAt; Band = bTv ? 2 : InBand; Power = InPower;
	const TCHAR* const Names[PartCount] = { bTv ? TEXT("SM_MD_Tv") : TEXT("SM_MD_Radyo"), TEXT("SM_MD_Ibre"), TEXT("SM_MD_Dugme"), TEXT("SM_MD_Dugme"), TEXT("SM_MD_Ibre"), TEXT("SM_MD_Ekran") };
	Parts.SetNum(PartCount);
	for (int32 i = 0; i < PartCount; ++i)
	{
		if (i == Screen ? !bTv : !bBody || (bTv && i != Body)) { continue; }
		const FString Path = FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/%s.%s"), Names[i], Names[i]);
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Media, Error, TEXT("[A9] EKSIK MODEL: %s"), Names[i]); continue; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(GetOwner());
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->SetupAttachment(this);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetLightingChannels(false, true, false);
		C->RegisterComponent();
		Parts[i] = C;
	}
	SetPower(InPower);
	Place();
}

void UA9MediaSet::OnComponentDestroyed(bool bHierarchy)
{
	SetOn(false);
	for (UStaticMeshComponent* C : Parts) { if (C) { C->DestroyComponent(); } }
	Parts.Reset();
	Super::OnComponentDestroyed(bHierarchy);
}

void UA9MediaSet::SetPower(float P)
{
	Power = P;
	for (int32 i = 0; i < Parts.Num(); ++i) { if (Parts[i] && i != Screen) { Parts[i]->SetCustomPrimitiveDataFloat(0, P); } }
}

/** İbre, düğmeler, sinyal göstergesi ve ışık. Yerler Tools/a9_md_alici.py ile aynıdır (cm; önü +X). */
void UA9MediaSet::Place()
{
	if (!Parts.Num()) { return; }
	const FVector2D R = A9Media::Range(Band);
	const double T = FMath::Clamp((At - R.X) / (R.Y - R.X), 0.0, 1.0);
	if (Parts[Needle]) { Parts[Needle]->SetRelativeLocation(FVector(7.62, 9.0 - 15.8 * T, 15.0)); }
	if (Parts[Knob]) { Parts[Knob]->SetRelativeLocationAndRotation(FVector(7.45, -10.66, 8.76), FRotator(0.0, 0.0, -T * 1500.0)); }
	if (Parts[VolKnob]) { Parts[VolKnob]->SetRelativeLocationAndRotation(FVector(7.45, -5.28, 8.76), FRotator(0.0, 0.0, 135.0 - 27.0 * Vol)); }
	if (Parts[MeterNeedle])
	{
		const double A = FMath::DegreesToRadians(-40.0 + 78.0 * Meter);         // eksen S yazısının altında; ibrenin ortası yayın üstünde yürür
		Parts[MeterNeedle]->SetRelativeLocationAndRotation(FVector(7.60, -10.68 - 0.95 * FMath::Sin(A), 13.84 + 0.95 * FMath::Cos(A)), FRotator(0.0, 0.0, -FMath::RadiansToDegrees(A)));
		Parts[MeterNeedle]->SetRelativeScale3D(FVector(1.0, 0.55, 0.50));
	}
	if (Parts[Body]) { Parts[Body]->SetCustomPrimitiveDataFloat(1, Warm); }
	if (Parts[Screen])
	{
		if (Parts[Body]) { Parts[Screen]->SetRelativeLocation(FVector(18.15, 4.53, 20.24)); }
		Parts[Screen]->SetCustomPrimitiveDataFloat(0, Warm);
		Parts[Screen]->SetCustomPrimitiveDataFloat(1, static_cast<float>(Picture));
		Parts[Screen]->SetCustomPrimitiveDataFloat(2, Signal);
	}
}

UAudioComponent* UA9MediaSet::Voice(USoundBase* S, float Level, bool bNoise)
{
	UAudioComponent* C = NewObject<UAudioComponent>(GetOwner());
	C->bAutoDestroy = false;
	C->bAllowSpatialization = true;
	C->bOverrideAttenuation = true;
	FSoundAttenuationSettings& A = C->AttenuationOverrides;
	A.bAttenuate = true; A.bSpatialize = true;
	A.AttenuationShapeExtents = FVector(90.f); A.FalloffDistance = bTv ? 1500.f : 1100.f;
	A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.dBAttenuationAtMax = -34.f;
	A.bAttenuateWithLPF = true; A.LPFRadiusMin = 300.f; A.LPFRadiusMax = 1300.f; A.LPFFrequencyAtMin = 9000.f; A.LPFFrequencyAtMax = 2600.f;
	if (Through[0]) { C->SourceEffectChain = Through[bNoise ? 1 : 0]; A.AttenuationShapeExtents = FVector(120.f); A.bAttenuateWithLPF = false; }
	C->SetupAttachment(this);
	C->SetSound(S);
	C->SetVolumeMultiplier(Level);
	C->RegisterComponent();
	return C;
}

void UA9MediaSet::Toggle() { SetOn(!bOn); }

void UA9MediaSet::SetOn(bool bNow)
{
	if (bOn == bNow) { return; }
	bOn = bNow;
	if (bOn)
	{
		if (USoundWave* H = Cast<USoundWave>(Load(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Parazit.SW_MD_Parazit")))) { H->bLooping = true; Hiss = Voice(H, 0.001f, true); Hiss->Play(); }
		if (!bTv) { if (USoundWave* W = Cast<USoundWave>(Load(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Islik.SW_MD_Islik")))) { W->bLooping = true; Whistle = Voice(W, 0.001f); Whistle->Play(); } }
		SetComponentTickEnabled(true);
	}
	else
	{
		for (TObjectPtr<UAudioComponent>* C : { &Talk, &Hiss, &Whistle }) { if (*C) { (*C)->Stop(); (*C)->DestroyComponent(); *C = nullptr; } }
		Now = NowStation = Best = -1;
	}
	UE_LOG(LogA9Media, Display, TEXT("[A9] %s %s"), bTv ? TEXT("TELEVIZYON") : TEXT("RADYO"), bOn ? TEXT("acildi") : TEXT("kapandi"));
}

void UA9MediaSet::Turn(float Way, float Dt)
{
	const FVector2D R = A9Media::Range(Band);
	if (bTv) { if (Way != 0.f) { At += Way > 0.f ? 1.0 : -1.0; if (At > R.Y) { At = R.X; } else if (At < R.X) { At = R.Y; } } }
	else
	{
		// İstasyonun üstünden geçerken düğme ağırlaşır: ince ayar elde kalır.
		const double Slow = FMath::Lerp(1.0, 0.28, static_cast<double>(FMath::Clamp(Signal * 1.4f, 0.f, 1.f)));
		At = FMath::Clamp(At + Way * Dt * (R.Y - R.X) * 0.13 * Slow, R.X, R.Y);
	}
	Place();
}

void UA9MediaSet::NextBand()
{
	if (bTv) { return; }
	const FVector2D A = A9Media::Range(Band), B = A9Media::Range(1 - Band);
	At = B.X + (At - A.X) / (A.Y - A.X) * (B.Y - B.X);                       // ibre yerinde kalır, ölçek değişir
	Band = 1 - Band;
	Place();
}

void UA9MediaSet::NextPreset()
{
	double Next = 1.0e9, First = 1.0e9;
	for (const A9Media::FStation& S : A9Media::Stations())
	{
		if (S.bTv != bTv || S.Band != Band) { continue; }
		First = FMath::Min(First, S.At);
		if (S.At > At + 0.05) { Next = FMath::Min(Next, S.At); }
	}
	if (First < 1.0e8) { At = Next < 1.0e8 ? Next : First; }
	Place();
}

void UA9MediaSet::Slide()
{
	const double Was = At; NextPreset(); Aim = At; At = Was; Place();
}

void UA9MediaSet::PutInCab()
{
	for (int32 i = 0; i < 2; ++i)
	{
		Speaker[i] = NewObject<UA9CabEffectPreset>(this); Speaker[i]->Settings.Kind = i; Speaker[i]->Init();
		Through[i] = NewObject<USoundEffectSourcePresetChain>(this); FSourceEffectChainEntry E; E.Preset = Speaker[i]; Through[i]->Chain.Add(E); Through[i]->bPlayEffectChainTails = false;
	}
}

void UA9MediaSet::Cab(float Rpm, float Sag, float Cut, float Out, float Reach)
{
	CabOut = Out; CabReach = Reach; if (!Speaker[0]) { return; }
	const float Weak = 1.f - FMath::Min(Signal, 1.f), V = Vol / 10.f;
	if (FMath::Abs(Rpm - SaidRpm) < 12.f && FMath::Abs(Sag - SaidSag) < 0.02f && FMath::Abs(Cut - SaidCut) < SaidCut * 0.03f && FMath::Abs(Weak - SaidWeak) < 0.02f && V == SaidVol) { return; }
	SaidRpm = Rpm; SaidSag = Sag; SaidCut = Cut; SaidWeak = Weak; SaidVol = V;
	for (int32 i = 0; i < 2; ++i) { FA9CabEffectSettings S; S.Vol = V; S.Rpm = Rpm; S.Sag = Sag; S.Cut = Cut; S.Weak = Weak; S.Kind = i; Speaker[i]->UpdateSettings(S); }
}

double UA9MediaSet::Playhead() const { return Head + A9Media::Clock(GetWorld()) - HeadAt; }

void UA9MediaSet::Louder(int32 Way) { Vol = FMath::Clamp(Vol + Way, 0, 10); Place(); }

void UA9MediaSet::TickComponent(float Dt, ELevelTick Type, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Dt, Type, Tick);
	// Lambalar ısınır: ışık hemen, ses bir iki saniye sonra gelir.
	Warm = FMath::FInterpConstantTo(Warm, bOn ? 1.f : 0.f, Dt, bOn ? 0.55f : 2.8f);
	if (Aim >= 0.0) { At = FMath::FInterpConstantTo(At, Aim, static_cast<double>(Dt), FMath::Max(FMath::Abs(Aim - At) * 1.9, 45.0)); if (FMath::IsNearlyEqual(At, Aim, 0.05)) { At = Aim; Aim = -1.0; } }
	if (bOn) { Show(Dt); }
	Place();
	if (!bOn && Warm <= 0.f) { SetComponentTickEnabled(false); }
}

void UA9MediaSet::Show(float Dt)
{
	const TArray<A9Media::FStation>& L = A9Media::Stations();
	Best = -1; float Str = 0.f;
	for (int32 i = 0; i < L.Num(); ++i) { const float S = L[i].bTv == bTv ? A9Media::Strength(L[i], Band, At) : 0.f; if (S > Str) { Str = S; Best = i; } }
	const double T = A9Media::Clock(GetWorld());
	// Kısa dalga solar: iyonosfer sinyali saniyeler içinde güçlendirir, zayıflatır.
	const float Sky = Band == 1 ? 0.72f + 0.28f * static_cast<float>(FMath::Sin(T * 0.37 + Best) * FMath::Sin(T * 0.113 + 2.0 * Best)) : Band == 0 ? 0.97f : 1.f;
	Fading = FMath::FInterpTo(Fading, Sky, Dt, 1.5f);
	Signal = Str * Fading * CabReach;
	Meter = FMath::FInterpTo(Meter, Signal * 0.92f + 0.03f * static_cast<float>(FMath::Sin(T * 9.0)), Dt, 7.f);
	const float Loud = FMath::Square(Vol / 10.f) * 2.1f * FMath::Clamp((Warm - 0.6f) / 0.4f, 0.f, 1.f) * CabOut;
	if (Hiss) { Hiss->SetVolumeMultiplier(FMath::Max(Loud * (bTv ? 0.34f : 0.46f) * FMath::Pow(1.f - FMath::Min(Signal, 1.f), 1.6f) + Loud * 0.012f, 0.0001f)); }
	if (Whistle)
	{
		// İstasyona yaklaşırken taşıyıcının ıslığı: uzaklıkla tizleşir, tam üstünde susar.
		const double Off = Best >= 0 ? FMath::Abs(At - L[Best].At) / (Band == 0 ? 11.0 : 0.10) : 9.0;
		Whistle->SetPitchMultiplier(static_cast<float>(FMath::Clamp(0.25 + Off * 1.1, 0.25, 3.6)));
		Whistle->SetVolumeMultiplier(Off > 0.22 && Off < 2.6 ? Loud * 0.05f * static_cast<float>(FMath::Sin(PI * (Off - 0.22) / 2.38)) : 0.0001f);
	}
	if (Best < 0 || Str < 0.05f || (Aim >= 0.0 && FMath::Abs(Aim - At) > 8.0))
	{
		if (Talk) { Talk->Stop(); Talk->DestroyComponent(); Talk = nullptr; }
		Now = NowStation = -1; Picture = 0;
		return;
	}
	const A9Media::FStation& S = L[Best];
	Step -= Dt;
	if (Step <= 0.f || NowStation != Best)
	{
		Step = 0.25f;
		const TArray<int32> Air = A9Media::OnAir(S, A9Media::Today());
		if (!Air.Num()) { return; }
		TArray<USoundBase*, TInlineAllocator<12>> Wave;
		double All = 0.0;
		for (int32 i : Air) { USoundBase* W = Load(Sound(S, i)); Wave.Add(W); All += (W ? W->GetDuration() : 1.0) + Gap; }
		double In = FMath::Fmod(T + Best * 37.0, All);
		int32 k = 0;
		for (; k < Air.Num() - 1; ++k) { const double D = (Wave[k] ? Wave[k]->GetDuration() : 1.0) + Gap; if (In < D) { break; } In -= D; }
		// Sözsüz kanal görüntü ister: müzik çalarken deneme resmi ile film şeritleri onar saniye döner (şeritler oyun saatiyle aynı anda başlar).
		const int32 Reel = static_cast<int32>(FMath::Fmod(T / 10.0, 5.0));
		Picture = bTv && S.Shows[Air[k]].Kind == TEXT('M') ? (Reel ? 9 + Reel : 0) : S.Shows[Air[k]].Picture;
		// Kısıkken başlatılan yayını motor hemen durduruyordu ve parça bitene kadar bir daha başlamıyordu (araç radyosu susuyordu, 28 Aralık 13:32): yayın ancak duyulacak kadar açıkken başlar, susmuşsa kaldığı yerden sürer.
		const bool bFresh = Now != Air[k] || NowStation != Best, bLost = Loud > 0.004f && Wave[k] && In < Wave[k]->GetDuration() - 0.6 && (!Talk || !Talk->IsPlaying());
		if (bFresh) { Now = Air[k]; NowStation = Best; if (Talk) { Talk->Stop(); Talk->DestroyComponent(); Talk = nullptr; } }
		if ((bFresh || bLost) && Loud > 0.004f)
		{
			Head = In; HeadAt = T;
			if (Talk) { Talk->Stop(); Talk->DestroyComponent(); Talk = nullptr; }
			if (Wave[k] && In < Wave[k]->GetDuration() - 0.1)
			{
				if (USoundWave* Air_ = Cast<USoundWave>(Wave[k])) { Air_->VirtualizationMode = EVirtualizationMode::PlayWhenSilent; }
				Talk = Voice(Wave[k], FMath::Max(Loud * FMath::Pow(Signal, 1.4f) * 0.55f, 0.02f));
				Talk->Play(static_cast<float>(In));
				const APlayerController* PC = GetWorld()->GetFirstPlayerController();
				const bool bNear = PC && PC->PlayerCameraManager && FVector::Dist(PC->PlayerCameraManager->GetCameraLocation(), GetComponentLocation()) < 450.0;
				if ((S.Shows[Now].Kind == TEXT('S') || S.Shows[Now].Kind == TEXT('A') || S.Shows[Now].Kind == TEXT('H')) && Str > 0.5f && bNear && !A9Papers::Reading())
				{
					const int32 G = A9Language::Subtitles();
					UA9SubtitleSubsystem::Say(this, TEXT("yayin"), A9Subs::EVoice::Radio, (S.Shows[Now].Kind == TEXT('A') ? A9Language::In(S.Shows[Now].Said, G) : S.Name) + TEXT(" / ") + A9Language::In(S.Shows[Now].bReal ? TEXT("ARCHIVE RECORDING") : TEXT("RECONSTRUCTION"), G), A9Language::In(S.Shows[Now].Kind == TEXT('H') ? GNewsText.FindRef(GNews) : S.Shows[Now].English, G), static_cast<float>(Wave[k]->GetDuration() - In));
				}
			}
		}
	}
	if (Talk) { Talk->SetVolumeMultiplier(FMath::Max(Loud * FMath::Pow(Signal, 1.4f) * (S.Shows[FMath::Max(Now, 0)].Kind == TEXT('M') ? 0.55f : 0.9f), 0.0001f)); }
}

FString UA9MediaSet::State() const
{
	const TArray<A9Media::FStation>& L = A9Media::Stations();
	return FString::Printf(TEXT("%s acik %d bant %d yer %.2f sinyal %.2f ses %d istasyon %s parca %d calan %d"), bTv ? TEXT("TV") : TEXT("RADYO"), bOn ? 1 : 0, Band, At, Signal, Vol, L.IsValidIndex(Best) ? *L[Best].Id : TEXT("-"), Now, Talk && Talk->IsPlaying() ? 1 : 0);
}
