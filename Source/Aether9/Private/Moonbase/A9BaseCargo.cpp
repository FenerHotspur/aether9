// A9BaseCargo.cpp: kargo aracının inişi (bilgisayar ya da oyuncu), motor tozu, kalkış ve üs panosu

#include "Mars/A9MarsAscent.h"
#include "Gamepad/A9PadGuide.h"
#include "Moonbase/A9BaseSite.h"

#include "Drone/A9DroneFlight.h"
#include "Operations/A9Calendar.h"
#include "Operations/A9Operations.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Industry/A9Geology.h"
#include "Itv/A9ItvOrbit.h"
#include "Industry/A9Works.h"
#include "InputCoreTypes.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Moonbase/A9CrewMember.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Save/A9SaveStore.h"
#include "Research/A9Tech.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Cargo, Log, All);

namespace
{
	constexpr double CargoG = 162.0;                 // cm/s2
	constexpr double CargoAccel = 420.0;              // boş ağırlıkta en çok itki ivmesi
	constexpr int32 DustCount = 90;
	const TCHAR* const ShipMesh[] = { TEXT("SM_MB_Kargo_K"), TEXT("SM_MB_Kargo_O"), TEXT("SM_MB_Kargo_B") };

	int32 PilotOn()
	{
		static const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.UsPilot"));
		return V ? V->GetInt() : 0;
	}
}

FVector AA9BaseSite::LandingMark(bool& bOutPad)
{
	const FA9BaseRecord& B = Rec();
	bOutPad = A9Base::Running(B, EA9Building::Landing);
	if (bOutPad) { FVector P = B.Buildings[static_cast<int32>(EA9Building::Landing)].At; P.Z += 13.0; return P; }
	// Oyuncunun seçtiği yer, hâlâ güvenliyse.
	FVector Chosen = FVector::ZeroVector;
	if (B.bDrop && CheckPlan(A9Base::N, B.Drop, 0.f, Chosen).IsEmpty()) { return Chosen; }
	// Açık arazi: yapılardan, araçtan ve robotlardan uzak en düz yer.
	FVector Best = Centre + Heading * 9000.0;
	double Score = 1.0e12;
	for (int32 a = 0; a < 24; ++a)
	{
		for (int32 r = 0; r < 4; ++r)
		{
			const FVector At = Centre + FRotator(0, B.LanderYaw + a * 15.0, 0).Vector() * (6500.0 + r * 1100.0);
			if (FVector::Dist2D(At, Lander) < 4200.0) { continue; }
			bool bClear = true;
			for (int32 i = 0; i < A9Base::N; ++i) { if (B.Buildings[i].State && FVector::Dist2D(At, B.Buildings[i].At) < A9Base::Buildings()[i].RadiusM * 100.0 + 3000.0) { bClear = false; } }
			if (!bClear) { continue; }
			double Lo = 1.0e12, Hi = -1.0e12;
			for (int32 k = 0; k < 8; ++k) { const double Z = GroundZ(At + FRotator(0, k * 45.0, 0).Vector() * 420.0); Lo = FMath::Min(Lo, Z); Hi = FMath::Max(Hi, Z); }
			const double S = (Hi - Lo) + r * 9.0;
			if (S < Score) { Score = S; Best = FVector(At.X, At.Y, (Lo + Hi) * 0.5); }
		}
	}
	return Best;
}

void AA9BaseSite::BeginDescent()
{
	FA9BaseRecord& B = Rec();
	const FA9VehicleSpec& V = A9Base::Vehicles()[B.Flight.Vehicle];
	Mark = LandingMark(bPadMark);
	// Haberleşme merkezi ışını yoksa bilgisayar yeri birkaç metre şaşırır.
	const double Miss = A9Base::Running(B, EA9Building::Comms) && !B.Buildings[static_cast<int32>(EA9Building::Comms)].Fault ? 60.0 : (bPadMark ? 380.0 : 900.0);
	FRandomStream R(B.Flights * 7717 + 5);
	Aim = Mark + FRotator(0, R.FRand() * 360.0, 0).Vector() * R.FRand() * Miss;
	if (!bPadMark) { Aim.Z = GroundZ(Aim); }
	const FVector In = FRotator(0, B.LanderYaw + 70.0, 0).Vector();
	ShipP = Aim - In * 105000.0 + FVector(0, 0, 62000.0);
	ShipV = In * 3700.0 + FVector(0, 0, -900.0);
	ShipQ = FQuat::Identity;
	ShipYaw = (Centre - Aim).Rotation().Yaw;      // rampa üsse bakar
	bShip = true; bShipDown = bLeaving = bFlying = bFinal = false;
	FlyTime = 0.0; FlyRate = -20.0; FlyTilt = FVector2D::ZeroVector; ShipThrust = 0.0;
	if (Ship) { Ship->DestroyComponent(); Ship = nullptr; }
	Ship = Part(ShipMesh[B.Flight.Vehicle]);
	if (!Flame)
	{
		Flame = Part(TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_AlevVakum"));
		Flame->SetCastShadow(false);
		Flame->CreateDynamicMaterialInstance(0);
	}
	OpenPanel(EPanel::Closed);
	Say(TEXT("MB_Cargo"));
	Sound(TEXT("SW_EX_Bip"), 0.6f);
	UE_LOG(LogA9Cargo, Display, TEXT("[A9] Kargo alçalıyor: %s, %d kalem, hedef %s, hedef sapması %.1f m"), V.Name, B.Flight.Items.Num(), bPadMark ? TEXT("LANDING-10") : TEXT("açık arazi"), FVector::Dist2D(Aim, Mark) * 0.01);
	PoseShip();
}

void AA9BaseSite::PoseShip()
{
	if (!Ship) { Ship = Part(ShipMesh[Rec().Flight.Vehicle]); }
	Ship->SetWorldLocationAndRotation(ShipP, ShipQ * FQuat(FVector::UpVector, FMath::DegreesToRadians(bShipDown ? 0.0 : ShipYaw)));
	if (bShipDown && !bLeaving) { Ship->SetWorldRotation(FRotator(0, ShipYaw, 0)); }
	if (Flame)
	{
		const double Leg = A9Base::Vehicles()[Rec().Flight.Vehicle].LegCm;
		const bool bOn = ShipThrust > 5.0;
		Flame->SetVisibility(bOn);
		if (bOn)
		{
			const double S = Leg / 520.0 * 0.42;
			Flame->SetWorldLocationAndRotation(ShipP + ShipQ.RotateVector(FVector(0, 0, Leg * 0.33)), ShipQ);
			Flame->SetWorldScale3D(FVector(S, S, S * (0.75 + 0.5 * ShipThrust / CargoAccel)));
			if (UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(Flame->GetMaterial(0))) { D->SetScalarParameterValue(TEXT("Guc"), 0.10f + 0.25f * static_cast<float>(ShipThrust / CargoAccel)); D->SetScalarParameterValue(TEXT("Saat"), Clock); }
		}
	}
}

void AA9BaseSite::TickDescent(float Dt)
{
	FA9BaseRecord& B = Rec();
	if (!bShip) { return; }
	SinceDown += Dt * (bResting ? 40.0 : 1.0);
	if (bShipDown)
	{
		if (!bLeaving)
		{
			// Boş araç bir süre sonra yörüngedeki kademesine döner: pist boşalır.
			if (B.Flight.State != static_cast<uint8>(EA9CargoState::Landed) && SinceDown > 45.0 && !bResting) { bLeaving = true; LeaveT = 0.0; ShipV = FVector::ZeroVector; UE_LOG(LogA9Cargo, Display, TEXT("[A9] Boş kargo aracı kalkıyor")); }
			return;
		}
		LeaveT += Dt;
		ShipThrust = LeaveT < 1.2 ? 60.0 : 330.0;
		if (LeaveT >= 1.2) { ShipV.Z += (330.0 - CargoG) * Dt; ShipP += ShipV * Dt; }
		ShipQ = FQuat(FRotator(0, ShipYaw, 0));
		if (Ship) { Ship->SetWorldLocationAndRotation(ShipP, ShipQ); }
		PoseShip();
		if (Ship) { Ship->SetWorldRotation(FRotator(0, ShipYaw, 0)); }
		if (LeaveT > 45.0 || bResting) { bShip = bShipDown = bLeaving = false; ShipThrust = 0.0; if (Ship) { Ship->DestroyComponent(); Ship = nullptr; } if (Flame) { Flame->SetVisibility(false); } }
		return;
	}

	// ---- alçalma: ay yerçekimi, gövde ekseninde itki
	const int32 Steps = FMath::Clamp(FMath::CeilToInt32(Dt / 0.02f), 1, 6);
	const double H = Dt / Steps;
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (PC && !HasInput() && (PC->WasInputKeyJustPressed(EKeys::F) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Left)) && ShipP.Z - Aim.Z < 40000.0) { bFlying = true; FlyRate = FMath::Clamp(ShipV.Z, -2500.0, -100.0); UE_LOG(LogA9Cargo, Display, TEXT("[A9] Kargo inişi oyuncuda: %.0f m"), (ShipP.Z - Aim.Z) * 0.01); }
	if (bFlying && PC)
	{
		auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.01f ? V : 0.f; };
		auto Down = [PC](const FKey& K) { return PC->IsInputKeyDown(K) ? 1.f : 0.f; };
		FlyTilt.X = FMath::Clamp(Down(EKeys::W) - Down(EKeys::S) + Axis(EKeys::Gamepad_LeftY), -1.f, 1.f);
		FlyTilt.Y = FMath::Clamp(Down(EKeys::D) - Down(EKeys::A) + Axis(EKeys::Gamepad_LeftX), -1.f, 1.f);
		FlyRate = FMath::Clamp(FlyRate + (Down(EKeys::Up) - Down(EKeys::Down) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis)) * 380.0 * Dt, -3000.0, 300.0);
		if (PC->WasInputKeyJustPressed(EKeys::B) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Right)) { bFlying = false; ShowView(false, FVector::ZeroVector, FVector::ZeroVector); }
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("Cargo"), {
				{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Tilt the cargo ship") },
				{ { EKeys::Gamepad_RightTriggerAxis, EKeys::Gamepad_LeftTriggerAxis }, TEXT("Up / Down"), TEXT("Slower / faster descent") },
				{ { EKeys::Gamepad_FaceButton_Right }, TEXT("B"), TEXT("Give it back to the computer") } }, 3);
		}
	}
	for (int32 s = 0; s < Steps; ++s)
	{
		FlyTime += H;
		FVector Acc;
		const double Alt = ShipP.Z - Aim.Z;
		if (bFlying)
		{
			// Çubuk eğimdir; bırakılınca yatay hız kendiliğinden söner. Kamera yönüne göre.
			const FVector F = FRotator(0, ShipYaw, 0).Vector(), Rt(-F.Y, F.X, 0);
			const FVector Push = (F * FlyTilt.X + Rt * FlyTilt.Y) * 95.0;
			const FVector Kill = FlyTilt.IsNearlyZero(0.05) ? FVector(-ShipV.X, -ShipV.Y, 0) * 0.45 : FVector::ZeroVector;
			Acc = (Push + Kill).GetClampedToMaxSize(120.0);
			Acc.Z = (FlyRate - ShipV.Z) * 0.9;
		}
		else
		{
			// Sıfır etkili sapma güdümü; son 25 m'de dikey sabit hız.
			const double Gate = 2500.0;
			// Süre bittiğinde güdüm bir daha geri dönmez: yoksa araç 29 m'de asılı kalıyordu (düşey terimler birbirini götürür).
			const double Off = FVector::Dist2D(ShipP, Aim);
			bFinal = bFinal || FlyTime > 54.5 || (Alt < Gate + 50.0 && Off < 900.0);
			if (!bFinal)
			{
				const double Go = FMath::Max(3.0, 58.0 - FlyTime);
				const FVector Rt = Aim + FVector(0, 0, Gate) - ShipP, Vt = FVector(0, 0, -420.0) - ShipV;
				Acc = (Rt - ShipV * Go) * 6.0 / (Go * Go) - Vt * 2.0 / Go;
			}
			else
			{
				double Want = -FMath::Clamp(Alt * 0.17, 130.0, 1500.0);
				if (Off > 900.0) { Want = FMath::Max(Want, -FMath::Max(130.0, Alt * 0.17) * FMath::Clamp(1.6 - Off / 2500.0, 0.25, 1.0)); }   // önce ortalan
				const FVector E(Aim.X - ShipP.X, Aim.Y - ShipP.Y, 0.0);
				Acc = E * 0.16 - FVector(ShipV.X, ShipV.Y, 0.0) * 0.85;
				Acc.Z = (Want - ShipV.Z) * 1.1;
			}
		}
		FVector Push = Acc + FVector(0, 0, CargoG);
		Push.Z = FMath::Max(Push.Z, 12.0);
		// Eğim sınırı alçaldıkça daralır; gövde istenen yöne sınırlı hızla döner.
		const double Lean = FMath::DegreesToRadians(FMath::GetMappedRangeValueClamped(FVector2D(1500.0, 20000.0), FVector2D(9.0, 62.0), Alt));
		const double Flat = Push.Size2D(), Cap = Push.Z * FMath::Tan(Lean);
		if (Flat > Cap) { Push.X *= Cap / Flat; Push.Y *= Cap / Flat; }
		const FQuat WantQ = FQuat::FindBetweenVectors(FVector::UpVector, Push);
		ShipQ = FMath::QInterpConstantTo(ShipQ, WantQ, static_cast<float>(H), 0.42f);
		const FVector Up = ShipQ.GetUpVector();
		ShipThrust = FMath::FInterpTo(ShipThrust, FMath::Clamp(FVector::DotProduct(Push, Up), 0.0, CargoAccel), H, 5.0);
		ShipV += (Up * ShipThrust - FVector(0, 0, CargoG)) * H;
		ShipP += ShipV * H;
		const double Floor = bPadMark && FVector::Dist2D(ShipP, Mark) < 1090.0 ? Mark.Z : GroundZ(ShipP);
		if (ShipP.Z <= Floor) { ShipP.Z = Floor; EndDescent(-ShipV.Z, ShipV.Size2D()); return; }
	}
	PoseShip();
	if (Ship) { Ship->SetWorldRotation(ShipQ * FQuat(FRotator(0, ShipYaw, 0))); }
	if (bFlying)
	{
		const double Leg = A9Base::Vehicles()[B.Flight.Vehicle].LegCm;
		const FVector F = FRotator(0, ShipYaw, 0).Vector();
		ShowView(true, ShipP - F * (Leg * 2.3 + 500.0) + FVector(0, 0, Leg * 1.9 + 500.0), ShipP + F * 260.0 - FVector(0, 0, FMath::Min(900.0, (ShipP.Z - Aim.Z) * 0.35)), 70.f);
	}
}

