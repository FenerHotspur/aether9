#include "Florida/A9SirenRoom.h"

#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Paper.h"
#include "Florida/A9Siren.h"
#include "Florida/A9Sky.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9SirenRoom, Log, All);

namespace A9SirenRoom
{
	constexpr float Seconds[3] = { 15.f, 38.f, 90.f };      // seçici: 15, TEST, FULL
	constexpr int32 Lines = 4, Words = 4;                    // telefonda ve telsizde konuşulanlar

	USoundWave* Wave(const TCHAR* Name)
	{
		const FString P = FString::Printf(TEXT("/Game/Florida/Siren/SW_SO_%s.SW_SO_%s"), Name, Name);
		USoundWave* S = LoadObject<USoundWave>(nullptr, *P, nullptr, LOAD_NoWarn | LOAD_Quiet);
		static TSet<FString> Told;
		if (!S && !Told.Contains(P)) { Told.Add(P); UE_LOG(LogA9SirenRoom, Error, TEXT("[A9] EKSIK SES: %s"), *P); }
		return S;
	}
}

bool AA9SirenRoom::Keeps(FName K) const { return K == TEXT("Cam") || K == TEXT("Bicak") || (AA9House::Keeps(K) && K != TEXT("Dugme") && K != TEXT("Krank") && K != TEXT("Ibre") && K != TEXT("Saat") && K != TEXT("Lens") && K != TEXT("Secici") && K != TEXT("Cekic") && K != TEXT("Telsiz") && K != TEXT("Fener")); }

void AA9SirenRoom::BeginPlay()
{
	Super::BeginPlay();
	struct FWho { int32* To; const TCHAR* Name; };
	const FWho All[] = { { &PButton, TEXT("Dugme") }, { &PCover, TEXT("DugmeKapak") }, { &PKnife, TEXT("Bicak") }, { &PDial, TEXT("Secici") }, { &PRpm, TEXT("IbreDevir") }, { &PAmp, TEXT("IbreAkim") }, { &PLine, TEXT("LensHat") }, { &PMotor, TEXT("LensMotor") },
		{ &PRun, TEXT("LensCalisir") }, { &PHour, TEXT("Akrep") }, { &PMin, TEXT("Yelkovan") }, { &PSec, TEXT("Saniye") }, { &PPhone, TEXT("Telefon") }, { &PSet, TEXT("Telsiz") }, { &PTorch, TEXT("Fener") }, { &PDesk, TEXT("LmbMasa") }, { &PCrank, TEXT("Krank") }, { &PGlass, TEXT("Cam") }, { &PHammer, TEXT("Cekic") } };
	for (const FWho& X : All) { *X.To = Find(X.Name); if (*X.To < 0) { UE_LOG(LogA9SirenRoom, Error, TEXT("[A9] SIREN ODASI parca yok: %s"), X.Name); } }
	double Best = 30000.0;
	for (TActorIterator<AA9Siren> It(GetWorld()); It; ++It) { const double D = FVector::Dist2D(It->GetActorLocation(), GetActorLocation()); if (D < Best) { Best = D; Siren = *It; } }
	if (!Siren.IsValid()) { UE_LOG(LogA9SirenRoom, Error, TEXT("[A9] SIREN ODASI: yakinda siren yok")); }
	if (PGlass >= 0)
	{
		const FVector Box = GetActorTransform().TransformPosition(Parts[PGlass].At); double Near_ = 60.0;
		for (TActorIterator<AA9Paper> It(GetWorld()); It; ++It) { const double D = FVector::Dist(It->GetActorLocation(), Box); if (D < Near_) { Near_ = D; Letter = *It; } }
		if (Letter.IsValid()) { Letter->bFixed = true; }
		// Kutunun camı: üstündeki malzeme lokantanın camıdır, göğü değil odayı görür; kırılınca yok olur.
		Pane = NewObject<UStaticMeshComponent>(this); Pane->SetMobility(EComponentMobility::Movable); Pane->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Florida/Kasaba/SirenOdasi/M_SO_Cam.M_SO_Cam"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Pane->SetMaterial(0, M); } else { Pane->SetVisibility(false); }
		Pane->SetCollisionEnabled(ECollisionEnabled::NoCollision); Pane->SetCastShadow(false); Pane->SetupAttachment(Body); Pane->SetRelativeLocation(Parts[PGlass].At); Pane->SetRelativeScale3D(FVector(0.002, 0.168, 0.252)); Pane->SetCachedMaxDrawDistance(900.f); Pane->RegisterComponent();
	}
	if (PDesk >= 0) { Desk = Beam(Parts[PDesk].At + FVector(15.0, 7.0, 32.0), FVector(0.30, 0.26, -0.92), 62.f, FLinearColor(1.f, 0.72f, 0.42f)); }
	if (PTorch >= 0) { Torch = Beam(Parts[PTorch].At + Parts[PTorch].Axis.GetSafeNormal() * 10.0, Parts[PTorch].Axis, 24.f, FLinearColor(1.f, 0.86f, 0.62f)); }
	Arc = NewObject<UPointLightComponent>(this); Arc->SetMobility(EComponentMobility::Movable); Arc->SetupAttachment(Body); Arc->SetIntensityUnits(ELightUnits::Candelas); Arc->SetLightColor(FLinearColor(0.55f, 0.72f, 1.f)); Arc->SetAttenuationRadius(260.f); Arc->SetCastShadows(false); Arc->SetVisibility(false);
	if (PKnife >= 0) { Arc->SetRelativeLocation(Parts[PKnife].At + FVector(0.0, 8.0, 15.0)); }
	Arc->RegisterComponent();
	LampWant[0] = 1.f; bLampDirty = true;
	if (const int32 S = Find(TEXT("LmbSalon")); S != INDEX_NONE) { Moves[S].bOn = true; Moves[S].At = Moves[S].Want = Parts[S].Amount; Pose(S); }
	if (PKnife >= 0) { Moves[PKnife].bOn = true; }
	Lamps(0.f);
}

