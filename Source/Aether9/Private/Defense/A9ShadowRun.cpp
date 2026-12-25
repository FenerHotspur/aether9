// A9ShadowRun.cpp

#include "Defense/A9ShadowRun.h"

#include "Player/AstronautPawn.h"
#include "Gamepad/A9PadGuide.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LivingMoon.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Save/A9SaveSubsystem.h"
#include "Sound/SoundBase.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9MenuSubsystem.h"
#include "UObject/UObjectIterator.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Dark, Log, All);

namespace
{
	const FVector2D ProbeAt(828.0, 92.0), HomeMast(-46.0, 14.0);           // m
	constexpr double AxleX = 114.0, AxleY = 92.0, Tyre = 41.0, Top = 361.0, MastUp = 240.0, HomeUp = 420.0, SeatUp = 150.0;
	constexpr double ClockRate = 60.0;                                      // üs saati
	const TCHAR* Klik = TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik");

	UStaticMesh* DarkMesh(const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Cave/Meshes/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	UStaticMesh* CarMesh(const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Meshes/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); }

	FAutoConsoleCommandWithWorldAndArgs CmdDark(TEXT("a9.Golge"), TEXT("SHADOWLINE-14: ac | git <x> <y> <yön> | bak <yaw> <pitch> | sur <gaz> <dir> | direk | al <1|2> | far <0|1> | isit <0|1> | pil <0-1> | durum | cik"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (!World || !A9Save::IsTest()) { return; }
			AA9ShadowRun* R = nullptr;
			for (TActorIterator<AA9ShadowRun> It(World); It; ++It) { R = *It; }
			if (Args.Num() && Args[0] == TEXT("ac") && !R) { R = AA9ShadowRun::Open(World); }
			UE_LOG(LogA9Dark, Display, TEXT("[A9] GOLGE %s"), R ? *R->Debug(Args) : TEXT("kapalı"));
		}));
}

AA9ShadowRun::AA9ShadowRun()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
}

bool AA9ShadowRun::Ready() { return DarkMesh(TEXT("SM_SL_Arazi")) != nullptr; }