void AA9BaseSite::EndDescent(double Down, double Side)
{
	FA9BaseRecord& B = Rec();
	const double Ms = FMath::Sqrt(Down * Down + Side * Side) * 0.01, Tilt = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(ShipQ.GetUpVector().Z, -1.0, 1.0)));
	const double Miss = FVector::Dist2D(ShipP, Mark) * 0.01;
	double Hit = Tilt;
	for (int32 i = 0; i < A9Base::N; ++i)
	{
		if (AtLeastState(i, EA9BuildState::Printing) && i != static_cast<int32>(EA9Building::Landing) && FVector::Dist2D(ShipP, B.Buildings[i].At) < A9Base::Buildings()[i].RadiusM * 100.0 + A9Base::Vehicles()[B.Flight.Vehicle].LegCm) { Hit = 90.0; }
	}
	A9Base::Touchdown(B, ShipP, static_cast<float>(Ms), static_cast<float>(Miss), static_cast<float>(Hit));
	const bool bByHand = bFlying;
	bFlying = false;
	ShipThrust = 0.0;
	if (Flame) { Flame->SetVisibility(false); }
	ShowView(false, FVector::ZeroVector, FVector::ZeroVector);
	if (B.Flight.State == static_cast<uint8>(EA9CargoState::Lost))
	{
		// Enkaz yerde kalmaz: araç yana devrilir, sonraki uçuşa kadar görünür.
		bShipDown = true;
		SinceDown = -1.0e6;
		if (Ship) { Ship->SetWorldLocationAndRotation(ShipP + FVector(0, 0, 90), FRotator(74, ShipYaw, 12)); }
		bLeaving = false;
		Tell(TEXT("The cargo lander is lost, and its load with it"), 9.f);
		Say(TEXT("MB_Lost"));
	}
	else
	{
		bShipDown = true;
		SinceDown = 0.0;
		PoseShip();
		Tell(FString::Printf(TEXT("%s down. %.1f m/s, %.0f m from the mark%s"), A9Base::Vehicles()[B.Flight.Vehicle].Name, Ms, Miss, bByHand ? TEXT(", flown by you") : TEXT("")), 7.f);
		Say(TEXT("MB_Down"));
	}
	UE_LOG(LogA9Cargo, Display, TEXT("[A9] Kargo temas: %.2f m/s, eğim %.1f, hedeften %.1f m, %.0f s, durum %s%s"), Ms, Tilt, Miss, FlyTime, A9Base::CargoText(B.Flight.State), bByHand ? TEXT(", oyuncu") : TEXT(""));
	Save(true);
}

bool AA9BaseSite::AtLeastState(int32 I, EA9BuildState S) const { return Rec().Buildings[I].State >= static_cast<uint8>(S); }

