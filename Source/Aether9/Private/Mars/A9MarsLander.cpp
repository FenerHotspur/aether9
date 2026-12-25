// A9MarsLander.cpp

#include "Mars/A9MarsLander.h"
#include "Player/AstronautPawn.h"
#include "Gamepad/A9PadGuide.h"
#include "Cinematics/A9CinematicDirector.h"
#include "Cinematics/A9FilmSubsystem.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Audio/A9PlanetAir.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "Drone/A9MarsGround.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Gamepad/A9Gamepad.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Mars/A9MarsCockpit.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundWave.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9Tablet.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9MarsLander, Log, All);

namespace
{
	constexpr double LegOut = 6.04;                         // ayak merkezden, m (Tools/a9_mhlv_mesh.py)
	constexpr int32 MostPuffs = 150;
	const FVector CabinAt(40.0, 0.0, 600.0);               // kabin tabanı, araç ekseninde cm
	const FVector2D PadSpot(-128.0, 74.0);               // yerleşimin pisti, m (A9MarsGround)

	FAutoConsoleCommandWithWorldAndArgs CmdLander(TEXT("a9.Inis9"), TEXT("Mars inişi: ac | durum | kapat"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (!World) { return; }
			AA9MarsLander* L = nullptr;
			for (TActorIterator<AA9MarsLander> It(World); It; ++It) { if (It->IsOpen()) { L = *It; } }
			if (!L && Args.Num() && Args[0] == TEXT("ac")) { L = AA9MarsLander::Open(World); }
			UE_LOG(LogA9MarsLander, Display, TEXT("[A9] MARSINIS %s"), L ? *L->Debug(Args) : TEXT("kapali"));
		}));
}

AA9MarsLander::AA9MarsLander()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
}

AA9MarsLander* AA9MarsLander::Open(UWorld* World)
{
	if (!World || !World->GetFirstPlayerController()) { return nullptr; }
	AA9MarsLander* L = World->SpawnActor<AA9MarsLander>();
	if (L && !L->Setup()) { L->Destroy(); return nullptr; }
	return L;
}

double AA9MarsLander::GroundAt(double X, double Y) const { return Mars ? (Mars->OnGround(X * 100.0, Y * 100.0).Z - Origin.Z) * 0.01 : 0.0; }

double AA9MarsLander::SlopeAt(const FVector& P, FVector* OutUp, double* OutZ) const
{
	// Dört ayağın altındaki zemin: eğim iki köşegenden, oturma yüksekliği en yüksek üç ayaktan.
	double Z[4];
	FVector Q[4];
	for (int32 k = 0; k < 4; ++k) { const FVector D = FRotator(0.0, S.Yaw + 45.0 + 90.0 * k, 0.0).Vector() * LegOut; Z[k] = GroundAt(P.X + D.X, P.Y + D.Y); Q[k] = FVector(D.X, D.Y, Z[k]); }
	FVector N = FVector::CrossProduct(Q[2] - Q[0], Q[3] - Q[1]).GetSafeNormal();
	if (N.Z < 0.0) { N = -N; }
	if (OutUp) { *OutUp = N; }
	if (OutZ) { *OutZ = FMath::Max((Z[0] + Z[2]) * 0.5, (Z[1] + Z[3]) * 0.5); }
	return FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(N.Z, -1.0, 1.0)));
}

