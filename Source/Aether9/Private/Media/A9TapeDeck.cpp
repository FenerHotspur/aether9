// A9TapeDeck.cpp

#include "Media/A9TapeDeck.h"
#include "Media/A9Papers.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundWave.h"
#include "UI/A9Subtitle.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Tape, Log, All);

namespace
{
	enum { Case, ReelL, ReelR, PackL, PackR, NeedleL, NeedleR, TapeParts };
	constexpr double TapeSpeed = 0.1905;                                       // 7 1/2 inç/s
	constexpr double WindRate = 14.0;                                          // sararken bant bu kadar hızlı akar
	constexpr double ChangeFor = 1.7;                                          // bant değiştirme, s
	constexpr double PackFull = 0.074, PackEmpty = 0.034, Thick = 38.0e-6;       // sargı yarıçapları ve bant kalınlığı, m

	USoundBase* TapeSound(const FString& Name)
	{
		const FString Path = TEXT("/Game/Aether9/Expedition/Audio/") + Name + TEXT(".") + Name;
		USoundBase* S = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		static TSet<FString> Told;
		if (!S && !Told.Contains(Path)) { Told.Add(Path); UE_LOG(LogA9Tape, Error, TEXT("[A9] EKSIK SES: %s"), *Path); }
		return S;
	}
	/** Bandın geçtiği uzunluk Run (m) iken iki sargının yarıçapı: alan korunur. */
	double PackRadius(double Base, double Run) { return FMath::Sqrt(FMath::Max(Base * Base + Run * Thick / PI, 0.0009)); }
}

const TArray<A9Media::FTape>& A9Media::Tapes()
{
	static const TArray<FTape> All = []()
	{
		TArray<FTape> L;
		TArray<FString> Rows;
		FFileHelper::LoadFileToStringArray(Rows, *(FPaths::ProjectContentDir() / TEXT("Data/Media/bant.txt")));
		for (const FString& Row : Rows)
		{
			if (Row.IsEmpty() || Row[0] == TEXT('#')) { continue; }
			TArray<FString> P;
			Row.ParseIntoArray(P, TEXT("|"), false);
			if (Row[0] == TEXT('@') && P.Num() >= 3) { FTape& T = L.AddDefaulted_GetRef(); T.Id = P[0].Mid(1); T.Kind = FCString::Atoi(*P[1]); T.Title = P[2]; }
			else if (L.Num() && P[0] == TEXT("L") && P.Num() >= 4) { FTapeLine& T = L.Last().Lines.AddDefaulted_GetRef(); T.At = FCString::Atod(*P[1]); T.Who = P[2]; T.Said = P[3]; }
			else if (L.Num() && P[0] == TEXT("Z") && P.Num() >= 2) { for (int32 i = 0; i + 1 < P[1].Len(); i += 2) { L.Last().Level.Add(static_cast<uint8>((P[1][i] - TEXT('0')) * 10 + P[1][i + 1] - TEXT('0'))); } }
			else { UE_LOG(LogA9Tape, Error, TEXT("[A9] bant.txt satiri eksik: %s"), *Row.Left(60)); }
		}
		if (!L.Num()) { UE_LOG(LogA9Tape, Error, TEXT("[A9] EKSIK DOSYA: Data/Media/bant.txt")); }
		return L;
	}();
	return All;
}

TArray<FString> A9Media::CheckTapes()
{
	TArray<FString> Bad;
	if (Tapes().Num() < 5) { Bad.Add(TEXT("bant az")); }
	for (const FTape& T : Tapes())
	{
		USoundBase* S = TapeSound(TEXT("SW_BT_") + T.Id);
		if (!S) { Bad.Add(T.Id + TEXT(" sesi yok")); continue; }
		if (FMath::Abs(T.Level.Num() / 20.0 - S->GetDuration()) > 0.25) { Bad.Add(FString::Printf(TEXT("%s zarfı %.1f sn, sesi %.1f sn"), *T.Id, T.Level.Num() / 20.0, S->GetDuration())); }
		for (const FTapeLine& L : T.Lines) { if (L.At > S->GetDuration()) { Bad.Add(T.Id + TEXT(" yazısı sesten sonra")); } }
	}
	return Bad;
}

