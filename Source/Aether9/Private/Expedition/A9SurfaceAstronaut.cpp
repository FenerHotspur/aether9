// A9SurfaceAstronaut.cpp

#include "Expedition/A9SurfaceAstronaut.h"
#include "Gamepad/A9PadGuide.h"
#include "Events/AetherEventDirector.h"
#include "Player/A9Fall.h"
#include "Health/A9Health.h"
#include "Player/A9VisorDust.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SpotLightComponent.h"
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
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Living/A9LunarRover.h"
#include "Horizon/A9FarTerrain.h"
#include "Horizon/A9HorizonSite.h"
#include "Moonbase/A9BaseSite.h"
#include "Save/A9SaveStore.h"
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
	FAutoConsoleCommandWithWorldAndArgs CmdVisor(TEXT("a9.Vizor"), TEXT("Test: vizöre toz ekle <0-1> ya da sil"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		for (TActorIterator<AA9SurfaceAstronaut> It(World); It; ++It)
		{
			UA9VisorDust* D = It->FindComponentByClass<UA9VisorDust>();
			if (!D || !Args.Num()) { continue; }
			if (Args[0] == TEXT("sil")) { D->Wipe(); } else { D->Add(FCString::Atof(*Args[0])); }
			UE_LOG(LogTemp, Display, TEXT("[A9] Vizör tozu %.2f, çizik %.2f"), D->Mean(), D->Scratch);
		}
	}));
	TAutoConsoleVariable<float> CVarHeadLamp(TEXT("a9.KaskLambasi"), 9000.f, TEXT("Kask lambası, kandela (yalnız Ay gecesinde)."));
	TAutoConsoleVariable<int32> CVarExplore(TEXT("a9.PilotKesif"), 0, TEXT("Test pilotu ay aracını açar, sürer ve bu kadar eski cihazı bulur (0 = kapalı)."));
	constexpr float StationMin = 2000.f, StationMax = 6000.f;   // cm: kalkış alevinden uzak, kablo boyundan yakın
}

static bool bVisitFlag(const UObject* O)
{
	const UA9MissionProgram* P = O->GetWorld()->GetSubsystem<UA9MissionProgram>();
	return P && P->GetActive() && P->GetActive()->bVisit;
}

static FA9MoonSite* UA9LivingMoonSubsystem_SiteOf(const UObject* O)
{
	const FA9ExpeditionRecord& R = ExRecord(O);
	return A9LunarMemory::Get().Sites.FindByPredicate([&R](const FA9MoonSite& S) { return FVector::Dist2D(S.Location, R.LandingLocation) < 60.0; });
}

static FAutoConsoleCommandWithWorldAndArgs GSuitCmd(TEXT("a9.Elbise"), TEXT("a9.Elbise [oksijen su akü] (0..1, yalnız sınama)"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
{
	if (World) { for (TActorIterator<AA9SurfaceAstronaut> It(World); It; ++It) { UE_LOG(LogA9Expedition, Display, TEXT("%s"), *It->TestSuit(A9Save::IsTest() ? Args : TArray<FString>())); } }
}));

AA9SurfaceAstronaut::AA9SurfaceAstronaut()
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(34.f, 94.f);
	Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Goz"));
	Eye->SetupAttachment(GetCapsuleComponent());
	Eye->SetRelativeLocation(FVector(4, 0, 78));
	Eye->SetFieldOfView(85.f);
	HeadLamp = CreateDefaultSubobject<USpotLightComponent>(TEXT("KaskLambasi"));
	HeadLamp->SetupAttachment(Eye);
	HeadLamp->SetRelativeLocationAndRotation(FVector(6.0, 17.0, 12.0), FRotator(-9.0, -2.0, 0.0));
	HeadLamp->SetIntensityUnits(ELightUnits::Candelas);
	HeadLamp->SetIntensity(0.f);
	HeadLamp->SetLightColor(FLinearColor(1.f, 0.95f, 0.86f));
	HeadLamp->SetInnerConeAngle(12.f);
	HeadLamp->SetOuterConeAngle(40.f);
	HeadLamp->SetAttenuationRadius(3600.f);
	HeadLamp->SetCastShadows(false);
	HeadLamp->SetVisibility(false);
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

void AA9SurfaceAstronaut::TestHands(bool bLoad)
{
	if (bLoad && !bCarrying) { bCarrying = true; Carried = Put(TEXT("SM_EX_Paket"), FTransform::Identity); }
	else { bCarrying = false; if (Carried) { Carried->DestroyComponent(); Carried = nullptr; } UsedAt = GetWorld()->GetTimeSeconds(); }
}

