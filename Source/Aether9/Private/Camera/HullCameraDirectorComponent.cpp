// HullCameraDirectorComponent.cpp

#include "Camera/HullCameraDirectorComponent.h"

#include "Expedition/A9ExpeditionController.h"
#include "Camera/A9CameraManager.h"
#include "Engine/World.h"

#include "GameFramework/Actor.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"

UHullCameraComponent::UHullCameraComponent()
{
	// Seçilene kadar etkin değil: araç görüş hedefi olduğunda yalnızca seçilen kamera kullanılır.
	bAutoActivate = false;

	// Belgesel kamerası: geniş açı, derin netlik.
	SetFieldOfView(62.f);
	bConstrainAspectRatio = false;
}

UHullCameraDirectorComponent::UHullCameraDirectorComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
}

void UHullCameraDirectorComponent::BeginPlay()
{
	Super::BeginPlay();

	TArray<UHullCameraComponent*> Found;
	GetOwner()->GetComponents<UHullCameraComponent>(Found);
	Found.Sort([](const UHullCameraComponent& A, const UHullCameraComponent& B)
	{
		return A.SortOrder < B.SortOrder;
	});

	Cameras.Reset();
	Cameras.Append(Found);
	DeactivateAll();
}

void UHullCameraDirectorComponent::SetPilot(APawn* InPilot)
{
	Pilot = InPilot;
}

APlayerController* UHullCameraDirectorComponent::GetPilotController() const
{
	return Pilot ? Cast<APlayerController>(Pilot->GetController()) : nullptr;
}

void UHullCameraDirectorComponent::DeactivateAll()
{
	for (UHullCameraComponent* Camera : Cameras)
	{
		if (Camera)
		{
			Camera->Deactivate();
		}
	}
}

void UHullCameraDirectorComponent::PlayerCycleCamera()
{
	// Seferde dış görünümü sefer yönetir (D-pad yukarı); gövde kameraları araya girmez.
	if (AA9ExpeditionController::IsExternalMission(GetWorld())) { return; }
	if (!bPlayerControlLocked)
	{
		UA9CameraManager* M = GetWorld() ? GetWorld()->GetSubsystem<UA9CameraManager>() : nullptr;
		if (M && ActiveIndex == INDEX_NONE && M->HandleCycleRequest()) { return; }
		CycleCamera();
	}
}

void UHullCameraDirectorComponent::PlayerReturnToCockpit()
{
	if (!bPlayerControlLocked)
	{
		UA9CameraManager* M = GetWorld() ? GetWorld()->GetSubsystem<UA9CameraManager>() : nullptr;
		if (M && ActiveIndex == INDEX_NONE && M->HandleCockpitRequest()) { return; }
		ReturnToCockpit();
	}
}

void UHullCameraDirectorComponent::SetMaxCameras(int32 NewMax)
{
	MaxCameras = FMath::Max(NewMax, 0);
	if (ActiveIndex != INDEX_NONE && ActiveIndex >= GetNumCameras())
	{
		ReturnToCockpit();
	}
}

void UHullCameraDirectorComponent::CycleCamera()
{
	if (GetNumCameras() == 0)
	{
		return;
	}

	const int32 Next = (ActiveIndex == INDEX_NONE) ? 0 : ActiveIndex + 1;
	if (Next >= GetNumCameras())
	{
		ReturnToCockpit();
	}
	else
	{
		ShowCameraByIndex(Next);
	}
}

void UHullCameraDirectorComponent::ShowCameraByIndex(int32 Index)
{
	APlayerController* PC = GetPilotController();
	if (!PC || Index < 0 || Index >= GetNumCameras() || !Cameras[Index])
	{
		return;
	}

	DeactivateAll();
	Cameras[Index]->Activate();
	ActiveIndex = Index;

	// Blend süresi 0: sert kesme. Araç görüş hedefi olur ve etkin kamerasını kullanır.
	PC->SetViewTargetWithBlend(GetOwner(), 0.f);

	OnViewChanged.Broadcast(true, Cameras[Index]->CameraId);
}

bool UHullCameraDirectorComponent::ShowCameraById(FName CameraId)
{
	for (int32 Index = 0; Index < Cameras.Num(); ++Index)
	{
		if (Cameras[Index] && Cameras[Index]->CameraId == CameraId)
		{
			ShowCameraByIndex(Index);
			return true;
		}
	}
	return false;
}

void UHullCameraDirectorComponent::SetManagedExternal(bool bExternal, FName Id)
{
	if (bManagedExternal == bExternal) { return; }
	bManagedExternal = bExternal;
	OnViewChanged.Broadcast(bExternal, bExternal ? Id : NAME_None);
}

void UHullCameraDirectorComponent::ReturnToCockpit()
{
	if (UA9CameraManager* M = GetWorld() ? GetWorld()->GetSubsystem<UA9CameraManager>() : nullptr; M && M->GetMode() != EA9CameraMode::Cockpit)
	{
		M->SetMode(EA9CameraMode::Cockpit, true);
	}
	ReturnFromHull();
}

void UHullCameraDirectorComponent::ReturnFromHull()
{
	if (ActiveIndex == INDEX_NONE)
	{
		return;
	}

	ActiveIndex = INDEX_NONE;
	DeactivateAll();

	if (APlayerController* PC = GetPilotController())
	{
		PC->SetViewTargetWithBlend(Pilot, 0.f);
	}

	OnViewChanged.Broadcast(false, NAME_None);
}
