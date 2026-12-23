// A9EarthSubsystem.cpp

#include "Environment/A9EarthSubsystem.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EarthReturn/A9EarthReturnController.h"
#include "Expedition/A9ExpeditionController.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Horizon/A9FarTerrain.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Spacecraft/SpacecraftActor.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Earth, Log, All);

namespace
{
	// Ay'dan gerçek çap 1.9 derecedir; kokpit camından okunabilsin diye oyunda büyütülür (belgede yazılı).
	TAutoConsoleVariable<float> CVarSize(TEXT("a9.DunyaBoyut"), 3.4f, TEXT("Ay göğündeki Dünya'nın görünen çapı (derece). Gerçek değer 1.9."));
	// Dünya, Ay küresinden (0.08) yaklaşık 3-4 kat parlak görünür: aynı pozda ikisi de okunur.
	constexpr float EarthGain = 0.27f;
	constexpr double DistanceCm = 3.0e8;
	constexpr float CloudShell = 1.004f;
	constexpr float AirShell = 1.035f;      // M_A9_Dunya_Hava / Kabuk ile aynı
	const TCHAR* Root = TEXT("/Game/_Project/Orbit/Dunya/");

	FAutoConsoleCommandWithWorldAndArgs CmdEarth(TEXT("a9.Dunya"), TEXT("Dünya: durum | yon <yaw> <pitch> | gunes <yaw> <pitch> | boylam <derece> | normal"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* World)
		{
			UA9EarthSubsystem* E = World ? World->GetSubsystem<UA9EarthSubsystem>() : nullptr;
			if (!E) { return; }
			auto F = [&A](int32 i) { return A.IsValidIndex(i) ? FCString::Atof(*A[i]) : 0.f; };
			const FString Op = A.Num() > 0 ? A[0] : TEXT("durum");
			if (Op == TEXT("yon")) { E->SetTestView(F(1), F(2)); }
			else if (Op == TEXT("gunes")) { E->SetTestSun(F(1), F(2)); }
			else if (Op == TEXT("boylam")) { E->SetLongitude(F(1)); }
			else if (Op == TEXT("normal")) { E->ClearTest(); }
			int32 N = 0;
			for (TActorIterator<AActor> It(World); It; ++It) { if (It->ActorHasTag(TEXT("A9_Dunya"))) { ++N; } }
			UE_LOG(LogA9Earth, Display, TEXT("[A9] Dünya: görünür=%d yön=%s çap=%.2f° aydınlık=%.2f aktör=%d"), E->IsVisible() ? 1 : 0, *E->GetDirection().Rotation().ToCompactString(), E->GetDiameterDeg(), E->GetPhase(), N);
		}));
}

bool UA9EarthSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return W && W->IsGameWorld() && Super::ShouldCreateSubsystem(Outer);
}

TStatId UA9EarthSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9EarthSubsystem, STATGROUP_Tickables); }

bool UA9EarthSubsystem::IsReady() { return Actor != nullptr || Build(); }

bool UA9EarthSubsystem::Build()
{
	UWorld* World = GetWorld();
	if (bTried || !World) { return false; }
	bTried = true;
	UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/_Project/Orbit/SM_A9_Ay_Kure.SM_A9_Ay_Kure"));
	auto Load = [](const TCHAR* N) { return LoadObject<UMaterialInterface>(nullptr, *(FString(Root) + N + TEXT(".") + N), nullptr, LOAD_NoWarn | LOAD_Quiet); };
	UMaterialInterface* Mats[3] = { Load(TEXT("M_A9_Dunya_Yuzey")), Load(TEXT("M_A9_Dunya_Bulut")), Load(TEXT("M_A9_Dunya_Hava")) };
	if (!Mesh || !Mats[0] || !Mats[1] || !Mats[2])
	{
		UE_LOG(LogA9Earth, Warning, TEXT("[A9] Dünya varlıkları yok (py Tools/a9_dunya_kur.py)"));
		return false;
	}
	MeshRadius = FMath::Max(static_cast<float>(Mesh->GetBounds().BoxExtent.X), 1.f);
	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	P.ObjectFlags |= RF_Transient;
	Actor = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, P);
	if (!Actor) { return false; }
	Actor->Tags.Add(TEXT("A9_Dunya"));
	USceneComponent* Base = NewObject<USceneComponent>(Actor);
	Base->SetMobility(EComponentMobility::Movable);
	Actor->SetRootComponent(Base);
	Base->RegisterComponent();
	const float Shell[3] = { 1.f, CloudShell, AirShell };
	UStaticMeshComponent* Parts[3];
	for (int32 i = 0; i < 3; ++i)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Actor);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(Base);
		C->SetStaticMesh(Mesh);
		UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Mats[i], this);
		C->SetMaterial(0, M);
		Mids.Add(M);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->bAffectDistanceFieldLighting = false;
		C->SetTranslucentSortPriority(i);
		C->SetRelativeScale3D(FVector(Shell[i]));
		C->RegisterComponent();
		Parts[i] = C;
	}
	Surface = Parts[0]; Clouds = Parts[1]; Air = Parts[2];
	ReadSun();
	UE_LOG(LogA9Earth, Display, TEXT("[A9] Dünya kuruldu: yüzey + bulut + atmosfer, %d üçgen/küre"), Mesh->GetNumTriangles(0));
	return true;
}

