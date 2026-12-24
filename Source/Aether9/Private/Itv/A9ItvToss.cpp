// A9ItvToss.cpp
// Mürettebata atılan eşya. Kütle ağırlıksızlıkta da vardır: hafif poşet yakalanıp geri yollanır, sert aletten çekilinir.
// Sonuç rastgele değildir: uyanıklık, bakış yönü, hız ve eşyanın sertliği belirler. Sözler Content/Data/Talk/ship_4.txt (yer "toss").

#include "Itv/A9ItvOrbit.h"

#include "Crew/A9CrewBody.h"
#include "Living/A9LunarMemory.h"
#include "Talk/A9ShipTalk.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Toss, Log, All);

namespace
{
	constexpr double TossRoomAt = -480.0;
	constexpr double CatchTop = 170.0;       // cm/s: bundan hızlısı elden kaçar
	constexpr double ReachTime = 0.95;       // sn: gelen görülünce elin yola çıkması
	/** Sert ve sivri: termos, kronometre, tornavida (Items sırası). */
	bool IsHard(int32 K) { return K == 7 || K == 8 || K == 12; }
	/** Söz kümesi: mühendisler, uçuranlar, doktor ile bilimci ayrı konuşur. */
	TCHAR Trade(const FString& Posts)
	{
		int32 At;
		if (Posts.FindChar(TEXT('C'), At) || Posts.FindChar(TEXT('L'), At)) { return TEXT('c'); }
		if (Posts.FindChar(TEXT('D'), At) || Posts.FindChar(TEXT('S'), At)) { return TEXT('d'); }
		return TEXT('e');
	}
}

AA9ItvOrbit::EToss AA9ItvOrbit::Judge(bool bAwake, bool bSees, double Speed, bool bHard)
{
	if (!bAwake || !bSees) { return EToss::Hit; }
	if (bHard) { return Speed > 45.0 ? (Speed < 260.0 ? EToss::Dodge : EToss::Hit) : EToss::Catch; }
	return Speed <= CatchTop ? EToss::Catch : EToss::Hit;
}

void AA9ItvOrbit::TossSay(int32 K, const TCHAR* Kind)
{
	UA9ShipTalkSubsystem* S = GetWorld()->GetSubsystem<UA9ShipTalkSubsystem>();
	if (!S || TossQuiet > 0.f) { return; }
	const FString Id = FString::Printf(TEXT("toss_%s_%c"), Kind, Trade(Minds[K].Posts));
	if (S->CallAs(Id, Minds[K].Id)) { TossQuiet = 3.5f; }
}

