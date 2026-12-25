// A9OpsRoom.cpp

#include "Operations/A9OpsRoom.h"

#include "Player/AstronautPawn.h"
#include "Gamepad/A9PadGuide.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Moonbase/A9BaseSite.h"
#include "Operations/A9OpsBoard.h"
#include "Operations/A9VectorPen.h"
#include "Radio/A9RadioSubsystem.h"
#include "Sound/SoundBase.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9MenuSubsystem.h"
#include "Core/Aether9CVars.h"
#include "Expedition/A9ExpeditionController.h"
#include "Expedition/A9ExpeditionSave.h"
#include "Mission/A9MissionProgram.h"
#include "Transit/A9TransitBook.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Ops, Log, All);

namespace
{
	const TCHAR* const OpsRoot = TEXT("/Game/Aether9/Operations/");
	// Oda yerelinde, cm (+x pano duvarı, -y bilgisayar tarafı). Tools/a9_oc_mesh.py ile aynı ölçüler.
	const FVector TubeAt(140.3, -112.8, 119.9), TubeEye(78.6, -119.0, 120.6), BoardAt(200.0, 102.0, 150.0), BoardEye(52.0, 102.0, 151.0), HatchAt(-203.0, 0.0, 100.0);
	constexpr float EyeZ = 158.f, TubeScale = 1.25f, BoardScale = 2.f;

	template<class T> T* OpsLoad(const TCHAR* Folder, const TCHAR* Name) { return LoadObject<T>(nullptr, *FString::Printf(TEXT("%s%s/%s.%s"), OpsRoot, Folder, Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet); }
}

AA9OpsRoom::AA9OpsRoom()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	Hull = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Hull"));
	RootComponent = Hull;
	Hull->SetMobility(EComponentMobility::Movable);
	Room = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Room"));
	Things = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Things"));
	Second = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Second"));
	for (UStaticMeshComponent* C : { Room.Get(), Things.Get(), Second.Get() })
	{
		// Işık önceden pişti; güneş içeriye yalnız pencereden bakan gözle girer.
		C->SetupAttachment(Hull);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetLightingChannels(false, false, true);   // 1. kanalda haritanın kokpit dolgusu var
		C->SetCastShadow(false);
		C->SetCullDistance(3500.f);
	}
	// Kapak feneri: karanlık ovada göze yol gösterir (HL2 dersi: önce ışık, sonra yazı).
	Porch = CreateDefaultSubobject<UPointLightComponent>(TEXT("Porch"));
	Porch->SetupAttachment(Hull);
	Porch->SetMobility(EComponentMobility::Movable);
	Porch->SetUseInverseSquaredFalloff(false);
	Porch->SetLightFalloffExponent(2.6f);
	Porch->SetIntensity(9000.f);
	Porch->SetLightColor(FLinearColor(1.f, 0.72f, 0.40f));
	Porch->SetAttenuationRadius(420.f);
	Porch->SetCastShadows(false);
	Porch->SetRelativeLocation(FVector(-262, 0, 205));
	Hum = CreateDefaultSubobject<UAudioComponent>(TEXT("Hum"));
	Hum->SetupAttachment(Hull);
	Hum->bAutoActivate = false;
	Hum->bAllowSpatialization = false;
}