bool AA9MarsLander::Setup()
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (UA9CinematicDirector* Film = GetWorld()->GetSubsystem<UA9CinematicDirector>()) { Film->Stop(TEXT("başka kamera açıldı")); }      // süren sekans görüşü geri almasın
	Before = PC->GetViewTarget();
	Mars = GetWorld()->SpawnActor<AA9MarsGround>();
	if (!Mars || !Mars->Begin()) { if (Mars) { Mars->Destroy(); Mars = nullptr; } return false; }
	Mars->ShowLander(false);
	Mars->SetSun(27.0, 60.0, 0.16);
	Origin = Mars->OnGround(0.0, 0.0);
	const FVector Target(PadSpot.X, PadSpot.Y, GroundAt(PadSpot.X, PadSpot.Y));
	// Yaklaşma yönü: yolun altındaki arazi en çok nerede uzaksa oradan.
	double Best = -1.0e9, From = 0.0;
	for (int32 k = 0; k < 24; ++k)
	{
		const FVector D = FRotator(0.0, k * 15.0, 0.0).Vector();
		double Room = 1.0e9;
		for (int32 i = 1; i <= 14; ++i) { const double R = 4200.0 * i / 14.0, Path = Target.Z + 45.0 + 2355.0 * FMath::Pow(i / 14.0, 1.12); Room = FMath::Min(Room, (Path - GroundAt(Target.X + D.X * R, Target.Y + D.Y * R)) / FMath::Max(60.0, Path - Target.Z)); }
		if (Room > Best) { Best = Room; From = k * 15.0; }
	}
	S = A9MarsLanding::Fresh(Target, Target + FRotator(0.0, From, 0.0).Vector() * 4200.0 + FVector(0, 0, 2400.0));
	S.Mode = A9MarsLanding::EMode::Autopilot;

	auto Part = [&](const TCHAR* Path, bool bShadow) -> UStaticMeshComponent*
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9MarsLander, Error, TEXT("[A9] EKSIK VARLIK: %s"), Path); return nullptr; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetStaticMesh(M);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(bShadow);
		C->SetupAttachment(Root);
		C->RegisterComponent();
		return C;
	};
	Hull = Part(TEXT("/Game/Aether9/Mars/Meshes/SM_MU_Mhlv.SM_MU_Mhlv"), true);
	if (!Hull) { Mars->Destroy(); Mars = nullptr; return false; }
	for (int32 k = 0; k < Hull->GetNumMaterials(); ++k) { Mars->Light(Hull->CreateDynamicMaterialInstance(k)); }
	for (int32 k = 0; k < 4; ++k)
	{
		UStaticMeshComponent* F = Part(TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_AlevVakum.SM_EX_AlevVakum"), false);
		if (!F) { continue; }
		F->SetRelativeLocation(FRotator(0.0, 90.0 * k, 0.0).Vector() * 104.0 + FVector(0, 0, 70.0));
		Flames.Add(F);
		FlameMat.Add(F->CreateDynamicMaterialInstance(0));
	}
	if (UStaticMesh* Card = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")))
	{
		Cloud = NewObject<UInstancedStaticMeshComponent>(this);
		Cloud->SetStaticMesh(Card);
		Cloud->SetMobility(EComponentMobility::Movable);
		Cloud->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Cloud->SetCastShadow(false);
		Cloud->SetNumCustomDataFloats(2);
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Mars/Materials/M_MR_Toz.M_MR_Toz"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { CloudMat = UMaterialInstanceDynamic::Create(M, this); Cloud->SetMaterial(0, CloudMat); Mars->Light(CloudMat); }
		Cloud->RegisterComponent();
	}

	Cabin = NewObject<UA9MarsCockpit>(this);
	Cabin->SetupAttachment(Root);
	Cabin->SetRelativeLocation(CabinAt);
	Cabin->RegisterComponent();
	if (!Cabin->Build([this](UMaterialInstanceDynamic* D) { Mars->Light(D); })) { Cabin->DestroyComponent(); Cabin = nullptr; }

	Eye = GetWorld()->SpawnActor<ACameraActor>();
	Eye->Tags.Add(TEXT("A9Goz"));      // yardım imleci bu kameradan bakarken gizlenir
	UCameraComponent* C = Eye->GetCameraComponent();
	C->bConstrainAspectRatio = false;
	if (Before.IsValid()) { if (const UCameraComponent* Old = Before->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Old->PostProcessSettings; } }
	FPostProcessSettings& PP = C->PostProcessSettings;
	PP.WeightedBlendables.Array.Reset();
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = true;
	PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = 13.4f;
	PP.AutoExposureBias = 0.f;
	Eye->Tags.AddUnique(AAstronautPawn::AwayTag);
	Eye->Tags.AddUnique(TEXT("A9ViewTusu"));      // burada View ve Tab sahnenindir, tablet açmaz
	PC->SetViewTargetWithBlend(Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black); }
	Hud = CreateWidget<UA9MarsLanderHud>(PC, UA9MarsLanderHud::StaticClass());
	if (Hud) { Hud->Of = this; Hud->SetVisibility(ESlateVisibility::HitTestInvisible); Hud->AddToViewport(12); }
	Motor = NewObject<UAudioComponent>(this);
	if (USoundWave* W = LoadObject<USoundWave>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_InisMotoru.SW_A9_InisMotoru"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { W->bLooping = true; Motor->SetSound(W); }
	Motor->SetupAttachment(Root);
	Motor->bAutoActivate = false;
	Motor->bAllowSpatialization = false;
	Motor->RegisterComponent();
	Motor->FadeIn(1.f, 0.6f);
	bOpen = true;
	Eye0 = Cabin ? 3 : 2;
	Swing = 0.0;
	++A9LunarMemory::Get().Base.MarsLanding.Tries;
	Floor = GroundAt(S.P.X, S.P.Y);
	Tell(Aether9CVars::IsEasyMode() ? TEXT("W A S D: Move the landing mark") : TEXT("P: Fly it yourself"), 14.f);
	Pose(0.f);
	UE_LOG(LogA9MarsLander, Display, TEXT("[A9] MARSINIS açıldı: yön %.0f, açıklık %.2f, işaret (%.0f %.0f %.1f)"), From, Best, Target.X, Target.Y, Target.Z);
	return true;
}

void AA9MarsLander::Close()
{
	if (!bOpen) { return; }
	bOpen = false;
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.7f, FLinearColor::Black); }
	}
	A9LunarMemory::Save();
	Destroy();
}

