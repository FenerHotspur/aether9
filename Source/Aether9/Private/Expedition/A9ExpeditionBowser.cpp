// A9ExpeditionBowser.cpp : MAY'ın asıl işi. Helikopterin yanına çek, in, dolabın önünde bir kez E: toprak kablosu takılır, hortum makaradan çözülür, vana açılır, JP-4 akar.
// Dolunca ağız kendiliğinden atar; istediğin an E ile kesersin, hortum makaraya sarılır. Araç ya da helikopter yerinden oynarsa akış durur.
// Şirketin üç tankeri de (araç 9-11) aynı hortumu kullanır: müşterinin dolum ağzına verir, demiryolu rampasından ve garajın tankından alır. Şoför doldururken de aynı hortum görünür.
// Akış dakikada 60 galon (3,79 L/s): basınçsız tabanca ile dönemin tankeri. JP-4 0,77 kg/L. Alınan litre MAY'ın deposundan düşer, helikopterin göstergesi aynı kilogramı okur.

#include "Expedition/A9ExpeditionController.h"

#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Expedition/A9ExpeditionCompany.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Bowser, Log, All);

namespace
{
	constexpr double LoadFull = 5300.0, Litres = 3.785, Jp4 = 0.77, HoseMost = 11.0, FuelFull = 640.0, Unroll = 3.2, ClipFor = 0.7;
	constexpr int32 Links = 36;
	const FVector ReelAt(-2.80, 1.18, 0.93), FillAt(-1.15, -1.22, 1.72);      // MAY ekseninde makara (iki yanda); helikopter ekseninde sağ arka dolum ağzı
	enum EGoal : int32 { GoNone = -1, GoHeli = 100, GoRack, GoFill, GoEmpty };      // 0-8: müşteri
	struct FBowser { int32 Ride = 8, Goal = GoHeli; bool bAuto = false; FVector Mouth = FVector::ZeroVector; double Load = LoadFull, Given = 0.0, Out = 0.0, Since = 0.0, Side = 1.0; bool bOn = false, bFlow = false; FVector May = FVector::ZeroVector, Heli = FVector::ZeroVector; } Bw;
	FVector RidePoint(int32 Ride, const FVector& L) { double Yaw = 0.0; const FVector T = A9Base::RidePlace(Ride, &Yaw); return T + FRotator(0.0, Yaw, 0.0).RotateVector(L); }
	FVector InRide(int32 Ride, const FVector& L) { double Yaw = 0.0; const FVector T = A9Base::RidePlace(Ride, &Yaw); return FRotator(0.0, Yaw, 0.0).UnrotateVector(L - T); }
	FVector MayPoint(const FVector& L) { return RidePoint(Bw.Ride, L); }
	FVector PortOf(int32 c) { const A9MayCo::FClientSpec& K = A9MayCo::Client(c); return FVector(K.PortX, K.PortY, A9Base::GroundUp(K.PortX, K.PortY) + 0.92); }
	FVector RackArm() { return FVector(A9MayCo::RackX - 1.9, A9MayCo::RackY, A9Base::GroundUp(A9MayCo::RackX, A9MayCo::RackY) + 1.05); }
	bool Reaches(int32 Ride, const FVector& Mouth) { return FMath::Min(FVector::Dist(RidePoint(Ride, ReelAt), Mouth), FVector::Dist(RidePoint(Ride, FVector(ReelAt.X, -ReelAt.Y, ReelAt.Z)), Mouth)) < HoseMost; }
	/** Oyuncu rampada hangi yakıtı alır: yükü varsa onu, yoksa garajının en acil siparişini, o da yoksa en az kalanı. */
	int32 Needs(int32 i)
	{
		const A9MayCo::FCompany& Co = A9Company::Now(); const A9MayCo::FTruck& T = Co.Truck[i];
		if (T.Cargo > 1.0) { return T.Fuel; }
		int32 F = A9MayCo::Gasoline; double Worst = -1.0;
		for (int32 c = 0; c < A9MayCo::Clients; ++c) { const double W = (Co.Order[c].bOn ? 1.0 : 0.0) + (Co.Order[c].bOn && Co.Order[c].Depot == i ? 1.0 : 0.0) + 1.0 - Co.Stock[c] / A9MayCo::Client(c).Full; if (W > Worst && (c != 7 || Co.Order[c].bOn)) { Worst = W; F = A9MayCo::Client(c).Fuel; } }
		return F;
	}
	const TCHAR* const LoadWord[4] = { TEXT("Load gasoline"), TEXT("Load diesel"), TEXT("Load jet fuel"), TEXT("Load rocket fuel") };
	const TCHAR* const WantWord[4] = { TEXT("This tank takes gasoline."), TEXT("This tank takes diesel."), TEXT("This tank takes jet fuel."), TEXT("This tank takes rocket fuel.") };
}

