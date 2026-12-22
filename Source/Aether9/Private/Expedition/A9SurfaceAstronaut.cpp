// A9SurfaceAstronaut.cpp

#include "Expedition/A9SurfaceAstronaut.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Expedition/A9ExpeditionController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9MissionProgram.h"
#include "Navigation/A9NavigationSubsystem.h"
#include "Spacecraft/A9LandingGear.h"
#include "Spacecraft/SpacecraftActor.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9SurfaceWidget.h"

const AA9SurfaceAstronaut::FSampleKind AA9SurfaceAstronaut::Kinds[5] = {
	{ TEXT("Breccia"), TEXT("Breccia. Broken pieces, welded together by an old impact.") },
	{ TEXT("Basalt"), TEXT("Basalt. Cooled lava, dark and heavy, full of tiny bubbles.") },
	{ TEXT("Anorthosite"), TEXT("Anorthosite. Pale rock from the Moon's first crust.") },
	{ TEXT("Impact glass"), TEXT("Impact glass. Soil that melted in a flash, with orange beads.") },
	{ TEXT("Olivine"), TEXT("Olivine. Green crystals that formed deep below the surface.") } };

namespace
{
	FA9ExpeditionRecord& ExRecord(const UObject* O)
	{
		static FA9ExpeditionRecord Empty;
		UA9MissionProgram* P = O->GetWorld() ? O->GetWorld()->GetSubsystem<UA9MissionProgram>() : nullptr;
		return P ? P->Expedition() : Empty;
	}
	bool ExPilotOn()
	{
		static const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.TestPilot"));
		return V && V->GetInt() != 0;
	}
	constexpr float StationMin = 2000.f, StationMax = 6000.f;   // cm: kalkış alevinden uzak, kablo boyundan yakın
}

AA9SurfaceAstronaut::AA9SurfaceAstronaut()
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(34.f, 94.f);
	Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Goz"));
	Eye->SetupAttachment(GetCapsuleComponent());
	Eye->SetRelativeLocation(FVector(4, 0, 78));
	Eye->SetFieldOfView(85.f);
	Helmet = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Kask"));
	Helmet->SetupAttachment(Eye);
	Helmet->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Helmet->SetCastShadow(false);
	UCharacterMovementComponent* M = GetCharacterMovement();
	M->bRunPhysicsWithNoController = true;
	M->MaxWalkSpeed = 170.f;
	M->MaxAcceleration = 330.f;
	M->BrakingDecelerationWalking = 260.f;
	M->GroundFriction = 2.4f;
	M->AirControl = 0.18f;
	M->JumpZVelocity = 150.f;
	M->SetWalkableFloorAngle(42.f);
	M->MaxStepHeight = 38.f;
	bUseControllerRotationYaw = false;
}

bool AA9SurfaceAstronaut::Ground(const FVector& At, FVector& OutPoint, FVector& OutNormal) const
{
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Eva), true, this);
	if (Craft.IsValid()) { TArray<AActor*> A; Craft->GetAttachedActors(A, true, true); Q.AddIgnoredActors(A); Q.AddIgnoredActor(Craft.Get()); }
	if (Boss.IsValid()) { Q.AddIgnoredActor(Boss.Get()); }
	FHitResult H;
	const UWorld* W = Craft.IsValid() ? Craft->GetWorld() : GetWorld();
	if (!W->LineTraceSingleByChannel(H, At + FVector(0, 0, 4000), At - FVector(0, 0, 9000), ECC_Visibility, Q)) { return false; }
	OutPoint = H.ImpactPoint;
	OutNormal = H.ImpactNormal;
	return true;
}

void AA9SurfaceAstronaut::Setup(ASpacecraftActor* InCraft, AA9ExpeditionController* InOwner)
{
	Craft = InCraft;
	Boss = InOwner;
	if (!InCraft) { return; }
	const FVector C = InCraft->GetActorLocation(), F = FRotator(0, InCraft->GetActorRotation().Yaw, 0).Vector();
	FVector N;
	if (!Ground(C, CraftGround, N)) { CraftGround = C; }
	// Merdiven ön ayaktadır (+X).
	if (!Ground(C + F * 610.0, Ladder, N)) { Ladder = CraftGround + F * 610.0; }
	Start = FTransform(FRotator(0, InCraft->GetActorRotation().Yaw + 35.0, 0), Ladder + FVector(0, 0, 104));
	Yaw = static_cast<float>(InCraft->GetActorRotation().Yaw + 35.0);
}