void AA9BaseSite::Dust(float Dt)
{
	const bool bBlow = bShip && ShipThrust > 40.0 && !(bPadMark && !bLeaving && FVector::Dist2D(ShipP, Mark) < 1000.0) && ShipP.Z - GroundZ(ShipP) < 3200.0;
	if (!Puffs)
	{
		if (!bBlow) { return; }
		Puffs = NewObject<UInstancedStaticMeshComponent>(this);
		Puffs->SetMobility(EComponentMobility::Movable);
		Puffs->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")));
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_AracTozu.M_EX_AracTozu"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Puffs->SetMaterial(0, M); }
		Puffs->SetupAttachment(Root);
		Puffs->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Puffs->SetCastShadow(false);
		Puffs->SetNumCustomDataFloats(1);
		Puffs->RegisterComponent();
		Pool.SetNum(DustCount);
		TArray<FTransform> T;
		T.Init(FTransform(FQuat::Identity, ShipP, FVector(0.001)), DustCount);
		Puffs->AddInstances(T, false, true);
	}
	if (bBlow)
	{
		const double Alt = ShipP.Z - GroundZ(ShipP), Near = 1.0 - Alt / 3200.0;
		PuffLeft -= Dt;
		while (PuffLeft <= 0.f)
		{
			PuffLeft += 0.045f;
			FPuff& P = Pool[PuffAt];
			PuffAt = (PuffAt + 1) % DustCount;
			const FVector D = FRotator(0, FMath::FRandRange(0.0, 360.0), 0).Vector();
			P.P = FVector(ShipP.X, ShipP.Y, 0) + D * FMath::FRandRange(150.0, 420.0);
			P.P.Z = GroundZ(P.P) + 12.0;
			// Havasız ortamda toz alçak ve düz bir perde olarak dışa akar.
			P.V = D * FMath::FRandRange(1100.0, 2100.0) * (0.4 + 0.6 * Near) + FVector(0, 0, FMath::FRandRange(25.0, 85.0));
			P.Age = 0.f;
			P.Life = FMath::FRandRange(0.8f, 1.4f);
			P.Size = static_cast<float>(FMath::FRandRange(2.2, 4.2) * (0.5 + 0.5 * Near));
		}
	}
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const FVector Cam = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : ShipP;
	TArray<FTransform> T;
	T.Reserve(DustCount);
	bool bAny = false;
	for (int32 i = 0; i < DustCount; ++i)
	{
		FPuff& P = Pool[i];
		P.Age += Dt;
		const float K = P.Age / FMath::Max(P.Life, 0.05f);
		if (K >= 1.f) { T.Add(FTransform(FQuat::Identity, ShipP, FVector(0.001))); Puffs->SetCustomDataValue(i, 0, 0.f, false); continue; }
		bAny = true;
		P.V.Z -= CargoG * Dt;
		P.P += P.V * Dt;
		T.Add(FTransform(FRotationMatrix::MakeFromZX((Cam - P.P).GetSafeNormal(), FVector::UpVector).ToQuat(), P.P, FVector(P.Size * (0.6 + K * 1.5))));
		Puffs->SetCustomDataValue(i, 0, FMath::Min(1.f, K * 9.f) * FMath::Square(1.f - K) * 0.8f, false);
	}
	Puffs->SetVisibility(bAny);
	if (bAny) { Puffs->BatchUpdateInstancesTransforms(0, T, true, true, true); }
}

// ---------------------------------------------------------------------------
// Pano
// ---------------------------------------------------------------------------

void AA9BaseSite::ToggleBoard() { if (Panel == EPanel::Closed) { OpenPanel(EPanel::Main); Sound(TEXT("SW_EX_Bip"), 0.3f); } else { OpenPanel(EPanel::Closed); } }

void AA9BaseSite::OpenPanel(EPanel P)
{
	Panel = P;
	Pick = 0;
	if (P == EPanel::Cargo) { Load.Reset(); }
	FillPanel();
	for (int32 i = 0; Board && i < Board->Rows.Num(); ++i) { if (!Board->Rows[i].bHead) { Pick = i; break; } }
}