void AA9ItvOrbit::TickToss(float Dt)
{
	TossQuiet -= Dt;
	const FTransform Room = FTransform(FVector(TossRoomAt, 0, 0)) * GetActorTransform();
	const uint8 Fire = A9LunarMemory::Get().Base.Itv.FanStage;
	const bool bAlarm = Fire == 1 || Fire == 2;
	for (FLoose& L : Loose) { L.Thrown = FMath::Max(0.f, L.Thrown - Dt); L.SkipFor -= Dt; if (L.SkipFor <= 0.f) { L.Skip = -1; } }
	for (int32 k = 0; k < Minds.Num(); ++k)
	{
		FMind& M = Minds[k];
		if (!People.IsValidIndex(k) || !People[k]) { continue; }
		M.bReach = false;
		M.Flinch = FMath::Max(0.f, M.Flinch - Dt);
		M.Duck = FMath::Max(0.f, M.Duck - Dt);
		// Kırgınlık geçer: iki dakika rahat bırakılan unutur.
		M.Calm += Dt;
		if (M.Calm > 120.f) { M.Tosses = 0; }
		const bool bOffView = Unseen(M.P);
		const FVector Top = HeadOfMind(k), Chest = M.P + M.Q.RotateVector(FVector(14.0, 0.0, 34.0));

		// ---- Elindeki eşya: önce bakar, sonra oyuncunun eline doğru yavaşça geri yollar.
		if (Loose.IsValidIndex(M.Item))
		{
			FLoose& L = Loose[M.Item];
			M.HoldFor -= Dt;
			L.P = FMath::VInterpTo(L.P, Room.InverseTransformPosition(People[k]->Palm(M.Side)) + M.Q.RotateVector(FVector(4.0, 0.0, 2.0)), Dt, 16.f);
			L.V = FVector::ZeroVector;
			L.Q = FQuat::Slerp(L.Q, M.Q, FMath::Min(1.0, Dt * 5.0));
			LooseMesh[M.Item]->SetRelativeLocationAndRotation(L.P + FVector(TossRoomAt, 0, 0), L.Q);
			const FVector To = HeadP + FRotator(Pitch, Yaw, 0.f).RotateVector(FVector(42.0, 0.0, -10.0)) - L.P;
			const bool bClear = Zone(HeadP) == 0 && To.Size() < 520.0 && (L.P.X > -110.0) == (HeadP.X > -110.0);
			if (bOffView || bAlarm || (M.HoldFor <= 0.f && (bClear || M.HoldFor < -20.f)))
			{
				L.V = bClear && !bAlarm && !bOffView ? To.GetSafeNormal() * FMath::Clamp(To.Size() * 0.7, 35.0, 80.0) : FMath::VRand() * 2.0;
				L.Spin = FVector(0.2, 0.5, 0.1);
				L.Home = HeadP + FVector(0.0, 0.0, 8.0);
				L.Holder = -1;
				L.Skip = k;
				L.SkipFor = 2.5f;
				M.Item = -1;
				M.Pass = 0.7f;
			}
		}
		M.Pass = FMath::Max(0.f, M.Pass - Dt);
		if (bOffView) { continue; }
		const bool bAwake = !(M.bThere && A9ShipTalk::Asleep().Contains(M.Id));

		for (int32 i = 0; i < Loose.Num(); ++i)
		{
			FLoose& L = Loose[i];
			if (i == LooseHeld || i == Bite || L.bStuck || L.Holder >= 0 || L.Size <= 0.0 || (L.Skip == k && L.SkipFor > 0.f)) { continue; }
			const FVector On = FMath::ClosestPointOnSegment(L.P, M.P - M.Q.RotateVector(FVector(0.0, 0.0, 30.0)), Top);
			const FVector Off = L.P - On, Rel = L.V - M.V;
			const double Gap = Off.Size(), Speed = Rel.Size();
			const double Skin = 17.0 + L.Size * 0.5;
			const bool bSees = FVector::DotProduct((L.P - Top).GetSafeNormal(), M.Q.GetForwardVector()) > 0.10;
			if (L.Thrown > 0.f && Speed > 20.0 && bAwake && !bAlarm && M.Item < 0)      // eli dolu olan yakalayamaz, ona çarpar
			{
				// Gelen eşya: en yakın geçeceği an ve yer.
				const double When = FMath::Clamp(-FVector::DotProduct(L.P - Chest, Rel) / FMath::Square(Speed), 0.0, 3.0);
				const FVector Meet = L.P + Rel * When;
				const EToss Do = Judge(bAwake, bSees, Speed, IsHard(i));
				if (When > 0.0 && When < ReachTime && FVector::Dist(Meet, Chest) < 58.0)
				{
					if (Do == EToss::Catch)
					{
						M.bReach = true;
						M.Side = FVector::DotProduct(Meet - M.P, M.Q.GetRightVector()) > 0.0 ? 1 : 0;
						M.Reach = Meet + M.Q.RotateVector(FVector(6.0, 0.0, 0.0));
						M.From = L.P;
					}
					else if (Do == EToss::Dodge && M.Duck <= 0.f)
					{
						// Yana ve geri: gövde gerçekten çekilir, sonra işine döner.
						const FVector Way = Rel.GetSafeNormal();
						// Yana: eşyanın yoluna ve kendi boyuna dik. Hangi yan daha yakınsa, orası doluysa öteki.
						FVector Aside = FVector::CrossProduct(Way, M.Q.GetUpVector()).GetSafeNormal(0.01, M.Q.GetRightVector());
						if (FVector::DotProduct(M.P - L.P, Aside) < 0.0) { Aside = -Aside; }
						if (!Free(M.P + Aside * 45.0) && Free(M.P - Aside * 45.0)) { Aside = -Aside; }
						M.Duck = 1.5f;
						M.From = Aside;
						M.bCross = true;
						M.Flinch = 2.6f;
						++TossDucked;
						++M.Tosses;
						M.Calm = 0.f;
						A9ShipTalk::Warm(A9ShipTalk::Life(), M.Id, -0.5f);
						TossSay(k, TEXT("tool"));
						UE_LOG(LogA9Toss, Display, TEXT("[A9] ATIŞ %02d çekildi: eşya %d, %.0f cm/s"), M.Id, i, Speed);
					}
				}
				const double Hand = FVector::Dist(L.P, Room.InverseTransformPosition(People[k]->Palm(M.Side)));
				if (Do == EToss::Catch && M.bReach && (Hand < 13.0 + L.Size * 0.5 || Gap < Skin + 9.0))
				{
					++M.Tosses;
					++TossCaught;
					M.Calm = 0.f;
					const bool bKeep = M.Tosses % 5 == 0;      // beşincide bir süre el koyar
					M.Item = i;
					M.HoldFor = bKeep ? 40.f : 2.8f;
					M.bCross = bKeep;
					L.Holder = k;
					L.Thrown = 0.f;
					M.bReach = false;
					KnockLoose(i, 22.0);
					A9ShipTalk::Warm(A9ShipTalk::Life(), M.Id, M.Tosses <= 2 ? 0.25f : 0.f);
					TossSay(k, bKeep ? TEXT("keep") : (i < 8 && M.Tosses % 2 == 1 ? TEXT("food") : TEXT("catch")));
					UE_LOG(LogA9Toss, Display, TEXT("[A9] ATIŞ %02d yakaladı: eşya %d, %.0f cm/s, %d. kez%s"), M.Id, i, Speed, M.Tosses, bKeep ? TEXT(", el koydu") : TEXT(""));
					break;
				}
			}
			if (Gap >= Skin || Gap < 0.1) { continue; }
			// Beden katıdır: eşya sekerek döner. Çarpmanın kendisi hafiftir; 80 kg'lık gövdeyi fark edilir biçimde itmez.
			const FVector N = Off / Gap;
			const double In = -FVector::DotProduct(Rel, N);
			L.P = On + N * Skin;
			if (In <= 0.0) { continue; }
			L.V += N * In * 1.35;
			L.Spin += FVector::CrossProduct(N, Rel) * 0.006;
			KnockLoose(i, In * 0.6);
			if (L.Thrown <= 0.f || In < 18.0) { continue; }
			L.Thrown = 0.f;
			++M.Tosses;
			++TossHit;
			M.Calm = 0.f;
			M.Flinch = 2.6f;
			M.From = HeadP;
			M.bHead = FVector::Dist(L.P, Top) < 24.0;
			M.bCross = IsHard(i) || M.bHead || M.Tosses >= 3;
			if (M.bCross) { A9ShipTalk::Warm(A9ShipTalk::Life(), M.Id, -0.5f); }
			TossSay(k, bAlarm ? TEXT("alarm") : (IsHard(i) ? TEXT("tool") : (M.Tosses >= 3 ? TEXT("stop") : (M.bHead ? TEXT("head") : TEXT("hit")))));
			UE_LOG(LogA9Toss, Display, TEXT("[A9] ATIŞ %02d isabet: eşya %d, %.0f cm/s, baş %d, %d. kez"), M.Id, i, In, M.bHead, M.Tosses);
		}
		// Çekilme: ayakta yaklaşık yarım metre; koltukta bağlı olan yalnız biraz eğilir.
		if (M.Duck > 0.9f) { const FVector To = M.P + M.From * (M.bThere && M.P.Z < -20.0 ? 25.0 : 95.0) * Dt; if (Free(To)) { M.P = To; } }
	}
}

