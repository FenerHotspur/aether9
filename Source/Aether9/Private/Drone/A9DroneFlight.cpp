// A9DroneFlight.cpp

#include "Drone/A9DroneFlight.h"

#include "Player/AstronautPawn.h"
#include "Gamepad/A9PadGuide.h"
#include "Cinematics/A9CinematicDirector.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Audio/A9PlanetAir.h"
#include "Components/AudioComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Drone/A9MarsGround.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "Gamepad/A9Gamepad.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Save/A9SaveStore.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundWave.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9Tablet.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Drone, Log, All);

namespace
{
	constexpr double WideFov = 62.0;
	FAutoConsoleCommandWithWorldAndArgs CmdDrone(TEXT("a9.Drone"), TEXT("Keşif aracı: ay | mars | durum | kapat"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (!World) { return; }
			AA9DroneFlight* D = nullptr;
			for (TActorIterator<AA9DroneFlight> It(World); It; ++It) { if (It->IsOpen()) { D = *It; } }
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			if (!D && (A == TEXT("ay") || A == TEXT("mars")))
			{
				FVector At = FVector::ZeroVector;
				for (TActorIterator<AA9SurfaceAstronaut> It(World); It; ++It) { At = It->GetActorLocation() + It->GetActorForwardVector() * 700.0; }
				if (Args.Contains(TEXT("mav")) && A9Save::IsTest()) { A9LunarMemory::Get().Base.Auto.Mars.Ascent.State = 3; }      // yalnız deneme kaydında
				D = AA9DroneFlight::Open(World, A == TEXT("mars") ? 1 : 0, At);
			}
			UE_LOG(LogA9Drone, Display, TEXT("[A9] DRONE %s"), D ? *D->Debug(Args) : TEXT("kapali"));
		}));
}

AA9DroneFlight::AA9DroneFlight()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
}

AA9DroneFlight* AA9DroneFlight::Open(UWorld* World, int32 Which, const FVector& HomeCm)
{
	if (!World || !World->GetFirstPlayerController() || Which < 0 || Which >= A9Drone::Count || !A9Drone::Fleet()[Which].bReady) { return nullptr; }
	AA9DroneFlight* D = World->SpawnActor<AA9DroneFlight>();
	if (D && !D->Setup(Which, HomeCm)) { D->Destroy(); return nullptr; }
	return D;
}