void AA9MarsLander::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Hud) { Hud->RemoveFromParent(); Hud = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	if (Mars) { Mars->Destroy(); Mars = nullptr; }
	Super::EndPlay(Reason);
}

void AA9MarsLander::Sound(const TCHAR* Path, float Volume, float Pitch) const
{
	if (USoundBase* W = LoadObject<USoundBase>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, W, Volume, Pitch); }
}

bool AA9MarsLander::Sees(const FVector& Metres) const
{
	if (Eye0 != 3 || !Eye) { return true; }
	return UA9MarsCockpit::ThroughGlass(GetActorQuat().UnrotateVector((ToCm(Metres) - Eye->GetActorLocation()).GetSafeNormal()));
}

bool AA9MarsLander::Project(const FVector& Metres, FVector2D& Out) const
{
	if (!Eye) { return false; }
	const FVector V = Eye->GetActorTransform().InverseTransformPositionNoScale(ToCm(Metres));
	const double T = FMath::Tan(FMath::DegreesToRadians(Eye->GetCameraComponent()->FieldOfView * 0.5));
	if (V.X <= 1.0) { return false; }
	Out = FVector2D(V.Y / V.X / T, -V.Z / V.X / T);
	return true;
}

void AA9MarsLander::Keys(float Dt, A9MarsLanding::FInput& In)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return 1.0; } } return 0.0; };
	auto Axis = [PC](const FKey& K) { const double V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.08 ? V : 0.0; };
	if (Since > 0.6f && Hit({ EKeys::BackSpace, EKeys::Gamepad_Special_Left })) { Close(); return; }
	if (Over != A9MarsLanding::EEnd::None)
	{
		if (After > 3.f && Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom, EKeys::Q, EKeys::Gamepad_FaceButton_Right })) { Close(); }
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("MarsDown"), {
				{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), TEXT("Continue"), After > 3.f } }, 2);
		}
		return;
	}
	In.Tilt = FVector2D(Held({ EKeys::W, EKeys::Up }) - Held({ EKeys::S, EKeys::Down }) + Axis(EKeys::Gamepad_LeftY), Held({ EKeys::D, EKeys::Right }) - Held({ EKeys::A, EKeys::Left }) + Axis(EKeys::Gamepad_LeftX));
	// Ay iniş aracıyla aynı: X sol, B sağ; RT artırır, LT azaltır, bırakınca kalır.
	In.Turn = Held({ EKeys::E, EKeys::Gamepad_FaceButton_Right }) - Held({ EKeys::Q, EKeys::Gamepad_FaceButton_Left });
	In.Gas = Held({ EKeys::LeftShift }) - Held({ EKeys::LeftControl }) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis);
	if (TestLeft > 0.f) { TestLeft -= Dt; In = TestIn; }
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, TEXT("MarsLanding"), {
			{ { EKeys::Gamepad_RightTriggerAxis, EKeys::Gamepad_LeftTriggerAxis }, TEXT("SHIFT / CTRL"), TEXT("More / less thrust") },
			{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Tilt") },
			{ { EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Right }, TEXT("Q / E"), TEXT("Turn left / right") },
			{ { EKeys::Gamepad_DPad_Right }, TEXT("P"), S.Mode == A9MarsLanding::EMode::Autopilot ? TEXT("Fly it yourself") : TEXT("Autopilot") },
			{ { EKeys::Gamepad_FaceButton_Top }, TEXT("TAB"), TEXT("Change view") },
			{ { EKeys::Gamepad_DPad_Up }, TEXT("F"), GuardLeft > 0.f ? TEXT("Press again to abort") : TEXT("Abort") } }, 2);
	}
	if (S.Mode != A9MarsLanding::EMode::Abort && Hit({ EKeys::P, EKeys::Gamepad_DPad_Right }))
	{
		if (S.Mode == A9MarsLanding::EMode::Autopilot) { S.Mode = Aether9CVars::IsSimpleMode() || Aether9CVars::IsEasyMode() ? A9MarsLanding::EMode::Rate : A9MarsLanding::EMode::Hands; S.Sink = FMath::Clamp(-S.V.Z, 0.0, 60.0); S.Lever = S.Throttle; Tell(S.Mode == A9MarsLanding::EMode::Rate ? TEXT("SHIFT: Slower descent      CTRL: Faster descent") : TEXT("SHIFT: More thrust      CTRL: Less thrust"), 10.f); }
		else { S.Mode = A9MarsLanding::EMode::Autopilot; S.Target = FVector(Fall.X, Fall.Y, GroundAt(Fall.X, Fall.Y)); Tell(TEXT("Autopilot has the ship"), 5.f); }
		Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.6f);
	}
	if (Hit({ EKeys::Tab, EKeys::V, EKeys::Gamepad_FaceButton_Top }))
	{
		Eye0 = (Eye0 + 1) % (Cabin ? 4 : 3);
		Swing = 0.0; Tip = -8.0;
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
	}
	if (Cabin && Hit({ EKeys::L, EKeys::Gamepad_DPad_Down })) { Cabin->NextLight(); Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.6f); }
	// Vazgeçme iki adımdır: ilk basış kapağı açar, dört saniye içindeki ikincisi düğmeye basar.
	GuardLeft -= Dt;
	if (S.Mode != A9MarsLanding::EMode::Abort && Hit({ EKeys::F, EKeys::Gamepad_DPad_Up }))
	{
		if (GuardLeft > 0.f) { S.Mode = A9MarsLanding::EMode::Abort; GuardLeft = 1000.f; Tell(TEXT("Abort. Full thrust, climbing away"), 8.f); A9Gamepad::Kick(this, 0.6f, 0.5f); }
		else { GuardLeft = 4.f; Tell(TEXT("F: Press again to abort the landing"), 4.f); }
		Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.8f);
	}
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	Swing = FRotator::NormalizeAxis(Swing + MX * 1.2 + Axis(EKeys::Gamepad_RightX) * 70.0 * Dt);
	Tip = FMath::Clamp(Tip + MY * 0.9 + Axis(EKeys::Gamepad_RightY) * 45.0 * Dt, -55.0, 20.0);
}