void AA9SurfaceAstronaut::Activate()
{
	const double World = FMath::Max(FMath::Abs(static_cast<double>(GetWorld()->GetGravityZ())), 1.0);
	GetCharacterMovement()->GravityScale = static_cast<float>(162.0 / World);
	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/Immersion/Meshes/SM_IM_KaskIci.SM_IM_KaskIci"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Helmet->SetStaticMesh(M); }
	Prints = NewObject<UInstancedStaticMeshComponent>(this);
	Prints->SetMobility(EComponentMobility::Movable);
	Prints->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")));
	Prints->SetUsingAbsoluteLocation(true); Prints->SetUsingAbsoluteRotation(true); Prints->SetUsingAbsoluteScale(true);
	Prints->SetupAttachment(GetCapsuleComponent());
	Prints->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Prints->SetCastShadow(false);
	Prints->SetCullDistances(5000, 8000);
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_Ayakizi.M_EX_Ayakizi"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(M, this);
		float Best = -1.f;
		FVector Sun(0.5, 0.5, 0.4);
		for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It) { const ULightComponent* L = It->GetLightComponent(); if (L && L->IsVisible() && L->Intensity > Best) { Best = L->Intensity; Sun = -L->GetForwardVector(); } }
		D->SetVectorParameterValue(TEXT("Gunes"), FLinearColor(Sun.X, Sun.Y, Sun.Z));
		Prints->SetMaterial(0, D);
	}
	Prints->RegisterComponent();
	Prints->SetWorldTransform(FTransform(CraftGround));
	PlaceSites();
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTargetWithBlend(this, 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
		Panel = CreateWidget<UA9SurfaceWidget>(PC, UA9SurfaceWidget::StaticClass());
		if (Panel) { Panel->AddToViewport(8); }
	}
	bActive = true;
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Yüzey görevi başladı: yerçekimi çarpanı %.3f, örnek %d, deney %d"), GetCharacterMovement()->GravityScale, ExRecord(this).SampleCount(), ExRecord(this).Experiments);
}

void AA9SurfaceAstronaut::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Panel) { Panel->RemoveFromParent(); Panel = nullptr; }
	Super::EndPlay(Reason);
}

UStaticMeshComponent* AA9SurfaceAstronaut::Put(const TCHAR* MeshName, const FTransform& T, float Scale)
{
	// Denetleyiciye bağlanır: astronot içeri girince de yüzeyde kalır, kalkışta aşağıda görünür.
	AActor* Owner_ = Boss.IsValid() ? static_cast<AActor*>(Boss.Get()) : static_cast<AActor*>(this);
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Meshes/%s.%s"), MeshName, MeshName), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK VARLIK: %s"), MeshName); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Owner_);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true);
	C->SetupAttachment(Owner_->GetRootComponent());
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetLightingChannels(true, true, false);
	C->RegisterComponent();
	C->SetWorldTransform(FTransform(T.GetRotation(), T.GetLocation(), FVector(Scale)));
	return C;
}

