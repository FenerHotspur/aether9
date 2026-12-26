// A9ExpeditionYard.cpp : pist kenarındaki römorklu jeneratör, el pompası ve variller (sahibin 26 Aralık kiti; Tools/a9_mk_kit.py Jen Var).
// Jeneratör gerçek işini yapar: marş, ısınma, gerilim, yakıt. Deposu dipte başlar; çalışır, tekler, susar. Varildeki pompanın kolu çevrilince depo dolar, saha projektörleri yanar.

#include "Expedition/A9ExpeditionCargo.h"

#include "Components/AudioComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Expedition/A9ExpeditionController.h"
#include "Gamepad/A9Gamepad.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Yard, Log, All);

namespace
{
	const FVector GenHome(113.6, 131.0, 0.16);                                  // dingil; çeki oku +X'e bakar, pano -X'te
	constexpr double TankMax = 90.0, Burn = 5.0 / 3600.0, PerTurn = 0.25;       // L; 30 kW'lık takımın kısmi yükte saatte yaklaşık 5 L'si; döner el pompasının turu
	FVector GenAt = GenHome;
	double GenYaw = 0.0;
	bool bGenTow = false;
	FVector GenOut(const FVector& L) { return GenAt + FRotator(0.0, GenYaw, 0.0).RotateVector(L); }
	const FVector DrumBlue = GenHome + FVector(0.72, -0.95, 0.0);
	const FVector PumpAt = DrumBlue + FVector(0.0, -0.19, 0.862);
	const FVector DrumGreen[2] = { FVector(110.5, 135.0, 0.16), FVector(111.2, 135.2, 0.16) };
	constexpr double DrumR = 0.293, DrumH = 0.88;
	struct FGen { double Fuel = 0.022, Rpm = 0.0, Turns = 0.0; float Crank = 0.f, Cough = 0.f, Load = 0.f; bool bOn = false; bool bCranking = false; } Gen;
	struct FRoll { FVector At; double Yaw, Spin, V; } Red = { FVector(116.6, 133.4, 0.16), 20.0, 0.0, 0.0 };
	FVector YardUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	enum EPart { Body, Volt, Amp, Fuel, Lever, Hose, Blue, Pump, Crank, Green0, Green1, RedDrum, PartN };
	const FVector DialAt[3] = { FVector(-0.777, 0.281, 1.377), FVector(-0.777, 0.125, 1.377), FVector(-0.777, -0.013, 1.380) };
	const FVector GenLever(-0.776, -0.306, 1.271);
	// Sahanın iki projektör direğinin başları (A9ExpeditionScene.cpp, pist ekseninden tünel eksenine) ve ortaya bakışları.
	const FVector FloodAt[2] = { FVector(95.0, 163.0, 7.6), FVector(136.0, 136.0, 7.6) };
	const FVector FloodTo(113.0, 143.0, 0.2);
}

bool A9Yard::Hits(double X, double Y, double Grow)
{
	if (!bGenTow)                                                               // çekilirken çekiciye engel olmaz
	{
		const FVector G = FRotator(0.0, GenYaw, 0.0).UnrotateVector(FVector(X - GenAt.X, Y - GenAt.Y, 0.0));
		if (FMath::Abs(G.X - 0.13) < 0.95 + Grow && FMath::Abs(G.Y) < 0.80 + Grow) { return true; }
		if (G.X > 0.0 && G.X < 1.9 + Grow && FMath::Abs(G.Y) < 0.20 + Grow) { return true; }
	}
	for (const FVector& D : { DrumBlue, DrumGreen[0], DrumGreen[1] }) { if (FMath::Square(X - D.X) + FMath::Square(Y - D.Y) < FMath::Square(DrumR + Grow)) { return true; } }
	const FVector V = FRotator(0.0, Red.Yaw, 0.0).UnrotateVector(FVector(X - Red.At.X, Y - Red.At.Y, 0.0));
	return FMath::Abs(V.X) < DrumH * 0.5 + Grow && FMath::Abs(V.Y) < DrumR + Grow;
}

