// A9ExpeditionCrane.cpp : üssün 150 tonluk kafes bomlu vinci. Oyuncu operatör kabinine çıkar: kuleyi döndürür, bomu kaldırır, halatı sarar, yükü şantiyeye indirir.
// Kanca gerçek bir sarkaçtır (yatay ivme = g/L x sapma); ani kol hareketi yükü sallar. Kaldırma sınırı yarıçapa bağlıdır, sınır aşılınca yük momentini büyüten hareketler kilitlenir (1960'ların vinçlerindeki sınır anahtarı).
// Modeller: Tools/a9_dv_vinc.py, a9_dv_vinckabin.py. Eksen: tünel, metre, sağ elli (Out ile Unreal'e geçer). Sayılar ve sadeleştirmeler: Documentation/REALISM_REGISTER.md "Mobile crane".

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Crane, Log, All);

namespace
{
	const FVector CarrierAt(90.0, 160.0, 0.0);                               // birinci dingil; burnu +Y (yaw 90)
	constexpr double CarrierYaw = 90.0;
	const FVector TurnAt(90.0, 152.05, 2.05);                                // kulenin dönme merkezi
	constexpr double HingeOut = 1.90, HingeUp = 0.73, BoomLen = 21.1, SheaveOut = 0.45, HookDrop = 1.90, BlockKg = 450.0;
	constexpr double SlewMax = 5.4, SlewAcc = 1.6, LuffMax = 1.1, LuffAcc = 0.5, HoistMax = 0.6, HoistAcc = 0.35;
	const FVector SiteAt(76.0, 150.0, 0.0);
	struct FLoadSpec { const TCHAR* Mesh; double Kg, Deep, HX, HY; FVector At; double Yaw; };
	const FLoadSpec Loads[] = {                                               // Deep: takılan halkadan yükün altına, m
		{ TEXT("Yuk1"), 4200.0, 2.72, 3.0, 0.65, FVector(82.5, 169.0, 0.0), 0.0 },
		{ TEXT("Yuk2"), 6800.0, 3.72, 1.35, 1.05, FVector(90.0, 169.5, 0.0), 8.0 },
		{ TEXT("Yuk3"), 11500.0, 3.43, 2.25, 0.85, FVector(98.0, 167.0, 0.0), -6.0 } };
	const double Bays[] = { -3.6, 0.4, 4.4 };
	FVector ToUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z); }
	FVector Way(double Deg) { return FVector(FMath::Cos(FMath::DegreesToRadians(Deg)), FMath::Sin(FMath::DegreesToRadians(Deg)), 0.0); }
	/** Ayaklar açıkken taşınabilen yük, ton (kabindeki tabloyla aynı formül). */
	double Rated(double R) { return FMath::Min(150.0, 150.0 * 3.0 / FMath::Pow(FMath::Max(R - 1.45, 0.5), 1.18)); }
}