void AA9SurfaceAstronaut::PlaceSites()
{
	const FA9ExpeditionRecord& R = ExRecord(this);
	const double Base = Craft.IsValid() ? Craft->GetActorRotation().Yaw : 0.0;
	const double Angle[5] = { 28.0, 84.0, 158.0, 236.0, 312.0 }, Dist[5] = { 17.0, 31.0, 44.0, 36.0, 24.0 };
	FRandomStream Rng(1969);
	for (int32 i = 0; i < 5; ++i)
	{
		FVector Best = CraftGround, BestN = FVector::UpVector;
		double Score = 1.0e9;
		for (int32 k = 0; k < 9; ++k)
		{
			FVector P, N;
			const double A = Base + Angle[i] + (k % 3 - 1) * 9.0, D = (Dist[i] + (k / 3 - 1) * 4.0) * 100.0;
			if (!Ground(CraftGround + FRotator(0, A, 0).Vector() * D, P, N)) { continue; }
			const double S = (1.0 - N.Z) * 100.0 + FMath::Abs(P.Z - CraftGround.Z) * 0.02;
			if (S < Score) { Score = S; Best = P; BestN = N; }
		}
		RockAt[i] = Best;
		const float Scale = 1.15f;
		UStaticMeshComponent* C = Put(*FString::Printf(TEXT("SM_EX_Tas_%d"), i + 1), FTransform(FRotator(0, Rng.FRand() * 360.0, 0), Best + BestN * 9.0), Scale);
		C->SetVisibility(!(R.Samples & (1 << i)));
		Rocks.Add(C);
	}
	FVector N;
	const FVector Rear = FRotator(0, Base + 135.0, 0).Vector();   // iki bacağın arası
	if (!Ground(CraftGround + Rear * 520.0, PackageAt, N)) { PackageAt = CraftGround + Rear * 520.0; }
	Package = Put(TEXT("SM_EX_Paket"), FTransform(FRotator(0, Base, 0), PackageAt + FVector(0, 0, 15)));
	Package->SetVisibility(!(R.Experiments & 1));
	if (!Ground(CraftGround + FRotator(0, Base - 45.0, 0).Vector() * 500.0, InspectAt, N)) { InspectAt = CraftGround; }
	// Önerilen düz yer (oyuncu koşula uyan her yere kurabilir).
	FVector Flat;
	float Slope = 0.f;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9EvaFlat), true, this);
	if (Craft.IsValid()) { TArray<AActor*> A; Craft->GetAttachedActors(A, true, true); Q.AddIgnoredActors(A); Q.AddIgnoredActor(Craft.Get()); }
	const FVector Nominal = CraftGround + FRotator(0, Base + 124.0, 0).Vector() * 3400.0;
	StationAt = UA9NavigationSubsystem::FindFlatSite(GetWorld(), Q, Nominal, static_cast<float>(Base), 4, Flat, Slope) ? Flat : Nominal;
	Ground(StationAt, StationAt, N);
	// Önerilen yer kurma koşullarına uymak zorunda: uymuyorsa izinli halkada en düz noktayı ara.
	const double Found = FVector::Dist2D(StationAt, CraftGround);
	if (Found < StationMin + 300.0 || Found > StationMax - 600.0 || N.Z < 0.99)
	{
		double Flattest = -1.0;
		for (int32 Ring = 0; Ring < 5; ++Ring)
		{
			for (int32 Step = -6; Step <= 6; ++Step)
			{
				FVector P, PN;
				if (!Ground(CraftGround + FRotator(0, Base + 124.0 + Step * 12.0, 0).Vector() * (2500.0 + Ring * 600.0), P, PN)) { continue; }
				const double S = PN.Z - FMath::Abs(P.Z - CraftGround.Z) * 0.00004 - FMath::Abs(Step) * 0.0004;
				if (S > Flattest) { Flattest = S; StationAt = P; Slope = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(PN.Z, -1.0, 1.0))); }
			}
		}
	}
	if (R.Experiments & 1) { Put(TEXT("SM_EX_Istasyon"), FTransform(FRotator(0, Base, 0), StationAt)); }
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Yüzey noktaları: istasyon %.0f m, eğim %.1f; taşlar %.0f %.0f %.0f %.0f %.0f m"), FVector::Dist2D(StationAt, CraftGround) * 0.01, Slope,
		FVector::Dist2D(RockAt[0], CraftGround) * 0.01, FVector::Dist2D(RockAt[1], CraftGround) * 0.01, FVector::Dist2D(RockAt[2], CraftGround) * 0.01, FVector::Dist2D(RockAt[3], CraftGround) * 0.01, FVector::Dist2D(RockAt[4], CraftGround) * 0.01);
}

void AA9SurfaceAstronaut::Say(const TCHAR* Line, bool bUrgent) const
{
	if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Line, bUrgent); }
}

