// CockpitDSKYKey.cpp

#include "Cockpit/CockpitDSKYKey.h"

#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Math/RotationMatrix.h"
#include "Materials/MaterialInterface.h"
#include "Spacecraft/SpacecraftActor.h"

ACockpitDSKYKey::ACockpitDSKYKey()
{
	SwitchType = ECockpitSwitchType::PushButton;
	bMomentary = true;
	NumPositions = 2;
	InitialPosition = 0;
	// Tuş üst yüzü +Z: basınca 0.35 cm aşağı iner.
	MotionAxis = FVector(0.0, 0.0, -1.0);
	RestValue = 0.f;
	ActuatedValue = 0.35f;
	AnimDuration = 0.05f;

	LegendText = CreateDefaultSubobject<UTextRenderComponent>(TEXT("LegendText"));
	LegendText->SetupAttachment(MovingMesh);
	LegendText->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	LegendText->SetCastShadow(false);
	LegendText->SetHorizontalAlignment(EHTA_Center);
	LegendText->SetVerticalAlignment(EVRTA_TextCenter);
	// Yazı tuşun üst yüzünde yatar, okuma yönü pilottan uzağa (+X yukarı).
	LegendText->SetRelativeLocation(FVector(0.0, 0.0, 0.47));
	LegendText->SetRelativeRotation(FRotationMatrix::MakeFromXZ(FVector::UpVector, FVector::ForwardVector).Rotator());
	LegendText->SetTextRenderColor(FColor(235, 235, 225));
}

void ACockpitDSKYKey::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	ApplyLegend();
}

void ACockpitDSKYKey::ApplyLegend()
{
	if (!LegendText)
	{
		return;
	}
	LegendText->SetText(FText::FromString(Legend.Replace(TEXT("\\n"), TEXT("\n"))));
	LegendText->SetWorldSize(LegendSize);
	if (LegendMaterial)
	{
		LegendText->SetTextMaterial(LegendMaterial);
	}
}

void ACockpitDSKYKey::BeginPlay()
{
	Super::BeginPlay();
	ApplyLegend();

	if (const ASpacecraftActor* Craft = ASpacecraftActor::FindOwningSpacecraft(this))
	{
		Computer = Craft->GetGuidanceComputer();
	}
	if (!Computer)
	{
		UE_LOG(LogTemp, Warning, TEXT("CockpitDSKYKey '%s': güdüm bilgisayarı bulunamadı (araca bağlı mı?)."), *GetName());
	}
	// Not: UGuidanceComputerComponent, kimliği "DSKY_" ile başlayan şalterleri zaten kendisi
	// dinler (DSKY_VERB, DSKY_7, DSKY_ENTR...). Burada ayrıca iletmek her basışı iki kez sayar;
	// bu yüzden yalnızca Binding'i açıkça "Computer" olan ve kimliği DSKY_ ile başlamayan tuşlar iletir.
	if (!GetSwitchId().ToString().StartsWith(TEXT("DSKY_")))
	{
		OnSwitchChanged.AddUniqueDynamic(this, &ACockpitDSKYKey::HandleSwitchChanged);
	}
}

void ACockpitDSKYKey::HandleSwitchChanged(ABaseCockpitSwitch* Switch, int32 NewPosition, float NormalizedValue)
{
	// Yalnızca basış anında; bırakış (konum 0) bilgisayara gitmez.
	if (NewPosition != 1 || Binding != EDSKYKeyBinding::Computer || !Computer)
	{
		return;
	}
	Computer->PressKey(Key, Digit);
}