void AA9ExpeditionController::BuildCrane(USceneComponent* Parent)
{
	if (Crane.Carrier || !Parent) { return; }
	auto Path = [](const TCHAR* N) { return FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_")) + N; };
	auto Turn = [](double Yaw) { return FRotator(0.0, -Yaw, 0.0); };
	Crane.Carrier = AddMesh(Path(TEXT("VincAlt")), Parent, FTransform(Turn(CarrierYaw), ToUe(CarrierAt) * 100.0));
	Crane.House = AddMesh(Path(TEXT("VincUst")), Parent, FTransform(Turn(CraneSlew), ToUe(TurnAt) * 100.0));
	Crane.Boom = AddMesh(Path(TEXT("VincBom")), Parent);
	Crane.Hook = AddMesh(Path(TEXT("VincKanca")), Parent);
	Crane.Frame = AddMesh(Path(TEXT("Santiye")), Parent, FTransform(Turn(0.0), ToUe(SiteAt) * 100.0));
	for (TObjectPtr<UStaticMeshComponent>& R : Crane.Rope) { R = AddMesh(Path(TEXT("Halat")), Parent, FTransform::Identity, false); }
	for (int32 i = 0; i < 3; ++i)
	{
		Crane.Load[i] = AddMesh(Path(Loads[i].Mesh), Parent);
		CraneLoadAt[i] = Loads[i].At + FVector(0.0, 0.0, Loads[i].Deep); CraneLoadYaw[i] = Loads[i].Yaw;
	}
	PoseCrane();
}

void AA9ExpeditionController::ClearCrane()
{
	LeaveCrane();
	auto Drop = [](TObjectPtr<UStaticMeshComponent>& C) { if (C) { C->DestroyComponent(); C = nullptr; } };
	for (TObjectPtr<UStaticMeshComponent>& R : Crane.Rope) { Drop(R); }
	for (TObjectPtr<UStaticMeshComponent>& L : Crane.Load) { Drop(L); }
	Drop(Crane.Hook); Drop(Crane.Boom); Drop(Crane.House); Drop(Crane.Carrier); Drop(Crane.Frame);
}

FVector AA9ExpeditionController::CraneTip() const
{
	const double F = FMath::DegreesToRadians(CraneLuff);
	return TurnAt + Way(CraneSlew) * (HingeOut + BoomLen * FMath::Cos(F) + SheaveOut * FMath::Sin(F)) + FVector(0.0, 0.0, HingeUp + BoomLen * FMath::Sin(F) - SheaveOut * FMath::Cos(F));
}

bool AA9ExpeditionController::HitsCrane(const FVector& L, double Grow) const
{
	if (!Crane.Carrier) { return false; }
	auto In = [&](const FVector& At, double Yaw, double X0, double X1, double Y) { const FVector D = FRotator(0.0, Yaw, 0.0).UnrotateVector(L - At); return D.X > X0 - Grow && D.X < X1 + Grow && FMath::Abs(D.Y) < Y + Grow; };
	if (In(CarrierAt, CarrierYaw, -13.4, 2.5, 1.5)) { return true; }
	for (const double X : { -3.12, -12.32 }) { for (const double Y : { -2.75, 2.75 }) { const FVector P = CarrierAt + FRotator(0.0, CarrierYaw, 0.0).RotateVector(FVector(X, Y, 0.0)); if (FMath::Abs(L.X - P.X) < 0.6 + Grow && FMath::Abs(L.Y - P.Y) < 0.6 + Grow) { return true; } } }
	for (const double X : { -3.6, 3.6 }) { for (const double Y : { -6.0, 0.0, 6.0 }) { if (FMath::Abs(L.X - SiteAt.X - X) < 0.25 + Grow && FMath::Abs(L.Y - SiteAt.Y - Y) < 0.25 + Grow) { return true; } } }
	for (int32 i = 0; i < 3; ++i) { if (CraneLoadAt[i].Z - Loads[i].Deep < 2.0 && In(CraneLoadAt[i], CraneLoadYaw[i], -Loads[i].HX, Loads[i].HX, Loads[i].HY)) { return true; } }
	return false;
}

/** Merdivenin dibi: taşıyıcının iki yanında, kulenin hizasında. */
bool AA9ExpeditionController::AtCrane(const FVector& L) const
{
	return Crane.Carrier && !bCrane && FMath::Abs(L.X - TurnAt.X) > 1.5 && FMath::Abs(L.X - TurnAt.X) < 3.6 && FMath::Abs(L.Y - TurnAt.Y) < 2.6;
}

void AA9ExpeditionController::EnterCrane()
{
	if (bCrane || !Crane.House) { return; }
	bCrane = true;
	WalkYaw = 0.f; WalkPitch = 8.f; WalkSpeed = FVector::ZeroVector;
	Crane.House->SetVisibility(false, false);
	const FString Root9 = TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_");
	Crane.Cab = AddMesh(Root9 + TEXT("VincKabin"), Crane.House, FTransform::Identity, false);
	for (int32 i = 0; i < 3; ++i) { Crane.Lever[i] = AddMesh(Root9 + TEXT("VincKol"), Crane.House, FTransform(ToUe(FVector(2.12 + 0.17 * i, 0.55, 0.74)) * 100.0), false); }
	// Göstergeler: bom açısı, yük, yarıçap, sınırın yüzdesi (yerleri a9_dv_vinckabin.py yazdırır).
	const double Dy[] = { 1.2816, 1.0272, 0.7728, 0.5184 };
	for (int32 i = 0; i < 4; ++i) { Crane.Needle[i] = AddMesh(Root9 + TEXT("Ibre"), Crane.House, FTransform(FRotator(-23.0, 0.0, 0.0), ToUe(FVector(2.910, Dy[i], 0.9292)) * 100.0, FVector(1.5)), false); CraneDial[i] = -135.f; }
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.40f, 0.8f);
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Mars"), 0.55f, 0.62f);
	if (!MotorLoop) { MotorLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Motor")); }
	UE_LOG(LogA9Crane, Display, TEXT("[A9] VINC bindi"));
}

void AA9ExpeditionController::LeaveCrane()
{
	if (!bCrane) { return; }
	bCrane = false;
	for (TObjectPtr<UStaticMeshComponent>* C : { &Crane.Cab, &Crane.Lever[0], &Crane.Lever[1], &Crane.Lever[2], &Crane.Needle[0], &Crane.Needle[1], &Crane.Needle[2], &Crane.Needle[3] }) { if (*C) { (*C)->DestroyComponent(); *C = nullptr; } }
	if (Crane.House) { Crane.House->SetVisibility(true, false); }
	if (MotorLoop) { MotorLoop->SetVolumeMultiplier(0.001f); }
	CraneInput = FVector::ZeroVector;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.40f, 0.8f);
	UE_LOG(LogA9Crane, Display, TEXT("[A9] VINC indi"));
}