void AA9MarsLander::Pose(float Dt)
{
	const FQuat Turn = FQuat::FindBetweenNormals(FVector::UpVector, S.Up) * FRotator(0.0, S.Yaw, 0.0).Quaternion();
	SetActorLocationAndRotation(ToCm(S.P), Turn);
	const float Fire = Over == A9MarsLanding::EEnd::None ? static_cast<float>(S.Throttle) : 0.f, Clock = GetWorld()->GetTimeSeconds();
	for (int32 k = 0; k < Flames.Num(); ++k)
	{
		// Mars'ta hava Dünya'nınkinin yüzde biri: alev boşluktaki gibi açılır, kenarı soluktur.
		Flames[k]->SetVisibility(Fire > 0.01f);
		Flames[k]->SetRelativeScale3D(FVector(0.58, 0.58, 0.34 + 0.34 * Fire));
		if (FlameMat.IsValidIndex(k) && FlameMat[k]) { FlameMat[k]->SetScalarParameterValue(TEXT("Saat"), FMath::Fmod(Clock, 500.f) + k * 3.1f); FlameMat[k]->SetScalarParameterValue(TEXT("Guc"), 0.9f * Fire); FlameMat[k]->SetVectorParameterValue(TEXT("Renk"), FLinearColor(0.50f, 0.52f, 1.f)); }
	}
	if (Hull && Hull->IsVisible() == (Eye0 == 3)) { Hull->SetVisibility(Eye0 != 3); }
	if (Cabin) { Cabin->Show(Eye0 == 3); }
	if (!Eye) { return; }
	UCameraComponent* C = Eye->GetCameraComponent();
	const FTransform Ship = GetActorTransform();
	const double Shake = Fire * 0.05, T = Clock;
	if (Eye0 == 0)
	{
		// Alt kamera: iki motorun arasından dışa kayık, aşağı bakar.
		const FVector At = Ship.TransformPositionNoScale(FVector(338, 0, 178));
		Eye->SetActorLocationAndRotation(At, Turn * FQuat(FRotator(-86.0 + Shake * FMath::Sin(T * 61.0), Shake * FMath::Sin(T * 47.0), 0.0)));
		C->SetFieldOfView(84.f);
	}
	else if (Eye0 == 1)
	{
		const FVector At = Ship.TransformPositionNoScale(FVector(262, 0, 838));
		Eye->SetActorLocationAndRotation(At, Turn * FQuat(FRotator(FMath::Clamp(Tip, -50.0, 15.0) - 20.0 + Shake * FMath::Sin(T * 61.0), FMath::Clamp(Swing, -70.0, 70.0) + Shake * FMath::Sin(T * 47.0), 0.0)));
		C->SetFieldOfView(80.f);
	}
	else if (Eye0 == 3)
	{
		// Pilotun gözü: omuzdan bakış, başı biraz öne gelir. Motor kabini hafifçe titretir.
		const double Yaw = FMath::Clamp(Swing, -115.0, 115.0), Pitch = FMath::Clamp(Tip, -62.0, 40.0);
		const FVector Lean(6.0 * FMath::Cos(FMath::DegreesToRadians(Yaw)), 6.0 * FMath::Sin(FMath::DegreesToRadians(Yaw)), 0.12 * Shake * FMath::Sin(T * 53.0));
		Eye->SetActorLocationAndRotation(Ship.TransformPositionNoScale(CabinAt + UA9MarsCockpit::EyeAt + Lean), Turn * FQuat(FRotator(Pitch + Shake * FMath::Sin(T * 61.0), Yaw + Shake * FMath::Sin(T * 47.0), 0.0)));
		C->SetFieldOfView(80.f);
	}
	else
	{
		const double Far = 2300.0;
		const FVector Mid0 = ToCm(S.P) + FVector(0, 0, 430);
		FVector At = Mid0 - FRotator(FMath::Clamp(Tip, -55.0, 12.0), S.Yaw + 38.0 + Swing, 0.0).Vector() * Far;
		At.Z = FMath::Max(At.Z, Mars ? Mars->OnGround(At.X - Mars->GetActorLocation().X, At.Y - Mars->GetActorLocation().Y).Z + 120.0 : At.Z);
		Eye->SetActorLocationAndRotation(At, (Mid0 - At).Rotation());
		C->SetFieldOfView(54.f);
	}
}

