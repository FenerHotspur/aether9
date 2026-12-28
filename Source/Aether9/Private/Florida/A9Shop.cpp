#include "Florida/A9Shop.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Sky.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Shop, Log, All);

namespace A9Shop
{
	USoundWave* Wave(const FString& Code, const TCHAR* Name)
	{
		const FString P = FString::Printf(TEXT("/Game/Florida/Ses/SW_%s_%s.SW_%s_%s"), *Code, Name, *Code, Name);
		USoundWave* S = LoadObject<USoundWave>(nullptr, *P, nullptr, LOAD_NoWarn | LOAD_Quiet);
		static TSet<FString> Told;
		if (!S && !Told.Contains(P)) { Told.Add(P); UE_LOG(LogA9Shop, Error, TEXT("[A9] EKSIK SES: %s"), *P); }
		return S;
	}
}

bool AA9Shop::Keeps(FName K) const { return AA9House::Keeps(K) && K != TEXT("Krank") && K != TEXT("Saat") && K != TEXT("Terazi") && K != TEXT("TeraziIbre"); }

void AA9Shop::BeginPlay()
{
	Super::BeginPlay();
	PFan = Find(TEXT("Pervane")); PHour = Find(TEXT("Akrep")); PMin = Find(TEXT("Yelkovan")); PSec = Find(TEXT("Saniye")); PNeedle = Find(TEXT("Ibre")); PPan = Find(TEXT("Tabla")); PMill = Find(TEXT("Degirmen")); PDoor = Find(TEXT("KapiOn")); PCold = Find(TEXT("Dolap0"));
	LampWant[0] = 1.f; bLampDirty = true;
	if (const int32 S = Find(TEXT("LmbSalon")); S != INDEX_NONE) { Moves[S].bOn = true; Moves[S].At = Moves[S].Want = Parts[S].Amount; Pose(S); }
	if (PFan >= 0) { Moves[PFan].bOn = true; }
	if (PCold >= 0) { Loop(PCold, TEXT("BuzUgultu"), 0.42f); }
	Lamps(0.f);
}

void AA9Shop::Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch, float Loud) const
{
	if (bQuiet) { return; }
	USoundWave* S = A9Shop::Wave(Code, *FString::Printf(TEXT("%s_%d"), Name, FMath::RandRange(1, 3)));
	if (UA9Ears* E = UA9Ears::Get(this); E && S) { E->Strike(S, At, Level, Pitch * FMath::FRandRange(0.97f, 1.03f), Loud); }
}

void AA9Shop::Turn(int32 i, float Degrees) { if (Comps.IsValidIndex(i)) { Comps[i]->SetRelativeRotation(FQuat(Parts[i].Axis.GetSafeNormal(), FMath::DegreesToRadians(Degrees))); } }

void AA9Shop::Use(int32 i, const APawn* Who)
{
	if (!Parts.IsValidIndex(i)) { return; }
	const FName K = Parts[i].Kind; FMove& M = Moves[i]; const FVector At = Comps[i]->Bounds.Origin;
	if (K == TEXT("Pervane")) { bFan = !bFan; M.bOn = bFan; Hear(TEXT("Dugme"), At, 0.4f, 0.8f); return; }
	if (K == TEXT("Terazi") || K == TEXT("TeraziIbre")) { Pressed = 1.2f; Hear(TEXT("Terazi"), At, 0.6f); return; }      // el tablaya basar: ibre gerçekten tartar
	if (K == TEXT("Krank")) { Torque = 1.1f; M.bOn = true; return; }
	if (K == TEXT("Saat")) { return; }
	if (K == TEXT("Kavanoz"))      // kapak kalkar, yana konur; yine basınca yerine oturur
	{
		M.bOn = !M.bOn; Hear(M.bOn ? TEXT("Kavanoz_Ac") : TEXT("Kavanoz_Kapa"), At, 0.6f, 0.95f + 0.05f * (i % 3));
		Comps[i]->SetRelativeLocationAndRotation(Parts[i].At + (M.bOn ? FVector(9.0, 13.0, -15.5) : FVector::ZeroVector), M.bOn ? FRotator(0.0, 30.0, 0.0) : FRotator::ZeroRotator);
		return;
	}
	if (K == TEXT("Cekmece"))
	{
		M.bOn = !M.bOn; M.Want = M.bOn ? Parts[i].Amount : 0.f; M.bLive = true;
		Hear(M.bOn ? TEXT("Kasa_Ac") : TEXT("Kasa_Kapa"), At, 0.85f, 1.f, M.bOn ? 0.15f : 0.f);
		return;
	}
	if (K == TEXT("Kapak"))
	{
		M.bOn = !M.bOn; M.Want = M.bOn ? Parts[i].Amount : 0.f; M.bLive = true;
		const bool bChest = Parts[i].Name == TEXT("Buzluk");
		Hear(bChest ? (M.bOn ? TEXT("Sandik_Ac") : TEXT("Sandik_Kapa")) : (M.bOn ? TEXT("Dolap_Ac") : TEXT("Dolap_Kapa")), At, 0.8f);
		return;
	}
	Super::Use(i, Who);
}