USpotLightComponent* AA9SirenRoom::Beam(const FVector& At, const FVector& Way, float Cone, const FLinearColor& C)
{
	USpotLightComponent* L = NewObject<USpotLightComponent>(this);
	L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(Body); L->SetRelativeLocationAndRotation(At, Way.Rotation());
	L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0.f); L->SetLightColor(C); L->SetOuterConeAngle(Cone); L->SetInnerConeAngle(Cone * 0.55f); L->SetAttenuationRadius(420.f); L->SetSourceRadius(2.5f); L->SetCastShadows(true); L->SetVisibility(false); L->MaxDrawDistance = 1600.f; L->MaxDistanceFadeRange = 300.f;
	L->RegisterComponent(); return L;
}

void AA9SirenRoom::Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch, float Loud) const
{
	if (bQuiet) { return; }
	USoundWave* S = A9SirenRoom::Wave(*FString::Printf(TEXT("%s_%d"), Name, FMath::RandRange(1, 3)));      // her sesin üç alışı var
	if (UA9Ears* E = UA9Ears::Get(this); E && S) { E->Strike(S, At, Level, Pitch * FMath::FRandRange(0.97f, 1.03f), Loud); }
}

UAudioComponent* AA9SirenRoom::Voice(int32 Part, const TCHAR* Name, float Level, bool bLoop)
{
	USoundWave* S = A9SirenRoom::Wave(Name);
	if (!S || !Comps.IsValidIndex(Part)) { return nullptr; }
	S->bLooping = bLoop;
	UAudioComponent* C = NewObject<UAudioComponent>(this);
	C->bAutoDestroy = false; C->SetupAttachment(Comps[Part]); C->AttenuationSettings = Near; C->SetSound(S); C->SetVolumeMultiplier(Level); C->RegisterComponent(); C->Play();
	Loops.Add(Part, C); return C;
}

void AA9SirenRoom::Turn(int32 i, float Degrees) { if (Comps.IsValidIndex(i)) { Comps[i]->SetRelativeRotation(FQuat(Parts[i].Axis.GetSafeNormal(), FMath::DegreesToRadians(Degrees))); } }
void AA9SirenRoom::Glow(int32 i, float K) { if (Comps.IsValidIndex(i)) { Comps[i]->SetCustomPrimitiveDataFloat(1, K); } }