FVector A9Yard::OnGen(const FVector& Local) { return GenOut(Local); }
double A9Yard::GenHeading() { return GenYaw; }
bool A9Yard::Towed() { return bGenTow; }
void A9Yard::Tow(bool bOn) { bGenTow = bOn; }
void A9Yard::Follow(const FVector& Hook, double PullYaw, double Up, float Dt)
{
	constexpr double Arm = 1.86;                                                // dingilden halkaya
	FVector2D To = FVector2D(Hook.X - GenAt.X, Hook.Y - GenAt.Y).GetSafeNormal();
	if (To.IsNearlyZero()) { To = FVector2D(1.0, 0.0); }
	const double Bend = FMath::FindDeltaAngleDegrees(PullYaw, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)));
	if (FMath::Abs(Bend) > 74.0) { const double A = FMath::DegreesToRadians(PullYaw + FMath::Sign(Bend) * 74.0); To = FVector2D(FMath::Cos(A), FMath::Sin(A)); }
	GenAt.X = Hook.X - To.X * Arm; GenAt.Y = Hook.Y - To.Y * Arm;
	GenAt.Z = FMath::FInterpTo(static_cast<float>(GenAt.Z), static_cast<float>(Up), Dt, 6.f);
	GenYaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X));
}

void AA9ExpeditionController::BuildYard(USceneComponent* Base)
{
	GenAt = GenHome; GenYaw = 0.0; bGenTow = false;
	YardPart.Reset(); YardBeam.Reset();
	Gen = FGen(); Red = { FVector(116.6, 133.4, 0.16), 20.0, 0.0, 0.0 };
	auto Set = [this, Base](const TCHAR* Name, const FVector& At, double Yaw, bool bShadow)
	{
		UStaticMeshComponent* C = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_Mk")) + Name, Base, FTransform(FRotator(0.0, -Yaw, 0.0), YardUe(At)), bShadow);
		if (!C) { UE_LOG(LogA9Yard, Error, TEXT("[A9] EKSIK MODEL: SM_HV_Mk%s"), Name); }
		else { C->SetCullDistance(12000.f); C->SetCustomPrimitiveDataFloat(0, 0.8f); C->SetCustomPrimitiveDataFloat(1, 0.f); }
		YardPart.Add(C);
	};
	Set(TEXT("Jen"), GenAt, 0.0, true);
	for (const FVector& D : DialAt) { Set(TEXT("Ibre"), GenAt + D, 0.0, false); }
	Set(TEXT("Salter"), GenAt + GenLever, 0.0, false);
	Set(TEXT("Hortum"), GenAt, 0.0, false);
	Set(TEXT("VarilMavi"), DrumBlue, -90.0, true);
	Set(TEXT("Pompa"), PumpAt, -90.0, true);
	Set(TEXT("PompaKol"), PumpAt, -90.0, false);
	Set(TEXT("VarilYesil"), DrumGreen[0], 35.0, true);
	Set(TEXT("VarilYesil"), DrumGreen[1], 140.0, true);
	Set(TEXT("VarilKirmizi"), Red.At, 0.0, true);
	for (int32 i = 0; i < 2; ++i)
	{
		USpotLightComponent* L = AddBeam(Base, FloodAt[i]);
		const FVector Way = YardUe(FloodTo) - YardUe(FloodAt[i]);
		L->SetRelativeLocationAndRotation(YardUe(FloodAt[i]), Way.Rotation());
		L->SetOuterConeAngle(52.f); L->SetInnerConeAngle(22.f);
		L->SetVisibility(false);
		YardBeam.Add(L);
	}
}