void AA9SurfaceAstronaut::Activate()
{
	const double World = FMath::Max(FMath::Abs(static_cast<double>(GetWorld()->GetGravityZ())), 1.0);
	GetCharacterMovement()->GravityScale = static_cast<float>(162.0 / World);
	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/Immersion/Meshes/SM_IM_KaskIci.SM_IM_KaskIci"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Helmet->SetStaticMesh(M); }
	Visor = NewObject<UA9VisorDust>(this);
	Visor->SetupAttachment(Eye);
	Visor->RegisterComponent();
	if (Visor->Setup(Eye->FieldOfView)) { Visor->Add(0.10f); } else { Visor->DestroyComponent(); Visor = nullptr; }
	Fall = NewObject<UA9Fall>(this);
	Fall->RegisterComponent();
	Fall->Visor = Visor;
	Fall->OnSound = [this](const TCHAR* Name, float Volume)
	{
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Immersion/Audio/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume); }
		else { UE_LOG(LogA9Expedition, Warning, TEXT("[A9] EKSIK SES: %s"), Name); }
	};
	Fall->OnNote = [this](const TCHAR* T) { Tip(T, 8.f); };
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
	const UA9MissionProgram* FarProgram = GetWorld()->GetSubsystem<UA9MissionProgram>();
	const bool bFar = FarProgram && FarProgram->GetActive() && FarProgram->GetActive()->bHorizon;
	if (!bFar) { PlaceSites(); }
	SetupLiving();
	if (bFar)
	{
		if (AA9HorizonSite* Old = AA9HorizonSite::Find(GetWorld())) { Old->Destroy(); }
		Far = GetWorld()->SpawnActor<AA9HorizonSite>();
		if (Far) { Far->Begin(this, CraftGround, Ladder); }
	}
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
	if (Reason == EEndPlayReason::Destroyed && bActive) { SyncSite(); }
	if (Rover) { Rover->OnTrack = nullptr; Rover->SetActorTickEnabled(false); if (Base) { Rover->Destroy(); } }
	if (Base) { Base->Destroy(); Base = nullptr; }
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
	const double CraftYaw = Craft.IsValid() ? Craft->GetActorRotation().Yaw : 0.0;
	const double Angle[5] = { 28.0, 84.0, 158.0, 236.0, 312.0 }, Dist[5] = { 17.0, 31.0, 44.0, 36.0, 24.0 };
	FRandomStream Rng(1969);
	for (int32 i = 0; i < 5; ++i)
	{
		FVector Best = CraftGround, BestN = FVector::UpVector;
		double Score = 1.0e9;
		for (int32 k = 0; k < 9; ++k)
		{
			FVector P, N;
			const double A = CraftYaw + Angle[i] + (k % 3 - 1) * 9.0, D = (Dist[i] + (k / 3 - 1) * 4.0) * 100.0;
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
	const FVector Rear = FRotator(0, CraftYaw + 135.0, 0).Vector();   // iki bacağın arası
	if (!Ground(CraftGround + Rear * 520.0, PackageAt, N)) { PackageAt = CraftGround + Rear * 520.0; }
	Package = Put(TEXT("SM_EX_Paket"), FTransform(FRotator(0, CraftYaw, 0), PackageAt + FVector(0, 0, 15)));
	Package->SetVisibility(!(R.Experiments & 1));
	if (!Ground(CraftGround + FRotator(0, CraftYaw - 45.0, 0).Vector() * 500.0, InspectAt, N)) { InspectAt = CraftGround; }
	// Önerilen düz yer (oyuncu koşula uyan her yere kurabilir).
	FVector Flat;
	float Slope = 0.f;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9EvaFlat), true, this);
	if (Craft.IsValid()) { TArray<AActor*> A; Craft->GetAttachedActors(A, true, true); Q.AddIgnoredActors(A); Q.AddIgnoredActor(Craft.Get()); }
	const FVector Nominal = CraftGround + FRotator(0, CraftYaw + 124.0, 0).Vector() * 3400.0;
	StationAt = UA9NavigationSubsystem::FindFlatSite(GetWorld(), Q, Nominal, static_cast<float>(CraftYaw), 4, Flat, Slope) ? Flat : Nominal;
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
				if (!Ground(CraftGround + FRotator(0, CraftYaw + 124.0 + Step * 12.0, 0).Vector() * (2500.0 + Ring * 600.0), P, PN)) { continue; }
				const double S = PN.Z - FMath::Abs(P.Z - CraftGround.Z) * 0.00004 - FMath::Abs(Step) * 0.0004;
				if (S > Flattest) { Flattest = S; StationAt = P; Slope = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(PN.Z, -1.0, 1.0))); }
			}
		}
	}
	if (const FA9MoonSite* Old = UA9LivingMoonSubsystem_SiteOf(this)) { if (Old->Left & 1) { StationAt = FVector(Old->Station.X, Old->Station.Y, StationAt.Z); Ground(StationAt, StationAt, N); } }
	if ((R.Experiments & 1) && !bVisitFlag(this)) { Put(TEXT("SM_EX_Istasyon"), FTransform(FRotator(0, CraftYaw, 0), StationAt)); }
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
	if (Far)
	{
		G.Kind = EGoal::Return;
		if (Oxygen < 0.14f) { G.Where = Far->NearestAir(GetActorLocation()); G.Text = TEXT("Fill the suit at the lander or the shelter"); return G; }
		bool bHere = false;
		G.Text = Far->GoalText(G.Where, bHere);
		if (bHere) { G.Where = GetActorLocation(); }
		return G;
	}
	if (Base && Oxygen > 0.12f) { G.Kind = EGoal::Return; bool bHere = false; G.Text = Base->GoalText(G.Where, bHere); if (bHere) { G.Where = GetActorLocation(); } return G; }
	if (Base) { G.Kind = EGoal::Return; G.Where = Ladder; G.Text = TEXT("Fill the suit at the lander or inside a building"); return G; }
	if (bVisit && Oxygen > 0.22f) { G.Kind = EGoal::Return; G.Where = Ladder; G.Text = TEXT("Look around. Return to the ladder when you are done"); return G; }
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
		if (FA9MoonSite* Site = A9LunarMemory::Find(SiteId)) { Site->Left |= 1; Site->Station = FVector(P.X, P.Y, Yaw + 90.0); SyncSite(); }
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
		if (FA9MoonSite* Site = A9LunarMemory::Find(SiteId)) { Site->Left |= 2; Site->Seismo = FVector(P.X, P.Y, 0.0); SyncSite(); }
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
	if (Base && Base->Use(GetActorLocation())) { return; }
	if (Far)
	{
		// Araca binmek önce gelir: aletler aracın yanında kurulur, aynı tuş ikisini de ister.
		const bool bRover = Rover && Rover->IsReady() && FVector::Dist2D(GetActorLocation(), Rover->GetActorLocation()) < 260.0;
		if (!bRover && Far->Use(GetActorLocation(), Yaw)) { return; }
		if (UseLiving()) { return; }
		FString Why;
		if (!Near(Ladder, 2.6)) { return; }
		if (!Far->CanLeave(Why)) { Tell(Why, 4.f); return; }
		bAboard = true;
		R.EvaSeconds += Used;
		R.MissionTime += Used;
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Uzak yüz işi bitti: %.0f s, %.0f m yürüdü, %.0f m sürdü, kalan oksijen %.0f%%, taşınma %d | %s"), Used, R.EvaDistance, Rover ? Rover->GetDroveM() : 0.f, Oxygen * 100.f, Teleports, *Far->DebugText());
		return;
	}
	if (UseLiving()) { return; }
	if (Near(Ladder, 2.6) && R.Samples != 0)
	{
		SyncSite();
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
		if (FA9MoonSite* Site = A9LunarMemory::Find(SiteId)) { Site->Left |= 4; Site->Pennant = FVector(P.X, P.Y, Yaw + 60.0); SyncSite(); }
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
	auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.01f ? V : 0.f; };
	Yaw += MX * 1.6f + Axis(EKeys::Gamepad_RightX) * 110.f * Dt;
	Pitch = FMath::Clamp(Pitch + MY * 1.6f + Axis(EKeys::Gamepad_RightY) * 80.f * Dt, -72.f, 62.f);
	Move.X = (PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Up) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftY);
	Move.Y = (PC->IsInputKeyDown(EKeys::D) || PC->IsInputKeyDown(EKeys::Right) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::Left) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftX);
	bRun = PC->IsInputKeyDown(EKeys::LeftShift) || PC->IsInputKeyDown(EKeys::Gamepad_LeftShoulder) || PC->IsInputKeyDown(EKeys::Gamepad_LeftThumbstick);      // sol çubuğa basmak her yerde koşmadır
	bJump = PC->WasInputKeyJustPressed(EKeys::SpaceBar) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Top);
	if (PC->WasInputKeyJustPressed(EKeys::E) || PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom)) { bUse = true; }
	if (PC->WasInputKeyJustPressed(EKeys::R) || PC->WasInputKeyJustPressed(EKeys::Gamepad_DPad_Right)) { Receiver = static_cast<EReceiver>((static_cast<uint8>(Receiver) + 1) % 3); Sound(TEXT("SW_EX_Bip"), 0.35f); }
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if ((Moon && Moon->IsWatchingEarth()) || (Base && Base->HasInput()) || (Far && (Far->HasInput() || Far->HidesSuit()))) { Move = FVector2D::ZeroVector; bUse = false; bJump = false; }
	if (bDriving)
	{
		LookYaw = FMath::Clamp(LookYaw + MX * 1.6f + Axis(EKeys::Gamepad_RightX) * 110.f * Dt, -150.f, 150.f);
		if (FMath::Abs(MX) < 0.01f && FMath::Abs(Move.X) > 0.1) { LookYaw = FMath::FInterpTo(LookYaw, 0.f, Dt, 0.6f); }
		if (ExPilotOn() && !TickFarPilot(Dt, Move, bRun)) { TickExplore(Dt, Move, bRun); }
		const float Trigger = Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis);
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("Rover"), {
				{ { EKeys::Gamepad_RightTriggerAxis }, TEXT("W"), TEXT("Drive"), Rover && Rover->GetSpeed() < 5.0 },
				{ { EKeys::Gamepad_LeftTriggerAxis }, TEXT("S"), TEXT("Brake and reverse") },
				{ { EKeys::Gamepad_LeftX }, TEXT("A / D"), TEXT("Steer") },
				{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), Rover && Rover->GetSpeed() < 30.0 ? TEXT("Step off") : TEXT("") },
				{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") } }, 2);
		}
		TickDrive(Dt, FMath::Clamp(static_cast<float>(Move.X) + Trigger, -1.f, 1.f), static_cast<float>(Move.Y));
		return;
	}
	if (Base)
	{
		FVector To;
		bool bNow = false;
		if (Base->PilotTick(Dt, To, bNow))
		{
			const FVector D = To - GetActorLocation();
			const float Off = FMath::FindDeltaAngleDegrees(Yaw, static_cast<float>(D.Rotation().Yaw));
			Yaw += FMath::Clamp(Off, -160.f * Dt, 160.f * Dt);
			Pitch = FMath::FInterpTo(Pitch, -8.f, Dt, 2.f);
			if (D.Size2D() > 150.0) { Move = FVector2D(FMath::Abs(Off) < 45.f ? 1.0 : 0.2, 0.0); bRun = true; }
			if (bNow) { bUse = true; }
			// Yapıya takılırsa yanından dolaşır; 8 s ilerleyemezse taşınır ve sayılır.
			// İlerleme hedefe kalan uzaklıkla ölçülür: bir yapının içinde sağa sola gidip gelmek ilerleme sayılmaz.
			if (FVector::Dist2D(To, LastPilotAt) > 60.0) { LastPilotAt = To; PilotBest = 1.0e12; Stuck = 0.f; }
			if (D.Size2D() < PilotBest - 60.0) { PilotBest = D.Size2D(); Stuck = 0.f; }
			Stuck += Dt;
			if (Stuck > 1.2f) { Move.Y = FMath::Fmod(Clock, 9.f) < 4.5f ? 1.0 : -1.0; }
			if (Stuck > 8.f) { FVector P, N; if (Ground(To - D.GetSafeNormal2D() * 60.0, P, N)) { TeleportTo(P + FVector(0, 0, 110), GetActorRotation(), false, true); ++Teleports; UE_LOG(LogA9Expedition, Warning, TEXT("[A9] Üs pilotu taşındı (%d): kalan %.0f cm, %s"), Teleports, D.Size2D(), *To.ToCompactString()); } Stuck = 0.f; }
		}
	}
	else if (ExPilotOn() && TickFarPilot(Dt, Move, bRun)) {}
	else if (ExPilotOn() && !TickExplore(Dt, Move, bRun)) { TickPilot(Dt, Move, bRun); }
	Move = Move.GetClampedToMaxSize(1.0);
	if (Fall)
	{
		if (ExPilotOn() && Fall->IsDown()) { bUse = true; }      // sınama pilotu da kendi kalkar
		Fall->Filter(Move, bRun, bJump, bUse);
		Fall->HoldPatch(Dt, PC->IsInputKeyDown(EKeys::F) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Left) || (ExPilotOn() && Fall->Hull.CanPatch()));
	}
	UCharacterMovementComponent* M = GetCharacterMovement();
	M->MaxWalkSpeed = (bRun ? 330.f : 170.f) * (bCarrying ? 0.75f : 1.f) * (Fall ? Fall->Pace() : 1.f);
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
	if (bDriving) { return; }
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
			if (Visor && !(Base && Base->IsBreathable(GetActorLocation()))) { Visor->Add(V > 230.f ? 0.0036f : 0.0016f); }
			Sound(*FString::Printf(TEXT("SW_EX_Adim_%d"), FMath::RandRange(1, 4)), FMath::GetMappedRangeValueClamped(FVector2f(60.f, 330.f), FVector2f(0.25f, 0.6f), V));
			FVector P, N;
			if (Fall && !(Base && Base->IsOnFloor(GetActorLocation())))
			{
				// Ayağın önündeki zemin: basamak ve eğim gerçek araziden okunur.
				const FVector Way = GetVelocity().GetSafeNormal2D(), Me = GetActorLocation();
				FVector P0, N0, P1, N1;
				if (Ground(Me, P0, N0) && Ground(Me + Way * 62.0, P1, N1))
				{
					FHitResult Hit;
					FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Trip), false, this);
					const bool bStone = GetWorld()->LineTraceSingleByChannel(Hit, P0 + FVector(0, 0, 13), P0 + FVector(0, 0, 13) + (P1 - P0).GetSafeNormal() * 85.0, ECC_Visibility, Q) && Hit.ImpactNormal.Z < 0.72;
					const double Down = FMath::RadiansToDegrees(FMath::Atan2(-FVector::DotProduct(N0, -Way), N0.Z)) * -1.0;
					const double Edge = bStone ? FMath::Max(14.0, P1.Z - P0.Z) : FMath::Abs(P1.Z - P0.Z + FVector::DotProduct(FVector(N0.X, N0.Y, 0.0), Way) / FMath::Max(N0.Z, 0.2) * 62.0);
					const double Harder = (bCarrying ? 1.35 : 1.0) * (bSunny || LampOn > 0.5f ? 1.0 : 1.2) * (Oxygen < 0.15f ? 1.25 : 1.0) * (2.0 - A9Health::WorkRate(A9LunarMemory::Get().Health.Crew.Num() ? A9LunarMemory::Get().Health.Crew[0] : FA9Body()));
					Fall->OnStep(V, Way, Down, Edge, bStone, Harder);
				}
			}
			const float Side = StepCount & 1 ? 13.f : -13.f;
			if (Prints && !(Base && Base->IsOnFloor(GetActorLocation())) && Ground(GetActorLocation() + FRotator(0, Yaw, 0).RotateVector(FVector(0, Side, 0)), P, N))
			{
				const FVector F = FRotator(0, GetVelocity().Rotation().Yaw + Side * 0.5f, 0).Vector();
				const FTransform T(FRotationMatrix::MakeFromZX(N, FVector::CrossProduct(F, N)).ToQuat(), P + N * 0.7, FVector(0.165, 0.33, 1.0));
				if (FA9MoonSite* Site = A9LunarMemory::Find(SiteId))
				{
					if (Site->Steps.Num() >= A9LunarMemory::MaxSteps) { Site->Steps.RemoveAt(0, 200); Site->StepYaw.RemoveAt(0, FMath::Min(200, Site->StepYaw.Num())); }
					Site->Steps.Add(Site->Pack(P));
					Site->StepYaw.Add(static_cast<uint8>(FMath::RoundToInt(FRotator::ClampAxis(F.Rotation().Yaw) * 256.0 / 360.0) & 255));
				}
				if (Prints->GetInstanceCount() < 420) { Prints->AddInstance(T, true); }
				else { Prints->UpdateInstanceTransform(StepCount % 420, T, true, true, true); }
			}
		}
	}
	// Ay yürüyüşü: her adımda yaylanan göz yüksekliği; nefesle hafif salınım.
	const float Amp = FMath::Clamp(V / 330.f, 0.f, 1.f);
	const float Bob = FMath::Abs(FMath::Sin(Stride * UE_PI)) * 6.5f * Amp;
	const float Sway = FMath::Sin((StepCount & 1 ? 1.f : -1.f) * Stride * UE_PI) * 1.6f * Amp;
	const FRotator Tilt = Fall ? Fall->EyeTurn() : FRotator::ZeroRotator;
	Eye->SetRelativeLocation(FVector(4.f + 11.f * Lean, Sway, 78 + Bob + FMath::Sin(Clock * 1.5f) * 0.4f) + (Fall ? Fall->EyeOffset() : FVector::ZeroVector));
	// Yerdeyken bakış serbesttir ama dar: baş kaskın içinde döner.
	Eye->SetWorldRotation(FRotator(Fall && Fall->IsDown() ? FMath::Clamp(Pitch, -25.f, 25.f) + Tilt.Pitch : Pitch + Tilt.Pitch, Yaw + Tilt.Yaw, Sway * 0.35f + Tilt.Roll));
}