void AA9SurfaceAstronaut::Sound(const TCHAR* Name, float Volume) const
{
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, FMath::FRandRange(0.94f, 1.06f)); }
}

FString AA9SurfaceAstronaut::SlopeText(float& OutSlope) const
{
	FVector P, N;
	OutSlope = Ground(GetActorLocation() + FRotator(0, Yaw, 0).Vector() * 170.0, P, N) ? FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(N.Z, -1.0, 1.0))) : 90.f;
	const double D = FVector::Dist2D(GetActorLocation(), CraftGround);
	if (D < StationMin) { return FString::Printf(TEXT("Carry it %.0f m farther. Lift-off would blow it over here"), (StationMin - D) * 0.01); }
	if (D > StationMax) { return TEXT("Too far. The cable will not reach"); }
	return OutSlope > 9.f ? FString::Printf(TEXT("Find flatter ground. Slope %.0f degrees"), OutSlope) : FString(TEXT("E: Set up the station here"));
}

AA9SurfaceAstronaut::FGoal AA9SurfaceAstronaut::NextGoal() const
{
	const FA9ExpeditionRecord& R = ExRecord(this);
	FGoal G;
	if (bCarrying) { G.Kind = EGoal::PlaceStation; G.Where = StationAt; G.Text = TEXT("Carry the science station to flat ground"); return G; }
	if (Oxygen > 0.22f)
	{
		if (!(R.Samples & 1)) { G.Kind = EGoal::Sample; G.Index = 0; G.Where = RockAt[0]; G.Text = TEXT("Collect the first sample, in case you must leave early"); return G; }
		if (!(R.Experiments & 4)) { G.Kind = EGoal::PlaceFlag; G.Where = Ladder + FRotator(0, Yaw, 0).Vector() * 0.0 + (Ladder - CraftGround).GetSafeNormal2D() * 500.0; G.Text = TEXT("Plant the mission pennant"); return G; }
		if (!(R.Experiments & 1)) { G.Kind = EGoal::TakePackage; G.Where = PackageAt; G.Text = TEXT("Pick up the science station beside the lander"); return G; }
		if (!(R.Experiments & 2)) { G.Kind = EGoal::PlaceSeismo; G.Where = StationAt + (StationAt - CraftGround).GetSafeNormal2D() * 420.0; G.Text = TEXT("Place the seismometer near the station"); return G; }
		if (!(R.Experiments & 8)) { G.Kind = EGoal::Inspect; G.Where = InspectAt; G.Text = TEXT("Inspect the landing gear and the engine"); return G; }
		double Best = 1.0e12;
		for (int32 i = 1; i < 5; ++i)
		{
			const double D = FVector::DistSquared2D(RockAt[i], GetActorLocation());
			if (!(R.Samples & (1 << i)) && D < Best) { Best = D; G.Kind = EGoal::Sample; G.Index = i; G.Where = RockAt[i]; G.Text = FString::Printf(TEXT("Collect samples   %d of 5"), R.SampleCount()); }
		}
		if (Best < 1.0e12) { return G; }
	}
	G.Kind = EGoal::Return; G.Index = -1; G.Where = Ladder; G.Text = Oxygen > 0.22f ? TEXT("All work done. Return to the ladder") : TEXT("Low oxygen. Return to the ladder");
	return G;
}

