// A9SoyuzCabin.cpp

#include "Historic/A9SoyuzCabin.h"

#include "Audio/A9AcousticsSubsystem.h"
#include "Camera/CameraActor.h"
#include "Core/Aether9CVars.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Gamepad/A9Gamepad.h"
#include "Gamepad/A9PadGuide.h"
#include "HAL/IConsoleManager.h"
#include "ImageUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/Paths.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Player/AstronautPawn.h"
#include "Rendering/DrawElements.h"
#include "Sound/SoundWave.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9Tablet.h"
#include "UI/A9Type.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Soyuz, Log, All);

namespace
{
	// Belge/yerlesim.json (Tools/a9_sz_mesh.py)
	const FVector SzEye(50.0, -54.0, 34.0), SzWheel(168.0, 0.0, 0.0), SzHatch(184.0, 0.0, 0.0), SzGlobe(121.2, 29.5, -1.0), SzValve(100.21, -57.94, -5.38), SzPanelN(-0.995, 0.0, 0.0995);
	enum ESzNeedle { NCabin, NOrbital, NOxygen, NHour, NMinute, NSecond, NLoad, NHeight, NCount };
	const FVector SzDial[NCount] = { { 118.7, -36, -1 }, { 117.0, -36, -18 }, { 117.0, -22.5, -18 }, { 118.7, -21.5, -1 }, { 118.55, -21.5, -1 }, { 118.4, -21.5, -1 }, { 117.0, 22.5, -18 }, { 117.0, 36, -18 } };
	const double SzRadius[NCount] = { 6.6, 5.6, 5.6, 3.8, 5.6, 6.0, 5.6, 5.6 };
	enum ESzLamp { LHatch, LLeak, LReturn, LParting, LEngine, LChute, LRadio, LValve };
	constexpr double HatchStop = 4.0, HatchSealed = 6.5, TurnRate = 0.62;
	const FLinearColor SzGreen(0.35f, 1.f, 0.42f), SzRed(1.f, 0.16f, 0.07f), SzAmber(1.f, 0.55f, 0.18f), SzWhite(1.f, 0.92f, 0.75f);
	const FLinearColor SzTint[8] = { SzAmber, SzRed, SzWhite, SzAmber, SzAmber, SzGreen, SzWhite, SzGreen };

	FAutoConsoleCommandWithWorldAndArgs CmdSoyuz(TEXT("a9.Soyuz"), TEXT("Soyuz 11 (alternatif tarih): ac | plan <bit> | asama <n> | cevir <-1|0|1> | hizli <x> | gor <yaw> <pitch> | bas | durum | cik"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			AA9SoyuzCabin* S = AA9SoyuzCabin::Find(World);
			if (Args.Num() && Args[0] == TEXT("ac")) { if (UA9MenuSubsystem* M = World->GetSubsystem<UA9MenuSubsystem>()) { M->ActionHistoric(Args.IsValidIndex(1) ? Args[1] : FString(TEXT("Soyuz11"))); } S = AA9SoyuzCabin::Find(World); }
			UE_LOG(LogA9Soyuz, Display, TEXT("[A9] SOYUZ %s"), S ? *S->Debug(Args) : TEXT("kapalı"));
		}));
}

AA9SoyuzCabin::AA9SoyuzCabin()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Kok"));
	SetRootComponent(Root);
}

AA9SoyuzCabin* AA9SoyuzCabin::Find(UWorld* World)
{
	if (World) { for (TActorIterator<AA9SoyuzCabin> It(World); It; ++It) { if (IsValid(*It)) { return *It; } } }
	return nullptr;
}

AA9SoyuzCabin* AA9SoyuzCabin::Open(UWorld* World, const FString& FlightId)
{
	if (!World || !World->GetFirstPlayerController()) { return nullptr; }
	if (AA9SoyuzCabin* Old = Find(World)) { return Old; }
	AA9SoyuzCabin* S = World->SpawnActor<AA9SoyuzCabin>(FVector(0.0, 0.0, 900000.0), FRotator::ZeroRotator);
	if (S && !S->Setup(FlightId)) { S->Destroy(); return nullptr; }
	return S;
}

UStaticMeshComponent* AA9SoyuzCabin::Part(const TCHAR* Name, const FVector& At, const FQuat& Turn)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Historic/Soyuz/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Soyuz, Error, TEXT("[A9] EKSIK VARLIK: %s"), Name); return nullptr; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetStaticMesh(M);
	C->SetMobility(EComponentMobility::Movable);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(false);
	C->SetLightingChannels(false, true, false);      // dışarının güneşi girmez; ışık pişmiştir
	C->SetupAttachment(Root);
	C->SetRelativeLocationAndRotation(At, Turn);
	C->RegisterComponent();
	for (int32 k = 0; k < C->GetNumMaterials(); ++k) { if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(k)) { Mats.Add(D); } }
	return C;
}