void AA9OpsRoom::Begin(AA9BaseSite* InSite)
{
	Site = InSite;
	const TPair<UStaticMeshComponent*, const TCHAR*> Rows[] = { { Hull, TEXT("SM_OC_Dis") }, { Room, TEXT("SM_OC_Ic") }, { Things, TEXT("SM_OC_Esya") }, { Second, TEXT("SM_OC_Asama2") } };
	Glow.Reset();
	for (const TPair<UStaticMeshComponent*, const TCHAR*>& R : Rows)
	{
		UStaticMesh* M = OpsLoad<UStaticMesh>(TEXT("Meshes"), R.Value);
		if (!M) { UE_LOG(LogA9Ops, Error, TEXT("[A9] EKSIK MODEL: %s"), R.Value); continue; }
		R.Key->SetStaticMesh(M);
		if (R.Key == Hull) { continue; }
		for (int32 k = 0; k < R.Key->GetNumMaterials(); ++k)
		{
			UMaterialInstanceDynamic* D = R.Key->CreateDynamicMaterialInstance(k);
			if (!D) { continue; }
			Glow.Add(D);
			// Malzemenin kendi adıyla ara: içe aktarma yuva adı paketli oyunda yoktur.
			const FString Slot = GetNameSafe(D->Parent.Get());
			if (Slot.Contains(TEXT("OE_Ekran"))) { TubeMat = D; }
			if (Slot.Contains(TEXT("OC_Pano"))) { BoardMat = D; }
		}
	}
	if (!TubeMat || !BoardMat) { UE_LOG(LogA9Ops, Error, TEXT("[A9] Ekran ya da pano malzemesi bulunamadı")); }
	if (USoundBase* S = OpsLoad<USoundBase>(TEXT("Audio"), TEXT("SW_OC_Ugultu"))) { Hum->SetSound(S); }
	FA9OpsRecord& O = A9LunarMemory::Get().Base.Ops;
	if (O.At.IsZero())
	{
		FVector At;
		if (!InSite->LoungePlace(At)) { At = A9LunarMemory::Get().Base.Lander + FVector(1900, -1900, 0); }
		O.At = At;
		// Kapak iniş aracına bakar: ilk görülecek şey odur.
		O.Yaw = static_cast<float>((At - A9LunarMemory::Get().Base.Lander).Rotation().Yaw);
	}
	O.Stage = FMath::Max(1, O.Stage);
	SetActorLocationAndRotation(O.At + FVector(0, 0, 66), FRotator(0, O.Yaw, 0));
	Second->SetVisibility(O.Stage >= 2);
	UE_LOG(LogA9Ops, Display, TEXT("[A9] Görev merkezi: %s, yön %.0f, aşama %d, %d plan"), *O.At.ToCompactString(), O.Yaw, O.Stage, O.Log.Num());
}

void AA9OpsRoom::Sound(const TCHAR* Name, float Volume, float InPitch) const
{
	if (USoundBase* S = OpsLoad<USoundBase>(TEXT("Audio"), Name)) { UGameplayStatics::PlaySound2D(this, S, Volume * UA9RadioSubsystem::Ambient(this), InPitch); }
}

FString AA9OpsRoom::Prompt(const FVector& P) const
{
	const FVector L = GetActorTransform().InverseTransformPositionNoScale(P);
	return FVector::Dist2D(L, FVector(-290, 0, 0)) < 210.0 ? FString(TEXT("E: Go into OPS-01")) : FString();
}

bool AA9OpsRoom::Use(const FVector& P)
{
	if (bInside) { return true; }
	if (Prompt(P).IsEmpty()) { return false; }
	Enter(true);
	return true;
}

void AA9OpsRoom::CheckStage(bool bTell)
{
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	const int32 Want = A9Ops::StageReady(B);
	if (Want <= B.Ops.Stage) { return; }
	B.Ops.Stage = Want;
	Second->SetVisibility(true);
	Drawn = 0;
	if (bTell && Note) { Note->Strip = { TEXT("NEW EQUIPMENT IN THIS ROOM"), TEXT("Radar console, plotting desk, radio rack") }; NoteLeft = 7.f; }
	UE_LOG(LogA9Ops, Display, TEXT("[A9] Görev merkezi aşaması: %d"), Want);
	A9LunarMemory::Save();
}