AA9ShadowRun* AA9ShadowRun::Open(UWorld* World)
{
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	UStaticMesh* Ground = DarkMesh(TEXT("SM_SL_Arazi"));
	if (!PC || !Ground) { UE_LOG(LogA9Dark, Warning, TEXT("[A9] GOLGE arazisi yok")); return nullptr; }
	AA9ShadowRun* G = World->SpawnActor<AA9ShadowRun>(FVector(0.0, -400000.0, -900000.0), FRotator::ZeroRotator);
	if (!G) { return nullptr; }
	auto Put = [G](UStaticMesh* M, bool bShadow) -> UStaticMeshComponent*
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(G);
		if (M) { C->SetStaticMesh(M); }
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetLightingChannels(false, true, false);
		C->SetCastShadow(bShadow);
		C->SetupAttachment(G->Root);
		C->RegisterComponent();
		return C;
	};
	G->Land = Put(Ground, true);
	G->Land->SetCollisionObjectType(ECC_WorldStatic);
	G->Land->SetCollisionResponseToAllChannels(ECR_Block);
	G->Land->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	G->Sky = Put(DarkMesh(TEXT("SM_SL_Gok")), false);
	G->Sky->SetRelativeScale3D(FVector(4000.0));
	G->Body = Put(CarMesh(TEXT("SM_EX_Arac_Govde")), true);
	for (int32 i = 0; i < 4; ++i) { G->Wheel.Add(Put(CarMesh(TEXT("SM_EX_Arac_Teker")), true)); }
	double Z = 0.0; FVector N;
	G->Probe = Put(DarkMesh(TEXT("SM_SL_Sonda")), true);
	if (G->Floor(ProbeAt.X * 100.0, ProbeAt.Y * 100.0, Z, &N)) { G->Probe->SetRelativeLocationAndRotation(FVector(ProbeAt.X * 100.0, ProbeAt.Y * 100.0, Z), FRotationMatrix::MakeFromZX(N, FVector(-0.8, 0.4, 0.0)).Rotator()); }

	// Kayalar: eski Ay düzlüğünün taşları. Yolu kapatmazlar, farda uzun gölge verirler.
	G->Rocks = NewObject<UInstancedStaticMeshComponent>(G);
	G->Rocks->SetMobility(EComponentMobility::Movable);
	G->Rocks->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/Moonbase/Meshes/SM_MB_Kaya_2.SM_MB_Kaya_2"), nullptr, LOAD_NoWarn | LOAD_Quiet));
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Cave/Materials/M_MG_Set.M_MG_Set"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { G->Rocks->SetMaterial(0, M); }
	G->Rocks->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	G->Rocks->SetLightingChannels(false, true, false);
	G->Rocks->SetupAttachment(G->Root);
	G->Rocks->RegisterComponent();
	const double Wide = G->Rocks->GetStaticMesh() ? FMath::Max(G->Rocks->GetStaticMesh()->GetBounds().BoxExtent.X * 2.0, 1.0) : 100.0;
	FRandomStream Rng(14);
	for (int32 i = 0; i < 520; ++i)
	{
		const double X = Rng.FRandRange(6000.f, 90000.f), Y = Rng.FRandRange(-24000.f, 24000.f), Size = 22.0 + 150.0 * FMath::Pow(Rng.FRand(), 5.f);
		if (FVector2D::Distance(FVector2D(X, Y) * 0.01, ProbeAt) < 7.0 || !G->Floor(X, Y, Z, &N)) { continue; }
		G->Rocks->AddInstance(FTransform(FRotator(Rng.FRandRange(-25.f, 25.f), Rng.FRandRange(0.f, 360.f), Rng.FRandRange(-25.f, 25.f)), FVector(X, Y, Z - Size * 0.12), FVector(Size / Wide)));
	}
	G->Tracks = UA9LivingMoonSubsystem::MakePrints(G, true);
	if (G->Tracks) { G->Tracks->SetLightingChannels(false, true, false); }

	// Direk 0 dudaktadır ve üssü görür; öbür üçü araçtadır.
	UMaterialInterface* Lit = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_TZ_Goktasi.M_TZ_Goktasi"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	for (int32 i = 0; i < 4; ++i)
	{
		UStaticMeshComponent* C = Put(DarkMesh(TEXT("SM_SL_Role")), true);
		C->SetVisibility(i == 0);
		if (i == 0 && G->Floor(HomeMast.X * 100.0, HomeMast.Y * 100.0, Z)) { C->SetRelativeLocation(FVector(HomeMast.X * 100.0, HomeMast.Y * 100.0, Z)); C->SetRelativeScale3D(FVector(1.75)); }
		G->Masts.Add(C);
		UStaticMeshComponent* L = Put(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")), false);
		L->SetVisibility(false);
		if (Lit) { UMaterialInstanceDynamic* M = L->CreateDynamicMaterialInstance(0, Lit); M->SetScalarParameterValue(TEXT("Cizgi"), 0.f); M->SetScalarParameterValue(TEXT("Guc"), 2.2f); }
		G->Blink.Add(L);
	}

	G->Lamp = NewObject<USpotLightComponent>(G);
	G->Lamp->SetMobility(EComponentMobility::Movable);
	G->Lamp->SetupAttachment(G->Body);
	G->Lamp->SetRelativeLocationAndRotation(FVector(178.0, 0.0, 84.0), FRotator(-5.0, 0.0, 0.0));
	G->Lamp->IntensityUnits = ELightUnits::Candelas;
	G->Lamp->SetIntensity(42000.f);
	G->Lamp->SetLightColor(FLinearColor(1.f, 0.94f, 0.84f));
	G->Lamp->SetInnerConeAngle(16.f);
	G->Lamp->SetOuterConeAngle(50.f);
	G->Lamp->SetAttenuationRadius(9000.f);
	G->Lamp->SetCastShadows(true);
	G->Lamp->SetLightingChannels(false, true, false);
	G->Lamp->VolumetricScatteringIntensity = 0.f;                          // hava yok: ışık huzmesi yandan görünmez
	G->Lamp->RegisterComponent();

	// Gösterge ışığı: zifiri karanlıkta kucağı aydınlatan tek şey.
	G->Dash = NewObject<UPointLightComponent>(G);
	G->Dash->SetMobility(EComponentMobility::Movable);
	G->Dash->SetupAttachment(G->Body);
	G->Dash->SetRelativeLocation(FVector(18.0, -40.0, 128.0));
	G->Dash->IntensityUnits = ELightUnits::Candelas;
	G->Dash->SetIntensity(1.2f);
	G->Dash->SetLightColor(FLinearColor(1.f, 0.62f, 0.30f));
	G->Dash->SetAttenuationRadius(260.f);
	G->Dash->SetCastShadows(false);
	G->Dash->SetLightingChannels(false, true, false);
	G->Dash->RegisterComponent();
	// Güneş: araziye önceden pişti; araç, direk ve sonda onu buradan alır (2. kanal). Gölgeye giren araçta söner.
	G->Rim = NewObject<UDirectionalLightComponent>(G);
	G->Rim->SetMobility(EComponentMobility::Movable);
	G->Rim->SetupAttachment(G->Root);
	G->Rim->SetRelativeRotation(FRotator(-1.5, 0.0, 0.0));
	G->Rim->SetIntensity(0.f);
	G->Rim->SetLightColor(FLinearColor(1.f, 0.97f, 0.92f));
	G->Rim->SetCastShadows(false);
	G->Rim->bAffectsWorld = true;
	G->Rim->SetLightingChannels(false, false, true);
	G->Body->SetLightingChannels(false, true, true);
	for (UStaticMeshComponent* T : G->Wheel) { T->SetLightingChannels(false, true, true); }
	// Haritanın gök ışığı buraya ulaşmaz: krater kendi karanlığındadır.
	for (TObjectIterator<USkyLightComponent> It; It; ++It) { if (It->GetWorld() == World && It->IsVisible()) { It->SetVisibility(false); G->Skies.Add(*It); } }
	for (TObjectIterator<UDirectionalLightComponent> It; It; ++It) { if (It->GetWorld() == World && It->IsVisible() && It->LightingChannels.bChannel1) { UE_LOG(LogA9Dark, Display, TEXT("[A9] GOLGE ışık söndü: %s %.0f"), *GetNameSafe(It->GetOwner()), It->Intensity); It->SetVisibility(false); G->Skies.Add(*It); } }

	G->Rim->RegisterComponent();
	G->Masts[0]->SetLightingChannels(false, true, true);

	if (USoundBase* W = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_EX_AracMotor.SW_EX_AracMotor"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { G->Motor = UGameplayStatics::SpawnSound2D(G, W, 0.001f, 1.f, 0.f, nullptr, true, false); }

	G->Heat.ChargeWh = 4700.0;                                              // üsten 40 km gelindi
	G->At = FVector(-3000.0, 0.0, 0.0);
	if (G->Floor(G->At.X, G->At.Y, Z, &N)) { G->At.Z = Z; G->Up = N; }

	G->Eye = World->SpawnActor<ACameraActor>();
	UCameraComponent* C = G->Eye->GetCameraComponent();
	C->bConstrainAspectRatio = false;
	C->SetFieldOfView(80.f);
	G->Before = PC->GetViewTarget();
	if (G->Before.IsValid()) { if (const UCameraComponent* Old = G->Before->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Old->PostProcessSettings; } }
	FPostProcessSettings& PP = C->PostProcessSettings;
	// Göz: güneşten gölgeye girince uzun süre hiçbir şey görmez; geri dönünce ışık bir an kör eder.
	PP.bOverride_AutoExposureMethod = PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = PP.bOverride_AutoExposureSpeedUp = PP.bOverride_AutoExposureSpeedDown = true;
	PP.AutoExposureMethod = AEM_Histogram;
	PP.AutoExposureMinBrightness = 3.2f; PP.AutoExposureMaxBrightness = 15.f;      // EV100 PP.AutoExposureBias = -0.7f; PP.AutoExposureSpeedUp = 3.f; PP.AutoExposureSpeedDown = 0.8f;
	// Göz ışığı arar: ölçüm karanlık göğe değil, aydınlık yere bakar.
	PP.bOverride_AutoExposureLowPercent = PP.bOverride_AutoExposureHighPercent = true; PP.AutoExposureLowPercent = 72.f; PP.AutoExposureHighPercent = 97.f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	G->Eye->Tags.AddUnique(AAstronautPawn::AwayTag);
	PC->SetViewTargetWithBlend(G->Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 2.2f, FLinearColor::Black); }
	G->Note = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
	if (G->Note) { G->Note->SetVisibility(ESlateVisibility::HitTestInvisible); G->Note->AddToViewport(10); G->Note->bPlate = true; }
	G->bOpen = true;
	G->Show(0.f);
	A9FlightLog::AddStat(TEXT("ShadowRuns"));
	UE_LOG(LogA9Dark, Display, TEXT("[A9] GOLGE açıldı: %d kaya, sonda %.0f m ötede"), G->Rocks->GetInstanceCount(), FVector2D::Distance(ProbeAt, FVector2D(-30.0, 0.0)));
	return G;
}