void AA9BaseSite::FillPanel()
{
	if (!Board) { return; }
	const FA9BaseRecord& B = Rec();
	TArray<FA9BoardRow>& R = Board->Rows;
	R.Reset();
	RowParam.Reset();
	Board->Side.Reset();
	auto Add = [this, &R](const FString& T, const FString& V = FString(), bool bOn = true, int32 Param = 0) { FA9BoardRow& X = R.AddDefaulted_GetRef(); X.Text = T; X.Value = V; X.bEnabled = bOn; RowParam.Add(Param); };
	auto Head = [this, &R](const TCHAR* T) { FA9BoardRow& X = R.AddDefaulted_GetRef(); X.Text = T; X.bHead = true; RowParam.Add(-1); };
	static const TCHAR* Phases[] = { TEXT(""), TEXT("LUNAR OUTPOST"), TEXT("RESEARCH BASE"), TEXT("PERMANENT SETTLEMENT") };
	Board->Sub = FString::Printf(TEXT("DAY %d   %02d:00      %s      FUNDING %.0f M"), 1 + FMath::FloorToInt32(B.Hours / 24.f), FMath::FloorToInt32(FMath::Fmod(B.Hours, 24.0)), A9Base::StageName(A9Base::Stage(B)), B.Budget);
	Board->Foot = TEXT("Up / Down: choose      E or Enter: open      Q or Backspace: back      B: close");
	TArray<FString>& S = Board->Side;
	switch (Panel)
	{
	case EPanel::Main:
	{
		Board->Title = TEXT("Base Board");
		const int32 Job = A9Base::PrintJob(B);
		Add(TEXT("Build"), FString::Printf(TEXT("%d of 10 working"), A9Base::RunningCount(B)), true, static_cast<int32>(EPanel::Build));
		Add(TEXT("Cargo from Earth"), A9Base::CargoText(B.Flight.State), true, static_cast<int32>(EPanel::Cargo));
		Add(TEXT("Systems"), FString::Printf(TEXT("%.0f of %.0f kW used"), A9Base::PowerUsed(B), A9Base::PowerMade(B)), true, static_cast<int32>(EPanel::Systems));
		Add(TEXT("Stock"), FString::Printf(TEXT("%.0f t of soil ready"), B.FeedT), true, static_cast<int32>(EPanel::Stock));
		{
			int32 Known = 0;
			for (const FA9GeoSite& X : B.Industry.Sites) { Known += X.Steps & A9Geo::Mass ? 1 : 0; }
			Add(TEXT("Geology"), B.Industry.Sites.Num() ? FString::Printf(TEXT("%d of %d sites known"), Known, B.Industry.Sites.Num()) : A9Geo::CanSurvey(B).IsEmpty() ? FString(TEXT("Survey can start")) : A9Geo::CanSurvey(B), true, static_cast<int32>(EPanel::Geology));
		}
		Add(TEXT("Processing plant"), !A9Works::Ready(B) ? FString(TEXT("Needs ISRU-04 and STORAGE-09")) : A9Works::CanRun(B, B.Industry.Works.Process).IsEmpty() ? FString(A9Works::Name(B.Industry.Works.Process)) : FString(TEXT("Stopped")), true, static_cast<int32>(EPanel::Works));
		Add(TEXT("Crew health"), FString::Printf(TEXT("Your badge %.1f mSv"), A9LunarMemory::Get().Health.Crew.Num() ? A9LunarMemory::Get().Health.Crew[0].EquivalentMSv : 0.f), true, static_cast<int32>(EPanel::Health));
		Add(TEXT("Mission control"), B.Auto.Mode == 1 ? FString::Printf(TEXT("%d jobs done"), B.Auto.Finished) : FString(TEXT("Autonomous work is off")), true, static_cast<int32>(EPanel::Auto));
		{
			int32 Asks = 0;
			for (uint8 X : B.Tech.State) { Asks += X == A9Tech::Waiting ? 1 : 0; }
			Add(TEXT("Research"), Asks ? FString::Printf(TEXT("%d prototypes wait for you"), Asks) : A9Tech::IsOn(B) ? FString::Printf(TEXT("Data %.0f"), B.Tech.Data) : FString(), true, static_cast<int32>(EPanel::Tech));
		}
		Add(TEXT("Base Log"), TEXT(""), true, static_cast<int32>(EPanel::Log));
		Add(TEXT("Operation Dark Horizon"), A9LunarMemory::Get().Horizon.bAuthorized ? FString(TEXT("Authorized")) : FString::Printf(TEXT("Locked, %d of %d"), A9Horizon::Met(A9LunarMemory::Get()), A9Horizon::Count), true, static_cast<int32>(EPanel::Horizon));
		Add(TEXT("Project Ares Gate"), TEXT("From the Moon to Mars"), true, static_cast<int32>(EPanel::Ares));
		Add(TEXT("Sleep one night"), A9Save::IsTest() || B.Awake >= 10.f ? TEXT("You are tired") : TEXT("Not tired yet"), !(bShip && !bShipDown), 100);
		{
			// Sahibin simge levhası: her satırın tek bir anlamı ve simgesi var.
			static const int32 Icons[] = { 10, 0, 3, 2, 5, 14, 8, 4, 14, 10, 7, 1, 8 };
			for (int32 i = 0; i < R.Num() && i < static_cast<int32>(UE_ARRAY_COUNT(Icons)); ++i) { R[i].Icon = Icons[i]; }
			R[8].Icon = 15;
		}
		S.Add(TEXT("#Next step"));
		S.Add(A9Base::NextStep(B));
		S.Add(TEXT(""));
		TArray<TPair<FString, bool>> Goals;
		A9Base::StageGoals(B, A9Base::Stage(B), Goals);
		if (Goals.Num()) { S.Add(TEXT("#This stage")); }
		for (const TPair<FString, bool>& G : Goals) { S.Add(G.Value ? FString::Printf(TEXT("%s: done"), *G.Key) : G.Key); }
		S.Add(TEXT(""));
		if (Job >= 0) { S.Add(FString::Printf(TEXT("%s: layer %d of %d"), A9Base::Buildings()[Job].Code, FMath::Min(A9Base::ShellLayers(Job), 1 + FMath::FloorToInt(B.Buildings[Job].Printed * A9Base::ShellLayers(Job))), A9Base::ShellLayers(Job))); }
		S.Add(FString::Printf(TEXT("Made here: %.0f t of printed soil"), B.DugT - B.FeedT));
		S.Add(FString::Printf(TEXT("Brought from Earth: %.1f t"), B.ImportedKg * 0.001f));
		break;
	}
	case EPanel::Build:
	{
		Board->Title = TEXT("Build");
		for (int32 P = 1; P <= 3; ++P)
		{
			Head(Phases[P]);
			for (int32 i = 0; i < A9Base::N; ++i) { if (A9Base::Buildings()[i].Phase == P) { const FA9BaseBuilding& X = B.Buildings[i]; Add(FString::Printf(TEXT("%s   %s"), A9Base::Buildings()[i].Code, A9Base::Buildings()[i].Name), X.State == static_cast<uint8>(EA9BuildState::Printing) ? FString::Printf(TEXT("Printing %.0f%%"), X.Printed * 100.f) : FString(A9Base::StateText(X.State)), X.State || A9Base::CanStake(B, i).IsEmpty(), i); } }
		}
		const int32 i = RowParam.IsValidIndex(Pick) ? RowParam[Pick] : -1;
		if (i >= 0)
		{
			const FA9BuildingSpec& X = A9Base::Buildings()[i];
			const FA9ItemSpec& M = A9Base::Items()[X.Module];
			S.Add(FString(TEXT("#")) + X.Name);
			S.Add(X.Purpose);
			S.Add(TEXT(""));
			S.Add(FString::Printf(TEXT("LOCAL: %.0f t of printed soil, %d layers"), A9Base::ShellTonnes(i), A9Base::ShellLayers(i)));
			S.Add(FString::Printf(TEXT("FROM EARTH: %s, %.1f t"), M.Name, M.Kg * 0.001f));
			S.Add(X.UsesKw > 0.f ? FString::Printf(TEXT("Uses %.0f kW"), X.UsesKw) : FString(TEXT("Makes up to 62 kW")));
			S.Add(FString::Printf(TEXT("Funding when it works: %.0f M"), X.Reward));
			S.Add(TEXT(""));
			const FString Why = A9Base::CanStake(B, i);
			S.Add(B.Buildings[i].State ? FString(A9Base::StateText(B.Buildings[i].State)) : (Why.IsEmpty() ? FString(TEXT("E: choose a place on the ground")) : Why));
		}
		break;
	}
	case EPanel::Cargo:
	{
		Board->Title = TEXT("Cargo from Earth");
		const EA9CargoState F = static_cast<EA9CargoState>(B.Flight.State);
		const bool bFree = F == EA9CargoState::None || F == EA9CargoState::Unloaded || F == EA9CargoState::Lost;
		if (!bFree)
		{
			Add(FString::Printf(TEXT("%s   %s"), A9Base::Vehicles()[B.Flight.Vehicle].Name, A9Base::CargoText(B.Flight.State)), TEXT("under way"), false, -1);
			const float Eta = A9Base::HoursToLanding(B);
			if (Eta >= 0.f) { S.Add(TEXT("#Tracking")); S.Add(FString::Printf(TEXT("Landing in %.0f hours"), Eta)); S.Add(TEXT("")); }
			S.Add(TEXT("#Manifest"));
			for (int32 I : B.Flight.Items) { S.Add(FString::Printf(TEXT("%s, %.0f kg"), A9Base::Items()[I].Name, A9Base::Items()[I].Kg)); }
			S.Add(TEXT(""));
			S.Add(FString::Printf(TEXT("Total %.0f kg"), B.Flight.LaunchKg));
			break;
		}
		Head(TEXT("CHOOSE A CARGO LANDER"));
		for (int32 v = 0; v < 3; ++v) { const FA9VehicleSpec& X = A9Base::Vehicles()[v]; Add(X.Name, FString::Printf(TEXT("%.1f t   %.0f m3   %.0f M"), X.Kg * 0.001f, X.M3, X.Cost), !X.bNeedsPad || A9Base::Running(B, EA9Building::Landing), v); }
		const bool bPadWorks = A9Base::Running(B, EA9Building::Landing);
		Head(TEXT("LANDING PLACE"));
		Add(TEXT("Choose the landing place"), bPadWorks ? TEXT("LANDING-10 is used") : (B.bDrop ? TEXT("Your place is set") : TEXT("The computer picks flat ground")), !bPadWorks, 50);
		if (RowParam.IsValidIndex(Pick) && RowParam[Pick] == 50)
		{
			S.Add(TEXT("#Landing place"));
			S.Add(TEXT("Walk to a flat place and check it. The circle must be level and clear of buildings"));
			S.Add(TEXT("A landing within 5 m of the mark earns the full delivery bonus"));
			break;
		}
		const int32 v = RowParam.IsValidIndex(Pick) && RowParam[Pick] >= 0 ? RowParam[Pick] : 0;
		const FA9VehicleSpec& X = A9Base::Vehicles()[v];
		S.Add(FString(TEXT("#")) + X.Name);
		S.Add(X.What);
		S.Add(TEXT(""));
		S.Add(FString::Printf(TEXT("Carries %.0f kg and %.0f m3"), X.Kg, X.M3));
		S.Add(TEXT("Loading 18 h, launch, 74 h to the Moon, 6 h in orbit"));
		S.Add(TEXT("A touchdown above 2.5 m/s damages the cargo"));
		S.Add(TEXT(""));
		S.Add(TEXT("Courier, Hauler and Percheron are vehicles of the Aether9 story. No such landers exist today"));
		break;
	}
	case EPanel::Manifest:
	{
		const FA9VehicleSpec& X = A9Base::Vehicles()[PickVehicle];
		Board->Title = FString::Printf(TEXT("Manifest   %s"), X.Name);
		Board->Foot = TEXT("E or Enter: load one      X or Delete: take one off      Q or Backspace: back");
		float Kg = 0.f, M3 = 0.f, Cost = X.Cost + A9Ops::CargoExtra(B);
		for (int32 I : Load) { Kg += A9Base::Items()[I].Kg; M3 += A9Base::Items()[I].M3; Cost += A9Base::Items()[I].Cost; }
		const FString Why = A9Base::CanOrder(B, PickVehicle, Load);
		Add(TEXT("LAUNCH"), Why.IsEmpty() ? FString::Printf(TEXT("%.0f M"), Cost) : Why, Why.IsEmpty(), 1000);
		Head(TEXT("CARGO"));
		for (int32 i = 0; i < A9Base::Items().Num(); ++i)
		{
			const FA9ItemSpec& T = A9Base::Items()[i];
			int32 Count = 0;
			for (int32 I : Load) { Count += I == i ? 1 : 0; }
			const bool bHave = (i == 0 && B.bRobots) || (T.For >= 0 && (B.Buildings[T.For].State >= static_cast<uint8>(EA9BuildState::Unpacking) || B.Crates.ContainsByPredicate([i](const FA9Crate& C) { return C.Item == i; })));
			Add(FString::Printf(TEXT("%s%s"), T.Name, Count ? *FString::Printf(TEXT("   x %d"), Count) : TEXT("")), bHave ? FString(TEXT("Already on the Moon")) : FString::Printf(TEXT("%.0f kg   %.1f m3   %.0f M"), T.Kg, T.M3, T.Cost), !bHave && T.Kg <= X.Kg && T.M3 <= X.M3, i);
		}
		S.Add(TEXT("#Load"));
		S.Add(FString::Printf(TEXT("Weight %.0f of %.0f kg"), Kg, X.Kg));
		S.Add(FString::Printf(TEXT("Volume %.1f of %.0f m3"), M3, X.M3));
		S.Add(FString::Printf(TEXT("Cost %.0f M, funding %.0f M"), Cost, B.Budget));
		S.Add(FString::Printf(TEXT("Route %.0f h, %s"), A9Ops::CargoHours(B), B.Ops.CargoDays > 1.f ? *FString::Printf(TEXT("your plan (%+.0f M)"), A9Ops::CargoExtra(B)) : TEXT("standard")));
		S.Add(TEXT(""));
		const int32 i = RowParam.IsValidIndex(Pick) ? RowParam[Pick] : -1;
		if (i >= 0 && i < A9Base::Items().Num()) { S.Add(FString(TEXT("#")) + A9Base::Items()[i].Name); S.Add(A9Base::Items()[i].What); if (A9Base::Items()[i].For >= 0) { S.Add(FString::Printf(TEXT("For %s"), A9Base::Buildings()[A9Base::Items()[i].For].Code)); } }
		else { S.Add(Why.IsEmpty() ? FString(TEXT("Ready to launch")) : Why); }
		break;
	}
	case EPanel::Systems:
		Board->Title = TEXT("Systems");
		for (int32 i = 0; i < A9Base::N; ++i)
		{
			const FA9BaseBuilding& X = B.Buildings[i];
			if (!A9Base::Running(B, static_cast<EA9Building>(i))) { continue; }
			Add(FString::Printf(TEXT("%s   %s"), A9Base::Buildings()[i].Code, X.Fault ? A9Base::FaultText(X.Fault) : (A9Base::Powered(B, static_cast<EA9Building>(i)) ? (A9Base::WearOf(B, i) >= A9Base::WearNotice ? TEXT("service due") : TEXT("works")) : TEXT("waits for power"))), A9Base::Buildings()[i].bPressurised ? FString::Printf(TEXT("%.1f kPa   %.0f C"), X.PressureKpa, X.TempC) : FString::Printf(TEXT("equipment %.0f%%"), X.Condition * 100.f), !X.Fault, i);
		}
		if (R.Num() == 0) { Add(TEXT("Nothing works yet"), TEXT(""), false, -1); }
		if (A9Base::Running(B, EA9Building::Power)) { Add(TEXT("When power is short"), A9Base::NightName(B.NightFirst), true, 600); }
		S.Add(TEXT("#Power"));
		S.Add(FString::Printf(TEXT("Made %.0f kW, used %.0f kW"), A9Base::PowerMade(B), A9Base::PowerUsed(B)));
		S.Add(FString::Printf(TEXT("Batteries %.0f of %.0f kWh"), B.BatteryKwh, A9Base::BatteryMax(B)));
		S.Add(FString::Printf(TEXT("Dust on the arrays: %.0f%% lost"), B.ArrayDust * 100.f));
		if (A9Base::Running(B, EA9Building::Power))
		{
			const double Now = A9Ops::Today(B), Next = A9Time::NextMoonSun(Now, A9Calendar::BaseLon, A9Calendar::BaseLat, B.bDark);
			if (Next > 0.0) { S.Add(B.bDark ? FString::Printf(TEXT("Sunrise in %.1f days"), Next - Now) : FString::Printf(TEXT("Sunset in %.1f days"), Next - Now)); }
			S.Add(FString::Printf(TEXT("At night: %.0f kW from the reactor"), A9Base::NightKw + A9Base::ReactorKw * B.Reactors));
			S.Add(B.bSaving ? TEXT("Living quarters and radio have power. The rest waits") : TEXT("Every building has power"));
		}
		S.Add(TEXT(""));
		if (RowParam.IsValidIndex(Pick) && B.Buildings.IsValidIndex(RowParam[Pick])) { const FA9BaseBuilding& X = B.Buildings[RowParam[Pick]]; S.Add(FString(TEXT("#")) + A9Base::Buildings()[RowParam[Pick]].Code); S.Add(FString::Printf(TEXT("Shell %.0f%%, equipment %.0f%%"), X.Integrity * 100.f, X.Condition * 100.f)); S.Add(X.Fault ? TEXT("Repair it at its panel") : TEXT("No action needed")); }
		break;
	case EPanel::Health:
	{
		Board->Title = TEXT("Crew Health");
		FA9HealthRecord& H = A9LunarMemory::Get().Health;
		A9Health::Init(H);
		const float Ex = H.ExerciseHalfHours * 0.5f, Sleep = H.SleepHours;
		Head(TEXT("CREW"));
		Add(TEXT("You"), A9Health::Advice(H.Crew[0], Ex, Sleep), true, 700);
		for (int32 i = 0; i < 3; ++i) { if (CrewBelongs(i)) { Add(FString(AA9CrewMember::NameOf(i)), A9Health::Advice(H.Crew[i + 1], Ex, Sleep), true, 701 + i); } }
		Head(TEXT("DAILY PLAN"));
		Add(TEXT("Exercise each day"), FString::Printf(TEXT("%.1f h"), Ex), true, 710);
		Add(TEXT("Time for sleep"), FString::Printf(TEXT("%d h"), H.SleepHours), true, 711);
		const int32 Row = RowParam.IsValidIndex(Pick) ? RowParam[Pick] : 700;
		const FA9Body& X = H.Crew[Row >= 700 && Row < 704 ? Row - 700 : 0];
		if (Row >= 710)
		{
			S.Add(Row == 710 ? TEXT("#Exercise") : TEXT("#Sleep"));
			S.Add(Row == 710 ? TEXT("Station crews train about ten hours a week with heavy loads. It slows the loss of bone and muscle. It does not stop it.") : TEXT("Crews in space sleep about six hours of the eight and a half that are planned. The debt makes work slower."));
			break;
		}
		S.Add(TEXT("#Body, change since launch"));
		S.Add(FString::Printf(TEXT("Hip bone: -%.1f%%"), X.Bone));
		S.Add(FString::Printf(TEXT("Leg strength: -%.0f%%"), X.Muscle));
		S.Add(FString::Printf(TEXT("Oxygen capacity: -%.0f%%"), X.Fitness));
		S.Add(FString::Printf(TEXT("Sleep debt: %.0f h"), X.SleepDebt));
		if (A9Health::FaintRisk(X)) { S.Add(TEXT("Less blood plasma. Standing up on the Earth can make you faint")); }
		S.Add(TEXT("#Radiation badge"));
		S.Add(FString::Printf(TEXT("Absorbed dose: %.1f mGy"), X.AbsorbedMGy));
		S.Add(FString::Printf(TEXT("Dose equivalent: %.1f mSv"), X.EquivalentMSv));
		S.Add(FString::Printf(TEXT("Solar storms, blood-forming organs: %.0f mGy-Eq"), X.StormMGyEq));
		S.Add(TEXT("NASA career limit: 600 mSv effective dose. One storm: 250 mSv"));
		S.Add(TEXT("How fast bodies change in one sixth gravity is not known. These numbers are estimates."));
		break;
	}
	case EPanel::Stock:
		Board->Title = TEXT("Stock");
		Head(TEXT("FROM THE MOON"));
		Add(TEXT("Sieved soil for printing"), FString::Printf(TEXT("%.0f t"), B.FeedT), true, -1);
		Add(TEXT("Soil already printed"), FString::Printf(TEXT("%.0f t"), B.DugT - B.FeedT), true, -1);
		Head(TEXT("OXYGEN, WATER AND FOOD"));
		Add(TEXT("Oxygen"), FString::Printf(TEXT("%.0f kg"), B.Oxygen), true, -1);
		Add(TEXT("Water"), FString::Printf(TEXT("%.0f kg"), B.Water), true, -1);
		Add(TEXT("Food"), FString::Printf(TEXT("%.0f days"), A9Base::FoodDays(B)), true, -1);
		Head(TEXT("FROM EARTH"));
		Add(TEXT("Spare parts"), FString::Printf(TEXT("%.0f"), B.Parts), true, -1);
		for (const FA9Crate& C : B.Crates) { if (C.State != static_cast<uint8>(EA9CrateState::Used)) { static const TCHAR* W[] = { TEXT("on the lander"), TEXT("on the ground"), TEXT("being moved"), TEXT("waits for check-in"), TEXT("checked in"), TEXT("") }; Add(A9Base::Items()[C.Item].Name, FString::Printf(TEXT("%s   %.0f%% good"), W[C.State], C.Condition * 100.f), true, -1); } }
		S.Add(TEXT("#Two sources"));
		S.Add(TEXT("Walls, pads and dust shields are printed from lunar soil. Everything that must hold air, make power or think comes from Earth."));
		S.Add(TEXT(""));
		S.Add(FString::Printf(TEXT("So far: %.0f t local, %.1f t imported"), B.DugT, B.ImportedKg * 0.001f));
		break;
	case EPanel::Horizon:
	{
		Board->Title = TEXT("Operation Dark Horizon");
		TArray<FA9Requirement> Need;
		A9Horizon::Requirements(A9LunarMemory::Get(), Need);
		Head(TEXT("REQUIREMENTS"));
		for (const FA9Requirement& X : Need) { Add(X.Name, X.bMet ? FString(TEXT("Ready")) : FString::Printf(TEXT("%.0f%%"), FMath::FloorToFloat(X.Progress * 100.f)), true, -1); }
		Head(TEXT("EQUIPMENT TESTS"));
		const TCHAR* Kits[] = { TEXT("Test the relay satellite"), TEXT("Test the science set") };
		for (int32 k = 0; k < 2; ++k) { const FString Why = A9Base::CanTestKit(B, k); Add(Kits[k], Why.IsEmpty() ? FString::Printf(TEXT("%.0f hours"), k ? A9Horizon::ScienceHours : A9Horizon::RelayHours) : Why, Why.IsEmpty(), 200 + k); }
		const int32 At = Pick - 1;
		if (Need.IsValidIndex(At)) { S.Add(FString(TEXT("#")) + Need[At].Name); S.Add(Need[At].Now); S.Add(TEXT("")); }
		S.Add(TEXT("#The expedition"));
		S.Add(TEXT("A crewed landing on the far side of the Moon, out of sight of Earth."));
		S.Add(A9LunarMemory::Get().Horizon.bAuthorized ? TEXT("Authorized.") : TEXT("Locked until all ten requirements are ready."));
		break;
	}
	case EPanel::Ares:
	{
		Board->Title = TEXT("Project Ares Gate");
		TArray<FA9AresStep> Steps;
		A9Horizon::Ares(A9LunarMemory::Get(), Steps);
		for (const FA9AresStep& X : Steps) { Add(X.Name, X.bDone ? FString(TEXT("Done")) : X.Now, !X.bFuture, FCString::Strcmp(*FString(X.Name), TEXT("Orbital shipyard")) == 0 ? 500 : -1); }
		S.Add(TEXT("#From the Moon to Mars"));
		S.Add(TEXT("Each step needs the one before it. The oxygen plant and the storage turn spare power into liquid oxygen."));
		S.Add(FString::Printf(TEXT("Power to spare: %.0f kW"), A9Base::PowerMade(B) - A9Base::PowerUsed(B)));
		S.Add(TEXT("Steps marked COMING SOON cannot be played yet."));
		break;
	}
	case EPanel::Yard:
	{
		const FA9ItvRecord& I = B.Itv;
		const bool bWaits = I.Step == static_cast<uint8>(A9Yard::EStep::Waiting), bSeen = I.Joined > 0 || bWaits;
		Board->Title = TEXT("Orbital shipyard, ITV-01");
		Head(TEXT("NOW"));
		Add(TEXT("Fly to the ship"), bSeen ? FString::Printf(TEXT("%.0f tonnes in lunar orbit"), A9Yard::Tonnes(B)) : FString(TEXT("Nothing in orbit yet")), bSeen, 501);
		if (bWaits)
		{
			Add(I.Joined ? FString::Printf(TEXT("Join it by hand: %s"), *A9Yard::NextName(B)) : FString::Printf(TEXT("Start the ship: %s"), *A9Yard::NextName(B)), TEXT("You fly it"), true, 502);
			if (I.Joined) { Add(TEXT("Leave it to the robot arm"), FString::Printf(TEXT("%.0f h"), A9Yard::ArmHours), true, 503); }
		}
		else
		{
			const FString Why = A9Yard::CanOrder(B), Next = A9Yard::NextName(B);
			if (I.Step) { Add(Next, A9Yard::StateText(B), false, -1); }
			else if (!Next.IsEmpty()) { Add(FString::Printf(TEXT("Order: %s"), *Next), Why.IsEmpty() ? FString::Printf(TEXT("%.0f M, %.0f h"), A9Yard::NextCost(B), A9Yard::FlightHours) : Why, Why.IsEmpty(), 504); }
		}
		Head(TEXT("PIECES"));
		for (int32 i = 0; i < A9Yard::Pieces; ++i) { Add(A9Yard::Piece()[i].Name, i < I.Joined ? FString(TEXT("Joined")) : FString::Printf(TEXT("%.0f t"), A9Yard::Piece()[i].Tonnes), true, 520 + i); }
		Head(TEXT("PROPELLANT"));
		for (int32 i = 0; i < A9Yard::LoadCount; ++i) { Add(A9Yard::Load()[i].Name, i < I.Loads ? FString(TEXT("On board")) : FString::Printf(TEXT("%.0f t"), A9Yard::Load()[i].Tonnes), true, 530 + i); }
		Head(TEXT("TESTS"));
		for (int32 i = 0; i < A9Yard::TestCount; ++i) { const FString Why = A9Yard::CanTest(B, i); Add(A9Yard::Test()[i].Name, Why.IsEmpty() ? FString::Printf(TEXT("Start, %.0f h"), A9Yard::Test()[i].Hours) : (I.Test == i ? FString::Printf(TEXT("Running, %.0f h left"), A9Yard::Test()[i].Hours - I.TestHours) : Why), Why.IsEmpty() || Why == TEXT("Passed"), 540 + i); }
		const int32 Row = RowParam.IsValidIndex(Pick) ? RowParam[Pick] : -1;
		const int32 Of = Row >= 540 ? 2 : (Row >= 530 ? 1 : 0), Which = Row >= 520 ? (Row - 520) % 10 : I.Joined;
		if (Of == 2 && Which < A9Yard::TestCount) { S.Add(FString(TEXT("#")) + A9Yard::Test()[Which].Name); S.Add(A9Yard::Test()[Which].What); }
		else if (Of == 1 && Which < A9Yard::LoadCount) { S.Add(FString(TEXT("#")) + A9Yard::Load()[Which].Name); S.Add(A9Yard::Load()[Which].What); }
		else if (Which < A9Yard::Pieces) { S.Add(FString(TEXT("#")) + A9Yard::Piece()[Which].Name); S.Add(A9Yard::Piece()[Which].What); }
		S.Add(TEXT(""));
		S.Add(TEXT("#The ship"));
		S.Add(TEXT("128 metres, 459 tonnes with full tanks. It never lands: it stays in space and carries a landing craft."));
		S.Add(FString::Printf(TEXT("Now: %.0f tonnes, %d of %d pieces"), A9Yard::Tonnes(B), I.Joined, A9Yard::Pieces));
		if (I.ByHand) { S.Add(FString::Printf(TEXT("Joined by you: %d. Softest contact %.2f m/s"), I.ByHand, I.BestMs)); }
		if (I.MoonMetalKg > 0.f) { S.Add(FString::Printf(TEXT("Metal from the Moon in the truss: %.0f kg"), I.MoonMetalKg)); }
		if (I.MoonLoxKg > 0.f) { S.Add(FString::Printf(TEXT("Oxygen from the Moon in the tanks: %.0f kg"), I.MoonLoxKg)); }
		S.Add(TEXT(""));
		S.Add(TEXT("A concept based on NASA studies. No ship like this has been built. The flight to Mars comes later."));
		break;
	}
	case EPanel::Geology:
	{
		const FA9IndustryRecord& I = B.Industry;
		Board->Title = TEXT("Geology");
		if (I.Sites.Num() == 0)
		{
			const FString Why = A9Geo::CanSurvey(B);
			Head(TEXT("FROM ORBIT"));
			Add(TEXT("Orbital survey"), Why.IsEmpty() ? FString::Printf(TEXT("Start, %.0f hours"), A9Geo::SurveyHours) : Why, Why.IsEmpty(), 300);
		}
		else
		{
			Head(TEXT("SITES"));
			for (int32 k = 0; k < I.Sites.Num(); ++k) { Add(FString::Printf(TEXT("%d   %s"), k + 1, *A9Geo::Title(I.Sites[k])), A9Geo::StateText(B, k), true, 310 + k); }
		}
		Head(TEXT("TOOLS"));
		Add(FString::Printf(TEXT("Core tubes: %d"), I.Tubes), B.Parts >= 1.f || I.Works.Cast ? FString::Printf(TEXT("Make %d from a spare part"), A9Geo::TubesPerPart) : FString(TEXT("Needs a spare part")), B.Parts >= 1.f || I.Works.Cast > 0, 330);
		Head(TEXT("MISSIONS"));
		for (int32 m = 0; m < A9Geo::MissionCount; ++m) { float Part = 0.f; const FString T = A9Geo::MissionState(B, m, Part); Add(A9Geo::Missions()[m].Name, T, !T.StartsWith(TEXT("After")), 340 + m); }
		Head(TEXT("DRONES"));
		for (int32 k = 0; k < A9Drone::Count; ++k)
		{
			const A9Drone::FSpec& X = A9Drone::Fleet()[k];
			const float Harm = B.Drone.Harm[k];
			Add(X.bMars && X.bReady ? TEXT("Mars drone, flight simulator") : X.Name, !X.bReady ? FString(TEXT("COMING SOON")) : Harm > 0.4f && !X.bMars ? (B.Parts >= 1.f ? FString(TEXT("Repair with a spare part")) : FString(TEXT("Needs a spare part"))) : FString(TEXT("Fly")), X.bReady && (Harm <= 0.4f || X.bMars || B.Parts >= 1.f), 360 + k);
			if (const FString No = A9Tech::Lock(B, X.bMars ? A9Tech::Rotorcraft : A9Tech::TerrainSight); X.bReady && !No.IsEmpty()) { R.Last().Value = No; R.Last().bEnabled = false; R.Last().Icon = 11; }
		}
		Head(TEXT("MARS TRAINING"));
		Add(TEXT("Land on Mars, flight simulator"), B.MarsLanding.Good > 0 ? FString::Printf(TEXT("Landings: %d"), B.MarsLanding.Good) : FString(TEXT("Fly")), true, 380);
		if (const FString No = A9Tech::Lock(B, A9Tech::RocketLanding); !No.IsEmpty()) { R.Last().Value = No; R.Last().bEnabled = false; R.Last().Icon = 11; }
		const int32 Row = RowParam.IsValidIndex(Pick) ? RowParam[Pick] : -1;
		if (Row == 380)
		{
			S.Add(TEXT("#MDV-04 ARES, the Mars lander"));
			S.Add(TEXT("The last two and a half kilometres, on engine power."));
			S.Add(TEXT("The autopilot flies to the green mark. You move the mark, or fly it yourself."));
			S.Add(TEXT("The heat shield and the parachute are not in the simulator yet."));
			S.Add(TEXT("Nobody has reached Mars yet. This is the simulator the crew trains with."));
			S.Add(TEXT(""));
			S.Add(FString::Printf(TEXT("Attempts %d, safe landings %d"), B.MarsLanding.Tries, B.MarsLanding.Good));
			if (B.MarsLanding.BestMiss >= 0.f) { S.Add(FString::Printf(TEXT("Closest to the pad: %.1f m"), B.MarsLanding.BestMiss)); }
			S.Add(TEXT(""));
			S.Add(TEXT("#The way home"));
			const FString Wait = A9Ascent::CannotLand(B.Auto.Mars.Ascent);
			S.Add(Wait.IsEmpty() ? FString(TEXT("The ascent vehicle is full of oxygen made on Mars. The crew may land")) : Wait);
			S.Add(TEXT("ARES only lands. A second ship flies ahead, waits on the ground and brings the crew back up."));
		}
		if (Row >= 360 && Row < 360 + A9Drone::Count)
		{
			const A9Drone::FSpec& X = A9Drone::Fleet()[Row - 360];
			S.Add(FString(TEXT("#")) + X.Name);
			S.Add(X.What);
			S.Add(FString::Printf(TEXT("%.1f kg on Earth"), X.Mass));
			if (X.bReady)
			{
				const A9Drone::FAir Thin = X.bMars ? A9Drone::Mars(0.8, FVector::ZeroVector) : A9Drone::FAir();
				S.Add(FString::Printf(TEXT("About %.0f minutes in the air"), A9Drone::HoverTime(A9Drone::Fresh(X, FVector::ZeroVector), X, Thin) / 60.0));
				if (X.bMars) { S.Add(TEXT("Nobody has reached Mars yet. This is the simulator the crew trains with.")); }
				S.Add(TEXT(""));
				S.Add(FString::Printf(TEXT("Flights %d, pictures %d"), B.Drone.Flights, B.Drone.Shots));
			}
			else { S.Add(TEXT("This one cannot be flown yet.")); }
		}
		if (Row >= 310 && Row < 310 + I.Sites.Num())
		{
			const int32 k = Row - 310;
			A9Geo::Report(I.Sites[k], S);
			S.Add(TEXT(""));
			S.Add(FString::Printf(TEXT("%.0f m from the lander"), FVector::Dist2D(I.Sites[k].At, Lander) * 0.01));
			const int32 T = A9Geo::NextTest(I.Sites[k]);
			if (I.LabSite == k) { S.Add(FString::Printf(TEXT("%s is running"), A9Geo::TestName(T))); }
			else if (I.Sites[k].Steps & A9Geo::InLab) { const FString Why = A9Geo::CanAnalyse(B, k); S.Add(Why.IsEmpty() ? FString::Printf(TEXT("E: %s, %.0f hours, %.0f kW"), A9Geo::TestName(T), A9Geo::TestHours(T), A9Geo::LabKw) : Why); }
			else if (!(I.Sites[k].Steps & A9Geo::Core)) { S.Add(I.Track == k ? TEXT("E: forget this destination") : TEXT("E: show the way")); }
		}
		else if (Row >= 340 && Row < 360) { const FA9GeoMission& M = A9Geo::Missions()[Row - 340]; S.Add(FString(TEXT("#")) + M.Name); S.Add(M.Order); S.Add(FString::Printf(TEXT("Funding %.0f M, science %.0f"), M.Reward, M.Science)); if (Row == 342) { S.Add(TEXT("")); S.Add(TEXT("In real history: Apollo 15 brought home a meteorite grain from this region in 1971. It weighs 3 milligrams.")); } }
		else
		{
			S.Add(TEXT("#Know the ground first"));
			S.Add(TEXT("A satellite sees colour and weak magnetic fields. Only a sample tells what a place is made of."));
			S.Add(TEXT("The sites belong to the story. Their chemistry comes from real Apollo 15 samples."));
			S.Add(TEXT("There is no ice here. Ice needs the dark craters at the poles."));
		}
		break;
	}
	case EPanel::Works:
	{
		const FA9WorksRecord& W = B.Industry.Works;
		const float Spare = A9Base::PowerMade(B) - A9Base::PowerUsed(B), Kw = A9Works::Draw(B, Spare);
		Board->Title = TEXT("Processing plant");
		Head(TEXT("ORE"));
		Add(TEXT("The digger works at"), A9Works::OreName(B), true, 400);
		Head(TEXT("PROCESS"));
		for (int32 k = 0; k < A9Works::ProcessCount; ++k) { const FString Why = A9Works::CanRun(B, k); Add(A9Works::Name(k), !Why.IsEmpty() ? Why : (W.Process == k ? (Kw > 0.f ? FString::Printf(TEXT("Running, %.0f kW"), Kw) : FString(TEXT("Waits for power"))) : FString(TEXT("Choose"))), Why.IsEmpty(), 410 + k); }
		Head(TEXT("WORKSHOP"));
		for (int32 k = 0; k < A9Works::MakeCount; ++k) { const FString Why = A9Works::CanMake(B, k); Add(A9Works::MakeName(k), Why.IsEmpty() ? FString(TEXT("Ready")) : Why, Why.IsEmpty(), 420 + k); }
		const int32 Row = RowParam.IsValidIndex(Pick) ? RowParam[Pick] : -1;
		if (Row >= 420) { A9Works::DescribeMake(B, Row - 420, S); }
		else if (Row >= 410) { A9Works::Describe(B, Row - 410, S); }
		else
		{
			S.Add(TEXT("#Choose the ore"));
			S.Add(TEXT("E: next place. A place can be used when its minerals are known."));
			const FA9GeoType& T = A9Geo::Types()[A9Works::OreType(B)];
			S.Add(FString::Printf(TEXT("Iron oxide %.0f %%, aluminium oxide %.0f %%"), T.Ox[3], T.Ox[2]));
			S.Add(A9Works::IsRock(A9Works::OreType(B)) ? TEXT("Hard rock. It must be crushed first") : TEXT("Loose soil"));
		}
		S.Add(TEXT(""));
		S.Add(TEXT("#In store"));
		S.Add(FString::Printf(TEXT("Oxygen for engines %.0f kg, iron %.0f kg"), B.LoxKg, W.Iron));
		S.Add(FString::Printf(TEXT("Alloy %.0f kg, iron-nickel %.1f kg"), W.Alloy, W.Nickel));
		S.Add(FString::Printf(TEXT("Path: %d of %d slabs"), W.Slabs, A9Works::PathSlabs));
		break;
	}
	case EPanel::Auto: FillAuto(); break;
	case EPanel::Tech: FillTech(); break;
	case EPanel::Books: FillBooks(); break;
	case EPanel::Log:
		Board->Title = TEXT("Base Log");
		for (int32 i = B.Log.Num() - 1; i >= 0; --i) { Add(B.Log[i], TEXT(""), true, -1); }
		if (R.Num() == 0) { Add(TEXT("Nothing yet"), TEXT(""), false, -1); }
		S.Add(TEXT("#Totals"));
		S.Add(FString::Printf(TEXT("%d cargo flights"), B.Flights));
		S.Add(FString::Printf(TEXT("%d complete deliveries"), B.Deliveries));
		S.Add(FString::Printf(TEXT("%d repairs"), B.Repairs));
		S.Add(FString::Printf(TEXT("Science %.0f"), B.Science));
		break;
	default: break;
	}
	Board->Selected = Pick;
}

