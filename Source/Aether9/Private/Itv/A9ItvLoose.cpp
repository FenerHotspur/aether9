// A9ItvLoose.cpp
// Mars gemisinde süzülen ve cırt cırtla duran eşya: yiyecek poşeti, içecek balonu, defter, teyp (sahibin tasarımı, Tools/a9_alet10_mesh.py).
// Ağırlık yoktur: itilen eşya düz gider, döner, duvardan yavaşlayarak seker; havanın sürtünmesi küçüktür. Vantilatörün akımı eşyayı çok yavaş toplar.

#include "Itv/A9ItvOrbit.h"
#include "Environment/A9Touch.h"

#include "Camera/CameraActor.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"
#include "UI/A9Subtitle.h"
#include "UI/A9Tablet.h"

namespace
{
	const FVector TapeAt(-424.0, 8.0, -17.6);      // masanın üstü, oda ekseni

	/** Kütle (kg), çarpma ve sallanma sesi. Kütleler dolu ağırlığa göre yuvarlanmış tahmindir. Sıra: Items. */
	struct FKind { double Kg; const TCHAR* Hit; const TCHAR* Shake; };
	const FKind Kinds[] = {
		{ 0.25, TEXT("Folyo"), nullptr }, { 0.25, TEXT("Folyo"), nullptr }, { 0.15, TEXT("Folyo"), nullptr }, { 0.30, TEXT("Folyo"), TEXT("Su") }, { 0.25, TEXT("Folyo"), TEXT("Su") },
		{ 0.22, TEXT("Folyo"), nullptr }, { 0.35, TEXT("Folyo"), TEXT("Su") }, { 0.60, TEXT("Sac"), TEXT("Su") }, { 0.15, TEXT("Sac"), nullptr }, { 1.20, TEXT("Plastik"), TEXT("Makara") },
		{ 0.30, TEXT("Kagit"), nullptr }, { 0.05, TEXT("Kagit"), nullptr }, { 0.20, TEXT("Sac"), nullptr } };
	constexpr double Body = 80.0;
}

void AA9ItvOrbit::KnockLoose(int32 K, double Speed)
{
	if (Speed < 7.0) { return; }
	++LooseHits;
	const FString Name = FString::Printf(TEXT("SW_DK_%s_%d"), Kinds[Loose[K].Kind].Hit, FMath::RandRange(1, 3));
	const double Near = FMath::GetMappedRangeValueClamped(FVector2D(60.0, 520.0), FVector2D(1.0, 0.12), FVector::Dist(HeadP, Loose[K].P));
	Sound(*(TEXT("/Game/Aether9/Moonbase/Audio/") + Name), static_cast<float>(FMath::Clamp(FMath::Pow(Speed / 150.0, 0.7), 0.05, 0.8) * Near), FMath::FRandRange(0.96f, 1.05f));
}

int32 AA9ItvOrbit::AimLoose() const
{
	if (Zone(HeadP) != 0 || Bite >= 0) { return -1; }
	int32 Best = -1;
	double Top = 0.90;
	const FVector Look = FRotator(Pitch, Yaw, 0.f).Vector();
	for (int32 k = 0; k < Loose.Num(); ++k)
	{
		const FVector To = Loose[k].P - HeadP;
		if (k == 9 || Loose[k].Holder >= 0 || Loose[k].Size <= 0.0 || To.Size() > 100.0) { continue; }           // teyp masaya vidalıdır
		const double D = FVector::DotProduct(To.GetSafeNormal(), Look);
		if (D > Top) { Top = D; Best = k; }
	}
	return Best;
}

void AA9ItvOrbit::GrabLoose()
{
	if (LooseHeld >= 0) { DropLoose(); return; }
	LooseHeld = AimLoose();
	if (LooseHeld < 0) { return; }
	FLoose& L = Loose[LooseHeld];
	if (L.bStuck) { L.bStuck = false; L.Home = L.P + FVector(0.0, 0.0, 26.0); Sound(TEXT("/Game/Aether9/Moonbase/Audio/SW_DK_Cirt_1"), 0.4f, FMath::FRandRange(0.95f, 1.05f)); }
	LooseFar = FMath::Clamp(FVector::Dist(L.P, HeadP), 26.0 + L.Size, 60.0);
	LooseTurn = FRotator(Pitch, Yaw, 0.f).Quaternion().Inverse() * L.Q;
	LooseHand = L.P;
	LooseLastV = L.V;
}

