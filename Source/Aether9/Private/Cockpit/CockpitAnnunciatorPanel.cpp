// CockpitAnnunciatorPanel.cpp

#include "Cockpit/CockpitAnnunciatorPanel.h"

#include "Components/PrimitiveComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftWarnings.h"

ACockpitAnnunciatorPanel::ACockpitAnnunciatorPanel()
{
	// Tick yalnızca yanıp sönen bir kutucuk yanıkken açıktır.
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;

	PanelMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PanelMesh"));
	PanelMesh->SetMobility(EComponentMobility::Movable);
	PanelMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	PanelMesh->SetGenerateOverlapEvents(false);
	SetRootComponent(PanelMesh);
}

void ACockpitAnnunciatorPanel::BeginPlay()
{
	Super::BeginPlay();

	TileMaterials.SetNum(Tiles.Num());
	TileLit.Init(false, Tiles.Num());

	if (!bUseCustomPrimitiveData)
	{
		const int32 NumSlots = PanelMesh->GetNumMaterials();
		for (int32 Index = 0; Index < Tiles.Num(); ++Index)
		{
			const int32 Slot = Tiles[Index].MaterialSlot;
			if (Slot >= 0 && Slot < NumSlots)
			{
				TileMaterials[Index] = PanelMesh->CreateDynamicMaterialInstance(Slot);
			}
		}
	}

	Spacecraft = ASpacecraftActor::FindOwningSpacecraft(this);
	if (Spacecraft)
	{
		UCautionWarningComponent* Warnings = Spacecraft->GetCautionWarningComponent();
		Warnings->OnAnnunciatorChanged.AddUniqueDynamic(this, &ACockpitAnnunciatorPanel::HandleAnnunciatorChanged);

		// Sahne bir uyarı yanıkken başlamış olabilir.
		for (int32 Index = 0; Index < Tiles.Num(); ++Index)
		{
			TileLit[Index] = (Tiles[Index].WarningId == Aether9Warnings::MasterAlarm)
				? Warnings->IsMasterAlarmActive()
				: Warnings->IsWarningActive(Tiles[Index].WarningId);
		}
	}

	for (int32 Index = 0; Index < Tiles.Num(); ++Index)
	{
		RefreshTile(Index);
	}
	UpdateTickState();
}

void ACockpitAnnunciatorPanel::HandleAnnunciatorChanged(FName WarningId, bool bLit)
{
	for (int32 Index = 0; Index < Tiles.Num(); ++Index)
	{
		if (Tiles[Index].WarningId == WarningId)
		{
			TileLit[Index] = bLit;
			RefreshTile(Index);
		}
	}
	UpdateTickState();
}

void ACockpitAnnunciatorPanel::SetLampTest(bool bEnabled)
{
	bLampTest = bEnabled;
	for (int32 Index = 0; Index < Tiles.Num(); ++Index)
	{
		RefreshTile(Index);
	}
}

void ACockpitAnnunciatorPanel::RefreshTile(int32 TileIndex)
{
	if (!Tiles.IsValidIndex(TileIndex))
	{
		return;
	}

	bool bOn = TileLit[TileIndex];
	if (bOn && Tiles[TileIndex].bFlash)
	{
		bOn = bFlashPhaseOn;
	}
	if (bLampTest)
	{
		bOn = true;
	}

	const float Value = bOn ? 1.f : 0.f;
	if (bUseCustomPrimitiveData)
	{
		PanelMesh->SetCustomPrimitiveDataFloat(Tiles[TileIndex].MaterialSlot, Value);
	}
	else if (TileMaterials.IsValidIndex(TileIndex) && TileMaterials[TileIndex])
	{
		TileMaterials[TileIndex]->SetScalarParameterValue(LitParameterName, Value);
	}

	// Etiket: yanık kutucukta yazı koyulaşır (opak maske), sönükte hafif okunur.
	if (AActor* Legend = Tiles[TileIndex].LegendActor.Get())
	{
		TInlineComponentArray<UPrimitiveComponent*> Primitives(Legend);
		for (UPrimitiveComponent* Primitive : Primitives)
		{
			Primitive->SetCustomPrimitiveDataFloat(0, Value);
		}
	}
}

void ACockpitAnnunciatorPanel::UpdateTickState()
{
	bool bAnyFlashing = false;
	for (int32 Index = 0; Index < Tiles.Num(); ++Index)
	{
		bAnyFlashing |= TileLit[Index] && Tiles[Index].bFlash;
	}

	if (bAnyFlashing && !IsActorTickEnabled())
	{
		FlashTime = 0.f;
		bFlashPhaseOn = true;
	}
	SetActorTickEnabled(bAnyFlashing);
}

void ACockpitAnnunciatorPanel::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	FlashTime += DeltaSeconds;
	const bool bNewPhase = FMath::Fmod(FlashTime, FlashPeriod) < FlashPeriod * 0.5f;
	if (bNewPhase == bFlashPhaseOn)
	{
		return;
	}

	bFlashPhaseOn = bNewPhase;
	for (int32 Index = 0; Index < Tiles.Num(); ++Index)
	{
		if (Tiles[Index].bFlash && TileLit[Index])
		{
			RefreshTile(Index);
		}
	}
}