/** Beden: uzanan el, tutulan eşya, irkilme, kaş ve bakış. */
void AA9ItvOrbit::TossAct(int32 K, FA9BodyAct& Act, FVector& LookTo) const
{
	const FMind& M = Minds[K];
	auto Near = [&M](double X, double Y, double Z) { return M.P + M.Q.RotateVector(FVector(X, Y, Z)); };
	if (M.bReach)
	{
		Act.Hand[M.Side] = M.Reach; Act.Use[M.Side] = 1.f; Act.Curl[M.Side] = 0.08f;
		Act.Brow = 0.6f;
		LookTo = M.From;
	}
	else if (M.Item >= 0)
	{
		const bool bKeep = M.HoldFor > 3.f;
		const double S = M.Side ? 1.0 : -1.0;
		// Yakaladı, gösterdi, geri salladı.
		const double Swing = M.HoldFor < 0.5f ? 1.0 - FMath::Clamp(M.HoldFor / 0.5f, 0.f, 1.f) : 0.0;
		Act.Hand[M.Side] = bKeep ? Near(20.0, 24.0 * S, 18.0) : Near(30.0 + 14.0 * Swing, 15.0 * S, 40.0 + 6.0 * Swing);
		Act.Use[M.Side] = 1.f; Act.Curl[M.Side] = 0.8f;
		Act.Smile = M.bCross ? 0.05f : 0.75f; Act.Brow = M.bCross ? -0.3f : 0.35f;
		if (!bKeep || M.Calm < 4.f) { LookTo = M.HoldFor > 1.9f && !bKeep ? Loose[M.Item].P : HeadP; }
	}
	else if (M.Pass > 0.f)
	{
		Act.Hand[M.Side] = Near(48.0, M.Side ? 12.0 : -12.0, 42.0); Act.Use[M.Side] = 1.f; Act.Curl[M.Side] = 0.05f;
		Act.Smile = 0.6f;
		LookTo = HeadP;
	}
	else if (M.Flinch > 0.f)
	{
		Act.bShut = M.Flinch > 2.4f;
		Act.Brow = M.bCross ? -0.75f : 0.8f;
		Act.Smile = 0.f;
		if (M.Flinch > 1.9f) { Act.Bend += 12.f; }
		LookTo = HeadP;
		// Başına gelen, başını tutar.
		if (M.bHead && M.Flinch > 0.7f) { Act.Hand[1] = Near(15.0, 11.0, 66.0); Act.Use[1] = 1.f; Act.Curl[1] = 0.2f; }
		else if (M.Duck > 0.4f) { Act.Hand[0] = Near(34.0, -14.0, 54.0); Act.Hand[1] = Near(34.0, 14.0, 54.0); Act.Use[0] = Act.Use[1] = 1.f; Act.Curl[0] = Act.Curl[1] = 0.05f; }
	}
}