void AA9BaseSite::PanelUse()
{
	FA9BaseRecord& B = Rec();
	if (!RowParam.IsValidIndex(Pick)) { return; }
	const int32 P = RowParam[Pick];
	Sound(TEXT("SW_EX_Bip"), 0.25f);
	switch (Panel)
	{
	case EPanel::Main:
		if (P == 100) { SetResting(true); }
		else { OpenPanel(static_cast<EPanel>(P)); }
		break;
	case EPanel::Build: if (P >= 0 && A9Base::CanStake(B, P).IsEmpty()) { BeginPlan(P); } break;
	case EPanel::Cargo: if (P == 50) { if (Board->Rows[Pick].bEnabled) { BeginPlan(A9Base::N); } } else if (P >= 0 && Board->Rows[Pick].bEnabled) { PickVehicle = P; OpenPanel(EPanel::Manifest); } break;
	case EPanel::Manifest:
		if (P == 1000)
		{
			if (bShip && bShipDown) { bShip = bShipDown = bLeaving = false; if (Ship) { Ship->DestroyComponent(); Ship = nullptr; } }
			if (A9Base::Order(B, PickVehicle, Load)) { OpenPanel(EPanel::Closed); Tell(TEXT("Order sent. The lander is being loaded on Earth"), 7.f); Say(TEXT("MB_Order")); Save(true); }
		}
		else if (P >= 0 && Board->Rows[Pick].bEnabled && Load.Num() < 12 && !(Load.Contains(P) && A9Base::Items()[P].For >= 0) && !(P == 0 && Load.Contains(0)) && !(P == A9Base::ReactorItem && B.Reactors + Load.FilterByPredicate([](int32 X) { return X == A9Base::ReactorItem; }).Num() >= A9Base::MaxReactors)) { Load.Add(P); }
		break;
	case EPanel::Geology:
		if (P == 300) { if (A9Geo::StartSurvey(B)) { Save(true); } }
		else if (P >= 310 && P < 310 + B.Industry.Sites.Num())
		{
			const int32 k = P - 310;
			if (A9Geo::Analyse(B, k)) { Save(true); }
			else if (!(B.Industry.Sites[k].Steps & A9Geo::Core)) { B.Industry.Track = B.Industry.Track == k ? -1 : k; Save(true); }
		}
		else if (P == 330 && A9Geo::MakeTubes(B)) { Save(true); }
		else if (P == 380) { if (Board->Rows[Pick].bEnabled) { OpenMarsLanding(); return; } }
		else if (P >= 360 && P < 360 + A9Drone::Count && Board->Rows[Pick].bEnabled)
		{
			if (!A9Drone::Fleet()[P - 360].bMars && B.Drone.Harm[P - 360] > 0.4f) { B.Parts -= 1.f; B.Drone.Harm[P - 360] = 0.f; Save(true); }
			else { OpenDrone(P - 360); return; }
		}
		break;
	case EPanel::Works:
		if (P == 400) { A9Works::NextOre(B); Save(true); }
		else if (P >= 420) { if (A9Works::Make(B, P - 420)) { Save(true); } }
		else if (P >= 410 && A9Works::CanRun(B, P - 410).IsEmpty()) { B.Industry.Works.Process = static_cast<uint8>(P - 410); Save(true); }
		break;
	case EPanel::Ares: if (P == 500) { OpenPanel(EPanel::Yard); } break;
	case EPanel::Yard:
		if (!Board->Rows[Pick].bEnabled) { break; }
		if (P == 501 || P == 502) { OpenOrbit(P == 502); return; }
		if (P == 503) { B.Itv.Step = static_cast<uint8>(A9Yard::EStep::Arm); B.Itv.Hours = 0.f; Save(true); }
		else if (P == 504) { if (A9Yard::Order(B)) { Tell(TEXT("Order sent. It launches from Earth"), 6.f); Save(true); } }
		else if (P >= 540) { if (A9Yard::StartTest(B, P - 540)) { Save(true); } }
		break;
	case EPanel::Health:
	{
		FA9HealthRecord& H = A9LunarMemory::Get().Health;
		if (P == 710) { H.ExerciseHalfHours = static_cast<uint8>((H.ExerciseHalfHours + 1) % 6); Save(true); }
		else if (P == 711) { H.SleepHours = static_cast<uint8>(H.SleepHours >= 9 ? 5 : H.SleepHours + 1); Save(true); }
		break;
	}
	case EPanel::Systems: if (P == 600) { B.NightFirst = static_cast<uint8>((B.NightFirst + 1) % 3); Save(true); } break;
	case EPanel::Auto: UseAuto(P, false); break;
	case EPanel::Tech: UseTech(P); break;
	case EPanel::Books: if (Board->Rows[Pick].bEnabled) { OpenBook(P - 900); } return;
	case EPanel::Horizon: if (P >= 200 && A9Base::TestKit(B, P - 200)) { Save(true); } break;
	default: break;
	}
}