double UA9TapeDeck::Length() const
{
	const TArray<A9Media::FTape>& L = A9Media::Tapes();
	return L.IsValidIndex(Tape) ? L[Tape].Level.Num() / 20.0 : 0.0;
}

void UA9TapeDeck::Build(bool, bool, double, int32, float InPower)
{
	const TCHAR* const Names[TapeParts] = { TEXT("SM_MD_Teyp"), TEXT("SM_MD_Makara"), TEXT("SM_MD_Makara"), TEXT("SM_MD_Bant"), TEXT("SM_MD_Bant"), TEXT("SM_MD_TeypIbre"), TEXT("SM_MD_TeypIbre") };
	Parts.SetNum(TapeParts);
	for (int32 i = 0; i < TapeParts; ++i)
	{
		const FString Path = FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/%s.%s"), Names[i], Names[i]);
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Tape, Error, TEXT("[A9] EKSIK MODEL: %s"), Names[i]); continue; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(GetOwner());
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->SetupAttachment(this);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetLightingChannels(false, true, false);
		C->SetCustomPrimitiveDataFloat(0, InPower);
		C->RegisterComponent();
		Parts[i] = C;
	}
	Power = InPower;
	Pose();
}

/** Yerler Tools/a9_md_teyp.py ile aynıdır (cm; önü +X, soldaki makara bandı verir). */
void UA9TapeDeck::Pose()
{
	if (Parts.Num() != TapeParts) { return; }
	const double Run = Pos * TapeSpeed, R[2] = { PackRadius(PackFull, -Run), PackRadius(PackEmpty, Run) };
	for (int32 i = 0; i < 2; ++i)
	{
		const FVector Hub(11.5, i ? -10.8 : 10.8, 35.2);
		if (UStaticMeshComponent* C = Parts[ReelL + i]) { C->SetRelativeLocationAndRotation(Hub, FRotator(0.0, 0.0, FMath::RadiansToDegrees(Spin[i]))); C->SetVisibility(Change <= 0.f || i == 1); }
		if (UStaticMeshComponent* C = Parts[PackL + i]) { C->SetRelativeLocationAndRotation(Hub, FRotator(0.0, 0.0, FMath::RadiansToDegrees(Spin[i]))); C->SetRelativeScale3D(FVector(1.0, R[i] / 0.078, R[i] / 0.078)); C->SetVisibility(Change <= 0.f || i == 1); }
		// İki kanal da aynı tek sesli kaydı taşır; sağ gösterge biraz az okur, eski makinelerde olduğu gibi.
		if (UStaticMeshComponent* C = Parts[NeedleL + i]) { C->SetRelativeLocationAndRotation(FVector(10.35, i ? -0.6 : 6.2, 11.0), FRotator(0.0, 0.0, 42.0 - 84.0 * FMath::Clamp(Needle * (i ? 0.93f : 1.f), 0.f, 1.02f))); }
	}
	if (Parts[Case]) { Parts[Case]->SetCustomPrimitiveDataFloat(1, Warm); }
}

void UA9TapeDeck::Hush()
{
	if (Talk) { Talk->Stop(); Talk->DestroyComponent(); Talk = nullptr; }
	if (Line >= 0) { UA9SubtitleSubsystem::Clear(this, TEXT("yayin")); }
	Line = -1;
}

