// A9ExpeditionMap.cpp - Beyaz maket harita: M ya da yön tuşunun aşağısı açar; seçilen yere gidilir ya da görev başlar. Hiçbir görev kendiliğinden başlamaz.

#include "Expedition/A9ExpeditionController.h"
#include "Core/A9Crossing.h"

#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "TimerManager.h"
#include "UI/A9MapTable.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Roam, Log, All);

bool AA9ExpeditionController::IsMapOpen() const { return MapTable && MapTable->IsOpen(); }

/** Harita elde açılır: yürürken ya da araç dururken. */
FString AA9ExpeditionController::ArriveAt;

void AA9ExpeditionController::OpenMap(bool bOpen)
{
	if (!bOpen) { if (IsMapOpen()) { MapTable->Close(); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kayit"), 0.12f, 0.8f); } return; }
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (IsMapOpen() || !bWalk || !PC || MapGo >= 0) { return; }
	if (!MapTable)
	{
		MapTable = CreateWidget<UA9MapTable>(PC, UA9MapTable::StaticClass());
		if (!MapTable) { UE_LOG(LogA9Roam, Error, TEXT("[A9] HARITA kurulamadı")); return; }
		MapTable->AddToViewport(12);
	}
	MapTable->Open(UA9MapTable::Pins().IndexOfByPredicate([this](const UA9MapTable::FPin& P) { return P.Id == (AtHome() ? TEXT("ev") : AtTown() ? TEXT("kasaba") : TEXT("us")); }), bMapPad);
	WalkSpeed = FVector::ZeroVector;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kayit"), 0.14f);
}

/** true: harita açık ya da yolculuk sürüyor, yürüyüş bu karede girdi almaz. */
bool AA9ExpeditionController::TickMap(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return false; }
	if (MapGo >= 0)
	{
		MapFor += Dt;
		if (MapFor < 0.75f) { return true; }
		const int32 To = MapGo;
		MapGo = -1;
		GoToPin(To);
		return true;
	}
	if (IsMenuUp()) { return IsMapOpen(); }
	auto Hit = [&](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	if (!IsMapOpen())
	{
		const bool bStill = !bDriving || FMath::Abs(DriveV) < 0.4;
		if (LiftSide == 0 || bHeli || bCrane || bMoto || bBike || bSeated || bAboard || bChair || bTyping || bRelief || !bStill) { return false; }
		const bool bPadKey = Hit({ EKeys::Gamepad_DPad_Down });
		if (bPadKey || Hit({ EKeys::M })) { bMapPad = bPadKey; OpenMap(true); return IsMapOpen(); }
		return false;
	}
	const bool bLeft = Hit({ EKeys::Left, EKeys::A, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftStick_Left }), bRight = Hit({ EKeys::Right, EKeys::D, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_LeftStick_Right });
	const bool bUp = Hit({ EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up }), bDown = Hit({ EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down });
	if (Hit({ EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Left, EKeys::Gamepad_LeftStick_Right, EKeys::Gamepad_LeftStick_Up, EKeys::Gamepad_LeftStick_Down })) { bMapPad = true; }
	else if (Hit({ EKeys::Left, EKeys::Right, EKeys::Up, EKeys::Down, EKeys::W, EKeys::A, EKeys::S, EKeys::D })) { bMapPad = false; }
	MapTable->SetPad(bMapPad);
	bool bNew = false;
	if (bLeft || bRight || bUp || bDown) { bNew = MapTable->Step(bLeft ? -1.f : bRight ? 1.f : 0.f, bLeft || bRight ? 0.f : bUp ? -1.f : 1.f); }
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	if (MX != 0.f || MY != 0.f) { bMapPad = false; bNew |= MapTable->Slide(MX * 14.f, -MY * 14.f); }
	if (bNew) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik"), 0.45f, 1.3f); }
	if (Hit({ EKeys::Q, EKeys::M, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { OpenMap(false); return true; }
	if (Hit({ EKeys::E, EKeys::Enter, EKeys::SpaceBar, EKeys::LeftMouseButton, EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Left }))
	{
		MapGo = MapTable->GetPin(); MapFor = 0.f;
		OpenMap(false);
		Fade(0.f, 1.f, 0.6f);
	}
	return true;
}

/** Seçilen yuvaya gider. Motosiklet yere sığıyorsa yanında gelir: kimse bir yerde mahsur kalmaz. */
void AA9ExpeditionController::GoToPin(int32 Pin)
{
	if (!UA9MapTable::Pins().IsValidIndex(Pin)) { Fade(1.f, 0.f, 0.8f); return; }
	const FString Id = UA9MapTable::Pins()[Pin].Id;
	UE_LOG(LogA9Roam, Display, TEXT("[A9] HARITA seçildi: %s"), *Id);
	if (Id == TEXT("deniz"))
	{
		// Bu denetleyici yok olacağı için kurtarma görevi bir sonraki karede kurulur.
		GetWorld()->GetTimerManager().SetTimerForNextTick(FTimerDelegate::CreateLambda([W = TWeakObjectPtr<UWorld>(GetWorld())]() { if (!W.IsValid()) { return; } if (AA9ExpeditionController* Old = Find(W.Get())) { Old->Destroy(); } TakeOver(W.Get()); }));
		return;
	}
	if (Id == TEXT("ev") || Id == TEXT("kasaba"))      // ev ve kasaba artık yeni Dünya haritasındadır
	{
		if (UA9Crossing* Crossing = UA9Crossing::Get(GetWorld()); Crossing && UA9Crossing::Ready() && Crossing->ToEarth(Id)) { return; }
	}
	if (bDriving) { LeaveVan(); }
	if (Id == TEXT("rampa"))
	{
		bOnDuty = true; bMorning = false;
		if (LiftSide < -1) { LeaveTunnel(); }
		Fade(1.f, 0.f, 1.4f);
		return;
	}
	if (Silo.Num() && Id != TEXT("silo")) { ClearSilo(); }
	if (LiftSide >= -1) { EnterTunnel(); }
	else if (IsIndoors()) { PassIndoor(-1); }
	bOnDuty = false; bMorning = false;
	if (Id == TEXT("ev")) { StartAtHome(); Fade(1.f, 0.f, 1.4f); return; }
	if (Id == TEXT("kasaba")) { PutInTown(24.6, 9.2)      /* kaldırım: araba yolunun ortasında başlanmaz */; }
	else if (Id == TEXT("future")) { PutAtHome(-892.0, 13.0); WalkYaw = 80.f; }      // sokağın ağzı, evlere bakarak
	else if (Id == TEXT("may")) { PutWalker(FVector(A9Base::MayX + 1.2, A9Base::MayY + 7.0, 0.0)); WalkYaw = 350.f; }      // garajın kapısına bakarak
	else if (Id == TEXT("gol")) { PutWalker(FVector(65.55, -105.45, 0.0)); WalkYaw = 80.f; }
	else if (Id == TEXT("us")) { PutWalker(FVector(121.0, 8.0, 0.0)); WalkYaw = 80.f; }
	else if (Id == TEXT("silo")) { PassSilo(true); }
	else if (Id == TEXT("gar")) { PutOnRail(136.0, -3.1, false); }
	WalkPitch = 0.f; WalkSpeed = FVector::ZeroVector;
	if (Id != TEXT("silo") && Id != TEXT("gar"))
	{
		const FVector Me = InTunnelFrame(WalkAt);
		for (int32 i = 0; i < 16; ++i)
		{
			const double A = i * UE_DOUBLE_TWO_PI / 8.0, R = i < 8 ? 2.4 : 3.6;
			const FVector At(Me.X + R * FMath::Cos(A), Me.Y + R * FMath::Sin(A), 0.0);
			bool bFits = true;
			for (const FVector& K : { FVector::ZeroVector, FVector(1.1, 0.0, 0.0), FVector(-1.6, 0.0, 0.0), FVector(0.0, 0.6, 0.0), FVector(0.0, -0.6, 0.0) }) { bFits &= BikeFits(At + K); }
			if (!bFits) { continue; }
			MotoNow.X = At.X; MotoNow.Y = At.Y; MotoNow.Yaw = 0.0; MotoNow.bReady = false;
			PoseMoto(0.f);
			break;
		}
	}
	Fade(1.f, 0.f, 1.4f);
	UE_LOG(LogA9Roam, Display, TEXT("[A9] HARITA varış: %s, yürünebilir %d, oda %d"), *Id, WalkerFits() ? 1 : 0, IsIndoors() ? 1 : 0);
}

FString AA9ExpeditionController::MapTest(int32 K)
{
	if (K == 1) { OpenMap(true); } else if (K == 2) { OpenMap(false); }
	else if (K >= 10) { MapGo = K - 10; MapFor = 0.f; OpenMap(false); Fade(0.f, 1.f, 0.6f); }
	return FString::Printf(TEXT("HARITA acik %d secili %s, yer %.1f %.1f, yurunebilir %d, gorevde %d"), IsMapOpen() ? 1 : 0, MapTable && IsMapOpen() ? *UA9MapTable::Pins()[MapTable->GetPin()].Id : TEXT("-"), InTunnelFrame(WalkAt).X, InTunnelFrame(WalkAt).Y, WalkerFits() ? 1 : 0, bOnDuty ? 1 : 0);
}
