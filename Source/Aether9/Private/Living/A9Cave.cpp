// A9Cave.cpp

#include "Living/A9Cave.h"

#include "Player/AstronautPawn.h"
#include "Gamepad/A9PadGuide.h"
#include "Audio/A9AcousticsSubsystem.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Environment/A9Touch.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Cave, Log, All);

// ---------------------------------------------------------------- kurallar
FVector A9CaveRules::SunDown() { return FVector(0.40, 0.13, -1.0).GetSafeNormal(); }       // Tools/a9_mg_mesh.py SUN; Unreal'de y ters
FVector A9CaveRules::Mirror(const FVector& In, const FVector& N) { return (In - 2.0 * FVector::DotProduct(In, N) * N).GetSafeNormal(); }
double A9CaveRules::SpotRadius(double L) { return 30.0 + L * FMath::Tan(FMath::DegreesToRadians(FoilBlur + SunHalf)); }

double A9CaveRules::CellWatts(double L, double Off, double Face, double Sun)
{
	const double R = SpotRadius(L) * 0.01;
	return Off * 0.01 > R || Face <= 0.0 ? 0.0 : WattM2 * Sun * FoilM2 * FoilShine / (UE_DOUBLE_PI * R * R) * CellM2 * CellGood * Face;
}

bool A9CaveRules::SelfTest(FString& Out)
{
	// Yansıma: geliş ve gidiş açısı eşit. Leke uzaklaştıkça büyür, güç düşer; aynadan geçen güç gelenden fazla olamaz.
	const FVector In = SunDown(), To(1, 0, 0), N = (To - In).GetSafeNormal(), R = Mirror(In, N);
	const bool bLaw = FVector::Dist(R, To) < 1.0e-6 && FMath::IsNearlyEqual(-FVector::DotProduct(In, N), FVector::DotProduct(R, N), 1.0e-9);
	const double Near = CellWatts(500.0, 0.0, 1.0, 1.0), Far = CellWatts(3000.0, 0.0, 1.0, 1.0), Miss = CellWatts(3000.0, 200.0, 1.0, 1.0), Night = CellWatts(500.0, 0.0, 1.0, 0.0), Direct = WattM2 * CellM2 * CellGood;
	Out = FString::Printf(TEXT("30 m'de leke %.1f m, göze 5 m'de %.1f W, 30 m'de %.1f W, doğrudan güneşte %.1f W; lamba %.0f W"), SpotRadius(3000.0) * 0.02, Near, Far, Direct, LampW);
	return bLaw && Near > Far && Far > 0.8 && Near < Direct && Miss == 0.0 && Night == 0.0;
}

namespace
{
	constexpr double Eyes = 172.0, Width = 34.0;
	const TCHAR* Root0 = TEXT("/Game/Aether9/Cave/");
	/** Tünelin orta çizgisi (cm, Unreal). */
	double Mid(double X) { return -(260.0 * FMath::Sin(X / 1900.0 + 0.3) - 260.0 * FMath::Sin(0.3)); }
	UStaticMesh* CaveMesh(const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%sMeshes/%s.%s"), Root0, N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); }

	FAutoConsoleCommandWithWorldAndArgs CmdCave(TEXT("a9.Magara"), TEXT("Ay mağarası: ac | git <x> <y> <yaw> <pitch> | el <n> | birak | gunes <0-1> | koy <n> <x> <y> <z> <yaw> <pitch> | durum | cik"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (!World) { return; }
			AA9Cave* C = nullptr;
			for (TActorIterator<AA9Cave> It(World); It; ++It) { C = *It; }
			if (Args.Num() && Args[0] == TEXT("ac") && !C) { C = AA9Cave::Open(World); }
			UE_LOG(LogA9Cave, Display, TEXT("[A9] MAGARA %s"), C ? *C->Debug(Args) : TEXT("kapalı"));
		}));
}

AA9Cave::AA9Cave()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
}

