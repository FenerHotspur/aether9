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
	const FVector TapeAt(-424.0, 8.0, -17.6);      // masanın üstü, oda ekseni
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
		if (k == Bite)
		{
			// Poşet ağza gelir, üç lokma, boş poşet çöpe gider. Bir sonraki ziyarette dolap yenisini verir.
			BiteT += Dt;
			const FQuat Look = FRotator(Pitch, Yaw, 0.f).Quaternion();
			double Up1 = 0.0;
			for (const double At : { 1.5, 3.0, 4.5 }) { Up1 = FMath::Max(Up1, FMath::SmoothStep(At - 0.45, At - 0.05, static_cast<double>(BiteT)) * (1.0 - FMath::SmoothStep(At + 0.55, At + 0.95, static_cast<double>(BiteT)))); }
			const FVector Hold = HeadP + Look.RotateVector(FVector(FMath::Lerp(34.0, 21.0, Up1), 5.0, FMath::Lerp(-17.0, -10.5, Up1)));
			const double In = FMath::SmoothStep(0.0, 0.8, static_cast<double>(BiteT)), Away = FMath::SmoothStep(5.6, 6.2, static_cast<double>(BiteT));
			L.P = FMath::Lerp(BiteFrom, Hold, In) + Look.RotateVector(FVector(0.0, 0.0, -34.0)) * Away;
			L.Q = FQuat::Slerp(L.Q, Look * FRotator(-24.0 * Up1, 0.0, 0.0).Quaternion(), FMath::Min(1.0, Dt * 7.0));
			if (BiteT > 6.2f) { L.Size = 0.0; LooseMesh[k]->SetVisibility(false); Bite = -1; }
			LooseMesh[k]->SetRelativeLocationAndRotation(L.P + Room, L.Q);
			continue;
		}
		if (L.Size <= 0.0) { continue; }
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

int32 AA9ItvOrbit::NearFood() const
{
	// 0-7 yiyecek ve içecek; 8 kronometre, 9 teyp.
	if (InQuarters() || Bite >= 0) { return -1; }
	int32 Best = -1;
	double Top = 0.93;
	const FVector Look = FRotator(Pitch, Yaw, 0.f).Vector();
	for (int32 k = 0; k < FMath::Min(8, Loose.Num()); ++k)
	{
		const FVector To = Loose[k].P - HeadP;
		if (Loose[k].Size <= 0.0 || To.Size() > 92.0) { continue; }
		const double D = FVector::DotProduct(To.GetSafeNormal(), Look);
		if (D > Top) { Top = D; Best = k; }
	}
	return Best;
}

void AA9ItvOrbit::EatFood(int32 K)
{
	if (!Loose.IsValidIndex(K) || K > 7 || Bite >= 0 || Loose[K].Size <= 0.0) { return; }
	static const TCHAR* const Taste[8] = { TEXT("Beef stew, warm. The best thing on board."), TEXT("Peaches. The last one always gets away."), TEXT("Scrambled eggs. They hold on to the spoon."), TEXT("Orange drink. Sweet, and a little like metal."),
		TEXT("Coffee, black. It hardly smells of anything up here."), TEXT("Chicken and rice. It needs the hot sauce."), TEXT("Water. Last week it was somebody's breath."), TEXT("Tea. Somebody made it far too strong.") };
	Bite = K;
	BiteT = 0.f;
	BiteFrom = Loose[K].P;
	Sound(TEXT("/Game/Aether9/Itv/Audio/SW_A9_TB_Lokma"), 0.7f);
	Say(FString(), Taste[K], 6.2f);
}

bool AA9ItvOrbit::NearTape() const
{
	if (InQuarters()) { return false; }
	const FVector To = TapeAt - HeadP;
	return To.Size() < 150.0 && FVector::DotProduct(To.GetSafeNormal(), FRotator(Pitch, Yaw, 0.f).Vector()) > 0.86;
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