void AA9OpsRoom::Enter(bool bIn)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || bIn == bInside) { return; }
	bInside = bIn;
	A9Ops::bKeyboardBusy = false;
	if (!bIn)
	{
		bOutside = false;
		Hum->Stop();
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.5f, FLinearColor::Black); }
		if (Note) { Note->RemoveFromParent(); Note = nullptr; }
		TubeRT = nullptr; BoardRT = nullptr;
		A9LunarMemory::Save();
		return;
	}
	if (!Eye)
	{
		Eye = GetWorld()->SpawnActor<ACameraActor>();
		if (!Eye) { bInside = false; return; }
		Eye->GetCameraComponent()->bConstrainAspectRatio = false;
		if (const AActor* V = PC->GetViewTarget()) { if (const UCameraComponent* C = V->FindComponentByClass<UCameraComponent>()) { Eye->GetCameraComponent()->PostProcessSettings = C->PostProcessSettings; } }
	}
	auto Target = [this](int32 W, int32 H) { UTextureRenderTarget2D* R = UKismetRenderingLibrary::CreateRenderTarget2D(this, W, H, RTF_RGBA8_SRGB, FLinearColor::Black, false); if (R) { R->Filter = TF_Bilinear; } return R; };   // tuval çizimi ara boyları üretmez: süzme malzemede yapılır
	TubeRT = Target(FMath::RoundToInt(FA9OpsTerminal::W * TubeScale), FMath::RoundToInt(FA9OpsTerminal::H * TubeScale));
	BoardRT = Target(FMath::RoundToInt(A9OpsBoard::W * BoardScale), FMath::RoundToInt(A9OpsBoard::H * BoardScale));
	BoardTex = OpsLoad<UTexture2D>(TEXT("Textures"), TEXT("T_OC_Pano"));
	if (TubeMat && TubeRT) { TubeMat->SetTextureParameterValue(TEXT("Goruntu"), TubeRT); }
	if (BoardMat && BoardRT) { BoardMat->SetTextureParameterValue(TEXT("Goruntu"), BoardRT); }
	Term.Start(A9LunarMemory::Get().Base);
	View = EView::Walk;
	Stand = FVector2D(-140.0, 10.0);
	Yaw = -6.f; Pitch = -5.f; Blend = 1.f; Warm = 0.f; Drawn = 0; DrawIn = 0.f;
	Before = PC->GetViewTarget();
	Eye->Tags.AddUnique(AAstronautPawn::AwayTag);
	PC->SetViewTargetWithBlend(Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.0f, FLinearColor::Black); }
	Note = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
	if (Note) { Note->Strip = { TEXT("OPS-01"), TEXT("Walk to the computer or to the board      Q: Leave") }; Note->AddToViewport(9); }
	NoteLeft = 6.f;
	Hum->Play();
	Sound(TEXT("SW_OC_Role"), 0.5f);
	CheckStage(true);
	UE_LOG(LogA9Ops, Display, TEXT("[A9] Görev merkezine girildi"));
}

AA9OpsRoom::ELook AA9OpsRoom::LookingAt() const
{
	if (View != EView::Walk) { return ELook::None; }
	const FVector From(Stand.X, Stand.Y, EyeZ), Dir = FRotator(Pitch, Yaw, 0).Vector();
	auto On = [&](const FVector& At, double Reach, double Dot) { const FVector D = At - From; return D.Size() < Reach && FVector::DotProduct(D.GetSafeNormal(), Dir) > Dot; };
	if (On(TubeAt - FVector(0, 0, 14), 235.0, 0.93)) { return ELook::Computer; }
	if (On(BoardAt, 330.0, 0.86)) { return ELook::Board; }
	if (On(HatchAt, 330.0, 0.86)) { return ELook::Hatch; }
	return ELook::None;
}

void AA9OpsRoom::SetView(EView V)
{
	A9Ops::bKeyboardBusy = V == EView::Screen;
	if (V == View) { return; }
	View = V;
	Blend = 0.f;
	NoteLeft = 0.f;
	if (V == EView::Screen) { Sound(TEXT("SW_OC_Koltuk"), 0.4f); DrawIn = 0.f; }
	else if (V == EView::Walk) { Yaw = Stand.X > -20.0 ? Yaw : -10.f; Pitch = -4.f; }
}