bool AA9SoyuzCabin::Setup(const FString& FlightId)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World->GetFirstPlayerController();
	Flight = A9Historic::Find(FlightId);
	bOne = FlightId == TEXT("Soyuz1");
	if (!Flight || !Part(TEXT("SM_SZ_Kabin"), FVector::ZeroVector)) { return false; }
	if (UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>()) { Story->SetEnabled(false); }
	Part(TEXT("SM_SZ_Dis"), FVector::ZeroVector);
	Part(TEXT("SM_SZ_Cam"), FVector::ZeroVector);
	Part(TEXT("SM_SZ_Kapak"), SzHatch);
	Wheel = Part(TEXT("SM_SZ_Cark"), SzWheel);
	Valve = Part(TEXT("SM_SZ_Vana"), SzValve);
	if (bOne) { if (UTexture* Field = LoadObject<UTexture>(nullptr, TEXT("/Game/Aether9/Historic/Soyuz/T_SZ_Orsk.T_SZ_Orsk"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { for (UMaterialInstanceDynamic* D : Mats) { D->SetTextureParameterValue(TEXT("T_SZ_Bozkir"), Field); } } }
	Globe = Part(TEXT("SM_SZ_Kure"), SzGlobe);
	for (int32 i = 0; i < NCount; ++i)
	{
		UStaticMeshComponent* N = Part(TEXT("SM_SZ_Ibre"), SzDial[i]);
		if (N) { N->SetRelativeScale3D(FVector(SzRadius[i] * 0.80 / 9.4)); }
		Needles.Add(N);
	}
	for (int32 i = 0; i < 8; ++i)
	{
		const double A = i % 2 ? 6.4 : -6.4, B = 4.2 - (i / 2) * 5.4;
		UStaticMeshComponent* L = Part(*FString::Printf(TEXT("SM_SZ_Lamba%d"), i), FVector(117.0 + (B + 13.0) * 0.10, A, B));
		UMaterialInstanceDynamic* D = L ? Cast<UMaterialInstanceDynamic>(L->GetMaterial(0)) : nullptr;
		if (D) { D->SetVectorParameterValue(TEXT("Renk"), SzTint[i]); }
		Lamps.Add(D);
	}

	Eye = World->SpawnActor<ACameraActor>();
	UCameraComponent* C = Eye->GetCameraComponent();
	C->bConstrainAspectRatio = false;
	C->SetFieldOfView(82.f);
	Before = PC->GetViewTarget();
	if (Before.IsValid()) { if (const UCameraComponent* Old = Before->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Old->PostProcessSettings; } }
	FPostProcessSettings& PP = C->PostProcessSettings;
	PP.WeightedBlendables.Array.Reset();
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = true;
	PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = 13.4f;
	PP.AutoExposureBias = 0.f;
	Eye->Tags.AddUnique(AAstronautPawn::AwayTag);
	Eye->Tags.AddUnique(TEXT("A9ViewTusu"));
	Eye->Tags.AddUnique(TEXT("A9Goz"));
	PC->SetViewTargetWithBlend(Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black); }

	auto Loop = [this](const TCHAR* Path)
	{
		UAudioComponent* A = NewObject<UAudioComponent>(this);
		if (USoundWave* W = LoadObject<USoundWave>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) { W->bLooping = true; A->SetSound(W); } else { UE_LOG(LogA9Soyuz, Error, TEXT("[A9] EKSIK SES: %s"), Path); }
		A->SetupAttachment(Root);
		A->bAutoActivate = false;
		A->bAllowSpatialization = false;
		A->RegisterComponent();
		A->SetVolumeMultiplier(0.001f);
		A->Play();
		return A;
	};
	Fan = Loop(TEXT("/Game/Aether9/Station/Audio/SW_IS_Hava.SW_IS_Hava"));
	Hiss = Loop(TEXT("/Game/Aether9/Moonbase/Audio/SW_SG_Kacak.SW_SG_Kacak"));
	Motor = Loop(TEXT("/Game/_Project/Audio/A9/SW_A9_InisMotoru.SW_A9_InisMotoru"));

	Page = CreateWidget<UA9HistoricPage>(PC, UA9HistoricPage::StaticClass());
	if (Page)
	{
		Page->Of = this;
		for (const A9Historic::FPerson& P : Flight->Crew) { Page->Faces.Add(P.Photo.IsEmpty() ? nullptr : FImageUtils::ImportFileAsTexture2D(FPaths::ProjectContentDir() / TEXT("Data/Memorial") / (P.Photo + TEXT(".img")))); }
		Page->SetVisibility(ESlateVisibility::HitTestInvisible);
		Page->AddToViewport(12);
	}
	bOpen = true;
	Yaw = 14.f; Pitch = -12.f;
	Go(EA9SoyuzStage::Brief);
	return true;
}

void AA9SoyuzCabin::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Page) { Page->RemoveFromParent(); Page = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	Super::EndPlay(Reason);
}

void AA9SoyuzCabin::Leave()
{
	if (!bOpen) { return; }
	bOpen = false;
	UA9MenuSubsystem* M = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.8f, FLinearColor::Black); }
	}
	Destroy();
	if (M) { M->ReturnFromEarthReturn(); }
}

void AA9SoyuzCabin::Sound(const TCHAR* Path, float Volume, float InPitch) const
{
	if (USoundBase* W = LoadObject<USoundBase>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySoundAtLocation(this, W, Eye ? Eye->GetActorLocation() : GetActorLocation(), FRotator::ZeroRotator, Volume, InPitch, 0.f, A9Acoustics::Around(this)); }
}

void AA9SoyuzCabin::Tell(const FString& What)
{
	if (What == Told) { return; }
	Told = What;
	UA9TabletSubsystem::Goal(this, What, FString());
	UE_LOG(LogA9Soyuz, Display, TEXT("[A9] SOYUZ iş: %s"), *What);
}

void AA9SoyuzCabin::Lamp(int32 I, float On) { LampOn[I] = On; }

void AA9SoyuzCabin::Go(EA9SoyuzStage New)
{
	Stage = New;
	StageTime = 0.f;
	Rate = 1.0;
	Told.Reset();
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	auto FadeIn = [PC]() { if (PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.4f, FLinearColor::Black); } };
	switch (New)
	{
	case EA9SoyuzStage::Rehearsal:
	case EA9SoyuzStage::Descent:
		Air.Begin(bOne ? static_cast<uint8>(A9Historic::FSoyuzAir::Hardened) : Plan, New == EA9SoyuzStage::Descent);
		Chute.Begin(Plan, New == EA9SoyuzStage::Descent);
		if (bOne && New == EA9SoyuzStage::Rehearsal) { Air.T = A9Historic::FSoyuzAir::ChuteS; }      // uçaktan boş kapsül: doğrudan 9,5 km
		bParted = bChute = false;
		G = 0.0;
		FadeIn();
		break;
	case EA9SoyuzStage::Hatch: Turns = 3.2; bFullyOpened = false; Orbital = A9Historic::FSoyuzAir::StartKPa; Air.Begin(Plan, true); FadeIn(); break;
	case EA9SoyuzStage::Undock: bPressed = false; break;
	case EA9SoyuzStage::Coast: if (bOne) { Tilt = 34.f; TiltRate = -1.6f; Level = 0.f; Yaw = -46.f; Pitch = -18.f; Air.Begin(A9Historic::FSoyuzAir::Hardened, true); } FadeIn(); break;
	case EA9SoyuzStage::Retro: bPressed = false; Now = -14.0; FadeIn(); break;
	case EA9SoyuzStage::Memorial: A9FlightLog::AddStat(TEXT("Historic") + Flight->Id); break;
	default: break;
	}
	UE_LOG(LogA9Soyuz, Display, TEXT("[A9] SOYUZ aşama %d"), static_cast<int32>(New));
}

