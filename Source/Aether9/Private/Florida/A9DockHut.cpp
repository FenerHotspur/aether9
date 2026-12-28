#include "Florida/A9DockHut.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Ears.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Hut, Log, All);

AA9DockHut* AA9DockHut::Get(const UWorld* W) { if (W) { for (TActorIterator<AA9DockHut> It(W); It; ++It) { return *It; } } return nullptr; }
bool AA9DockHut::Keeps(FName K) const { return AA9House::Keeps(K) && K != TEXT("Giysi") && K != TEXT("Kart") && K != TEXT("Kagit") && K != TEXT("Basla"); }

void AA9DockHut::BeginPlay()
{
	Super::BeginPlay(); PCard = Find(TEXT("Kart")); PLever = Find(TEXT("SaatKol")); PSheet = Find(TEXT("YukKagidi"));
	if (Comps.IsValidIndex(PCard)) { CardAt = Comps[PCard]->GetRelativeTransform(); } if (Comps.IsValidIndex(PSheet)) { SheetAt = Comps[PSheet]->GetRelativeTransform(); }
}

int32 AA9DockHut::RoomAt(const FVector& World) const { const FVector L = GetActorTransform().InverseTransformPosition(World); return FMath::Abs(L.X) < 212.0 && FMath::Abs(L.Y) < 152.0 && L.Z > -40.0 && L.Z < 270.0 ? 0 : -1; }
float AA9DockHut::Openness(const FVector& World) const { const FVector L = GetActorTransform().InverseTransformPosition(World); const double Out = FMath::Max(FMath::Abs(L.X) - 205.0, FMath::Abs(L.Y) - 145.0); return static_cast<float>(FMath::Clamp(0.45 + Out / 90.0, 0.45, 1.0)); }      // ince tahta, açık kapı: liman içeriden de duyulur

void AA9DockHut::Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch) const
{
	const FString Base = FString(TEXT("/Game/Florida/AgirKurtarma/Ses/SW_AK_")) + Name; USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%s_%d"), *Base, FMath::RandRange(1, 3)), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!S) { S = LoadObject<USoundBase>(nullptr, *Base, nullptr, LOAD_NoWarn | LOAD_Quiet); }
	if (!S) { UE_LOG(LogA9Hut, Error, TEXT("[A9] EKSIK SES: %s"), *Base); return; } if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, At, Level, Pitch * FMath::FRandRange(0.98f, 1.02f)); }
}

void AA9DockHut::Use(int32 i, const APawn* Who)
{
	if (!Parts.IsValidIndex(i) || !Comps.IsValidIndex(i)) { return; } const FName K = Parts[i].Kind; const FVector At = Comps[i]->Bounds.Origin;
	auto Mark = [this](uint32 B, const TCHAR* What) { if (!(Done & B)) { Done |= B; UE_LOG(LogA9Hut, Display, TEXT("[A9] KULUBE %s"), What); } };
	// Kart ya da saatin kolu: aynı iş. Kart yarığa girer, kol iner, damga vurur, kart yerine döner.
	if (K == TEXT("Kart") || K == TEXT("Basla")) { if (PunchT < 0.f) { PunchT = 0.f; Hear(TEXT("CvKagit"), At, 0.5f); Mark(Punched, TEXT("kart basildi")); } return; }
	if (K == TEXT("Giysi")) { const bool bHat = Parts[i].Name == TEXT("Baret"); Hear(bHat ? TEXT("Kapak") : TEXT("CvKumas"), At, 0.7f, bHat ? 0.8f : 1.1f); Mark(bHat ? Hat : Gloved, bHat ? TEXT("baret takildi") : TEXT("eldiven alindi")); Comps[i]->SetVisibility(false); Comps[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision); return; }
	if (K == TEXT("Kagit")) { Hear(TEXT("CvKagit"), At, 0.6f); ReadT = ReadT < 0.f ? 0.f : FMath::Max(ReadT, 5.4f); Mark(Sheet, TEXT("yuk kagidi okundu")); return; }
	Super::Use(i, Who);
}

void AA9DockHut::Tick(float Dt)
{
	Super::Tick(Dt); Dt = FMath::Min(Dt, 0.05f);
	if (PunchT >= 0.f && Comps.IsValidIndex(PCard) && Comps.IsValidIndex(PLever))
	{
		const float Was = PunchT; PunchT += Dt; const FVector Slot(-179.0, 47.5, 119.0); const FVector Home = CardAt.GetLocation(); const float In = FMath::SmoothStep(0.f, 0.7f, PunchT) * (1.f - FMath::SmoothStep(1.7f, 2.4f, PunchT)), Down = FMath::SmoothStep(0.85f, 1.05f, PunchT) * (1.f - FMath::SmoothStep(1.2f, 1.6f, PunchT));
		Comps[PCard]->SetRelativeLocation(FMath::Lerp(Home, Slot, static_cast<double>(In)) + FVector(9.0 * FMath::Sin(UE_PI * In), 0.0, 5.0 * FMath::Sin(UE_PI * In)));
		// Kol menteşesinde döner: parça kendi yerel ekseninde modellendi.
		const FVector P = Parts[PLever].At; const FQuat Q(Parts[PLever].Axis.GetSafeNormal(), FMath::DegreesToRadians(Parts[PLever].Amount * Down)); Comps[PLever]->SetRelativeRotation(Q); Comps[PLever]->SetRelativeLocation(P);
		if (Was < 0.98f && PunchT >= 0.98f) { Hear(TEXT("CvDamga"), Comps[PLever]->Bounds.Origin, 0.9f); } if (PunchT > 2.5f) { PunchT = -1.f; Comps[PCard]->SetRelativeTransform(CardAt); }
	}
	if (ReadT >= 0.f && Comps.IsValidIndex(PSheet))
	{
		// Pano göze kalkar, altı saniye durur ya da ikinci dokunuşta iner.
		ReadT += Dt; const float Up = FMath::SmoothStep(0.f, 0.5f, ReadT) * (1.f - FMath::SmoothStep(6.f, 6.5f, ReadT)); const APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager) { return; }
		const FVector E = PC->PlayerCameraManager->GetCameraLocation(); const FRotator R = PC->PlayerCameraManager->GetCameraRotation(); const FMatrix Face = FRotationMatrix::MakeFromXZ(FRotationMatrix(R).GetUnitAxis(EAxis::Y), -R.Vector()); const FTransform Held(Face.ToQuat(), E + R.Vector() * 36.0 - FRotationMatrix(R).GetUnitAxis(EAxis::Z) * 3.0); FTransform Now; Now.Blend(SheetAt * GetActorTransform(), Held, Up); Comps[PSheet]->SetWorldTransform(Now);
		if (ReadT > 6.6f) { ReadT = -1.f; Comps[PSheet]->SetRelativeTransform(SheetAt); }
	}
}
