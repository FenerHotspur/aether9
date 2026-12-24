// A9ItvLoose.cpp
// Mars gemisinde süzülen ve cırt cırtla duran eşya: yiyecek poşeti, içecek balonu, defter, teyp (sahibin tasarımı, Tools/a9_alet10_mesh.py).
// Ağırlık yoktur: itilen eşya düz gider, döner, duvardan yavaşlayarak seker; havanın sürtünmesi küçüktür. Vantilatörün akımı eşyayı çok yavaş toplar.

#include "Itv/A9ItvOrbit.h"

#include "Camera/CameraActor.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

void AA9ItvOrbit::TickLoose(float Dt)
{
	struct FItem { const TCHAR* Name; FVector At; double Yaw, Pitch, Roll, Size; bool bStuck; };
	// Oda ekseni, cm. Masa ortası (-440, 0), üstü yaklaşık -20. Yapışık olanlar cırt cırtlıdır.
	static const FItem Items[] = {
		{ TEXT("Y_Guvec"), FVector(-468, 34, -16.4), 40, 90, 0, 8, true }, { TEXT("Y_Seftali"), FVector(-404, -30, -16.4), 200, 90, 0, 8, true },
		{ TEXT("Y_Yumurta"), FVector(-452, -6, 14), 20, 12, 30, 8, false }, { TEXT("Y_Portakal"), FVector(-420, 22, 24), 60, 24, 10, 8, false },
		{ TEXT("Y_KahveB"), FVector(-484, -28, 20), 130, -18, 14, 8, false }, { TEXT("Y_Tavuk"), FVector(-430, -34, 34), 80, 40, 60, 7, false },
		{ TEXT("Y_KupA"), FVector(-392, 12, 16), 10, 60, 20, 7, false }, { TEXT("Y_Termos"), FVector(-508, 26, 30), 150, 30, 18, 12, false },
		{ TEXT("K_Kronometre"), FVector(-384, -46, 28), 210, 5, 24, 4, false } };
	const FVector Room(-480.0, 0.0, 0.0);
	if (LooseMesh.Num() == 0)
	{
		for (const FItem& I : Items)
		{
			UStaticMeshComponent* C = Put(*FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_%s"), I.Name), Root, FTransform::Identity);
			C->SetCastShadow(false);
			C->SetLightingChannels(false, true, false);
			if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(0)) { D->SetScalarParameterValue(TEXT("Guc"), 1.f); }
			LooseMesh.Add(C);
			FLoose L;
			L.P = L.Home = I.At;
			L.Q = FRotator(I.Pitch, I.Yaw, I.Roll).Quaternion();
			L.Size = I.Size;
			L.bStuck = I.bStuck;
			L.V = I.bStuck ? FVector::ZeroVector : FMath::VRand() * 1.2;
			L.Spin = I.bStuck ? FVector::ZeroVector : FMath::VRand() * FMath::FRandRange(0.05, 0.22);
			Loose.Add(L);
		}
	}
	const FVector Hand = HeadP + FRotator(Pitch, Yaw, 0.f).RotateVector(FVector(34.0, 0.0, -10.0));
	for (int32 k = 0; k < Loose.Num(); ++k)
	{
		FLoose& L = Loose[k];
		if (!L.bStuck)
		{
			// Dokunma: gövdenin ya da elin hızı eşyaya geçer; merkezden kaçık vuruş döndürür.
			for (const FVector& Me : { HeadP + FVector(0.0, 0.0, -18.0), Hand })
			{
				const FVector D = L.P - Me;
				const double Reach = L.Size + 22.0, Far = D.Size();
				if (Far < Reach && Far > 0.1)
				{
					const FVector N = D / Far;
					const double In = FVector::DotProduct(HeadV - L.V, N);
					L.P = Me + N * Reach;
					if (In > 0.0) { L.V += N * In * 1.15 + FVector(0.0, 0.0, 0.6); L.Spin += FVector::CrossProduct(N, HeadV - L.V) * 0.012; }
				}
			}
			L.V += (L.Home - L.P) * 0.0035 * Dt - L.V * 0.05 * Dt;      // zayıf hava akımı ve sürtünme
			L.V = L.V.GetClampedToMaxSize(90.0);
			L.Spin = (L.Spin - L.Spin * 0.03 * Dt).GetClampedToMaxSize(3.0);
			const FVector Lo(-680.0, -165.0, -14.0 + L.Size * 0.4), Hi(-200.0, 165.0, 100.0);
			L.P += L.V * Dt;
			for (int32 a = 0; a < 3; ++a)
			{
				if (L.P[a] < Lo[a]) { L.P[a] = Lo[a]; L.V[a] = FMath::Abs(L.V[a]) * 0.55; }
				if (L.P[a] > Hi[a]) { L.P[a] = Hi[a]; L.V[a] = -FMath::Abs(L.V[a]) * 0.55; }
			}
			const double W = L.Spin.Size();
			if (W > 1.0e-4) { L.Q = (FQuat(L.Spin / W, W * Dt) * L.Q).GetNormalized(); }
		}
		LooseMesh[k]->SetRelativeLocationAndRotation(L.P + Room, L.Q);
	}
}
