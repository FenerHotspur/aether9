// A9Mirror.cpp : bkz. A9Mirror.h. Malzeme: Tools/a9_ag_kur.py, M_AR_AynaCanli (Goruntu, Yuvarlak).
#include "Florida/A9Mirror.h"

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureRenderTarget2D.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Mirror, Log, All);
static TAutoConsoleVariable<int32> CVarMirror(TEXT("a9.Ayna"), 1, TEXT("0: araç aynaları göğü gösterir (kapalı). 1: canlı görüntü."));

namespace { double LastShot = 0.0; }

UA9Mirror::UA9Mirror() { PrimaryComponentTick.bCanEverTick = true; PrimaryComponentTick.TickGroup = TG_PostUpdateWork; }

UA9Mirror* UA9Mirror::Fix(AActor* Car, USceneComponent* On, const FVector& At, const FVector2D& Half, bool bCircle, UCameraComponent* Eyes, float Curve)
{
	UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Florida/Kamyonet/Malzeme/M_AR_AynaCanli"), nullptr, LOAD_NoWarn | LOAD_Quiet); UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	if (!M || !Plane) { UE_LOG(LogA9Mirror, Warning, TEXT("[A9] EKSIK: ayna malzemesi")); return nullptr; }
	UA9Mirror* C = NewObject<UA9Mirror>(Car); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(On); C->SetRelativeLocation(At); C->Size = Half; C->bRound = bCircle; C->Eye = Eyes; C->Bend = Curve; C->RegisterComponent();
	// Düzlem +Z'ye bakar: cam arkaya, sürücüye döner. Resmin yatayı aracın yanı, düşeyi yukarısıdır.
	UStaticMeshComponent* G = NewObject<UStaticMeshComponent>(Car); G->SetMobility(EComponentMobility::Movable); G->SetStaticMesh(Plane); G->SetupAttachment(C); G->SetCollisionEnabled(ECollisionEnabled::NoCollision); G->SetCastShadow(false);
	G->SetRelativeRotation(FRotationMatrix::MakeFromZX(FVector(-1, 0, 0), FVector(0, 1, 0)).Rotator()); G->SetRelativeScale3D(FVector(Half.X / 50.0, Half.Y / 50.0, 1.0)); G->SetMaterial(0, M); G->RegisterComponent(); G->SetVisibility(false); C->Glass = G;
	return C;
}

/** Resim ve kamera ilk bakışta kurulur: hiç binilmeyen aracın aynası bellek tutmaz. */
void UA9Mirror::Ready()
{
	bMade = true; const bool bTall = Size.Y > Size.X; const int32 Long = 320;
	Film = NewObject<UTextureRenderTarget2D>(this); Film->RenderTargetFormat = RTF_RGBA16f; Film->ClearColor = FLinearColor::Black; Film->bAutoGenerateMips = false;
	const double Ratio = Size.X / Size.Y; Film->InitAutoFormat(bTall ? FMath::Max(64, FMath::RoundToInt32(Long * Ratio)) : Long, bTall ? Long : FMath::Max(64, FMath::RoundToInt32(Long / Ratio)));
	Cam = NewObject<USceneCaptureComponent2D>(GetOwner()); Cam->SetupAttachment(this); Cam->bCaptureEveryFrame = false; Cam->bCaptureOnMovement = false; Cam->bAlwaysPersistRenderingState = false; Cam->TextureTarget = Film; Cam->CaptureSource = ESceneCaptureSource::SCS_SceneColorHDR; Cam->LODDistanceFactor = 2.5f; Cam->MaxViewDistanceOverride = 35000.f;
	FEngineShowFlags& F = Cam->ShowFlags; F.SetAmbientOcclusion(false); F.SetDynamicShadows(false); F.SetMotionBlur(false); F.SetBloom(false); F.SetScreenSpaceReflections(false); F.SetVolumetricFog(false); F.SetContactShadows(false); F.SetInstancedGrass(false); F.SetDecals(false); F.SetTemporalAA(false); F.SetAntiAliasing(false); F.SetEyeAdaptation(false); F.SetLocalExposure(false); F.SetDistanceFieldAO(false);
	Cam->HiddenComponents.Add(Glass); Cam->RegisterComponent();
	UMaterialInstanceDynamic* D = Glass->CreateDynamicMaterialInstance(0); D->SetTextureParameterValue(TEXT("Goruntu"), Film); D->SetScalarParameterValue(TEXT("Yuvarlak"), bRound ? 1.f : 0.f);
}

void UA9Mirror::TickComponent(float Dt, ELevelTick Type, FActorComponentTickFunction* Fn)
{
	Super::TickComponent(Dt, Type, Fn);
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const APlayerCameraManager* View = PC ? PC->PlayerCameraManager.Get() : nullptr;
	const bool bMine = CVarMirror.GetValueOnGameThread() > 0 && View && Eye && PC->GetPawn() == GetOwner() && PC->GetViewTarget() == GetOwner();
	if (!bMine) { if (Glass && Glass->IsVisible()) { Glass->SetVisibility(false); } return; }
	Wait += Dt;
	const FVector At = GetComponentLocation(), From = View->GetCameraLocation(), To = At - From; const double Far = FMath::Max(To.Size(), 20.0);
	if (FVector::DotProduct(To / Far, View->GetCameraRotation().Vector()) < FMath::Cos(FMath::DegreesToRadians(View->GetFOVAngle() * 0.5 + 6.0)) - 0.02) { return; }      // görüşün dışında: eski görüntüsünü tutar
	const double Now = FPlatformTime::Seconds(); if (bMade && (Wait < 0.055f || Now - LastShot < 0.024)) { return; }      // aynı karede iki ayna çizilmez
	if (!bMade) { Ready(); }
	LastShot = Now; Wait = 0.f; ++Shots;
	// Sürücü aynasını kendine göre ayarlamıştır: camın ortasında tam arka görünür. Kafa oynayınca görüntü de kayar.
	const FTransform T = GetComponentTransform(); const FVector Seat = T.InverseTransformPosition(Eye->GetComponentLocation()), Head = T.InverseTransformPosition(From); const double D = FMath::Max(FVector(Seat).Size(), 30.0);
	const double Out = FMath::Clamp((Seat.Y - Head.Y) / D, -0.4, 0.4), Up = FMath::Clamp((Seat.Z - Head.Z) / D, -0.3, 0.3), Side = GetRelativeLocation().Y; 
	const FVector Look(-1.0, (FMath::Abs(Side) > 20.0 ? FMath::Sign(Side) * 0.05 : 0.0) + Out, -0.035 + Up);
	Cam->SetRelativeLocation(FVector(-3.0, 0.0, 0.0)); Cam->SetRelativeRotation(Look.Rotation());
	Cam->FOVAngle = static_cast<float>(FMath::Clamp(FMath::RadiansToDegrees(2.0 * FMath::Atan(Size.X * Bend / D)), 6.0, 70.0));
	Cam->CaptureScene(); if (!Glass->IsVisible()) { Glass->SetVisibility(true); }
}