void AA9Shop::Tick(float Dt)
{
	Super::Tick(Dt);
	Dt = FMath::Min(Dt, 0.05f);
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const APawn* Me = PC ? PC->GetPawn() : nullptr;
	// Kapı çanı: kanat açılırken ve kapanırken yaya vurur.
	if (PDoor >= 0 && Parts[PDoor].Amount != 0.f)
	{
		const float Now = FMath::Abs(Moves[PDoor].At / Parts[PDoor].Amount);
		if ((DoorWas < 0.12f) != (Now < 0.12f) && !bQuiet) { Hear(TEXT("Can"), GetActorTransform().TransformPosition(FVector(36.0, 590.0, 216.0)), 0.75f, 1.f, 0.2f); }
		DoorWas = Now;
	}
	if (!Me || FVector::DistSquared(Me->GetActorLocation(), GetActorLocation()) > FMath::Square(3500.0)) { return; }
	FanW = FMath::FInterpTo(FanW, bFan ? 1.f : 0.f, Dt, bFan ? 0.6f : 0.25f);      // ağır kanatlar yavaş hızlanır, daha yavaş durur
	if (PFan >= 0 && FanW > 0.002f) { FanAt = FMath::Fmod(FanAt + FanW * 390.f * Dt, 360.f); Turn(PFan, FanAt); }
	// Terazi: yay ve kütle; ibre hedefi geçer, sallanıp durur.
	Pressed = FMath::Max(0.f, Pressed - Dt); const float Want = Pressed > 0.f ? 0.62f : 0.f;
	if (FMath::Abs(Needle - Want) > 0.0005f || FMath::Abs(NeedleV) > 0.0005f)
	{
		NeedleV += ((Want - Needle) * 190.f - NeedleV * 4.6f) * Dt; Needle += NeedleV * Dt;
		if (PNeedle >= 0) { Turn(PNeedle, FMath::Abs(Parts[PNeedle].Amount) * (FMath::Clamp(Needle, -0.02f, 1.f) - 0.5f)); }
		if (PPan >= 0) { Comps[PPan]->SetRelativeLocation(Parts[PPan].At - FVector(0.0, 0.0, 1.2 * Needle)); }
	}
	else if (PNeedle >= 0 && Needle != Want) { Needle = Want; Turn(PNeedle, FMath::Abs(Parts[PNeedle].Amount) * (Needle - 0.5f)); }
	// Kahve değirmeni: kolu el çevirir, çark ağırdır; çekirdek kırıldıkça ses gelir.
	Torque = FMath::Max(0.f, Torque - Dt);
	if (Torque > 0.f || MillW > 0.f)
	{
		MillW = FMath::Max(0.f, MillW + Dt * ((Torque > 0.f ? 1.9f : 0.f) - 0.55f * MillW - (MillW > 0.f ? 0.25f : 0.f))); MillAt = FMath::Fmod(MillAt + MillW * 210.f * Dt, 360.f); Turn(PMill, MillAt);
		if (!Mill && PMill >= 0) { if (USoundWave* S = A9Shop::Wave(Code, TEXT("Degirmen"))) { S->bLooping = true; Mill = NewObject<UAudioComponent>(this); Mill->bAutoDestroy = false; Mill->bAutoActivate = false; Mill->SetupAttachment(Comps[PMill]); Mill->AttenuationSettings = Near; Mill->SetSound(S); Mill->RegisterComponent(); } }
		if (Mill)
		{
			if (MillW > 0.12f && !Mill->IsPlaying()) { Mill->Play(); } else if (MillW <= 0.12f && Mill->IsPlaying()) { Mill->Stop(); }
			Mill->SetPitchMultiplier(FMath::Clamp(0.55f + 0.30f * MillW, 0.5f, 1.4f)); Mill->SetVolumeMultiplier(FMath::Clamp(MillW * 0.55f, 0.f, 0.9f));
		}
		Grind += MillW * Dt; if (Grind > 6.f) { Grind = 0.f; ++Ground; }
	}
	if (const AA9Sky* Sky = AA9Sky::Get(GetWorld()))
	{
		const double H = Sky->Hour; Turn(PHour, static_cast<float>(FMath::Fmod(H, 12.0) * 30.0)); Turn(PMin, static_cast<float>(FMath::Frac(H) * 360.0));
		const int32 Now = FMath::FloorToInt32(GetWorld()->GetTimeSeconds()); LastSec = Now; SecAt = FMath::FInterpTo(SecAt, static_cast<float>(Now) * 6.f, Dt, 26.f); Turn(PSec, FMath::Fmod(SecAt, 360.f));
	}
}

int32 AA9Shop::RoomAt(const FVector& World) const
{
	const FVector L = GetActorTransform().InverseTransformPosition(World) * 0.01;
	return L.Z > -0.4 && L.Z < Half.Z && FMath::Abs(L.X) < Half.X && FMath::Abs(L.Y) < Half.Y + 0.1 ? 0 : -1;
}

float AA9Shop::Openness(const FVector& World) const
{
	if (RoomAt(World) < 0) { return 1.f; }
	return 0.11f + (PDoor >= 0 && Parts[PDoor].Amount != 0.f ? 0.45f * FMath::Clamp(Moves[PDoor].At / Parts[PDoor].Amount, 0.f, 1.f) : 0.f);
}

FString AA9Shop::Report() const { return FString::Printf(TEXT("DUKKAN %s vantilator %.2f terazi %.2f degirmen %.2f cekilen %d | "), *Code, FanW, Needle, MillW, Ground) + Super::Report(); }