AA9Cave* AA9Cave::Open(UWorld* World)
{
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	UStaticMesh* Shell = CaveMesh(TEXT("SM_MG_Magara"));
	if (!PC || !Shell) { UE_LOG(LogA9Cave, Warning, TEXT("[A9] MAGARA modeli yok")); return nullptr; }
	AA9Cave* G = World->SpawnActor<AA9Cave>(FVector(0.0, -60000.0, -900000.0), FRotator::ZeroRotator);
	if (!G) { return nullptr; }
	auto Put = [G](UStaticMesh* M, const FVector& Where) -> UStaticMeshComponent*
	{
		if (!M) { return nullptr; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(G);
		C->SetStaticMesh(M);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetLightingChannels(false, true, false);
		C->SetupAttachment(G->Root);
		C->SetRelativeLocation(Where);
		C->RegisterComponent();
		return C;
	};
	G->Rock = Put(Shell, FVector::ZeroVector);
	G->Rock->bCastShadowAsTwoSided = true;
	G->Rock->SetCollisionObjectType(ECC_WorldStatic);
	G->Rock->SetCollisionResponseToAllChannels(ECR_Block);
	G->Rock->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	G->Skin = G->Rock->CreateDynamicMaterialInstance(0);
	UStaticMesh* Rod = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	UMaterialInterface* Alu = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_Alu.M_EX_Alu"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMaterialInterface* Orange = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_Turuncu.M_EX_Turuncu"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	G->Leg = Put(Rod, FVector::ZeroVector);
	if (Alu) { G->Leg->SetMaterial(0, Alu); }
	G->Leg->SetVisibility(false);
	G->Rope = Put(Rod, FVector(330.0, 90.0, 1500.0));
	G->Rope->SetRelativeScale3D(FVector(0.022, 0.022, 19.0));
	if (Orange) { G->Rope->SetMaterial(0, Orange); }

	auto Spot = [G](double Outer, double Inner, double Reach, bool bShadow)
	{
		USpotLightComponent* L = NewObject<USpotLightComponent>(G);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(G->Root);
		L->IntensityUnits = ELightUnits::Candelas;
		L->SetIntensity(0.f);
		L->SetAttenuationRadius(static_cast<float>(Reach));
		L->SetOuterConeAngle(static_cast<float>(Outer));
		L->SetInnerConeAngle(static_cast<float>(Inner));
		L->SetCastShadows(bShadow);
		L->SetLightingChannels(false, true, false);
		L->VolumetricScatteringIntensity = 0.f;
		L->RegisterComponent();
		return L;
	};
	const FVector Down = A9CaveRules::SunDown();
	G->Beam = Spot(9.0, 8.6, 8000.0, true);
	G->Beam->SetRelativeLocationAndRotation(FVector(180.0, 60.0, 500.0) - Down * 4000.0, Down.Rotation());
	G->Glint = Spot(3.2, 0.6, 9000.0, true);
	G->Head = Spot(34.0, 9.0, 3500.0, true);
	G->Head->SetIntensity(1400.f);
	G->Head->SetLightColor(FLinearColor(1.f, 0.93f, 0.80f));
	G->Camp = NewObject<UPointLightComponent>(G);
	G->Camp->SetMobility(EComponentMobility::Movable);
	G->Camp->SetupAttachment(G->Root);
	G->Camp->IntensityUnits = ELightUnits::Lumens;
	G->Camp->SetIntensity(0.f);
	G->Camp->SetAttenuationRadius(1400.f);
	G->Camp->SetLightColor(FLinearColor(1.f, 0.72f, 0.42f));
	G->Camp->SetCastShadows(false);
	G->Camp->SetLightingChannels(false, true, false);
	G->Camp->RegisterComponent();

	G->Touch = NewObject<UA9Touch>(G);
	G->Touch->Gravity = 162.f;
	G->Touch->Range = 12000.0;
	G->Touch->Room = TEXT("Cave");
	G->Touch->SetupAttachment(G->Root);
	G->Touch->RegisterComponent();
	struct FLay { const TCHAR* N; double X, Y, Up, Turn; };
	const FLay Lay[] = { { TEXT("SM_MG_Folyo"), 1160.0, 130.0, 70.0, 200.0 }, { TEXT("SM_MG_Aku"), 1240.0, -60.0, 2.0, 180.0 }, { TEXT("SM_MG_Lamba"), 1290.0, -130.0, 2.0, 0.0 } };
	for (const FLay& L : Lay)
	{
		double Z = 0.0; FVector N;
		G->Floor(FVector(L.X, Mid(L.X) + L.Y, 260.0), Z, N);
		const int32 I = G->Touch->Put(*FString::Printf(TEXT("%sMeshes/%s.%s"), Root0, L.N, L.N), FVector(L.X, Mid(L.X) + L.Y, Z + L.Up), FRotator(0.0, L.Turn, 0.0));
		if (UStaticMeshComponent* C = G->Touch->Body(I)) { C->SetCustomPrimitiveDataFloat(18, 0.f); C->SetCastShadow(true); }      // pişmiş ışık yok: yalnız gerçek ışıklar
	}
	G->Touch->Recall();
	double Z = 0.0; FVector N;
	G->At = FVector(430.0, Mid(430.0) + 60.0, 0.0);
	if (G->Floor(FVector(G->At.X, G->At.Y, 700.0), Z, N)) { G->At.Z = Z; }

	G->Eye = World->SpawnActor<ACameraActor>();
	UCameraComponent* C = G->Eye->GetCameraComponent();
	C->bConstrainAspectRatio = false;
	C->SetFieldOfView(80.f);
	G->Before = PC->GetViewTarget();
	if (G->Before.IsValid()) { if (const UCameraComponent* Old = G->Before->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Old->PostProcessSettings; } }
	FPostProcessSettings& PP = C->PostProcessSettings;
	// Göz karanlığa alışır: aşağı inerken yavaş, ışığa dönerken hızlı.
	PP.bOverride_AutoExposureMethod = PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = PP.bOverride_AutoExposureSpeedUp = PP.bOverride_AutoExposureSpeedDown = true;
	PP.AutoExposureMethod = AEM_Histogram;
	PP.AutoExposureMinBrightness = 1.5f; PP.AutoExposureMaxBrightness = 11.f; PP.AutoExposureBias = -0.6f; PP.AutoExposureSpeedUp = 4.f; PP.AutoExposureSpeedDown = 1.2f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	G->Eye->Tags.AddUnique(AAstronautPawn::AwayTag);
	PC->SetViewTargetWithBlend(G->Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.6f, FLinearColor::Black); }
	G->Note = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
	if (G->Note) { G->Note->SetVisibility(ESlateVisibility::HitTestInvisible); G->Note->AddToViewport(10); G->Note->bPlate = true; }
	FA9CaveRecord& Q = A9LunarMemory::Get().Cave;
	++Q.Visits;
	G->Yaw = 6.f; G->Pitch = -8.f;
	G->bOpen = true;
	G->Light(0.f);
	UE_LOG(LogA9Cave, Display, TEXT("[A9] MAGARA açıldı: %d. iniş, akü %.1f Wh"), Q.Visits, Q.Wh);
	return G;
}