FString AA9SurfaceAstronaut::TestSuit(const TArray<FString>& Args)
{
	if (Args.Num() > 2) { Oxygen = FCString::Atof(*Args[0]); Cooling = FCString::Atof(*Args[1]); SuitCell = FCString::Atof(*Args[2]); }
	return FString::Printf(TEXT("[A9] ELBISE oksijen %.3f, su %.3f, akü %.3f, acil akış %d, dön %d, hava %.0f m uzakta, gezici akü %.3f"), Oxygen, Cooling, SuitCell, bPurge, bTurnBack, AirAway() * 0.01, Rover ? Rover->GetCharge() : -1.f);
}

void AA9SurfaceAstronaut::Away(float Dt, float Heat, bool bLampOn)
{
	Cooling = FMath::Max(0.f, Cooling - Dt / SuitLife() * 0.82f * Heat * CoolingLoad * 0.85f);
	SuitCell = FMath::Max(0.f, SuitCell - Dt / SuitLife() * (0.80f + (bLampOn ? 0.25f : 0.f)));
	if (!bPurge && (Cooling <= 0.f || SuitCell <= 0.f)) { bPurge = true; }
	Oxygen = FMath::Max(0.f, Oxygen - Dt / SuitLife() * ((bPurge ? 2.5f : 1.f) + (Fall ? Fall->Hull.Burn() : 0.f)));
}

bool AA9SurfaceAstronaut::IsSheltered() const
{
	if (Base && Base->InCave()) { return true; }
	if (FVector::Dist2D(GetActorLocation(), CraftGround) < 520.0) { return true; }
	FHitResult Hit;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Shelter), false, this);
	const FVector P = GetActorLocation();
	return GetWorld()->LineTraceSingleByChannel(Hit, P + FVector(0, 0, 60), P + FVector(0, 0, 900), ECC_Visibility, Q);
}

double AA9SurfaceAstronaut::SecondsLeft() const
{
	return Oxygen * SuitLife() / ((bPurge ? 2.5 : 1.0) + (Fall ? Fall->Hull.Burn() : 0.f));
}

/** Düşme döngüsü, camdaki çatlak ve üste onarım. */
void AA9SurfaceAstronaut::TickFall(float Dt, bool bAir)
{
	bInAir = bAir;
	if (!Fall) { return; }
	const double Have = Oxygen * SuitLife() / (bPurge ? 2.5 : 1.0);
	Fall->Step(Dt, GetCharacterMovement()->IsMovingOnGround(), FA9SuitHull::SafeHole(Have, SecondsHome()));
	FA9SuitHull& Hull = Fall->Hull;
	if (Visor)
	{
		static const float Wide[5] = { 0.f, 0.22f, 0.55f, 0.75f, 1.f };
		Visor->SetCrack(Wide[static_cast<int32>(Hull.Stage())], Hull.Where, Hull.bPatched ? 1.f : FMath::Min(1.f, Fall->Patching() * 1.6f));
	}
	// Havalı yerde: basınç eşitlenir, vizör değişir. Altı saniye sürer, kayda geçer.
	if (bAir && Hull.Stage() >= EA9Visor::MicroCrack)
	{
		MendT += Dt;
		// Yaşam modülündeki dolapta yedek kask varsa oyuncu onu kendi alır; almazsa 40 saniyede kendiliğinden değişir (kilitlenme olmaz).
		if (MendT > (Base && Base->HasLocker() ? 40.f : 6.f))
		{
			UE_LOG(LogA9Expedition, Display, TEXT("[A9] VİZÖR değişti: %s, delik %.2f mm, yama %d"), FA9SuitHull::Name(Hull.Stage()), Hull.HoleMm, Hull.Patches);
			if (UAetherEventDirectorSubsystem* D = GetWorld()->GetSubsystem<UAetherEventDirectorSubsystem>()) { D->Remember(TEXT("Suit.VisorChanged"), static_cast<int32>(Hull.Stage())); }
			Hull.Repair();
			MendT = 0.f;
			Tip(TEXT("New visor fitted. The seal holds"), 7.f);
			Sound(TEXT("SW_EX_Kayit"), 0.5f);
		}
	}
	else { MendT = 0.f; }
}

