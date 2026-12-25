// A9CameraManager.cpp

#include "Camera/A9CameraManager.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/HullCameraDirectorComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Cinematics/A9CinematicDirector.h"
#include "EarthReturn/A9EarthReturnController.h"
#include "Expedition/A9ExpeditionController.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Misc/App.h"
#include "Player/AstronautPawn.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Cam, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarKey(TEXT("a9.KameraTus"), 0, TEXT("Kamera değiştirme tuşu: 0 = V, 1 = T, 2 = G, 3 = X."));
	TAutoConsoleVariable<int32> CVarPad(TEXT("a9.KameraPad"), 0, TEXT("Kumanda: 0 = D-pad yukarı kamera / aşağı kokpit, 1 = ters."));
	TAutoConsoleVariable<float> CVarSpeed(TEXT("a9.KameraHizi"), 1.f, TEXT("Pencere ve dış kamera dönüş hızı (0.25 - 2.5). Kokpit bakış hızından bağımsız."));
	TAutoConsoleVariable<int32> CVarDistance(TEXT("a9.KameraMesafe"), 1, TEXT("Dış kamera uzaklığı: 0 = yakın, 1 = normal, 2 = uzak."));
	TAutoConsoleVariable<int32> CVarSmooth(TEXT("a9.KameraGecis"), 1, TEXT("Kamera geçişi: 1 = yumuşak, 0 = kesme."));

	const FKey& ChosenKey()
	{
		static const FKey Keys[4] = { EKeys::V, EKeys::T, EKeys::G, EKeys::X };
		return Keys[FMath::Clamp(CVarKey.GetValueOnGameThread(), 0, 3)];
	}
	float PreferredDistance()
	{
		static const float D[3] = { 1150.f, 1700.f, 2800.f };
		return D[FMath::Clamp(CVarDistance.GetValueOnGameThread(), 0, 2)];
	}
	// Aracın görünür ortası, araç yerelinde (kokpit yerleşimi: gövde ekseni x=-46, y=40).
	const FVector FocusLocal(-46.0, 40.0, -70.0);
	float Ease(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }
	bool IsInterior(EA9CameraMode M) { return M == EA9CameraMode::Cockpit || M == EA9CameraMode::Window; }

	FAutoConsoleCommandWithWorldAndArgs CmdCamera(TEXT("a9.Kamera"), TEXT("Kamera: kokpit | pencere | dis | serbest | inis | sinema | sonraki | durum"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9CameraManager* M = World ? World->GetSubsystem<UA9CameraManager>() : nullptr;
			if (!M || Args.Num() == 0) { return; }
			const FString& A = Args[0];
			ASpacecraftActor* C = nullptr;
			for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { C = *It; break; }
			const FTransform T0 = C ? C->GetActorTransform() : FTransform::Identity;
			const FVector V0 = C ? C->GetVelocity() : FVector::ZeroVector;
			const float L0 = C ? C->GetThrottleLever() : 0.f;
			if (A == TEXT("kokpit")) { M->SetMode(EA9CameraMode::Cockpit); }
			else if (A == TEXT("pencere")) { M->SetMode(EA9CameraMode::Window); }
			else if (A == TEXT("dis")) { M->SetMode(EA9CameraMode::External); }
			else if (A == TEXT("serbest")) { M->SetMode(EA9CameraMode::FreeLook); }
			else if (A == TEXT("inis")) { M->SetMode(EA9CameraMode::Landing); }
			else if (A == TEXT("sinema")) { M->SetMode(EA9CameraMode::Cinematic); }
			else if (A == TEXT("sonraki")) { M->HandleCycleRequest(); }
			const bool bSame = !C || (C->GetActorTransform().Equals(T0, 0.0) && C->GetVelocity().Equals(V0, 0.0) && C->GetThrottleLever() == L0);
			UE_LOG(LogA9Cam, Display, TEXT("[A9] Kamera durumu: %s | arac ayni=%d"), *M->DebugState(), bSame ? 1 : 0);
		}));
}

