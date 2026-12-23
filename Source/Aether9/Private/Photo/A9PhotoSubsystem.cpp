// A9PhotoSubsystem.cpp

#include "Photo/A9PhotoSubsystem.h"

#include "Language/A9Language.h"
#include "Gamepad/A9Gamepad.h"
#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Cinematics/A9CinematicDirector.h"
#include "Cinematics/A9FilmSubsystem.h"
#include "Cinematics/A9PrologueDirector.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformProcess.h"
#include "ImageCore.h"
#include "ImageUtils.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/Paths.h"
#include "Radio/A9RadioSubsystem.h"
#include "Rendering/DrawElements.h"
#include "Save/A9SaveStore.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Styling/CoreStyle.h"
#include "UI/A9MenuSubsystem.h"
#include "UnrealClient.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Photo, Log, All);

namespace
{
	constexpr double RangeCm = 12000.0;      // açıldığı yerden en çok 120 m
	const int32 Lenses[] = { 18, 24, 35, 50, 85, 135, 200 };
	const TCHAR* const Looks[] = { TEXT("Natural"), TEXT("Mission 70 mm"), TEXT("Faded Slide"), TEXT("Black and White") };
	const TCHAR* const Focuses[] = { TEXT("Everything Sharp"), TEXT("Center, Soft Background"), TEXT("Center, Very Soft") };
	const TCHAR* const Frames[] = { TEXT("Full Screen"), TEXT("Wide Film 2.39"), TEXT("Square") };
	const TCHAR* const Names[] = { TEXT("Lens"), TEXT("Film"), TEXT("Light"), TEXT("Focus"), TEXT("Frame"), TEXT("Level Horizon") };

	int32 Wrap(int32 V, int32 N) { return ((V % N) + N) % N; }

	/** Uçuşun değişmediğini kanıtlamak için: konum, dönüş, hız. */
	FString Fingerprint(UWorld* W)
	{
		for (TActorIterator<ASpacecraftActor> It(W); It; ++It)
		{
			const FVector L = It->GetActorLocation(), V = It->GetVelocity();
			const FQuat Q = It->GetActorQuat();
			return FString::Printf(TEXT("%.4f %.4f %.4f | %.6f %.6f %.6f %.6f | %.4f %.4f %.4f | t=%.4f"), L.X, L.Y, L.Z, Q.X, Q.Y, Q.Z, Q.W, V.X, V.Y, V.Z, W->GetTimeSeconds());
		}
		return FString::Printf(TEXT("araç yok | t=%.4f"), W->GetTimeSeconds());
	}

	FAutoConsoleCommandWithWorldAndArgs CmdPhoto(TEXT("a9.Foto"), TEXT("ac | kapat | cek | satir <0-5> <yön> | git <ileri> <sağ> <yukarı> | bak <yaw> <pitch> | durum"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9PhotoSubsystem* P = World ? World->GetSubsystem<UA9PhotoSubsystem>() : nullptr;
			if (!P) { return; }
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			auto N = [&Args](int32 i) { return Args.IsValidIndex(i) ? FCString::Atof(*Args[i]) : 0.f; };
			bool bOk = true;
			if (A == TEXT("ac")) { bOk = P->Open(); }
			else if (A == TEXT("kapat")) { P->Close(); }
			else if (A == TEXT("cek")) { bOk = P->Take(); }
			else if (A == TEXT("satir")) { P->Change(FMath::RoundToInt(N(1)), FMath::RoundToInt(N(2))); }
			else if (A == TEXT("git")) { P->Move(FVector(N(1), N(2), N(3)) * 100.0); }
			else if (A == TEXT("bak")) { P->Turn(N(1), N(2), 0.f); }
			UE_LOG(LogA9Photo, Display, TEXT("[A9] FOTO %s: %s | %s | %s"), *A, bOk ? TEXT("tamam") : TEXT("OLMADI"), *P->DebugState(), *Fingerprint(World));
		}));
}

