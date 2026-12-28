// A9People.cpp : bkz. A9People.h.
#include "Florida/A9People.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Florida/A9Garage.h"
#include "Florida/A9Recovery.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9People, Log, All);

namespace { constexpr int32 EddieIs = 64; }

bool UA9People::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer); if (!Super::ShouldCreateSubsystem(Outer) || !W || !W->IsGameWorld()) { return false; }
	return W->GetOutermost()->GetName().Contains(TEXT("L_A9_Florida_3km"));
}
TStatId UA9People::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9People, STATGROUP_Tickables); }

double UA9People::Floor(const FVector& P) const
{
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Insan), false, Eddie);
	return GetWorld()->LineTraceSingleByChannel(H, FVector(P.X, P.Y, P.Z + 90.0), FVector(P.X, P.Y, P.Z - 400.0), ECC_WorldStatic, Q) ? H.ImpactPoint.Z : -1.0e6;
}

bool UA9People::Wanted(FVector& At, double& Face, bool& bSit) const
{
	bSit = false;
	if (bPinned) { At = Pinned; Face = PinYaw; return true; }
	if (const UA9Recovery* Job = UA9Recovery::Get(GetWorld()); Job && Job->Running()) { return Job->EddieAt(At, Face, bSit); }
	if (const AA9Garage* Bay = AA9Garage::Get(GetWorld()))      // kendi gözünün önünde, kapıya dönük
	{
		const FTransform T = Bay->TruckAt(); At = T.TransformPosition(FVector(330.0, 95.0, 20.0)); Face = T.Rotator().Yaw + 12.0; return true;
	}
	return false;
}