bool AA9DroneFlight::Setup(int32 Which, const FVector& HomeCm)
{
	Kind = Which;
	const A9Drone::FSpec& A = Spec();
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (UA9CinematicDirector* Film = GetWorld()->GetSubsystem<UA9CinematicDirector>()) { Film->Stop(TEXT("başka kamera açıldı")); }      // süren sekans görüşü geri almasın
	Before = PC->GetViewTarget();
	if (A.bMars)
	{
		Mars = GetWorld()->SpawnActor<AA9MarsGround>();
		if (!Mars || !Mars->Begin()) { if (Mars) { Mars->Destroy(); } return false; }
		Origin = Mars->OnGround(0.0, 0.0);
		SunL = Mars->ToSun();
		Sky = A9Drone::Mars(SunL.Z, FVector(2.2, 1.1, 0.0));
		EarthS = A9Drone::EarthDelay(true, 1.52);      // ortalama uzaklık; gerçek tarih bağlanınca takvimden gelecek
	}
	else
	{
		Origin = HomeCm;
		double Best = 0.0;
		for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It) { const ULightComponent* L = It->GetLightComponent(); if (L && L->IsVisible() && L->Intensity > Best) { Best = L->Intensity; SunL = -L->GetForwardVector(); } }
		Origin.Z = ToCm(FVector(0, 0, GroundAt(FVector(0, 0, 5.0)))).Z;
		EarthS = A9Drone::EarthDelay(false, 0.0);
		for (TActorIterator<AA9SurfaceAstronaut> It(GetWorld()); It; ++It) { Suit = *It; It->SetActorHiddenInGame(true); }
	}
	S = A9Drone::Fresh(A, FVector::ZeroVector);
	S.Harm = A9LunarMemory::Get().Base.Drone.Harm[Kind];

	const FString Name = A.bMars ? TEXT("Mars") : TEXT("Ay");
	auto Part = [&](const FString& N, const FVector& At) -> UStaticMeshComponent*
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Mars/Meshes/SM_DR_%s.SM_DR_%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Drone, Warning, TEXT("[A9] DRONE model yok: %s"), *N); return nullptr; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetStaticMesh(M);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetupAttachment(Root);
		C->SetRelativeLocation(At);
		C->RegisterComponent();
		if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(0)) { D->SetScalarParameterValue(TEXT("Mars"), A.bMars ? 1.f : 0.f); if (Mars) { Mars->Light(D); } Skins.Add(D); }
		return C;
	};
	// Yerler Tools/a9_drone_mesh.py ile aynıdır, cm.
	KnobP = A.bMars ? FVector(31, 0, 30) : FVector(16, 0, 15);
	Body = Part(Name, FVector::ZeroVector);
	Eyeball = Part(Name + TEXT("_Kamera"), KnobP);
	if (!Body || !Eyeball) { if (Mars) { Mars->Destroy(); Mars = nullptr; } return false; }
	if (A.bMars) { Rotor[0] = Part(TEXT("Mars_Ust"), FVector(0, 0, 91)); Rotor[1] = Part(TEXT("Mars_Alt"), FVector(0, 0, 74)); }

	auto Goal = [&](const TCHAR* N, double X, double Y, A9Drone::ECam C, double R) { FVector P(X, Y, 40.0); P.Z = GroundAt(P) + 0.5; Aims.Add({ N, P, C, R }); };
	if (A.bMars)
	{
		Goal(TEXT("Layered outcrop"), 96.0, 54.0, A9Drone::ECam::Minerals, 60.0);
		Goal(TEXT("Old crater, far wall"), 158.0, -112.0, A9Drone::ECam::Optical, 90.0);
		Goal(TEXT("Shadowed slope"), -205.0, -138.0, A9Drone::ECam::Thermal, 80.0);
		Goal(TEXT("Lander on the pad"), -128.0, 74.0, A9Drone::ECam::Optical, 60.0);
	}
	else
	{
		Goal(TEXT("Flat ground for a landing"), 130.0, 60.0, A9Drone::ECam::Optical, 70.0);
		Goal(TEXT("Crater shadow"), -90.0, 190.0, A9Drone::ECam::Night, 90.0);
		Goal(TEXT("Rocks that keep the heat"), 60.0, -240.0, A9Drone::ECam::Thermal, 90.0);
	}

	Eye = GetWorld()->SpawnActor<ACameraActor>();
	Eye->Tags.Add(TEXT("A9Goz"));
	UCameraComponent* C = Eye->GetCameraComponent();
	C->bConstrainAspectRatio = false;
	if (Before.IsValid()) { if (const UCameraComponent* Old = Before->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Old->PostProcessSettings; } }
	FPostProcessSettings& PP = C->PostProcessSettings;
	PP.WeightedBlendables.Array.Reset();
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	if (A.bMars)
	{
		PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = true;
		PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = 13.4f;
		PP.AutoExposureBias = 0.f;
	}
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Mars/Materials/M_DR_Kamera.M_DR_Kamera"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		Lens = UMaterialInstanceDynamic::Create(M, this);
		Lens->SetVectorParameterValue(TEXT("Gun"), FLinearColor(SunL.X, SunL.Y, SunL.Z, 0.f));
		Lens->SetScalarParameterValue(TEXT("Yut"), A.bMars ? 442.f : 1211.f);
		Lens->SetScalarParameterValue(TEXT("Taban"), A.bMars ? 175.f : 120.f);
		Lens->SetScalarParameterValue(TEXT("Alt"), A.bMars ? 165.f : 110.f);
		Lens->SetScalarParameterValue(TEXT("Ust"), A.bMars ? 300.f : 395.f);
		C->AddOrUpdateBlendable(Lens, 1.f);
	}
	Eye->Tags.AddUnique(AAstronautPawn::AwayTag);
	Eye->Tags.AddUnique(TEXT("A9ViewTusu"));      // burada View ve Tab sahnenindir, tablet açmaz
	PC->SetViewTargetWithBlend(Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.0f, FLinearColor::Black); }
	Hud = CreateWidget<UA9DroneHud>(PC, UA9DroneHud::StaticClass());
	if (Hud) { Hud->Of = this; Hud->SetVisibility(ESlateVisibility::HitTestInvisible); Hud->AddToViewport(12); }
	Motor = NewObject<UAudioComponent>(this);
	if (USoundWave* W = LoadObject<USoundWave>(nullptr, A.bMars ? TEXT("/Game/Aether9/Mars/Audio/SW_DR_Pervane.SW_DR_Pervane") : TEXT("/Game/Aether9/Mars/Audio/SW_DR_Itici.SW_DR_Itici"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { W->bLooping = true; Motor->SetSound(W); }
	Motor->SetupAttachment(Root);
	Motor->bAutoActivate = false;
	Motor->bAllowSpatialization = false;
	if (A.bMars) { Motor->SetLowPassFilterEnabled(true); Motor->SetLowPassFilterFrequency(A9PlanetAir::Ceiling(A9PlanetAir::EWorld::Mars, 1.0)); }      // mikrofon pervanenin 1 m altında
	Motor->RegisterComponent();
	bOpen = true;
	++A9LunarMemory::Get().Base.Drone.Flights;
	Tell(TEXT("G: Take off"), 12.f);
	Pose(0.f);
	UE_LOG(LogA9Drone, Display, TEXT("[A9] DRONE açıldı: %s, %d hedef"), A.Id, Aims.Num());
	return true;
}

void AA9DroneFlight::Close()
{
	if (!bOpen) { return; }
	bOpen = false;
	FA9DroneRecord& R = A9LunarMemory::Get().Base.Drone;
	R.Hours += static_cast<float>(S.Clock / 3600.0);
	R.Harm[Kind] = S.bBroken ? 0.f : static_cast<float>(S.Harm);
	if (S.bBroken || S.bFlying) { ++R.Lost; }
	if (Suit.IsValid()) { Suit->SetActorHiddenInGame(false); }
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.7f, FLinearColor::Black); }
	}
	A9LunarMemory::Save();
	Destroy();
}