void AA9MarsLander::Dust(float Dt)
{
	if (!Cloud) { return; }
	// Alev yere çarpınca toz yatay savrulur; ince havada çabuk durur ve yavaş çöker. Etki 60 m'den başlar, 25 m'den sonra belirgin.
	const double H = Height(), Blow = Over == A9MarsLanding::EEnd::None ? FMath::Clamp((62.0 - H) / 45.0, 0.0, 1.0) * FMath::Min(1.0, S.Throttle * 2.8) : 0.0;
	Spawn += Blow * 46.0 * Dt;
	while (Spawn >= 1.0)
	{
		Spawn -= 1.0;
		if (Puffs.Num() >= MostPuffs) { continue; }
		const double A = FMath::FRand() * UE_DOUBLE_TWO_PI, R = FMath::FRandRange(1.0, 7.0);
		const FVector D(FMath::Cos(A), FMath::Sin(A), 0.0);
		const FVector2D At(S.P.X + D.X * R, S.P.Y + D.Y * R);
		FPuff Q;
		Q.P = FVector(At.X, At.Y, GroundAt(At.X, At.Y) + 0.4);
		Q.V = D * FMath::FRandRange(14.0, 34.0) * (0.5 + 0.5 * Blow) + FVector(0, 0, FMath::FRandRange(0.6, 4.2));
		Q.Life = FMath::FRandRange(3.5f, 9.0f);
		Q.Size = FMath::FRandRange(2.4f, 5.0f);
		Q.Seed = FMath::FRand();
		Q.Thick = static_cast<float>(FMath::FRandRange(0.35, 0.8) * Blow);
		Puffs.Add(Q);
	}
	const FVector Look = Eye ? Eye->GetActorLocation() : FVector::ZeroVector, Drift(3.0, 1.0, 0.0);
	for (int32 k = Puffs.Num() - 1; k >= 0; --k)
	{
		FPuff& Q = Puffs[k];
		Q.Age += Dt;
		if (Q.Age > Q.Life) { Puffs.RemoveAtSwap(k); continue; }
		Q.V += (Drift - Q.V) * FMath::Min(1.0, 0.75 * Dt) + FVector(0, 0, -0.35 * Dt);
		Q.P += Q.V * Dt;
	}
	while (Cloud->GetInstanceCount() < Puffs.Num()) { Cloud->AddInstance(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), true); }
	for (int32 k = 0; k < Cloud->GetInstanceCount(); ++k)
	{
		if (k >= Puffs.Num()) { Cloud->UpdateInstanceTransform(k, FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), true, false, true); continue; }
		const FPuff& Q = Puffs[k];
		const FVector At = ToCm(Q.P), To = (Look - At).GetSafeNormal();
		const double Size = Q.Size * (1.0 + 1.5 * Q.Age);
		Cloud->UpdateInstanceTransform(k, FTransform(FRotationMatrix::MakeFromZX(To, FVector::UpVector).ToQuat(), At, FVector(Size)), true, false, true);
		Cloud->SetCustomDataValue(k, 0, Q.Seed, false);
		Cloud->SetCustomDataValue(k, 1, Q.Thick * FMath::Min(1.f, Q.Age * 2.5f) * FMath::Square(1.f - Q.Age / Q.Life), false);
	}
	Cloud->MarkRenderStateDirty();
	if (CloudMat) { CloudMat->SetScalarParameterValue(TEXT("Saat"), FMath::Fmod(GetWorld()->GetTimeSeconds(), 500.f)); }
}