void AA9ShadowRun::Leave()
{
	if (!bOpen) { return; }
	bOpen = false;
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.6f, FLinearColor::Black); }
	}
	Destroy();
}

void AA9ShadowRun::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Motor) { Motor->Stop(); Motor->DestroyComponent(); Motor = nullptr; }
	if (Note) { Note->RemoveFromParent(); Note = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	for (const TWeakObjectPtr<ULightComponentBase>& S : Skies) { if (S.IsValid()) { S->SetVisibility(true); } }
	Skies.Reset();
	Super::EndPlay(Reason);
}

void AA9ShadowRun::Say(const TCHAR* Line, bool bUrgent) const { if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Line, bUrgent); } }

void AA9ShadowRun::Sound(const TCHAR* File, float Volume, float InPitch) const
{
	if (USoundBase* W = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%s.%s"), File, *FPaths::GetBaseFilename(File)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, W, Volume, InPitch); }
}

bool AA9ShadowRun::Floor(double X, double Y, double& Z, FVector* N) const
{
	FHitResult H;
	const FVector P = GetActorLocation() + FVector(X, Y, 40000.0);
	if (!Land || !Land->LineTraceComponent(H, P, P - FVector(0, 0, 80000.0), FCollisionQueryParams(SCENE_QUERY_STAT(A9DarkFloor), true))) { return false; }
	Z = H.ImpactPoint.Z - GetActorLocation().Z;
	if (N) { *N = H.ImpactNormal; }
	return true;
}

bool AA9ShadowRun::Clear(const FVector& A, const FVector& B) const
{
	FHitResult H;
	const FVector O = GetActorLocation();
	return !(Land && Land->LineTraceComponent(H, O + A, O + B, FCollisionQueryParams(SCENE_QUERY_STAT(A9DarkRay), true)));
}

FVector AA9ShadowRun::Mast(int32 I) const { return Masts[I]->GetRelativeLocation() + FVector(0, 0, I == 0 ? HomeUp : MastUp); }

void AA9ShadowRun::Signal()
{
	// Zincir: dudaktaki direkten başlayıp birbirini gören direkler. Araç, zincirdeki bir direği görüyorsa bağlantı vardır.
	TArray<int32> Chain = { 0 };
	for (int32 k = 0; k < Chain.Num(); ++k) { for (int32 i = 1; i < 4; ++i) { if (Masts[i]->IsVisible() && !Chain.Contains(i) && Clear(Mast(Chain[k]), Mast(i))) { Chain.Add(i); } } }
	const FVector Own = At + Up * 210.0;
	bLink = false;
	for (const int32 i : Chain) { bLink |= Clear(Own, Mast(i)); }
	const FVector ToSun(-FMath::Cos(FMath::DegreesToRadians(1.5)), 0.0, FMath::Sin(FMath::DegreesToRadians(1.5)));
	bSun = Clear(At + FVector(0, 0, 170.0), At + FVector(0, 0, 170.0) + ToSun * 60000.0);
}

void AA9ShadowRun::Keys(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return true; } } return false; };
	auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.10f ? V : 0.f; };
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	LookYaw = FMath::Clamp(LookYaw + MX * 1.4f + Axis(EKeys::Gamepad_RightX) * 95.f * Dt, -150.f, 150.f);
	LookPitch = FMath::Clamp(LookPitch + MY * 1.4f + Axis(EKeys::Gamepad_RightY) * 60.f * Dt, -60.f, 45.f);
	Gas = FMath::Clamp((Held({ EKeys::W, EKeys::Up }) ? 1.f : 0.f) - (Held({ EKeys::S, EKeys::Down }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis), -1.f, 1.f);
	Wheels = FMath::Clamp((Held({ EKeys::D, EKeys::Right }) ? 1.f : 0.f) - (Held({ EKeys::A, EKeys::Left }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftX), -1.f, 1.f);
	if (bTest) { Gas = TestGas; Wheels = TestWheels; }
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, TEXT("Shadow"), {
			{ { EKeys::Gamepad_RightTriggerAxis, EKeys::Gamepad_LeftTriggerAxis }, TEXT("W / S"), TEXT("Drive / brake") },
			{ { EKeys::Gamepad_LeftX }, TEXT("A / D"), TEXT("Steer") },
			{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
			{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), TEXT("Use") },
			{ { EKeys::Gamepad_FaceButton_Top }, TEXT("R"), TEXT("Drill a core") },
			{ { EKeys::Gamepad_DPad_Up }, TEXT("L"), TEXT("Lamps") },
			{ { EKeys::Gamepad_DPad_Down }, TEXT("H"), TEXT("Heater") } }, 2);
	}
	if (Hit({ EKeys::L, EKeys::Gamepad_DPad_Up })) { bLamp = !bLamp; Sound(Klik, 0.4f, 1.f); }
	if (Hit({ EKeys::H, EKeys::Gamepad_DPad_Down })) { bWarm = !bWarm; Sound(Klik, 0.4f, 0.8f); }
	const bool bUse = Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom }), bCore = Hit({ EKeys::R, EKeys::Gamepad_FaceButton_Top });
	if (bUse) { TArray<FString> A = { TEXT("direk") }; Debug(A); }
	if (bCore) { TArray<FString> A = { TEXT("al"), TEXT("2") }; Debug(A); }
}