void AA9Cave::Leave()
{
	if (!bOpen) { return; }
	bOpen = false;
	if (Touch) { Touch->Remember(); }
	A9LunarMemory::Save();
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black); }
	}
	Destroy();
}

void AA9Cave::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Note) { Note->RemoveFromParent(); Note = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	Super::EndPlay(Reason);
}

bool AA9Cave::Floor(const FVector& Local, double& Z, FVector& N) const
{
	FHitResult H;
	const FVector P = GetActorLocation() + Local;
	if (!Rock || !Rock->LineTraceComponent(H, P, P - FVector(0, 0, 1400), FCollisionQueryParams(SCENE_QUERY_STAT(A9CaveFloor), true))) { return false; }
	Z = H.ImpactPoint.Z - GetActorLocation().Z;
	N = H.ImpactNormal;
	return true;
}

bool AA9Cave::Clear(const FVector& From, const FVector& To, const UStaticMeshComponent*) const
{
	FHitResult H;
	return !(Rock && Rock->LineTraceComponent(H, From, To, FCollisionQueryParams(SCENE_QUERY_STAT(A9CaveRay), true)));
}

void AA9Cave::Sound(const TCHAR* Name, float Volume, float InPitch) const
{
	if (USoundBase* W = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%s.%s"), Name, *FPaths::GetBaseFilename(Name)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, W, Volume, InPitch); }
}

void AA9Cave::Keys(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return true; } } return false; };
	auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.12f ? V : 0.f; };
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	Yaw = FRotator::NormalizeAxis(Yaw + MX * 1.4f + Axis(EKeys::Gamepad_RightX) * 85.f * Dt);
	Pitch = FMath::Clamp(Pitch + MY * 1.4f + Axis(EKeys::Gamepad_RightY) * 60.f * Dt, -80.f, 85.f);
	const float Ahead = FMath::Clamp((Held({ EKeys::W, EKeys::Up }) ? 1.f : 0.f) - (Held({ EKeys::S, EKeys::Down }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftY), -1.f, 1.f);
	const float Side = FMath::Clamp((Held({ EKeys::D, EKeys::Right }) ? 1.f : 0.f) - (Held({ EKeys::A, EKeys::Left }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftX), -1.f, 1.f);
	const FVector Want = FRotator(0.f, Yaw, 0.f).RotateVector(FVector(Ahead, Side, 0.f)).GetClampedToMaxSize(1.0) * 115.0;      // elbiseyle, karanlıkta
	Speed = FMath::Lerp(Speed, Want, 1.0 - FMath::Exp(-Dt * 3.0));
	const FVector Move = Speed * Dt;
	if (Move.Size2D() > 0.01)
	{
		// Yan duvar ve dik kaya durdurur; önce tam adım, olmazsa eksen eksen kayma.
		for (const FVector& M : { Move, FVector(Move.X, 0, 0), FVector(0, Move.Y, 0) })
		{
			if (M.Size2D() < 0.005) { continue; }
			const FVector Next = At + M;
			double Z = 0.0; FVector N;
			const FVector Base = GetActorLocation() + At + FVector(0, 0, 70);
			if (!Clear(Base, Base + M.GetSafeNormal2D() * Width, nullptr)) { continue; }
			if (!Floor(Next + FVector(0, 0, 95), Z, N) || Z - At.Z > 45.0 || N.Z < 0.42 || !Clear(GetActorLocation() + FVector(Next.X, Next.Y, Z + 30), GetActorLocation() + FVector(Next.X, Next.Y, Z + Eyes + 12), nullptr)) { continue; }
			Step += static_cast<float>(M.Size2D());
			At = FVector(Next.X, Next.Y, FMath::FInterpTo(At.Z, Z, Dt, 9.f));
			break;
		}
		if (Step > 70.f) { Step = 0.f; Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Adim_1"), 0.4f, FMath::FRandRange(0.88f, 1.02f)); }
	}
	if (Touch && Hit({ EKeys::LeftMouseButton, EKeys::Gamepad_RightTrigger })) { Touch->Grab(Eye); }
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, TEXT("Cave"), {
			{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Walk") },
			{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
			{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), TEXT("Use") },
			{ { EKeys::Gamepad_RightTrigger }, TEXT("LMB"), TEXT("Pick up") },
			{ { EKeys::Gamepad_DPad_Up }, TEXT("L"), bLamp ? TEXT("Lamp off") : TEXT("Lamp on"), !bLamp } }, 2);
	}
	if (Hit({ EKeys::L, EKeys::Gamepad_DPad_Up })) { bLamp = !bLamp; Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.4f, 1.f); }
	if (Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom }))
	{
		if (FVector::Dist2D(At, FVector(330.0, 90.0, 0.0)) < 330.0) { Leave(); return; }
		if (Eye && Touch && Touch->Aim(Eye) == 2) { bCampOn = !bCampOn; Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.4f, 0.8f); }
	}
}

