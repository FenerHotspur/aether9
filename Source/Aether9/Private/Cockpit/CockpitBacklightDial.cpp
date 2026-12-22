// CockpitBacklightDial.cpp

#include "Cockpit/CockpitBacklightDial.h"

#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"

ACockpitBacklightDial::ACockpitBacklightDial()
{
	SwitchType = ECockpitSwitchType::RotaryDial;
	SwitchId = TEXT("InstrumentBacklight");
	DisplayName = FText::FromString(TEXT("INSTRUMENT BACKLIGHT"));
	NumPositions = 11;
	InitialPosition = 6;   // 0.6: ShipSystems varsayılanı, görüntü değişmez
	MotionAxis = FVector(-0.9063, 0.0, 0.4226);   // Panel 5 dış normali
	RestValue = -135.f;
	ActuatedValue = 135.f;
	AnimDuration = 0.12f;
	bRelayClick = false;

	FocusBox = CreateDefaultSubobject<UBoxComponent>(TEXT("FocusBox"));
	FocusBox->SetupAttachment(SwitchRoot);
	FocusBox->SetBoxExtent(FVector(1.6, 1.6, 1.6));
	FocusBox->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	FocusBox->SetCollisionResponseToAllChannels(ECR_Ignore);
	FocusBox->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	FocusBox->SetGenerateOverlapEvents(false);
}

ACockpitBacklightDial* ACockpitBacklightDial::Install(ASpacecraftActor* Craft)
{
	UWorld* World = Craft ? Craft->GetWorld() : nullptr;
	if (!World || TActorIterator<ACockpitBacklightDial>(World))
	{
		return nullptr;
	}
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
	{
		UStaticMeshComponent* Decor = It->GetStaticMeshComponent();
		if (!Decor || !Decor->GetStaticMesh() || Decor->GetStaticMesh()->GetName() != TEXT("SM_A9_KE_P5_Reosta_3"))
		{
			continue;
		}
		FActorSpawnParameters SP;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		SP.bDeferConstruction = true;
		const FTransform At(Decor->GetComponentQuat(), Decor->GetComponentLocation());
		ACockpitBacklightDial* Dial = World->SpawnActor<ACockpitBacklightDial>(ACockpitBacklightDial::StaticClass(), At, SP);
		if (!Dial)
		{
			return nullptr;
		}
		Dial->MovingMesh->SetStaticMesh(Decor->GetStaticMesh());
		for (int32 i = 0; i < Decor->GetNumMaterials(); ++i)
		{
			Dial->MovingMesh->SetMaterial(i, Decor->GetMaterial(i));
		}
		Dial->MovingMesh->SetRelativeScale3D(Decor->GetComponentScale());
		Dial->FinishSpawning(At);
		Dial->AttachToActor(Craft, FAttachmentTransformRules::KeepWorldTransform);
		It->SetActorHiddenInGame(true);
		Craft->GetSystemsComponent()->RegisterSwitch(Dial);
		UE_LOG(LogTemp, Display, TEXT("[A9] INSTRUMENT BACKLIGHT kadranı kuruldu (Panel 5, reosta 3)"));
		return Dial;
	}
	return nullptr;
}