void AA9SurfaceAstronaut::Use()
{
	FA9ExpeditionRecord& R = ExRecord(this);
	const FVector Me = GetActorLocation();
	auto Near = [&](const FVector& P, double M) { return FVector::Dist2D(Me, P) < M * 100.0; };
	auto Tell = [this](const FString& T, float S) { Note = T; NoteUntil = Clock + S; };
	const FVector Ahead = Me + FRotator(0, Yaw, 0).Vector() * 170.0;
	FVector P, N;
	if (bCarrying)
	{
		float Slope = 0.f;
		const FString T = SlopeText(Slope);
		if (!T.StartsWith(TEXT("E:")) || !Ground(Ahead, P, N))
		{
			Tell(T, 3.f);
			// Test pilotu reddedilen yerde beklemesin: biraz öteyi dener.
			if (ExPilotOn())
			{
				const FVector Out = (StationAt - CraftGround).GetSafeNormal2D().RotateAngleAxis(14.0, FVector::UpVector);
				Ground(CraftGround + Out * FMath::Clamp(FVector::Dist2D(StationAt, CraftGround) + 200.0, StationMin + 500.0, StationMax - 500.0), StationAt, N);
				UE_LOG(LogA9Expedition, Warning, TEXT("[A9] İstasyon yeri reddedildi: %s"), *T);
			}
			return;
		}
		bCarrying = false;
		if (Carried) { Carried->DestroyComponent(); Carried = nullptr; }
		StationAt = P;
		Put(TEXT("SM_EX_Istasyon"), FTransform(FRotator(0, Yaw + 90.0, 0), P));
		R.Experiments |= 1;
		Sound(TEXT("SW_EX_Ornek"), 0.9f); Say(TEXT("EX_Station"));
		Tell(TEXT("Science station running. It will keep sending data after you leave."), 6.f);
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] İstasyon kuruldu: araçtan %.0f m, eğim %.1f"), FVector::Dist2D(P, CraftGround) * 0.01, Slope);
		A9ExpeditionSave::Write(R);
		return;
	}
	for (int32 i = 0; i < 5; ++i)
	{
		if ((R.Samples & (1 << i)) || !Near(RockAt[i], 2.4)) { continue; }
		R.Samples |= 1 << i;
		if (Rocks.IsValidIndex(i) && Rocks[i]) { Rocks[i]->SetVisibility(false); }
		Sound(TEXT("SW_EX_Ornek"), 0.9f);
		if (R.SampleCount() == 1 || R.SampleCount() == 5) { Say(TEXT("EX_Sample")); }
		Tell(Kinds[i].Note, 7.f);
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Örnek %d/5: %s"), R.SampleCount(), Kinds[i].Name);
		A9ExpeditionSave::Write(R);
		return;
	}
	if (!(R.Experiments & 1) && Near(PackageAt, 2.4))
	{
		bCarrying = true;
		Package->SetVisibility(false);
		Carried = Put(TEXT("SM_EX_Paket"), FTransform::Identity);
		Sound(TEXT("SW_EX_Ornek"), 0.8f);
		Tell(TEXT("It would weigh 70 kg on Earth. Here it feels like 12."), 5.f);
		return;
	}
	if ((R.Experiments & 1) && !(R.Experiments & 2) && Near(StationAt, 9.0) && !Near(StationAt, 1.8) && Ground(Ahead, P, N))
	{
		Put(TEXT("SM_EX_Sismometre"), FTransform(FRotationMatrix::MakeFromZX(N, FVector::ForwardVector).ToQuat(), P));
		R.Experiments |= 2;
		Sound(TEXT("SW_EX_Ornek"), 0.8f); Say(TEXT("EX_Seismo"));
		Tell(TEXT("Seismometer level and covered. It can feel a footstep from here."), 6.f);
		A9ExpeditionSave::Write(R);
		return;
	}
	if (!(R.Experiments & 8) && Near(InspectAt, 3.2))
	{
		R.Experiments |= 8;
		const bool bHard = FMath::Abs(R.LandingVS) > 2.5f, bTilt = R.LandingTilt > 8.f;
		Say(TEXT("EX_Inspect"));
		Tell(FString::Printf(TEXT("Touchdown %.1f m/s, tilt %.0f degrees. %s %s"), FMath::Abs(R.LandingVS), R.LandingTilt, bHard ? TEXT("The gear struts are crushed but holding.") : TEXT("The gear struts are barely compressed."),
			bTilt ? TEXT("She leans, but the ascent stage can correct for it.") : TEXT("The engine bell is clear of the ground.")), 8.f);
		A9ExpeditionSave::Write(R);
		return;
	}
	if (Near(Ladder, 2.6) && R.Samples != 0)
	{
		bAboard = true;
		R.EvaSeconds += Used;
		R.MissionTime += Used;
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Yüzey görevi bitti: %.0f s, %.0f m, örnek %d, deney %d, bilim %d, kalan oksijen %.0f%%, ışınlama %d"), Used, R.EvaDistance, R.SampleCount(), R.Experiments, R.Science(), Oxygen * 100.f, Teleports);
		return;
	}
	if (!(R.Experiments & 4) && (R.Samples & 1) && !Near(CraftGround, 7.0) && Ground(Ahead, P, N))
	{
		Put(TEXT("SM_EX_Flama"), FTransform(FRotator(0, Yaw + 60.0, 0), P - FVector(0, 0, 18)));
		R.Experiments |= 4;
		Sound(TEXT("SW_EX_Ornek"), 0.7f); Say(TEXT("EX_Flag"));
		Tell(TEXT("No wind will ever move it. The folds are from the journey."), 5.f);
		A9ExpeditionSave::Write(R);
	}
}