void AA9Cave::Light(float Dt)
{
	const float Sky = TestSun >= 0.f ? TestSun : GA9SunNow;
	Sun = Dt > 0.f ? FMath::FInterpTo(Sun, Sky, Dt, 1.f) : Sky;
	const FVector Down = A9CaveRules::SunDown(), Here = GetActorLocation();
	Beam->SetIntensity(static_cast<float>(A9CaveRules::SunLux * Sun * 1600.0));
	Beam->SetVisibility(Sun > 0.01f);
	if (Skin) { Skin->SetScalarParameterValue(TEXT("Gunes"), static_cast<float>(A9CaveRules::SunLux) * Sun); }
	if (Eye)
	{
		const double Bob = FMath::Sin(Step / 70.0 * PI) * 1.8 * FMath::Min(1.0, Speed.Size2D() / 100.0);
		Eye->SetActorLocationAndRotation(Here + At + FVector(0, 0, Eyes + Bob), FRotator(Pitch, Yaw, 0.f));
		Head->SetWorldLocationAndRotation(Eye->GetActorLocation() + Eye->GetActorQuat().RotateVector(FVector(6, 12, 14)), Eye->GetActorRotation() + FRotator(-3.f, 0.f, 0.f));
	}
	Head->SetVisibility(bLamp);
	if (!Touch) { return; }
	FA9CaveRecord& Q = A9LunarMemory::Get().Cave;
	const UStaticMeshComponent* Foil = Touch->Body(0);
	const UStaticMeshComponent* Box = Touch->Body(1);
	UStaticMeshComponent* Lamp = Touch->Body(2);
	Watts = 0.f;
	const FTransform BoxT = Box ? Box->GetComponentTransform() : FTransform::Identity;
	const FVector CellAt = BoxT.TransformPosition(FVector(-3, 0, 42)), CellN = BoxT.TransformVectorNoScale(FRotator(38.0, 0.0, 0.0).Vector());
	// Göze doğrudan güneşte mi
	if (Box && Sun > 0.01f && Clear(CellAt + CellN * 6.0, CellAt - Down * 3000.0, nullptr) && CellAt.Z - Here.Z < 1500.0) { Watts += static_cast<float>(A9CaveRules::WattM2 * Sun * A9CaveRules::CellM2 * A9CaveRules::CellGood * FMath::Max(0.0, -FVector::DotProduct(CellN, Down))); }
	bGlint = false;
	if (Foil)
	{
		const FVector P = Foil->GetComponentLocation();
		FVector N = Foil->GetForwardVector();
		if (FVector::DotProduct(N, Down) > 0.0) { N = -N; }
		const double Face = -FVector::DotProduct(N, Down);
		if (Sun > 0.01f && Face > 0.05 && Clear(P + N * 5.0, P - Down * 3000.0, nullptr))
		{
			const FVector R = A9CaveRules::Mirror(Down, N);
			const double Half = FMath::DegreesToRadians(A9CaveRules::FoilBlur + A9CaveRules::SunHalf), Omega = UE_DOUBLE_TWO_PI * (1.0 - FMath::Cos(Half));
			Glint->SetWorldLocationAndRotation(P + R * 34.0, R.Rotation());
			Glint->SetIntensity(static_cast<float>(A9CaveRules::SunLux * Sun * A9CaveRules::FoilM2 * A9CaveRules::FoilShine * Face / Omega));
			bGlint = true;
			if (Box)
			{
				const FVector D = CellAt - P;
				const double L = FVector::DotProduct(D, R);
				if (L > 40.0 && Clear(P + R * 8.0, CellAt - D.GetSafeNormal() * 12.0, nullptr)) { Watts += static_cast<float>(A9CaveRules::CellWatts(L, (D - R * L).Size(), -FVector::DotProduct(CellN, R), Sun) * Face); }
			}
		}
		// Ayak: çerçeve bırakıldıysa zemine iner
		double Z = 0.0; FVector G;
		const bool bStands = !Foil->IsSimulatingPhysics() && Floor(P - Here, Z, G);
		Leg->SetVisibility(bStands);
		if (bStands) { const double H = FMath::Max(P.Z - Here.Z - Z - 20.0, 2.0); Leg->SetRelativeLocation(FVector(P.X - Here.X, P.Y - Here.Y, Z + H * 0.5)); Leg->SetRelativeScale3D(FVector(0.03, 0.03, H * 0.01)); }
	}
	Glint->SetVisibility(bGlint);
	const float H = Dt / 3600.f;
	Q.Wh = FMath::Min(static_cast<float>(A9CaveRules::FullWh), Q.Wh + Watts * H);
	Q.SunWh += Watts * H;
	const bool bNear = Lamp && Box && FVector::Dist(Lamp->GetComponentLocation(), Box->GetComponentLocation()) < 700.0;            // kablo 7 m
	const bool bLit = bCampOn && bNear && Q.Wh > 0.f;
	if (bLit) { Q.Wh = FMath::Max(0.f, Q.Wh - static_cast<float>(A9CaveRules::LampW) * H); }
	if (Lamp) { Camp->SetWorldLocation(Lamp->GetComponentLocation() + FVector(0, 0, 26)); Lamp->SetCustomPrimitiveDataFloat(19, bLit ? 2.f : 0.f); }
	Camp->SetIntensity(bLit ? 420.f * FMath::Clamp(Q.Wh / 1.5f, 0.25f, 1.f) : 0.f);
	if (Box) { Touch->Body(1)->SetCustomPrimitiveDataFloat(19, Watts > 0.3f ? 1.f : (Q.Wh < 2.f ? 3.f : 0.f)); }
}

