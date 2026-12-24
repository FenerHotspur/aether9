// A9ItvLoose.cpp
// Mars gemisinde süzülen ve cırt cırtla duran eşya: yiyecek poşeti, içecek balonu, defter, teyp (sahibin tasarımı, Tools/a9_alet10_mesh.py).
// Ağırlık yoktur: itilen eşya düz gider, döner, duvardan yavaşlayarak seker; havanın sürtünmesi küçüktür. Vantilatörün akımı eşyayı çok yavaş toplar.

#include "Itv/A9ItvOrbit.h"

#include "Camera/CameraActor.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"

namespace
{
	const FVector TapeAt(-352.0, 34.0, -17.6);      // masanın üstü, oda ekseni
}

void AA9ItvOrbit::TickLoose(float Dt)
{
	struct FItem { const TCHAR* Name; FVector At; double Yaw, Pitch, Roll, Size; bool bStuck; };
	// Oda ekseni, cm. Masa ortası (-440, 0), üstü yaklaşık -20. Yapışık olanlar cırt cırtlıdır.
	static const FItem Items[] = {
		{ TEXT("Y_Guvec"), FVector(-468, 34, -16.4), 40, 90, 0, 8, true }, { TEXT("Y_Seftali"), FVector(-404, -30, -16.4), 200, 90, 0, 8, true },
		{ TEXT("Y_Yumurta"), FVector(-452, -6, 14), 20, 12, 30, 8, false }, { TEXT("Y_Portakal"), FVector(-420, 22, 24), 60, 24, 10, 8, false },
		{ TEXT("Y_KahveB"), FVector(-484, -28, 20), 130, -18, 14, 8, false }, { TEXT("Y_Tavuk"), FVector(-430, -34, 34), 80, 40, 60, 7, false },
		{ TEXT("Y_KupA"), FVector(-392, 12, 16), 10, 60, 20, 7, false }, { TEXT("Y_Termos"), FVector(-508, 26, 30), 150, 30, 18, 12, false },
		{ TEXT("K_Kronometre"), FVector(-384, -46, 28), 210, 5, 24, 4, false },
		{ TEXT("K_Teyp"), TapeAt, 205, -90, 0, 9, true } };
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
	TapeLeft = FMath::Max(0.f, TapeLeft - Dt);
	if (TapeSound && TapeLeft > 0.f) { TapeSound->SetVolumeMultiplier(InQuarters() ? 0.f : static_cast<float>(FMath::GetMappedRangeValueClamped(FVector2D(90.0, 620.0), FVector2D(0.85, 0.16), FVector::Dist(HeadP, TapeAt)))); }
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

bool AA9ItvOrbit::NearTape() const
{
	if (InQuarters()) { return false; }
	const FVector To = TapeAt - HeadP;
	return To.Size() < 115.0 && FVector::DotProduct(To.GetSafeNormal(), FRotator(Pitch, Yaw, 0.f).Vector()) > 0.86;
}

void AA9ItvOrbit::PlayTape()
{
	if (TapeLeft > 0.f)
	{
		if (TapeSound) { TapeSound->FadeOut(0.08f, 0.f); }
		TapeLeft = 0.f;
		NoteLeft = 0.f;
		Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.4f);
		return;
	}
	// Sesler Tools/a9_teyp_uret.py; sözler aynıdır.
	static const TCHAR* const Words[5] = {
		TEXT("Assembly crew, tape one. We closed the last ring today. Nobody cheered. We just looked at it for a while."),
		TEXT("A note for whoever flies her. The left galley window creaks at sunrise. It is only the frame, warming up. It scared us too."),
		TEXT("My daughter asked me what Mars smells like. I said rust. I hope somebody on this ship finds out, and tells her."),
		TEXT("We wrote our names behind panel four. Please don't look for them. Just know that they are there."),
		TEXT("Last tape. The air is yours now. Keep the plants alive. And be kind to each other after dinner. That is when it gets hard.") };
	const int32 N = TapeNext % 5;
	++TapeNext;
	const FString Path = FString::Printf(TEXT("/Game/Aether9/Itv/Audio/SW_A9_TB_%d.SW_A9_TB_%d"), N + 1, N + 1);
	USoundBase* S = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	TapeLeft = S ? S->GetDuration() : 8.f;
	// Küçük odada tek kaynak: iki boyutlu çalınır; uzaklaşınca TickLoose kısar.
	TapeSound = S ? UGameplayStatics::SpawnSound2D(this, S, 0.85f) : nullptr;
	Say(FString::Printf(TEXT("Tape %d of 5"), N + 1), Words[N], TapeLeft);
}
