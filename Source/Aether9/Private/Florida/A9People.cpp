// A9People.cpp : bkz. A9People.h.
#include "Florida/A9People.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Florida/A9Crane.h"
#include "Florida/A9Garage.h"
#include "Florida/A9Recovery.h"
#include "Florida/A9Sky.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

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
	// Yer yalnızca yerdir: araç, dorse ve yük basılacak zemin sayılmaz. Sayılınca Eddie kamyonunun damına çıkıyordu (sahip, 29 Aralık 11:16).
	for (int32 i = 0; i < 6; ++i)
	{
		if (!GetWorld()->LineTraceSingleByChannel(H, FVector(P.X, P.Y, P.Z + 90.0), FVector(P.X, P.Y, P.Z - 400.0), ECC_WorldStatic, Q)) { return -1.0e6; }
		const AActor* On = H.GetActor(); if (!On || !(On->IsA<APawn>() || On->IsA<AA9Cargo>())) { return H.ImpactPoint.Z; }
		Q.AddIgnoredActor(On);
	}
	return -1.0e6;
}

bool UA9People::Wanted(FVector& At, double& Face, bool& bSit, TArray<FVector, TInlineAllocator<4>>& Path, double& Face2) const
{
	bSit = false; Face2 = 0.0;
	if (bPinned) { At = Pinned; Face = PinYaw; return true; }
	if (const UA9Recovery* Job = UA9Recovery::Get(GetWorld()); Job && Job->Running())
	{
		if (!Job->EddieAt(At, Face, bSit)) { return false; }
		// Beklerken kamyonunun burnuna yürür, ızgaraya bakar, geri gelir. Yol kaputun dışından dolanır.
		if (!bSit) { const FTransform T(FRotator(0.0, Face - 28.0, 0.0), At); Path = { T.TransformPosition(FVector(150.0, 5.0, 0.0)), T.TransformPosition(FVector(135.0, 195.0, 0.0)) }; Face2 = Face - 28.0 + 180.0; }
		return true;
	}
	if (const AA9Garage* Bay = AA9Garage::Get(GetWorld()))      // kendi gözünün önünde, kapıya dönük
	{
		const FTransform T = Bay->TruckAt(); At = T.TransformPosition(FVector(330.0, 95.0, 20.0)); Face = T.Rotator().Yaw + 12.0; Path = { T.TransformPosition(FVector(600.0, 40.0, 20.0)) }; Face2 = T.Rotator().Yaw - 24.0; return true;      // ikinci yeri: önlüğün ucu, yola bakar
	}
	return false;
}

void UA9People::Read()
{
	bRead = true; TArray<FString> Rows; const FString P = FPaths::ProjectContentDir() / TEXT("Data/Florida/agizlar.txt"); if (!FFileHelper::LoadFileToStringArray(Rows, *P)) { UE_LOG(LogA9People, Error, TEXT("[A9] EKSIK: %s"), *P); return; }
	for (const FString& Row : Rows) { FString K, H; if (!Row.Split(TEXT("|"), &K, &H)) { continue; } TArray<uint8> B; B.SetNumUninitialized(H.Len() / 2); HexToBytes(H, B.GetData()); Mouths.Add(K, MoveTemp(B)); }
}

FString UA9People::Pick() const
{
	const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const double H = Sky ? Sky->Hour : 12.0; const UA9Recovery* Job = UA9Recovery::Get(GetWorld()); TArray<FString> Can;
	if (Seen > 25.f) { Can.Add(TEXT("EdBakma")); } if (Sky && Sky->Raining() > 0.12f) { Can.Add(TEXT("EdYagmur")); } if (Job && Job->Over()) { Can.Add(Job->Saved() ? TEXT("EdKurtuldu") : TEXT("EdYandi")); }
	if (H > 18.8 || H < 4.5) { Can.Add(TEXT("EdGece")); } if (H >= 4.5 && H < 11.5) { Can.Add(TEXT("EdSabah")); } if (Sky && Sky->Celsius() > 30.f && H > 11.0 && H < 17.5) { Can.Add(TEXT("EdSicak")); } Can.Add(TEXT("EdYine"));
	// En uzun süredir söylenmemiş olan; hiç söylenmemişler sırayla önce gelir. "Yine sen" ilk karşılaşmada söylenmez.
	int32 Best = MAX_int32; FString Out; for (const FString& C : Can) { if (C == TEXT("EdYine") && !Told.Num()) { continue; } const int32 k = Told.FindLast(C); if (k < Best) { Best = k; Out = C; } } return Out.IsEmpty() ? FString(TEXT("EdYine")) : Out;
}