void AA9OpsRoom::Keys(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return true; } } return false; };
	if (View == EView::Screen)
	{
		const bool bType = Term.Typing(), bFast = Held({ EKeys::LeftShift, EKeys::RightShift, EKeys::Gamepad_LeftShoulder });
		auto Send = [&](EA9OpsKey K) { if (!Term.Key(K, B)) { SetView(EView::Walk); } };
		if (bTestPress && Term.RightNow()) { bTestPress = false; Send(EA9OpsKey::Enter); }
		else if (Hit({ EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom })) { Send(EA9OpsKey::Enter); }
		else if (Hit({ EKeys::Gamepad_FaceButton_Right })) { Send(EA9OpsKey::Back); }
		else if (Hit({ EKeys::BackSpace })) { Send(bType && Term.HasEntry() ? EA9OpsKey::Erase : EA9OpsKey::Back); }
		else if (Hit({ EKeys::Tab, EKeys::Gamepad_RightShoulder })) { Send(EA9OpsKey::Tab); }
		else if (Hit({ EKeys::Gamepad_FaceButton_Left }) || (!bType && Hit({ EKeys::M }))) { Send(EA9OpsKey::Mode); }
		else if (Hit({ EKeys::Gamepad_FaceButton_Top }) || (!bType && Hit({ EKeys::H }))) { Send(EA9OpsKey::Idea); }
		// Ok tuşları basılı tutulunca tekrarlar.
		auto Stick = [PC](const FKey& K) { return PC->GetInputAnalogKeyState(K); };
		const float Sx = Stick(EKeys::Gamepad_LeftX), Sy = Stick(EKeys::Gamepad_LeftY);
		const int32 Lean = FMath::Max(FMath::Abs(Sx), FMath::Abs(Sy)) < 0.55f ? 0 : (FMath::Abs(Sy) > FMath::Abs(Sx) ? (Sy > 0.f ? 1 : 2) : (Sx < 0.f ? 3 : 4));
		const int32 Dir = Lean ? Lean : Held({ EKeys::Up, EKeys::Gamepad_DPad_Up }) ? 1 : (Held({ EKeys::Down, EKeys::Gamepad_DPad_Down }) ? 2 : (Held({ EKeys::Left, EKeys::Gamepad_DPad_Left }) ? 3 : (Held({ EKeys::Right, EKeys::Gamepad_DPad_Right }) ? 4 : 0)));
		const bool bNew = Hit({ EKeys::Up, EKeys::Down, EKeys::Left, EKeys::Right, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Right }) || (Lean != 0 && Lean != LeanWas);
		LeanWas = Lean;
		Repeat -= Dt;
		if (Dir && (bNew || Repeat <= 0.f)) { Repeat = bNew ? 0.38f : 0.055f; Send(Dir == 1 ? EA9OpsKey::Up : (Dir == 2 ? EA9OpsKey::Down : (Dir == 3 ? (bFast ? EA9OpsKey::FastLeft : EA9OpsKey::Left) : (bFast ? EA9OpsKey::FastRight : EA9OpsKey::Right)))); }
		if (bType)
		{
			static const TPair<FKey, const TCHAR*> Digits[] = { { EKeys::Zero, TEXT("0)") }, { EKeys::One, TEXT("11") }, { EKeys::Two, TEXT("22") }, { EKeys::Three, TEXT("33") }, { EKeys::Four, TEXT("44") }, { EKeys::Five, TEXT("55") }, { EKeys::Six, TEXT("6^") }, { EKeys::Seven, TEXT("7/") }, { EKeys::Eight, TEXT("8*") }, { EKeys::Nine, TEXT("9(") },
				{ EKeys::NumPadZero, TEXT("00") }, { EKeys::NumPadOne, TEXT("11") }, { EKeys::NumPadTwo, TEXT("22") }, { EKeys::NumPadThree, TEXT("33") }, { EKeys::NumPadFour, TEXT("44") }, { EKeys::NumPadFive, TEXT("55") }, { EKeys::NumPadSix, TEXT("66") }, { EKeys::NumPadSeven, TEXT("77") }, { EKeys::NumPadEight, TEXT("88") }, { EKeys::NumPadNine, TEXT("99") },
				{ EKeys::Period, TEXT("..") }, { EKeys::Comma, TEXT("..") }, { EKeys::Decimal, TEXT("..") }, { EKeys::Hyphen, TEXT("--") }, { EKeys::Subtract, TEXT("--") }, { EKeys::Add, TEXT("++") }, { EKeys::Equals, TEXT("=+") }, { EKeys::Multiply, TEXT("**") }, { EKeys::Divide, TEXT("//") }, { EKeys::Slash, TEXT("//") }, { EKeys::SpaceBar, TEXT("  ") } };
			for (const TPair<FKey, const TCHAR*>& K : Digits) { if (PC->WasInputKeyJustPressed(K.Key)) { Term.Type(K.Value[bFast ? 1 : 0]); } }
			static const FKey Letters[] = { EKeys::A, EKeys::B, EKeys::C, EKeys::D, EKeys::E, EKeys::F, EKeys::G, EKeys::H, EKeys::I, EKeys::J, EKeys::K, EKeys::L, EKeys::M, EKeys::N, EKeys::O, EKeys::P, EKeys::Q, EKeys::R, EKeys::S, EKeys::T, EKeys::U, EKeys::V, EKeys::W, EKeys::X, EKeys::Y, EKeys::Z };
			for (int32 i = 0; i < 26; ++i) { if (PC->WasInputKeyJustPressed(Letters[i])) { Term.Type(static_cast<TCHAR>(TEXT('A') + i)); } }
			if (PC->WasInputKeyJustPressed(EKeys::LeftBracket)) { Term.Type(TEXT('(')); }
			if (PC->WasInputKeyJustPressed(EKeys::RightBracket)) { Term.Type(TEXT(')')); }
		}
		return;
	}
	if (View == EView::Board)
	{
		if (Hit({ EKeys::E, EKeys::Q, EKeys::BackSpace, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right })) { SetView(EView::Walk); }
		return;
	}
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.01f ? V : 0.f; };
	Yaw = FRotator::NormalizeAxis(Yaw + MX * 1.4f + Axis(EKeys::Gamepad_RightX) * 110.f * Dt);
	Pitch = FMath::Clamp(Pitch + MY * 1.4f + Axis(EKeys::Gamepad_RightY) * 80.f * Dt, -60.f, 60.f);
	FVector2D Go((Held({ EKeys::W, EKeys::Up }) ? 1.0 : 0.0) - (Held({ EKeys::S, EKeys::Down }) ? 1.0 : 0.0) + Axis(EKeys::Gamepad_LeftY), (Held({ EKeys::D, EKeys::Right }) ? 1.0 : 0.0) - (Held({ EKeys::A, EKeys::Left }) ? 1.0 : 0.0) + Axis(EKeys::Gamepad_LeftX));
	if (Go.SizeSquared() > 0.02)
	{
		if (Go.SizeSquared() > 1.0) { Go.Normalize(); }
		const FVector D = FRotator(0, Yaw, 0).RotateVector(FVector(Go.X, Go.Y, 0.0)) * 125.0 * Dt;
		FVector2D To = Stand + FVector2D(D);
		// Serbest zemin: masanın, konsolların ve sandıkların önü; koltuğun çevresinden kayılır.
		const bool bMore = A9LunarMemory::Get().Base.Ops.Stage >= 2;
		To.X = FMath::Clamp(To.X, -150.0, 108.0);
		To.Y = FMath::Clamp(To.Y, bMore && To.X < 10.0 ? -92.0 : -128.0, bMore ? 92.0 : 150.0);
		if (To.Y < -10.0) { To.X = FMath::Min(To.X, 62.0); }
		const FVector2D Seat(46.0, -10.0), Off = To - Seat;
		if (Off.Size() < 52.0) { To = Seat + Off.GetSafeNormal() * 52.0; }
		StepLeft -= static_cast<float>((To - Stand).Size());
		Stand = To;
		if (StepLeft <= 0.f) { StepLeft = 62.f; Sound(TEXT("SW_OC_Adim"), 0.22f, FMath::FRandRange(0.92f, 1.08f)); }
	}
	const ELook L = LookingAt();
	if (Note && L != ELook::None) { Note->Strip = { TEXT(""), L == ELook::Computer ? TEXT("E: Use the computer") : (L == ELook::Board ? TEXT("E: Look at the board") : TEXT("E: Leave")) }; NoteLeft = FMath::Max(NoteLeft, 0.35f); }
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, TEXT("Ops"), {
			{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Walk") },
			{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
			{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), TEXT("Use") },
			{ { EKeys::Gamepad_FaceButton_Right }, TEXT("Q"), TEXT("Leave the room") } }, 2);
	}
	if (Hit({ EKeys::Q, EKeys::Gamepad_FaceButton_Right })) { Enter(false); return; }
	if (Hit({ EKeys::E, EKeys::Enter, EKeys::LeftMouseButton, EKeys::Gamepad_FaceButton_Bottom }))
	{
		if (L == ELook::Computer) { SetView(EView::Screen); } else if (L == ELook::Board) { SetView(EView::Board); } else if (L == ELook::Hatch) { Enter(false); }
	}
}