void AA9SurfaceAstronaut::TickPilot(float Dt, FVector2D& Move, bool& bRun)
{
	// Test pilotu: hedefe gerçekten yürür; 12 s ilerleyemezse taşınır ve günlüğe yazılır.
	const FGoal G = NextGoal();
	const FVector D = G.Where - GetActorLocation();
	const double Dist = D.Size2D();
	// Araç yolun üstündeyse çevresinden dolaşır, bacakların arasına dışarıdan girer.
	FVector Via = G.Where;
	{
		const FVector2D Me(GetActorLocation() - CraftGround), To(G.Where - CraftGround);
		const float Turn = FMath::FindDeltaAngleDegrees(static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(Me.Y, Me.X))), static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))));
		const FVector2D Step = To - Me;
		const double T = FMath::Clamp(-FVector2D::DotProduct(Me, Step) / FMath::Max(Step.SizeSquared(), 1.0), 0.0, 1.0);
		const bool bBlocked = To.Size() < 660.0 ? FMath::Abs(Turn) > 16.f : ((Me + Step * T).Size() < 640.0 && FMath::Abs(Turn) > 20.f);
		if (bBlocked && Dist > 170.0) { Via = CraftGround + FVector(Me.GetRotated(FMath::Clamp(Turn, -32.f, 32.f)).GetSafeNormal() * 740.0, 0.0); }
	}
	const float Want = static_cast<float>((Via - GetActorLocation()).Rotation().Yaw);
	Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(Yaw, Want), -120.f * Dt, 120.f * Dt);
	Pitch = FMath::FInterpTo(Pitch, Dist < 500.0 ? -28.f : -6.f, Dt, 2.f);
	const double Stop = G.Kind == EGoal::PlaceStation ? 150.0 : (G.Kind == EGoal::PlaceSeismo || G.Kind == EGoal::PlaceFlag ? 160.0 : 170.0);
	if (Dist > Stop) { Move = FVector2D(FMath::Abs(FMath::FindDeltaAngleDegrees(Yaw, Want)) < 40.f ? 1.0 : 0.2, 0.0); bRun = true; UseDelay = 0.f; }
	else if ((UseDelay += Dt) > 1.4f) { UseDelay = -1.5f; bUse = true; }
	Stuck += Dt;
	const int32 Key = static_cast<int32>(G.Kind) * 16 + G.Index;
	GoalTime = Key == LastGoalKey ? GoalTime + Dt : 0.f;
	LastGoalKey = Key;
	if (FVector::Dist2D(LastPilotAt, GetActorLocation()) > 120.0) { LastPilotAt = GetActorLocation(); Stuck = 0.f; }
	if ((Stuck > 12.f || GoalTime > 45.f) && Dist > Stop)
	{
		FVector P, N;
		if (Ground(G.Where, P, N)) { TeleportTo(P + FVector(0, 0, 110), GetActorRotation(), false, true); ++Teleports; UE_LOG(LogA9Expedition, Warning, TEXT("[A9] Test pilotu takıldı, hedefe taşındı: %s"), *G.Text); }
		Stuck = 0.f; GoalTime = 0.f;
	}
}