void AA9ExpeditionController::TickYard(float Dt, bool bCrank)
{
	if (YardPart.Num() != PartN || Dt <= 0.f) { return; }
	const FVector Me = InTunnelFrame(WalkAt);
	const double Far = FVector::Dist2D(Me, GenAt);
	if (Far > 160.0 && !Gen.bOn && Gen.Rpm < 1.0) { return; }
	if (YardTest > 0.f) { YardTest -= Dt; bCrank = true; }

	// ---- pompa: kol dönerken akar; saniyede bir tur
	if (bCrank)
	{
		const double Was = Gen.Turns;
		Gen.Turns += Dt * 1.05;
		Gen.Fuel = FMath::Min(TankMax, Gen.Fuel + Dt * 1.05 * PerTurn);
		if (FMath::FloorToInt(Was * 2.0) != FMath::FloorToInt(Gen.Turns * 2.0)) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Gicirti"), 0.10f, 2.1f); A9Gamepad::Kick(this, 0.14f, 0.05f, false); }
	}
	if (!YardFlow) { YardFlow = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_PM_Akis")); }
	if (YardFlow) { YardFlow->SetVolumeMultiplier(FMath::Max(0.001f, FMath::FInterpTo(YardFlow->VolumeMultiplier, bCrank ? 0.45f : 0.f, Dt, 8.f))); }

	// ---- motor: marş 1,6 saniye çevirir; yakıt varsa tutar
	if (Gen.bCranking)
	{
		Gen.Crank += Dt;
		Gen.Rpm = FMath::FInterpTo(static_cast<float>(Gen.Rpm), 220.f, Dt, 6.f);
		if (Gen.Crank > 1.6f)
		{
			Gen.bCranking = false; Gen.bOn = Gen.Fuel > 0.004;
			UE_LOG(LogA9Yard, Display, TEXT("[A9] JENERATOR mars %s, depo %.3f L"), Gen.bOn ? TEXT("tuttu") : TEXT("TUTMADI"), Gen.Fuel);
		}
	}
	else if (Gen.bOn)
	{
		Gen.Fuel = FMath::Max(0.0, Gen.Fuel - Burn * (Gen.Rpm / 1800.0) * Dt);
		// Son damlalarda hava emer: devir düşer, toparlar, düşer.
		const double Lean = FMath::Clamp(Gen.Fuel / 0.010, 0.0, 1.0);
		Gen.Cough += Dt;
		const double Want = 1800.0 * (1.0 - (1.0 - Lean) * (0.35 + 0.30 * FMath::Sin(Gen.Cough * 9.0)));
		Gen.Rpm = FMath::FInterpTo(static_cast<float>(Gen.Rpm), static_cast<float>(Want), Dt, 1.1f);
		if (Gen.Fuel <= 0.0) { Gen.bOn = false; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_M4_Dur"), static_cast<float>(FMath::Clamp(1.0 - Far / 60.0, 0.0, 1.0))); UE_LOG(LogA9Yard, Display, TEXT("[A9] JENERATOR yakiti bitti, sustu")); }
	}
	else { Gen.Rpm = FMath::FInterpConstantTo(static_cast<float>(Gen.Rpm), 0.f, Dt, 750.f); }
	const double Volts = Gen.Rpm > 700.0 ? FMath::Clamp((Gen.Rpm - 700.0) / 1100.0, 0.0, 1.05) : 0.0;
	Gen.Load = FMath::FInterpTo(Gen.Load, Volts > 0.85 ? 1.f : 0.f, Dt, 1.6f);       // cıva buharlı lambalar yavaş açılır
	if (!YardHum) { YardHum = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_M4_2_B")); }
	if (YardHum)
	{
		const float Near2 = static_cast<float>(FMath::Clamp(3.0 / FMath::Max(Far, 3.0), 0.0, 1.0)) * (Far > 150.0 || IsIndoors() ? 0.f : 1.f);
		YardHum->SetVolumeMultiplier(FMath::Max(0.001f, 0.62f * Near2 * static_cast<float>(FMath::Clamp(Gen.Rpm / 500.0, 0.0, 1.0))));
		YardHum->SetPitchMultiplier(FMath::Clamp(static_cast<float>(Gen.Rpm / 1650.0), 0.4f, 1.4f));
	}
	if (Far < 2.2 && Gen.Rpm > 100.0 && !bDriving) { A9Gamepad::SetHum(this, 0.05f); }

	// ---- görünen parçalar: ibreler gerçek değeri gösterir, sıfır solda
	const double Shake = Gen.Rpm > 100.0 ? 0.0016 * FMath::Sin(Clock * 61.0) * (1.0 + 2.0 * FMath::Clamp(1.0 - Gen.Rpm / 1200.0, 0.0, 1.0)) : 0.0;
	const FQuat Stand = FRotator(0.0, -GenYaw, 0.0).Quaternion();
	if (UStaticMeshComponent* C = YardPart[Hose]) { C->SetVisibility(FVector::Dist2D(GenAt, GenHome) < 0.05); }      // hortum pompanın yanında kalır
	if (UStaticMeshComponent* C = YardPart[Body]) { C->SetRelativeLocationAndRotation(YardUe(GenOut(FVector(0.0, Shake, Shake * 0.5))), Stand); }
	const double Dial[3] = { Volts * 0.72, Gen.Load * 0.46, Gen.Fuel / 12.0 };       // yakıt göstergesinin dar aralığı: dipteki 12 L
	for (int32 i = 0; i < 3; ++i)
	{
		if (UStaticMeshComponent* C = YardPart[1 + i])
		{
			// Panoya bakan kişinin sağı -Y'dir (tünel ekseni). Yukarı bakan ibre X ekseninde döner: solda -50, sağda +50 derece.
			const double Deg = -50.0 + 100.0 * FMath::Clamp(Dial[i], 0.0, 1.0);
			C->SetRelativeLocationAndRotation(YardUe(GenOut(DialAt[i])), Stand * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-Deg)));
		}
	}
	if (UStaticMeshComponent* C = YardPart[Lever]) { C->SetRelativeLocationAndRotation(YardUe(GenOut(GenLever)), Stand * FQuat(FVector::RightVector, FMath::DegreesToRadians(Gen.bOn || Gen.bCranking ? 24.0 : -24.0))); }
	if (UStaticMeshComponent* C = YardPart[Crank])
	{
		// Kol, pompanın ekseninde (jeneratörün -X'i) döner; göbeği gövdenin yüzünde, boruya göre 22,5 cm yukarıda.
		C->SetRelativeLocationAndRotation(YardUe(PumpAt + FVector(-0.05, 0.0, 0.225)), FQuat(FVector::ForwardVector, Gen.Turns * 2.0 * UE_DOUBLE_PI) * FQuat(FVector::UpVector, FMath::DegreesToRadians(90.0)));
	}

	// ---- kırmızı varil: itilince yuvarlanır, yuvarlanma direnciyle durur
	if (FMath::Abs(Red.V) > 0.001)
	{
		const FVector Way = FRotator(0.0, Red.Yaw + 90.0, 0.0).Vector();
		const FVector To = Red.At + Way * Red.V * Dt;
		const FVector Was = Red.At;
		Red.At = FVector(1.0e6, 1.0e6, Was.Z);                                    // kendi kendine çarpmasın
		bool bStop = To.X < 104.0 || To.X > 118.2 || To.Y < 129.2 || To.Y > 136.5;
		for (const double S : { -0.42, 0.0, 0.42 }) { const FVector P = To + FRotator(0.0, Red.Yaw, 0.0).Vector() * S; bStop |= A9Yard::Hits(P.X, P.Y, DrumR) || A9Cargo::Hits(P.X, P.Y, DrumR); }
		Red.At = bStop ? Was : To;
		if (bStop) { if (FMath::Abs(Red.V) > 0.25) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.5f, 0.6f); } Red.V *= -0.22; }
		else { Red.Spin += Red.V * Dt / DrumR; }
		const double Drag = 0.20 * Dt;                                              // yaklaşık 0,02 g
		Red.V = FMath::Abs(Red.V) <= Drag ? 0.0 : Red.V - FMath::Sign(Red.V) * Drag;
	}
	if (UStaticMeshComponent* C = YardPart[RedDrum])
	{
		// Yatan varil: modelin +Z ekseni varilin ekseni boyunca yatar, sonra o eksende döner.
		const FVector Ax = YardUe(FRotator(0.0, Red.Yaw, 0.0).Vector()).GetSafeNormal();
		const FQuat Lay = FQuat(Ax, Red.Spin) * FQuat::FindBetweenNormals(FVector::UpVector, Ax);
		C->SetRelativeLocationAndRotation(YardUe(Red.At + FVector(0.0, 0.0, DrumR)) - Ax * DrumH * 50.0, Lay);
	}
	// ---- projektörler: gündüz de yanar ama gün ışığında ancak alacakaranlıkta görünür
	for (USpotLightComponent* L : YardBeam)
	{
		const bool bShow = Gen.Load > 0.02f && Far < 150.0 && !IsIndoors();
		L->SetVisibility(bShow);
		if (bShow) { L->SetIntensity(9000.f * Gen.Load); L->SetLightColor(FLinearColor(0.86f, 0.96f, 1.f)); }
	}
}