void AA9ShadowRun::Drive(float Dt)
{
	const FVector Ahead = FVector::VectorPlaneProject(FRotator(0.0, Heading, 0.0).Vector(), Up).GetSafeNormal();
	const double Climb = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(Ahead.Z, -1.0, 1.0)));
	// İki yük birlikte ağırdır: tekerler son yokuşta daha çok kazar.
	const double Heavy = Load == 3 ? 1.30 : (Load ? 1.10 : 1.0);
	const double Go = Speed >= 0.0 ? Climb : -Climb, Dig = A9Shadow::Slip(FMath::Max(0.0, FMath::Abs(Gas) > 0.05f ? (Gas > 0.f ? Climb : -Climb) : 0.0) * Heavy);
	const bool bPower = Heat.ChargeWh > 0.0;
	const double Pull = bPower ? Gas * 105.0 * (1.0 - Dig) : 0.0;                                        // cm/s2
	const double Fall = -A9Shadow::G * 100.0 * FMath::Sin(FMath::DegreesToRadians(Climb));
	double A = Pull + Fall;
	// Sürtünme ve fren: gaz ters yöndeyse fren; gaz yokken tekerler kilitli kalır (motor freni), dik yamaçta yetmez.
	const bool bBrake = (FMath::Abs(Gas) < 0.05f) || (Gas * Speed < 0.0 && FMath::Abs(Speed) > 5.0);
	const double Grip = A9Shadow::G * 100.0 * (bBrake ? 0.55 : 0.045) * FMath::Cos(FMath::DegreesToRadians(Climb));
	if (FMath::Abs(Speed) < 1.0 && FMath::Abs(A) <= Grip) { Speed = 0.0; A = 0.0; } else { A -= FMath::Sign(FMath::Abs(Speed) > 1.0 ? Speed : A) * Grip; }
	const double WasSpeed = Speed;
	Speed = FMath::Clamp(Speed + A * Dt, -160.0, Go < -2.0 ? Top * 1.35 : Top);
	if (WasSpeed * Speed < 0.0) { Speed = 0.0; }
	Dug = FMath::FInterpTo(Dug, FMath::Abs(Gas) > 0.3f ? Dig : 0.0, Dt, 2.0);
	Steer = FMath::FInterpTo(Steer, static_cast<double>(Wheels), Dt, 3.0);
	const double Turn = FMath::RadiansToDegrees(Speed / 100.0 * Steer * 0.22);                            // en dar dönüş 4,5 m
	// Dönüşte devrilme: düşük yerçekiminde sınır düşüktür.
	if (FMath::Abs(Steer) > 0.05 && Speed > 80.0)
	{
		const double Radius = 1.0 / (0.22 * FMath::Abs(Steer)), Limit = A9Shadow::TipSpeed(Radius, 1.84, 0.85) * 100.0;
		Rolled = FMath::FInterpTo(Rolled, FMath::Clamp((Speed / Limit - 0.80) * 5.0, 0.0, 1.0) * FMath::Sign(Steer), Dt, 3.0);
		if (Speed > Limit) { Speed = FMath::Max(Limit * 0.9, Speed - 260.0 * Dt); if (SaidFor <= 0.f) { Tell(TEXT("You nearly rolled over. Slower in the turns"), 4.f); } }
	}
	else { Rolled = FMath::FInterpTo(Rolled, 0.0, Dt, 3.0); }
	Heading = FRotator::NormalizeAxis(Heading + Turn * Dt);
	const FVector Next = At + Ahead * Speed * Dt;
	double Z = 0.0; FVector N;
	if (FMath::Abs(Speed) > 0.5 && Next.X > -20000.0 && Next.X < 105000.0 && FMath::Abs(Next.Y) < 42000.0 && Floor(Next.X, Next.Y, Z, &N) && N.Z > 0.80) { Path += FVector::Dist(Next, At); At = FVector(Next.X, Next.Y, At.Z); } else if (FMath::Abs(Speed) > 0.5) { Speed *= 0.2; }
	// Dört tekerin altı: gövde düzlemi
	const FRotator Yaw(0.0, Heading, 0.0);
	double W[4] = { 0, 0, 0, 0 }, Sum = 0.0;
	const FVector2D Spot[4] = { { AxleX, -AxleY }, { AxleX, AxleY }, { -AxleX, -AxleY }, { -AxleX, AxleY } };
	for (int32 i = 0; i < 4; ++i) { const FVector P = At + Yaw.RotateVector(FVector(Spot[i].X, Spot[i].Y, 0.0)); if (!Floor(P.X, P.Y, W[i])) { W[i] = At.Z; } Sum += W[i]; }
	const double Mid = Sum * 0.25;
	At.Z = Dt > 0.f ? FMath::FInterpTo(At.Z, Mid, Dt, 9.0) : Mid;
	const FVector F = Yaw.RotateVector(FVector(2.0 * AxleX, 0.0, (W[0] + W[1] - W[2] - W[3]) * 0.5)).GetSafeNormal(), R = Yaw.RotateVector(FVector(0.0, 2.0 * AxleY, (W[1] + W[3] - W[0] - W[2]) * 0.5)).GetSafeNormal();
	Up = FVector::CrossProduct(F, R).GetSafeNormal();
	const FQuat Want = FRotationMatrix::MakeFromXZ(F, Up).ToQuat() * FRotator(0.0, 0.0, Rolled * 7.0).Quaternion();
	Tilt = Dt > 0.f ? FQuat::Slerp(Tilt, Want, FMath::Min(1.f, Dt * 6.f)) : Want;
	TrackLeft -= FMath::Abs(Speed) * Dt;
	if (TrackLeft <= 0.0 && FMath::Abs(Speed) > 2.0 && Tracks && Tracks->IsVisible() && Tracks->GetInstanceCount() < 6000)
	{
		TrackLeft = 34.0;
		for (int32 i = 2; i < 4; ++i) { const FVector P = At + Yaw.RotateVector(FVector(Spot[i].X, Spot[i].Y, 0.0)); Tracks->AddInstance(FTransform(FRotationMatrix::MakeFromZX(Up, Ahead).ToQuat(), FVector(P.X, P.Y, W[i] + 1.2), FVector(0.36, 0.24, 1.0))); }
	}
	// Isı ve pil: üs saatiyle
	const double Drive_ = FMath::Abs(Gas) > 0.05f && bPower ? 90.0 + 170.0 * FMath::Abs(Gas) * Heavy + 260.0 * Dig : 0.0;
	const double PitK = 40.0, GroundK = bSun ? 200.0 : (FVector2D::Distance(FVector2D(At) * 0.01, ProbeAt) < 55.0 ? PitK : 90.0);
	Heat.Step(Dt * ClockRate, Drive_, bWarm ? 90.0 : 0.0, bSun ? 1.0 : 0.0, GroundK);
	Dark = bSun ? 0.0 : Dark + Dt;
	Spun += Dug * 220.0 * Dt;                                                // boşa dönen teker
}