/** Dolum ağzı, tünel ekseninde (m). */
FVector AA9ExpeditionController::FuelMouth() const
{
	return FVector(HeliNow.X, HeliNow.Y, HeliNow.Z) + FRotator(0.0, FMath::RadiansToDegrees(HeliNow.Yaw), 0.0).RotateVector(FillAt);
}

bool A9Company::HoseOn(int32 Ride) { return Bw.bOn && !Bw.bAuto && Bw.Ride == Ride; }

/** Oyuncu hangi tankerin pompa dolabının önünde ve hortum nereye yetişiyor? Dönen: araç ya da -1. */
int32 AA9ExpeditionController::BowserAt(int32& Goal, FVector& Mouth) const
{
	Goal = GoNone;
	if (!bWalk || bDriving || bBike || bHeli || IsIndoors() || LiftSide >= -1) { return -1; }
	const FVector Me = InTunnelFrame(WalkAt);
	for (int32 r = 8; r < RideCount; ++r)
	{
		const FVector L = InRide(r, Me);
		if (L.X < -3.7 || L.X > -1.5 || FMath::Abs(L.Y) < 1.15 || FMath::Abs(L.Y) > 2.9) { continue; }
		if (Bw.bOn && !Bw.bAuto && Bw.Ride == r) { Goal = Bw.Goal; Mouth = Bw.Mouth; return r; }
		const A9MayCo::FTruck* T = r > 8 ? &A9Company::Now().Truck[r - 9] : nullptr;
		if (T && T->State != A9MayCo::Player && T->State != A9MayCo::Left) { return -1; }      // şoförün işi
		if (Heli.Frame && !HeliNow.bRun && HeliNow.Rotor < 0.05 && HeliNow.Fuel < FuelFull - 4.0 && (T ? T->Cargo > 1.0 && T->Fuel == A9MayCo::Jet : Bw.Load > 1.0) && Reaches(r, FuelMouth())) { Goal = GoHeli; Mouth = FuelMouth(); return r; }
		if (!T) { return -1; }
		for (int32 c = 0; c < A9MayCo::Clients; ++c) { if (Reaches(r, PortOf(c))) { Goal = c; Mouth = PortOf(c); return r; } }
		if (Reaches(r, RackArm())) { Goal = GoRack; Mouth = RackArm(); return r; }
		if (Reaches(r, A9Company::DepotCapAt(r - 9))) { Goal = T->Cargo > 1.0 ? GoEmpty : GoFill; Mouth = A9Company::DepotCapAt(r - 9); return r; }
		return -1;
	}
	return -1;
}

bool AA9ExpeditionController::NearBowser() const { int32 Goal; FVector Mouth; return BowserAt(Goal, Mouth) >= 0; }

FString AA9ExpeditionController::BowserUse() const
{
	int32 Goal; FVector Mouth;
	const int32 r = BowserAt(Goal, Mouth);
	if (r < 0) { return FString(); }
	if (Bw.bOn && !Bw.bAuto && Bw.Ride == r) { return TEXT("Close the valve"); }
	if (Goal == GoHeli) { return TEXT("Fuel the helicopter"); }
	const A9MayCo::FCompany& Co = A9Company::Now(); const A9MayCo::FTruck& T = Co.Truck[r - 9];
	if (Goal == GoRack) { return T.Cargo >= A9MayCo::Load - 1.0 ? TEXT("The tanker is full.") : LoadWord[Needs(r - 9)]; }
	if (Goal == GoFill) { const int32 F = Needs(r - 9); return Co.Depot[r - 9].Stock[F] > 1.0 ? LoadWord[F] : TEXT("The depot tank is empty. Load at the railroad."); }
	if (Goal == GoEmpty) { return TEXT("Pump it into the depot tank"); }
	if (T.Cargo <= 1.0) { return TEXT("The tanker is empty. Load at the railroad."); }
	if (T.Fuel != A9MayCo::Client(Goal).Fuel) { return WantWord[A9MayCo::Client(Goal).Fuel]; }
	return Co.Stock[Goal] >= A9MayCo::Client(Goal).Full - 1.0 ? TEXT("This tank is full.") : TEXT("Connect the hose and fill the tank");
}

