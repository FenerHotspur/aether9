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

/** Hangar B'nin tezgâhı ve çevresi. Yerler Tools/a9_bh_hangar.py (ES) ile aynıdır: tünel X = 120 - y, tünel Y = 34 + x. */
void AA9ExpeditionController::LayHangar()
{
	auto At = [](double X, double Y, double Z) { return FVector(X, -Y, Z) * 100.0; };
	const double Floor = A9Base::FloorUp(107.6, 34.6);
	RoomTouch = NewObject<UA9Touch>(this);
	RoomTouch->Gravity = 981.f;
	RoomTouch->Range = 9000.0;
	RoomTouch->Throw = 560.0;
	RoomTouch->SetupAttachment(Tunnel);
	RoomTouch->SetRelativeLocation(At(0.0, 0.0, Floor));
	RoomTouch->RegisterComponent();
	auto Box = [this, &At](double X, double Y, double Hx, double Hy, double Z0, double Z1) { const FVector C = At(X, Y, (Z0 + Z1) * 0.5), H(Hx * 100.0, Hy * 100.0, (Z1 - Z0) * 50.0); RoomTouch->Solid(FBox(C - H, C + H)); };
	Box(120.0, 34.0, 15.0, 21.0, -0.4, 0.0);                                       // zemin
	Box(105.8, 34.0, 0.2, 20.0, 0.0, 9.0); Box(134.2, 34.0, 0.2, 20.0, 0.0, 9.0); Box(120.0, 13.8, 14.0, 0.2, 0.0, 9.0);
	Box(107.6, 34.6, 0.40, 1.20, 0.875, 0.925); Box(107.6, 34.6, 0.36, 1.15, 0.265, 0.295);      // tezgâhın üstü ve alt rafı
	Box(107.6, 35.58, 0.08, 0.10, 0.925, 1.12);                                    // mengene
	Box(118.7, 32.8, 0.95, 0.95, 0.55, 2.2); Box(118.7, 32.8, 0.45, 0.45, 2.2, 3.4);     // roket motoru
	Box(108.4, 37.0, 0.40, 0.30, 0.0, 1.4); Box(111.8, 29.4, 0.60, 0.60, 0.0, 0.9); Box(125.5, 36.35, 1.0, 2.7, 0.3, 1.5);
	Box(133.45, 27.5, 0.31, 0.75, 0.70, 0.7575); Box(132.67, 37.6, 0.15, 0.85, 0.395, 0.445); Box(133.62, 37.6, 0.24, 1.16, 0.0, 1.85);      // kahve masası, sıra, soyunma dolapları
	struct FLay { const TCHAR* Name; double X, Y; FRotator Turn; double Z = 0.965; };
	const FLay Lay[] = {
		{ TEXT("SM_SL_Fener"), 107.78, 34.42, FRotator(0, 25, 0) }, { TEXT("SM_SL_Yagdanlik"), 107.42, 34.46, FRotator(0, 200, 0) }, { TEXT("SM_SL_Anahtar"), 107.62, 34.68, FRotator(0, 75, 0) },
		{ TEXT("SM_SL_Tornavida"), 107.80, 34.84, FRotator(0, 110, 0) }, { TEXT("SM_SL_Kupa"), 107.44, 34.98, FRotator(0, 300, 0) }, { TEXT("SM_SL_Cekic"), 107.72, 35.12, FRotator(0, 60, 0) }, { TEXT("SM_SL_Baret"), 107.50, 35.30, FRotator(0, 15, 0) },
		{ TEXT("SM_SL_Kupa"), 133.22, 27.12, FRotator(0, 40, 0), 0.80 }, { TEXT("SM_SL_Anahtar"), 132.68, 37.85, FRotator(0, 12, 0), 0.49 } };      // kahve masasında bir kupa; panodaki notun aradığı anahtar soyunma dolaplarının sırasında
	for (const FLay& L : Lay)
	{
		const int32 I = RoomTouch->Put(*FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/%s.%s"), L.Name, L.Name), At(L.X, L.Y, L.Z), L.Turn);
		if (I == INDEX_NONE) { continue; }
		RoomTouch->Body(I)->SetCustomPrimitiveDataFloat(0, 0.8f);
		RoomTouch->Body(I)->SetCustomPrimitiveDataFloat(1, 0.f);
	}
	RoomEye = GetWorld()->SpawnActor<ACameraActor>();
}

void AA9ExpeditionController::TickRoom(float Dt)
{
	// İki yer aynı elle çalışır: beyaz oda (1) ve Hangar B'nin tezgâhı (2). Aynı anda biri kuruludur.
	const int32 Place = !bWalk || !Camera ? 0 : LiftSide >= -1 && WalkAt.Z > 60.0 && WalkParts[2] ? 1 : LiftSide < -1 && Tunnel && WalkRoom() == A9Acoustics::ERoom::Hangar ? 2 : LiftSide < -1 && Tunnel && WalkRoom() == A9Acoustics::ERoom::Firing ? 3 : 0;
	if (RoomTouch && Place != RoomPlace) { ClearRoom(); }
	RoomPlace = Place;
	if (Place == 0) { return; }
	if (!RoomTouch && Place == 2) { LayHangar(); }
	if (!RoomTouch && Place == 3) { LayFiring(); }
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