void AA9ShadowRun::Show(float Dt)
{
	const FVector O = GetActorLocation();
	Body->SetWorldLocationAndRotation(O + At, Tilt);
	static const FVector Hub[4] = { { AxleX, -AxleY, Tyre }, { AxleX, AxleY, Tyre }, { -AxleX, -AxleY, Tyre }, { -AxleX, AxleY, Tyre } };
	const double Spin = -FMath::Fmod((Path + Spun) / Tyre, 2.0 * PI);
	for (int32 i = 0; i < 4; ++i) { Wheel[i]->SetWorldLocationAndRotation(O + At + Tilt.RotateVector(Hub[i]), Tilt * FRotator(0.0, i < 2 ? Steer * 18.0 : -Steer * 18.0, 0.0).Quaternion() * FRotator(FMath::RadiansToDegrees(Spin), 0.0, 0.0).Quaternion()); }
	const bool bPower = Heat.ChargeWh > 0.0;
	Lamp->SetVisibility(bLamp && bPower);
	Dash->SetVisibility(bPower);
	SunNow = Dt > 0.f ? FMath::FInterpTo(SunNow, bSun ? 1.f : 0.f, Dt, 3.f) : (bSun ? 1.f : 0.f);
	Rim->SetIntensity(26000.f * SunNow);
	if (Eye)
	{
		const float Shake = static_cast<float>(FMath::Abs(Speed) / Top);
		const FVector Head(-34.0, -52.0, SeatUp + 8.0 + 1.6 * Shake * FMath::PerlinNoise1D(Clock * 5.f));
		Eye->SetActorLocationAndRotation(O + At + Tilt.RotateVector(Head), Tilt * FRotator(LookPitch, LookYaw, 0.0).Quaternion());
		Sky->SetWorldLocation(Eye->GetActorLocation());
		for (int32 i = 0; i < 4; ++i)
		{
			// Direğin lambası: saniyede bir yanar; uzaktan da birkaç piksel kalır.
			const FVector P = O + Mast(i) + FVector(0, 0, 4.0), To = P - Eye->GetActorLocation();
			const bool bOn = Masts[i]->IsVisible() && FMath::Frac(Clock * 0.9f + i * 0.27f) < 0.16f && Clear(P - O, Eye->GetActorLocation() - O);
			Blink[i]->SetVisibility(bOn);
			if (bOn) { Blink[i]->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZX(-To.GetSafeNormal(), FVector::UpVector).ToQuat(), P, FVector(FMath::Max(0.22, To.Size() * 0.00011)))); }
		}
	}
	if (Motor) { Motor->SetVolumeMultiplier(bPower ? FMath::Max(0.001f, 0.10f + 0.5f * FMath::Abs(Gas)) * (FMath::Abs(Gas) > 0.04f || FMath::Abs(Speed) > 8.0 ? 1.f : 0.01f) : 0.001f); Motor->SetPitchMultiplier(FMath::Clamp(0.7f + 0.5f * static_cast<float>(FMath::Abs(Speed) / Top) - 0.12f * static_cast<float>(Heat.Drag() - 1.0), 0.5f, 1.4f)); }
}