void AA9MarsLander::Touch()
{
	HitDown = -S.V.Z;
	HitSlide = S.V.Size2D();
	const double Lean = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(S.Up.Z, -1.0, 1.0)));
	Slope = SlopeAt(S.P, &RestUp, &RestZ);
	Over = A9MarsLanding::Judge(HitDown, HitSlide, Lean, Slope);
	if (Over == A9MarsLanding::EEnd::Lost) { UA9PadGuide::Trouble(TEXT("MarsLanding")); }
	S.V = FVector::ZeroVector;
	After = 0.f;
	Motor->FadeOut(0.5f, 0.f);
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	FA9MarsLandingRecord& R = B.MarsLanding;
	Sound(Over == A9MarsLanding::EEnd::Lost ? TEXT("/Game/_Project/Audio/A9/SW_A9_Kaza") : TEXT("/Game/_Project/Audio/A9/SW_A9_Temas"), 0.9f);
	A9Gamepad::Kick(this, Over == A9MarsLanding::EEnd::Safe ? 0.4f : 1.f, 0.4f);
	if (Over == A9MarsLanding::EEnd::Safe)
	{
		if (R.Good++ == 0) { B.Science += 5.f; }
		const float M = static_cast<float>(FVector::Dist2D(S.P, FVector(PadSpot.X, PadSpot.Y, 0.0)));
		if (R.BestMiss < 0.f || M < R.BestMiss) { R.BestMiss = M; }
		R.BestFuel = FMath::Max(R.BestFuel, static_cast<float>(S.Fuel));
	}
	const TCHAR* Word = Over == A9MarsLanding::EEnd::Safe ? TEXT("Landed on Mars") : Over == A9MarsLanding::EEnd::Hard ? TEXT("Hard landing. The legs are damaged") : TEXT("The ship is lost");
	Tell(TEXT("E: Leave the simulator"), 600.f);
	UA9TabletSubsystem::Heard(this, TEXT("NOTE"), Word);
	A9LunarMemory::Save();
	UE_LOG(LogA9MarsLander, Display, TEXT("[A9] MARSINIS bitti: %d, düşey %.2f, yatay %.2f, eğim %.1f, zemin %.1f, işarete %.1f m, yakıt %.0f"), static_cast<int32>(Over), HitDown, HitSlide, Lean, Slope, Miss(), S.Fuel);
}

float AA9MarsLander::Tension() const
{
	if (!bOpen || Over != A9MarsLanding::EEnd::None) { return 0.f; }
	const double Near = FMath::Clamp((900.0 - Height()) / 900.0, 0.0, 1.0), Dry = FMath::Clamp((0.22 - S.Fuel / A9MarsLanding::Tank) / 0.17, 0.0, 1.0);
	return static_cast<float>(FMath::Min(1.0, 0.12 + 0.48 * Near + 0.45 * Dry));
}

