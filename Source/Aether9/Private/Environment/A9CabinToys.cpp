// A9CabinToys.cpp

#include "Environment/A9CabinToys.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Environment/A9CabinSubsystem.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Mission/A9FlightLog.h"
#include "Player/AstronautPawn.h"
#include "Radio/A9RadioSubsystem.h"
#include "Sound/SoundBase.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Toys, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarToys(TEXT("a9.Oyuncak"), -1, TEXT("Kokpitte ipte sallanan oyuncaklar: -1 = kazanılanlar, 0 = yok, 1 = hepsi."));
	TAutoConsoleVariable<float> CVarPhoto(TEXT("a9.FotoOne"), 0.f, TEXT("Test: aile fotoğraflarını yüzeyden öne al, cm."));
	TAutoConsoleVariable<FString> CVarToyAt(TEXT("a9.OyuncakYer"), TEXT(""), TEXT("Test: ilk oyuncağın bağlandığı yer, kokpit çerçevesinde 'x y z' cm."));

	struct FKind { const TCHAR* Mesh; const TCHAR* Stat; FVector At; double Length; float Yaw; };
	// Yerler kokpit v3 çerçevesinde (cm), komutanın gözünden (55, -40, 510): sol pencerenin iki üst köşesi ve pencereler arasındaki direk.
	const FKind Kinds[] = {
		{ TEXT("SM_OY_Turna"), nullptr, FVector(109, -24, 535), 7.0, 78.f },
		{ TEXT("SM_OY_Kukla"), TEXT("Landings"), FVector(109, -7, 533), 7.0, 188.f },
		{ TEXT("SM_OY_Roket"), TEXT("Dockings"), FVector(112, -62, 532), 6.0, 40.f },
		{ TEXT("SM_OY_Zil"), TEXT("Splashdowns"), FVector(111, 8, 533), 5.0, 0.f } };
	// Kuklanın eklemleri: iki omuz, iki kalça (gövde çerçevesi, cm).
	const FVector Joints[4] = { FVector(0, 1.18, -2.9), FVector(0, -1.18, -2.9), FVector(0, 0.5, -4.5), FVector(0, -0.5, -4.5) };
	// Kabinin ağırlık merkezine göre yaklaşık yeri: dönünce savrulma bundan doğar.
	const FVector CraftCentre(0, 0, 380);
}

bool UA9CabinToys::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}
TStatId UA9CabinToys::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9CabinToys, STATGROUP_Tickables); }

bool UA9CabinToys::Step(FString9& S, const FVector& G, const FVector& Omega, const FVector& Alpha, const FVector& Centre, double Dt)
{
	const int32 N = Beads - 1;
	for (int32 i = 1; i < Beads; ++i)
	{
		// Dönen çerçevede görünen ivmeler: Euler, merkezkaç ve Coriolis. Kabin havası ipi ve oyuncağı hafifçe yavaşlatır.
		const FVector V = (S.P[i] - S.Old[i]) / Dt, R = S.P[i] - Centre;
		const FVector A = G - FVector::CrossProduct(Alpha, R) - FVector::CrossProduct(Omega, FVector::CrossProduct(Omega, R)) - 2.0 * FVector::CrossProduct(Omega, V);
		const double Drag = FMath::Exp(-(i == N ? 0.22 : 2.4) * Dt);
		const FVector Next = S.P[i] + V * Drag * Dt + A * Dt * Dt;
		S.Old[i] = S.P[i];
		S.P[i] = Next;
	}
	for (int32 k = 0; k < 14; ++k)
	{
		for (int32 i = 0; i < N; ++i)
		{
			FVector D = S.P[i + 1] - S.P[i];
			const double L = D.Size();
			if (L <= S.Link || L < 1e-6) { continue; }      // ip yalnız çeker, itmez
			D *= (L - S.Link) / L;
			const double Wa = i == 0 ? 0.0 : 1.0, Wb = i + 1 == N ? 0.04 : 1.0;
			S.P[i] += D * (Wa / (Wa + Wb));
			S.P[i + 1] -= D * (Wb / (Wa + Wb));
		}
	}
	return FVector::Dist(S.P[0], S.P[N]) > S.Link * N * 0.985;
}