// ---------------------------------------------------------------------------

int32 UA9PhotoWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const UA9PhotoSubsystem* P = GetWorld() ? GetWorld()->GetSubsystem<UA9PhotoSubsystem>() : nullptr;
	if (!P || !P->IsActive()) { return Layer; }
	const FVector2D S = G.GetLocalSize();
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	auto Line = [&](const FString& Raw, int32 Size, double X, double Y, const FLinearColor& C)
	{
		const FString T = A9Language::T(Raw);
		if (T.IsEmpty()) { return; }
		const FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle("Regular", Size);
		const FVector2D W = Measure->Measure(T, F);
		FSlateDrawElement::MakeText(Out, Layer + 2, G.ToPaintGeometry(FVector2f(W.X, W.Y), FSlateLayoutTransform(FVector2f(X, Y))), T, F, ESlateDrawEffect::None, C);
	};
	const FLinearColor Bright(0.90f, 0.87f, 0.78f), Dim(0.50f, 0.49f, 0.45f), Amber(0.95f, 0.62f, 0.22f);
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	if (P->IsPanelShown())
	{
		const double W = 470.0, H = 344.0, X = 48.0, Y = S.Y - H - 48.0;
		FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(X, Y))), White, ESlateDrawEffect::None, FLinearColor(0.012f, 0.012f, 0.011f, 0.80f));
		FSlateDrawElement::MakeBox(Out, Layer + 2, G.ToPaintGeometry(FVector2f(W, 2.f), FSlateLayoutTransform(FVector2f(X, Y))), White, ESlateDrawEffect::None, Amber);
		Line(TEXT("PHOTO MODE"), 15, X + 22.0, Y + 16.0, Amber);
		for (int32 r = 0; r < UA9PhotoSubsystem::RowCount; ++r)
		{
			const bool bOn = r == P->GetRow();
			const double Ry = Y + 54.0 + r * 30.0;
			if (bOn) { FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(FVector2f(W - 24.f, 28.f), FSlateLayoutTransform(FVector2f(X + 12.0, Ry - 3.0))), White, ESlateDrawEffect::None, FLinearColor(0.30f, 0.19f, 0.06f, 0.55f)); }
			Line(P->RowName(r), 14, X + 22.0, Ry, bOn ? Bright : Dim);
			Line(P->RowValue(r), 14, X + 206.0, Ry, bOn ? Amber : Bright);
		}
		const bool bPad = P->IsPad();
		Line(*A9Gamepad::Names(bPad ? TEXT("A  Take photo     Y  Hide this panel     B  Leave") : TEXT("Enter  Take photo     Tab  Hide this panel     Esc  Leave")), 11, X + 22.0, Y + 246.0, Bright);
		Line(*A9Gamepad::Names(bPad ? TEXT("Left stick  Move     Right stick  Look     LB / RB  Down / Up") : TEXT("W A S D  Move     Mouse  Look     Ctrl / Space  Down / Up")), 11, X + 22.0, Y + 268.0, Dim);
		Line(*A9Gamepad::Names(bPad ? TEXT("LT / RT  Tilt     D-pad  Settings") : TEXT("Q / E  Tilt     Arrows  Settings     Shift  Faster")), 11, X + 22.0, Y + 290.0, Dim);
		Line(TEXT("The flight is stopped. Nothing here changes it."), 11, X + 22.0, Y + 312.0, Dim);
	}
	Line(P->GetNotice(), 13, 52.0, 44.0, Amber);
	return Layer + 3;
}

// ---------------------------------------------------------------------------

bool UA9PhotoSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9PhotoSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9PhotoSubsystem, STATGROUP_Tickables); }

void UA9PhotoSubsystem::Deinitialize()
{
	bActive = false;
	Rig = nullptr;
	Widget = nullptr;
	Hidden.Reset();
	Super::Deinitialize();
}