void UA9People::Talk(const FString& Id)
{
	if (!Eddie || !Now.IsEmpty() || bSat) { return; } if (!bRead) { Read(); } const FString K = Id.IsEmpty() ? Pick() : Id; USoundBase* S = UA9Recovery::Clip(K); if (!S) { return; }
	if (!Voice)
	{
		Voice = NewObject<UAudioComponent>(Eddie); Voice->bAutoDestroy = false; Voice->bAllowSpatialization = true; Voice->bOverrideAttenuation = true; FSoundAttenuationSettings& A = Voice->AttenuationOverrides; A.bAttenuate = true; A.bSpatialize = true; A.AttenuationShapeExtents = FVector(140.f); A.FalloffDistance = 2200.f; A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound;
		Voice->SetupAttachment(Eddie->GetRootComponent()); Voice->SetUsingAbsoluteLocation(true); Voice->RegisterComponent();
	}
	Voice->SetSound(S); Voice->SetWorldLocation(Feet + FVector(0, 0, 162.0)); Voice->Play(); Now = K; NowT = 0.f; NowLong = S->GetDuration(); QuietIn = 160.f; Told.Add(K); if (Told.Num() > 24) { Told.RemoveAt(0); }
	UA9Recovery::Caption(this, K, NowLong); UE_LOG(LogA9People, Display, TEXT("[A9] INSAN Eddie soyledi: %s, %.1f sn, agiz karesi %d"), *K, NowLong, Mouths.Contains(K) ? Mouths[K].Num() / 2 : 0);
}