void UA9TapeDeck::Hear()
{
	const TArray<A9Media::FTape>& L = A9Media::Tapes();
	if (!L.IsValidIndex(Tape)) { return; }
	Hush();
	if (USoundBase* S = TapeSound(TEXT("SW_BT_") + L[Tape].Id)) { Talk = Voice(S, FMath::Max(FMath::Square(Vol / 10.f) * 1.9f, 0.0001f)); Talk->Play(static_cast<float>(Pos)); }
}

void UA9TapeDeck::SetOn(bool bNow)
{
	if (bOn == bNow) { return; }
	if (bNow && Pos >= Length() - 0.2) { Pos = 0.0; }                         // sonuna gelmiş bant baştan çalınır: makine kendi sarar
	bOn = bNow;
	if (bOn && Change <= 0.f) { Hear(); } else if (!bOn) { Hush(); if (Hiss) { Hiss->Stop(); Hiss->DestroyComponent(); Hiss = nullptr; } Wind = WindWant = 0.f; }
	SetComponentTickEnabled(true);
	UE_LOG(LogA9Tape, Display, TEXT("[A9] TEYP %s, %s"), bOn ? TEXT("caliyor") : TEXT("durdu"), *State());
}

/** Tuş basılı tutuldukça sarar; bırakınca, çalıyorsa kaldığı yerden sürer. */
void UA9TapeDeck::Turn(float Way, float) { if (Change <= 0.f) { WindWant = Way; SetComponentTickEnabled(true); } }

void UA9TapeDeck::NextBand()
{
	const int32 N = A9Media::Tapes().Num();
	if (Change > 0.f || N < 1) { return; }
	Hush();
	Tape = (Tape + 1) % N;
	Pos = 0.0;
	Change = ChangeFor;
	SetComponentTickEnabled(true);
	const int32 G = A9Language::Subtitles();
	UA9SubtitleSubsystem::Say(this, TEXT("yayin"), A9Subs::EVoice::Tape, A9Language::In(TEXT("TAPE"), G), A9Language::In(A9Media::Tapes()[Tape].Title, G), 2.6f);
	UE_LOG(LogA9Tape, Display, TEXT("[A9] TEYP bant %s"), *A9Media::Tapes()[Tape].Id);
}

void UA9TapeDeck::TuneTo(double InAt) { Pos = FMath::Clamp(InAt, 0.0, Length()); if (bOn) { Hear(); } Pose(); }

void UA9TapeDeck::Louder(int32 Way) { Vol = FMath::Clamp(Vol + Way, 0, 10); if (Talk) { Talk->SetVolumeMultiplier(FMath::Max(FMath::Square(Vol / 10.f) * 1.9f, 0.0001f)); } }