bool AA9ExpeditionController::UseBowser()
{
	int32 Goal; FVector Mouth;
	const int32 r = BowserAt(Goal, Mouth);
	if (r < 0) { return false; }
	if (Bw.bOn && !Bw.bAuto && Bw.Ride == r) { StopBowser(TEXT("elle")); return true; }
	if (r > 8)
	{
		A9MayCo::FCompany& Co = A9Company::Now(); A9MayCo::FTruck& T = Co.Truck[r - 9];
		const bool bCan = Goal == GoRack ? T.Cargo < A9MayCo::Load - 1.0 && Co.Rail > 1.0 && Co.Depot[r - 9].Cash > 1.0 : Goal == GoFill ? Co.Depot[r - 9].Stock[Needs(r - 9)] > 1.0 : Goal < A9MayCo::Clients ? T.Cargo > 1.0 && T.Fuel == A9MayCo::Client(Goal).Fuel && Co.Stock[Goal] < A9MayCo::Client(Goal).Full - 1.0 : true;
		if (!bCan) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.25f, 0.8f); return true; }
		if (Goal == GoRack || Goal == GoFill) { T.Fuel = Needs(r - 9); }
		T.Pumped = 0.0;
	}
	const FVector L = InRide(r, InTunnelFrame(WalkAt));
	Bw.Ride = r; Bw.Goal = Goal; Bw.Mouth = Mouth; Bw.bAuto = false;
	Bw.bOn = true; Bw.bFlow = false; Bw.Since = 0.0; Bw.Given = 0.0; Bw.Out = 0.0; Bw.Side = L.Y > 0.0 ? 1.0 : -1.0;
	Bw.May = A9Base::RidePlace(r); Bw.Heli = FVector(HeliNow.X, HeliNow.Y, HeliNow.Z);
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.35f, 1.5f);      // toprak kablosu: yakıttan önce statik boşalır
	UE_LOG(LogA9Bowser, Display, TEXT("[A9] HORTUM acildi, arac %d hedef %d, %s"), r, Goal, *BowserText());
	return true;
}

void AA9ExpeditionController::StopBowser(const TCHAR* Why)
{
	if (!Bw.bOn) { return; }
	if (Bw.Ride > 8 && !Bw.bAuto)
	{
		A9MayCo::FCompany& Co = A9Company::Now(); const int32 i = Bw.Ride - 9; A9MayCo::FTruck& T = Co.Truck[i];
		if (Bw.Goal < A9MayCo::Clients) { Co.Finish(i, Bw.Goal); }
		else if (Bw.Goal == GoRack && T.Pumped > 1.0) { Co.Write(i, -1, 1, T.Pumped, -T.Pumped * A9MayCo::Cost(T.Fuel)); T.Pumped = 0.0; }
	}
	Bw.bOn = Bw.bFlow = false;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Vana"), 0.6f, 0.92f);
	UE_LOG(LogA9Bowser, Display, TEXT("[A9] HORTUM vana kapandi (%s), %s"), Why, *BowserText());
}