bool UA9CabinToys::SelfTest(FString& Out)
{
	// Ay'da 9 cm'lik ip: küçük salınımın süresi 2*pi*sqrt(L/g) = 1.48 s. Ağırlıksızken durgun oyuncak düşmez.
	auto Make = [](const FVector& Way) { FString9 S; S.Link = 9.0 / (Beads - 1); for (int32 i = 0; i < Beads; ++i) { S.P[i] = S.Old[i] = Way * (S.Link * i); } return S; };
	FString9 S = Make(FVector(FMath::Sin(0.15), 0, -FMath::Cos(0.15)));
	double First = -1, Last = -1; int32 Crossings = 0; double Was = S.P[Beads - 1].X;
	for (int32 i = 1; i < 120 * 8; ++i)
	{
		Step(S, FVector(0, 0, -162.0), FVector::ZeroVector, FVector::ZeroVector, FVector::ZeroVector, 1.0 / 120.0);
		const double X = S.P[Beads - 1].X;
		if ((X > 0) != (Was > 0)) { if (First < 0) { First = i; } Last = i; ++Crossings; }
		Was = X;
	}
	const double Period = Crossings > 2 ? 2.0 * (Last - First) / 120.0 / (Crossings - 1) : 0.0;
	FString9 Z = Make(FVector(0, 0, -0.6));
	const FVector From = Z.P[Beads - 1];
	for (int32 i = 0; i < 600; ++i) { Step(Z, FVector::ZeroVector, FVector::ZeroVector, FVector::ZeroVector, FVector::ZeroVector, 1.0 / 120.0); }
	const double Moved = FVector::Dist(From, Z.P[Beads - 1]);
	Out = FString::Printf(TEXT("ay salınımı %.2f s (beklenen 1.48), ağırlıksız kayma %.2f cm"), Period, Moved);
	return FMath::Abs(Period - 1.48) < 0.12 && Moved < 0.05;
}

void UA9CabinToys::Owned()
{
	const int32 Mode = CVarToys.GetValueOnGameThread();
	for (int32 i = 0; i < Toys.Num(); ++i)
	{
		const bool b = Mode > 0 || (Mode < 0 && (!Kinds[i].Stat || A9FlightLog::GetStat(Kinds[i].Stat) > 0.f));
		if (b != Toys[i].bOwned) { Toys[i].bOwned = b; UE_LOG(LogA9Toys, Display, TEXT("[A9] Oyuncak %s: %d"), Kinds[i].Mesh, b ? 1 : 0); }
	}
}

