// A9Garage.cpp : bkz. A9Garage.h
#include "Florida/A9Garage.h"
#include "Florida/A9Mailbox.h"

#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Ears.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Garage, Log, All);

namespace A9Garage
{
	constexpr double Tall = 440.0, Leaf = Tall / 6.0, Bend = 30.0;      // kapı 4,4 m, altı kanat; ray 30 cm yarıçapla tavana döner
	USoundWave* Wave(const TCHAR* Name)
	{
		const FString P = FString::Printf(TEXT("/Game/Florida/AgirKurtarma/Ses/SW_AK_%s.SW_AK_%s"), Name, Name);
		USoundWave* S = LoadObject<USoundWave>(nullptr, *P, nullptr, LOAD_NoWarn | LOAD_Quiet);
		static TSet<FString> Told; if (!S && !Told.Contains(P)) { Told.Add(P); UE_LOG(LogA9Garage, Error, TEXT("[A9] EKSIK SES: %s"), *P); }
		return S;
	}
	/** Rayın üstünde s cm: (içeri, yukarı) ve kanadın yatıklığı. */
	void Rail(double S, FVector2D& At, double& Lean)
	{
		const double Arc = Bend * UE_HALF_PI;
		if (S <= Tall) { At = FVector2D(0.0, S); Lean = 0.0; }
		else if (S < Tall + Arc) { const double A = (S - Tall) / Bend; At = FVector2D(Bend * (1.0 - FMath::Cos(A)), Tall + Bend * FMath::Sin(A)); Lean = A; }
		else { At = FVector2D(Bend + S - Tall - Arc, Tall + Bend); Lean = UE_HALF_PI; }
	}
}

AA9Garage* AA9Garage::Get(const UWorld* W) { if (W) { for (TActorIterator<AA9Garage> It(W); It; ++It) { return *It; } } return nullptr; }

bool AA9Garage::Keeps(FName K) const { return AA9House::Keeps(K) && K != TEXT("Panel") && K != TEXT("Demlik") && K != TEXT("Telsiz"); }

void AA9Garage::BeginPlay()
{
	Super::BeginPlay();
	for (int32 b = 0; b < 2; ++b) { for (int32 k = 0; k < 6; ++k) { Leaf[b][k] = Find(*FString::Printf(TEXT("Kp%d_%d"), b, k)); } }
	PPhone = Find(TEXT("Telefon")); PLid = Find(TEXT("Demlik"));
	LampWant[0] = LampWant[1] = 1.f; bLampDirty = true;
	for (const TCHAR* N : { TEXT("LmbSalon"), TEXT("LmbGaraj") }) { if (const int32 S = Find(N); S != INDEX_NONE) { Moves[S].bOn = true; Moves[S].At = Moves[S].Want = Parts[S].Amount; Pose(S); } }
	Lamps(0.f);
	// Walt'ın posta kutusu, yolun kenarında, ağzı yola bakar (zemin: Tools/a9_hg_dis.py).
	const FTransform At = FTransform(FRotator(0.0, 90.0, 0.0), FVector(960.0, 2860.0, 39.3)) * GetActorTransform(); if (AA9Mailbox* B = GetWorld()->SpawnActorDeferred<AA9Mailbox>(AA9Mailbox::StaticClass(), At)) { B->Whose = TEXT("Walt"); B->bStake = true; B->FinishSpawning(At); }
}

void AA9Garage::Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch, float Loud) const
{
	if (bQuiet) { return; }
	USoundWave* S = A9Garage::Wave(*FString::Printf(TEXT("%s_%d"), Name, FMath::RandRange(1, 3)));
	if (UA9Ears* E = UA9Ears::Get(this); E && S) { E->Strike(S, At, Level, Pitch * FMath::FRandRange(0.97f, 1.03f), Loud); }
}

UAudioComponent* AA9Garage::Voice(const TCHAR* Name, USceneComponent* On, const FVector& At, float Level)
{
	USoundWave* S = A9Garage::Wave(Name); if (!S || !On) { return nullptr; }
	S->bLooping = true; UAudioComponent* C = NewObject<UAudioComponent>(this); C->bAutoDestroy = false; C->SetupAttachment(On); C->SetRelativeLocation(At); C->AttenuationSettings = Near; C->SetSound(S); C->SetVolumeMultiplier(FMath::Max(Level, 0.001f)); C->RegisterComponent(); C->Play(); return C;
}

void AA9Garage::Ring(bool bOn) { bRing = bOn; RingIn = 0.f; Bells = 0; if (bOn) { bUp = false; } }