FString AA9ItvOrbit::TossText() const
{
	FString Q = FString::Printf(TEXT("ATIŞ yakalanan %d, isabet %d, çekilen %d"), TossCaught, TossHit, TossDucked);
	for (const FMind& M : Minds) { Q += FString::Printf(TEXT(" | %02d elinde %d, %d kez, bağ %.2f"), M.Id, M.Item, M.Tosses, A9ShipTalk::Bond(A9ShipTalk::Life(), -1, M.Id)); }
	return Q;
}

/** Sınama: eşya oyuncunun elinden, kişinin göğsüne. */
void AA9ItvOrbit::TestToss(int32 Item, int32 Who, double Speed)
{
	if (!Loose.IsValidIndex(Item) || !Minds.IsValidIndex(Who)) { return; }
	FLoose& L = Loose[Item];
	L.bStuck = false;
	L.P = HeadP + (Minds[Who].P - HeadP).GetSafeNormal() * 45.0;
	const FVector To = (Minds[Who].P + Minds[Who].Q.RotateVector(FVector(8.0, 0.0, 36.0)) - L.P).GetSafeNormal();
	L.V = To * Speed;
	L.Thrown = 6.f;
	L.Skip = -1;
}

bool AA9ItvOrbit::TossTest(FString& Out)
{
	const bool bRules = Judge(true, true, 120.0, false) == EToss::Catch && Judge(true, false, 120.0, false) == EToss::Hit && Judge(false, true, 60.0, false) == EToss::Hit
		&& Judge(true, true, 250.0, false) == EToss::Hit && Judge(true, true, 120.0, true) == EToss::Dodge && Judge(true, true, 30.0, true) == EToss::Catch && Judge(true, false, 120.0, true) == EToss::Hit;
	// Her meslek kümesinin her durumda kendi sözü var.
	int32 Lines = 0, Want = 0;
	for (const TCHAR* Kind : { TEXT("catch"), TEXT("food"), TEXT("hit"), TEXT("head"), TEXT("stop"), TEXT("keep"), TEXT("tool"), TEXT("alarm") })
	{
		for (const TCHAR C : { TEXT('e'), TEXT('c'), TEXT('d') })
		{
			++Want;
			const FString Id = FString::Printf(TEXT("toss_%s_%c"), Kind, C);
			const bool bHas = A9ShipTalk::Library().ContainsByPredicate([&Id](const A9ShipTalk::FScene& X) { return X.Id == Id && X.Place == TEXT("toss") && X.Roles() == TEXT("A"); });
			Lines += bHas ? 1 : 0;
			if (!bHas) { Out += Id + TEXT(" "); }
		}
	}
	Out += FString::Printf(TEXT("karar %d, söz %d / %d"), bRules, Lines, Want);
	return bRules && Lines == Want;
}