float AA9SurfaceAstronaut::TickGarment(float Dt, float Heat, bool bSeated)
{
	// Hortumu düşüş ezer, koltukta oturmak katlar. Üste düzeltilene kadar öyle kalır (A9BaseLocker).
	float& Fold = A9LunarMemory::Get().Base.TubeFold;
	const float Scale = 8.f * 3600.f / FMath::Max(1.f, SuitLife());       // elbisenin öteki depolarıyla aynı saat
	if (Fall && Fall->Falls != FallsSeen) { if (Fall->Falls > FallsSeen) { Fold = FMath::Min(1.f, Fold + FA9Garment::FallFold * (Fall->Falls - FallsSeen)); } FallsSeen = Fall->Falls; }
	if (bSeated) { Fold = FMath::Min(1.f, Fold + FA9Garment::SeatFoldPerHour * Dt * Scale / 3600.f); }
	const float Share = Garment.Step(Dt, Heat, Fold, Scale);
	const float Fever = Garment.Fever();
	if (!bHotTold && Fever > 0.35f) { bHotTold = true; Tip(TEXT("You are overheating and the water hardly moves: a cooling tube is pinched. Slow down"), 9.f); UE_LOG(LogA9Expedition, Display, TEXT("[A9] GIYSI sıcak: %.0f kJ, katlanma %.2f, akış %.2f"), Garment.StoredKj, Fold, FA9Garment::Flow(Fold)); }
	else if (bHotTold && Fever < 0.05f) { bHotTold = false; }
	return Share;
}

bool AA9SurfaceAstronaut::VisorHurt() const { return Fall && Fall->Hull.Stage() >= EA9Visor::MicroCrack; }

void AA9SurfaceAstronaut::NewHelmet()
{
	if (!VisorHurt()) { return; }
	if (UAetherEventDirectorSubsystem* D = GetWorld()->GetSubsystem<UAetherEventDirectorSubsystem>()) { D->Remember(TEXT("Suit.VisorChanged"), static_cast<int32>(Fall->Hull.Stage())); }
	Fall->Hull.Repair();
	MendT = 0.f;
	Tip(TEXT("New visor fitted. The seal holds"), 7.f);
}