void AA9ShadowRun::Finish(bool bWalked)
{
	if (Closing >= 0.f) { return; }
	Closing = 0.f;
	if (bWalked) { Load &= 1; }                                             // yürüyen insan kaydı taşır, 60 kg buzu taşıyamaz
	if (Load & 1) { A9FlightLog::AddStat(TEXT("ShadowLog")); }
	if (Load & 2) { A9FlightLog::AddStat(TEXT("ShadowCore")); }
	if (bWalked) { A9FlightLog::AddStat(TEXT("ShadowWalks")); }
	if (Load & 1) { Say(TEXT("SL_Home")); }
	UE_LOG(LogA9Dark, Display, TEXT("[A9] GOLGE bitti: yük %d, yürüyerek %d, yol %.0f m, pil %.0f Wh, süre %.0f sn"), Load, bWalked, Path * 0.01, Heat.ChargeWh, Clock);
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 5.f, FLinearColor::Black, false, true); }
}

void AA9ShadowRun::Words()
{
	if (!Note) { return; }
	Note->Strip.Reset();
	const double ToProbe = FVector2D::Distance(FVector2D(At) * 0.01, ProbeAt);
	int32 Near = 0;
	for (int32 i = 1; i < 4; ++i) { if (Masts[i]->IsVisible() && FVector::Dist2D(Masts[i]->GetRelativeLocation(), At) < 420.0) { Near = i; } }
	if (Closing >= 0.f) { Note->Redraw(); return; }
	if (SaidFor > 0.f) { Note->Strip = { Said }; }
	else if (FMath::Abs(Speed) < 15.0)
	{
		if (ToProbe < 10.0 && !bKey) { Note->Strip = { TEXT("The clamps are locked. The key can only come by radio") }; }
		else if (ToProbe < 10.0 && Load != 3) { Note->Strip = { Load == 0 ? TEXT("E: Take the probe's log   R: Take the ice core") : (Load == 2 ? TEXT("E: Take the probe's log") : TEXT("R: Take the ice core")) }; }
		else if (At.X < -1500.0 && (Load || Clock > 40.f)) { Note->Strip = { Load ? TEXT("E: Drive home") : TEXT("Turn back") }; }
		else if (Near) { Note->Strip = { TEXT("E: Pick the mast up") }; }
		else if (Left > 0 && At.X > 1000.0) { Note->Strip = { FString::Printf(TEXT("E: Set up a mast   %d left"), Left) }; }
	}
	else if (Dug > 0.75) { Note->Strip = { TEXT("The wheels only dig") }; }
	else if (Heat.HubK < 215.0 && FMath::Fmod(Clock, 24.f) < 5.f) { Note->Strip = { TEXT("The grease is stiff. The motors pull harder") }; }
	// Göstergeye bakınca okunur: ortada, önde
	if (LookPitch < -24.f && FMath::Abs(LookYaw) < 45.f) { Note->Strip = { FString::Printf(TEXT("Battery %.0f %%   Wheels %.0f C"), Heat.ChargeWh / A9Shadow::FHeat::Full * 100.0, Heat.HubK - 273.15), bSun ? TEXT("Charging in the Sun") : (bWarm ? TEXT("Wheel heaters on") : TEXT("")) }; }
	Note->Redraw();
}