void AA9MarsLander::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bOpen) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	const bool bMenu = Menu && Menu->IsMenuOpen();
	if (Hud) { Hud->SetVisibility(bMenu ? ESlateVisibility::Hidden : ESlateVisibility::HitTestInvisible); }
	if (bMenu) { return; }
	Since += Dt;
	SaidLeft -= Dt;
	if (SaidLeft <= 0.f) { Said.Reset(); }
	A9MarsLanding::FInput In;
	Keys(Dt, In);
	if (!bOpen) { return; }
	if (Over == A9MarsLanding::EEnd::None)
	{
		Floor = GroundAt(S.P.X, S.P.Y);
		const double Gust = 0.6 * FMath::Sin(S.Clock * 0.23) + 0.4 * FMath::Sin(S.Clock * 0.61 + 1.7);
		Now = In;
		Wind = FVector(5.0 + 3.0 * Gust, 2.0 + 1.5 * FMath::Sin(S.Clock * 0.37), 0.0);
		const int32 N = FMath::Clamp(FMath::CeilToInt32(Dt / 0.02), 1, 6);
		for (int32 i = 0; i < N; ++i) { A9MarsLanding::Step(S, In, Floor, Wind, Dt / N); }
		Think -= Dt;
		if (Think <= 0.0)
		{
			Think = 0.15;
			if (S.Mode == A9MarsLanding::EMode::Autopilot) { S.Target.Z = GroundAt(S.Target.X, S.Target.Y); }
			// Kendi yolunun değeceği yer: şimdiki itkiyle, en çok 90 saniye.
			const FVector A = S.Up * (S.Throttle * A9MarsLanding::MaxThrust / S.Mass()) - FVector(0, 0, A9MarsLanding::Gravity);
			FVector P = S.P, V = S.V;
			for (int32 i = 0; i < 180 && P.Z > Floor; ++i) { V += A * 0.5; if (V.Z > 0.0 && i > 20) { break; } P += V * 0.5; }
			Fall = FVector(P.X, P.Y, GroundAt(P.X, P.Y));
			Slope = Height() < 400.0 ? SlopeAt(S.Mode == A9MarsLanding::EMode::Autopilot ? S.Target : FVector(S.P.X, S.P.Y, 0.0)) : 0.0;
		}
		double Rest = Floor;
		if (Height() < 6.0) { SlopeAt(S.P, nullptr, &Rest); }
		if (S.P.Z <= Rest) { S.P.Z = Rest; Touch(); }
		if (S.Mode == A9MarsLanding::EMode::Abort && S.V.Z > 15.0 && Height() > 120.0 && Over == A9MarsLanding::EEnd::None) { Over = A9MarsLanding::EEnd::Aborted; After = 0.f; Tell(TEXT("E: Leave the simulator"), 600.f); A9LunarMemory::Save(); UE_LOG(LogA9MarsLander, Display, TEXT("[A9] MARSINIS vazgeçildi: %.0f m, %.1f m/s yukarı"), Height(), S.V.Z); }
		if (S.P.Size2D() > 8600.0 || S.P.Z > 9000.0) { Tell(TEXT("Outside the training area"), 5.f); Over = A9MarsLanding::EEnd::Lost; After = 0.f; Motor->FadeOut(0.5f, 0.f); }
	}
	else if (Over == A9MarsLanding::EEnd::Aborted)
	{
		After += Dt;
		if (S.P.Z < 6000.0) { A9MarsLanding::Step(S, A9MarsLanding::FInput(), Floor, Wind, Dt); }
	}
	else
	{
		// Yerde: ayaklar zemine oturur, gövde zeminin eğimini alır. Kaybedilen araç yana yatar.
		After += Dt;
		if (Over == A9MarsLanding::EEnd::Safe && After >= 4.f && After - Dt < 4.f) { UA9FilmSubsystem::PlayOnce(GetWorld(), 14); }      // "Touchdown"
		if (Over == A9MarsLanding::EEnd::Safe && After >= 16.f && After - Dt < 16.f) { UA9FilmSubsystem::PlayOnce(GetWorld(), 17); }    // "Red Ground"
		const FVector Side = FRotator(0.0, S.Yaw + 70.0, 0.0).Vector();
		const FVector Want = Over == A9MarsLanding::EEnd::Lost ? (RestUp + Side * 1.1).GetSafeNormal() : RestUp;
		S.Up = FMath::VInterpTo(S.Up, Want, Dt, Over == A9MarsLanding::EEnd::Lost ? 0.9f : 3.f).GetSafeNormal();
		S.P.Z = FMath::FInterpTo(S.P.Z, RestZ - (Over == A9MarsLanding::EEnd::Hard ? 0.35 : 0.06), static_cast<double>(Dt), 4.0);
	}
	// Kabinde ses gövdeden gelir ve toktur; dışarıda ince karbondioksit tizleri yutar, uzaklaştıkça daha çok.
	if (Motor)
	{
		Motor->SetLowPassFilterEnabled(true);
		Motor->SetLowPassFilterFrequency(Eye0 == 3 || !Eye ? 5200.f : A9PlanetAir::Ceiling(A9PlanetAir::EWorld::Mars, FVector::Dist(Eye->GetActorLocation(), GetActorLocation()) * 0.01));
	}
	if (Motor && Motor->IsPlaying() && Over == A9MarsLanding::EEnd::None) { Motor->SetPitchMultiplier(0.72f + 0.32f * static_cast<float>(S.Throttle)); Motor->SetVolumeMultiplier((Eye0 == 2 ? 0.35f : Eye0 == 3 ? 0.6f : 0.75f) * (0.35f + 0.65f * static_cast<float>(S.Throttle))); }
	Pose(Dt);
	Dust(Dt);
	if (Cabin && Eye0 == 3)
	{
		FA9MarsPanel P;
		P.S = S; P.In = Over == A9MarsLanding::EEnd::None ? Now : A9MarsLanding::FInput(); P.Wind = Wind; P.Fall = S.Mode == A9MarsLanding::EMode::Autopilot ? S.Target : Fall;
		P.Agl = FMath::Max(0.0, Height()); P.Slope = Slope; P.bDust = Puffs.Num() > 8;
		P.bDown = Over != A9MarsLanding::EEnd::None && Over != A9MarsLanding::EEnd::Aborted;
		P.bGuard = GuardLeft > 0.f; P.bAbort = S.Mode == A9MarsLanding::EMode::Abort;
		P.bFast = !P.bDown && S.Mode != A9MarsLanding::EMode::Autopilot && P.Agl < 700.0 && -S.V.Z > FMath::Max(2.5, 0.85 * FMath::Sqrt(8.0 * P.Agl));
		P.Turning = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(LastUp, S.Up), -1.0, 1.0))) / FMath::Max(0.001f, Dt) + FMath::Abs(P.In.Turn) * 14.0;
		Cabin->Work(Dt, P, GetActorQuat(), [this](double X, double Y) { return GroundAt(X, Y); });
	}
	LastUp = S.Up;
	if (Hud) { Hud->Redraw(); }
}