void UA9People::Tick(float Dt)
{
	Super::Tick(Dt); if (bNone) { return; }
	const APlayerController* Pc = UGameplayStatics::GetPlayerController(GetWorld(), 0); if (!Pc || !Pc->PlayerCameraManager) { return; }
	const FVector Cam = Pc->PlayerCameraManager->GetCameraLocation(); FVector At; double Face = 0.0, Face2 = 0.0; bool bSit = false; TArray<FVector, TInlineAllocator<4>> Path;
	const bool bWant = Wanted(At, Face, bSit, Path, Face2); const double Far = bWant ? FVector::Dist(Cam, At) * 0.01 : 1.0e6;
	if (!bWant || Far > 170.0) { if (Eddie && bThere) { Eddie->SetActorHiddenInGame(true); if (Rag) { Rag->SetHiddenInGame(true); } bThere = false; } if (Ask) { Ask->SetActorEnableCollision(false); } if (Voice && !Now.IsEmpty()) { Voice->Stop(); } Now.Reset(); return; }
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
	// Yeri çok değiştiyse (başka sahne) görülmezken geçer; yoksa yürür.
	if (!bThere || bSat != bSit || bPinned || FVector::Dist2D(At, Home) > 60.0)
	{
		const bool bShown = bThere && Far < 60.0 && !bPinned && !bSit && !bSat;
		if (!bShown || FVector::Dist2D(At, Home) > 60.0)
		{
			const double Z = bSit ? At.Z : Floor(At); if (Z < -9.0e5) { return; }
			if (!bThere || bSat != bSit || FVector::Dist2D(At, Feet) > (bShown ? 1500.0 : 60.0) || (bPinned && FVector::Dist2D(At, Home) > 1.0)) { Feet = FVector(At.X, At.Y, Z); Yaw = Face; Steps.Set(Feet, Yaw); PathAt = 0; bAway = false; }
			Home = At; bSat = bSit; bThere = true; Eddie->SetActorHiddenInGame(false); if (Rag) { Rag->SetHiddenInGame(bSit); }
		}
	}
	if (bSit) { Feet = At; Yaw = Face; Home = At; }
	Clock += Dt;
	const FRotator R(0.0, Yaw, 0.0); const FVector Fwd = R.Vector(), Right = FRotationMatrix(R).GetUnitAxis(EAxis::Y);
	// Biri yaklaşınca bakar; bakış açısı yanlarda kalırsa işine döner.
	const FVector To = Cam - (Feet + FVector(0, 0, 165.0)); const bool bNear = To.Size() < 520.0 && FVector::DotProduct(To.GetSafeNormal2D(), Fwd) > -0.15;
	Notice = FMath::FInterpTo(Notice, bNear ? 1.f : 0.f, Dt, bNear ? 3.2f : 0.9f); Seen = bNear ? Seen + Dt : 0.f;
	FA9BodyAct Act; Act.Still = 1.f; FVector Hips = Feet + FVector(0, 0, Eddie->HipUp()); bool bHere = true;
	if (!bSit)
	{
		// İki yeri vardır; 18-34 saniyede bir ötekine yürür. Biri yanındayken gitmez.
		const int32 N = Path.Num(); PathAt = FMath::Clamp(PathAt, 0, N); const FVector Goal = PathAt == 0 ? At : Path[PathAt - 1]; const bool bEnd = PathAt == (bAway ? N : 0);
		const double Turn = bEnd ? (bAway ? Face2 : Face) : FMath::RadiansToDegrees(FMath::Atan2(Goal.Y - Steps.P.Y, Goal.X - Steps.P.X));
		const bool bDone = Steps.Go(FMath::Min(Dt, 0.05f), *Eddie, Goal, Turn, bNear && Seen > 0.4f && !Steps.Moving() ? 0.0 : 98.0, [this](const FVector& X) { const double Z = Floor(X); return Z < -9.0e5 ? X.Z : Z; }, Act, Hips);
		Feet = FVector(Steps.P.X, Steps.P.Y, Steps.Up); Yaw = Steps.Yaw; bHere = bEnd && bDone;
		if (!bEnd && FVector::Dist2D(Steps.P, Goal) < (Steps.Moving() ? 26.0 : 4.0)) { PathAt += bAway ? 1 : -1; }
		if (bHere) { if ((StayIn -= Dt) < 0.f && !bNear && N > 0) { bAway = !bAway; StayIn = FMath::FRandRange(18.f, 34.f); PathAt = FMath::Clamp(PathAt + (bAway ? 1 : -1), 0, N); } }
	}
	// Göz bir noktada donmaz: 0,3-1,2 sn'de bir derecenin üçte biri kadar sıçrar (INSAN_KITABI.md).
	JumpIn -= Dt; if (JumpIn <= 0.f) { JumpIn = FMath::FRandRange(0.3f, 1.2f); Jitter = FMath::VRand() * 0.006 * To.Size(); }
	// Söz: yanına gelene kendisi selam verir, sonra E ile sorulur. Görev konuşurken susar.
	const UA9Recovery* Job = UA9Recovery::Get(GetWorld()); const bool bFree = !bSit && !(Job && Job->Running()); QuietIn -= Dt;
	if (!Ask) { Ask = GetWorld()->SpawnActor<AA9Handy>(); if (Ask) { Ask->Box->SetBoxExtent(FVector(26.0, 26.0, 60.0)); Ask->Do = [this](AA9Handy*) { Talk(); }; } }
	if (Ask) { Ask->SetActorEnableCollision(bFree && Now.IsEmpty()); Ask->SetActorLocation(Feet + FVector(0, 0, 125.0)); }
	if (bFree && Now.IsEmpty() && QuietIn <= 0.f && To.Size() < 330.0 && Seen > 1.3f && !Steps.Moving()) { Talk(); }
	FVector2D Mouth = FVector2D::ZeroVector; const bool bTalk = !Now.IsEmpty();
	if (bTalk)
	{
		if (Voice) { Voice->SetWorldLocation(Feet + FVector(0, 0, 162.0)); }
		if (const TArray<uint8>* B = Mouths.Find(Now)) { const float X = FMath::Max(NowT + 0.02f, 0.f) * 50.f; const int32 i = FMath::FloorToInt32(X), N = B->Num() / 2; if (i + 1 < N) { const float F = X - i; Mouth.X = FMath::Lerp((*B)[i * 2], (*B)[i * 2 + 2], F) / 255.f; Mouth.Y = FMath::Lerp((*B)[i * 2 + 1], (*B)[i * 2 + 3], F) / 127.5f - 1.f; } }
		NowT += Dt; if (NowT > NowLong) { Now.Reset(); }
	}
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
		const double Rest = Steps.Moving() ? 0.0 : 1.0; Hips += (Right * Lean + FVector(0, 0, -0.25 * FMath::Abs(Lean))) * Rest;
		// Bez sol avuçta durur, sağ el üstünde döner; bakarken yavaşlar, iki saniye sonra durur.
		const double Busy = 1.0 - 0.92 * FMath::Clamp((Seen - 0.8f) / 1.6f, 0.f, 1.f), W = Clock * 4.6;
		const FVector Mid = Hips + Fwd * 27.0 + FVector(0, 0, 15.0);
		HoldUp = FMath::FInterpTo(HoldUp, Steps.Moving() ? 0.f : 1.f, Dt, 3.f); Act.Use[0] = Act.Use[1] = HoldUp; Act.Curl[0] = 0.55f; Act.Curl[1] = 0.62f; Act.Bend = 3.f * (1.f - Notice);
		Act.Hand[0] = Mid - Right * 4.5 + FVector(0, 0, -1.5 + 0.5 * Busy * FMath::Sin(W * 0.5)); Act.Hand[1] = Mid + Right * (4.0 + 2.6 * Busy * FMath::Sin(W)) + FVector(0, 0, 2.6 + 1.3 * Busy * FMath::Cos(W)) + Fwd * (1.5 * Busy * FMath::Cos(W));
		Act.Smile = 0.35f * FMath::Clamp(Seen - 1.2f, 0.f, 1.f) * Notice; Act.Brow = 0.4f * Notice * FMath::Clamp(2.2f - Seen, 0.f, 1.f);
	}
	Eddie->Place(FTransform::Identity, Hips, static_cast<float>(Yaw));
	Eddie->Step(FMath::Min(Dt, 0.05f), FMath::Lerp(Work, Cam + Jitter, static_cast<double>(FMath::SmoothStep(0.f, 1.f, Notice))), bTalk, Mouth, Act);
	if (Rag && !bSit) { Rag->SetWorldLocationAndRotation(FMath::Lerp(Eddie->Palm(0), Eddie->Palm(1), 0.42 * HoldUp), FRotator(12.0, Yaw + 20.0 + 9.0 * FMath::Sin(Clock * 4.6f), 8.0)); }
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
	else if (A.Num() && A[0] == TEXT("yuru")) { S->Hurry(); }
	else if (A.Num() && A[0] == TEXT("konus")) { S->Talk(A.Num() > 1 ? A[1] : FString()); }
	else if (A.Num() && A[0] == TEXT("yanina"))
	{
		// Kamera: yüzünün önünde, göz yüksekliğinde (a9.Goz metre ister).
		const double D = A.Num() > 1 ? FCString::Atod(*A[1]) : 1.5, Turn = A.Num() > 2 ? FCString::Atod(*A[2]) : 0.0, Up = A.Num() > 3 ? FCString::Atod(*A[3]) : 1.62; const FVector F = S->Where() * 0.01, V = FRotator(0.0, S->Facing() + Turn, 0.0).Vector();
		const FVector Eye = F + V * D + FVector(0, 0, Up), See = F + FVector(0, 0, A.Num() > 4 ? FCString::Atod(*A[4]) : 1.58);
		if (GEngine) { GEngine->Exec(W, *FString::Printf(TEXT("a9.Goz %.3f %.3f %.3f %.3f %.3f %.3f %s"), Eye.X, Eye.Y, Eye.Z, See.X, See.Y, See.Z, A.Num() > 5 ? *A[5] : TEXT("50"))); }
	}
	UE_LOG(LogA9People, Display, TEXT("[A9] %s"), *S->State());
}));