int32 AA9ExpeditionController::NearYard() const
{
	if (!bWalk || bDriving || YardPart.Num() != PartN) { return -1; }
	const FVector At = InTunnelFrame(WalkAt);
	const FVector G = FRotator(0.0, GenYaw, 0.0).UnrotateVector(At - GenAt);
	if (!bGenTow && G.X < -0.7 && G.X > -2.2 && FMath::Abs(G.Y) < 0.8) { return 0; }
	if (FVector::Dist2D(At, PumpAt) < 1.25 && FVector::Dist2D(GenAt, GenHome) < 0.05) { return 1; }
	if (FVector::Dist2D(At, Red.At) < 1.25 && FMath::Abs(Red.V) < 0.1) { return 2; }
	for (int32 i = 0; i < 2; ++i) { if (FVector::Dist2D(At, DrumGreen[i]) < 0.95) { return 3 + (FVector::Dist2D(At, DrumGreen[0]) < FVector::Dist2D(At, DrumGreen[1]) ? 0 : 1); } }
	return -1;
}

void AA9ExpeditionController::UseYard()
{
	const FVector At = InTunnelFrame(WalkAt);
	switch (NearYard())
	{
	case 0:
		if (Gen.bCranking) { return; }
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik"), 0.8f, 0.7f);
		A9Gamepad::Kick(this, 0.3f, 0.06f, false);
		if (Gen.bOn) { Gen.bOn = false; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_M4_Dur"), 0.8f); }
		else { Gen.bCranking = true; Gen.Crank = 0.f; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_M4_Mars"), 0.8f); }
		return;
	case 2:
	{
		const FVector Way = FRotator(0.0, Red.Yaw + 90.0, 0.0).Vector();
		Red.V = FVector::DotProduct(Red.At - At, Way) >= 0.0 ? 1.15 : -1.15;
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Takirti"), 0.35f, 0.7f);
		A9Gamepad::Kick(this, 0.35f, 0.12f);
		return;
	}
	case 3: PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.30f, 0.95f); return;       // dolu: tok ve kısa
	case 4: PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_3"), 0.55f, 0.50f); return;       // boş: uzun çınlar
	default: return;
	}
}

const TCHAR* AA9ExpeditionController::YardHint() const
{
	switch (NearYard())
	{
	case 0: return Gen.bOn ? TEXT("Stop the generator") : TEXT("Start the generator");
	case 1: return Gen.Fuel >= TankMax ? TEXT("") : TEXT("Hold: crank the fuel pump");
	case 2: return TEXT("Roll the barrel");
	case 3: case 4: return TEXT("Knock on the barrel");
	default: return TEXT("");
	}
}

FString AA9ExpeditionController::YardText() const
{
	return FString::Printf(TEXT("SAHA devir %.0f, depo %.3f L, yuk %.2f, calisiyor %d, yakin %d, varil %.2f %.2f hiz %.2f"), Gen.Rpm, Gen.Fuel, Gen.Load, Gen.bOn ? 1 : 0, NearYard(), Red.At.X, Red.At.Y, Red.V);
}