bool UA9CabinToys::Build()
{
	const UA9CabinSubsystem* Cabin = GetWorld()->GetSubsystem<UA9CabinSubsystem>();
	if (!Cabin || !Cabin->IsBuilt()) { return false; }
	auto Load = [](const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Immersion/Meshes/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); };
	UStaticMesh* Rod = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMaterialInterface* ThreadMat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_IM_KabloBeyaz.M_IM_KabloBeyaz"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UStaticMesh* Arm = Load(TEXT("SM_OY_KuklaKol"));
	UStaticMesh* Leg = Load(TEXT("SM_OY_KuklaBacak"));
	FActorSpawnParameters SP;
	SP.ObjectFlags |= RF_Transient;
	Holder = Rod && Arm && Leg ? GetWorld()->SpawnActor<AActor>(AActor::StaticClass(), Cabin->GetFrame(), SP) : nullptr;
	if (!Holder) { bFailed = true; UE_LOG(LogA9Toys, Warning, TEXT("[A9] Oyuncak varlıkları yok")); return false; }
	USceneComponent* Base = NewObject<USceneComponent>(Holder, TEXT("Kok"));
	Holder->SetRootComponent(Base);
	Base->SetMobility(EComponentMobility::Movable);
	Base->RegisterComponent();
	auto Make = [this, Base](UStaticMesh* Mesh)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Holder);
		C->SetupAttachment(Base);
		C->SetStaticMesh(Mesh);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(false);
		C->bReceivesDecals = false;
		C->SetVisibility(false);
		C->RegisterComponent();
		return C;
	};
	// Komutanın aile fotoğrafları (1957). Gülen kare başın sol üstünde, sigortaların yanındaki boş metalde; poz verdikleri kare soldaki duvarda, hep göz ucunda.
	auto Photo = [&](const TCHAR* Name, const FVector& At, const FVector& Out)
	{
		UStaticMesh* M = Load(Name);
		if (!M) { UE_LOG(LogA9Toys, Warning, TEXT("[A9] EKSIK VARLIK: %s"), Name); return; }
		const FVector Up = (FVector::UpVector - Out * Out.Z).GetSafeNormal(), Right = FVector::CrossProduct(Out, Up);
		UStaticMeshComponent* C = Make(M);
		C->SetRelativeLocationAndRotation(At + Out * 0.1, FMatrix(Right, Out, Up, FVector::ZeroVector).ToQuat());
		C->SetVisibility(true);
		Photos.Add({ C, At, Out });
	};
	Photo(TEXT("SM_IM_Foto_A"), FVector(91.0, -54.6, 536.8), FVector(0, UE_DOUBLE_INV_SQRT_2, -UE_DOUBLE_INV_SQRT_2));
	Photo(TEXT("SM_IM_Foto_B"), FVector(131.5, -92.0, 484.0), FVector(-0.7357, 0.6773, 0.0).GetSafeNormal());
	Toys.SetNum(UE_ARRAY_COUNT(Kinds));
	for (int32 i = 0; i < Toys.Num(); ++i)
	{
		FToy& T = Toys[i];
		UStaticMesh* Mesh = Load(Kinds[i].Mesh);
		if (!Mesh) { bFailed = true; UE_LOG(LogA9Toys, Warning, TEXT("[A9] Oyuncak yok: %s"), Kinds[i].Mesh); return false; }
		T.Body = Make(Mesh);
		if (i == 1) { for (int32 k = 0; k < 4; ++k) { T.Limbs.Add(Make(k < 2 ? Arm : Leg)); } }
		T.Cord.Link = Kinds[i].Length / (Beads - 1);
		T.Rot = FRotator(0.f, Kinds[i].Yaw, 0.f).Quaternion();
		for (int32 k = 0; k < Beads; ++k) { T.Cord.P[k] = T.Cord.Old[k] = Kinds[i].At - FVector(0, 0, T.Cord.Link * k); }
	}
	Threads = NewObject<UInstancedStaticMeshComponent>(Holder, TEXT("Ipler"));
	Threads->SetupAttachment(Base);
	Threads->SetMobility(EComponentMobility::Movable);
	Threads->SetStaticMesh(Rod);
	if (ThreadMat && ThreadMat->CheckMaterialUsage_Concurrent(MATUSAGE_InstancedStaticMeshes)) { Threads->SetMaterial(0, ThreadMat); }
	Threads->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Threads->SetCastShadow(false);
	Threads->bReceivesDecals = false;
	Threads->RegisterComponent();
	Pose.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), Toys.Num() * (Beads - 1));
	Threads->AddInstances(Pose, false, false);
	Ring = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Immersion/Audio/SW_IM_Zil.SW_IM_Zil"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	LastFrame = Cabin->GetFrame().GetRotation();
	Owned();
	return true;
}

