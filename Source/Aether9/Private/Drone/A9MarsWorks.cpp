// A9MarsWorks.cpp
// Mars'taki cevher tesisi ve robotları. Duruşları A9MarsSite kaydından gelir: kayıt ne yapıyorsa makine onu yapar, kendiliğinden oynamaz.
// Kaydedilmiş saha yoksa (COMMS-06 kurulmamış) makineler park hâlinde durur.

#include "Drone/A9MarsGround.h"

#include "Autonomy/A9MarsSite.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Living/A9LunarMemory.h"
#include "Mars/A9Grains.h"
#include "Materials/MaterialInstanceDynamic.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Works, Log, All);

namespace
{
	constexpr double Boom = 190.0, Stick = 150.0;      // Tools/a9_is_mesh.py
	const FVector Turn0(138.0, 0.0, 116.0), Hip(0.0, 0.0, 22.0);
	constexpr float Cycle = 11.f;
	/** Kazı çevrimi: saniye, döner tabla, bom, dirsek, kova (derece, yere göre). */
	struct FKey5 { float T, Yaw, B, S, K; };
	const FKey5 Dig[] = { { 0.f, 0, 28, -36, 35 }, { 2.4f, 0, 6, -48, 18 }, { 4.6f, 0, 10, -82, -58 }, { 6.2f, 0, 40, -72, -72 }, { 7.8f, 78, 40, -58, -66 }, { 9.f, 78, 38, -44, 62 }, { Cycle, 0, 28, -36, 35 } };
	double Ease(double X) { X = FMath::Clamp(X, 0.0, 1.0); return X * X * (3.0 - 2.0 * X); }
}