void UA9People::Tick(float Dt)
{
	Super::Tick(Dt); if (bNone) { return; }
	const APlayerController* Pc = UGameplayStatics::GetPlayerController(GetWorld(), 0); if (!Pc || !Pc->PlayerCameraManager) { return; }
	const FVector Cam = Pc->PlayerCameraManager->GetCameraLocation(); FVector At; double Face = 0.0; bool bSit = false;
	const bool bWant = Wanted(At, Face, bSit); const double Far = bWant ? FVector::Dist(Cam, At) * 0.01 : 1.0e6;
	if (!bWant || Far > 170.0) { if (Eddie && bThere) { Eddie->SetActorHiddenInGame(true); if (Rag) { Rag->SetHiddenInGame(true); } bThere = false; } return; }
	if (!Eddie)
	{
		TryIn -= Dt; if (TryIn > 0.f) { return; } TryIn = 3.f;
		if (!AA9CrewBody::Has(EddieIs)) { bNone = true; UE_LOG(LogA9People, Error, TEXT("[A9] EKSIK MODEL: SK_A9_%02d (Eddie)"), EddieIs); return; }
		Eddie = GetWorld()->SpawnActor<AA9CrewBody>(); if (!Eddie || !Eddie->Init(EddieIs)) { bNone = true; if (Eddie) { Eddie->Destroy(); Eddie = nullptr; } UE_LOG(LogA9People, Error, TEXT("[A9] INSAN Eddie kurulamadi")); return; }
		Eddie->SetPower(1.f);
		TInlineComponentArray<UPrimitiveComponent*> Parts(Eddie); for (UPrimitiveComponent* C : Parts) { C->SetCastShadow(true); C->bCastDynamicShadow = true; C->MarkRenderStateDirty(); }      // güneşte duruyor: gölgesi vardır
		if (UStaticMesh* S = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Florida/Insan/SM_ED_Bez.SM_ED_Bez"), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			Rag = NewObject<UStaticMeshComponent>(Eddie); Rag->SetMobility(EComponentMobility::Movable); Rag->SetStaticMesh(S); Rag->SetCollisionEnabled(ECollisionEnabled::NoCollision); Rag->SetUsingAbsoluteLocation(true); Rag->SetUsingAbsoluteRotation(true); Rag->SetUsingAbsoluteScale(true); Rag->SetupAttachment(Eddie->GetRootComponent()); Rag->RegisterComponent();
		}
		UE_LOG(LogA9People, Display, TEXT("[A9] INSAN Eddie geldi, yer %s"), *At.ToCompactString());
	}
	if (!bThere || bSat != bSit || FVector::Dist2D(At, Feet) > 60.0)      // görülmezken yer değiştirir; görülürken yürüme gelene kadar yerinde kalır
	{
		if (bThere && !bPinned && !bSit && !bSat && Far < 60.0) { At = Feet; Face = Yaw; }
		else
		{
			const double Z = bSit ? At.Z : Floor(At); if (Z < -9.0e5) { return; }
			Feet = FVector(At.X, At.Y, Z); Yaw = Face; bSat = bSit; bThere = true; Eddie->SetActorHiddenInGame(false); if (Rag) { Rag->SetHiddenInGame(bSit); }
		}
	}
	else if (bSit) { Feet = At; Yaw = Face; }
	Clock += Dt;
	const FRotator R(0.0, Yaw, 0.0); const FVector Fwd = R.Vector(), Right = FRotationMatrix(R).GetUnitAxis(EAxis::Y);
	// Biri yaklaşınca bakar; bakış açısı yanlarda kalırsa işine döner.
	const FVector To = Cam - (Feet + FVector(0, 0, 165.0)); const bool bNear = To.Size() < 520.0 && FVector::DotProduct(To.GetSafeNormal2D(), Fwd) > -0.15;
	Notice = FMath::FInterpTo(Notice, bNear ? 1.f : 0.f, Dt, bNear ? 3.2f : 0.9f); Seen = bNear ? Seen + Dt : 0.f;
	FA9BodyAct Act; Act.Still = 1.f; FVector Hips = Feet + FVector(0, 0, Eddie->HipUp());
	// Göz bir noktada donmaz: 0,3-1,2 sn'de bir derecenin üçte biri kadar sıçrar (INSAN_KITABI.md).
	JumpIn -= Dt; if (JumpIn <= 0.f) { JumpIn = FMath::FRandRange(0.3f, 1.2f); Jitter = FMath::VRand() * 0.006 * To.Size(); }
	const FVector Work = Feet + Fwd * 62.0 + FVector(0, 0, 104.0) + Right * (6.0 * FMath::Sin(Clock * 0.35f));
	if (bSit)
	{
		Hips = Feet; Act.Sit = 1.f; Act.Use[0] = Act.Use[1] = 1.f; Act.Curl[0] = Act.Curl[1] = 0.85f;      // direksiyonda
		Act.Hand[0] = Hips + Fwd * 48.0 - Right * 17.0 + FVector(0, 0, 26.0); Act.Hand[1] = Hips + Fwd * 48.0 + Right * 17.0 + FVector(0, 0, 26.0);
	}
	else
	{
		// Ağırlık bir ayaktan ötekine geçer; ayaklar yerinde kalır.
		const double Lean = 1.7 * FMath::Sin(Clock * 0.21f) + 0.6 * FMath::Sin(Clock * 0.53f + 1.f);
		Hips += Right * Lean + FVector(0, 0, -1.6 - 0.25 * FMath::Abs(Lean)); Act.Stand = 1.f;
		Act.Foot[0] = Feet - Right * 11.5 + Fwd * 4.0; Act.Foot[1] = Feet + Right * 11.5 - Fwd * 3.0;
		// Bez sol avuçta durur, sağ el üstünde döner; bakarken yavaşlar, iki saniye sonra durur.
		const double Busy = 1.0 - 0.92 * FMath::Clamp((Seen - 0.8f) / 1.6f, 0.f, 1.f), W = Clock * 4.6;
		const FVector Mid = Hips + Fwd * 27.0 + FVector(0, 0, 15.0);
		Act.Use[0] = Act.Use[1] = 1.f; Act.Curl[0] = 0.55f; Act.Curl[1] = 0.62f; Act.Bend = 3.f * (1.f - Notice);
		Act.Hand[0] = Mid - Right * 4.5 + FVector(0, 0, -1.5 + 0.5 * Busy * FMath::Sin(W * 0.5)); Act.Hand[1] = Mid + Right * (4.0 + 2.6 * Busy * FMath::Sin(W)) + FVector(0, 0, 2.6 + 1.3 * Busy * FMath::Cos(W)) + Fwd * (1.5 * Busy * FMath::Cos(W));
		Act.Smile = 0.35f * FMath::Clamp(Seen - 1.2f, 0.f, 1.f) * Notice; Act.Brow = 0.4f * Notice * FMath::Clamp(2.2f - Seen, 0.f, 1.f);
	}
	Eddie->Place(FTransform::Identity, Hips, static_cast<float>(Yaw));
	Eddie->Step(FMath::Min(Dt, 0.05f), FMath::Lerp(Work, Cam + Jitter, static_cast<double>(FMath::SmoothStep(0.f, 1.f, Notice))), false, FVector2D::ZeroVector, Act);
	if (Rag && !bSit) { Rag->SetWorldLocationAndRotation(FMath::Lerp(Eddie->Palm(0), Eddie->Palm(1), 0.42), FRotator(12.0, Yaw + 20.0 + 9.0 * FMath::Sin(Clock * 4.6f), 8.0)); }
}