void UA9TapeDeck::TickComponent(float Dt, ELevelTick Type, FActorComponentTickFunction* Tick)
{
	USceneComponent::TickComponent(Dt, Type, Tick);
	const TArray<A9Media::FTape>& L = A9Media::Tapes();
	if (!L.IsValidIndex(Tape)) { return; }
	if (Change > 0.f) { Change -= Dt; if (Change <= 0.f) { Change = 0.f; if (bOn) { Hear(); } } }
	const float Was = Wind;
	Wind = FMath::FInterpConstantTo(Wind, WindWant, Dt, 2.6f);                 // ağır makaralar hızlanır, yavaşlar
	WindWant = 0.f;                                                             // tuş her karede yeniden söyler
	const bool bWind = FMath::Abs(Wind) > 0.02f, bPlay = bOn && !bWind && Change <= 0.f;
	if (bWind && Talk) { Hush(); }
	if (!bWind && FMath::Abs(Was) > 0.02f && bOn && Change <= 0.f) { Hear(); }
	const double Rate = bWind ? Wind * WindRate : bPlay ? 1.0 : 0.0, End = Length();
	Pos = FMath::Clamp(Pos + Rate * Dt, 0.0, End);
	const bool bMove = Rate != 0.0 && Pos > 0.0 && Pos < End;
	if (bMove)
	{
		const double Run = Pos * TapeSpeed;
		Spin[0] = static_cast<float>(FMath::Fmod(Spin[0] + Rate * TapeSpeed / PackRadius(PackFull, -Run) * Dt, UE_DOUBLE_TWO_PI));
		Spin[1] = static_cast<float>(FMath::Fmod(Spin[1] + Rate * TapeSpeed / PackRadius(PackEmpty, Run) * Dt, UE_DOUBLE_TWO_PI));
	}
	// Sararken motorun vınlaması
	if (bWind && !Hiss) { if (USoundWave* S = Cast<USoundWave>(TapeSound(TEXT("SW_BT_Sar")))) { S->bLooping = true; Hiss = Voice(S, 0.001f); Hiss->Play(); } }
	if (Hiss) { Hiss->SetVolumeMultiplier(FMath::Max(0.30f * FMath::Abs(Wind) * (bMove ? 1.f : 0.4f), 0.0001f)); Hiss->SetPitchMultiplier(0.45f + 0.75f * FMath::Abs(Wind)); if (!bWind) { Hiss->Stop(); Hiss->DestroyComponent(); Hiss = nullptr; } }
	const TArray<uint8>& Z = L[Tape].Level;
	const int32 Cell = FMath::FloorToInt32(Pos * 20.0);
	Needle = FMath::FInterpTo(Needle, bPlay && Z.IsValidIndex(Cell) ? Z[Cell] / 100.f : 0.f, Dt, 24.f);
	Warm = FMath::FInterpConstantTo(Warm, bOn ? 1.f : 0.f, Dt, 3.f);
	if (bPlay)
	{
		int32 Said = -1;
		for (int32 i = 0; i < L[Tape].Lines.Num(); ++i) { if (Pos >= L[Tape].Lines[i].At) { Said = i; } }
		if (Said != Line)
		{
			Line = Said;
			const APlayerController* PC = GetWorld()->GetFirstPlayerController();
			if (Said >= 0 && Vol > 0 && !A9Papers::Reading() && PC && PC->PlayerCameraManager && FVector::Dist(PC->PlayerCameraManager->GetCameraLocation(), GetComponentLocation()) < 600.0)
			{
				const A9Media::FTapeLine& T = L[Tape].Lines[Said];
				const double To = L[Tape].Lines.IsValidIndex(Said + 1) ? L[Tape].Lines[Said + 1].At : End;
				const int32 G = A9Language::Subtitles();
				UA9SubtitleSubsystem::Say(this, TEXT("yayin"), A9Subs::EVoice::Tape, A9Language::In(T.Who, G) + (L[Tape].Kind == 2 ? FString() : TEXT(" / ") + A9Language::In(L[Tape].Kind == 1 ? TEXT("ARCHIVE RECORDING") : TEXT("RECONSTRUCTION"), G)), A9Language::In(T.Said, G), static_cast<float>(To - Pos));
			}
		}
		if (Pos >= End)
		{
			// Bandın ucu makaradan çıkar, makine kendini durdurur.
			SetOn(false);
			if (USoundBase* S = TapeSound(TEXT("SW_BT_Tus"))) { UGameplayStatics::PlaySoundAtLocation(this, S, GetComponentLocation(), 0.8f, 0.85f); }
		}
	}
	Pose();
	if (!bOn && Warm <= 0.f && !bWind && Change <= 0.f && Needle < 0.002f) { SetComponentTickEnabled(false); }
}

FString UA9TapeDeck::State() const
{
	const TArray<A9Media::FTape>& L = A9Media::Tapes();
	return FString::Printf(TEXT("TEYP acik %d bant %s yer %.1f / %.1f ibre %.2f sarma %.2f ses %d calan %d"), bOn ? 1 : 0, L.IsValidIndex(Tape) ? *L[Tape].Id : TEXT("-"), Pos, Length(), Needle, Wind, Vol, Talk && Talk->IsPlaying() ? 1 : 0);
}