/** Kancayı en yakın yükün halkasına takar ya da yere oturmuş yükü bırakır. */
void AA9ExpeditionController::RigCrane()
{
	const FVector Bowl = CraneHook - FVector(0.0, 0.0, CraneRope + HookDrop);
	if (CraneHeld >= 0)
	{
		if (CraneLoadAt[CraneHeld].Z - Loads[CraneHeld].Deep > CraneFloor(CraneLoadAt[CraneHeld]) + 0.04) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.25f, 1.3f); return; }
		const FVector D = CraneLoadAt[CraneHeld] - SiteAt;
		bool bHome = false;
		for (const double Y : Bays) { bHome |= FMath::Abs(D.X) < 0.7 && FMath::Abs(D.Y - Y) < 0.6; }
		if (bHome) { CraneDone |= 1 << CraneHeld; }
		UE_LOG(LogA9Crane, Display, TEXT("[A9] VINC yük %d bırakıldı: %.2f %.2f, yerinde %d, biten %d"), CraneHeld, D.X, D.Y, bHome ? 1 : 0, CraneDone);
		CraneHeld = -1;
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.5f, bHome ? 1.0f : 0.8f);
		return;
	}
	for (int32 i = 0; i < 3; ++i)
	{
		if (FVector::Dist2D(CraneLoadAt[i], Bowl) < 0.9 && FMath::Abs(CraneLoadAt[i].Z - Bowl.Z) < 0.7)
		{
			CraneHeld = i; CraneTwist = CraneLoadYaw[i] - CraneSlew;
			PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.6f, 1.1f);
			UE_LOG(LogA9Crane, Display, TEXT("[A9] VINC yük %d takıldı, %.0f kg"), i, Loads[i].Kg);
			return;
		}
	}
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.2f, 1.4f);
}

double AA9ExpeditionController::CraneFloor(const FVector& L) const { return FMath::Abs(L.X - SiteAt.X) < 4.5 && FMath::Abs(L.Y - SiteAt.Y) < 7.0 ? 0.12 : 0.0; }