FString UA9PhotoSubsystem::Folder()
{
	if (A9Save::IsTest()) { return FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("Screenshots")); }
	return FPaths::ConvertRelativePathToFull(FString(FPlatformProcess::UserDir()) / TEXT("Aether9") / TEXT("Photos"));
}

bool UA9PhotoSubsystem::CanOpen() const
{
	const UWorld* W = GetWorld();
	const APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr;
	if (bActive || !PC || !PC->PlayerCameraManager) { return false; }
	const UA9MenuSubsystem* Menu = W->GetSubsystem<UA9MenuSubsystem>();
	const UA9FilmSubsystem* Films = W->GetSubsystem<UA9FilmSubsystem>();
	const UA9PrologueDirector* Prologue = W->GetSubsystem<UA9PrologueDirector>();
	const UA9CinematicDirector* Cine = W->GetSubsystem<UA9CinematicDirector>();
	return Menu && Menu->IsSessionActive() && !Menu->IsMenuOpen() && !(Films && Films->IsPlaying()) && !(Prologue && Prologue->IsPlaying()) && !(Cine && Cine->IsPlaying());
}

bool UA9PhotoSubsystem::Open()
{
	if (!CanOpen()) { return false; }
	UWorld* W = GetWorld();
	APlayerController* PC = W->GetFirstPlayerController();
	if (UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this); R && R->IsPanelOpen()) { R->TogglePanel(); }
	const FMinimalViewInfo View = PC->PlayerCameraManager->GetCameraCacheView();
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	SP.ObjectFlags |= RF_Transient;
	Rig = W->SpawnActor<ACameraActor>(ACameraActor::StaticClass(), FTransform(View.Rotation, View.Location), SP);
	if (!Rig) { return false; }
	bWasPaused = UGameplayStatics::IsGamePaused(W);
	UGameplayStatics::SetGamePaused(W, true);
	Before = PC->GetViewTarget();
	Origin = View.Location;
	Base = View.PostProcessSettings;
	Look = Light = Focus = Frame = Row = 0;
	bPanel = true;
	Notice.Reset(); PendingFile.Reset(); NoticeTime = 0.f;
	// Mercek: açılıştaki görüşe en yakın olan.
	const double Now = 18.0 / FMath::Tan(FMath::DegreesToRadians(FMath::Clamp(View.FOV, 10.f, 150.f) * 0.5));
	Lens = 0;
	for (int32 i = 1; i < UE_ARRAY_COUNT(Lenses); ++i) { if (FMath::Abs(Lenses[i] - Now) < FMath::Abs(Lenses[Lens] - Now)) { Lens = i; } }

	TArray<UUserWidget*> All;
	UWidgetBlueprintLibrary::GetAllWidgetsOfClass(W, All, UUserWidget::StaticClass(), true);
	Hidden.Reset(); HiddenWas.Reset();
	for (UUserWidget* U : All) { if (U && U->IsInViewport()) { Hidden.Add(U); HiddenWas.Add(U->GetVisibility()); U->SetVisibility(ESlateVisibility::Hidden); } }
	Widget = CreateWidget<UA9PhotoWidget>(PC, UA9PhotoWidget::StaticClass());
	if (Widget) { Widget->SetVisibility(ESlateVisibility::HitTestInvisible); Widget->AddToViewport(95); }

	PC->FlushPressedKeys();
	PC->SetViewTargetWithBlend(Rig, 0.f);
	bActive = true;
	Apply();
	UE_LOG(LogA9Photo, Display, TEXT("[A9] Fotoğraf modu açıldı: %s"), *Fingerprint(W));
	return true;
}

