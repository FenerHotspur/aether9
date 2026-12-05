// RenderBudgetDirectorComponent.cpp

#include "Rendering/RenderBudgetDirectorComponent.h"

#include "Camera/HullCameraDirectorComponent.h"
#include "Core/Aether9CVars.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "HAL/IConsoleManager.h"

URenderBudgetDirectorComponent::URenderBudgetDirectorComponent()
{
	PrimaryComponentTick.bCanEverTick = false;

	// Hacimsel sis yalnızca kabinin içindedir; dış kamerada tamamen boşa harcanır.
	FRenderCVarOverride Fog;
	Fog.Name = TEXT("r.VolumetricFog");
	Fog.ExternalViewValue = TEXT("0");
	ExternalViewCVars.Add(Fog);
}

void URenderBudgetDirectorComponent::BeginPlay()
{
	Super::BeginPlay();

	AActor* Owner = GetOwner();
	if (!Owner)
	{
		return;
	}

	// Platform izni Device Profile'dan gelir (a9.ConvolutionBloom).
	bConvolutionAllowed = Aether9CVars::AllowConvolutionBloom();
	ConfigureHullCameras();

	if (UHullCameraDirectorComponent* Director = Owner->FindComponentByClass<UHullCameraDirectorComponent>())
	{
		Director->OnViewChanged.AddUniqueDynamic(this, &URenderBudgetDirectorComponent::HandleViewChanged);
	}

	if (UGameInstance* GameInstance = Owner->GetGameInstance())
	{
		if (UMissionDirectorSubsystem* Mission = GameInstance->GetSubsystem<UMissionDirectorSubsystem>())
		{
			Mission->OnTimeJumpStageChanged.AddUniqueDynamic(this, &URenderBudgetDirectorComponent::HandleTimeJumpStage);
		}
	}
}

void URenderBudgetDirectorComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// Araç yok olurken (zaman sıçraması, seviye boşaltma) değişkenleri geri bırak.
	RestoreCVars();

	if (AActor* Owner = GetOwner())
	{
		if (UGameInstance* GameInstance = Owner->GetGameInstance())
		{
			if (UMissionDirectorSubsystem* Mission = GameInstance->GetSubsystem<UMissionDirectorSubsystem>())
			{
				Mission->OnTimeJumpStageChanged.RemoveDynamic(this, &URenderBudgetDirectorComponent::HandleTimeJumpStage);
			}
		}
	}

	Super::EndPlay(EndPlayReason);
}

void URenderBudgetDirectorComponent::ConfigureHullCameras()
{
	TArray<UHullCameraComponent*> Cameras;
	GetOwner()->GetComponents<UHullCameraComponent>(Cameras);

	for (UHullCameraComponent* Camera : Cameras)
	{
		if (!Camera)
		{
			continue;
		}

		// Bloom yöntemi kameranın kendi post-process ayarıdır: kesme anında kendiliğinden değişir.
		FPostProcessSettings& Settings = Camera->PostProcessSettings;
		Settings.bOverride_BloomMethod = true;
		Settings.BloomMethod = bConvolutionAllowed ? BM_FFT : BM_SOG;

		if (bConvolutionAllowed && ConvolutionKernel)
		{
			Settings.bOverride_BloomConvolutionTexture = true;
			Settings.BloomConvolutionTexture = ConvolutionKernel;
		}
	}
}

void URenderBudgetDirectorComponent::HandleViewChanged(bool bNewExternalView, FName CameraId)
{
	if (bNewExternalView != bExternalView)
	{
		bExternalView = bNewExternalView;

		if (bExternalView)
		{
			ApplyExternalCVars();
		}
		else
		{
			RestoreCVars();
		}
	}

	OnRenderProfileChanged.Broadcast(bExternalView, IsConvolutionBloomActive());
}

void URenderBudgetDirectorComponent::ApplyExternalCVars()
{
	for (const FRenderCVarOverride& Override : ExternalViewCVars)
	{
		IConsoleVariable* Variable = IConsoleManager::Get().FindConsoleVariable(*Override.Name);
		if (!Variable)
		{
			UE_LOG(LogTemp, Warning, TEXT("RenderBudget: '%s' konsol değişkeni bulunamadı."), *Override.Name);
			continue;
		}

		if (!SavedCVarValues.Contains(Override.Name))
		{
			SavedCVarValues.Add(Override.Name, Variable->GetString());
		}
		Variable->Set(*Override.ExternalViewValue, ECVF_SetByCode);
	}
}

void URenderBudgetDirectorComponent::RestoreCVars()
{
	for (const TPair<FString, FString>& Saved : SavedCVarValues)
	{
		if (IConsoleVariable* Variable = IConsoleManager::Get().FindConsoleVariable(*Saved.Key))
		{
			Variable->Set(*Saved.Value, ECVF_SetByCode);
		}
	}
	SavedCVarValues.Reset();
}

void URenderBudgetDirectorComponent::HandleTimeJumpStage(ETimeJumpStage Stage)
{
	// Ekran siyahken çöp topla: eski dönemin nesneleri temizlenir, açılışta takılma olmaz.
	if (Stage == ETimeJumpStage::HoldingBlack && bCollectGarbageDuringBlackHold && GEngine)
	{
		GEngine->ForceGarbageCollection(/*bFullPurge*/ true);
	}
}