void AA9OpsRoom::DrawScreen(float Dt)
{
	if (!TubeRT) { return; }
	Term.Tick(Dt);
	Term.TimeRefresh(A9LunarMemory::Get().Base);
	DrawIn -= Dt;
	if (DrawIn > 0.f) { return; }
	DrawIn = View == EView::Screen ? (Term.Playing() ? 1.f / 30.f : 1.f / 12.f) : 0.5f;
	const double T0 = FPlatformTime::Seconds();
	UKismetRenderingLibrary::ClearRenderTarget2D(this, TubeRT, FLinearColor::Black);
	UCanvas* Canvas = nullptr;
	FVector2D Size;
	FDrawToRenderTargetContext Ctx;
	UKismetRenderingLibrary::BeginDrawCanvasToRenderTarget(this, TubeRT, Canvas, Size, Ctx);
	if (Canvas) { FA9VectorPen P(TubeScale, 1.15f, 0.f); Term.Draw(P, A9LunarMemory::Get().Base); P.Flush(Canvas, true); }
	UKismetRenderingLibrary::EndDrawCanvasToRenderTarget(this, Ctx);
	++Redraws;
	DrawMs += (FPlatformTime::Seconds() - T0) * 1000.0;
}

void AA9OpsRoom::DrawBoard()
{
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	// Girişten hemen sonra bir kez daha çizilir: doku ilk karelerde henüz yüklenmemiş olabilir.
	const uint32 Now = A9OpsBoard::Stamp(B) * 4u + (Warm > 1.2f ? 2u : 1u);
	if (!BoardRT || Warm < 0.1f || Now == Drawn) { return; }
	Drawn = Now;
	UCanvas* Canvas = nullptr;
	FVector2D Size;
	FDrawToRenderTargetContext Ctx;
	UKismetRenderingLibrary::BeginDrawCanvasToRenderTarget(this, BoardRT, Canvas, Size, Ctx);
	if (Canvas)
	{
		if (BoardTex) { Canvas->K2_DrawTexture(BoardTex, FVector2D::ZeroVector, Size, FVector2D::ZeroVector, FVector2D(1.0, 576.0 / 1024.0), FLinearColor::White, BLEND_Opaque); }
		{ FA9VectorPen P(BoardScale, 0.80f, 0.f); A9OpsBoard::Under(P); P.Flush(Canvas, false); }
		if (BoardTex) { for (int32 i = 0; i < 4; ++i) { const A9OpsBoard::FPhoto& F = A9OpsBoard::Photos[i]; Canvas->K2_DrawTexture(BoardTex, FVector2D(F.X, F.Y) * BoardScale, FVector2D(F.Size, F.Size * 0.75f) * BoardScale, FVector2D((i * 256.0 + 1.0) / 1024.0, 641.0 / 1024.0), FVector2D(254.0 / 1024.0, 190.0 / 1024.0), FLinearColor::White, BLEND_Opaque, F.Deg, FVector2D::ZeroVector); } }
		{ FA9VectorPen P(BoardScale, 1.15f, 0.f); A9OpsBoard::Over(P, B); P.Flush(Canvas, false); }
	}
	UKismetRenderingLibrary::EndDrawCanvasToRenderTarget(this, Ctx);
}