void AA9DroneFlight::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Hud) { Hud->RemoveFromParent(); Hud = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	if (Mars) { Mars->Destroy(); Mars = nullptr; }
	Super::EndPlay(Reason);
}

void AA9DroneFlight::Sound(const TCHAR* Path, float Volume, float Pitch) const
{
	if (USoundBase* W = LoadObject<USoundBase>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, W, Volume, Pitch); }
}

bool AA9DroneFlight::Seen(int32 k) const { return (A9LunarMemory::Get().Base.Drone.Seen & (1 << (k + (Spec().bMars ? 8 : 0)))) != 0; }

double AA9DroneFlight::Fov() const { return FMath::RadiansToDegrees(2.0 * FMath::Atan(FMath::Tan(FMath::DegreesToRadians(WideFov * 0.5)) / ZoomNow)); }

double AA9DroneFlight::GroundAt(const FVector& M) const
{
	FHitResult H;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Drone), true, this);
	if (Suit.IsValid()) { Q.AddIgnoredActor(Suit.Get()); }
	const FVector P = ToCm(M);
	if (GetWorld()->LineTraceSingleByChannel(H, P + FVector(0, 0, 150.0), P - FVector(0, 0, 400000.0), ECC_Visibility, Q)) { return (H.ImpactPoint.Z - Origin.Z) * 0.01; }
	return 0.0;
}

bool AA9DroneFlight::Project(const FVector& World, FVector2D& Out) const
{
	if (!Eye) { return false; }
	const FVector V = Eye->GetActorTransform().InverseTransformPositionNoScale(World);
	const double T = FMath::Tan(FMath::DegreesToRadians(Eye->GetCameraComponent()->FieldOfView * 0.5));
	if (V.X <= 1.0) { return false; }
	Out = FVector2D(V.Y / V.X / T, -V.Z / V.X / T);      // yatay yarı ekran = 1
	return true;
}