void AA9SirenRoom::Smash(int32 i)
{
	if (bBroken) { return; }
	bBroken = true; Swing = 1.f;
	if (PGlass >= 0) { Moves[PGlass].bOn = true; Comps[PGlass]->SetVisibility(false); Comps[PGlass]->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
	if (Pane) { Pane->SetVisibility(false); }
	if (Letter.IsValid()) { Letter->bFixed = false; }
	Hear(TEXT("Cam"), Comps[i]->Bounds.Origin, 0.95f, 1.f, 0.4f);
	UE_LOG(LogA9SirenRoom, Display, TEXT("[A9] SIREN ODASI: cam kirildi, mektup %s"), Letter.IsValid() ? TEXT("alinabilir") : TEXT("YOK"));
}

void AA9SirenRoom::Use(int32 i, const APawn* Who)
{
	if (!Parts.IsValidIndex(i)) { return; }
	const FName K = Parts[i].Kind; FMove& M = Moves[i]; const FVector At = Comps[i]->Bounds.Origin;
	AA9Siren* S = Siren.Get();
	if (K == TEXT("Dugme"))
	{
		if (PCover >= 0 && !Moves[PCover].bOn) { Use(PCover, Who); return; }      // kapak kapalıysa el önce kapağı kaldırır
		Push = 1.f; Hear(TEXT("Dugme"), At, 0.8f);
		if (S && bPower)
		{
			const bool bStop = S->Running();
			S->Run(bStop ? 0.f : A9SirenRoom::Seconds[Dial]);
			Hear(TEXT("Kontaktor"), At + FVector(0, 0, -20), 0.9f, bStop ? 0.86f : 1.f, 0.2f);
			UE_LOG(LogA9SirenRoom, Display, TEXT("[A9] SIREN ODASI: %s (%.0f sn)"), bStop ? TEXT("durdu") : TEXT("calisti"), A9SirenRoom::Seconds[Dial]);
		}
		else { UE_LOG(LogA9SirenRoom, Display, TEXT("[A9] SIREN ODASI: hat yok, dugme is gormedi")); }
		return;
	}
	if (K == TEXT("Bicak"))
	{
		bPower = !bPower; M.bOn = bPower; Spark = bPower || (S && S->Running()) ? 1.f : 0.35f;
		Hear(bPower ? TEXT("Bicak_Kapa") : TEXT("Bicak_Ac"), At, 1.f, 1.f, 0.3f);
		if (!bPower && S) { S->Run(0.f); }
		if (bQuiet) { Spark = 0.f; Knife = bPower ? 0.f : Parts[i].Amount; Turn(i, Knife); }
		return;
	}
	if (K == TEXT("Secici")) { Dial = (Dial + 1) % 3; Hear(TEXT("Secici"), At, 0.75f, 0.95f + 0.05f * Dial); return; }
	if (K == TEXT("Cam") || K == TEXT("Cekic")) { Smash(i); return; }
	if (K == TEXT("Fener")) { bTorch = !bTorch; Hear(TEXT("Secici"), At, 0.5f, 1.3f); return; }
	if (i == PDesk) { bDesk = !bDesk; M.bOn = bDesk; Play(TEXT("Lamba"), At, 0.6f, bDesk ? 1.05f : 0.93f); return; }
	if (K == TEXT("Krank")) { Torque = 1.4f; Hear(TEXT("Krank"), At, 0.5f); return; }
	if (K == TEXT("Telsiz"))
	{
		bSet = !bSet; Hush(i, 0.05f); Hear(TEXT("Secici"), At, 0.6f, 1.15f);
		if (bSet) { Voice(i, *FString::Printf(TEXT("Telsiz%d"), 1 + Word), 0.75f, false); Word = (Word + 1) % A9SirenRoom::Words; }
		return;
	}
	if (K == TEXT("Telefon"))
	{
		M.bOn = !M.bOn; M.Want = M.bOn ? Parts[i].Amount : 0.f; M.bLive = true; Play(M.bOn ? TEXT("Tel_Kaldir") : TEXT("Tel_Koy"), At, 0.8f); Hush(i, 0.03f);
		if (M.bOn)      // kadransız hat: kaldırınca öteki uçta biri vardır
		{
			const bool bNow = S && (S->Running() || S->Turning() > 0.2f);
			Voice(i, bNow ? TEXT("Tel_Siren") : *FString::Printf(TEXT("Tel%d"), 1 + Line), 0.62f, false); if (!bNow) { Line = (Line + 1) % A9SirenRoom::Lines; }
		}
		return;
	}
	if (K == TEXT("Ibre") || K == TEXT("Lens") || K == TEXT("Saat")) { return; }
	if (K == TEXT("Kapak") || K == TEXT("Cekmece"))      // çelik dolap ve çekmece kendi sesiyle
	{
		M.bOn = !M.bOn; M.Want = M.bOn ? Parts[i].Amount : 0.f; M.bLive = true;
		Hear(i == PCover ? TEXT("Kucuk") : K == TEXT("Cekmece") ? (M.bOn ? TEXT("Cekmece_Ac") : TEXT("Cekmece_Kapa")) : (M.bOn ? TEXT("Dolap_Ac") : TEXT("Dolap_Kapa")), At, i == PCover ? 0.55f : 0.8f);
		return;
	}
	Super::Use(i, Who);
}

void AA9SirenRoom::Tick(float Dt)
{
	Super::Tick(Dt);
	Dt = FMath::Min(Dt, 0.05f);
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const APawn* Me = PC ? PC->GetPawn() : nullptr;
	const bool bClose = Me && FVector::DistSquared(Me->GetActorLocation(), GetActorLocation()) < FMath::Square(3000.0);
	const AA9Siren* S = Siren.Get(); const float W = S ? S->Turning() : 0.f; const bool bRun = S && S->Running();
	// Elle çevrilen siren: kolun torku, havanın yükü, yatak. Dişli kutusu 1:36, tam hızda kol dakikada 55 döner.
	Torque = FMath::Max(0.f, Torque - Dt);
	if (Torque > 0.f || HandW > 0.0)
	{
		HandW = FMath::Max(0.0, HandW + Dt * ((Torque > 0.f ? 0.62 : 0.0) - 0.60 * HandW * HandW - (HandW > 0.0 ? 0.030 : 0.0)));
		CrankAt = FMath::Fmod(CrankAt + static_cast<float>(HandW) * 330.f * Dt, 360.f); if (PCrank >= 0) { Turn(PCrank, CrankAt); }
		if (!Hand && PCrank >= 0) { USoundWave* X = LoadObject<USoundWave>(nullptr, TEXT("/Game/Florida/Siren/SW_SR_Dongu.SW_SR_Dongu"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (X) { X->bLooping = true; Hand = NewObject<UAudioComponent>(this); Hand->bAutoDestroy = false; Hand->bAutoActivate = false; Hand->SetupAttachment(Comps[PCrank]); Hand->AttenuationSettings = Near; Hand->SetSound(X); Hand->RegisterComponent(); } }
		if (Hand)
		{
			const float V = static_cast<float>(HandW);
			if (V > 0.05f && !Hand->IsPlaying()) { Hand->Play(); } else if (V <= 0.05f && Hand->IsPlaying()) { Hand->Stop(); }
			Hand->SetPitchMultiplier(FMath::Clamp(V * 1.28f, 0.05f, 1.6f)); Hand->SetVolumeMultiplier(0.75f * FMath::Pow(FMath::Clamp(V, 0.f, 1.f), 1.7f));
		}
	}
	if (PSet >= 0 && bSet) { if (const TObjectPtr<UAudioComponent>* C = Loops.Find(PSet); C && *C && !(*C)->IsPlaying()) { Hush(PSet, 0.01f); bSet = false; Hear(TEXT("Secici"), Comps[PSet]->Bounds.Origin, 0.4f, 1.3f); } }
	if (!bClose) { if (Desk) { Desk->SetVisibility(false); } return; }

	if (PKnife >= 0) { Knife = FMath::FInterpTo(Knife, bPower ? 0.f : Parts[PKnife].Amount, Dt, 16.f); Turn(PKnife, Knife); }
	if (Spark > 0.f) { Spark = FMath::Max(0.f, Spark - Dt * 7.f); Arc->SetVisibility(Spark > 0.f); Arc->SetIntensity(9000.f * Spark * FMath::FRandRange(0.4f, 1.f)); }
	Push = FMath::Max(0.f, Push - Dt * 4.f);
	if (PButton >= 0) { Comps[PButton]->SetRelativeLocation(Parts[PButton].At + Parts[PButton].Axis.GetSafeNormal() * 0.7 * FMath::Min(1.f, Push * 2.f)); }
	if (PDial >= 0) { DialAt = FMath::FInterpTo(DialAt, Parts[PDial].Amount * static_cast<float>(1 - Dial), Dt, 18.f); Turn(PDial, DialAt); }
	Rpm = FMath::FInterpTo(Rpm, W * 0.969f, Dt, 6.f); Amps = FMath::FInterpTo(Amps, bRun ? 0.58f + 0.36f * (1.f - W) : 0.f, Dt, 9.f);      // kalkışta akım yüksektir, çark hızlandıkça düşer
	const float Shake = bRun ? 0.004f * FMath::Sin(GetWorld()->GetTimeSeconds() * 61.f) : 0.f;
	if (PRpm >= 0) { Turn(PRpm, FMath::Abs(Parts[PRpm].Amount) * (Rpm + Shake - 0.5f)); }
	if (PAmp >= 0) { Turn(PAmp, FMath::Abs(Parts[PAmp].Amount) * (Amps + Shake - 0.5f)); }
	Glow(PLine, bPower ? 1.f : 0.f); Glow(PMotor, bRun ? 1.f : 0.f); Glow(PRun, W > 0.12f && FMath::Fmod(GetWorld()->GetTimeSeconds(), 0.9f) < 0.5f ? 1.f : 0.f);
	if (const AA9Sky* Sky = AA9Sky::Get(GetWorld()))
	{
		const double H = Sky->Hour; Turn(PHour, static_cast<float>(FMath::Fmod(H, 12.0) * 30.0)); Turn(PMin, static_cast<float>(FMath::Frac(H) * 360.0));
		const int32 Now = FMath::FloorToInt32(GetWorld()->GetTimeSeconds());
		if (Now != LastSec) { LastSec = Now; if (RoomAt(PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector) == 0 && PSec >= 0) { Hear(TEXT("Tik"), Comps[PSec]->Bounds.Origin, 0.10f, Now % 2 ? 1.f : 0.93f); } }
		SecAt = FMath::FInterpTo(SecAt, static_cast<float>(Now) * 6.f, Dt, 26.f); Turn(PSec, FMath::Fmod(SecAt, 360.f));
	}
	if (PHammer >= 0 && Swing > 0.f) { Swing = FMath::Max(0.f, Swing - Dt * 2.2f); Turn(PHammer, Parts[PHammer].Amount * FMath::Sin(PI * FMath::Min(1.f, Swing))); }
	if (Desk) { Desk->SetVisibility(bDesk); Desk->SetIntensity(1500.f); Glow(PDesk, bDesk ? 0.35f : 0.f); }
	if (Torch) { Torch->SetVisibility(bTorch); Torch->SetIntensity(9000.f); }
}

int32 AA9SirenRoom::RoomAt(const FVector& World) const
{
	const FVector L = GetActorTransform().InverseTransformPosition(World) * 0.01;
	return L.Z > -0.4 && L.Z < 2.6 && FMath::Abs(L.X) < 1.92 && FMath::Abs(L.Y) < 1.72 ? 0 : -1;
}

float AA9SirenRoom::Openness(const FVector& World) const
{
	if (RoomAt(World) < 0) { return 1.f; }
	const int32 D = Find(TEXT("KapiOn"));
	return 0.09f + (D != INDEX_NONE && Parts[D].Amount != 0.f ? 0.50f * FMath::Clamp(Moves[D].At / Parts[D].Amount, 0.f, 1.f) : 0.f);
}

FString AA9SirenRoom::Report() const
{
	return FString::Printf(TEXT("SIREN ODASI hat %d secici %d devir %.2f ibre %.2f akim %.2f el %.2f cam %d mektup %d siren %d | "), bPower ? 1 : 0, Dial, Siren.IsValid() ? Siren->Turning() : -1.f, Rpm, Amps, HandW, bBroken ? 1 : 0, Letter.IsValid() ? 1 : 0, Siren.IsValid() ? 1 : 0) + Super::Report();
}