void AA9ExpeditionController::TickBowser(float Dt)
{
	if (!Tunnel) { return; }
	const FVector Me = bDriving ? A9Base::CarAt() : InTunnelFrame(WalkAt);
	A9MayCo::FCompany& Co = A9Company::Now();
	// Şoför doldururken ya da boşaltırken: yakındaki tankerin hortumu aynı parçalarla çizilir, sıvıyı şirketin hesabı taşır.
	if (!Bw.bOn || Bw.bAuto)
	{
		int32 Who = -1; double Best = 60.0;
		for (int32 i = 0; i < A9MayCo::Depots; ++i)
		{
			const A9MayCo::FTruck& T = Co.Truck[i];
			const double D = FVector2D::Distance(FVector2D(Me), FVector2D(T.At.X, T.At.Y));
			if ((T.State == A9MayCo::Pump || T.State == A9MayCo::Fill || T.State == A9MayCo::Unload) && T.Rest < 3.5 && D < Best) { Best = D; Who = i; }
		}
		if (Bw.bOn && Who != Bw.Ride - 9) { StopBowser(TEXT("sofor bitirdi")); }
		else if (!Bw.bOn && Who >= 0 && Bw.Out <= 0.0)
		{
			const A9MayCo::FTruck& T = Co.Truck[Who];
			Bw.Ride = 9 + Who; Bw.Goal = T.State == A9MayCo::Pump ? T.Who : T.Goal == A9MayCo::ToRack ? static_cast<int32>(GoRack) : static_cast<int32>(GoFill);
			Bw.Mouth = Bw.Goal < A9MayCo::Clients ? PortOf(Bw.Goal) : Bw.Goal == GoRack ? RackArm() : A9Company::DepotCapAt(Who);
			Bw.bOn = Bw.bAuto = true; Bw.bFlow = false; Bw.Since = 0.0; Bw.Side = InRide(Bw.Ride, Bw.Mouth).Y > 0.0 ? 1.0 : -1.0; Bw.May = A9Base::RidePlace(Bw.Ride);
		}
	}
	const double Far = FVector::Dist2D(Me, A9Base::RidePlace(Bw.Ride));
	if (Bw.bOn)
	{
		Bw.Since += Dt;
		if (Bw.Goal == GoHeli && (!Heli.Frame || bHeli || HeliNow.bRun)) { StopBowser(TEXT("helikopter")); }
		else if (FVector::Dist2D(Bw.May, A9Base::RidePlace(Bw.Ride)) > 0.25 || (Bw.Goal == GoHeli && FVector::Dist2D(Bw.Heli, FVector(HeliNow.X, HeliNow.Y, 0.0)) > 0.25)) { StopBowser(TEXT("yerinden oynadi")); }
		else if (Bw.Since > ClipFor)
		{
			Bw.Out = FMath::Min(Bw.Out + Dt / Unroll, 1.0);
			if (Bw.Out >= 1.0 && !Bw.bFlow) { Bw.bFlow = true; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Vana"), 0.7f); }
		}
	}
	else if (Bw.Out > 0.0) { Bw.Out = FMath::Max(Bw.Out - Dt / Unroll, 0.0); }
	if (Bw.bFlow && !Bw.bAuto && Bw.Goal != GoHeli)
	{
		const int32 i = Bw.Ride - 9; A9MayCo::FTruck& T = Co.Truck[i]; const double Was = T.Cargo;
		const bool bGo = Bw.Goal == GoRack ? Co.Take(i, Dt) : Bw.Goal == GoFill ? Co.DepotFill(i, Dt) : Bw.Goal == GoEmpty ? Co.DepotEmpty(i, Dt) : Co.Give(i, Bw.Goal, Dt);
		Bw.Given += FMath::Abs(T.Cargo - Was);
		if (!bGo) { StopBowser(TEXT("tamam")); }
	}
	else if (Bw.bFlow && !Bw.bAuto)
	{
		double& Load = Bw.Ride > 8 ? Co.Truck[Bw.Ride - 9].Cargo : Bw.Load;
		const double Give = FMath::Min3(Litres * Dt, Load, (FuelFull - HeliNow.Fuel) / Jp4);
		Load -= Give; Bw.Given += Give; HeliNow.Fuel += Give * Jp4;
		if (Bw.Ride > 8) { Co.Bill(Bw.Ride - 9, 8, Give); }
		if (HeliNow.Fuel >= FuelFull - 0.01) { StopBowser(TEXT("dolu")); }
		else if (Load <= 0.01) { StopBowser(TEXT("tanker bos")); }
	}

	// ---- hortum: makaradan dolum ağzına; ortası yere yatar
	if (Bw.Out <= 0.0 && !BowserHose) { return; }
	if (!BowserHose)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Hortum.SM_DV_Hortum"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Bowser, Error, TEXT("[A9] EKSIK MODEL: SM_DV_Hortum")); Bw.bOn = Bw.bFlow = false; Bw.Out = 0.0; return; }
		BowserHose = NewObject<UInstancedStaticMeshComponent>(this);
		BowserHose->SetMobility(EComponentMobility::Movable);
		BowserHose->SetStaticMesh(M);
		BowserHose->SetupAttachment(Tunnel);
		BowserHose->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		BowserHose->RegisterComponent();
		BowserNozzle = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Tabanca"), Tunnel, FTransform::Identity, true);
		if (!BowserNozzle) { UE_LOG(LogA9Bowser, Error, TEXT("[A9] EKSIK MODEL: SM_DV_Tabanca")); }
		BowserLoop[0] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Makara"));
		BowserLoop[1] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Pompa"));
		BowserDrawn = -1.0;
	}
	if (!FMath::IsNearlyEqual(BowserDrawn, Bw.Out, 1e-4))
	{
		BowserDrawn = Bw.Out;
		const FVector A = MayPoint(FVector(ReelAt.X, ReelAt.Y * Bw.Side, ReelAt.Z)), Mouth = Bw.Goal == GoHeli ? FuelMouth() : Bw.Mouth;
		const bool bPad = Bw.Goal == GoHeli;
		const FVector Side = FVector(Mouth.Y - A.Y, A.X - Mouth.X, 0.0).GetSafeNormal();
		auto At = [&](double T)
		{
			FVector P = FMath::Lerp(A, Mouth, T) + Side * 0.55 * FMath::Sin(UE_DOUBLE_PI * T);
			const double Bare = A9Base::GroundUp(P.X, P.Y), Ground = (bPad && FMath::Abs(HeliNow.Z - Bare) < 0.6 ? FMath::Max(Bare, HeliNow.Z) : Bare) + 0.045;      // pistin betonu çimden yüksektir
			// Uçlarda dik iner, arada yerde yatar.
			const double Down = FMath::SmoothStep(-0.04, 0.24, T) * (1.0 - FMath::SmoothStep(0.70, 1.05, T));
			P.Z = FMath::Max(FMath::Lerp(P.Z, Ground, Down), Ground);
			return FVector(P.X, -P.Y, P.Z) * 100.0;
		};
		TArray<FTransform> All;
		for (int32 i = 0; i < Links; ++i)
		{
			const double T0 = static_cast<double>(i) / Links, T1 = FMath::Min((i + 1.0) / Links, Bw.Out);
			if (T0 >= Bw.Out) { break; }
			const FVector P = At(T0), Q = At(T1);
			All.Emplace((Q - P).Rotation(), P, FVector((Q - P).Size() / 100.0 + 0.004, 1.7, 1.7));
		}
		BowserHose->ClearInstances();
		if (All.Num()) { BowserHose->AddInstances(All, false); }
		if (BowserNozzle)
		{
			BowserNozzle->SetVisibility(Bw.Out > 0.02);
			const FVector End = At(Bw.Out), To = ((bPad ? FVector(HeliNow.X, -HeliNow.Y, 0.0) : FVector(Mouth.X, -Mouth.Y, 0.0)) * 100.0 - (bPad ? End : FVector(A.X, -A.Y, 0.0) * 100.0)).GetSafeNormal2D();
			BowserNozzle->SetRelativeLocationAndRotation(End - To * 12.0, To.Rotation() + FRotator(-10.0, 0.0, 0.0));
		}
	}
	const float Near = !bWalk || WhichRoom() >= 0 ? 0.f : static_cast<float>(1.0 / (1.0 + Far * Far / 40.0));
	const bool bReel = Bw.Out > 0.0 && Bw.Out < 1.0;
	if (BowserLoop[0]) { BowserLoop[0]->SetVolumeMultiplier(FMath::Max(bReel ? 0.55f * Near : 0.f, 0.001f)); BowserLoop[0]->SetPitchMultiplier(Bw.bOn ? 1.f : 1.12f); }
	BowserPump = FMath::FInterpTo(BowserPump, Bw.bFlow ? 1.f : 0.f, Dt, Bw.bFlow ? 1.6f : 2.6f);
	if (BowserLoop[1]) { BowserLoop[1]->SetVolumeMultiplier(FMath::Max(0.6f * Near * BowserPump, 0.001f)); BowserLoop[1]->SetPitchMultiplier(0.55f + 0.45f * BowserPump); }
	if (Bw.Out <= 0.0 && !Bw.bOn && BowserPump < 0.02f) { ClearBowser(); }
}