void UA9PhotoSubsystem::Close()
{
	if (!bActive) { return; }
	bActive = false;
	UWorld* W = GetWorld();
	if (Widget) { Widget->RemoveFromParent(); Widget = nullptr; }
	for (int32 i = 0; i < Hidden.Num(); ++i) { if (Hidden[i]) { Hidden[i]->SetVisibility(HiddenWas[i]); } }
	Hidden.Reset(); HiddenWas.Reset();
	if (APlayerController* PC = W->GetFirstPlayerController())
	{
		AActor* To = Before.IsValid() ? Before.Get() : PC->GetPawn();
		if (To) { PC->SetViewTargetWithBlend(To, 0.f); }
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->UpdateCamera(0.f); }
		PC->FlushPressedKeys();
	}
	if (Rig) { Rig->Destroy(); Rig = nullptr; }
	UE_LOG(LogA9Photo, Display, TEXT("[A9] Fotoğraf modu kapandı, %d kare: %s"), Taken, *Fingerprint(W));
	UGameplayStatics::SetGamePaused(W, bWasPaused);
}

FString UA9PhotoSubsystem::RowName(int32 R) const { return R >= 0 && R < RowCount ? FString(Names[R]) : FString(); }

FString UA9PhotoSubsystem::RowValue(int32 R) const
{
	switch (R)
	{
	case 0: return FString::Printf(TEXT("%d mm"), Lenses[Lens]);
	case 1: return Looks[Look];
	case 2: return Light == 0 ? FString(TEXT("As Seen")) : FString::Printf(TEXT("%+.1f Stops"), Light * 0.5f);
	case 3: return Focuses[Focus];
	case 4: return Frames[Frame];
	case 5: return TEXT("Press Right to Level");
	default: return FString();
	}
}

void UA9PhotoSubsystem::Change(int32 InRow, int32 D)
{
	if (!bActive) { return; }
	Row = FMath::Clamp(InRow, 0, RowCount - 1);
	switch (Row)
	{
	case 0: Lens = FMath::Clamp(Lens + D, 0, static_cast<int32>(UE_ARRAY_COUNT(Lenses)) - 1); break;
	case 1: Look = Wrap(Look + D, UE_ARRAY_COUNT(Looks)); break;
	case 2: Light = FMath::Clamp(Light + D, -6, 6); break;
	case 3: Focus = Wrap(Focus + D, UE_ARRAY_COUNT(Focuses)); break;
	case 4: Frame = Wrap(Frame + D, UE_ARRAY_COUNT(Frames)); break;
	case 5: if (D != 0 && Rig) { FRotator R = Rig->GetActorRotation(); R.Roll = 0.0; Rig->SetActorRotation(R); } break;
	default: break;
	}
	Apply();
}

void UA9PhotoSubsystem::Move(const FVector& LocalCm)
{
	if (!Rig || LocalCm.IsNearlyZero()) { return; }
	const FVector From = Rig->GetActorLocation();
	FVector To = From + Rig->GetActorQuat().RotateVector(LocalCm);
	// Duvar ve zeminden geçmez; başlangıçta bir şeyin içindeyse çıkışı engellemez.
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Photo), true);
	FHitResult H;
	if (GetWorld()->SweepSingleByChannel(H, From, To, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(14.f), Q) && !H.bStartPenetrating)
	{
		const FVector Rest = FVector::VectorPlaneProject(To - H.Location, H.ImpactNormal);
		const FVector Stop = H.Location + H.ImpactNormal * 0.5;
		To = Stop + Rest;
		if (GetWorld()->SweepSingleByChannel(H, Stop, To, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(14.f), Q)) { To = Stop; }
	}
	To = Origin + (To - Origin).GetClampedToMaxSize(RangeCm);
	Rig->SetActorLocation(To);
}