void AA9Cave::Words()
{
	if (!Note) { return; }
	const FA9CaveRecord& Q = A9LunarMemory::Get().Cave;
	Note->Strip.Reset();
	const int32 I = Touch ? Touch->Aim(Eye) : -1;
	if (SaidFor > 0.f) { Note->Strip = { Said }; }
	else if (Touch && Touch->IsHolding() && Touch->Name(0).Len() && bGlint) { Note->Strip = { TEXT("The foil catches the Sun. Turn it with your eyes, then put it down") }; }
	else if (I == 1) { Note->Strip = { FString::Printf(TEXT("Battery %.1f of %.0f Wh"), Q.Wh, A9CaveRules::FullWh), Watts > 0.05f ? FString::Printf(TEXT("Charging %.1f W"), Watts) : FString(TEXT("No light on the cells")) }; }
	else if (I == 2) { Note->Strip = { TEXT("E: Camp lamp on or off"), TEXT("The cable reaches seven metres") }; }
	else if (FVector::Dist2D(At, FVector(330.0, 90.0, 0.0)) < 330.0) { Note->Strip = { TEXT("E: Climb the rope") }; }
	else if (Clock < 9.f) { Note->Strip = { FString::Printf(TEXT("%.0f C. It is always %.0f C here"), A9CaveRules::TempC, A9CaveRules::TempC) }; }
	Note->Redraw();
}