double AA9SurfaceAstronaut::AirAway() const
{
	const FVector Me = GetActorLocation();
	if (Far) { return FVector::Dist2D(Far->NearestAir(Me), Me); }
	double Best = FVector::Dist2D(Ladder, Me);
	if (Base)
	{
		const FA9BaseRecord& B = A9LunarMemory::Get().Base;
		for (int32 i = 0; i < B.Buildings.Num() && i < A9Base::N; ++i) { if (A9Base::Buildings()[i].bPressurised && A9Base::Running(B, static_cast<EA9Building>(i))) { Best = FMath::Min(Best, FVector::Dist2D(B.Buildings[i].At, Me)); } }
	}
	return Best;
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
	const bool bAir = (Base && Base->IsBreathable(GetActorLocation())) || (Far && FVector::Dist2D(Far->NearestAir(GetActorLocation()), GetActorLocation()) < 380.0);
	{
		const float Want = bAir ? 0.f : FMath::Clamp(1.f - GA9SunNow * 4.f, 0.f, 1.f);
		LampOn = FMath::FInterpConstantTo(LampOn, Want, Dt, 1.2f);
		HeadLamp->SetVisibility(LampOn > 0.01f);
		HeadLamp->SetIntensity(LampOn * CVarHeadLamp.GetValueOnGameThread());
	}
	if (Visor)
	{
		const APlayerController* PC = GetWorld()->GetFirstPlayerController();
		const bool bFeet = GetCharacterMovement()->IsMovingOnGround();
		if (bFeet && !bWasOnFeet && !bDriving && Used > 3.f) { Visor->Add(0.022f); }                                   // zıplayıp inince kalkan toz
		bWasOnFeet = bFeet;
		if (bDriving && Rover && !bAir) { Visor->Add(Dt * 0.0045f * FMath::Min(1.f, FMath::Abs(static_cast<float>(Rover->GetSpeed())) / 300.f)); }
		if (bAir && !bWasAir) { Visor->Brush(); }
		bWasAir = bAir;
		if (PC && !bAir && (PC->WasInputKeyJustPressed(EKeys::Z) || PC->WasInputKeyJustPressed(EKeys::Gamepad_RightThumbstick)) && !(Base && Base->HasInput())) { Visor->Wipe(); Sound(TEXT("SW_EX_Adim_1"), 0.5f); }
		if ((SunLook -= Dt) <= 0.f)
		{
			SunLook = 0.25f;
			float Best = -1.f;
			for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It) { const ULightComponent* L = It->GetLightComponent(); if (L && L->IsVisible() && L->Intensity > Best) { Best = L->Intensity; SunTo = -L->GetForwardVector(); } }
			FHitResult H;
			FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Visor), false, this);
			const FVector From = Eye->GetComponentLocation();
			bSunny = Best > 0.f && GA9SunNow > 0.05f && !bAir && !GetWorld()->LineTraceSingleByChannel(H, From + SunTo * 40.0, From + SunTo * 6000.0, ECC_Visibility, Q);
		}
		Visor->Step(Dt, SunTo, Eye->GetForwardVector(), bSunny, Garment.Fever());
	}
	TickFall(Dt, bAir);
	if (bAir && Garment.StoredKj > 0.f) { Garment.StoredKj = FMath::Max(0.f, Garment.StoredKj - Dt * 12.f); }
	{
		const float Fever = Garment.Fever();
		if (Fever > 0.12f && !HotBreath)
		{
			if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_Nefes.SW_A9_Nefes"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { HotBreath = UGameplayStatics::SpawnSound2D(this, S, 0.01f, 1.f, 0.f, nullptr, false, false); }
		}
		if (HotBreath)
		{
			const bool bOn = Fever > 0.08f;
			if (bOn && !HotBreath->IsPlaying()) { HotBreath->Play(); }
			else if (!bOn && HotBreath->IsPlaying()) { HotBreath->Stop(); }
			HotBreath->SetVolumeMultiplier(FMath::GetMappedRangeValueClamped(FVector2f(0.08f, 0.8f), FVector2f(0.02f, 0.55f), Fever));
			HotBreath->SetPitchMultiplier(FMath::Lerp(1.05f, 1.55f, Fever));
		}
	}
	const bool bHose = !bAir && Base && (FVector::Dist2D(GetActorLocation(), Ladder) < 300.0 || Base->AtShelter(GetActorLocation())), bHeld = (Base && Base->HasInput()) || (Far && Far->HasInput());
	const double Pace = GetVelocity().Size2D();
	if (bAir || bHose) { Cooling = FMath::Min(1.f, Cooling + Dt * 0.05f); SuitCell = FMath::Min(1.f, SuitCell + Dt * 0.05f); if (Cooling > 0.3f) { bPurge = false; } }
	else if (!bHeld)
	{
		// Isı işten gelir: koşan insan yürüyenden çok, oturan az üretir. Güneşte biraz daha.
		const float Heat = bDriving ? 0.6f : (Pace > 230.0 ? 1.7f : (Pace > 40.0 ? 1.f : 0.65f));
		const float Load = Heat * (GA9SunNow > 0.05f ? 1.1f : 0.85f);
		// Süblimatör taşınan ısı kadar su harcar: ezik hortumda su yavaş azalır, beden ısınır.
		Cooling = FMath::Max(0.f, Cooling - Dt / SuitLife() * 0.82f * Load * CoolingLoad * TickGarment(Dt, Load, bDriving));
		SuitCell = FMath::Max(0.f, SuitCell - Dt / SuitLife() * (0.80f + 0.25f * LampOn));
		if (!bPurge && (Cooling <= 0.f || SuitCell <= 0.f)) { bPurge = true; Note = TEXT("No cooling: emergency oxygen flow. Walk, do not run"); NoteUntil = Clock + 8.f; UE_LOG(LogA9Expedition, Display, TEXT("[A9] Elbise: acil akış, su %.0f%% akü %.0f%% oksijen %.0f%%"), Cooling * 100.f, SuitCell * 100.f, Oxygen * 100.f); }
		// Geri dönüş sınırı: araç bozulsa bile yürüyerek dönecek oksijen kalmalı.
		const double Need = SecondsHome(), Have = SecondsLeft();
		if (!bTurnBack && Need > Have) { bTurnBack = true; Note = TEXT("Walk-back limit: turn around now"); NoteUntil = Clock + 9.f; Say(TEXT("EX_Oxygen"), true); UE_LOG(LogA9Expedition, Display, TEXT("[A9] Geri dönüş sınırı: %.0f m, %.0f s gerekli, %.0f s var"), AirAway() * 0.01, Need, Have); }
		else if (bTurnBack && Need < Have * 0.7) { bTurnBack = false; }
	}
	if (Rover && !bDriving && (Base || Far) && FVector::Dist2D(Rover->GetActorLocation(), Far ? Far->NearestAir(Rover->GetActorLocation()) : Ladder) < 3000.0) { Rover->Charge(Dt / 240.f); }
	if (bAir) { Oxygen = FMath::Min(1.f, Oxygen + Dt * 0.06f); if (Oxygen > 0.4f) { bWarned = bWarnedLow = false; } }
	else if (Base && FVector::Dist2D(GetActorLocation(), Ladder) < 300.0) { Oxygen = FMath::Min(1.f, Oxygen + Dt * 0.03f); if (Oxygen > 0.4f) { bWarned = bWarnedLow = false; } }   // merdivendeki hortum
	else if (!(Base && Base->HasInput()) && !(Far && Far->HasInput())) { Oxygen = FMath::Max(0.f, Oxygen - Dt / SuitLife() * ((Pace > 230.0 ? 1.35f : 1.f) * (bPurge ? 2.5f : 1.f) * Garment.OxygenLoad() + (Fall ? Fall->Hull.Burn() : 0.f))); }
	if (!bWarned && Oxygen < 0.25f) { bWarned = true; Say(TEXT("EX_Oxygen"), true); }
	if (!bWarnedLow && Oxygen < 0.10f) { bWarnedLow = true; Say(TEXT("EX_OxygenLow"), true); }
	if (bCarrying && Carried) { Carried->SetWorldLocationAndRotation(Eye->GetComponentLocation() + FRotator(0, Yaw, 0).RotateVector(FVector(66, 0, -84)), FRotator(0, Yaw + 90.f, 0)); }
	TickReceiver(Dt);
	SyncIn -= Dt;
	if (SyncIn <= 0.f) { SyncIn = 45.f; SyncSite(); }
	if (bUse) { bUse = false; UsedAt = GetWorld()->GetTimeSeconds(); if (!EventPrompt.IsEmpty()) { bEventUse = true; } if (bDriving) { LeaveRover(); } else { Use(); } }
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
	if (bDriving) { Prompt = Rover && Rover->GetSpeed() < 30.0 ? TEXT("E: Step off") : TEXT(""); }
	else if (Prompt.IsEmpty() || (G.Kind == EGoal::Return && Dist > 2.6)) { const FString L = LivingPrompt(); if (!L.IsEmpty()) { Prompt = L; } }
	if (Base && !bDriving) { Prompt = Base->Prompt(GetActorLocation()); if (Prompt.IsEmpty()) { Prompt = FVector::Dist2D(GetActorLocation(), Ladder) < 260.0 ? FString(TEXT("Filling the suit      E: End this visit")) : LivingPrompt(); } if (Clock >= NoteUntil && !Base->Notice().IsEmpty()) { Note = Base->Notice(); NoteUntil = Clock + 0.2f; } }
	if (Far && !bDriving)
	{
		const FString Own = Far->Prompt(GetActorLocation()), Else = LivingPrompt();
		Prompt = Else.Contains(TEXT("rover")) || Own.IsEmpty() ? Else : Own;
		if (Prompt.IsEmpty() && bAir && Oxygen < 0.98f) { Prompt = TEXT("Filling the suit"); }
	}
	if (Far && Clock >= NoteUntil && !Far->Notice().IsEmpty()) { Note = Far->Notice(); NoteUntil = Clock + 0.2f; }
	const int32 Left = FMath::CeilToInt(SecondsLeft());
	if (Fall && !bDriving) { if (const FString Own = Fall->Prompt(); !Own.IsEmpty()) { Prompt = Own; } }
	if (Prompt.IsEmpty() && !EventPrompt.IsEmpty()) { Prompt = EventPrompt; }
	// Su ve akü yalnız sınırlayıcı olunca yazılır.
	const FString Thin = (Fall && Fall->Hull.Stage() >= EA9Visor::StructuralCrack ? FString::Printf(TEXT("      SUIT %.1f KPA"), Fall->Hull.KPa) : FString()) + (Cooling < 0.30f || Cooling < Oxygen - 0.12f ? FString::Printf(TEXT("      COOLING WATER %.0f%%"), Cooling * 100.f) : FString()) + (SuitCell < 0.20f ? FString::Printf(TEXT("      SUIT BATTERY %.0f%%"), SuitCell * 100.f) : FString()) + (bDriving && Rover ? FString::Printf(TEXT("      ROVER BATTERY %.0f%%"), Rover->GetCharge() * 100.f) : FString());
	if (Visor && Prompt.IsEmpty() && Visor->Mean() > 0.36f) { Prompt = TEXT("Z: Wipe the visor"); }
	if (!bDriving && UA9PadGuide::Wants(this))
	{
		// Ekrandaki iş neyse rehber de odur.
		FString Use = Prompt, Rest;
		int32 At = Prompt.Find(TEXT("E: "), ESearchCase::CaseSensitive);
		Use = At == 0 || (At > 0 && Prompt[At - 1] == TEXT(' ')) ? Prompt.Mid(At + 3) : FString();
		if (Use.Split(TEXT("   "), &Use, &Rest)) { Use.TrimStartAndEndInline(); }
		UA9PadGuide::Offer(this, TEXT("Surface"), {
			{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), Use, true },
			{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Walk") },
			{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
			{ { EKeys::Gamepad_FaceButton_Top }, TEXT("SPACE"), TEXT("Jump") },
			{ { EKeys::Gamepad_LeftThumbstick }, TEXT("SHIFT"), TEXT("Run") },
			{ { EKeys::Gamepad_FaceButton_Left }, TEXT("F"), Fall && Fall->Hull.CanPatch() ? TEXT("Hold: patch the suit") : TEXT(""), true },
			{ { EKeys::Gamepad_RightThumbstick }, TEXT("Z"), Visor && Visor->Mean() > 0.2f ? TEXT("Wipe the visor") : TEXT("") },
			{ { EKeys::Gamepad_DPad_Right }, TEXT("R"), TEXT("Switch the receiver") } }, 2);
	}
	Panel->Set(FString::Printf(TEXT("OXYGEN %.0f%%   %d:%02d      %s      LANDER %.0f M"), Oxygen * 100.f, Left / 60, Left % 60, Far ? *Far->StatusText() : *FString::Printf(TEXT("SCIENCE %d"), R.Science()), FVector::Dist2D(GetActorLocation(), CraftGround) * 0.01) + (bDriving && Rover ? FString::Printf(TEXT("      %.0f KM/H"), FMath::Abs(Rover->GetSpeed()) * 0.036) : FString()) + Thin + (ReceiverText.IsEmpty() ? FString() : TEXT("\n") + ReceiverText),
		Dist > 2.6 ? FString::Printf(TEXT("%s   %.0f m"), *G.Text, Dist) : G.Text, Arrow, Prompt, Clock < NoteUntil ? Note : FString(), Oxygen < 0.25f || (Fall && Fall->Hull.HoleMm > 0.f && !Fall->Hull.bPatched));
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	const bool bHide = (Moon && Moon->IsWatchingEarth()) || (Base && Base->HidesSuit()) || (Far && Far->HidesSuit());
	Helmet->SetVisibility(!bHide);
	if (Visor) { Visor->SetVisibility(!bHide); }
	// Oyuncu başka bir odadan ya da kokpitten bakıyorsa miğferin yazıları orada görünmez.
	const APlayerController* Looker = GetWorld()->GetFirstPlayerController();
	const AActor* Seen = Looker ? Looker->GetViewTarget() : nullptr;
	const bool bElsewhere = Seen && Seen != this && !bDriving && FVector::Dist(Seen->GetActorLocation(), GetActorLocation()) > 20000.0;
	Panel->SetVisibility((Menu && Menu->IsMenuOpen()) || bHide || bElsewhere || (Base && (Base->HasInput() || Base->IsAway())) || (Far && Far->HasInput()) ? ESlateVisibility::Hidden : ESlateVisibility::HitTestInvisible);
}

// ---------------------------------------------------------------------------
// Yaşayan Ay
// ---------------------------------------------------------------------------

