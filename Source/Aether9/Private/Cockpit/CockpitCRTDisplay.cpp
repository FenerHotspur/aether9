// CockpitCRTDisplay.cpp

#include "Cockpit/CockpitCRTDisplay.h"

#include "Blueprint/UserWidget.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "RenderingThread.h"
#include "Slate/WidgetRenderer.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"

ACockpitCRTDisplay::ACockpitCRTDisplay()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;

	ScreenMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ScreenMesh"));
	ScreenMesh->SetMobility(EComponentMobility::Movable);
	ScreenMesh->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	ScreenMesh->SetCollisionResponseToAllChannels(ECR_Ignore);
	ScreenMesh->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block); // Arkasındaki şalterlere bakışı keser
	ScreenMesh->SetGenerateOverlapEvents(false);
	SetRootComponent(ScreenMesh);
}

void ACockpitCRTDisplay::BeginPlay()
{
	Super::BeginPlay();

	Spacecraft = ASpacecraftActor::FindOwningSpacecraft(this);

	// ---- Render Target ----
	const int32 Width = FMath::Clamp(Resolution.X, 64, 2048);
	const int32 Height = FMath::Clamp(Resolution.Y, 64, 2048);
	RenderTarget = UKismetRenderingLibrary::CreateRenderTarget2D(this, Width, Height, RTF_RGBA8, FLinearColor::Black);

	// ---- Materyal ----
	ScreenMaterial = ScreenMesh->CreateDynamicMaterialInstance(ScreenMaterialSlot);
	if (ScreenMaterial && RenderTarget)
	{
		ScreenMaterial->SetTextureParameterValue(TextureParameterName, RenderTarget);
	}

	// ---- Widget: oluşturulur ama viewport'a EKLENMEZ ----
	if (ScreenWidgetClass)
	{
		ScreenWidget = CreateWidget<UUserWidget>(GetWorld(), ScreenWidgetClass);
	}

	if (ScreenWidget)
	{
		WidgetRenderer = new FWidgetRenderer(/*bUseGammaCorrection*/ true);
		K2_OnScreenWidgetCreated(ScreenWidget, Spacecraft);
		DrawScreen(0.f); // İlk kare
		bDirty = false;

		// Ekranların yenilemesini karelere yay: altı tüp aynı karede çizilmesin.
		RedrawAccumulator = FMath::FRandRange(0.f, 1.f / FMath::Max(RefreshHz, 1.f));
	}
}

void ACockpitCRTDisplay::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (WidgetRenderer)
	{
		// FWidgetRenderer render kaynakları tutar; render iş parçacığında silinmelidir.
		BeginCleanup(WidgetRenderer);
		WidgetRenderer = nullptr;
	}

	Super::EndPlay(EndPlayReason);
}

void ACockpitCRTDisplay::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (!WidgetRenderer || !ScreenWidget || !RenderTarget)
	{
		return;
	}

	if (bRequiresPower && Spacecraft && !Spacecraft->GetSystemsComponent()->IsBusAPowered())
	{
		return; // Son görüntü dokuda kalır; CRT materyali onu BusAGlow ile söndürür.
	}

	// Gövde kamerasındayken kokpit ekranda değil: çizme.
	if (Spacecraft && !Spacecraft->IsCockpitViewActive())
	{
		return;
	}

	RedrawAccumulator += DeltaSeconds;
	const float EffectiveHz = FMath::Max(RefreshHz * Aether9CVars::GetCRTRefreshScale(), 1.f);
	const float Interval = 1.f / EffectiveHz;
	if (RedrawAccumulator < Interval)
	{
		return;
	}

	const float Elapsed = RedrawAccumulator;
	RedrawAccumulator = FMath::Fmod(RedrawAccumulator, Interval);

	if (bRedrawOnlyWhenDirty && !bDirty)
	{
		return; // İçerik değişmedi
	}

	bDirty = false;
	DrawScreen(Elapsed);
}

void ACockpitCRTDisplay::DrawScreen(float DeltaSeconds)
{
	const FVector2D DrawSize(RenderTarget->SizeX, RenderTarget->SizeY);
	WidgetRenderer->DrawWidget(RenderTarget, ScreenWidget->TakeWidget(), DrawSize, DeltaSeconds);
}