void AA9OpsRoom::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bInside || !Eye) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	const UA9RadioSubsystem* Radio = UA9RadioSubsystem::Get(this);
	const bool bBusy = !PC || (Menu && Menu->IsMenuOpen()) || (Radio && Radio->IsPanelOpen());
	// Floresan: birkaç kez kırpışır, sonra yanar. Bilgisayar her zaman açıktır.
	Warm = FMath::Min(Warm + Dt, 5.f);
	const float Tube = Warm < 0.35f ? 0.10f : (Warm < 1.5f ? (FMath::Frac(FMath::Sin(FMath::FloorToFloat(Warm * 17.f) * 12.9898f) * 43758.5f) > 0.55f ? 0.85f : 0.16f) : 1.f - 0.10f * FMath::Exp(-(Warm - 1.5f) * 1.6f));
	for (UMaterialInstanceDynamic* D : Glow) { if (D) { D->SetScalarParameterValue(TEXT("Guc"), Tube); } }
	NoteLeft -= Dt;
	if (!bBusy) { Keys(Dt); if (!bInside) { return; } }
	if (Note) { Note->SetVisibility(bBusy || bOutside || View != EView::Walk ? ESlateVisibility::Hidden : ESlateVisibility::HitTestInvisible); Note->SetRenderOpacity(FMath::Clamp(NoteLeft, 0.f, 1.f)); }

	switch (Term.TakeSound())
	{
	case 1: Sound(*FString::Printf(TEXT("SW_OC_Tus_%d"), FMath::RandRange(1, 3)), 0.32f, FMath::FRandRange(0.95f, 1.05f)); break;
	case 2: Sound(TEXT("SW_OC_Role"), 0.45f); break;
	case 3: Sound(TEXT("SW_OC_Ret"), 0.35f); break;
	case 4: Sound(TEXT("SW_OC_Yazici"), 0.5f); PrintLeft = 2.6f; break;
	default: break;
	}
	{ A9Transit::FAsk Ask; A9Transit::FQuote Fare; int32 Way = 0; if (Term.TakeTravel(Ask, Fare, Way) && Travel(Ask, Fare, Way)) { return; } }
	if (Term.TakeFiled()) { CheckStage(false); if (Site.IsValid()) { A9LunarMemory::Save(); } }
	DrawScreen(Dt);
	DrawBoard();

	const FTransform T = GetActorTransform();
	if (bOutside) { const FVector E = T.TransformPositionNoScale(FVector(-620, 560, 210)); Eye->SetActorLocationAndRotation(E, (T.TransformPositionNoScale(FVector(-20, 0, 95)) - E).Rotation()); Eye->GetCameraComponent()->SetFieldOfView(62.f); return; }
	// Göz: yürürken ayakta, ekranda ve panoda yaklaşır.
	const float Breath = 0.30f * FMath::Sin(Clock * 1.4f);
	FVector At = FVector(Stand.X, Stand.Y, EyeZ + Breath);
	FRotator To(Pitch, Yaw, 0);
	float Fov = 74.f;
	if (View == EView::Screen) { At = TubeEye + FVector(0, 0, Breath * 0.3f); To = (TubeAt - At).Rotation(); Fov = 51.f; }
	if (View == EView::Board) { At = BoardEye + FVector(0, 0, Breath * 0.5f); To = (BoardAt - At).Rotation(); Fov = 66.f; }
	if (Blend < 1.f)
	{
		Blend = FMath::Min(1.f, Blend + Dt / 0.75f);
		const float U = FMath::InterpEaseInOut(0.f, 1.f, Blend, 2.4f) , K = Blend >= 1.f ? 1.f : FMath::Clamp(U * 0.35f + Dt * 5.f, 0.f, 1.f);
		EyeAt = FMath::Lerp(EyeAt, At, K);
		EyeTo = FQuat::Slerp(EyeTo.Quaternion(), To.Quaternion(), K).Rotator();
		EyeFov = FMath::Lerp(EyeFov, Fov, K);
		EyeTo.Roll = 0.f;
	}
	else { EyeAt = At; EyeTo = To; EyeFov = Fov; }
	Eye->SetActorLocationAndRotation(T.TransformPositionNoScale(EyeAt), (T.GetRotation() * EyeTo.Quaternion()).Rotator());
	Eye->GetCameraComponent()->SetFieldOfView(EyeFov);
}