void AA9MarsGround::BuildWorks()
{
	// Tesis düz yere konur: çevrede adayların en az eğimlisi.
	double Best = 1.0e9, X0 = -4000.0, Y0 = -9500.0;
	for (int32 k = 0; k < 40; ++k)
	{
		const double A = k * 0.61, R = 8200.0 + (k % 5) * 900.0, X = FMath::Cos(A) * R, Y = FMath::Sin(A) * R;
		if (FVector2D(X + 12800.0, Y - 7400.0).Size() < 4200.0 || FVector2D(X + 6800.0, Y + 4400.0).Size() < 3000.0 || FVector2D(X - 4600.0, Y + 2500.0).Size() < 3600.0) { continue; }
		double Lo = 1.0e9, Hi = -1.0e9;
		for (int32 q = 0; q < 17; ++q) { const double B = q * UE_DOUBLE_TWO_PI / 8.0, D = q == 16 ? 0.0 : (q < 8 ? 900.0 : 1700.0), Z = OnGround(X + FMath::Cos(B) * D, Y + FMath::Sin(B) * D).Z; Lo = FMath::Min(Lo, Z); Hi = FMath::Max(Hi, Z); }
		if (Hi - Lo < Best) { Best = Hi - Lo; X0 = X; Y0 = Y; }
	}
	WorksYaw = FMath::RadiansToDegrees(FMath::Atan2(-Y0, -X0)) + 90.0;
	const FTransform W(FRotator(0.0, WorksYaw, 0.0), FVector(X0, Y0, 0.0));
	auto Site = [&](double X, double Y) { const FVector P = W.TransformPosition(FVector(X, Y, 0.0)); return OnGround(P.X, P.Y); };
	auto Set = [&](const TCHAR* Name, bool bSolid) { UStaticMeshComponent* C = Put(Name, bSolid); if (C) { C->SetCastShadow(true); Works.Add(C); } return C; };
	PlantC = Set(TEXT("SM_IS_Tesis"), true);
	if (!PlantC) { return; }
	double Top = -1.0e12;
	for (const FVector2D& Q : { FVector2D(-890, 0), FVector2D(0, 0), FVector2D(300, 0), FVector2D(-80, -420), FVector2D(-80, -760), FVector2D(690, 0) }) { Top = FMath::Max(Top, Site(Q.X, Q.Y).Z); }
	PlantC->SetWorldLocationAndRotation(FVector(Site(0, 0).X, Site(0, 0).Y, Top - 6.0), FRotator(0.0, WorksYaw, 0.0));
	DigAt = Site(-2300.0, 500.0);
	HopAt = Site(-1240.0, 60.0);
	DigYaw = WorksYaw + 180.0;
	DigC = Set(TEXT("SM_IS_Kepce"), true);
	Arm[0] = Set(TEXT("SM_IS_KepceKol1"), false); Arm[1] = Set(TEXT("SM_IS_KepceKol2"), false); Arm[2] = Set(TEXT("SM_IS_Kova"), false);
	MastC = Set(TEXT("SM_IS_Matkap"), false);
	BermC = Set(TEXT("SM_IS_Siper"), false);
	HaulC = Set(TEXT("SM_MU_Gezici"), true);
	HeapC = Put(TEXT("/Game/Aether9/Moonbase/Meshes/SM_MB_Yigin.SM_MB_Yigin"), false);
	UMaterialInterface* Soil = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Mars/Materials/M_MR_Toprak.M_MR_Toprak"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (HeapC && Soil) { HeapC->SetMaterial(0, Soil); Works.Add(HeapC); }
	if (DigC)
	{
		const FQuat Q = Lay(DigAt, DigYaw, 170.0);
		DigC->SetWorldLocationAndRotation(DigAt, Q);
		if (MastC) { MastC->SetWorldLocationAndRotation(DigC->GetComponentTransform().TransformPosition(FVector(100, -62, 146)), Q * FQuat(FRotator(28.0, 0.0, 0.0))); }
		const FVector Pit = DigC->GetComponentTransform().TransformPosition(FVector(430, 0, 0)), Side = DigC->GetComponentTransform().TransformPosition(FVector(138.0 + 330.0 * FMath::Cos(1.36), 330.0 * FMath::Sin(1.36), 0));
		if (BermC) { BermC->SetWorldLocationAndRotation(OnGround(Pit.X, Pit.Y) + FVector(0, 0, 2), FRotator(0.0, DigYaw, 0.0)); }
		HeapAt = OnGround(Side.X, Side.Y);
	}
	if (Soil) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Soil, this); Mats.Add(D); Grain = UA9Grains::Make(this, Root, D, 3.72, 0.12); }
	TickWorks(0.f);
	UE_LOG(LogA9Works, Display, TEXT("[A9] MARS tesis: (%.0f %.0f) m, zemin farkı %.1f m"), X0 * 0.01, Y0 * 0.01, Best * 0.01);
}

FQuat AA9MarsGround::Lay(const FVector& At, double Yaw, double R) const
{
	// Gövde, dört köşesinin altındaki zemine yatar.
	const FVector F = FRotator(0.0, Yaw, 0.0).Vector() * R, S(-F.Y, F.X, 0.0);
	auto Z = [&](const FVector& P) { return OnGround(P.X, P.Y); };
	const FVector A = Z(At + F) - Z(At - F), B = Z(At + S * 0.7) - Z(At - S * 0.7);
	return FRotationMatrix::MakeFromXZ(A, FVector::CrossProduct(A, B)).ToQuat();
}