void AA9SurfaceAstronaut::TickMove(float Dt)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	FVector2D Move(0, 0);
	bool bRun = false, bJump = false;
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.16f ? V : 0.f; };
	Yaw += MX * 1.6f + Axis(EKeys::Gamepad_RightX) * 110.f * Dt;
	Pitch = FMath::Clamp(Pitch + MY * 1.6f + Axis(EKeys::Gamepad_RightY) * 80.f * Dt, -72.f, 62.f);
	Move.X = (PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Up) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftY);
	Move.Y = (PC->IsInputKeyDown(EKeys::D) || PC->IsInputKeyDown(EKeys::Right) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::Left) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftX);
	bRun = PC->IsInputKeyDown(EKeys::LeftShift) || PC->IsInputKeyDown(EKeys::Gamepad_LeftShoulder);
	bJump = PC->WasInputKeyJustPressed(EKeys::SpaceBar) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Top);
	if (PC->WasInputKeyJustPressed(EKeys::E) || PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom)) { bUse = true; }
	if (ExPilotOn()) { TickPilot(Dt, Move, bRun); }
	Move = Move.GetClampedToMaxSize(1.0);
	UCharacterMovementComponent* M = GetCharacterMovement();
	M->MaxWalkSpeed = (bRun ? 330.f : 170.f) * (bCarrying ? 0.75f : 1.f);
	const FRotator Flat(0, Yaw, 0);
	AddMovementInput(Flat.RotateVector(FVector(Move.X, Move.Y, 0)), 1.f);
	if (bJump && M->IsMovingOnGround()) { LaunchCharacter(FVector(0, 0, 150), false, true); Sound(TEXT("SW_EX_Adim_2"), 0.6f); }
	SetActorRotation(Flat);
	// İniş aracı katıdır: gövdenin ve ayak tabanlarının içinden geçilmez.
	if (Craft.IsValid())
	{
		FVector L[4];
		const int32 N = A9LandingGear::Pads(Craft.Get(), L);
		const FTransform T(Craft->GetActorQuat(), Craft->GetActorLocation());
		auto Push = [this](const FVector& C, double R)
		{
			const FVector D(GetActorLocation().X - C.X, GetActorLocation().Y - C.Y, 0.0);
			if (D.SizeSquared() < R * R) { SetActorLocation(GetActorLocation() + (D.IsNearlyZero(1.0) ? FVector::ForwardVector : D.GetSafeNormal()) * (R - D.Size()), true); }
		};
		Push(T.TransformPositionNoScale(FVector(-46.0, 40.0, 0.0)), 285.0);
		for (int32 i = 0; i < N; ++i) { Push(T.TransformPositionNoScale(L[i]), 82.0); }
	}
}

void AA9SurfaceAstronaut::TickSteps(float Dt)
{
	const float V = static_cast<float>(GetVelocity().Size2D());
	const bool bOnGround = GetCharacterMovement()->IsMovingOnGround();
	ExRecord(this).EvaDistance += V * Dt * 0.01f;
	const float Len = FMath::GetMappedRangeValueClamped(FVector2f(100.f, 330.f), FVector2f(68.f, 150.f), V);
	if (bOnGround && V > 12.f)
	{
		Stride += V * Dt / Len;
		if (Stride >= 1.f)
		{
			Stride -= 1.f;
			++StepCount;
			Sound(*FString::Printf(TEXT("SW_EX_Adim_%d"), FMath::RandRange(1, 4)), FMath::GetMappedRangeValueClamped(FVector2f(60.f, 330.f), FVector2f(0.25f, 0.6f), V));
			FVector P, N;
			const float Side = StepCount & 1 ? 13.f : -13.f;
			if (Prints && Ground(GetActorLocation() + FRotator(0, Yaw, 0).RotateVector(FVector(0, Side, 0)), P, N))
			{
				const FVector F = FRotator(0, GetVelocity().Rotation().Yaw + Side * 0.5f, 0).Vector();
				const FTransform T(FRotationMatrix::MakeFromZX(N, FVector::CrossProduct(F, N)).ToQuat(), P + N * 0.7, FVector(0.165, 0.33, 1.0));
				if (Prints->GetInstanceCount() < 420) { Prints->AddInstance(T, true); }
				else { Prints->UpdateInstanceTransform(StepCount % 420, T, true, true, true); }
			}
		}
	}
	// Ay yürüyüşü: her adımda yaylanan göz yüksekliği; nefesle hafif salınım.
	const float Amp = FMath::Clamp(V / 330.f, 0.f, 1.f);
	const float Bob = FMath::Abs(FMath::Sin(Stride * UE_PI)) * 6.5f * Amp;
	const float Sway = FMath::Sin((StepCount & 1 ? 1.f : -1.f) * Stride * UE_PI) * 1.6f * Amp;
	Eye->SetRelativeLocation(FVector(4, Sway, 78 + Bob + FMath::Sin(Clock * 1.5f) * 0.4f));
	Eye->SetWorldRotation(FRotator(Pitch, Yaw, Sway * 0.35f));
}