FString UA9People::State() const
{
	return FString::Printf(TEXT("INSAN Eddie %s yer %.2f %.2f %.2f yon %.0f bakis %.2f el payi %.1f %.1f | %s"), !Eddie ? TEXT("yok") : bSat ? TEXT("oturuyor") : bThere ? TEXT("duruyor") : TEXT("uzakta"), Feet.X * 0.01, Feet.Y * 0.01, Feet.Z * 0.01, Yaw, Notice, Eddie ? Eddie->Miss(0) : 0.f, Eddie ? Eddie->Miss(1) : 0.f, Eddie ? *Eddie->Report() : TEXT("-"));
}

static FAutoConsoleCommandWithWorldAndArgs GA9Man(TEXT("a9.Insan"), TEXT("a9.Insan durum | koy x y z yaw (m) | birak | yanina [uzaklik m] [aci]"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	UA9People* S = W ? W->GetSubsystem<UA9People>() : nullptr; if (!S) { UE_LOG(LogA9People, Display, TEXT("[A9] INSAN sistemi bu haritada yok")); return; }
	if (A.Num() > 4 && A[0] == TEXT("koy")) { S->Pin(FVector(FCString::Atod(*A[1]), FCString::Atod(*A[2]), FCString::Atod(*A[3])) * 100.0, FCString::Atod(*A[4])); }
	else if (A.Num() && A[0] == TEXT("birak")) { S->Unpin(); }
	else if (A.Num() && A[0] == TEXT("yanina"))
	{
		// Kamera: yüzünün önünde, göz yüksekliğinde (a9.Goz metre ister).
		const double D = A.Num() > 1 ? FCString::Atod(*A[1]) : 1.5, Turn = A.Num() > 2 ? FCString::Atod(*A[2]) : 0.0, Up = A.Num() > 3 ? FCString::Atod(*A[3]) : 1.62; const FVector F = S->Where() * 0.01, V = FRotator(0.0, S->Facing() + Turn, 0.0).Vector();
		const FVector Eye = F + V * D + FVector(0, 0, Up), See = F + FVector(0, 0, A.Num() > 4 ? FCString::Atod(*A[4]) : 1.58);
		if (GEngine) { GEngine->Exec(W, *FString::Printf(TEXT("a9.Goz %.3f %.3f %.3f %.3f %.3f %.3f %s"), Eye.X, Eye.Y, Eye.Z, See.X, See.Y, See.Z, A.Num() > 5 ? *A[5] : TEXT("50"))); }
	}
	UE_LOG(LogA9People, Display, TEXT("[A9] %s"), *S->State());
}));
