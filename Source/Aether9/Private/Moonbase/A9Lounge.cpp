// A9Lounge.cpp

#include "Moonbase/A9Lounge.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Moonbase/A9BaseSite.h"
#include "Radio/A9RadioSubsystem.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9MenuSubsystem.h"

AA9Lounge::AA9Lounge()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	Room = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Room"));
	RootComponent = Room;
	Room->SetMobility(EComponentMobility::Movable);
	for (int32 i = 0; i < 2; ++i)
	{
		UPointLightComponent* L = CreateDefaultSubobject<UPointLightComponent>(*FString::Printf(TEXT("Lamp%d"), i));
		L->SetupAttachment(Room);
		L->SetUseInverseSquaredFalloff(false);
		L->SetLightFalloffExponent(2.4f);
		L->SetCastShadows(false);
		L->SetIntensity(0.f);
		L->SetLightColor(i ? FLinearColor(1.f, 0.66f, 0.36f) : FLinearColor(1.f, 0.84f, 0.64f));   // masa lambası ve tavan
		L->SetAttenuationRadius(i ? 260.f : 430.f);
		L->SetRelativeLocation(i ? FVector(-215, -170, 160) : FVector(-95, 0, 290));
		Lamps.Add(L);
	}
}

bool AA9Lounge::Ready() const
{
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	return B.LoungeWork >= 1.f && A9Base::Running(B, EA9Building::Power) && A9Base::Running(B, EA9Building::Habitat);
}

void AA9Lounge::Begin(AA9BaseSite* InSite)
{
	Site = InSite;
	Room->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/Moonbase/Meshes/SM_MB_LOUNGE_Modul.SM_MB_LOUNGE_Modul"), nullptr, LOAD_NoWarn | LOAD_Quiet));
	if (!Room->GetStaticMesh()) { UE_LOG(LogTemp, Error, TEXT("[A9] EKSIK MODEL: SM_MB_LOUNGE_Modul")); }
	Room->SetLightingChannels(true, true, false);
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	if (B.LoungeAt.IsZero())
	{
		FVector At;
		if (!InSite->LoungePlace(At)) { At = B.Lander + FVector(2400, 1800, 0); }
		const UA9LivingMoonSubsystem* M = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
		const FVector E = M ? M->EarthDirection() : FVector::ForwardVector;
		B.LoungeAt = At;
		B.LoungeYaw = static_cast<float>(E.Rotation().Yaw);   // geniş pencere Dünya'ya bakar
	}
	SetActorLocationAndRotation(B.LoungeAt + FVector(0, 0, 46), FRotator(0, B.LoungeYaw, 0));
	for (int32 k = 0; k < Room->GetNumMaterials(); ++k) { Room->CreateDynamicMaterialInstance(k); }
	Pose();
	UE_LOG(LogTemp, Display, TEXT("[A9] Seyir odası: %s, yön %.0f, kurulum %.0f%%"), *B.LoungeAt.ToCompactString(), B.LoungeYaw, B.LoungeWork * 100.f);
}

void AA9Lounge::Pose()
{
	const float U = A9LunarMemory::Get().Base.LoungeWork;
	if (FMath::Abs(U - ShownWork) < 0.002f) { return; }
	ShownWork = U;
	// Katlanmış paket önce yayılır, sonra hava ile kalkar.
	const float Flat = FMath::SmoothStep(0.f, 0.45f, U), Tall = FMath::SmoothStep(0.35f, 1.f, U);
	Room->SetWorldScale3D(FVector(FMath::Lerp(0.35, 1.0, Flat), FMath::Lerp(0.35, 1.0, Flat), FMath::Lerp(0.12, 1.0, Tall)));
	Room->SetCollisionEnabled(U >= 1.f ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
}

void AA9Lounge::Work(float Hours)
{
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	if (B.LoungeWork < 1.f && B.bRobots && A9Base::Running(B, EA9Building::Power)) { B.LoungeWork = FMath::Min(1.f, B.LoungeWork + Hours / A9Base::LoungeHours); }
	Pose();
}

FString AA9Lounge::Prompt(const FVector& P) const
{
	const FVector L = GetActorTransform().InverseTransformPositionNoScale(P);
	if (FVector::Dist2D(L, FVector(-430, 0, 0)) > 260.0) { return FString(); }
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	if (B.LoungeWork < 1.f) { return A9Base::Running(B, EA9Building::Power) ? FString::Printf(TEXT("OBSERVATION LOUNGE   The robots are setting it up, %.0f%%"), B.LoungeWork * 100.f) : FString(TEXT("OBSERVATION LOUNGE   Needs power from POWER-03")); }
	return Ready() ? FString(TEXT("E: Go in and sit down")) : FString(TEXT("OBSERVATION LOUNGE   Needs air from HAB-01"));
}

bool AA9Lounge::Use(const FVector& P)
{
	if (bSeated) { Sit(false); return true; }
	if (!Prompt(P).StartsWith(TEXT("E:"))) { return false; }
	Sit(true);
	return true;
}

void AA9Lounge::OutsideView() { bOutside = !bOutside; if (!bSeated) { Sit(true); } }

void AA9Lounge::Sit(bool bDown)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || bDown == bSeated) { return; }
	bSeated = bDown;
	if (!bDown)
	{
		bOutside = false;
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.5f, FLinearColor::Black); }
		if (Note) { Note->RemoveFromParent(); Note = nullptr; }
		return;
	}
	if (!Eye)
	{
		Eye = GetWorld()->SpawnActor<ACameraActor>();
		if (!Eye) { bSeated = false; return; }
		Eye->GetCameraComponent()->bConstrainAspectRatio = false;
		if (const AActor* V = PC->GetViewTarget()) { if (const UCameraComponent* C = V->FindComponentByClass<UCameraComponent>()) { Eye->GetCameraComponent()->PostProcessSettings = C->PostProcessSettings; } }
		Eye->GetCameraComponent()->SetFieldOfView(84.f);
	}
	Yaw = 0.f; Pitch = 10.f;
	Before = PC->GetViewTarget();
	PC->SetViewTargetWithBlend(Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black); }
	Note = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
	if (Note) { Note->Strip = { TEXT("OBSERVATION LOUNGE"), TEXT("J: World radio      A / D: Other chair      E: Leave") }; Note->AddToViewport(9); }
	NoteLeft = 7.f;
	UE_LOG(LogTemp, Display, TEXT("[A9] Seyir odasına oturuldu"));
}