void AA9DroneFlight::Keys(float Dt, A9Drone::FInput& In)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return 1.0; } } return 0.0; };
	auto Axis = [PC](const FKey& K) { const double V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.08 ? V : 0.0; };
	const FString Test = TestKey ? FString::Chr(static_cast<TCHAR>(TestKey)) : FString();
	TestKey = 0;
	if (Since > 0.5f && (Hit({ EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })))
	{
		// Havadaki araç bırakılmaz: ilk basış eve çağırır, yerdeyken basış çıkar.
		if (S.bFlying && !S.bBroken && S.Auto != A9Drone::EAuto::Home && S.Auto != A9Drone::EAuto::Land) { In.bHome = true; Tell(TEXT("Returning to the landing point"), 6.f); }
		else if (!S.bFlying || S.bBroken) { Close(); return; }
	}
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	const double Fine = 1.0 / FMath::Sqrt(ZoomNow);
	S.Yaw = FRotator::NormalizeAxis(S.Yaw + (S.Signal > 0.06 ? MX * 1.1 * Fine : 0.0));
	In.Turn = Axis(EKeys::Gamepad_RightX) * A9Gamepad::LookSignX() * Fine;      // aracı döndürür, bakışı değil
	Look = FMath::Clamp(Look + (MY * 1.1 + Axis(EKeys::Gamepad_RightY) * 55.0 * Dt) * Fine, -90.0, 20.0);
	In.Move = FVector(Held({ EKeys::W, EKeys::Up }) - Held({ EKeys::S, EKeys::Down }) + Axis(EKeys::Gamepad_LeftY), Held({ EKeys::D, EKeys::Right }) - Held({ EKeys::A, EKeys::Left }) + Axis(EKeys::Gamepad_LeftX),
		Held({ EKeys::SpaceBar }) - Held({ EKeys::C, EKeys::LeftControl }) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis));
	if (TestLeft > 0.f) { TestLeft -= Dt; In.Move = TestGo; }
	if (Hit({ EKeys::G, EKeys::Gamepad_FaceButton_Bottom }) || Test == TEXT("k")) { if (S.bFlying) { In.bLand = true; Tell(TEXT("Landing"), 4.f); } else { In.bLift = true; } }
	if (Hit({ EKeys::H, EKeys::Gamepad_LeftShoulder }) || Test == TEXT("h")) { In.bHome = true; Tell(TEXT("Returning to the landing point"), 6.f); }
	if (Hit({ EKeys::MouseScrollUp, EKeys::Gamepad_DPad_Up })) { ZoomWant = FMath::Min(Spec().Zoom, ZoomWant * 1.35); }
	if (Hit({ EKeys::MouseScrollDown, EKeys::Gamepad_DPad_Down })) { ZoomWant = FMath::Max(1.0, ZoomWant / 1.35); }
	if (Hit({ EKeys::Tab, EKeys::Gamepad_FaceButton_Top }) || Test == TEXT("m")) { Mode = static_cast<A9Drone::ECam>((static_cast<uint8>(Mode) + 1) % static_cast<uint8>(A9Drone::ECam::Count)); Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.4f); }
	if (Hit({ EKeys::V, EKeys::Gamepad_RightThumbstick }) || Test == TEXT("v")) { bOutside = !bOutside; if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); } }
	if (Hit({ EKeys::F, EKeys::LeftMouseButton, EKeys::Gamepad_FaceButton_Left }) || Test == TEXT("f")) { Shoot(); }
	if (Hit({ EKeys::M, EKeys::Gamepad_RightShoulder }) || Test == TEXT("n"))
	{
		// İşaret: kameranın baktığı yer; yükseklik şimdiki yükseklik.
		if (AimM > 0.0 && AimM < 1500.0 && S.Route.Num() < 8)
		{
			const FVector P = (Eye->GetActorLocation() + Eye->GetActorForwardVector() * AimM * 100.0 - Origin) * 0.01;
			S.Route.Add(FVector(P.X, P.Y, FMath::Clamp(S.Altitude(), 12.0, 60.0)));
			Tell(FString::Printf(TEXT("Waypoint %d"), S.Route.Num()), 3.f);
			Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Bip"), 0.3f);
		}
	}
	if (Hit({ EKeys::N, EKeys::Gamepad_DPad_Right }) || Test == TEXT("r")) { if (S.Route.Num()) { In.bRoute = true; Tell(TEXT("Flying the route"), 4.f); } }
	if (Hit({ EKeys::X, EKeys::Gamepad_DPad_Left })) { S.Route.Reset(); S.Next = 0; }
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, TEXT("Drone"), {
			{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("G"), S.bFlying ? TEXT("Land") : TEXT("Take off"), !S.bFlying },
			{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Fly") },
			{ { EKeys::Gamepad_RightTriggerAxis, EKeys::Gamepad_LeftTriggerAxis }, TEXT("SPACE / C"), TEXT("Climb / descend") },
			{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Turn and tilt the camera") },
			{ { EKeys::Gamepad_FaceButton_Left }, TEXT("LMB"), TEXT("Take a picture") },
			{ { EKeys::Gamepad_FaceButton_Top }, TEXT("TAB"), TEXT("Camera type") },
			{ { EKeys::Gamepad_LeftShoulder }, TEXT("H"), TEXT("Fly home") },
			{ { EKeys::Gamepad_RightShoulder }, TEXT("M"), TEXT("Add a route point") },
			{ { EKeys::Gamepad_FaceButton_Right }, TEXT("Q"), TEXT("Exit") } }, 2);
	}
}