void UA9PhotoSubsystem::Turn(float Yaw, float Pitch, float Roll)
{
	if (!Rig) { return; }
	// Araç yan yatmış olabilir: dönüş kameranın kendi eksenlerinde değil, dünyaya göre yapılır.
	FRotator R = Rig->GetActorRotation();
	R.Yaw += Yaw;
	R.Pitch = FMath::Clamp(FRotator::NormalizeAxis(R.Pitch) + Pitch, -89.0, 89.0);
	R.Roll = FMath::Clamp(FRotator::NormalizeAxis(R.Roll) + Roll, -180.0, 180.0);
	Rig->SetActorRotation(R);
}

void UA9PhotoSubsystem::Apply()
{
	if (!Rig) { return; }
	UCameraComponent* C = Rig->GetCameraComponent();
	C->SetFieldOfView(FMath::RadiansToDegrees(2.0 * FMath::Atan(18.0 / Lenses[Lens])));
	C->bConstrainAspectRatio = Frame != 0;
	C->AspectRatio = Frame == 2 ? 1.f : 2.39f;
	FPostProcessSettings P = Base;
	P.bOverride_MotionBlurAmount = true; P.MotionBlurAmount = 0.f;
	const float E = FMath::Pow(2.f, Light * 0.5f);
	if (Look != 0 || Light != 0)
	{
		// Doygunluk, karşıtlık, ışık rengi, gren, köşe kararması.
		struct FLook { float Sat, Con; FVector3f Gain; float Grain, Vig; };
		static const FLook T[] = { { 1.f, 1.f, FVector3f(1.f, 1.f, 1.f), 0.f, 0.2f }, { 0.90f, 1.08f, FVector3f(1.04f, 1.0f, 0.95f), 0.22f, 0.35f }, { 0.72f, 0.94f, FVector3f(1.10f, 1.0f, 0.86f), 0.35f, 0.55f }, { 0.f, 1.14f, FVector3f(1.f, 1.f, 1.f), 0.30f, 0.45f } };
		const FLook& L = T[Look];
		P.bOverride_ColorGain = true; P.ColorGain = FVector4(L.Gain.X, L.Gain.Y, L.Gain.Z, E);
		if (Look != 0)
		{
			P.bOverride_ColorSaturation = true; P.ColorSaturation = FVector4(L.Sat, L.Sat, L.Sat, 1.0);
			P.bOverride_ColorContrast = true; P.ColorContrast = FVector4(L.Con, L.Con, L.Con, 1.0);
			P.bOverride_FilmGrainIntensity = true; P.FilmGrainIntensity = L.Grain;
			P.bOverride_VignetteIntensity = true; P.VignetteIntensity = L.Vig;
		}
	}
	if (Focus != 0)
	{
		FHitResult H;
		const FVector A = Rig->GetActorLocation(), B = A + Rig->GetActorForwardVector() * 2.0e6;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9PhotoFocus), true);
		const float D = GetWorld()->LineTraceSingleByChannel(H, A, B, ECC_Visibility, Q) ? FMath::Max(H.Distance, 25.f) : 1.0e6f;
		P.bOverride_DepthOfFieldFocalDistance = true; P.DepthOfFieldFocalDistance = D;
		P.bOverride_DepthOfFieldFstop = true; P.DepthOfFieldFstop = Focus == 1 ? 2.8f : 1.2f;
		P.bOverride_DepthOfFieldSensorWidth = true; P.DepthOfFieldSensorWidth = 36.f;
	}
	C->PostProcessSettings = P;
	C->PostProcessBlendWeight = 1.f;
}

bool UA9PhotoSubsystem::Take()
{
	if (!bActive || !PendingFile.IsEmpty() || FScreenshotRequest::IsScreenshotRequested()) { return false; }
	const FString Dir = Folder();
	if (!IFileManager::Get().MakeDirectory(*Dir, true)) { Notice = TEXT("PHOTO FOLDER CANNOT BE CREATED"); NoticeTime = 5.f; return false; }
	PendingFile = Dir / FString::Printf(TEXT("Aether9_%s_%02d.png"), *FDateTime::Now().ToString(TEXT("%Y%m%d_%H%M%S")), (Taken + 1) % 100);
	PendingTime = 0.f;
	FScreenshotRequest::RequestScreenshot(PendingFile, false, false);
	if (UA9MenuSubsystem* M = GetWorld()->GetSubsystem<UA9MenuSubsystem>()) { M->PlayUISound(EA9UISound::Confirm); }
	return true;
}