void AA9MarsGround::TickWorks(float Dt)
{
	if (!DigC || !Arm[0] || !Arm[1] || !Arm[2]) { return; }
	const FA9MarsSiteRecord& R = A9LunarMemory::Get().Base.Auto.Mars;
	const bool bLive = R.bActive && R.Machines.Num() == A9MarsSite::Count;
	auto Working = [&](int32 K) { return bLive && R.Machines[K].State == A9MarsSite::Working; };
	// ---- kepçe: iş varken çevrim döner; iş bitince kol çevrimin sonuna gelip durur
	const bool bDig = Working(A9MarsSite::Digger);
	if (bDig || (DigT > 0.f && Dt > 0.f)) { DigT += Dt; if (DigT >= Cycle) { DigT = bDig ? DigT - Cycle : 0.f; } }
	int32 k = 0;
	while (k < 5 && DigT > Dig[k + 1].T) { ++k; }
	const double E = Ease((DigT - Dig[k].T) / (Dig[k + 1].T - Dig[k].T));
	const double Y = FMath::Lerp<double>(Dig[k].Yaw, Dig[k + 1].Yaw, E), B = FMath::Lerp<double>(Dig[k].B, Dig[k + 1].B, E), S = FMath::Lerp<double>(Dig[k].S, Dig[k + 1].S, E), K = FMath::Lerp<double>(Dig[k].K, Dig[k + 1].K, E);
	const FTransform Body = DigC->GetComponentTransform();
	const FQuat Base = Body.GetRotation() * FQuat(FRotator(0.0, Y, 0.0));
	const FVector P0 = Body.TransformPosition(Turn0 + Hip);
	const FQuat Q0 = Base * FQuat(FRotator(B, 0.0, 0.0)), Q1 = Base * FQuat(FRotator(S, 0.0, 0.0)), Q2 = Base * FQuat(FRotator(K, 0.0, 0.0));
	const FVector P1 = P0 + Q0.RotateVector(FVector(Boom, 0, 0)), P2 = P1 + Q1.RotateVector(FVector(Stick, 0, 0));
	Arm[0]->SetWorldLocationAndRotation(P0, Q0);
	Arm[1]->SetWorldLocationAndRotation(P1, Q1);
	Arm[2]->SetWorldLocationAndRotation(P2, Q2);
	if (Grain)
	{
		// Kova dolu kalkarken döker, yığının üstünde boşalır.
		const FVector Lip = P2 + Q2.RotateVector(FVector(20, 0, -50));
		if (bDig && Dt > 0.f)
		{
			if (DigT > 4.6f && DigT < 6.6f) { GrainIn += Dt * 16.f; }
			if (DigT > 8.4f && DigT < 9.6f) { GrainIn += Dt * 70.f; }
			const int32 N = FMath::FloorToInt32(GrainIn);
			GrainIn -= N;
			if (N > 0) { Grain->Emit(Lip, FVector(0, 0, -30), 45.0, N, OnGround(Lip.X, Lip.Y).Z); }
		}
		Grain->Advance(Dt);
	}
	if (HeapC)
	{
		const double T = bLive ? FMath::Max(0.3, static_cast<double>(R.PitT)) : 0.3, Size = FMath::Pow(T / 1.5 / 0.9, 1.0 / 3.0) * 0.8;
		HeapC->SetWorldLocationAndRotation(HeapAt - FVector(0, 0, 4), FQuat::Identity);
		HeapC->SetWorldScale3D(FVector(Size));
	}
	// ---- taşıyıcı: yığın ile kırıcının ağzı arasında; yolun neresinde olduğu kayıttan gelir
	if (HaulC)
	{
		double T = 0.0;
		if (Working(A9MarsSite::Hauler)) { T = 1.0 - FMath::Clamp(R.Machines[A9MarsSite::Hauler].Left / 0.75, 0.0, 1.0); }
		const double Way = T < 0.5 ? Ease(T * 2.0) : 1.0 - Ease(T * 2.0 - 1.0);
		HaulWay = Dt > 0.f ? FMath::FInterpTo(HaulWay, Way, static_cast<double>(Dt), 1.2) : Way;
		const FVector D = (HopAt - HeapAt).GetSafeNormal2D(), Left(-D.Y, D.X, 0.0);
		// Yol, kepçenin uzak yanından geçer: iki makine iç içe girmez.
		const FVector Wide = Left * (FVector::DotProduct(DigAt - HeapAt, Left) > 0.0 ? -330.0 : 330.0);
		const FVector From = HeapAt + D * 300.0 + Wide, To = HopAt + Wide;
		const FVector P = FMath::Lerp(From, To, HaulWay);
		const FVector At = OnGround(P.X, P.Y);
		HaulC->SetWorldLocationAndRotation(At, Lay(At, D.Rotation().Yaw, 130.0));
	}
}