void AA9DroneFlight::Aim()
{
	// Kameranın ortasındaki yüzey: uzaklık ve sıcaklık kestirimi.
	AimM = -1.0;
	if (!Eye) { return; }
	FHitResult H;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9DroneAim), true, this);
	if (Suit.IsValid()) { Q.AddIgnoredActor(Suit.Get()); }
	const FVector A = Eye->GetActorLocation(), D = Eye->GetActorForwardVector();
	if (!GetWorld()->LineTraceSingleByChannel(H, A, A + D * 400000.0, ECC_Visibility, Q)) { return; }
	AimM = H.Distance * 0.01;
	const bool bShade = GetWorld()->LineTraceTestByChannel(H.ImpactPoint + H.ImpactNormal * 8.0, H.ImpactPoint + H.ImpactNormal * 8.0 + SunL * 90000.0, ECC_Visibility, Q);
	AimC = A9Drone::SkinC(Spec().bMars, bShade ? 0.0 : FVector::DotProduct(H.ImpactNormal, SunL));
}

void AA9DroneFlight::Shoot()
{
	if (S.Signal < 0.06 || Shutter > 0.f) { return; }
	if (ShotsLeft() <= 0) { Tell(TEXT("Memory full. Land to send the pictures"), 5.f); return; }
	++Taken;
	Shutter = 0.35f;
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	++B.Drone.Shots;
	Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.7f, 1.5f);
	for (int32 k = 0; k < Aims.Num(); ++k)
	{
		FVector2D At;
		if (Seen(k) || !Project(ToCm(Aims[k].At), At) || At.Size() > 0.34) { continue; }
		const double D = FVector::Dist(S.P, Aims[k].At);
		if (Aims[k].Cam != Mode) { static const TCHAR* N[] = { TEXT("Use the optical camera here"), TEXT("Use the thermal camera here"), TEXT("Use night vision here"), TEXT("Use the mineral camera here") }; Tell(N[static_cast<int32>(Aims[k].Cam)], 5.f); return; }
		if (D / ZoomNow > Aims[k].Range) { Tell(TEXT("Too far. Zoom in or fly closer"), 5.f); return; }
		B.Drone.Seen |= 1 << (k + (Spec().bMars ? 8 : 0));
		B.Science += 2.f;
		Tell(FString::Printf(TEXT("%s: recorded"), Aims[k].Name), 6.f);
		UA9TabletSubsystem::Heard(this, TEXT("NOTE"), FString::Printf(TEXT("%s: recorded"), Aims[k].Name));
		Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Bip"), 0.5f);
		A9LunarMemory::Save();
		return;
	}
}

