// A9SunSubsystem.cpp

#include "Environment/A9SunSubsystem.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Spacecraft/SpacecraftActor.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Sun, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarSun(TEXT("a9.Gunes"), 1, TEXT("Görünen güneş diski ve kamaşma: 0 = kapalı, 1 = açık."));
	constexpr double Far = 5.0e9;            // cm; Ay küresinin ve Dünya'nın arkasında
	constexpr double HalfDeg = 16.0;         // kamaşma karesinin yarı açısı; diskin kendisi malzemede 0,2665 derece
	constexpr float DustRest = 0.035f, DustSun = 0.30f;
}

bool UA9SunSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}
TStatId UA9SunSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9SunSubsystem, STATGROUP_Tickables); }

bool UA9SunSubsystem::Build()
{
	UStaticMesh* Quad = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/_Project/Orbit/M_A9_Gunes.M_A9_Gunes"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	FActorSpawnParameters SP;
	SP.ObjectFlags |= RF_Transient;
	Holder = Quad && Mat ? GetWorld()->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, SP) : nullptr;
	if (!Holder) { bFailed = true; UE_LOG(LogA9Sun, Warning, TEXT("[A9] Güneş varlığı yok")); return false; }
	Disc = NewObject<UStaticMeshComponent>(Holder, TEXT("Gunes"));
	Holder->SetRootComponent(Disc);
	Disc->SetMobility(EComponentMobility::Movable);
	Disc->SetStaticMesh(Quad);
	Disc->SetMaterial(0, Mat);
	Disc->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Disc->SetCastShadow(false);
	Disc->bReceivesDecals = false;
	Disc->RegisterComponent();
	UE_LOG(LogA9Sun, Display, TEXT("[A9] Güneş kuruldu: 0,533 derece"));
	return true;
}

void UA9SunSubsystem::Scan()
{
	Lux = 0.f;
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
	{
		const ULightComponent* L = It->GetLightComponent();
		if (L && L->IsVisible() && L->Intensity > Lux) { Lux = L->Intensity; ToSun = -L->GetForwardVector(); }
	}
	// Pencere camları: malzeme örnekleri Tools/a9_im_kur.py
	for (TActorIterator<ASpacecraftActor> It(GetWorld()); It; ++It)
	{
		TArray<AActor*> All;
		It->GetAttachedActors(All, true, true);
		All.Add(*It);
		for (const AActor* A : All)
		{
			TInlineComponentArray<UStaticMeshComponent*> Comps(A);
			for (UStaticMeshComponent* C : Comps)
			{
				if (GlassDone.Contains(C)) { continue; }
				for (int32 i = 0; i < C->GetNumMaterials(); ++i)
				{
					const UMaterialInterface* M = C->GetMaterial(i);
					if (!M || (M->GetFName() != FName(TEXT("MI_A9_Ic_Cam")) && M->GetFName() != FName(TEXT("MI_A9_Dis_Pencere_Cami")))) { continue; }
					if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(i)) { Glass.Add(D); DustNow = -1.f; }
					GlassDone.AddUnique(C);
				}
			}
		}
	}
}

void UA9SunSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (bFailed) { return; }
	const UWorld* World = GetWorld();
	const APlayerController* PC = World->GetFirstPlayerController();
	if (!PC || !PC->PlayerCameraManager) { return; }
	Look -= DeltaTime;
	if (Look <= 0.f) { Look = Glass.Num() ? 0.5f : 2.f; Scan(); }
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	const UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>();
	// 200 lux altı "güneş" yoktur: menü ve stüdyo ışıkları disk çizdirmez.
	const bool bShow = CVarSun.GetValueOnGameThread() != 0 && Lux > 200.f && !(Menu && Menu->IsMenuOpen()) && !(Story && Story->GetPhase() == EA9StoryPhase::Flashback);
	if (!Disc && (!bShow || !Build())) { return; }
	Disc->SetVisibility(bShow);
	if (!bShow) { return; }
	const FVector Eye = PC->PlayerCameraManager->GetCameraLocation(), Fwd = PC->PlayerCameraManager->GetCameraRotation().Vector();
	Disc->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZ(-ToSun).ToQuat(), Eye + ToSun * Far, FVector(2.0 * Far * FMath::Tan(FMath::DegreesToRadians(HalfDeg)) / 100.0)));
	// Cam tozu: güneş görüş yönüne yaklaştıkça ileri saçılma artar
	const float Want = FMath::Lerp(DustRest, DustSun, static_cast<float>(FMath::Pow(FMath::Clamp(FVector::DotProduct(Fwd, ToSun), 0.0, 1.0), 5.0)));
	Shown = FMath::FInterpTo(Shown, Want, DeltaTime, 6.f);
	if (FMath::Abs(Shown - DustNow) > 0.003f) { DustNow = Shown; for (UMaterialInstanceDynamic* D : Glass) { if (D) { D->SetScalarParameterValue(TEXT("GlassDust"), Shown); } } }
}