void AA9ShadowRun::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bOpen || !Eye) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	if (Menu && Menu->IsMenuOpen()) { return; }
	Clock += Dt;
	SaidFor = FMath::Max(0.f, SaidFor - Dt);
	if (Closing >= 0.f) { Closing += Dt; Speed *= 0.97; Show(Dt); Words(); if (Closing > 7.5f) { Leave(); } return; }
	Keys(Dt);
	if (!bOpen) { return; }
	Drive(Dt);
	// Oturan insan az harcar; elbisenin havası yine de sayılıdır.
	for (TActorIterator<AA9SurfaceAstronaut> It(GetWorld()); It; ++It)
	{
		It->Away(Dt, 0.45f, false);
		if (It->GetOxygen() < 0.14f && !bThin) { bThin = true; Tell(TEXT("Air for the way back only. Turn round"), 8.f); }
		if (It->GetOxygen() < 0.04f) { Finish(true); return; }
	}
	Check -= Dt;
	if (Check <= 0.f)
	{
		Check = 0.35f;
		const double WasDark = Dark;
		const bool bWasSun = bSun;
		Signal();
		if (bLink && !bWasLink && Clock > 20.f && !(bSun && WasDark > 150.0)) { Say(TEXT("SL_Link"), false); }
		// Dönüşte ilk güneş çizgisi: telsiz cümlenin ortasından girer.
		if (bSun && !bWasSun && WasDark > 90.0 && Load && !bSunSaid) { bSunSaid = true; Say(TEXT("SL_Sun")); }
		bWasLink = bLink;
	}
	if (Clock > 3.5f && Clock - Dt <= 3.5f) { Say(TEXT("SL_Start")); }
	// Bağlantı tonu: varsa düzenli, alçak bir tık; yoksa yalnız sessizlik. Uyarı yazısı yoktur.
	Beat -= Dt;
	if (Beat <= 0.f) { Beat = 2.4f; if (bLink) { Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Bip"), 0.10f, 0.62f); } }
	if (!bKey && bLink && FVector2D::Distance(FVector2D(At) * 0.01, ProbeAt) < 10.0 && FMath::Abs(Speed) < 15.0) { bKey = true; Say(TEXT("SL_Key")); Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.3f, 1.3f); }
	// Pil bitti: araç kalır, insan direkleri izleyip yürür.
	Flat = Heat.ChargeWh <= 0.0 && !bSun && FMath::Abs(Speed) < 5.0 ? Flat + Dt : 0.0;
	if (Flat > 6.0) { Say(TEXT("SL_Walk")); Finish(true); }
	Show(Dt);
	Words();
}