/** Input: X dönüş (sola artı), Y bom (kaldır artı), Z halat (yukarı artı); -1..1. */
void AA9ExpeditionController::TickCrane(float Dt)
{
	if (!Crane.Carrier) { return; }
	const double Kg = BlockKg + (CraneHeld >= 0 ? Loads[CraneHeld].Kg : 0.0);
	FVector Tip = CraneTip();
	const double Reach = FVector::Dist2D(Tip, TurnAt), Share = CraneLifted * 0.001 / Rated(Reach);
	FVector Ask = bCrane ? CraneInput : FVector::ZeroVector;
	if (Share > 1.0) { Ask.Y = FMath::Max(Ask.Y, 0.0); Ask.Z = FMath::Min(Ask.Z, 0.0); }      // sınır anahtarı: bom yatırılamaz, yük kaldırılamaz
	CraneRate.X = FMath::FInterpConstantTo(CraneRate.X, Ask.X * SlewMax, Dt, SlewAcc);
	CraneRate.Y = FMath::FInterpConstantTo(CraneRate.Y, Ask.Y * LuffMax, Dt, LuffAcc);
	CraneRate.Z = FMath::FInterpConstantTo(CraneRate.Z, Ask.Z * HoistMax, Dt, HoistAcc);
	CraneSlew = FRotator::NormalizeAxis(CraneSlew + CraneRate.X * Dt);
	const double Luff = FMath::Clamp(CraneLuff + CraneRate.Y * Dt, 28.0, 80.0);
	if (Luff == CraneLuff) { CraneRate.Y = 0.0; }
	CraneLuff = Luff;
	Tip = CraneTip();
	CraneRope = FMath::Clamp(CraneRope - CraneRate.Z * Dt, 1.6, 40.0);
	// Sarkaç: küçük parçalarla; kancanın yatay yeri dünyadadır, uç kayınca geride kalır.
	const double Length = CraneRope + HookDrop + (CraneHeld >= 0 ? 0.6 * Loads[CraneHeld].Deep : 0.0);
	for (double Left = FMath::Min(static_cast<double>(Dt), 0.1); Left > 0.0; Left -= 0.01)
	{
		const double H = FMath::Min(Left, 0.01);
		CraneHookV += (FVector(Tip.X - CraneHook.X, Tip.Y - CraneHook.Y, 0.0) * (9.81 / Length) - CraneHookV * 0.05) * H;
		CraneHook += CraneHookV * H;
	}
	// Halat gergin mi: kanca ya da yük yere değince yük yere biner, halat boşalır ama daha fazla salınmaz.
	CraneHook.Z = Tip.Z;
	CraneLifted = Kg;
	if (CraneHeld >= 0)
	{
		const FLoadSpec& L = Loads[CraneHeld];
		const double Floor = CraneFloor(CraneHook), Bottom = CraneHook.Z - CraneRope - HookDrop - L.Deep;
		if (Bottom < Floor)
		{
			if (Bottom < Floor - 0.12) { CraneRope = CraneHook.Z - HookDrop - L.Deep - Floor + 0.12; CraneRate.Z = FMath::Max(CraneRate.Z, 0.0); }
			CraneLifted = FMath::Lerp(Kg, BlockKg, FMath::Clamp((Floor - Bottom) / 0.10, 0.0, 1.0));
			CraneHookV *= FMath::Exp(-6.0 * Dt);                                              // sürtünme
			if (!bCraneDown) { bCraneDown = true; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), FMath::Clamp(static_cast<float>(FMath::Abs(CraneRate.Z)) * 1.4f, 0.15f, 0.9f), 0.55f); }
		}
		else { bCraneDown = false; }
		CraneLoadAt[CraneHeld] = FVector(CraneHook.X, CraneHook.Y, FMath::Max(CraneHook.Z - CraneRope - HookDrop, Floor + L.Deep));
		CraneLoadYaw[CraneHeld] = CraneSlew + CraneTwist;
	}
	else if (CraneHook.Z - CraneRope - HookDrop - 0.2 < 0.0) { CraneRope = CraneHook.Z - HookDrop - 0.2; CraneRate.Z = FMath::Max(CraneRate.Z, 0.0); }
	PoseCrane();

	if (!bCrane) { return; }
	const double Work = FMath::Clamp(FMath::Abs(CraneRate.X) / SlewMax + FMath::Abs(CraneRate.Y) / LuffMax + FMath::Abs(CraneRate.Z) / HoistMax, 0.0, 1.0);
	DriveRpm = FMath::FInterpTo(static_cast<float>(DriveRpm), static_cast<float>(700.0 + 1100.0 * Work + 300.0 * Share), Dt, 3.f);
	if (MotorLoop) { MotorLoop->SetPitchMultiplier(FMath::Clamp(static_cast<float>(DriveRpm) / 1300.f, 0.4f, 2.f)); MotorLoop->SetVolumeMultiplier(0.30f + 0.20f * static_cast<float>(Work)); }
	const float Show[] = { static_cast<float>(CraneLuff / 90.0), static_cast<float>(CraneLifted / 30000.0), static_cast<float>(Reach / 24.0), static_cast<float>(Share / 1.2) };
	for (int32 i = 0; i < 4; ++i)
	{
		CraneDial[i] = FMath::FInterpTo(CraneDial[i], -135.f + 270.f * FMath::Clamp(Show[i], 0.f, 1.f), Dt, 5.f);
		if (Crane.Needle[i]) { Crane.Needle[i]->SetRelativeRotation(FQuat(FRotator(-23.0, 0.0, 0.0)) * FQuat(FRotator(0.0, 0.0, CraneDial[i]))); }
	}
	const double Lean[] = { -Ask.X, Ask.Y, -Ask.Z };
	for (int32 i = 0; i < 3; ++i) { CraneLever[i] = FMath::FInterpTo(CraneLever[i], static_cast<float>(Lean[i]) * 14.f, Dt, 9.f); if (Crane.Lever[i]) { Crane.Lever[i]->SetRelativeRotation(i ? FRotator(-CraneLever[i], 0.0, 0.0) : FRotator(0.0, 0.0, CraneLever[i])); } }
	if (Crane.House)
	{
		const FTransform T = Crane.House->GetComponentTransform();
		Camera->SetWorldLocationAndRotation(T.TransformPosition(ToUe(FVector(1.75, 0.90, 1.42)) * 100.0), T.TransformRotation(FRotator(WalkPitch + 0.10f * static_cast<float>(Work) * FMath::PerlinNoise1D(Clock * 9.f), WalkYaw, 0.f).Quaternion()));
		Camera->SetFieldOfView(80.f);
	}
}