void AA9Garage::HangUp()
{
	if (PPhone < 0 || !Moves[PPhone].bOn) { return; }
	Moves[PPhone].bOn = false; Moves[PPhone].Want = 0.f; Moves[PPhone].bLive = true; Play(TEXT("Tel_Koy"), PhoneAt(), 0.8f);
}

void AA9Garage::Roll(int32 Bay, bool bOpen)
{
	Bay &= 1; const float To = bOpen ? 1.f : 0.f; if (DoorTo[Bay] == To) { return; }
	DoorTo[Bay] = To; Hear(TEXT("KepenkBas"), GetActorTransform().TransformPosition(FVector(Bay ? 530.0 : -70.0, 780.0, 120.0)), 1.f, 1.f, 0.3f);
	UE_LOG(LogA9Garage, Display, TEXT("[A9] GARAJ kepenk %d %s"), Bay, bOpen ? TEXT("aciliyor") : TEXT("kapaniyor"));
}

void AA9Garage::Panels(int32 b)
{
	for (int32 k = 0; k < 6; ++k)
	{
		const int32 i = Leaf[b][k]; if (!Comps.IsValidIndex(i)) { continue; }
		FVector2D Now; double Lean = 0.0; A9Garage::Rail((k + 0.5) * A9Garage::Leaf + Door[b] * (A9Garage::Tall + 12.0), Now, Lean);
		// Odanın içi -Y'dir (Unreal); kanat yukarı çıkarken üst kenarı içeri yatar.
		Comps[i]->SetRelativeLocationAndRotation(FVector(Parts[i].At.X, Parts[i].At.Y - Now.X, Now.Y), FQuat(FVector::XAxisVector, Lean));
	}
}

void AA9Garage::Use(int32 i, const APawn* Who)
{
	if (!Parts.IsValidIndex(i)) { return; }
	const FName K = Parts[i].Kind; const FVector At = Comps[i]->Bounds.Origin;
	if (K == TEXT("Panel")) { const int32 b = Parts[i].Name.ToString().Mid(2, 1) == TEXT("1") ? 1 : 0; Roll(b, DoorTo[b] < 0.5f); return; }
	if (K == TEXT("Telefon"))
	{
		FMove& M = Moves[i]; const bool bCall = bRing; M.bOn = !M.bOn; M.Want = M.bOn ? Parts[i].Amount : 0.f; M.bLive = true; Play(M.bOn ? TEXT("Tel_Kaldir") : TEXT("Tel_Koy"), At, 0.8f); Hush(i, 0.02f);
		if (M.bOn && bCall) { bRing = false; bUp = true; UE_LOG(LogA9Garage, Display, TEXT("[A9] GARAJ telefon acildi, %d. calista"), Bells); } else if (M.bOn) { Loop(i, TEXT("Tel_Ses"), 0.22f); }
		return;
	}
	if (K == TEXT("Demlik")) { BoilTo = BoilTo > 0.1f ? 0.f : 0.6f; Hear(TEXT("Kapak"), At, 0.5f); return; }      // ocağın altını kısar ya da açar
	if (K == TEXT("Telsiz")) { Hear(TEXT("Dugme"), At, 0.5f); return; }
	Super::Use(i, Who);
}