void UA9PhotoSubsystem::ReadInput(APlayerController* PC, float Dt)
{
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Down = [PC](const FKey& K) { return PC->IsInputKeyDown(K) ? 1.f : 0.f; };
	auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.01f ? V : 0.f; };
	if (Hit({ EKeys::Escape, EKeys::F9, EKeys::Gamepad_FaceButton_Right })) { Close(); return; }
	if (Hit({ EKeys::Enter, EKeys::LeftMouseButton, EKeys::Gamepad_FaceButton_Bottom })) { Take(); }
	if (Hit({ EKeys::Tab, EKeys::Gamepad_FaceButton_Top })) { bPanel = !bPanel; }
	if (Hit({ EKeys::Up, EKeys::Gamepad_DPad_Up })) { Row = Wrap(Row - 1, RowCount); }
	if (Hit({ EKeys::Down, EKeys::Gamepad_DPad_Down })) { Row = Wrap(Row + 1, RowCount); }
	if (Hit({ EKeys::Left, EKeys::Gamepad_DPad_Left })) { Change(Row, -1); }
	if (Hit({ EKeys::Right, EKeys::Gamepad_DPad_Right })) { Change(Row, 1); }
	if (Hit({ EKeys::MouseScrollUp })) { Change(0, 1); }
	if (Hit({ EKeys::MouseScrollDown })) { Change(0, -1); }

	const FVector Pad(Axis(EKeys::Gamepad_LeftY), Axis(EKeys::Gamepad_LeftX), Down(EKeys::Gamepad_RightShoulder) - Down(EKeys::Gamepad_LeftShoulder));
	const FVector2D PadLook(Axis(EKeys::Gamepad_RightX), Axis(EKeys::Gamepad_RightY));
	FVector2D Mouse;
	PC->GetInputMouseDelta(Mouse.X, Mouse.Y);
	if (!Pad.IsNearlyZero() || !PadLook.IsNearlyZero() || Hit({ EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_FaceButton_Top })) { bPad = true; }
	else if (!Mouse.IsNearlyZero() || Hit({ EKeys::W, EKeys::A, EKeys::S, EKeys::D, EKeys::Up, EKeys::Down, EKeys::Left, EKeys::Right, EKeys::Tab })) { bPad = false; }
	const FVector Want = Pad + FVector(Down(EKeys::W) - Down(EKeys::S), Down(EKeys::D) - Down(EKeys::A), Down(EKeys::SpaceBar) - Down(EKeys::LeftControl));
	// Kabinde ağır, dışarıda hızlı: açıldığı yerden uzaklaştıkça hızlanır.
	const double Far = FVector::Dist(Rig->GetActorLocation(), Origin);
	const double Speed = FMath::Clamp(60.0 + Far * 0.6, 60.0, 900.0) * (Down(EKeys::LeftShift) > 0.f || Down(EKeys::Gamepad_LeftThumbstick) > 0.f ? 3.0 : 1.0);
	Move(Want.GetClampedToMaxSize(1.0) * Speed * Dt);
	const float Narrow = FMath::Clamp(35.f / Lenses[Lens], 0.15f, 1.3f);      // uzun mercekte bakış da yavaşlar
	const float Tilt = Down(EKeys::E) - Down(EKeys::Q) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis);
	Turn((static_cast<float>(Mouse.X) * 1.4f + static_cast<float>(PadLook.X) * 80.f * Dt) * Narrow, (static_cast<float>(Mouse.Y) * 1.4f + static_cast<float>(PadLook.Y) * 60.f * Dt) * Narrow, Tilt * 25.f * Dt);
	if (Focus != 0) { Apply(); }
}