void AA9ExpeditionController::PoseCrane()
{
	const FVector Tip = CraneTip(), Hinge = TurnAt + Way(CraneSlew) * HingeOut + FVector(0.0, 0.0, HingeUp);
	if (Crane.House) { Crane.House->SetRelativeRotation(FRotator(0.0, -CraneSlew, 0.0)); }
	if (Crane.Boom) { Crane.Boom->SetRelativeLocationAndRotation(ToUe(Hinge) * 100.0, FRotator(CraneLuff, -CraneSlew, 0.0)); }
	const FVector Block(CraneHook.X, CraneHook.Y, Tip.Z - CraneRope);
	if (Crane.Hook) { Crane.Hook->SetRelativeLocationAndRotation(ToUe(Block) * 100.0, FRotator(0.0, -CraneSlew, 0.0)); }
	const FVector A = Way(CraneSlew), S = Way(CraneSlew + 90.0), Mast = TurnAt - A * 3.2 + FVector(0.0, 0.0, 4.55), Head = Tip + FVector(0.0, 0.0, 0.8);
	auto Rope = [&](int32 i, const FVector& P, const FVector& Q)
	{
		if (!Crane.Rope[i]) { return; }
		const FVector D = ToUe(Q - P);
		Crane.Rope[i]->SetRelativeTransform(FTransform(D.Rotation(), ToUe(P) * 100.0, FVector(D.Size(), 1.0, 1.0)));
	};
	Rope(0, Mast + S * 0.5, Head + S * 0.4); Rope(1, Mast - S * 0.5, Head - S * 0.4);         // bomu tutan halatlar
	Rope(2, TurnAt - A * 0.75 + FVector(0.0, 0.0, 2.1), Head);                                // tamburdan uca
	for (int32 i = 0; i < 4; ++i) { const FVector O = S * ((i & 1) ? 0.18 : -0.18) + A * ((i & 2) ? 0.16 : -0.16); Rope(3 + i, Tip + O, Block + O + FVector(0.0, 0.0, -0.2)); }
	for (int32 i = 0; i < 3; ++i) { if (Crane.Load[i]) { Crane.Load[i]->SetRelativeLocationAndRotation(ToUe(CraneLoadAt[i]) * 100.0, FRotator(0.0, -CraneLoadYaw[i], 0.0)); } }
}

FString AA9ExpeditionController::CraneText() const
{
	const double R = FVector::Dist2D(CraneTip(), TurnAt);
	return FString::Printf(TEXT("VINC %d dönüş %.1f bom %.1f halat %.2f yarıçap %.1f m, yük %.0f kg, sınır %%%.0f, salınım %.2f m, takılı %d, biten %d"), bCrane ? 1 : 0, CraneSlew, CraneLuff, CraneRope, R, CraneLifted, CraneLifted * 0.1 / Rated(R), FVector::Dist2D(CraneHook, CraneTip()), CraneHeld, CraneDone);
}