void AA9SurfaceAstronaut::SetupLiving()
{
	UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if (!Moon || !Craft.IsValid()) { return; }
	bVisit = bVisitFlag(this);
	const bool bFarSide = A9FarTerrain::IsFar(GetWorld());
	const FA9ExpeditionRecord& R = ExRecord(this);
	const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	if (Program && Program->GetActive() && Program->GetActive()->bBase)
	{
		FA9MoonSite* Site = Moon->SiteAt(Craft->GetActorLocation(), Craft->GetActorRotation(), TEXT("Moonbase"), 1.f);
		SiteId = Site ? Site->Id : -1;
		Base = GetWorld()->SpawnActor<AA9BaseSite>();
		if (Base) { Base->Begin(this, Craft->GetActorLocation()); }
	}
	else if (bFarSide) { SiteId = -1; }   // uzak yüz: yakın yüzün kalıcı kaydına yer açılmaz
	else if (!bVisit)
	{
		FA9MoonSite* Site = Moon->SiteAt(Craft->GetActorLocation(), Craft->GetActorRotation(), TEXT("Expedition"), R.LandingVS);
		SiteId = Site ? Site->Id : -1;
	}
	else
	{
		// Ziyaret: yeni izler ve araç, yanına inilen eski yerin kaydına eklenir.
		double Best = 1.0e9;
		for (const FA9MoonSite& S : A9LunarMemory::Get().Sites) { const double D = FVector::Dist2D(S.Location, Craft->GetActorLocation()); if (D < Best) { Best = D; SiteId = S.Id; } }
	}
	Moon->Rebuild(bVisit ? -1 : SiteId, SiteId);
	Moon->ClearAround(Craft->GetActorLocation());
	FVector N;
	const FVector Dir = FRotator(0, Craft->GetActorRotation().Yaw + 225.0, 0).Vector();
	if (!Ground(CraftGround + Dir * 500.0, StowAt, N)) { StowAt = CraftGround + Dir * 500.0; }
	// Kayıttan sürüyorsa araç bırakıldığı yerdedir.
	if (const FA9MoonSite* Site = A9LunarMemory::Find(SiteId); Site && (Site->Left & 8))
	{
		Rover = GetWorld()->SpawnActor<AA9LunarRover>();
		if (Rover) { Rover->Place(FVector(Site->Rover.X, Site->Rover.Y, CraftGround.Z), Site->Rover.Z, false); }
	}
	if (Base || bFarSide) { return; }
	int32 Near = 0;
	for (const FA9MoonSite& S : A9LunarMemory::Get().Sites) { if (S.Id != SiteId && (S.bStageLeft || S.Left) && FVector::Dist2D(S.Location, CraftGround) < 35000.0) { ++Near; } }
	if (Near > 0) { Say(TEXT("EX_OldSite")); }
}

void AA9SurfaceAstronaut::SyncSite()
{
	FA9MoonSite* Site = A9LunarMemory::Find(SiteId);
	if (Site)
	{
		const FA9ExpeditionRecord& R = ExRecord(this);
		if (!bVisit)
		{
			Site->Samples = R.SampleCount();
			Site->Science = R.Science();
			Site->WalkedM = R.EvaDistance;
		}
		if (Rover) { Site->Left |= 8; Site->Rover = FVector(Rover->GetActorLocation().X, Rover->GetActorLocation().Y, Rover->GetHeading()); Site->DroveM = FMath::Max(Site->DroveM, Rover->GetDroveM()); }
	}
	A9LunarMemory::Save();
}

void AA9SurfaceAstronaut::DeployRover()
{
	FVector N, At;
	const FVector Dir = (StowAt - CraftGround).GetSafeNormal2D();
	if (Rover || !Ground(CraftGround + Dir * 1050.0, At, N)) { return; }
	Rover = GetWorld()->SpawnActor<AA9LunarRover>();
	if (!Rover) { return; }
	Rover->Place(At, Dir.Rotation().Yaw + 90.0, true);
	if (Far) { Far->SetRover(Rover); }
	Sound(TEXT("SW_EX_Kenetlenme"), 0.5f);
	Say(TEXT("EX_RoverOut"));
	Note = TEXT("The rover unfolds by its own springs. 210 kg on Earth, 35 here.");
	NoteUntil = Clock + 6.f;
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Ay aracı açıldı"));
	SyncSite();
}

void AA9SurfaceAstronaut::EnterRover()
{
	if (!Rover || !Rover->IsReady() || bCarrying) { return; }
	bDriving = true;
	LookYaw = 0.f;
	Pitch = -8.f;
	GetCharacterMovement()->DisableMovement();
	SetActorEnableCollision(false);
	Rover->KeepOut.Reset();
	Rover->KeepOut.Emplace(CraftGround, 720.0);
	if (Base) { Base->AddKeepOut(Rover->KeepOut); }
	if (Far) { Far->AddKeepOut(Rover->KeepOut); }
	else { for (const FA9MoonSite& S : A9LunarMemory::Get().Sites) { if (S.Id != SiteId && S.bStageLeft) { Rover->KeepOut.Emplace(S.Location, 700.0); } }
	if (const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>()) { for (const FVector& F : Moon->FindPlaces()) { Rover->KeepOut.Emplace(F, 330.0); } } }
	const int32 Id = SiteId;
	Rover->OnTrack = [Id](const FVector& P, bool bBreak)
	{
		FA9MoonSite* Site = A9LunarMemory::Find(Id);
		if (!Site) { return; }
		if (Site->Tracks.Num() >= A9LunarMemory::MaxTrack) { Site->Tracks.RemoveAt(0, 300); }
		Site->Tracks.Add(bBreak ? MIN_int32 : Site->Pack(P));
	};
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Ay aracına binildi"));
}

void AA9SurfaceAstronaut::LeaveRover()
{
	if (!Rover || FMath::Abs(Rover->GetSpeed()) > 40.0) { return; }
	bDriving = false;
	Yaw = static_cast<float>(Rover->GetHeading()) + LookYaw;
	FVector P, N;
	SetActorEnableCollision(true);
	if (Ground(Rover->ExitPoint(), P, N)) { SetActorLocation(P + FVector(0, 0, 105), false, nullptr, ETeleportType::TeleportPhysics); }
	GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	LastPilotAt = GetActorLocation();
	Stuck = 0.f;
	if (Rover->OnTrack) { Rover->OnTrack(FVector::ZeroVector, true); }
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Araçtan inildi: %.0f m sürüldü"), Rover->GetDroveM());
	SyncSite();
}

void AA9SurfaceAstronaut::TickDrive(float Dt, float Throttle, float Steer)
{
	if (!Rover) { bDriving = false; return; }
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if (!(Moon && Moon->IsWatchingEarth())) { Rover->Drive(Throttle, Steer); }
	const FVector E = Rover->SeatEye();
	SetActorLocation(E - FVector(0, 0, 78.0), false, nullptr, ETeleportType::TeleportPhysics);
	Yaw = static_cast<float>(Rover->GetHeading()) + LookYaw;
	const FRotator Car = Rover->GetActorRotation();
	Eye->SetWorldLocationAndRotation(E, FRotator(Pitch + Car.Pitch * FMath::Cos(FMath::DegreesToRadians(LookYaw)) * 0.8, Yaw, Car.Roll * 0.6));
}

int32 AA9SurfaceAstronaut::NearestFind(bool bUnfoundOnly, double& OutM) const
{
	OutM = 1.0e9;
	int32 Best = -1;
	if (Far) { return -1; }
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if (!Moon) { return -1; }
	const TArray<FVector>& F = Moon->FindPlaces();
	for (int32 i = 0; i < F.Num(); ++i)
	{
		if (bUnfoundOnly && (A9LunarMemory::Get().Found & (1 << i))) { continue; }
		const double D = FVector::Dist2D(F[i], GetActorLocation()) * 0.01;
		if (D < OutM) { OutM = D; Best = i; }
	}
	return Best;
}

int32 AA9SurfaceAstronaut::FindInReach() const
{
	double M;
	const int32 I = NearestFind(false, M);
	return M < 3.4 ? I : -1;
}

bool AA9SurfaceAstronaut::AtOldLeg() const
{
	if (Far || (!bVisit && !Base)) { return false; }
	const FA9MoonSite* Old = nullptr;
	for (const FA9MoonSite& S : A9LunarMemory::Get().Sites) { if (S.bStageLeft && (!Old || S.Id < Old->Id)) { Old = &S; } }
	return Old && FVector::Dist2D(GetActorLocation(), Old->Location) < 540.0;
}

FString AA9SurfaceAstronaut::LivingPrompt() const
{
	if (AtOldLeg()) { return TEXT("E: Look at the landing leg"); }
	if (const int32 F = FindInReach(); F >= 0) { return FString::Printf(TEXT("E: %s"), A9LunarMemory::Finds()[F].Prompt); }
	if (Rover && Rover->IsReady() && FVector::Dist2D(GetActorLocation(), Rover->GetActorLocation()) < 260.0) { return TEXT("E: Drive the rover"); }
	if (!Rover && !bCarrying && FVector::Dist2D(GetActorLocation(), StowAt) < 240.0) { return TEXT("E: Unfold the rover"); }
	if (Far) { return FString(); }
	for (const FA9MoonSite& S : A9LunarMemory::Get().Sites) { if (S.Id != SiteId && (S.Left & 1) && FVector::Dist2D(GetActorLocation(), S.Station) < 300.0) { return TEXT("E: Check your old station"); } }
	return FString();
}