void UA9PhotoSubsystem::Tick(float DeltaTime)
{
	UWorld* W = GetWorld();
	APlayerController* PC = W && W->HasBegunPlay() ? W->GetFirstPlayerController() : nullptr;
	if (!PC) { return; }
	if (!bActive)
	{
		if (PC->WasInputKeyJustPressed(EKeys::F9)) { Open(); }
		return;
	}
	const float Dt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);
	ReadInput(PC, Dt);
	if (!bActive) { return; }
	// Oyun duraklarken motor kamerayı güncellemez.
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->UpdateCamera(Dt); }
	if (!PendingFile.IsEmpty())
	{
		// "Kaydedildi" yazısı ancak dosya gerçekten diskteyse çıkar.
		PendingTime += Dt;
		const bool bThere = IFileManager::Get().FileSize(*PendingFile) > 0;
		if (bThere || PendingTime > 6.f)
		{
			if (bThere)
			{
				++Taken;
				// Geniş film ve kare: siyah kenarlar dosyada kalmaz.
				FImage Full, Cut;
				if (Frame != 0 && FImageUtils::LoadImage(*PendingFile, Full))
				{
					Full.ChangeFormat(ERawImageFormat::BGRA8, EGammaSpace::sRGB);
					const double Ratio = Frame == 2 ? 1.0 : 2.39;
					const int32 W0 = Full.SizeX, H0 = Full.SizeY, W1 = FMath::Min(W0, FMath::RoundToInt32(H0 * Ratio)), H1 = FMath::Min(H0, FMath::RoundToInt32(W0 / Ratio));
					Cut.Init(W1, H1, ERawImageFormat::BGRA8, EGammaSpace::sRGB);
					const FColor* Src = reinterpret_cast<const FColor*>(Full.RawData.GetData());
					FColor* Dst = reinterpret_cast<FColor*>(Cut.RawData.GetData());
					for (int32 y = 0; y < H1; ++y) { FMemory::Memcpy(Dst + static_cast<int64>(y) * W1, Src + static_cast<int64>(y + (H0 - H1) / 2) * W0 + (W0 - W1) / 2, W1 * sizeof(FColor)); }
					FImageUtils::SaveImageByExtension(*PendingFile, Cut);
				}
			}
			Notice = bThere ? FString::Printf(TEXT("PHOTO SAVED   %s"), *PendingFile) : FString(TEXT("PHOTO COULD NOT BE SAVED"));
			NoticeTime = 4.f;
			UE_LOG(LogA9Photo, Display, TEXT("[A9] Foto: %s, %.2f sn, %s"), bThere ? TEXT("yazıldı") : TEXT("YAZILAMADI"), PendingTime, *PendingFile);
			PendingFile.Reset();
		}
	}
	if (NoticeTime > 0.f) { NoticeTime -= Dt; if (NoticeTime <= 0.f) { Notice.Reset(); } }
	if (Widget) { Widget->InvalidateLayoutAndVolatility(); }
}

FString UA9PhotoSubsystem::DebugState() const
{
	const FVector L = Rig ? Rig->GetActorLocation() - Origin : FVector::ZeroVector;
	const FRotator R = Rig ? Rig->GetActorRotation() : FRotator::ZeroRotator;
	return FString::Printf(TEXT("açık=%d kare=%d durak=%d kayma=(%.0f %.0f %.0f) yön=(%.0f %.0f %.0f) %s / %s / %s / %s / %s gizli=%d"), bActive ? 1 : 0, Taken, UGameplayStatics::IsGamePaused(GetWorld()) ? 1 : 0, L.X, L.Y, L.Z, R.Pitch, R.Yaw, R.Roll,
		*RowValue(0), *RowValue(1), *RowValue(2), *RowValue(3), *RowValue(4), Hidden.Num());
}