bool UA9CameraManager::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9CameraManager::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9CameraManager, STATGROUP_Tickables); }

const TCHAR* UA9CameraManager::ModeName(EA9CameraMode M)
{
	switch (M)
	{
	case EA9CameraMode::Window: return TEXT("WINDOW");
	case EA9CameraMode::External: return TEXT("EXTERNAL");
	case EA9CameraMode::FreeLook: return TEXT("FREE LOOK");
	case EA9CameraMode::Cinematic: return TEXT("CINEMATIC");
	case EA9CameraMode::Landing: return TEXT("LANDING");
	default: return TEXT("COCKPIT");
	}
}

const FVector (&UA9CameraManager::WindowCorners())[4]
{
	// Tools/blender/kokpit_layout.py WIN (CDR penceresi, cam düzlemi x=1.425 m) -> araç yereli.
	static const FVector C[4] = { FVector(96.5, -30.0, 103.0), FVector(96.5, 26.0, 103.0), FVector(96.5, 16.0, 45.0), FVector(96.5, -16.0, 45.0) };
	return C;
}

void UA9CameraManager::DistanceLimits(EA9CameraMode M, float& OutMin, float& OutMax)
{
	OutMin = M == EA9CameraMode::FreeLook ? 750.f : 900.f;
	OutMax = M == EA9CameraMode::FreeLook ? 12000.f : 4500.f;
}

bool UA9CameraManager::Resolve()
{
	UWorld* World = GetWorld();
	PC = World && World->HasBegunPlay() ? World->GetFirstPlayerController() : nullptr;
	Pilot = PC.IsValid() ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr;
	if (!Craft.IsValid() && World) { for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { Craft = *It; break; } }
	return PC.IsValid() && Pilot.IsValid() && Craft.IsValid() && Pilot->GetViewCamera();
}

bool UA9CameraManager::OwnsView() const { return Rig && PC.IsValid() && PC->GetViewTarget() == Rig; }

FString UA9CameraManager::GetMissionSequence() const
{
	const UA9StoryLoopSubsystem* Story = GetWorld() ? GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>() : nullptr;
	if (!Story || !UA9CinematicDirector::IsEnabled()) { return FString(); }
	switch (Story->GetPhase())
	{
	case EA9StoryPhase::Orbit: return TEXT("Orbit");
	case EA9StoryPhase::Deorbit:
	{
		const USpacecraftFlightComponent* F = Craft.IsValid() ? Craft->GetFlightComponent() : nullptr;
		return F && F->GetActualThrottle() > 0.1f ? TEXT("Ignition") : TEXT("Orbit");
	}
	case EA9StoryPhase::Descent:
	case EA9StoryPhase::Recovery: return TEXT("Surface");
	case EA9StoryPhase::Outcome:
		// Başarısız inişte sekans yoktur.
		return Story->GetVerdict() == EA9LandingVerdict::Soft ? TEXT("SoftLanding") : (Story->GetVerdict() == EA9LandingVerdict::Hard ? TEXT("HardLanding") : TEXT(""));
	default: return FString();
	}
}

bool UA9CameraManager::IsAvailable(EA9CameraMode M) const
{
	const UWorld* World = GetWorld();
	if (!World || !Pilot.IsValid() || !Craft.IsValid()) { return false; }
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	const UA9CinematicDirector* Cine = World->GetSubsystem<UA9CinematicDirector>();
	const UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>();
	if ((Menu && Menu->IsMenuOpen()) || Pilot->IsMenuLookActive() || (Cine && Cine->IsPlaying()) || AA9ExpeditionController::IsExternalMission(World)) { return false; }
	if (M == EA9CameraMode::Cockpit) { return true; }
	if (Story && (Story->GetPhase() == EA9StoryPhase::Flashback || Story->GetPhase() == EA9StoryPhase::Boot || Story->GetPhase() == EA9StoryPhase::Restarting)) { return false; }
	if (M == EA9CameraMode::Cinematic) { return !GetMissionSequence().IsEmpty() && !(Cine && Cine->IsBusy()); }
	// İniş kamerası yalnız altında yüzey varken anlamlıdır.
	if (M == EA9CameraMode::Landing && !(Story && !Story->IsOrbitActive() && (Story->GetPhase() == EA9StoryPhase::Descent || Story->GetPhase() == EA9StoryPhase::Recovery || Story->GetPhase() == EA9StoryPhase::Outcome))) { return false; }
	return Pilot->GetControlMode() != EAstronautControlMode::Panel;
}