bool AA9SurfaceAstronaut::UseLiving()
{
	auto Tell = [this](const FString& T, float S) { Note = T; NoteUntil = Clock + S; };
	if (AtOldLeg())
	{
		Tell(TEXT("Scratched into the leg with a hammer, in square capitals:\nNORA. YOU CAN SEE EVERYONE FROM HERE AND NO ONE IS SHOUTING.   T.M.  1969"), 16.f);
		FA9LunarMemoryRecord& M = A9LunarMemory::Get();
		if (!M.bLegRead) { M.bLegRead = true; A9LunarMemory::Save(); }
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] İniş ayağındaki yazı okundu"));
		return true;
	}
	if (const int32 F = FindInReach(); F >= 0)
	{
		const FA9Find& Find = A9LunarMemory::Finds()[F];
		FA9LunarMemoryRecord& M = A9LunarMemory::Get();
		const bool bNew = !(M.Found & (1 << F));
		M.Found |= 1 << F;
		Sound(TEXT("SW_EX_Kayit"), 0.6f);
		Tell(FString::Printf(TEXT("%s. %s\n\nIn real history: %s"), Find.Name, Find.Story, Find.History), 14.f);
		if (bNew) { Say(Find.Line); SyncSite(); }
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Buluntu %d: %s (%d / %d)"), F + 1, Find.Name, A9LunarMemory::FoundCount(), A9LunarMemory::Finds().Num());
		return true;
	}
	if (Rover && Rover->IsReady() && FVector::Dist2D(GetActorLocation(), Rover->GetActorLocation()) < 260.0) { EnterRover(); return true; }
	if (!Rover && FVector::Dist2D(GetActorLocation(), StowAt) < 240.0) { DeployRover(); return true; }
	if (Far) { return false; }
	for (const FA9MoonSite& S : A9LunarMemory::Get().Sites)
	{
		if (S.Id == SiteId || !(S.Left & 1) || FVector::Dist2D(GetActorLocation(), S.Station) >= 300.0) { continue; }
		const FTimespan Age = FDateTime::Now() - S.When;
		const int32 Quakes = 2 + (S.Id * 7 + static_cast<int32>(Age.GetTotalHours())) % 9;
		Tell(FString::Printf(TEXT("%s. Set up on %s. Still sending.\n%d small moonquakes on its tape."), *S.Title(), *S.When.ToString(TEXT("%d.%m.%Y")), Quakes), 9.f);
		Sound(TEXT("SW_EX_Kayit"), 0.5f);
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Eski istasyon okundu: %s"), *S.Title());
		return true;
	}
	return false;
}

void AA9SurfaceAstronaut::TickReceiver(float Dt)
{
	ReceiverText.Reset();
	if (Receiver == EReceiver::Off) { return; }
	auto Bearing = [this](const FVector& To) { return FMath::FindDeltaAngleDegrees(Yaw, static_cast<float>((To - GetActorLocation()).Rotation().Yaw)); };
	auto Arrow = [](float Off) { return FMath::Abs(Off) < 12.f ? TEXT("AHEAD") : (Off > 0.f ? TEXT("RIGHT >") : TEXT("< LEFT")); };
	if (Receiver == EReceiver::Places)
	{
		FString T = FString::Printf(TEXT("LANDER %.0f M %s"), FVector::Dist2D(GetActorLocation(), CraftGround) * 0.01, Arrow(Bearing(CraftGround)));
		if (Rover && !bDriving) { T += FString::Printf(TEXT("      ROVER %.0f M %s"), FVector::Dist2D(GetActorLocation(), Rover->GetActorLocation()) * 0.01, Arrow(Bearing(Rover->GetActorLocation()))); }
		const FA9MoonSite* Best = nullptr;
		for (const FA9MoonSite& S : A9LunarMemory::Get().Sites) { if (S.Id != SiteId && (S.bStageLeft || S.Left) && (!Best || FVector::DistSquared2D(S.Location, GetActorLocation()) < FVector::DistSquared2D(Best->Location, GetActorLocation()))) { Best = &S; } }
		if (Best) { T += FString::Printf(TEXT("      %s %.0f M %s"), *Best->Title().ToUpper(), FVector::Dist2D(GetActorLocation(), Best->Location) * 0.01, Arrow(Bearing(Best->Location))); }
		ReceiverText = T;
		return;
	}
	// Yönlü anten: güç uzaklıkla ve bakış açısıyla düşer. Uzaklık yazılmaz; oyuncu dinleyerek bulur.
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if (!Moon) { return; }
	float Best = 0.f;
	int32 Which = -1;
	for (int32 i = 0; i < Moon->FindPlaces().Num(); ++i)
	{
		if (A9LunarMemory::Get().Found & (1 << i)) { continue; }
		const double D = FMath::Max(FVector::Dist2D(Moon->FindPlaces()[i], GetActorLocation()) * 0.01, 1.0);
		const float Face = FMath::Pow(FMath::Max(0.f, FMath::Cos(FMath::DegreesToRadians(Bearing(Moon->FindPlaces()[i]) * 0.5f))), 7.f);
		const float L = FMath::Clamp(1.15f - 0.19f * FMath::Loge(static_cast<float>(D)), 0.04f, 1.f) * (0.18f + 0.82f * Face);
		if (L > Best) { Best = L; Which = i; }
	}
	SignalLevel = FMath::FInterpTo(SignalLevel, Best, Dt, 5.f);
	if (Which < 0) { ReceiverText = TEXT("RECEIVER   NO UNKNOWN SIGNALS"); return; }
	const int32 Bars = FMath::Clamp(FMath::RoundToInt(SignalLevel * 12.f), 1, 12);
	ReceiverText = TEXT("RECEIVER   ") + FString::ChrN(Bars, TEXT('|')) + FString::ChrN(12 - Bars, TEXT('.'));
	BeatIn -= Dt;
	if (BeatIn <= 0.f) { BeatIn = A9LunarMemory::Finds()[Which].BeatSeconds; Sound(TEXT("SW_EX_Bip"), 0.10f + 0.5f * SignalLevel); }
}

/** Test pilotu: aracı açar, sürer, eski cihazı bulur, döner. true = bu karede hareketi o yönetti. */
bool AA9SurfaceAstronaut::DriveTo(float Dt, const FVector& To, double StopM, FVector2D& Move)
{
	const FVector From = Rover->GetActorLocation();
	const double M = FVector::Dist2D(To, From) * 0.01;
	// Yolda yasak çember varsa kenarından geçen bir ara noktaya sürer.
	FVector Via = To;
	double Near = 1.0e12;
	for (const TPair<FVector, double>& K : Rover->KeepOut)
	{
		const FVector Line = (To - From).GetSafeNormal2D();
		const double Along = FVector::DotProduct(K.Key - From, Line), Side = FVector::DotProduct(K.Key - From, FVector::CrossProduct(FVector::UpVector, Line));
		if (FVector::Dist2D(K.Key, To) < K.Value + 100.0 || Along < -K.Value * 0.5 || Along > M * 100.0 || FMath::Abs(Side) > K.Value + 170.0 || Along > Near) { continue; }
		Near = Along;
		Via = K.Key - FVector::CrossProduct(FVector::UpVector, Line) * (Side >= 0.0 ? 1.0 : -1.0) * (K.Value + 420.0);
	}
	AroundLeft -= Dt;
	if (AroundLeft > 0.f) { Via = Around; if (FVector::Dist2D(From, Around) < 350.0) { AroundLeft = 0.f; } }
	const FVector D = Via - From;
	// Kaya tarlası: saniyede üç kez yelpaze taranır, hedefe en yakın açık yön seçilir (sürücü de böyle yapar).
	SteerIn -= Dt;
	if (SteerIn <= 0.f)
	{
		SteerIn = 0.33f;
		const double Aim = D.Rotation().Yaw, Look = FMath::Clamp(D.Size2D() - 100.0, 350.0, 1200.0);
		double Best = -1.0e9;
		for (int32 k = -6; k <= 6; ++k)
		{
			const double Turn = k * 15.0, Free = Rover->ClearAhead(Aim + Turn, Look);
			const double Worth = Free / Look * 100.0 - FMath::Abs(Turn) * 0.55 - FMath::Abs(Turn - SteerBy) * 0.12;
			if (Worth > Best) { Best = Worth; SteerNext = Turn; }
		}
		SteerBy = SteerNext;
	}
	const float Off = FMath::FindDeltaAngleDegrees(static_cast<float>(Rover->GetHeading()), static_cast<float>(D.Rotation().Yaw + SteerBy));
	const double Want = FMath::Clamp((M - StopM) * 40.0, 0.0, FMath::Abs(Off) > 35.f ? 150.0 : 360.0);
	// Engel: 2 s geri çık, sonra yana kırarak dene.
	if (Rover->WasBlocked() && Stuck <= 0.f)
	{
		// Aynı yolu yeniden denemek yerine engelin yanından geçer; olmazsa daha geniş, üç denemede bir öbür yandan.
		Stuck = 6.f;
		const FVector Fwd = (To - From).GetSafeNormal2D(), Right = FVector::CrossProduct(FVector::UpVector, Fwd);
		Around = From + Right * ((Blocks / 3) % 2 ? -1.0 : 1.0) * (900.0 + 500.0 * (Blocks % 3)) + Fwd * 250.0;
		AroundLeft = 26.f;
		++Blocks;
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Ay aracı durdu: %s, dolaşma %d"), *Rover->BlockText, Blocks);
	}
	if (Stuck > 0.f) { Stuck -= Dt; if (Stuck < 2.6f) { Stuck = 0.f; } else { Move = FVector2D(-0.9, 0.0); return false; } }
	Move = FVector2D(FMath::Clamp((Want - Rover->GetSpeed()) / 60.0, -1.0, 1.0), FMath::Clamp(Off / 22.f, -1.f, 1.f));
	return M < StopM + 0.6 && FMath::Abs(Rover->GetSpeed()) < 35.0;
}

