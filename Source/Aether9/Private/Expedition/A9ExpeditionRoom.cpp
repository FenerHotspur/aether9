// A9ExpeditionRoom.cpp
// Beyaz odada (rampa köprüsünün ucu) dokunulan eşya: tutulur, savrulur, Dünya yerçekimiyle düşer, malzemesinin sesini çıkarır.
// Odanın kendisi ve ışığı: Tools/a9_ks_mesh.py, a9_ks_beyaz.py, a9_ks_pisir.py. Ölçüler metre: s kol boyunca kapsüle, a yana, z odanın tabanından.

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Environment/A9Touch.h"
#include "Gamepad/A9PadGuide.h"
#include "GameFramework/PlayerController.h"

namespace
{
	// Kol ağının kendi ekseni (yer.txt: P0, U, N); Unreal'da y ters.
	const FVector RoomP0(1.28, -1.78, 0.70), RoomU(-0.96623, 0.25769, 0.0), RoomN(-0.25769, -0.96623, 0.0);
	constexpr double RoomTurn = -165.067;
	FVector RoomUe(double S, double A, double Z)
	{
		const FVector P = RoomP0 + RoomU * S + RoomN * A;
		return FVector(P.X, -P.Y, P.Z + Z) * 100.0;
	}
}

void AA9ExpeditionController::ClearRoom()
{
	if (RoomTouch) { RoomTouch->ClearSolids(); RoomTouch->DestroyComponent(); RoomTouch = nullptr; }
	if (RoomEye) { RoomEye->Destroy(); RoomEye = nullptr; }
}

void AA9ExpeditionController::TickRoom(float Dt)
{
	const bool bNear = bWalk && LiftSide >= -1 && WalkAt.Z > 60.0 && WalkParts[2] && Camera;
	if (!bNear) { if (RoomTouch) { ClearRoom(); } return; }
	if (!RoomTouch)
	{
		RoomTouch = NewObject<UA9Touch>(this);
		RoomTouch->Gravity = 981.f;
		RoomTouch->Range = 1400.0;
		RoomTouch->Throw = 520.0;
		RoomTouch->SetupAttachment(WalkParts[2]);
		RoomTouch->RegisterComponent();
		auto Box = [this](double S0, double S1, double A0, double A1, double Z0, double Z1)
		{
			const FVector C = RoomUe((S0 + S1) * 0.5, (A0 + A1) * 0.5, (Z0 + Z1) * 0.5), H((S1 - S0) * 50.0, (A1 - A0) * 50.0, (Z1 - Z0) * 50.0);
			RoomTouch->Solid(FBox(C - H, C + H), RoomTurn);
		};
		Box(-0.8, 17.6, -1.7, 1.7, -0.30, 0.0);                                       // ızgara ve oda tabanı
		Box(9.4, 17.6, 1.62, 1.92, 0.0, 2.6);                                         // raf duvarı
		Box(9.4, 16.0, -1.92, -1.62, 0.0, 2.6); Box(17.35, 17.6, -1.92, -1.62, 0.0, 2.6); Box(16.0, 17.35, -1.92, -1.62, 0.0, 0.5);
		Box(17.6, 17.9, -1.7, 1.7, 0.0, 2.6);
		Box(9.1, 9.4, -1.7, -0.52, 0.0, 2.6); Box(9.1, 9.4, 0.52, 1.7, 0.0, 2.6);
		Box(9.70, 11.06, 1.08, 1.52, 0.40, 0.52);                                     // oturak
		Box(12.85, 15.15, 1.18, 1.58, 0.93, 0.961); Box(12.85, 15.15, 1.18, 1.58, 1.53, 1.561);      // raflar
		Box(13.36, 13.68, 1.235, 1.525, 0.961, 1.232);                                // rafta duran sandık
		Box(16.18, 17.18, -1.47, -0.93, 0.0, 0.346);                                  // kapsülün basamağı
		struct FLay { const TCHAR* Path; double S, A, Z; FRotator Turn; };
		const FLay Lay[] = {
			{ TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Telsiz.SM_AL_Telsiz"), 9.98, 1.28, 0.53, FRotator(0, 20, 0) },
			{ TEXT("/Game/Aether9/EarthSide/Meshes/SM_SL_Fener.SM_SL_Fener"), 10.42, 1.24, 0.56, FRotator(0, 80, 0) },
			{ TEXT("/Game/Aether9/EarthSide/Meshes/SM_SL_Kupa.SM_SL_Kupa"), 13.52, 1.38, 1.24, FRotator(0, 140, 0) },
			{ TEXT("/Game/Aether9/EarthSide/Meshes/SM_SL_Tornavida.SM_SL_Tornavida"), 16.42, -1.20, 0.37, FRotator(0, 35, 0) },
			{ TEXT("/Game/Aether9/EarthSide/Meshes/SM_SL_Baret.SM_SL_Baret"), 12.60, 1.30, 0.02, FRotator(0, 200, 0) } };
		const FVector3f Lit[6] = { FVector3f(0.46f, 0.47f, 0.46f), FVector3f(0.38f, 0.38f, 0.36f), FVector3f(0.55f, 0.56f, 0.55f), FVector3f(0.30f, 0.30f, 0.28f), FVector3f(0.92f, 0.95f, 0.95f), FVector3f(0.20f, 0.19f, 0.17f) };
		for (const FLay& L : Lay)
		{
			const int32 I = RoomTouch->Put(L.Path, RoomUe(L.S, L.A, L.Z), L.Turn);
			if (I == INDEX_NONE) { continue; }
			if (RoomTouch->Name(I).StartsWith(TEXT("SM_SL_"))) { RoomTouch->Body(I)->SetCustomPrimitiveDataFloat(0, 1.f); RoomTouch->Body(I)->SetCustomPrimitiveDataFloat(1, 0.f); }
			else { RoomTouch->Light(I, Lit); }
		}
		RoomEye = GetWorld()->SpawnActor<ACameraActor>();
	}
	if (!RoomEye) { return; }
	RoomEye->SetActorLocationAndRotation(Camera->GetComponentLocation(), Camera->GetComponentRotation());
	RoomTouch->Work(Dt, RoomEye);
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || IsMenuUp()) { return; }
	const bool bHeld = RoomTouch->IsHolding();
	if (UA9PadGuide::Wants(this) && (bHeld || RoomTouch->Aim(RoomEye) != INDEX_NONE))
	{
		if (bHeld) { UA9PadGuide::Offer(this, TEXT("RoomThing"), { { { EKeys::Gamepad_RightTrigger }, TEXT("LMB"), TEXT("Let go"), true } }, 3); }
		else { UA9PadGuide::Offer(this, TEXT("RoomThing"), { { { EKeys::Gamepad_RightTrigger }, TEXT("LMB"), TEXT("Pick up"), true } }, 3); }
	}
	if (PC->WasInputKeyJustPressed(EKeys::LeftMouseButton) || PC->WasInputKeyJustPressed(EKeys::Gamepad_RightTrigger)) { RoomTouch->Grab(RoomEye); }
}

FString AA9ExpeditionController::RoomText() const { return RoomTouch ? RoomTouch->State() : FString(TEXT("oda yok")); }