/**
 * TRAVEL sayfasından yola çıkış. Anında yolculukta ücret ve saat kayda geçer, oyuncu varış yerinde uyanır; ötekilerde aynı yol gerçekten uçulur.
 * Yarım kalan bir sefer varsa hiçbir şey ezilmez: önce o biter.
 */
bool AA9OpsRoom::Travel(const A9Transit::FAsk& Ask, const A9Transit::FQuote& Fare, int32 Way)
{
	UWorld* World = GetWorld();
	UA9MenuSubsystem* Menu = World ? World->GetSubsystem<UA9MenuSubsystem>() : nullptr;
	UA9MissionProgram* Program = World ? World->GetSubsystem<UA9MissionProgram>() : nullptr;
	if (!Menu || !Program) { return false; }
	if (FA9ExpeditionRecord Old; A9ExpeditionSave::Read(Old) && Old.Phase != EA9ExPhase::Complete && Old.Phase != EA9ExPhase::Failed)
	{
		Term.Refuse(TEXT("AN EXPEDITION IS WAITING FOR YOU. FINISH IT FIRST."));
		Sound(TEXT("SW_OC_Ret"), 0.35f);
		return false;
	}
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	const FA9ExpeditionRecord Here = Program->Expedition();
	EA9ExPhase First = EA9ExPhase::LunarAscent;
	if (Way == A9TransitBook::Instant)
	{
		A9TransitBook::Settle(B, Ask, Fare, Aether9CVars::IsEasyMode());
		First = Ask.To == A9Transit::EarthBase ? EA9ExPhase::Preflight : (Ask.To == A9Transit::Meridian ? EA9ExPhase::Station : EA9ExPhase::LunarOrbit);
	}
	A9LunarMemory::Save();
	UE_LOG(LogA9Ops, Display, TEXT("[A9] YOLCULUK %s -> %s, %s, %.1f gün, %.1f t yakıt, bütçe %.0f"), A9Transit::StopName(Ask.From), A9Transit::StopName(Ask.To), A9TransitBook::WayName(Way), Fare.Days, Fare.AllFuel() / 1000.0, B.Budget);
	Program->Select(UA9MissionProgram::Find(TEXT("Expedition")));
	Program->Expedition() = First == EA9ExPhase::LunarAscent ? Here : FA9ExpeditionRecord();
	Menu->StartExpeditionAt(First);        // bu oda da burada kapanır: bundan sonra üyelere dokunulmaz
	if (Way != A9TransitBook::Instant) { if (AA9ExpeditionController* Flight = AA9ExpeditionController::Find(World)) { Flight->ApplyWay(Way); } }
	return true;
}