void AA9Garage::Tick(float Dt)
{
	Super::Tick(Dt); Dt = FMath::Min(Dt, 0.05f);
	float Most = 0.f;
	for (int32 b = 0; b < 2; ++b)
	{
		// Yay dengesi: ortada hızlı, yerde ve tavanda ağır; zincirle 7 saniyede açılır.
		const float Gap = DoorTo[b] - Door[b]; if (FMath::Abs(Gap) < 1e-4f && FMath::Abs(DoorV[b]) < 1e-3f) { continue; }
		const float Want = FMath::Sign(Gap) * FMath::Min(0.185f, 0.03f + FMath::Abs(Gap) * 1.6f); DoorV[b] = FMath::FInterpTo(DoorV[b], Want, Dt, 2.4f); const float Was = Door[b]; Door[b] = FMath::Clamp(Door[b] + DoorV[b] * Dt, 0.f, 1.f);
		const FVector At = GetActorTransform().TransformPosition(FVector(b ? 530.0 : -70.0, 780.0, 240.0));
		if (FMath::FloorToInt32(Was * 6.f) != FMath::FloorToInt32(Door[b] * 6.f)) { Hear(TEXT("KepenkTik"), At, 0.7f, 1.f, 0.1f); }      // makara dönemeci geçer
		if (FMath::Abs(DoorTo[b] - Door[b]) < 0.004f || (Gap > 0.f) != (DoorTo[b] - Door[b] > 0.f)) { Door[b] = DoorTo[b]; DoorV[b] = 0.f; Hear(TEXT("KepenkDur"), At, 1.f, Door[b] > 0.5f ? 1.1f : 0.9f, 0.4f); }
		Panels(b); Most = FMath::Max(Most, FMath::Abs(DoorV[b]) / 0.185f);
	}
	if (Skin) { Skin->SetVectorParameterValue(TEXT("Ic"), FLinearColor(FMath::Clamp(0.62f * Door[0] + 0.62f * Door[1], 0.f, 1.f), 0.f, 0.f, 0.f)); }      // kepenk açıldıkça göğün pişmiş payı içeri girer; kapalıyken yalnız pencereler vardır
	if (Most > 0.01f && !Roller) { Roller = Voice(TEXT("Kepenk"), Body, FVector(230.0, 760.0, 420.0), 0.001f); }
	if (Roller) { Roller->SetVolumeMultiplier(FMath::Max(0.001f, 0.9f * Most)); Roller->SetPitchMultiplier(0.82f + 0.24f * Most); }
	// Demlik: kapağı buharla tıkırdar.
	BoilNow = FMath::FInterpTo(BoilNow, BoilTo, Dt, 0.5f); const APawn* Me = GetWorld()->GetFirstPlayerController() ? GetWorld()->GetFirstPlayerController()->GetPawn() : nullptr; const bool bNear = Me && FVector::DistSquared(Me->GetActorLocation(), GetActorLocation()) < FMath::Square(2500.0);
	if (bNear && !Pot && PLid >= 0) { Pot = Voice(TEXT("Demlik"), Comps[PLid], FVector::ZeroVector, 0.001f); }
	if (Pot) { Pot->SetVolumeMultiplier(bNear ? FMath::Max(0.001f, BoilNow * 0.8f) : 0.001f); }
	if (bNear && PLid >= 0 && BoilNow > 0.05f) { LidT += Dt * (18.f + 14.f * BoilNow); const float J = FMath::Max(0.f, FMath::Sin(LidT) * FMath::Sin(LidT * 0.31f + 1.f)) * BoilNow; Comps[PLid]->SetRelativeLocationAndRotation(Parts[PLid].At + FVector(0, 0, 0.35 * J), FQuat(FVector(1, 0.6, 0).GetSafeNormal(), 0.035 * J)); }
	if (bRing) { RingIn -= Dt; if (RingIn <= 0.f) { RingIn = 6.f; ++Bells; Hear(TEXT("Telefon"), PhoneAt(), 0.9f, 1.f, 0.2f); } }      // Amerikan zili: 2 sn çalar, 4 sn susar
}

int32 AA9Garage::RoomAt(const FVector& World) const
{
	const FVector L = GetActorTransform().InverseTransformPosition(World) * 0.01; if (L.Z < -0.4 || FMath::Abs(L.X) > 8.0 || FMath::Abs(L.Y) > 8.0) { return -1; }
	return L.X > -3.7 ? (L.Z < 5.4 ? 1 : -1) : (L.Y > 2.6 && L.Z < 2.9 ? 0 : -1);
}

float AA9Garage::Openness(const FVector& World) const
{
	const int32 In = RoomAt(World); if (In < 0) { return 1.f; }
	const float Bay = FMath::Max(Door[0], Door[1]); return In == 1 ? 0.12f + 0.68f * Bay : 0.10f + 0.12f * Bay;
}

FString AA9Garage::Report() const { return FString::Printf(TEXT("GARAJ kepenk %.2f %.2f, telefon %s %d, kaynama %.2f"), Door[0], Door[1], bRing ? TEXT("caliyor") : bUp ? TEXT("acik") : TEXT("suskun"), Bells, BoilNow); }

static FAutoConsoleCommandWithWorldAndArgs GGarage(TEXT("a9.Garaj"), TEXT("Garaj denemesi: a9.Garaj ac|kapa [goz] | cal | ahize | durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	AA9Garage* G = AA9Garage::Get(W); if (!G) { UE_LOG(LogA9Garage, Warning, TEXT("[A9] GARAJ haritada yok")); return; } const FString C = A.Num() ? A[0] : TEXT("durum"); const int32 Bay = A.Num() > 1 ? FCString::Atoi(*A[1]) : 0;
	if (C == TEXT("ac")) { G->Roll(Bay, true); } else if (C == TEXT("kapa")) { G->Roll(Bay, false); } else if (C == TEXT("cal")) { G->Ring(true); } else if (C == TEXT("ahize")) { G->Use(G->Find(TEXT("Telefon")), nullptr); }
	UE_LOG(LogA9Garage, Display, TEXT("[A9] %s"), *G->Report());
}));