void AA9DroneFlight::Pose(float Dt)
{
	const FQuat Lean = FQuat::FindBetweenNormals(FVector::UpVector, S.Up), Turn = Lean * FRotator(0.0, S.Yaw, 0.0).Quaternion();
	SetActorLocationAndRotation(ToCm(S.P), Turn);
	if (Rotor[0])
	{
		// Gerçekte dakikada yaklaşık 2500 dönüş; ekranda taneli görünmesin diye dolu disk yerine kareye göre kaydırılır.
		Spin += S.bFlying ? Dt * 15000.0 : 0.0;
		Rotor[0]->SetRelativeRotation(FRotator(0.0, FMath::Fmod(Spin, 360.0), 0.0));
		Rotor[1]->SetRelativeRotation(FRotator(0.0, 90.0 - FMath::Fmod(Spin, 360.0), 0.0));
	}
	if (Eyeball) { Eyeball->SetWorldRotation(FRotator(Look, S.Yaw, 0.0)); }      // yalpalama sabitlenir
	if (!Eye) { return; }
	UCameraComponent* C = Eye->GetCameraComponent();
	const FVector Lens0 = GetActorTransform().TransformPositionNoScale(KnobP);
	if (bOutside)
	{
		const double Far = Spec().bMars ? 420.0 : 460.0;
		const FVector From = ToCm(S.P) + FVector(0, 0, 60) - FRotator(FMath::Clamp(Look, -50.0, 5.0), S.Yaw + 28.0, 0.0).Vector() * Far;
		FVector At = From;
		At.Z = FMath::Max(At.Z, Origin.Z + GroundAt((From - Origin) * 0.01) * 100.0 + 35.0);
		Eye->SetActorLocationAndRotation(At, (ToCm(S.P) + FVector(0, 0, 45) - At).Rotation());
		C->SetFieldOfView(52.f);
	}
	else
	{
		// Asılı rotorun titreşimi: sabitleme çoğunu alır, yakınlaştırınca kalan görünür.
		const double Shake = S.bFlying ? (Spec().bMars ? 0.012 : 0.006) : 0.0, T = S.Clock;
		Eye->SetActorLocationAndRotation(Lens0 + FRotator(Look, S.Yaw, 0.0).Vector() * 9.0, FRotator(Look + Shake * FMath::Sin(T * 71.0), S.Yaw + Shake * FMath::Sin(T * 53.0 + 1.0), S.Up.Z < 0.9999 ? FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(FVector::DotProduct(S.Up, FRotator(0, S.Yaw + 90.0, 0).Vector()), -1.0, 1.0))) * 0.12 : 0.0));
		C->SetFieldOfView(static_cast<float>(Fov()));
	}
	if (Lens)
	{
		Lens->SetScalarParameterValue(TEXT("Kip"), bOutside ? 0.f : static_cast<float>(Mode));
		Lens->SetScalarParameterValue(TEXT("Isaret"), bOutside ? 1.f : static_cast<float>(S.Signal));
		Lens->SetScalarParameterValue(TEXT("Yakin"), bOutside ? 0.f : static_cast<float>(ZoomNow));
	}
}