void AA9ExpeditionController::ClearBowser()
{
	if (BowserHose) { BowserHose->DestroyComponent(); BowserHose = nullptr; }
	if (BowserNozzle) { BowserNozzle->DestroyComponent(); BowserNozzle = nullptr; }
	for (TObjectPtr<UAudioComponent>& L : BowserLoop) { if (L) { L->Stop(); L->DestroyComponent(); L = nullptr; } }
	Bw.bOn = Bw.bFlow = Bw.bAuto = false; Bw.Out = 0.0; BowserPump = 0.f;
}

/** a9.Sefer yakit [kg]: sınama için helikopterin yakıtını düşürür ve durumu yazar. */
FString AA9ExpeditionController::BowserText(float Kg)
{
	if (Kg > 0.f) { HeliNow.Fuel = FMath::Clamp(static_cast<double>(Kg), 1.0, FuelFull); }
	return FString::Printf(TEXT("YAKIT helikopter %.1f kg, arac %d yuk %.0f L, verilen %.1f L, hortum %.2f, akis %d, yakin %d, uzaklik %.1f m"), HeliNow.Fuel, Bw.Ride, Bw.Ride > 8 ? A9Company::Now().Truck[Bw.Ride - 9].Cargo : Bw.Load, Bw.Given, Bw.Out, Bw.bFlow ? 1 : 0, NearBowser() ? 1 : 0,
		FMath::Min(FVector::Dist(MayPoint(ReelAt), FuelMouth()), FVector::Dist(MayPoint(FVector(ReelAt.X, -ReelAt.Y, ReelAt.Z)), FuelMouth())));
}