void UA9EarthSubsystem::ReadSun()
{
	if (bTestSun) { return; }
	float Best = 0.f;
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
	{
		const ULightComponent* L = It->GetLightComponent();
		if (L && L->IsVisible() && L->Intensity > Best) { Best = L->Intensity; ToSun = -It->GetActorForwardVector(); }
	}
	if (Best > 0.f) { SunLux = Best; }
}

void UA9EarthSubsystem::SetMenuFraming(const FVector& Direction, float DiameterDeg)
{
	Dir = Direction.GetSafeNormal();
	MenuDeg = DiameterDeg;
}

void UA9EarthSubsystem::SetTestView(float Yaw, float Pitch) { Dir = FRotator(Pitch, Yaw, 0.f).Vector(); }
void UA9EarthSubsystem::SetTestSun(float Yaw, float Pitch) { bTestSun = true; ToSun = FRotator(Pitch, Yaw, 0.f).Vector(); }
void UA9EarthSubsystem::ClearTest() { bTestSun = false; Dir = FVector::ZeroVector; ReadSun(); }
float UA9EarthSubsystem::GetPhase() const { return static_cast<float>((1.0 - FVector::DotProduct(Dir, ToSun)) * 0.5); }

void UA9EarthSubsystem::SetCinematic(const FVector& Direction, float DiameterDeg, const FVector& Sun, float Longitude, float Night)
{
	bCinematic = true;
	CineDir = Direction.GetSafeNormal();
	CineDeg = DiameterDeg;
	CineSun = Sun;
	CineLon = Longitude;
	CineNight = Night;
}

void UA9EarthSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	UWorld* World = GetWorld();
	const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	if (!PC || !PC->PlayerCameraManager || !IsReady()) { return; }

	const UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>();
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	const bool bMenu = Menu && Menu->IsMenuOpen();
	bVisible = bCinematic ? CineDeg > 0.f : !AA9ExpeditionController::IsSpaceStage(World) && !(Story && Story->GetPhase() == EA9StoryPhase::Flashback) && !A9FarTerrain::IsFar(World);
	Actor->SetActorHiddenInGame(!bVisible);
	if (!bVisible) { return; }

	if (bCinematic) { Dir = CineDir; ShownDeg = CineDeg; SpinDeg = CineLon; }
	if (Dir.IsNearlyZero())
	{
		// Menüsüz başlangıç: menü kadrajıyla aynı yön (araç burnunun hafif sağı, ufkun üstü).
		for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { Dir = FRotator(7.f, It->GetActorRotation().Yaw + 4.f, 0.f).Vector(); break; }
		if (Dir.IsNearlyZero()) { return; }
	}
	SunTimer -= DeltaTime;
	if (SunTimer <= 0.f) { SunTimer = 1.f; ReadSun(); }

	const float Goal = bMenu && MenuDeg > 0.f ? MenuDeg : FMath::Clamp(CVarSize.GetValueOnGameThread(), 0.3f, 90.f);
	ShownDeg = bCinematic ? CineDeg : ShownDeg <= 0.f ? Goal : FMath::FInterpTo(ShownDeg, Goal, DeltaTime, 1.5f);
	SpinDeg = FMath::Fmod(SpinDeg + 0.0042f * DeltaTime, 360.f);     // gerçek dönüş hızı
	CloudDeg = FMath::Fmod(CloudDeg + 0.012f * DeltaTime, 360.f);    // bulutlar yüzeye göre yavaşça kayar

	const FVector Eye = PC->PlayerCameraManager->GetCameraLocation();
	const double Radius = DistanceCm * FMath::Sin(FMath::DegreesToRadians(ShownDeg * 0.5));
	// Kuzey yukarı, 23 derece eğik; Atlantik ve Afrika kameraya dönük başlar.
	const FQuat Tilt = FRotationMatrix::MakeFromXZ(-Dir, FVector::UpVector).ToQuat() * FRotator(0.f, 0.f, 23.f).Quaternion();
	Actor->SetActorLocationAndRotation(Eye + Dir * DistanceCm, Tilt);
	Actor->SetActorScale3D(FVector(Radius / MeshRadius));
	Surface->SetRelativeRotation(FRotator(0.f, SpinDeg, 0.f));
	Clouds->SetRelativeRotation(FRotator(0.f, SpinDeg + CloudDeg, 0.f));

	if (bCinematic && !CineSun.IsNearlyZero()) { ToSun = CineSun.GetSafeNormal(); SunTimer = 0.f; }
	const FLinearColor Sun(static_cast<float>(ToSun.X), static_cast<float>(ToSun.Y), static_cast<float>(ToSun.Z), 0.f);
	for (UMaterialInstanceDynamic* M : Mids)
	{
		M->SetVectorParameterValue(TEXT("SunDir"), Sun);
		M->SetScalarParameterValue(TEXT("Parlaklik"), SunLux / UE_PI * EarthGain);
	}
	Mids[0]->SetScalarParameterValue(TEXT("Gece"), bCinematic && CineNight > 0.f ? 0.12f * CineNight : 0.010f);
	Mids[0]->SetScalarParameterValue(TEXT("BulutKay"), CloudDeg / 360.f);
}