void AA9DroneFlight::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bOpen) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	const bool bMenu = Menu && Menu->IsMenuOpen();
	if (Hud) { Hud->SetVisibility(bMenu ? ESlateVisibility::Hidden : ESlateVisibility::HitTestInvisible); }
	if (bMenu) { return; }
	Since += Dt;
	Shutter = FMath::Max(0.f, Shutter - Dt);
	SaidLeft -= Dt;
	if (SaidLeft <= 0.f) { Said.Reset(); }
	A9Drone::FInput In;
	Keys(Dt, In);
	if (!bOpen) { return; }
	ZoomNow = FMath::FInterpTo(ZoomNow, ZoomWant, static_cast<double>(Dt), 5.0);

	// ---- Telsiz: kalkış yerindeki 3 m'lik direk ile araç arasında arazi var mı?
	Tag -= Dt;
	if (Tag <= 0.0)
	{
		Tag = 0.2;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9DroneLink), true, this);
		if (Suit.IsValid()) { Q.AddIgnoredActor(Suit.Get()); }
		const bool bCut = GetWorld()->LineTraceTestByChannel(ToCm(S.Home + FVector(0, 0, 3.0)), ToCm(S.P + FVector(0, 0, 1.0)), ECC_Visibility, Q);
		const double Was = S.Signal;
		S.Signal = A9Drone::Link(FVector::Dist(S.P, S.Home), bCut && S.bFlying);
		if (Was > 0.06 && S.Signal <= 0.06) { Tell(TEXT("Signal lost. The drone comes back by itself"), 8.f); }
		if (Was <= 0.06 && S.Signal > 0.06) { Tell(TEXT("Signal is back"), 4.f); }
		Aim();
	}
	if (Mars)
	{
		SunL = Mars->ToSun();
		// Rüzgâr: yavaş değişen esinti, yerden yükseldikçe artar.
		const double T = S.Clock;
		Gust = 0.6 * FMath::Sin(T * 0.23) + 0.4 * FMath::Sin(T * 0.61 + 1.7) + 0.25 * FMath::Sin(T * 1.9 + 0.4);
		const double High = FMath::Clamp(FMath::Loge(FMath::Max(S.Altitude(), 0.3) / 0.01) / FMath::Loge(1000.0), 0.2, 1.4), Storm = 1.0 + 4.0 * Mars->Dust();
		Sky = A9Drone::Mars(SunL.Z, FVector(2.4 + 1.3 * Gust, 1.2 + 0.7 * FMath::Sin(T * 0.37), 0.0) * High * Storm);
	}

	// ---- Uçuş, sabit adımla.
	const FVector Was = S.P;
	const bool bAir = S.bFlying;
	const double Harm0 = S.Harm;
	const int32 N = FMath::Clamp(FMath::CeilToInt32(Dt / 0.02), 1, 6);
	const double Ground = GroundAt(S.P);
	for (int32 i = 0; i < N; ++i) { A9Drone::Step(S, Spec(), Sky, In, Ground, Dt / N); In.bLift = In.bLand = In.bHome = In.bRoute = false; }
	if (S.bFlying && !S.bBroken)
	{
		// Engel: kaya, sırt, yapı.
		FHitResult H;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9DroneBump), true, this);
		if (Suit.IsValid()) { Q.AddIgnoredActor(Suit.Get()); }
		const FVector Up(0, 0, 60.0);
		if (GetWorld()->SweepSingleByChannel(H, ToCm(Was) + Up, ToCm(S.P) + Up, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(Spec().bMars ? 45.f : 40.f), Q) && !H.bStartPenetrating && H.ImpactNormal.Z < 0.72)
		{
			const double Hard = FMath::Max(0.0, -FVector::DotProduct(S.V, H.ImpactNormal));
			S.Harm = FMath::Min(1.0, S.Harm + Hard * (Spec().bMars ? 0.45 : 0.22));
			S.bBroken = S.Harm >= 1.0;
			S.P = Was;
			S.V = S.V - H.ImpactNormal * FVector::DotProduct(S.V, H.ImpactNormal) * 1.3;
		}
	}
	if (!bAir && S.bFlying) { Tell(FString(), 0.f); Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.5f, 0.8f); }
	if (S.bTouched) { Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.35f, 1.3f); if (FVector::Dist2D(S.P, S.Home) < 5.0) { Taken = 0; } if (!S.bBroken) { Tell(TEXT("Landed"), 4.f); } }
	if (S.Harm > Harm0 + 0.02) { A9Gamepad::Kick(this, 0.8f, 0.3f); Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.8f, 0.7f); }
	if (S.bBroken && Harm0 < 1.0) { Tell(TEXT("The drone is lost"), 12.f); }
	if (Motor)
	{
		const float Push = static_cast<float>(FMath::Clamp(S.Thrust / (Spec().Mass * Sky.G), 0.0, 2.0));
		if (S.bFlying && !Motor->IsPlaying()) { Motor->FadeIn(0.5f, 0.32f); }
		if (!S.bFlying && Motor->IsPlaying() && bAir) { Motor->FadeOut(0.6f, 0.f); }
		Motor->SetPitchMultiplier(Spec().bMars ? 0.88f + 0.14f * Push : 0.9f + 0.05f * Push);
		Motor->SetVolumeMultiplier((Spec().bMars ? 0.55f : FMath::Clamp(Push * 0.6f, 0.f, 0.9f)) * (S.Signal > 0.06 ? 1.f : 0.f));
	}
	Pose(Dt);
	if (Hud) { Hud->Redraw(); }
}