void UA9CameraManager::Announce()
{
	ModeAge = 0.f;
	if (UHullCameraDirectorComponent* D = Craft.IsValid() ? Craft->FindComponentByClass<UHullCameraDirectorComponent>() : nullptr) { D->SetManagedExternal(IsExterior(), FName(ModeName(Mode))); }
	if (Pilot.IsValid()) { Pilot->SetOutsideLook(Mode != EA9CameraMode::Cockpit); }
	UE_LOG(LogA9Cam, Display, TEXT("[A9] Kamera: %s (önceki %s)"), ModeName(Mode), ModeName(From));
}

void UA9CameraManager::LeaveToPilot()
{
	Blend = 1.f;
	if (OwnsView())
	{
		PC->SetViewTargetWithBlend(Pilot.Get(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
	}
}

void UA9CameraManager::ResetOrbit()
{
	Pitch = -12.f;
	Yaw = Mode == EA9CameraMode::FreeLook ? FollowYaw + 28.f : 28.f;
	WantDistance = PreferredDistance() * (Mode == EA9CameraMode::FreeLook ? 1.35f : 1.f);
}

bool UA9CameraManager::SetMode(EA9CameraMode NewMode, bool bInstant)
{
	if (!Resolve() || !IsAvailable(NewMode)) { return false; }
	UWorld* World = GetWorld();
	if (NewMode == EA9CameraMode::Cinematic)
	{
		UA9CinematicDirector* Cine = World->GetSubsystem<UA9CinematicDirector>();
		if (!Cine) { return false; }
		Cine->Play(GetMissionSequence());   // görüşü kendisi saklar ve geri verir; kip değişmez
		return true;
	}
	if (NewMode == Mode) { ModeAge = 0.f; return true; }
	if (UHullCameraDirectorComponent* D = Craft->FindComponentByClass<UHullCameraDirectorComponent>()) { D->ReturnFromHull(); }

	if (!Rig)
	{
		FActorSpawnParameters SP;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		SP.ObjectFlags |= RF_Transient;
		Rig = World->SpawnActor<ACameraActor>(ACameraActor::StaticClass(), Pilot->GetViewCamera()->GetComponentTransform(), SP);
		if (!Rig) { return false; }
		Rig->GetCameraComponent()->bConstrainAspectRatio = false;
		Rig->GetCameraComponent()->PostProcessSettings.bOverride_MotionBlurAmount = true;
		Rig->GetCameraComponent()->PostProcessSettings.MotionBlurAmount = 0.f;
	}
	Ignored.Reset();
	TArray<AActor*> Attached;
	Craft->GetAttachedActors(Attached, true, true);
	Ignored.Add(Craft.Get());
	Ignored.Append(Attached);

	const bool bWasExterior = IsExterior();
	From = Mode;
	Mode = NewMode;
	const bool bSmooth = !bInstant && CVarSmooth.GetValueOnGameThread() != 0;
	if (Mode == EA9CameraMode::Window) { WindowLook = FVector2D(0.0, -8.0); }
	if (IsExterior())
	{
		if (bWasExterior)
		{
			// Aynı noktadan sürer: açı çerçevesi değişir, görüntü sıçramaz.
			Yaw = FRotator::NormalizeAxis(Mode == EA9CameraMode::FreeLook ? Yaw + FollowYaw : Yaw - FollowYaw);
			WantDistance = PreferredDistance() * (Mode == EA9CameraMode::FreeLook ? 1.35f : 1.f);
			if (!bSmooth) { Distance = WantDistance; }
		}
		else
		{
			FollowYaw = Craft->GetActorRotation().Yaw;
			ResetOrbit();
			Distance = WantDistance;
			Swoop = bSmooth ? 0.f : 1.f;
			Clear = 1.f;
		}
	}
	// Kabin içi geçiş süzülür. İçeriden dışarıya kamera gövdenin içinden geçmesin diye kesme + yavaşlayan uzaklaşma kullanılır.
	const bool bGlide = bSmooth && IsInterior(From) && IsInterior(Mode);
	Blend = bGlide ? 0.f : 1.f;
	Look = FVector2D::ZeroVector;
	Announce();
	if (Mode == EA9CameraMode::Cockpit && !bGlide) { LeaveToPilot(); return true; }

	const FPov P = Compute(bGlide ? From : Mode, 0.f);
	Rig->SetActorLocationAndRotation(P.Loc, P.Rot);
	Rig->GetCameraComponent()->SetFieldOfView(P.Fov);
	if (!OwnsView())
	{
		PC->SetViewTargetWithBlend(Rig, 0.f);
		if (!bGlide && PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
	}
	return true;
}

bool UA9CameraManager::HandleCycleRequest()
{
	if (!Resolve()) { return false; }
	if (CVarKey.GetValueOnGameThread() != 0 && PC->WasInputKeyJustPressed(EKeys::V)) { return true; }   // V başka tuşa taşındı
	if (CVarPad.GetValueOnGameThread() != 0 && PC->WasInputKeyJustPressed(EKeys::Gamepad_DPad_Up)) { SetMode(EA9CameraMode::Cockpit); return true; }
	// Sekans bir turda bir kez sunulur; sonraki basış kokpite döner.
	static const EA9CameraMode Order[6] = { EA9CameraMode::Cockpit, EA9CameraMode::Window, EA9CameraMode::External, EA9CameraMode::Landing, EA9CameraMode::FreeLook, EA9CameraMode::Cinematic };
	int32 Start = 0;
	for (int32 i = 0; i < 6; ++i) { if (Order[i] == Mode) { Start = i; } }
	if (Mode == EA9CameraMode::FreeLook && bCineCycled) { Start = 5; }
	for (int32 i = 1; i <= 6; ++i)
	{
		const EA9CameraMode Next = Order[(Start + i) % 6];
		if (Next == Mode) { break; }
		if (SetMode(Next)) { bCineCycled = Next == EA9CameraMode::Cinematic; return true; }
	}
	return true;
}

bool UA9CameraManager::HandleCockpitRequest()
{
	if (!Resolve()) { return false; }
	if (CVarPad.GetValueOnGameThread() != 0 && PC->WasInputKeyJustPressed(EKeys::Gamepad_DPad_Down)) { return HandleCycleRequest(); }
	if (Mode == EA9CameraMode::Cockpit) { return false; }   // gövde kamerasıysa yönetici kendi döndürür
	return SetMode(EA9CameraMode::Cockpit);
}

void UA9CameraManager::ReadInput(float Dt)
{
	const FVector2D Raw = Pilot->GetLookInput();
	Look = FMath::Vector2DInterpTo(Look, Raw, Dt, 12.f);
	const float Speed = 100.f * FMath::Clamp(CVarSpeed.GetValueOnGameThread(), 0.25f, 2.5f) * Dt;
	const bool bReset = PC->WasInputKeyJustPressed(EKeys::C) || PC->WasInputKeyJustPressed(EKeys::Gamepad_RightThumbstick);
	if (Mode == EA9CameraMode::Window)
	{
		if (bReset) { WindowLook = FVector2D(0.0, -8.0); }
		WindowLook.X = FMath::Clamp(WindowLook.X + Look.X * Speed * 0.6, -38.0, 38.0);
		WindowLook.Y = FMath::Clamp(WindowLook.Y + Look.Y * Speed * 0.6, -42.0, 30.0);
		return;
	}
	if (bReset) { ResetOrbit(); LandingLook = FVector2D::ZeroVector; }
	if (Mode == EA9CameraMode::Landing)
	{
		LandingLook.X = FMath::Clamp(LandingLook.X + Look.X * Speed * 0.6, -35.0, 35.0);
		LandingLook.Y = FMath::Clamp(LandingLook.Y + Look.Y * Speed * 0.6, -25.0, 30.0);
		return;
	}
	// Kumandada RB basılıyken sağ çubuğun dikey ekseni yakınlaştırır.
	const bool bZoomStick = PC->IsInputKeyDown(EKeys::Gamepad_RightShoulder);
	float Zoom = bZoomStick ? static_cast<float>(-Look.Y) * Dt * 1.4f : 0.f;
	if (PC->WasInputKeyJustPressed(EKeys::MouseScrollUp)) { Zoom -= 0.12f; }
	if (PC->WasInputKeyJustPressed(EKeys::MouseScrollDown)) { Zoom += 0.12f; }
	if (PC->IsInputKeyDown(EKeys::PageUp)) { Zoom -= Dt * 1.1f; }
	if (PC->IsInputKeyDown(EKeys::PageDown)) { Zoom += Dt * 1.1f; }
	float Lo, Hi;
	DistanceLimits(Mode, Lo, Hi);
	WantDistance = FMath::Clamp(WantDistance * FMath::Exp(Zoom), Lo, Hi);
	Distance = FMath::FInterpTo(Distance, WantDistance, Dt, 5.f);
	Yaw = FRotator::NormalizeAxis(Yaw + static_cast<float>(Look.X) * Speed);
	const bool bFree = Mode == EA9CameraMode::FreeLook;
	Pitch = FMath::Clamp(Pitch + (bZoomStick ? 0.f : static_cast<float>(Look.Y) * Speed), bFree ? -86.f : -60.f, bFree ? 80.f : 30.f);
}

void UA9CameraManager::KeepClear(FVector& Loc, const FVector& Focus, float Dt)
{
	const UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>();
	if (Story && Story->IsOrbitActive()) { Clear = 1.f; return; }   // yörüngede yüzey gizlidir
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Camera), true);
	Q.AddIgnoredActors(TArray<AActor*>(ObjectPtrDecay(Ignored)));
	// Engel: kamera öne çekilir (hemen), açılınca yavaşça geri gider.
	FHitResult H;
	const bool bHit = GetWorld()->SweepSingleByChannel(H, Focus, Loc, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(45.f), Q);
	const float Want = bHit && !H.bStartPenetrating ? FMath::Max(H.Time, 0.3f) : 1.f;
	// Taş ve tümsekler tek karede öne çekip bırakınca araç titriyor gibi görünüyordu: iki yön de süzülür.
	Clear = Dt > 0.f ? FMath::FInterpTo(Clear, Want, Dt, Want < Clear ? 9.f : 1.2f) : Want;
	Loc = FMath::Lerp(Focus, Loc, static_cast<double>(Clear));
	// Zeminin en az 1,2 m üstünde kalır.
	FHitResult G;
	if (GetWorld()->LineTraceSingleByChannel(G, Loc + FVector(0, 0, 3000.0), Loc - FVector(0, 0, 400.0), ECC_Visibility, Q))
	{
		const float Need = static_cast<float>(FMath::Max(G.ImpactPoint.Z + 120.0 - Loc.Z, 0.0));
		Lift = Dt > 0.f ? FMath::FInterpTo(Lift, Need, Dt, Need > Lift ? 6.f : 1.5f) : Need;
		Loc.Z = FMath::Max(Loc.Z + Lift, G.ImpactPoint.Z + 40.0);
	}
}

UA9CameraManager::FPov UA9CameraManager::Compute(EA9CameraMode M, float Dt)
{
	FPov P;
	const FTransform T(Craft->GetActorQuat(), Craft->GetActorLocation());
	if (M == EA9CameraMode::Cockpit)
	{
		const UCameraComponent* C = Pilot->GetViewCamera();
		P.Loc = C->GetComponentLocation();
		P.Rot = C->GetComponentQuat();
		P.Fov = C->FieldOfView;
		return P;
	}
	if (M == EA9CameraMode::Window)
	{
		// Pilot cama eğilir: göz iç çerçevenin 18 cm gerisinde. Başını çevirince gövde ters yana kayar.
		const double S = FMath::Sin(FMath::DegreesToRadians(WindowLook.X));
		P.Loc = T.TransformPositionNoScale(FVector(53.0, -1.0 - 9.0 * S, 77.0 - 5.0 * FMath::Sin(FMath::DegreesToRadians(WindowLook.Y + 8.0))));
		P.Rot = T.GetRotation() * FRotator(WindowLook.Y, WindowLook.X, 0.0).Quaternion();
		P.Fov = 78.f;
		return P;
	}
	if (M == EA9CameraMode::Landing)
	{
		// Alt kademenin yanına sabit film kamerası: ön ayak tabanı, sonda ve altındaki zemin aynı karede.
		const FVector Eye(-46.0 + 15.0, 40.0 + 345.0, -205.0), Aim(-46.0 + 335.0, 40.0 + 215.0, -400.0);
		P.Loc = T.TransformPositionNoScale(Eye);
		P.Rot = T.GetRotation() * ((Aim - Eye).Rotation() + FRotator(LandingLook.Y, LandingLook.X, 0.0)).Quaternion();
		P.Fov = 78.f;
		return P;
	}
	const FVector Focus = T.TransformPositionNoScale(FocusLocal);
	const float CraftYaw = static_cast<float>(Craft->GetActorRotation().Yaw);
	if (Dt > 0.f) { FollowYaw = FRotator::NormalizeAxis(FollowYaw + FRotator::NormalizeAxis(CraftYaw - FollowYaw) * FMath::Min(Dt * 1.8f, 1.f)); }
	// Yalnız sapma izlenir; yunuslama ve yatış kameraya geçmez, ufuk düz kalır.
	const FRotator R(Pitch, M == EA9CameraMode::External ? FollowYaw + Yaw : Yaw, 0.0);
	const double D = Distance * FMath::Lerp(0.62f, 1.f, 1.f - FMath::Cube(1.f - Swoop));
	P.Loc = Focus - R.Vector() * D;
	KeepClear(P.Loc, Focus, Dt);
	P.Rot = (Focus - P.Loc).Rotation().Quaternion();
	P.Fov = 58.f;
	return P;
}

void UA9CameraManager::Tick(float DeltaTime)
{
	if (!Resolve()) { return; }
	const float Dt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);
	ModeAge += Dt;
	UWorld* World = GetWorld();
	if (!bKeysFreed && PC->PlayerInput)
	{
		// Development paketinde F1-F5 motorun görünüm kiplerine bağlıdır; oyunda kamera seçer.
		PC->PlayerInput->DebugExecBindings.RemoveAll([](const FKeyBind& B) { return B.Key == EKeys::F1 || B.Key == EKeys::F2 || B.Key == EKeys::F3 || B.Key == EKeys::F4 || B.Key == EKeys::F5 || B.Key == EKeys::F6 || B.Key == EKeys::F7; });
		bKeysFreed = true;
	}

	const UA9CinematicDirector* Cine = World->GetSubsystem<UA9CinematicDirector>();
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	const bool bCine = Cine && Cine->IsPlaying();
	if (bCine) { ModeAge = FMath::Min(ModeAge, 1.f); }
	const bool bMenu = (Menu && Menu->IsMenuOpen()) || Pilot->IsMenuLookActive();
	if (!bCine && !bMenu && !AAstronautPawn::IsAway(World) && Pilot->InputEnabled())
	{
		static const FKey Direct[5] = { EKeys::F1, EKeys::F2, EKeys::F3, EKeys::F4, EKeys::F5 };
		for (int32 i = 0; i < 5; ++i) { if (PC->WasInputKeyJustPressed(Direct[i])) { bCineCycled = false; SetMode(static_cast<EA9CameraMode>(i)); } }
		if (CVarKey.GetValueOnGameThread() != 0 && PC->WasInputKeyJustPressed(ChosenKey()) && Pilot->GetControlMode() != EAstronautControlMode::Panel) { HandleCycleRequest(); }
		if (PC->WasInputKeyJustPressed(EKeys::F7)) { bCineCycled = false; SetMode(EA9CameraMode::Landing); }
		if (PC->WasInputKeyJustPressed(EKeys::F6) && !AA9ExpeditionController::IsExternalMission(World))
		{
			SetMode(EA9CameraMode::Cockpit, true);
			if (UHullCameraDirectorComponent* D = Craft->FindComponentByClass<UHullCameraDirectorComponent>()) { D->CycleCamera(); }
		}
	}
	if (Mode == EA9CameraMode::Cockpit && Blend >= 1.f) { return; }

	// Görev geçişi oyuncuyu geçersiz bir kamerada bırakmaz.
	const UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>();
	const bool bLost = !Rig || (Mode == EA9CameraMode::Landing && Story && Story->IsOrbitActive()) || AA9ExpeditionController::IsExternalMission(World) || (Story && (Story->GetPhase() == EA9StoryPhase::Boot || (Story->GetPhase() == EA9StoryPhase::Flashback && !(Cine && Cine->IsBusy()) && Mode != EA9CameraMode::Window)));
	if (bLost || Pilot->GetControlMode() == EAstronautControlMode::Panel)
	{
		From = Mode;
		Mode = EA9CameraMode::Cockpit;
		Announce();
		if (!bCine) { LeaveToPilot(); }
		Blend = 1.f;
		return;
	}
	if (bMenu) { return; }
	if (!bCine) { ReadInput(Dt); }
	Swoop = FMath::Min(Swoop + Dt / 1.1f, 1.f);

	FPov P = Compute(Mode, Dt);
	if (Blend < 1.f)
	{
		Blend = FMath::Min(Blend + Dt / 0.6f, 1.f);
		const FPov A = Compute(From, 0.f);
		const float E = Ease(Blend);
		P.Loc = FMath::Lerp(A.Loc, P.Loc, static_cast<double>(E));
		P.Rot = FQuat::Slerp(A.Rot, P.Rot, E);
		P.Fov = FMath::Lerp(A.Fov, P.Fov, E);
	}
	Rig->SetActorLocationAndRotation(P.Loc, P.Rot);
	Rig->GetCameraComponent()->SetFieldOfView(P.Fov);
	if (Mode == EA9CameraMode::Cockpit && Blend >= 1.f && !bCine) { LeaveToPilot(); }
}

FString UA9CameraManager::DebugState() const
{
	int32 Rigs = 0;
	if (UWorld* World = GetWorld()) { for (TActorIterator<ACameraActor> It(World); It; ++It) { ++Rigs; } }
	const FVector L = Craft.IsValid() ? Craft->GetActorLocation() : FVector::ZeroVector;
	const FRotator R = Craft.IsValid() ? Craft->GetActorRotation() : FRotator::ZeroRotator;
	return FString::Printf(TEXT("mod=%s gorus=%s uzaklik=%.1f m yaw=%.0f pitch=%.0f kamera_aktoru=%d sekans=%s arac=(%.0f %.0f %.0f) yon=(%.2f %.2f %.2f)"), ModeName(Mode), OwnsView() ? TEXT("yonetici") : TEXT("pilot/diger"),
		Distance * 0.01f, Yaw, Pitch, Rigs, *GetMissionSequence(), L.X, L.Y, L.Z, R.Pitch, R.Yaw, R.Roll);
}