void AA9SoyuzCabin::Keys(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Down = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return true; } } return false; };
	auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.12f ? V : 0.f; };
	if (StageTime > 0.6f && Hit({ EKeys::BackSpace, EKeys::Gamepad_Special_Left })) { Leave(); return; }
	const bool bOk = Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom }) || TestTurn > 1.5f;
	if (TestTurn > 1.5f) { TestTurn = 0.f; }
	if (IsPage())
	{
		if (StageTime < 0.8f) { return; }
		if (Stage == EA9SoyuzStage::Plan)
		{
			const int32 N = Flight->Fixes.Num() + 1;
			if (Hit({ EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down })) { Row = (Row + 1) % N; Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik.SW_A9_SalterKlik"), 0.25f, 1.4f); }
			if (Hit({ EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up })) { Row = (Row + N - 1) % N; Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik.SW_A9_SalterKlik"), 0.25f, 1.4f); }
			if (bOk)
			{
				Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik.SW_A9_SalterKlik"), 0.6f);
				Refused.Reset();
				if (Row < Flight->Fixes.Num())
				{
					const uint8 Bit = static_cast<uint8>(1 << Row);
					if (Plan & Bit) { Plan &= ~Bit; }
					else if (FMath::CountBits(static_cast<uint64>(Plan)) >= 2) { Refused = TEXT("There is time for two changes before the flight."); }
					else { Plan |= Bit; }
				}
				else if (const TCHAR* No = bOne ? (Plan ? TEXT("") : TEXT("Choose at least one change.")) : A9Historic::FSoyuzAir::Objection(Plan); *No) { Refused = No; }
				else { Go(EA9SoyuzStage::Rehearsal); }
			}
		}
		else if (bOk)
		{
			Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik.SW_A9_SalterKlik"), 0.6f);
			if (Stage == EA9SoyuzStage::Brief) { Go(EA9SoyuzStage::Plan); }
			else if (Stage == EA9SoyuzStage::Report) { Go(!Holds() ? EA9SoyuzStage::Plan : bOne ? EA9SoyuzStage::Coast : EA9SoyuzStage::Hatch); }
			else if (StageTime > 4.f) { Leave(); }
		}
		return;
	}
	Turning = TestTurn != 0.f ? TestTurn : (Down({ EKeys::E, EKeys::Gamepad_FaceButton_Bottom }) || Axis(EKeys::Gamepad_RightTriggerAxis) > 0.3f ? 1.f : 0.f) - (Down({ EKeys::Q, EKeys::Gamepad_FaceButton_Right }) || Axis(EKeys::Gamepad_LeftTriggerAxis) > 0.3f ? 1.f : 0.f);
	if (bOk) { bPressed = true; }
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	Yaw = FMath::Clamp(Yaw + MX * 1.2f + Axis(EKeys::Gamepad_RightX) * 75.f * Dt, -75.f, 105.f);
	Pitch = FMath::Clamp(Pitch + MY * 0.9f + Axis(EKeys::Gamepad_RightY) * 50.f * Dt, -60.f, 50.f);
	if (!UA9PadGuide::Wants(this)) { return; }
	const bool bTurnShip = bOne && Stage == EA9SoyuzStage::Coast, bCutNow = bOne && Stage == EA9SoyuzStage::Descent && Chute.bReserveOut && !Chute.bDrogueGone;
	const bool bHatch = Stage == EA9SoyuzStage::Hatch, bValve = !bOne && (Stage == EA9SoyuzStage::Rehearsal || Stage == EA9SoyuzStage::Descent) && (Plan & (A9Historic::FSoyuzAir::HandValve | A9Historic::FSoyuzAir::CloseBefore)) && Air.HandClosed < 1.0;
	const bool bNowTurn = bHatch || (bValve && (Air.bLeak || ((Plan & A9Historic::FSoyuzAir::CloseBefore) && !bParted)));
	const FString Do = bTurnShip ? TEXT("Hold: turn the ship to the right") : bCutNow ? TEXT("Hold: cut the small parachute loose") : bHatch ? TEXT("Hold: turn the hatch wheel to close") : bNowTurn ? TEXT("Hold: close the red valve") : Stage == EA9SoyuzStage::SealCheck && Orbital > 21.5 ? TEXT("Hold: let the air out of the other cabin") : Stage == EA9SoyuzStage::Undock && !bPressed ? TEXT("Undock") : Stage == EA9SoyuzStage::Retro && Now < 0.0 ? TEXT("Start the engine at zero") : TEXT("");
	UA9PadGuide::Offer(this, TEXT("Soyuz"), {
		{ { EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_RightTriggerAxis }, TEXT("E"), Do, true },
		{ { EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_LeftTriggerAxis }, TEXT("Q"), bTurnShip ? TEXT("Hold: turn the ship to the left") : bHatch ? TEXT("Hold: turn it back to open") : TEXT(""), bTurnShip || (bHatch && !bFullyOpened && Turns >= HatchStop - 0.01) },
		{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") } }, 3);
}

void AA9SoyuzCabin::Work(float Dt)
{
	using A9Historic::FSoyuzAir;
	const TCHAR* Click = TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik.SW_A9_SalterKlik");
	const TCHAR* Thump = TEXT("/Game/_Project/Audio/A9/SW_A9_Temas.SW_A9_Temas");
	Shake = FMath::FInterpTo(Shake, 0.f, Dt, 1.6f);
	switch (Stage)
	{
	case EA9SoyuzStage::Hatch:
	{
		// Belgelenen olay: "kapak açık" lambası sönmedi; kapak açılıp yeniden kapatıldı, çark altı buçuk tur çevrildi ve lamba söndü.
		const double Was = Turns;
		Turns = FMath::Clamp(Turns + Turning * TurnRate * Dt, 0.0, bFullyOpened ? HatchSealed : HatchStop);
		if (FMath::FloorToInt(Was * 2.0) != FMath::FloorToInt(Turns * 2.0)) { Sound(Click, 0.35f, 0.62f); }
		if (Turns <= 0.0 && !bFullyOpened) { bFullyOpened = true; Sound(Thump, 0.35f, 1.3f); }
		Lamp(LHatch, Turns >= HatchSealed ? 0.f : 1.f);
		Tell(Turns >= HatchSealed ? TEXT("The lamp is out. The hatch is closed") : !bFullyOpened ? (Turns >= HatchStop ? TEXT("The wheel stops, but the lamp still burns. Open the hatch all the way") : TEXT("The lamp says the hatch is open. Close it with the wheel")) : TEXT("Now close it again: six and a half turns, with full force"));
		if (Turns >= HatchSealed && Turning <= 0.f) { Go(EA9SoyuzStage::SealCheck); }
		break;
	}
	case EA9SoyuzStage::SealCheck:
		// Öbür bölmenin basıncı 160 mm cıvaya indirilir (21,3 kPa); kabin basıncı yerinde kalıyorsa kapak sızdırmıyordur.
		if (Orbital > 21.3 && Turning > 0.f) { Orbital = FMath::Max(21.3, Orbital - Orbital * 0.42 * Dt); StageTime = 0.f; }
		Tell(Orbital > 21.5 ? TEXT("Test the seal: lower the pressure on the other side to 160") : TEXT("Watch the big gauge. It must not move"));
		if (Orbital <= 21.5 && StageTime > 7.f) { Go(EA9SoyuzStage::Undock); }
		break;
	case EA9SoyuzStage::Undock:
		Tell(bPressed ? TEXT("Salyut falls away behind you") : TEXT("The seal holds. Undock from the station"));
		Lamp(LRadio, 1.f);
		if (bPressed && Rate == 1.0) { Rate = 1.01; StageTime = 0.f; Shake = 0.5f; Sound(Thump, 0.8f, 0.8f); A9Gamepad::Kick(this, 0.5f, 0.3f); }
		if (bPressed && StageTime > 7.f) { Go(EA9SoyuzStage::Coast); }
		break;
	case EA9SoyuzStage::Coast:
		if (bOne) { WorkOrient(Dt); break; }
		Tell(TEXT("Three orbits later. The return lamp comes on, as it should"));
		Lamp(LReturn, 1.f);
		if (StageTime > 9.f) { Go(EA9SoyuzStage::Retro); }
		break;
	case EA9SoyuzStage::Retro:
	{
		// Zaman ateşlemeden sayılır; ayrılma 723. saniyede. Yanma süresi kaynaklarda birbirini tutmaz, burada 187 s alınmıştır.
		const bool bBurn = Now >= 0.0 && Now < 187.0;
		Rate = Now < 6.0 ? 1.0 : Now < 180.0 ? 12.0 : Now < 192.0 ? 2.0 : 45.0;
		Now += Dt * Rate * TestRate;
		Tell(Now < 0.0 ? TEXT("Start the engine when the second hand reaches twelve") : bBurn ? TEXT("The engine slows the ship down") : TEXT("Engine off. You are falling home"));
		Lamp(LEngine, bBurn ? 1.f : 0.f);
		if (bBurn) { Shake = FMath::Max(Shake, 0.10f); G = 0.12; } else { G = 0.0; }
		if (Now > FSoyuzAir::SeparationS - 41.0) { Go(EA9SoyuzStage::Descent); }
		break;
	}
	case EA9SoyuzStage::Rehearsal:
	case EA9SoyuzStage::Descent:
	{
		if (bOne && Air.T >= FSoyuzAir::ChuteS) { WorkChute(Dt); break; }
		const bool bTrial = Stage == EA9SoyuzStage::Rehearsal;
		const double Since = Air.T - FSoyuzAir::SeparationS;
		Rate = Since < 32.0 ? 1.0 : bTrial ? 70.0 : (Air.T > FSoyuzAir::ChuteS - 8.0 && Air.T < FSoyuzAir::ChuteS + 6.0) || Air.T > FSoyuzAir::LandingS - 8.0 ? 1.6 : Air.T > FSoyuzAir::ChuteS ? 42.0 : 14.0;
		const double Total = Dt * Rate * TestRate;
		const int32 N = FMath::Clamp(FMath::CeilToInt32(Total / 0.05), 1, 400);
		for (int32 i = 0; i < N; ++i) { Air.Step(Total / N, Turning > 0.f); }
		if (!bParted && Air.T >= FSoyuzAir::SeparationS)
		{
			bParted = true;
			Shake = 1.f;
			Sound(Thump, 1.f, 0.7f);
			Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_Kaza.SW_A9_Kaza"), 0.25f, 1.5f);
			A9Gamepad::Kick(this, 1.f, 0.5f);
			Lamp(LParting, 1.f);
		}
		Lamp(LLeak, Air.bLeak && Air.HandClosed < 1.0 && Air.T < FSoyuzAir::ChuteS ? (FMath::Fmod(Clock, 0.6f) < 0.36f ? 1.f : 0.15f) : 0.f);
		Lamp(LValve, Air.HandClosed >= 1.0 ? 1.f : 0.f);
		const double H = FSoyuzAir::HeightM(Air.T);
		// Frenleme: 3-4 g, 40 km dolayında en çok.
		G = Air.T > FSoyuzAir::ChuteS ? 1.0 : 3.6 * FMath::Exp(-FMath::Square((H - 42000.0) / 15000.0)) + (H < 30000.0 ? 1.0 : 0.0);
		if (!bOne && !bChute && Air.T > FSoyuzAir::ChuteS) { bChute = true; Shake = 0.9f; Sound(Thump, 0.9f, 0.6f); A9Gamepad::Kick(this, 0.9f, 0.6f); Lamp(LChute, 1.f); Lamp(LRadio, 1.f); }
		if (G > 1.2 && !bTrial) { Shake = FMath::Max(Shake, static_cast<float>(G) * 0.05f); }
		const bool bEarly = !bOne && (Plan & FSoyuzAir::CloseBefore) && !bParted;
		Tell(!bParted ? (bEarly && !Air.bShut ? TEXT("Close both valves before the ship comes apart") : bTrial ? TEXT("Test chamber. The cabin is empty. All twelve charges will fire at once") : bOne ? TEXT("The ship comes apart in a moment") : TEXT("The ship comes apart in a moment. Watch the big gauge"))
			: Air.bLeak && Air.HandClosed < 1.0 && Since < 60.0 ? ((Plan & FSoyuzAir::HandValve) ? TEXT("Air is escaping. Close the red valve") : TEXT("Air is escaping. The bottle feeds the cabin"))
			: bChute && !bOne ? TEXT("The parachute is open. Under four kilometres the outside air comes in, as planned") : Since > 200.0 && !bTrial ? TEXT("Fire outside. The pressure holds") : TEXT("The pressure holds"));
		if (Air.bDone)
		{
			if (bTrial) { Go(EA9SoyuzStage::Report); }
			else { Shake = 1.f; Sound(Thump, 1.f, 0.5f); A9Gamepad::Kick(this, 1.f, 0.7f, true); Go(EA9SoyuzStage::Home); }
		}
		break;
	}
	case EA9SoyuzStage::Home:
		Tell(bOne ? TEXT("A field near Orsk. Vladimir Komarov is home") : TEXT("The steppe near Dzhezkazgan. Everyone is breathing"));
		G = 1.0;
		if (StageTime > 9.f) { Go(EA9SoyuzStage::Memorial); }
		break;
	default: break;
	}
}

// Güneş panelinin biri açılmadı: elektrik az, yıldız ve iyon algılayıcıları güvenilmez. Gemi dönüşten önce elle ve gözle doğrultulur (belgelenen durum).
void AA9SoyuzCabin::WorkOrient(float Dt)
{
	const int32 Help = 2 - FMath::Clamp(Aether9CVars::GetRealism(), 0, 2);
	const float Step = Dt * TestRate;
	TiltRate += Turning * 2.4f * Step;                                                   // iticiler dönme hızını değiştirir; bırakınca gemi dönmeyi sürdürür
	if (Help > 0 && FMath::Abs(Turning) < 0.5f) { TiltRate *= FMath::Exp(-0.45f * Help * Step); }   // kolay ve normalde sönümleme açık
	TiltRate = FMath::Clamp(TiltRate, -9.f, 9.f);
	Tilt = FMath::UnwindDegrees(Tilt + TiltRate * Step);
	const bool bLevel = FMath::Abs(Tilt) < 4.f + 2.f * Help && FMath::Abs(TiltRate) < 0.8f + 0.4f * Help;
	Level = bLevel ? Level + Step : 0.f;
	Lamp(LRadio, 1.f);
	Lamp(LReturn, bLevel ? 1.f : 0.f);
	Tell(StageTime < 7.f ? TEXT("One solar panel never opened. The sensors cannot find the way down") : bLevel ? TEXT("Hold it there") : TEXT("Turn the ship until the horizon in the left window lies flat"));
	if (Level > 4.f) { Go(EA9SoyuzStage::Retro); }
}

double AA9SoyuzCabin::HeightNow() const
{
	const bool bFall = Stage == EA9SoyuzStage::Rehearsal || Stage == EA9SoyuzStage::Descent;
	if (Stage == EA9SoyuzStage::Home || Stage == EA9SoyuzStage::Memorial) { return 0.0; }
	return !bFall ? 213000.0 : bOne && Air.T >= A9Historic::FSoyuzAir::ChuteS ? Chute.H : A9Historic::FSoyuzAir::HeightM(Air.T);
}

void AA9SoyuzCabin::WorkChute(float Dt)
{
	using A9Historic::FSoyuzChute;
	const TCHAR* Thump = TEXT("/Game/_Project/Audio/A9/SW_A9_Temas.SW_A9_Temas");
	const bool bTrial = Stage == EA9SoyuzStage::Rehearsal, bWasStuck = Chute.bStuck, bWasOut = Chute.bReserveOut, bWasGone = Chute.bDrogueGone;
	const bool bCalm = Chute.MainOpen >= 1.0 || Chute.ReserveOpen >= 1.0;
	Rate = Chute.T < FSoyuzChute::DrogueS + 14.0 || Chute.H < 90.0 ? 1.0 : bCalm ? 45.0 : Chute.bReserveOut ? 1.0 : bTrial ? 12.0 : 7.0;
	const double Total = Dt * Rate * TestRate;
	const int32 N = FMath::Clamp(FMath::CeilToInt32(Total / 0.02), 1, 2000);
	for (int32 i = 0; i < N; ++i) { Chute.Step(Total / N, Turning > 0.f && (!bTrial || Chute.bReserveOut)); }
	Air.T = A9Historic::FSoyuzAir::ChuteS + Chute.T;
	Air.KPa = FMath::Max(Air.KPa, A9Historic::FSoyuzAir::StartKPa);
	G = FMath::FInterpTo(G, FMath::Clamp(Chute.Load, 0.0, 8.0), Dt, 6.f);
	const auto Jolt = [&](float Force) { Shake = Force; Sound(Thump, Force, 0.6f); A9Gamepad::Kick(this, Force, 0.5f); };
	if (!bChute) { bChute = true; Jolt(0.8f); Lamp(LRadio, 1.f); }
	if (!bWasStuck && Chute.bStuck) { Jolt(0.5f); }
	if (!bWasOut && Chute.bReserveOut) { Jolt(0.6f); }
	if (!bWasGone && Chute.bDrogueGone) { Jolt(1.f); }
	Lamp(LParting, Chute.bStuck && !Chute.bDrogueGone ? (FMath::Fmod(Clock, 0.6f) < 0.36f ? 1.f : 0.15f) : 0.f);
	Lamp(LChute, bCalm ? 1.f : 0.f);
	Tell(bCalm ? (Chute.bStuck ? TEXT("The reserve parachute is full") : TEXT("The main parachute is full"))
		: Chute.bDrogueGone ? TEXT("It is opening")
		: Chute.bReserveOut ? ((Plan & FSoyuzChute::DrogueCut) ? TEXT("The reserve is out, but the small parachute is in its way. Cut it loose") : TEXT("The reserve is out, but it tangles with the small parachute"))
		: Chute.bStuck ? TEXT("The main parachute is stuck in its container")
		: bTrial ? TEXT("Drop test. The capsule is empty. The small parachute slows it down") : TEXT("The small parachute is out. It must pull the big one free"));
	if (!Chute.bDone) { return; }
	if (bTrial) { Go(EA9SoyuzStage::Report); return; }
	Jolt(1.f);
	Go(EA9SoyuzStage::Home);
}

void AA9SoyuzCabin::Pose(float Dt)
{
	using A9Historic::FSoyuzAir;
	const bool bFall = Stage == EA9SoyuzStage::Rehearsal || Stage == EA9SoyuzStage::Descent;
	const double H = HeightNow();
	const bool bTrial = Stage == EA9SoyuzStage::Rehearsal || Stage == EA9SoyuzStage::Report || Stage == EA9SoyuzStage::Brief || Stage == EA9SoyuzStage::Plan;
	const float Fire = bFall && !bTrial ? static_cast<float>(FMath::SmoothStep(98000.0, 74000.0, H) * (1.0 - FMath::SmoothStep(44000.0, 30000.0, H))) : 0.f;
	const float Sky = !bTrial && (bFall || H == 0.0) ? static_cast<float>(1.0 - FMath::SmoothStep(14000.0, 45000.0, H)) : 0.f;
	Glow = FMath::FInterpTo(Glow, Fire, Dt, 2.f);
	const float Flick = 0.75f + 0.25f * FMath::PerlinNoise1D(Clock * 7.f);
	const FLinearColor In = FLinearColor(0.55f, 0.20f, 0.06f) * (Glow * Flick * 0.55f) + FLinearColor(0.16f, 0.20f, 0.27f) * (Sky * 0.9f) + FLinearColor(0.010f, 0.018f, 0.032f) * (bTrial ? 0.f : 1.f - Sky);
	for (UMaterialInstanceDynamic* D : Mats)
	{
		if (!D) { continue; }
		D->SetVectorParameterValue(TEXT("Dis"), In);
		D->SetScalarParameterValue(TEXT("Saat"), FMath::Fmod(Clock, 600.f));
		D->SetScalarParameterValue(TEXT("Plazma"), Glow);
		D->SetScalarParameterValue(TEXT("Gok"), Sky);
		D->SetScalarParameterValue(TEXT("Egim"), FMath::DegreesToRadians(bOne && Stage == EA9SoyuzStage::Coast ? Tilt : 0.f));
		D->SetScalarParameterValue(TEXT("Yer"), H == 0.0 ? 1.f : 0.f);      // yerde: pencerede sabahın bozkırı
		D->SetScalarParameterValue(TEXT("Gun"), bTrial ? 0.f : 1.f);
		D->SetScalarParameterValue(TEXT("Is"), !bTrial && (Sky > 0.f || Glow > 0.4f) ? 0.55f : 0.f);      // pencere dönüşte islenir
	}
	for (int32 i = 0; i < Lamps.Num(); ++i) { if (Lamps[i]) { Lamps[i]->SetScalarParameterValue(TEXT("Yan"), LampOn[i]); } }

	// İbreler: gösterdikleri sayı benzetimin kendisidir. 1 kPa = 7,5 mm cıva.
	const double Mm = 7.5006, Lean = FMath::RadiansToDegrees(FMath::Atan2(SzPanelN.Z, -SzPanelN.X));
	const double Secs = Stage == EA9SoyuzStage::Retro ? Now : bFall ? Air.T : Clock;
	auto Set = [&](int32 I, double Deg) { if (Needles.IsValidIndex(I) && Needles[I]) { Needles[I]->SetRelativeRotation(FRotator(-Lean, 0.0, 0.0).Quaternion() * FQuat(FVector(1, 0, 0), -FMath::DegreesToRadians(Deg))); } };
	auto Dial = [](double V, double Max) { return -135.0 + 270.0 * FMath::Clamp(V / Max, 0.0, 1.03); };
	const double Cabin = Air.KPa * Mm + FMath::PerlinNoise1D(Clock * 1.7f) * 1.5;
	Set(NCabin, Dial(Cabin, 1000.0));
	Set(NOrbital, Dial(bParted ? 0.0 : Orbital * Mm, 1000.0));
	Set(NOxygen, Dial(Cabin * 0.24, 320.0));
	// Moskova saati: ayrılma 01:47:28 (30 Haziran). Ateşleme 01:35:25.
	// Soyuz 1: iniş 06:22:52 (belge); ateşleme anı bizim iniş süremizden geriye sayıldı.
	const double Moscow = (bOne ? 5.0 * 3600.0 + 45.0 * 60.0 : 1.0 * 3600.0 + 35.0 * 60.0 + 25.0) + (Stage == EA9SoyuzStage::Retro || bFall ? Secs : 0.0);
	Set(NHour, FMath::Fmod(Moscow / 43200.0, 1.0) * 360.0);
	Set(NMinute, FMath::Fmod(Moscow / 3600.0, 1.0) * 360.0);
	Set(NSecond, FMath::FloorToDouble(FMath::Fmod(Secs + 600.0, 60.0)) * 6.0);
	Set(NLoad, Dial(G, 10.0));
	Set(NHeight, Dial(H * 0.001, 200.0));
	if (Wheel) { Wheel->SetRelativeRotation(FQuat(FVector(1, 0, 0), -Turns * UE_DOUBLE_TWO_PI)); }
	if (Valve) { const FQuat Face = FQuat::FindBetweenNormals(FVector(-1, 0, 0), (SzEye - SzValve).GetSafeNormal()); Valve->SetRelativeRotation(Face * FQuat(FVector(1, 0, 0), -Air.HandClosed * UE_DOUBLE_TWO_PI * 2.5)); }
	if (Globe) { Globe->SetRelativeRotation(FRotator(0.0, 180.0 - 62.0 + Secs * 0.066, 0.0).Quaternion() * FRotator(20.0, 0.0, 0.0).Quaternion()); }
	if (Fan) { Fan->SetVolumeMultiplier(FMath::Max(0.001f, 0.30f * static_cast<float>(FMath::Clamp(Air.KPa / 101.3, 0.0, 1.0)))); }
	const double Hole = Air.bLeak && Air.T < FSoyuzAir::ChuteS ? 1.0 - Air.HandClosed : 0.0;
	if (Hiss) { Hiss->SetVolumeMultiplier(FMath::Max(0.001f, 1.1f * static_cast<float>(Hole * FMath::Clamp(Air.KPa / 80.0, 0.0, 1.0)))); Hiss->SetPitchMultiplier(0.85f + 0.5f * static_cast<float>(1.0 - Hole)); }      // hava azaldıkça ses de söner
	if (Motor) { const float On = Stage == EA9SoyuzStage::Retro && Now >= 0.0 && Now < 187.0 ? 0.55f : Glow * 0.5f; Motor->SetVolumeMultiplier(FMath::Max(0.001f, On)); Motor->SetPitchMultiplier(Glow > 0.05f ? 0.55f : 0.9f); }
	if (!Eye) { return; }
	const float T = Clock * 17.f;
	const FVector Off = FVector(FMath::PerlinNoise1D(T), FMath::PerlinNoise1D(T + 31.f), FMath::PerlinNoise1D(T + 67.f)) * (Shake * 1.6f) + FVector(-1.1 * FMath::Min(G, 4.0) * 0.35, 0.0, 0.0);
	const double Drift = G > 0.05 ? 0.0 : 1.0;
	Eye->SetActorLocationAndRotation(GetActorTransform().TransformPosition(SzEye + Off + FVector(0.0, 0.35 * FMath::Sin(Clock * 0.41f), 0.45 * FMath::Sin(Clock * 0.33f)) * Drift), FRotator(Pitch + Off.Z * 0.35, Yaw + Off.Y * 0.35, Off.X * 0.3));
}

void AA9SoyuzCabin::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bOpen) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;
	StageTime += Dt * (IsPage() ? 1.f : TestRate);
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	if (!Menu || !Menu->IsMenuOpen()) { Keys(Dt); }
	if (!bOpen) { return; }
	Work(Dt);
	Pose(Dt);
	if (Page) { if (const TSharedPtr<SWidget> W = Page->GetCachedWidget()) { W->Invalidate(EInvalidateWidgetReason::Paint); } }
}

FString AA9SoyuzCabin::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	const double V = Args.IsValidIndex(1) ? FCString::Atod(*Args[1]) : 0.0;
	if (A == TEXT("plan")) { Plan = static_cast<uint8>(V); }
	else if (A == TEXT("asama")) { Go(static_cast<EA9SoyuzStage>(FMath::Clamp(static_cast<int32>(V), 0, 11))); }
	else if (A == TEXT("cevir")) { TestTurn = static_cast<float>(V); }
	else if (A == TEXT("bas")) { TestTurn = 2.f; }
	else if (A == TEXT("hizli")) { TestRate = FMath::Clamp(static_cast<float>(V), 0.1f, 40.f); }
	else if (A == TEXT("gor")) { Yaw = static_cast<float>(V); Pitch = Args.IsValidIndex(2) ? FCString::Atof(*Args[2]) : 0.f; }
	else if (A == TEXT("cik")) { Leave(); return TEXT("kapandı"); }
	return FString::Printf(TEXT("aşama %d (%.1f sn) plan %d zaman %.0f yükseklik %.0f m kabin %.1f kPa en düşük %.1f sızıntı %d kol %.2f çark %.2f öbür %.1f bitti %d geçti %d | eğim %.1f (%.2f) paraşüt %.2f yedek %.2f takılı %d hız %.1f | %s"), static_cast<int32>(Stage), StageTime, Plan, Stage == EA9SoyuzStage::Retro ? Now : Air.T,
		HeightNow(), Air.KPa, Air.Lowest, Air.bLeak ? 1 : 0, Air.HandClosed, Turns, Orbital, Air.bDone || Chute.bDone ? 1 : 0, Holds() ? 1 : 0, Tilt, TiltRate, Chute.MainOpen, Chute.ReserveOpen, Chute.bStuck ? 1 : 0, Chute.V, *Told);
}

// ---------------------------------------------------------------- sayfalar
int32 UA9HistoricPage::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const AA9SoyuzCabin* S = Of.Get();
	if (!S || !S->Flight || !S->IsPage()) { return Layer; }
	const A9Historic::FFlight& F = *S->Flight;
	FA9Pen P(Out, G, Layer + 1);
	const double K = P.K, W = P.S.X, H = P.S.Y, X0 = W * 0.5 - 720.0 * K;
	const float In = FMath::SmoothStep(0.f, 1.2f, S->StageTime);
	using A9Type::EFace;
	using A9Type::Font;
	const FLinearColor Ivory = FA9Pen::Ivory, Dim(0.62f, 0.60f, 0.54f), Amber = FA9Pen::Amber;
	auto Say = [&](const FString& T, EFace Face, double Size, double X, double& Y, double Width, const FLinearColor& C, double Step = 1.32)
	{
		const FSlateFontInfo Fi = Font(Face, Size * K, 20);
		for (const FString& L : P.Wrap(A9Language::T(T), Fi, Width * K)) { P.Text(L, Fi, X, Y, C, 0.0, false); Y += Size * Step * 1.33 * K; }
	};
	P.Alpha = 1.f;
	P.Box(0.0, 0.0, W, H, FLinearColor(0.006f, 0.006f, 0.007f, S->Stage == EA9SoyuzStage::Memorial ? FMath::Min(1.f, S->StageTime * 0.6f) : 0.94f));
	P.Alpha = In;
	double Y = H * 0.10;
	if (S->Stage != EA9SoyuzStage::Memorial)
	{
		P.Text(A9Language::T(F.bLater ? TEXT("HISTORICAL MISSIONS   LATER YEARS") : TEXT("HISTORICAL MISSIONS")), Font(EFace::Medium, 13.0 * K, 220), X0, Y, Amber, 0.0, false);
		Y += 30.0 * K;
		P.Text(F.Title, Font(EFace::Light, 52.0 * K, 30), X0, Y, Ivory, 0.0, false);
		Y += 84.0 * K;
		P.Text(A9Language::T(F.Date) + TEXT("      ") + F.Craft, Font(EFace::Regular, 17.0 * K, 40), X0, Y, Dim, 0.0, false);
		Y += 60.0 * K;
	}
	if (S->Stage == EA9SoyuzStage::Brief)
	{
		const double Top = Y, X1 = W * 0.5 + 60.0 * K;
		Say(TEXT("WHAT REALLY HAPPENED"), EFace::Medium, 14.0, X0, Y, 640.0, Amber); Y += 8.0 * K;
		Say(F.Real, EFace::Regular, 21.0, X0, Y, 640.0, Ivory); Y += 16.0 * K;
		Say(F.Cause, EFace::Regular, 19.0, X0, Y, 640.0, Dim); Y += 34.0 * K;
		for (const A9Historic::FPerson& M : F.Crew) { P.Text(M.Name, Font(EFace::Medium, 20.0 * K, 20), X0, Y, Ivory, 0.0, false); P.Text(A9Language::T(M.Role), Font(EFace::Regular, 17.0 * K, 20), X0 + 330.0 * K, Y + 3.0 * K, Dim, 0.0, false); Y += 36.0 * K; }
		double Y2 = Top;
		Say(TEXT("WHAT YOU WILL DO"), EFace::Medium, 14.0, X1, Y2, 640.0, Amber); Y2 += 8.0 * K;
		Say(F.Task, EFace::Regular, 21.0, X1, Y2, 640.0, Ivory); Y2 += 16.0 * K;
		Say(F.Trial, EFace::Regular, 19.0, X1, Y2, 640.0, Dim); Y2 += 34.0 * K;
		Say(TEXT("SOURCES"), EFace::Medium, 12.0, X1, Y2, 640.0, Dim);
		for (const FString& Q : F.Sources) { Say(Q, EFace::Regular, 14.0, X1, Y2, 640.0, Dim); }
	}
	else if (S->Stage == EA9SoyuzStage::Plan)
	{
		Say(TEXT("CHOOSE UP TO TWO CHANGES"), EFace::Medium, 14.0, X0, Y, 900.0, Amber); Y += 14.0 * K;
		for (int32 i = 0; i < F.Fixes.Num(); ++i)
		{
			const bool bHere = i == S->Row, bOn = (S->Plan >> i & 1) != 0;
			if (bHere) { P.Box(X0 - 22.0 * K, Y - 6.0 * K, 1470.0 * K, 92.0 * K, FLinearColor(1.f, 0.92f, 0.75f, 0.055f)); P.Line({ FVector2D(X0 - 22.0 * K, Y - 6.0 * K), FVector2D(X0 - 22.0 * K, Y + 86.0 * K) }, Amber, 2.0); }
			const double B = 24.0 * K;
			P.Line({ FVector2D(X0, Y + 6.0 * K), FVector2D(X0 + B, Y + 6.0 * K), FVector2D(X0 + B, Y + 6.0 * K + B), FVector2D(X0, Y + 6.0 * K + B), FVector2D(X0, Y + 6.0 * K) }, bOn ? Amber : Dim, 1.6);
			if (bOn) { P.Line({ FVector2D(X0 + 5.0 * K, Y + 18.0 * K), FVector2D(X0 + 11.0 * K, Y + 25.0 * K), FVector2D(X0 + 21.0 * K, Y + 10.0 * K) }, Amber, 2.6); }
			P.Text(A9Language::T(F.Fixes[i].Name), Font(EFace::Medium, 21.0 * K, 20), X0 + 46.0 * K, Y, bHere || bOn ? Ivory : Dim, 0.0, false);
			P.Text(A9Language::T(F.Fixes[i].Text), Font(EFace::Regular, 16.0 * K, 20), X0 + 46.0 * K, Y + 33.0 * K, Dim, 0.0, false);
			P.Text(A9Language::T(F.Fixes[i].Basis), Font(EFace::Regular, 13.0 * K, 20), X0 + 46.0 * K, Y + 59.0 * K, FLinearColor(0.44f, 0.43f, 0.40f), 0.0, false);
			Y += 100.0 * K;
		}
		const bool bHere = S->Row == F.Fixes.Num();
		P.Text(A9Language::T(TEXT("Test this plan in the empty cabin")), Font(EFace::Medium, 23.0 * K, 30), X0 + 46.0 * K, Y + 8.0 * K, bHere ? Amber : Ivory, 0.0, false);
		if (bHere) { P.Line({ FVector2D(X0 - 22.0 * K, Y), FVector2D(X0 - 22.0 * K, Y + 50.0 * K) }, Amber, 2.0); }
		if (!S->Refused.IsEmpty()) { P.Text(A9Language::T(S->Refused), Font(EFace::Regular, 18.0 * K, 20), X0 + 46.0 * K, Y + 52.0 * K, Amber, 0.0, false); }
	}
	else if (S->Stage == EA9SoyuzStage::Report)
	{
		const bool bGood = S->Holds();
		Say(bGood ? TEXT("THE PLAN HOLDS") : TEXT("THE PLAN DOES NOT HOLD"), EFace::Medium, 16.0, X0, Y, 900.0, Amber); Y += 16.0 * K;
		if (S->bOne) { Say(FString::Printf(TEXT("The empty capsule reached the ground at %.0f metres per second. The limit is %.0f."), S->Chute.V, A9Historic::FSoyuzChute::SafeMS), EFace::Regular, 24.0, X0, Y, 1300.0, Ivory); Y += 18.0 * K; }
		else { Say(FString::Printf(TEXT("Lowest pressure in the empty cabin: %.0f mm. The limit is %.0f mm."), S->Air.Lowest * 7.5006, A9Historic::FSoyuzAir::SafeKPa * 7.5006), EFace::Regular, 24.0, X0, Y, 1300.0, Ivory); Y += 18.0 * K; }
		Say(bGood ? TEXT("The crew can fly with this ship.") : !S->bOne && (S->Plan & A9Historic::FSoyuzAir::HandValve) ? TEXT("The valve was closed too late. Nobody was inside. Try again and turn it at once, or change the plan.") : TEXT("Nobody was inside. Go back and change the plan."), EFace::Regular, 21.0, X0, Y, 1300.0, Dim);
	}
	else
	{
		// Anma: önce adlar, sonra iki ayrı satır. Fotoğrafı olmayan kişinin yerinde yalnız adı durur; yüz uydurulmaz.
		const float A1 = FMath::SmoothStep(0.8f, 3.2f, S->StageTime), A2 = FMath::SmoothStep(3.4f, 5.6f, S->StageTime);
		const int32 N = F.Crew.Num();
		const double Cw = FMath::Min(300.0, 1500.0 / N) * K, Ch = Cw * 1.25, Gap = 40.0 * K, L = W * 0.5 - (N * Cw + (N - 1) * Gap) * 0.5, T0 = H * 0.17;
		P.Alpha = A1;
		P.Text(F.Title, Font(EFace::Light, 44.0 * K, 60), W * 0.5, H * 0.065, Ivory, 0.5, false);
		for (int32 i = 0; i < N; ++i)
		{
			const double X = L + i * (Cw + Gap);
			UTexture2D* Tx = Faces.IsValidIndex(i) ? Faces[i].Get() : nullptr;
			if (Tx)
			{
				FSlateBrush B;
				B.SetResourceObject(Tx);
				B.ImageSize = FVector2D(Cw, Ch);
				FSlateDrawElement::MakeBox(Out, Layer + 3, G.ToPaintGeometry(FVector2f(Cw, Ch), FSlateLayoutTransform(FVector2f(X, T0))), &B, ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, A1));
			}
			else
			{
				P.Box(X, T0, Cw, Ch, FLinearColor(0.05f, 0.048f, 0.044f, 1.f));
				P.Line({ FVector2D(X, T0), FVector2D(X + Cw, T0), FVector2D(X + Cw, T0 + Ch), FVector2D(X, T0 + Ch), FVector2D(X, T0) }, FLinearColor(0.45f, 0.40f, 0.30f), 1.2);
				TArray<FString> Word;
				F.Crew[i].Name.ParseIntoArrayWS(Word);
				for (int32 q = 0; q < Word.Num(); ++q) { P.Text(Word[q], Font(EFace::Serif, 25.0 * K, 20), X + Cw * 0.5, T0 + Ch * 0.40 + q * 40.0 * K, FLinearColor(0.70f, 0.64f, 0.50f), 0.5, false); }
			}
			P.Text(F.Crew[i].Name, Font(EFace::Medium, 20.0 * K, 20), X + Cw * 0.5, T0 + Ch + 18.0 * K, Ivory, 0.5, false);
			P.Text(A9Language::T(F.Crew[i].Role), Font(EFace::Regular, 16.0 * K, 20), X + Cw * 0.5, T0 + Ch + 48.0 * K, Dim, 0.5, false);
		}
		P.Alpha = A2;
		double Yl = T0 + Ch + 120.0 * K, Yr = Yl;
		Say(TEXT("WHAT REALLY HAPPENED"), EFace::Medium, 14.0, X0, Yl, 640.0, Dim); Yl += 6.0 * K;
		Say(F.Real, EFace::Regular, 19.0, X0, Yl, 640.0, Ivory);
		const double X1 = W * 0.5 + 60.0 * K;
		Say(TEXT("IN AETHER9, AN ALTERNATE HISTORY"), EFace::Medium, 14.0, X1, Yr, 640.0, Amber); Yr += 6.0 * K;
		Say(F.Alt, EFace::Regular, 19.0, X1, Yr, 640.0, Ivory);
	}
	P.Alpha = In;
	const FString Ask = S->Stage == EA9SoyuzStage::Plan ? TEXT("E: Choose") : S->Stage == EA9SoyuzStage::Memorial ? TEXT("E: Back to the archive") : TEXT("E: Continue");
	if (S->Stage != EA9SoyuzStage::Memorial || S->StageTime > 6.f) { P.Prompt(A9Language::T(A9Gamepad::Prompt(Ask)), W * 0.5, H * 0.93, 16.0, Ivory, Amber); }
	return Layer + 6;
}