FString AA9ShadowRun::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	auto F = [&Args](int32 i) { return Args.IsValidIndex(i) ? FCString::Atof(*Args[i]) : 0.f; };
	const double ToProbe = FVector2D::Distance(FVector2D(At) * 0.01, ProbeAt);
	const bool bStill = FMath::Abs(Speed) < 15.0;
	if (A == TEXT("git")) { At.X = F(1) * 100.0; At.Y = F(2) * 100.0; Heading = F(3); Speed = 0.0; double Z = 0.0; if (Floor(At.X, At.Y, Z)) { At.Z = Z; } Drive(0.f); Signal(); Show(0.f); }
	else if (A == TEXT("bak")) { LookYaw = F(1); LookPitch = F(2); }
	else if (A == TEXT("sur")) { bTest = true; TestGas = F(1); TestWheels = F(2); }
	else if (A == TEXT("far")) { bLamp = F(1) > 0.5f; }
	else if (A == TEXT("isit")) { bWarm = F(1) > 0.5f; }
	else if (A == TEXT("pil")) { Heat.ChargeWh = F(1) * A9Shadow::FHeat::Full; }
	else if (A == TEXT("cik")) { Leave(); return TEXT("çıkıldı"); }
	else if (A == TEXT("al") && ToProbe < 10.0 && bStill && bKey)
	{
		const int32 What = FCString::Atoi(Args.IsValidIndex(1) ? *Args[1] : TEXT("1"));
		if (!(Load & What)) { Load |= What; Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Ornek"), 0.5f, What == 1 ? 0.9f : 1.1f); if (Load == 3) { Say(TEXT("SL_Heavy")); } }
	}
	else if (A == TEXT("direk"))
	{
		// E: duruma göre kaydı al, eve dön, direk dik ya da topla.
		int32 Near = 0;
		for (int32 i = 1; i < 4; ++i) { if (Masts[i]->IsVisible() && FVector::Dist2D(Masts[i]->GetRelativeLocation(), At) < 420.0) { Near = i; } }
		if (!bStill) { Tell(TEXT("Stop first"), 2.f); }
		else if (ToProbe < 10.0) { if (bKey && !(Load & 1)) { TArray<FString> B = { TEXT("al"), TEXT("1") }; return Debug(B); } }
		else if (At.X < -1500.0) { if (Load || Clock > 40.f) { Finish(false); } }
		else if (Near) { Masts[Near]->SetVisibility(false); ++Left; Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.35f, 1.2f); Signal(); }
		else if (Left > 0 && At.X > 1000.0)
		{
			const FVector P = At + FRotator(0.0, Heading, 0.0).RotateVector(FVector(-30.0, 230.0, 0.0));
			double Z = 0.0; FVector N;
			if (!Floor(P.X, P.Y, Z, &N) || N.Z < 0.90) { Tell(TEXT("Too steep for a mast"), 3.f); }
			else { for (int32 i = 1; i < 4; ++i) { if (!Masts[i]->IsVisible()) { Masts[i]->SetRelativeLocationAndRotation(FVector(P.X, P.Y, Z), FRotator(0.0, Heading + 180.0, 0.0)); Masts[i]->SetVisibility(true); --Left; Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.45f, 0.9f); Signal(); break; } } }
		}
	}
	return FString::Printf(TEXT("yer %.0f %.0f yükseklik %.0f m, yön %.0f, hız %.2f m/s, bağ %d, güneş %d, pil %.0f Wh, teker %.0f K, gövde %.0f K, kazma %.2f, direk %d, anahtar %d, yük %d, sonda %.0f m, saat %.0f"),
		At.X * 0.01, At.Y * 0.01, At.Z * 0.01, Heading, Speed * 0.01, bLink, bSun, Heat.ChargeWh, Heat.HubK, Heat.BodyK, Dug, Left, bKey, Load, ToProbe, Clock);
}