FString AA9DroneFlight::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	auto F = [&Args](int32 i) { return Args.IsValidIndex(i) ? FCString::Atod(*Args[i]) : 0.0; };
	if (A == TEXT("bak")) { S.Yaw = F(1); Look = F(2); if (Args.Num() > 3) { ZoomWant = ZoomNow = FMath::Clamp(F(3), 1.0, Spec().Zoom); } }
	else if (A == TEXT("kip")) { Mode = static_cast<A9Drone::ECam>(FMath::Clamp(static_cast<int32>(F(1)), 0, 3)); }
	else if (A == TEXT("it")) { TestGo = FVector(F(1), F(2), F(3)); TestLeft = static_cast<float>(F(4)); }
	else if (A == TEXT("kalk")) { TestKey = 'k'; }
	else if (A == TEXT("ev")) { TestKey = 'h'; }
	else if (A == TEXT("dis")) { TestKey = 'v'; }
	else if (A == TEXT("nokta")) { TestKey = 'n'; }
	else if (A == TEXT("yol")) { TestKey = 'r'; }
	else if (A == TEXT("cek")) { TestKey = 'f'; }
	else if (A == TEXT("hedef")) { const int32 k = FMath::Clamp(static_cast<int32>(F(1)), 0, Aims.Num() - 1); const FRotator R = (ToCm(Aims[k].At) - (GetActorLocation() + FVector(0, 0, 25))).Rotation(); S.Yaw = R.Yaw; Look = R.Pitch; ZoomWant = ZoomNow = FMath::Clamp(FVector::Dist(S.P, Aims[k].At) / (Aims[k].Range * 0.6), 1.0, Spec().Zoom); }
	else if (A == TEXT("git")) { S.P = FVector(F(1), F(2), 0.0); S.P.Z = GroundAt(FVector(F(1), F(2), 400.0)) + F(3); S.V = FVector::ZeroVector; S.bFlying = true; S.Auto = A9Drone::EAuto::Manual; }
	else if (A == TEXT("tesis") && Mars) { const FVector D = (Mars->DigSpot() - Origin) * 0.01; S.P = D + FVector(F(1), F(2), F(3)); S.V = FVector::ZeroVector; S.bFlying = true; S.Auto = A9Drone::EAuto::Manual; const FRotator R = (D + FVector(0, 0, 1.5) - S.P).Rotation(); S.Yaw = R.Yaw; Look = R.Pitch; }
	else if (A == TEXT("cephe") && Mars) { Mars->SetFront(F(1), F(2)); }
	else if (A == TEXT("gunes") && Mars) { Mars->SetFrost(F(4)); Mars->SetSun(F(1), F(2), F(3)); SunL = Mars->ToSun(); for (UMaterialInstanceDynamic* D : Skins) { Mars->Light(D); } if (Lens) { Lens->SetVectorParameterValue(TEXT("Gun"), FLinearColor(SunL.X, SunL.Y, SunL.Z, 0.f)); } }
	else if (A == TEXT("kapat")) { Close(); return TEXT("kapandi"); }
	return FString::Printf(TEXT("%s P=(%.1f %.1f %.1f) irt=%.1f hiz=%.2f yaw=%.0f gaz=%.2f enerji=%.1f W=%.0f isaret=%.2f oto=%d ucuyor=%d hasar=%.2f gorulen=%d kare=%d uzak=%.0f ruzgar=%.1f"), Spec().Id, S.P.X, S.P.Y, S.P.Z, S.Altitude(), S.V.Size(), S.Yaw, S.Gas, S.Energy, S.Watts, S.Signal,
		static_cast<int32>(S.Auto), S.bFlying, S.Harm, A9LunarMemory::Get().Base.Drone.Seen, Taken, AimM, Sky.Wind.Size());
}