void UA9CabinToys::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const APlayerController* PC = GetWorld()->HasBegunPlay() ? GetWorld()->GetFirstPlayerController() : nullptr;
	if (bFailed || !PC || !PC->PlayerCameraManager || !Cast<AAstronautPawn>(PC->GetPawn()) || (!Holder && !Build())) { return; }
	const float Dt = FMath::Clamp(DeltaTime, 0.001f, 0.05f);
	Clock += Dt;
	Look -= Dt;
	RingWait -= Dt;
	const bool bReport = Look <= 0.f;
	if (bReport) { Look = 2.f; Owned(); }
	const FTransform F = GetWorld()->GetSubsystem<UA9CabinSubsystem>()->GetFrame();
	const FVector Eye = F.InverseTransformPosition(PC->PlayerCameraManager->GetCameraLocation());
	const bool bShow = CVarToys.GetValueOnGameThread() != 0 && FVector::Dist(Eye, FVector(60, 0, 490)) < 130.0;
	Holder->SetActorTransform(F);
	// Sefer sahnesi kurulurken bütün aktörleri gizler; göz kabindeyse oyuncaklar ve fotoğraflar yeniden görünür.
	const bool bAway = FVector::Dist(Eye, FVector(60, 0, 490)) > 260.0;
	if (Holder->IsHidden() != bAway) { Holder->SetActorHiddenInGame(bAway); }
	Threads->SetVisibility(bShow);
	for (const FPhoto& Q : Photos) { if (Q.C) { Q.C->SetRelativeLocation(Q.At + Q.Out * (0.1 + CVarPhoto.GetValueOnGameThread())); } }

	// Kabindekilerin duyduğu ivme: serbest düşüşte sıfır; motorun itkisi ya da yere basan ayaklar verir.
	const FQuat Now = F.GetRotation();
	FQuat Turn = LastFrame.Inverse() * Now;
	Turn.EnforceShortestArcWith(FQuat::Identity);
	LastFrame = Now;
	FVector Omega = Turn.ToRotationVector() / Dt;
	if (Omega.SizeSquared() > 4.0) { Omega = FVector::ZeroVector; }      // sahne değişti, savrulma değil
	const FVector Alpha = ((Omega - LastOmega) / Dt).GetClampedToMaxSize(1.5);
	LastOmega = Omega;
	FVector G = FVector::ZeroVector;
	const AAstronautPawn* Pilot = Cast<AAstronautPawn>(PC->GetPawn());
	const ASpacecraftActor* Craft = Cast<ASpacecraftActor>(Pilot->GetAttachParentActor());
	if (const USpacecraftFlightComponent* Flight = Craft ? Craft->FindComponentByClass<USpacecraftFlightComponent>() : nullptr)
	{
		const float Throttle = Flight->GetActualThrottle() * Flight->GetThrustScale();
		Rest = Craft->HasLanded() && Throttle < 0.02f ? Rest + Dt : 0.f;
		if (Rest > 0.6f) { G = F.InverseTransformVectorNoScale(Flight->GetGravityDirection()) * Flight->GetGravityAccel(); }
		else { G = FVector(0, 0, -100.0 * Throttle * Flight->GetMaxMainThrustN() / FMath::Max(Flight->GetCurrentMass(), 500.f)); }
		// Motorun titreşimi: ipi çok hafif oynatır.
		G.X += Throttle * 9.0 * FMath::Sin(Clock * 31.f);
		G.Y += Throttle * 9.0 * FMath::Sin(Clock * 27.f + 1.f);
	}
	const FVector Down = G.GetSafeNormal();
	const double Weight = G.Size();
	FVector At0;
	const bool bAt = At0.InitFromString(CVarToyAt.GetValueOnGameThread()) || [&At0]() { TArray<FString> W; CVarToyAt.GetValueOnGameThread().ParseIntoArrayWS(W); if (W.Num() == 3) { At0 = FVector(FCString::Atod(*W[0]), FCString::Atod(*W[1]), FCString::Atod(*W[2])); return true; } return false; }();

	for (int32 i = 0; i < Toys.Num(); ++i)
	{
		FToy& T = Toys[i];
		const bool bOn = bShow && T.bOwned;
		T.Body->SetVisibility(bOn);
		for (UStaticMeshComponent* L : T.Limbs) { L->SetVisibility(bOn); }
		const FVector Hook = bAt ? At0 + (Kinds[i].At - Kinds[0].At) : Kinds[i].At;
		T.Cord.P[0] = T.Cord.Old[0] = Hook;
		// Havalandırmanın çok hafif esintisi: ağırlıksızken oyuncak hiç donmaz.
		const FVector Air(1.1 * FMath::Sin(Clock * 0.31 + i * 2.1), 1.3 * FMath::Sin(Clock * 0.23 + i), 0.9 * FMath::Sin(Clock * 0.19 + i * 1.3));
		bool bTaut = false;
		const FVector Before = T.Cord.P[Beads - 1] - T.Cord.Old[Beads - 1];
		const int32 Steps = FMath::Clamp(FMath::CeilToInt(Dt * 120.f), 1, 6);
		const double H = Dt / Steps;
		for (int32 k = 0; k < Steps; ++k) { bTaut |= Step(T.Cord, G + Air, Omega, Alpha, CraftCentre, H); }
		FVector& P = T.Cord.P[Beads - 1];
		if (!FMath::IsFinite(P.X + P.Y + P.Z) || FVector::Dist(P, Hook) > Kinds[i].Length * 2.0) { for (int32 k = 0; k < Beads; ++k) { T.Cord.P[k] = T.Cord.Old[k] = Hook - FVector(0, 0, T.Cord.Link * k); } }
		// Ön cam ve tavan: içeride kalır.
		const FVector Kept(FMath::Clamp(P.X, 60.0, 116.5), P.Y, FMath::Min(P.Z, 552.0));
		if (!Kept.Equals(P, 1e-4)) { P = Kept; T.Cord.Old[Beads - 1] = Kept; }
		T.Taut = FMath::FInterpTo(T.Taut, Weight > 4.0 ? 1.f : 0.f, Dt, 4.f);

		// Gövde: ağırlık varken ipin ucunda dik durur, yokken yavaşça döner.
		const FVector Up = Weight > 4.0 ? (T.Cord.P[Beads - 3] - P).GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector) : T.Rot.GetUpVector();
		const FVector Lean = FVector::CrossProduct(T.Rot.GetUpVector(), Up);
		T.Spin += Lean * FMath::Min(Weight, 500.0) * 0.55 * Dt;
		T.Spin += (FVector(0.05 * FMath::Sin(Clock * 0.17 + i), 0.05 * FMath::Cos(Clock * 0.13 + i), 0.16 * FMath::Sin(Clock * 0.11 + i * 1.7)) - Omega * 0.4) * Dt;
		// Bükülen ip oyuncağı yavaşça eski yönüne çevirir: yüzü pilota dönük kalır.
		T.Spin.Z += FMath::Sin(FMath::DegreesToRadians(Kinds[i].Yaw - static_cast<float>(T.Rot.Rotator().Yaw))) * 1.1 * Dt;
		T.Spin.X -= T.Rot.GetUpVector().Y * (1.0 - T.Taut) * -0.5 * Dt;
		T.Spin.Y += T.Rot.GetUpVector().X * (1.0 - T.Taut) * -0.5 * Dt;
		T.Spin *= FMath::Exp(-(0.25 + 2.6 * T.Taut) * Dt);
		T.Spin = T.Spin.GetClampedToMaxSize(9.0);
		T.Rot = (FQuat::MakeFromRotationVector(T.Spin * Dt) * T.Rot).GetNormalized();
		T.Body->SetRelativeLocationAndRotation(P, T.Rot);

		// Kuklanın kolları: ağırlıkta sarkar, ağırlıksızken insan gibi öne doğru yükselir (nötr beden duruşu).
		const FVector Local = T.Rot.UnrotateVector(Weight > 4.0 ? Down : -T.Rot.GetUpVector());
		for (int32 k = 0; k < T.Limbs.Num(); ++k)
		{
			const float Hang = static_cast<float>(FMath::Atan2(-Local.X, -Local.Z)), Free = k < 2 ? -0.95f - 0.12f * k : -0.42f + 0.14f * (k - 2);
			const float Goal = FMath::Lerp(Free, Hang, T.Taut), Stiff = FMath::Lerp(1.2f, 60.f, T.Taut);
			T.LimbSpeed[k] += ((Goal - T.LimbAngle[k]) * Stiff + static_cast<float>(T.Spin.Y) * (k % 2 ? 3.f : 4.2f)) * Dt;
			T.LimbSpeed[k] *= FMath::Exp(-1.9f * Dt);
			T.LimbAngle[k] = FMath::Clamp(T.LimbAngle[k] + T.LimbSpeed[k] * Dt, -2.2f, 1.6f);
			T.Limbs[k]->SetRelativeLocationAndRotation(P + T.Rot.RotateVector(Joints[k]), T.Rot * FQuat(FVector::YAxisVector, T.LimbAngle[k]));
		}
		// Zil: gövdesi aniden yön değiştirince dili vurur. Kabinde hava var, ses duyulur.
		if (i == 3 && bOn && Ring && RingWait <= 0.f)
		{
			const double Jerk = ((P - T.Cord.Old[Beads - 1]) / H - Before / H).Size();
			if (Jerk > 6.0) { UGameplayStatics::PlaySound2D(this, Ring, FMath::GetMappedRangeValueClamped(FVector2f(6.f, 40.f), FVector2f(0.05f, 0.30f), static_cast<float>(Jerk)) * UA9RadioSubsystem::Ambient(this), FMath::FRandRange(0.98f, 1.03f)); RingWait = 0.45f; }
		}
		for (int32 k = 0; k < Beads - 1; ++k)
		{
			const FVector A = T.Cord.P[k], B = T.Cord.P[k + 1], D = B - A;
			const double L = D.Size();
			Pose[i * (Beads - 1) + k] = bOn && L > 0.01 ? FTransform(FRotationMatrix::MakeFromZ(D / L).ToQuat(), (A + B) * 0.5, FVector(0.0006, 0.0006, L / 100.0)) : FTransform(FQuat::Identity, Hook, FVector::ZeroVector);
		}
	}
	Threads->BatchUpdateInstancesTransforms(0, Pose, false, true, true);
	if (bReport)
	{
		const FVector W = Toys[0].Body->GetComponentLocation();
		UE_LOG(LogA9Toys, Verbose, TEXT("[A9] Oyuncak: goz %s turna %s dunya %s cerceve %s gorunur %d agirlik %.0f cizildi %.1f"), *Eye.ToCompactString(), *Toys[0].Cord.P[Beads - 1].ToCompactString(), *W.ToCompactString(), *F.GetLocation().ToCompactString(), Toys[0].Body->IsVisible() ? 1 : 0, Weight, GetWorld()->GetTimeSeconds() - Toys[0].Body->GetLastRenderTime());
	}
}