FString AA9OpsRoom::Debug(const TArray<FString>& Args)
{
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	auto Num = [&Args](int32 I) { return Args.IsValidIndex(I) ? FCString::Atod(*Args[I]) : 0.0; };
	if (A == TEXT("gir")) { Enter(true); }
	else if (A == TEXT("cik")) { Enter(false); }
	else if (A == TEXT("ekran")) { SetView(EView::Screen); }
	else if (A == TEXT("pano")) { SetView(EView::Board); }
	else if (A == TEXT("yuru")) { SetView(EView::Walk); }
	else if (A == TEXT("bak")) { Yaw = static_cast<float>(Num(1)); Pitch = static_cast<float>(Num(2)); }
	else if (A == TEXT("yer")) { Stand = FVector2D(Num(1), Num(2)); }
	else if (A == TEXT("yaz") && Args.Num() > 1) { for (const TCHAR C : Args[1]) { Term.Type(C); } }
	else if (A == TEXT("zaman")) { Term.DebugTime(FMath::Clamp(static_cast<int32>(Num(1)), 0, 4)); }
	else if (A == TEXT("plan")) { Term.DebugPlan(B, static_cast<int32>(Num(1)) - 1, Num(2), Num(3), Num(4)); }
	else if (A == TEXT("yol")) { SetView(EView::Screen); Term.DebugTravel(B, static_cast<int32>(Num(1)), static_cast<int32>(Num(2))); if (Num(3) > 0.0) { Term.Key(EA9OpsKey::Enter, B); } }
	else if (A == TEXT("bas")) { bTestPress = true; }
	else if (A == TEXT("oyna")) { SetView(EView::Screen); Term.DebugPlay(B, static_cast<int32>(Num(1)) - 1); }
	else if (A == TEXT("dis")) { if (!bInside) { Enter(true); } bOutside = !bOutside; }
	else if (A == TEXT("asama")) { B.Ops.Stage = FMath::Clamp(static_cast<int32>(Num(1)), 1, A9Ops::LastStage); Second->SetVisibility(B.Ops.Stage >= 2); Drawn = 0; }
	return FString::Printf(TEXT("içeride %d, bakış %d, yer %.0f %.0f, hedef %d, aşama %d, çözülen %d, plan %d, bütçe %.0f, kargo %.0f sa, ekran %d çizim %.2f ms | %s"), bInside ? 1 : 0, static_cast<int32>(View), Stand.X, Stand.Y, static_cast<int32>(LookingAt()), B.Ops.Stage, A9Ops::DoneCount(B), B.Ops.Log.Num(), B.Budget, A9Ops::CargoHours(B), Redraws, Redraws ? DrawMs / Redraws : 0.0, *Term.State());
}

void AA9OpsRoom::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Reason == EEndPlayReason::Destroyed) { Enter(false); }
	if (Note) { Note->RemoveFromParent(); Note = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	Super::EndPlay(Reason);
}