FString AA9MarsLander::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	auto F = [&Args](int32 i) { return Args.IsValidIndex(i) ? FCString::Atod(*Args[i]) : 0.0; };
	if (A == TEXT("gor")) { Eye0 = FMath::Clamp(static_cast<int32>(F(1)), 0, Cabin ? 3 : 2); Swing = 0.0; Tip = -8.0; }
	else if (A == TEXT("bak")) { Swing = F(1); Tip = F(2); }
	else if (A == TEXT("kip")) { S.Mode = static_cast<A9MarsLanding::EMode>(FMath::Clamp(static_cast<int32>(F(1)), 0, 2)); S.Sink = FMath::Clamp(-S.V.Z, 0.0, 60.0); S.Lever = S.Throttle; }
	else if (A == TEXT("it")) { TestIn.Tilt = FVector2D(F(1), F(2)); TestIn.Gas = F(3); TestLeft = static_cast<float>(F(4)); }
	else if (A == TEXT("vazgec")) { S.Mode = A9MarsLanding::EMode::Abort; GuardLeft = 1000.f; }
	else if (A == TEXT("lamba")) { if (Cabin) { Cabin->NextLight(); } }
	else if (A == TEXT("isaret")) { S.Target = FVector(F(1), F(2), GroundAt(F(1), F(2))); }
	else if (A == TEXT("git")) { S.P = S.Target + FVector(0, 0, F(1)); S.V = FVector(0, 0, -5.0); S.Up = FVector::UpVector; S.Throttle = 0.3; }
	else if (A == TEXT("kapat")) { Close(); return TEXT("kapandi"); }
	return FString::Printf(TEXT("t=%.0f irt=%.1f v=(%.1f %.1f %.1f) gaz=%.2f yakit=%.0f kip=%d işarete=%.1f egim=%.1f son=%d yetişmiyor=%d toz=%d"), S.Clock, Height(), S.V.X, S.V.Y, S.V.Z, S.Throttle, S.Fuel, static_cast<int32>(S.Mode), Miss(), Slope, static_cast<int32>(Over), S.bShort ? 1 : 0, Puffs.Num());
}