void AA9BaseSite::PanelInput(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	if (!PC || (Menu && Menu->IsMenuOpen())) { return; }
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	if (bFlying || (IsValid(Orbit) && Orbit->IsOpen())) { return; }
	if (IsReading())
	{
		if (Hit({ EKeys::Right, EKeys::D, EKeys::SpaceBar, EKeys::PageDown, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_RightShoulder })) { BookKey(1); }
		else if (Hit({ EKeys::Left, EKeys::A, EKeys::PageUp, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftShoulder })) { BookKey(-1); }
		else if (Hit({ EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { BookKey(0); }
		return;
	}
	if (Mend >= 0)
	{
		const float Y = PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY);
		RepeatIn -= Dt;
		if (FMath::Abs(Y) < 0.4f && !PC->IsInputKeyDown(EKeys::W) && !PC->IsInputKeyDown(EKeys::S)) { RepeatIn = 0.f; }
		if (Hit({ EKeys::Up, EKeys::Gamepad_DPad_Up }) || ((PC->IsInputKeyDown(EKeys::W) || Y > 0.5f) && RepeatIn <= 0.f)) { RepeatIn = 0.35f; MendKey(0); }
		else if (Hit({ EKeys::Down, EKeys::Gamepad_DPad_Down }) || ((PC->IsInputKeyDown(EKeys::S) || Y < -0.5f) && RepeatIn <= 0.f)) { RepeatIn = 0.35f; MendKey(1); }
		else if (Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom })) { MendKey(2); }
		else if (Hit({ EKeys::F, EKeys::Gamepad_FaceButton_Left })) { MendKey(3); }
		else if (Hit({ EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { MendKey(4); }
		return;
	}
	if (bResting)
	{
		if (RestAngle > 2.f && Hit({ EKeys::E, EKeys::Enter, EKeys::SpaceBar, EKeys::B, EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_DPad_Left })) { SetResting(false); }
		return;
	}
	if (Hit({ EKeys::B, EKeys::Gamepad_DPad_Left })) { if (PlanFor >= 0) { PlanFor = -1; Tell(TEXT("Planning stopped"), 3.f); } else { ToggleBoard(); } return; }
	if (Panel == EPanel::Closed) { return; }
	// Yukarı / aşağı: basılı tutunca tekrarlar.
	const bool bUp = PC->IsInputKeyDown(EKeys::Up) || PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Gamepad_DPad_Up) || PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY) > 0.5f;
	const bool bDown = PC->IsInputKeyDown(EKeys::Down) || PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Gamepad_DPad_Down) || PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY) < -0.5f;
	RepeatIn -= Dt;
	if (!bUp && !bDown) { RepeatIn = 0.f; }
	else if (RepeatIn <= 0.f && Board && Board->Rows.Num())
	{
		RepeatIn = 0.17f;
		for (int32 k = 0; k < Board->Rows.Num(); ++k) { Pick = (Pick + (bUp ? -1 : 1) + Board->Rows.Num()) % Board->Rows.Num(); if (!Board->Rows[Pick].bHead) { break; } }
	}
	if (Hit({ EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { OpenPanel(Panel == EPanel::Main || Panel == EPanel::Books ? EPanel::Closed : (Panel == EPanel::Manifest ? EPanel::Cargo : (Panel == EPanel::Yard ? EPanel::Ares : EPanel::Main))); return; }
	if (Panel == EPanel::Manifest && Hit({ EKeys::X, EKeys::Delete, EKeys::Gamepad_FaceButton_Left }) && RowParam.IsValidIndex(Pick)) { const int32 At = Load.FindLast(RowParam[Pick]); if (At != INDEX_NONE) { Load.RemoveAt(At); } }
	if (Panel == EPanel::Auto && Hit({ EKeys::X, EKeys::Delete, EKeys::Gamepad_FaceButton_Left }) && RowParam.IsValidIndex(Pick)) { UseAuto(RowParam[Pick], true); }
	if (Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom })) { PanelUse(); if (Panel == EPanel::Closed) { return; } }
	FillPanel();
}