void AA9Lounge::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const bool bLit = Ready();
	const float Want[2] = { bLit ? 9000.f : 0.f, bLit ? 15000.f : 0.f };
	for (int32 i = 0; i < Lamps.Num(); ++i) { Lamps[i]->SetIntensity(FMath::FInterpTo(Lamps[i]->Intensity, Want[i], DeltaSeconds, 2.f)); Lamps[i]->SetVisibility(bLit); }
	for (int32 k = 0; k < Room->GetNumMaterials(); ++k) { if (UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(Room->GetMaterial(k))) { D->SetScalarParameterValue(TEXT("Guc"), bLit ? 0.7f : 0.f); } }
	if (!bSeated || !Eye) { return; }
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	const UA9RadioSubsystem* Radio = UA9RadioSubsystem::Get(this);
	const bool bBusy = !PC || (Menu && Menu->IsMenuOpen()) || (Radio && Radio->IsPanelOpen());
	NoteLeft -= DeltaSeconds;
	if (Note) { Note->SetVisibility(bBusy || bOutside ? ESlateVisibility::Hidden : ESlateVisibility::HitTestInvisible); Note->SetRenderOpacity(FMath::Clamp(NoteLeft, 0.f, 1.f)); }
	if (!bBusy)
	{
		float MX = 0.f, MY = 0.f;
		PC->GetInputMouseDelta(MX, MY);
		auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.16f ? V : 0.f; };
		Yaw = FMath::Clamp(Yaw + MX * 1.4f + Axis(EKeys::Gamepad_RightX) * 80.f * DeltaSeconds, -165.f, 165.f);
		Pitch = FMath::Clamp(Pitch + MY * 1.4f + Axis(EKeys::Gamepad_RightY) * 60.f * DeltaSeconds, -55.f, 80.f);
		if (FMath::Abs(MX) + FMath::Abs(MY) > 2.f && NoteLeft < 0.f && NoteLeft > -0.5f) { NoteLeft = 0.f; }
		if (PC->WasInputKeyJustPressed(EKeys::A) || PC->WasInputKeyJustPressed(EKeys::D) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Left)) { Chair = -Chair; }
		if (PC->WasInputKeyJustPressed(EKeys::E) || PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom)) { if (NoteLeft < 6.6f) { Sit(false); return; } }
	}
	const FTransform T = GetActorTransform();
	if (bOutside) { const FVector E = T.TransformPositionNoScale(FVector(900, 760, 260)); Eye->SetActorLocationAndRotation(E, (T.TransformPositionNoScale(FVector(0, 0, 130)) - E).Rotation()); return; }
	const float Breath = 0.35f * FMath::Sin(GetWorld()->GetTimeSeconds() * 1.4f);
	Eye->SetActorLocationAndRotation(T.TransformPositionNoScale(FVector(-6, Chair * 82.0, 150 + Breath)), FRotator(Pitch, T.Rotator().Yaw + Yaw, 0));
}

void AA9Lounge::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Reason == EEndPlayReason::Destroyed) { Sit(false); }
	if (Note) { Note->RemoveFromParent(); Note = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	Super::EndPlay(Reason);
}