void AA9SurfaceAstronaut::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bActive || bAboard) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;
	Used += Dt;
	TickMove(Dt);
	TickSteps(Dt);
	// Efor arttıkça oksijen hızlanır.
	Oxygen = FMath::Max(0.f, Oxygen - Dt / SuitSeconds * (GetVelocity().Size2D() > 230.0 ? 1.35f : 1.f));
	if (!bWarned && Oxygen < 0.25f) { bWarned = true; Say(TEXT("EX_Oxygen"), true); }
	if (!bWarnedLow && Oxygen < 0.10f) { bWarnedLow = true; Say(TEXT("EX_OxygenLow"), true); }
	if (bCarrying && Carried) { Carried->SetWorldLocationAndRotation(Eye->GetComponentLocation() + FRotator(0, Yaw, 0).RotateVector(FVector(66, 0, -84)), FRotator(0, Yaw + 90.f, 0)); }
	if (bUse) { bUse = false; Use(); }
	if (bAboard || !Panel) { return; }

	const FGoal G = NextGoal();
	const FA9ExpeditionRecord& R = ExRecord(this);
	const FVector D = G.Where - GetActorLocation();
	const double Dist = D.Size2D() * 0.01;
	const float Off = FMath::FindDeltaAngleDegrees(Yaw, static_cast<float>(D.Rotation().Yaw));
	const FString Arrow = Dist < 2.6 ? TEXT("") : (FMath::Abs(Off) < 9.f ? TEXT("^") : (Off > 0.f ? (Off > 100.f ? TEXT("> > >") : TEXT(">")) : (Off < -100.f ? TEXT("< < <") : TEXT("<"))));
	FString Prompt;
	float Slope = 0.f;
	if (bCarrying) { Prompt = SlopeText(Slope); }
	else if (Dist < 2.6)
	{
		switch (G.Kind)
		{
		case EGoal::Sample: Prompt = FString::Printf(TEXT("E: Collect the %s"), *FString(Kinds[FMath::Max(G.Index, 0)].Name).ToLower()); break;
		case EGoal::TakePackage: Prompt = TEXT("E: Pick up the station"); break;
		case EGoal::PlaceSeismo: Prompt = TEXT("E: Place the seismometer"); break;
		case EGoal::PlaceFlag: Prompt = TEXT("E: Plant the pennant"); break;
		case EGoal::Inspect: Prompt = TEXT("E: Inspect the lander"); break;
		default: Prompt = TEXT("E: Climb aboard"); break;
		}
	}
	else if (FVector::Dist2D(GetActorLocation(), Ladder) < 260.0 && R.Samples != 0 && Used > 20.f) { Prompt = TEXT("E: Climb aboard and end the surface work"); }
	const int32 Left = FMath::CeilToInt(Oxygen * SuitSeconds);
	Panel->Set(FString::Printf(TEXT("OXYGEN %.0f%%   %d:%02d      SCIENCE %d      LANDER %.0f M"), Oxygen * 100.f, Left / 60, Left % 60, R.Science(), FVector::Dist2D(GetActorLocation(), CraftGround) * 0.01),
		Dist > 2.6 ? FString::Printf(TEXT("%s   %.0f m"), *G.Text, Dist) : G.Text, Arrow, Prompt, Clock < NoteUntil ? Note : FString(), Oxygen < 0.25f);
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	Panel->SetVisibility(Menu && Menu->IsMenuOpen() ? ESlateVisibility::Hidden : ESlateVisibility::HitTestInvisible);
}