// ---------------------------------------------------------------------------
// Test pilotu: oyuncunun yaptığını yapar (sipariş, yer, kasa, donanım, kablo, deneme)
// ---------------------------------------------------------------------------

bool AA9BaseSite::PilotTick(float Dt, FVector& Where, bool& bUse)
{
	bUse = false;
	if (!PilotOn()) { return false; }
	FA9BaseRecord& B = Rec();
	PilotT += Dt;
	if (bShip && !bShipDown) { return false; }
	const FVector P = Who.IsValid() ? Who->GetActorLocation() : Centre;
	// Yürünecek iş varsa dinlenme biter.
	bool bHere = false;
	FVector Goal;
	GoalText(Goal, bHere);
	const bool bTesting = TestJob >= 0;
	const bool bWork = !bHere && PlanFor < 0 && !bTesting;
	if (bWork)
	{
		if (bResting) { SetResting(false); }
		Where = Goal;
		if (FVector::Dist2D(P, Goal) < 170.0 && PilotT > 1.2f) { bUse = true; PilotT = 0.f; }
		return true;
	}
	if (bTesting) { return false; }
	// Sipariş ve yer: panodaki kurallarla aynı işlevler.
	const EA9CargoState F = static_cast<EA9CargoState>(B.Flight.State);
	if ((F == EA9CargoState::None || F == EA9CargoState::Unloaded || F == EA9CargoState::Lost) && PilotT > 1.f)
	{
		static const int32 Order[] = { 2, 9, 5, 0, 8, 3, 4, 1, 6, 7 };
		const int32 V = A9Base::Running(B, EA9Building::Landing) ? 2 : 1;
		TArray<int32> L;
		if (B.Parts < 3.f) { L.Add(14); }
		if (B.Oxygen < 90.f) { L.Add(12); }
		if (A9Base::FoodDays(B) < 20.f) { L.Add(A9Base::People(B) > 2 ? 20 : 13); }
		if (B.Water < 40.f) { L.Add(11); }
		const int32 Small = L.Num();
		auto Try = [&](int32 I) { L.Add(I); if (!A9Base::CanOrder(B, V, L).IsEmpty()) { L.Pop(); } };
		if (!B.bRobots) { Try(0); }
		for (int32 i : Order) { const int32 M = A9Base::Buildings()[i].Module; if (B.Buildings[i].State < static_cast<uint8>(EA9BuildState::Unpacking) && A9Base::Buildings()[i].Phase <= A9Base::Phase(B) + 1 && !B.Crates.ContainsByPredicate([M](const FA9Crate& C) { return C.Item == M; })) { Try(M); } }
		if (L.Num() > Small)
		{
			if (bShip && bShipDown) { bShip = bShipDown = bLeaving = false; if (Ship) { Ship->DestroyComponent(); Ship = nullptr; } }
			if (A9Base::Order(B, V, L)) { Say(TEXT("MB_Order")); Save(true); }
		}
		PilotT = 0.f;
	}
	if (PlanFor < 0)
	{
		static const int32 Order[] = { 2, 9, 5, 0, 8, 3, 4, 1, 6, 7 };
		for (int32 i : Order)
		{
			if (!A9Base::CanStake(B, i).IsEmpty()) { continue; }
			FVector At;
			float Yaw = 0.f;
			if (Suggest(i, At, Yaw)) { A9Base::Stake(B, i, At, Yaw); BuildVisual(i); Say(TEXT("MB_Staked")); }
			else { UE_LOG(LogA9Cargo, Warning, TEXT("[A9] %s için uygun yer bulunamadı"), A9Base::Buildings()[i].Code); }
			break;
		}
	}
	if (!bResting && PilotT > 0.6f && A9Base::Phase(B) < 4) { SetResting(true); }
	return false;
}