void AA9Cave::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bOpen || !Eye) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;
	SaidFor = FMath::Max(0.f, SaidFor - Dt);
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	const bool bMenu = Menu && Menu->IsMenuOpen();
	if (!bMenu) { Keys(Dt); }
	if (!bOpen) { return; }
	Light(Dt);
	if (Touch) { Touch->Work(Dt, Eye); }
	FA9CaveRecord& Q = A9LunarMemory::Get().Cave;
	if (!Q.bEnd && At.X > 5600.0) { Q.bEnd = true; Said = TEXT("No footprints. Nobody ever stood here"); SaidFor = 7.f; }
	// Elbise burada da yaşar: hava, su ve akü akar.
	for (TActorIterator<AA9SurfaceAstronaut> It(GetWorld()); It && !bMenu; ++It)
	{
		It->Away(Dt, Speed.Size2D() > 40.0 ? 0.9f : 0.6f, bLamp);
		if (It->GetOxygen() < 0.12f && Said != TEXT("Air for the way back only. Climb now")) { Said = TEXT("Air for the way back only. Climb now"); SaidFor = 8.f; }
		if (It->GetOxygen() < 0.04f) { Leave(); return; }
	}
	Words();
}

FString AA9Cave::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	auto F = [&Args](int32 i) { return Args.IsValidIndex(i) ? FCString::Atof(*Args[i]) : 0.f; };
	if (A == TEXT("git") && Args.Num() > 4)
	{
		double Z = 0.0; FVector N;
		At = FVector(F(1), Mid(F(1)) + F(2), 0.0);
		if (Floor(At + FVector(0, 0, F(1) < 900.f ? 700.0 : 260.0), Z, N)) { At.Z = Z; }
		Yaw = F(3); Pitch = F(4); Speed = FVector::ZeroVector;
		Light(0.f);
	}
	else if (A == TEXT("el") && Touch) { Light(0.f); Touch->Hand(FCString::Atoi(Args.IsValidIndex(1) ? *Args[1] : TEXT("0")), Eye); }
	else if (A == TEXT("birak") && Touch) { Touch->Grab(Eye); }
	else if (A == TEXT("gunes")) { TestSun = F(1); }
	else if (A == TEXT("lamba")) { bLamp = F(1) > 0.5f; }
	else if (A == TEXT("nisan") && Touch)
	{
		// Aynayı akünün gözesine nişanlar: bakış, güneş ile hedefin tam ortası.
		if (const UStaticMeshComponent* Box = Touch->Body(1); Box && Eye)
		{
			const FVector T = Box->GetComponentTransform().TransformPosition(FVector(-3, 0, 42)), Want = (T - (Eye->GetActorLocation() + Eye->GetActorForwardVector() * 62.0)).GetSafeNormal();
			const FRotator R = (Want - A9CaveRules::SunDown()).Rotation();
			Yaw = static_cast<float>(R.Yaw); Pitch = static_cast<float>(R.Pitch);
		}
	}
	else if (A == TEXT("cik")) { Leave(); return TEXT("çıkıldı"); }
	const FA9CaveRecord& Q = A9LunarMemory::Get().Cave;
	return FString::Printf(TEXT("yer %.0f %.0f %.0f | güneş %.2f ayna %d göze %.2f W akü %.3f Wh toplanan %.3f | iniş %d dip %d | %s"), At.X, At.Y - Mid(At.X), At.Z, Sun, bGlint, Watts, Q.Wh, Q.SunWh, Q.Visits, Q.bEnd, Touch ? *Touch->State() : TEXT("-"));
}
