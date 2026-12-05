// CockpitFDAI.cpp

#include "Cockpit/CockpitFDAI.h"

#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"

ACockpitFDAI::ACockpitFDAI()
{
	PrimaryActorTick.bCanEverTick = true;
	// Fizik bittikten sonra: küre bu karenin araç yönelimine göre konumlanır, gecikme olmaz.
	PrimaryActorTick.TickGroup = TG_PostPhysics;

	FDAIRoot = CreateDefaultSubobject<USceneComponent>(TEXT("FDAIRoot"));
	FDAIRoot->SetMobility(EComponentMobility::Movable);
	SetRootComponent(FDAIRoot);

	HousingMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("HousingMesh"));
	HousingMesh->SetupAttachment(FDAIRoot);
	HousingMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	HousingMesh->SetGenerateOverlapEvents(false);

	BallMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BallMesh"));
	BallMesh->SetupAttachment(FDAIRoot);
	BallMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	BallMesh->SetGenerateOverlapEvents(false);
}

void ACockpitFDAI::BeginPlay()
{
	Super::BeginPlay();

	Spacecraft = ASpacecraftActor::FindOwningSpacecraft(this);
	ReferenceQuat = ReferenceRotation.Quaternion();
	if (bReferenceFollowsCraftYaw && Spacecraft)
	{
		// Önce yüz eğimi, sonra aracın başlangıç yaw'ı (FQuat çarpımı sağdan uygulanır).
		const FQuat YawQuat(FRotator(0.f, Spacecraft->GetActorRotation().Yaw, 0.f));
		ReferenceQuat = YawQuat * ReferenceQuat;
	}
}

void ACockpitFDAI::AlignToCurrentAttitude()
{
	if (BallMesh)
	{
		ReferenceQuat = BallMesh->GetComponentQuat();
	}
}

bool ACockpitFDAI::IsInstrumentPowered() const
{
	return !bRequiresPower || !Spacecraft || Spacecraft->GetSystemsComponent()->IsBusAPowered();
}

void ACockpitFDAI::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (!BallMesh)
	{
		return;
	}

	if (!IsInstrumentPowered())
	{
		return; // Jiroskoplar durdu: küre gövdeye göre donar.
	}

	// Küre uzayda sabit kalır; araç (ve çerçeve) onun çevresinde döner.
	BallMesh->SetWorldRotation(ReferenceQuat);
}