/** Uzak yüz test pilotu: oyuncunun yolundan yürür, uzak işlere ay aracını sürerek gider. */
bool AA9SurfaceAstronaut::TickFarPilot(float Dt, FVector2D& Move, bool& bRun)
{
	if (!Far) { return false; }
	FVector To;
	bool bNow = false, bDrive = false;
	ExploreTime += Dt;
	if (!Far->PilotTick(Dt, To, bNow, bDrive)) { return true; }
	if (Oxygen < 0.14f || (FarAir && Oxygen < 0.8f)) { FarAir = true; To = Far->NearestAir(GetActorLocation()); bNow = false; bDrive = FVector::Dist2D(To, GetActorLocation()) > 9000.0; } else { FarAir = false; }
	auto Walk = [&](const FVector& At, double StopCm)
	{
		const FVector D = At - GetActorLocation();
		const float Off = FMath::FindDeltaAngleDegrees(Yaw, static_cast<float>(D.Rotation().Yaw));
		if (D.Size2D() > 5.0) { Yaw += FMath::Clamp(Off, -150.f * Dt, 150.f * Dt); }
		Pitch = FMath::FInterpTo(Pitch, -8.f, Dt, 2.f);
		if (D.Size2D() < StopCm) { return true; }
		// Ay aracı katıdır: aradaysa çevresinden dolaşılır.
		const FVector2D Me(GetActorLocation() - CraftGround), Go(At - CraftGround);
		const double T = FMath::Clamp(-FVector2D::DotProduct(Me, Go - Me) / FMath::Max((Go - Me).SizeSquared(), 1.0), 0.0, 1.0);
		if ((Me + (Go - Me) * T).Size() < FMath::Min(640.0, Me.Size() - 25.0) && Go.Size() > 700.0) { Yaw = static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(Me.Y, Me.X))) + 78.f * (FVector2D::CrossProduct(Me, Go) >= 0.0 ? 1.f : -1.f); Move = FVector2D(1.0, 0.0); bRun = true; return false; }
		Move = FVector2D(FMath::Abs(Off) < 45.f ? 1.0 : 0.2, 0.0);
		bRun = true;
		Stuck += Dt;
		if (FVector::Dist2D(GetActorLocation(), LastPilotAt) > 60.0) { LastPilotAt = GetActorLocation(); Stuck = 0.f; }
		if (Stuck > 1.5f) { Move.Y = FMath::Fmod(Clock, 9.f) < 4.5f ? 1.0 : -1.0; }
		if (Stuck > 9.f) { FVector P, N; if (Ground(At - D.GetSafeNormal2D() * 80.0, P, N)) { TeleportTo(P + FVector(0, 0, 110), GetActorRotation(), false, true); ++Teleports; UE_LOG(LogA9Expedition, Warning, TEXT("[A9] Uzak yüz pilotu taşındı (%d)"), Teleports); } Stuck = 0.f; }
		return false;
	};
	if (bDriving)
	{
		const bool bThere = DriveTo(Dt, To, FVector::Dist2D(To, CraftGround) < 1000.0 ? 14.5 : 6.5, Move);   // iniş aracının çevresi araca kapalıdır
		if (ExploreTime > 200.f) { Move.X = 0.0; }
		if ((bThere || ExploreTime > 200.f) && FMath::Abs(Rover->GetSpeed()) < 35.0) { if (!bThere) { UE_LOG(LogA9Expedition, Warning, TEXT("[A9] Uzak yüz pilotu: 200 s'de varılamadı")); } LeaveRover(); ExploreTime = 0.f; }
		return true;
	}
	if (bDrive)
	{
		if (!Rover) { if (Walk(StowAt + (StowAt - CraftGround).GetSafeNormal2D() * 90.0, 120.0)) { DeployRover(); } return true; }
		if (!Rover->IsReady()) { return true; }
		if (Walk(Rover->GetActorLocation(), 235.0)) { EnterRover(); ExploreTime = 0.f; Stuck = 0.f; }
		return true;
	}
	// E tuşu önce araca biner: aracın dibindeyse işe basmadan önce birkaç adım uzaklaşır.
	const double RoverAway = Rover ? FVector::Dist2D(Rover->GetActorLocation(), GetActorLocation()) : 1.0e9;
	if (bNow && RoverAway < 380.0) { PilotAway = 7.f; }
	if (PilotAway > 0.f && Rover)
	{
		// İş isteği tek karelik gelir: uzaklaşma bitene kadar sürer, sonra E'ye basılır.
		PilotAway -= Dt;
		if (RoverAway > 410.0) { PilotAway = 0.f; bUse = true; return true; }
		const FVector R0 = Rover->GetActorLocation(), Side = (FVector::Dist2D(To, R0) > 420.0 ? To - R0 : GetActorLocation() - R0).GetSafeNormal2D();
		Walk(R0 + Side * 520.0, 60.0);
		return true;
	}
	Walk(To, 150.0);
	if (bNow) { bUse = true; }
	return true;
}

bool AA9SurfaceAstronaut::TickExplore(float Dt, FVector2D& Move, bool& bRun)
{
	const int32 Goal = CVarExplore.GetValueOnGameThread();
	if (Goal <= 0 || ExploreStep >= 9) { return false; }
	if (ExploreStep == 0 && !bVisit && NextGoal().Kind != EGoal::Return) { return false; }
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if (!Moon) { return false; }
	ExploreTime += Dt;
	auto Next = [this](int32 S) { UE_LOG(LogA9Expedition, Display, TEXT("[A9] Keşif adımı %d -> %d (%.0f s)"), ExploreStep, S, ExploreTime); ExploreStep = S; ExploreTime = 0.f; Stuck = 0.f; };
	auto Walk = [&](const FVector& To, double StopM) -> bool
	{
		const FVector D = To - GetActorLocation();
		const float Want = static_cast<float>(D.Rotation().Yaw), Off = FMath::FindDeltaAngleDegrees(Yaw, Want);
		Yaw += FMath::Clamp(Off, -140.f * Dt, 140.f * Dt);
		Pitch = FMath::FInterpTo(Pitch, -10.f, Dt, 2.f);
		if (D.Size2D() < StopM * 100.0) { return true; }
		Move = FVector2D(FMath::Abs(Off) < 40.f ? 1.0 : 0.15, 0.0);
		bRun = true;
		return false;
	};
	switch (ExploreStep)
	{
	case 0: Next(Rover ? 2 : 1); break;
	case 1: if (Walk(StowAt + (StowAt - CraftGround).GetSafeNormal2D() * 90.0, 1.2) || ExploreTime > 40.f) { if (ExploreTime > 40.f) { ++Teleports; FVector P, N; if (Ground(StowAt, P, N)) { TeleportTo(P + FVector(0, 0, 110), GetActorRotation(), false, true); } } DeployRover(); Next(2); } break;
	case 2: if (Rover && Rover->IsReady() && (Walk(Rover->GetActorLocation(), 2.3) || ExploreTime > 40.f)) { if (ExploreTime > 40.f) { ++Teleports; } EnterRover(); double M; ExploreTo = ExploreGot < Goal ? NearestFind(true, M) : -1; Next(ExploreTo >= 0 ? 3 : 6); } break;
	case 3: if (!bDriving) { Next(2); break; } if (DriveTo(Dt, Moon->FindPlaces()[ExploreTo], 5.2, Move)) { LeaveRover(); Next(4); } else if (ExploreTo >= 0 && ExploreTime > 240.f) { if (ExploreTime - Dt <= 240.f) { UE_LOG(LogA9Expedition, Warning, TEXT("[A9] Keşif: hedefe 240 s'de varılamadı")); } Move = FVector2D::ZeroVector; if (FMath::Abs(Rover->GetSpeed()) < 35.0) { LeaveRover(); ExploreGot = Goal; Next(2); } } break;
	case 4: if (Walk(Moon->FindPlaces()[ExploreTo], 2.2) || ExploreTime > 30.f) { bUse = true; Next(5); } break;
	case 5: if (ExploreTime > 6.f) { ++ExploreGot; Next(2); } break;
	case 6: if (!bDriving) { Next(9); break; } if (DriveTo(Dt, CraftGround + (Rover->GetActorLocation() - CraftGround).GetSafeNormal2D() * 1300.0, 1.0, Move) || ExploreTime > 240.f) { Move = FVector2D::ZeroVector; if (FMath::Abs(Rover->GetSpeed()) < 35.0) { LeaveRover(); Next(9); } } break;
	default: break;
	}
	return true;
}