void AA9ItvOrbit::DropLoose()
{
	if (!Loose.IsValidIndex(LooseHeld)) { LooseHeld = -1; return; }
	FLoose& L = Loose[LooseHeld];
	L.V = L.V.GetClampedToMaxSize(320.0);
	// Momentum korunur: atılan eşya atanı geri iter (çok az).
	HeadV -= (L.V - HeadV) * (Kinds[L.Kind].Kg / Body);
	L.Thrown = L.V.Size() > 35.0 ? 6.f : 0.f;      // gerçekten atıldı mı, yoksa bırakıldı mı
	LooseHeld = -1;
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
		{ TEXT("K_Teyp"), TapeAt, 205, -90, 0, 9, true },
		// köprü: komutanın defteri, birinin ailesi, cebinden kaçmış bir tornavida
		{ TEXT("K_Defter"), FVector(176, -62, 22), 150, 34, 12, 9, false }, { TEXT("K_Foto"), FVector(204, 74, 34), 200, -58, 20, 6, false }, { TEXT("Tornavida"), FVector(122, -96, -30), 70, 40, 0, 7, false } };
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
			L.Kind = Loose.Num();
			L.V = I.bStuck ? FVector::ZeroVector : FMath::VRand() * 1.2;
			L.Spin = I.bStuck ? FVector::ZeroVector : FMath::VRand() * FMath::FRandRange(0.05, 0.22);
			Loose.Add(L);
		}
	}
	TapeLeft = FMath::Max(0.f, TapeLeft - Dt);
	if (TapeSound && TapeLeft > 0.f) { TapeSound->SetVolumeMultiplier(!InFront() ? 0.f : static_cast<float>(FMath::GetMappedRangeValueClamped(FVector2D(90.0, 620.0), FVector2D(0.85, 0.16), FVector::Dist(HeadP, TapeAt)))); }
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
		if (L.Holder >= 0) { continue; }      // mürettebatın elinde: TickToss taşır
		if (k == LooseHeld)
		{
			const FQuat Look = FRotator(Pitch, Yaw, 0.f).Quaternion();
			const FVector Want = HeadP + Look.RotateVector(FVector(LooseFar, 0.0, -5.0));
			if (Zone(HeadP) != 0 || FVector::Dist(L.P, Want) > 120.0) { DropLoose(); }
			else
			{
				// Kritik sönümlü yay, A9Touch ile aynı el: ağır eşya geç gelir.
				const double W = UA9Touch::Grip(Kinds[L.Kind].Kg), X = 1.0 / (1.0 + W * Dt);
				const FVector OldV = L.V;
				L.V = (L.V + (Want - L.P) * W * W * Dt) * X * X;
				const FVector D = L.Q.Inverse().RotateVector(L.V - OldV);
				L.Q = FQuat::Slerp(L.Q, Look * LooseTurn, FMath::Min(1.0, Dt * W * 0.6)).GetNormalized();
				L.Spin = FVector::ZeroVector;
				LooseShake -= Dt;
				if (Kinds[L.Kind].Shake && D.Size() > 2200.0 * Dt && LooseShake <= 0.f)
				{
					LooseShake = 0.32f;
					Sound(*FString::Printf(TEXT("/Game/Aether9/Moonbase/Audio/SW_DK_%s_%d"), Kinds[L.Kind].Shake, FMath::RandRange(1, 3)), 0.35f, 1.f);
				}
			}
		}
		if (!L.bStuck)
		{
			// Dokunma: gövdenin ya da elin hızı eşyaya geçer; merkezden kaçık vuruş döndürür.
			for (const FVector& Me : { HeadP + FVector(0.0, 0.0, -18.0), Hand })
			{
				const FVector D = L.P - Me;
				const double Reach = L.Size + 22.0, Far = D.Size();
				if (k != LooseHeld && Far < Reach && Far > 0.1)
				{
					const FVector N = D / Far;
					const double In = FVector::DotProduct(HeadV - L.V, N);
					L.P = Me + N * Reach;
					if (In > 0.0) { L.V += N * In * 1.15 + FVector(0.0, 0.0, 0.6); L.Spin += FVector::CrossProduct(N, HeadV - L.V) * 0.012; }
				}
			}
			if (k != LooseHeld) { L.V += (L.Home - L.P) * 0.0035 * Dt - L.V * 0.05 * Dt; }      // zayıf hava akımı ve sürtünme
			L.V = L.V.GetClampedToMaxSize(320.0);
			L.Spin = (L.Spin - L.Spin * 0.03 * Dt).GetClampedToMaxSize(3.0);
			// Eşya bulunduğu odada kalır; elde geçitten geçirilince öteki odanın olur.
			const bool bDeck = L.P.X > -110.0;
			const FVector Lo = bDeck ? FVector(28.0, -150.0, -88.0) : FVector(-680.0, -165.0, -14.0 + L.Size * 0.4), Hi = bDeck ? FVector(L.P.Z < 30.0 ? 286.0 : 398.0, 150.0, 94.0) : FVector(-200.0, 165.0, 100.0);
			const bool bWay = k == LooseHeld && HeadP.X > -260.0 && HeadP.X < 60.0;
			L.P += L.V * Dt;
			for (int32 a = 0; a < 3; ++a)
			{
				if (bWay) { break; }
				if (L.P[a] < Lo[a] || L.P[a] > Hi[a]) { KnockLoose(k, FMath::Abs(L.V[a])); L.Spin += FMath::VRand() * FMath::Min(1.2, FMath::Abs(L.V[a]) * 0.012); }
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
	if (!InFront() || Bite >= 0) { return -1; }
	int32 Best = -1;
	double Top = 0.93;
	const FVector Look = FRotator(Pitch, Yaw, 0.f).Vector();
	for (int32 k = 0; k < FMath::Min(8, Loose.Num()); ++k)
	{
		const FVector To = Loose[k].P - HeadP;
		if (Loose[k].Size <= 0.0 || Loose[k].Holder >= 0 || To.Size() > 92.0) { continue; }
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
	if (LooseHeld == K) { LooseHeld = -1; }
	Bite = K;
	BiteT = 0.f;
	BiteFrom = Loose[K].P;
	Sound(TEXT("/Game/Aether9/Itv/Audio/SW_A9_TB_Lokma"), 0.7f);
	Say(FString(), Taste[K], 6.2f);
}

bool AA9ItvOrbit::NearTape() const
{
	if (!InFront()) { return false; }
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
		UA9SubtitleSubsystem::Clear(this, TEXT("bant"));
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
	const FString Title = FString::Printf(TEXT("Tape %d of 5"), N + 1);
	const int32 Lang = A9Language::Subtitles();
	if (A9Subs::On()) { UA9TabletSubsystem::Heard(this, Title, Words[N]); UA9SubtitleSubsystem::Say(this, TEXT("bant"), A9Subs::EVoice::Tape, A9Language::In(Title, Lang), A9Language::In(Words[N], Lang), TapeLeft, TEXT("Tape")); }
	else { Say(Title, Words[N], TapeLeft); }
}
