// A9ItvLife.cpp
// Gemide yaşayan ekip: herkes mesleğine, vardiyasına, geminin durumuna ve huyuna göre işini kendi seçer, yerine süzülür, iki eliyle çalışır.
// Yürümezler: gemide ağırlık yoktur. Kısa yolda dik, uzun yolda baş önde uçarlar; ayak yerine tutamak ve bağ vardır.
// Hazır animasyon ve ek eklenti yok: iş = yer + iki elin hedefi + bakış + eşya. Bedeni A9CrewBody çözer (sahibin görevi: Documentation/gorev_murettebat_2026-12-24.txt).

#include "Itv/A9ItvOrbit.h"

#include "Camera/CameraActor.h"
#include "Components/StaticMeshComponent.h"
#include "Crew/A9CrewBody.h"
#include "HAL/IConsoleManager.h"
#include "Engine/Texture.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Talk/A9ShipTalk.h"
#include "UI/A9Subtitle.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Life, Log, All);

namespace
{
	TAutoConsoleVariable<float> CVarHour(TEXT("a9.GemiSaat"), -1.f, TEXT("Gemi günü sınaması: 0-24, -1 = kendi akar"));
	constexpr double RoomAt = -480.0, Aft = -980.0, Hub = -1350.0;      // cm (A9ItvOrbit: RoomX, QuartersX)
	constexpr double SecondsAnHour = 80.0;               // gemi günü 32 dakikada döner; oyuncu bir ziyarette öğün, iş ve uyku görür
	constexpr int32 FireDeed = 1000, SeatDeed = 1001, AidDeed = 1002, FightDeed = 1003;
	const FVector FireAt(-648.0, 122.0, 34.0);

	enum class EMove : uint8 { Hold, Type, Switches, Screw, Wipe, Eat, Drink, Read, Write, Stir, Pull, Stretch, Gaze, Sleep, Spray };
	enum EWhen : uint8 { Work = 1, Meal = 2, Own = 4, Rest = 8 };

	/** Bir iş. Yer ve eller oda ekseninde, cm; eller sıfırsa serbest. Room: 0 güverte ve yemek odası, 1 mürettebat bölümü. */
	struct FDeed
	{
		const TCHAR* Id;
		const TCHAR* Posts;          // boş: herkes
		uint8 Room;
		FVector P;
		float Yaw;
		EMove Move;
		FVector L, R, Look;
		const TCHAR* Prop;
		uint8 Side;                  // eşyayı tutan el
		uint8 When;
		float Min, Max, Weight;
		bool bSeat;
	};

	const FVector None = FVector::ZeroVector;

	/** Ölçüler Tools/a9_iv_mesh.py ve a9_oda_mesh.py ile aynıdır (Y işareti ters). */
	const TArray<FDeed>& Deeds()
	{
		static const TArray<FDeed> D = {
			// ---- uçuş güvertesi
			{ TEXT("fly_left"), TEXT("CL"), 0, FVector(298, -62, -62), 0.f, EMove::Switches, FVector(358, -84, -24), FVector(360, -48, -22), FVector(420, -50, 30), nullptr, 0, Work, 40.f, 80.f, 2.6f, true },
			{ TEXT("fly_right"), TEXT("CLO"), 0, FVector(298, 62, -62), 0.f, EMove::Type, FVector(360, 48, -24), FVector(358, 80, -24), FVector(384, 62, -12), nullptr, 0, Work, 35.f, 70.f, 2.f, true },
			{ TEXT("comms"), TEXT("CLSD"), 0, FVector(276, 112, 34), 28.f, EMove::Switches, FVector(326, 118, 8), FVector(318, 146, 6), FVector(352, 140, -6), nullptr, 0, Work, 25.f, 50.f, 1.4f, false },
			{ TEXT("breakers"), TEXT("EO"), 0, FVector(172, 146, 2), 90.f, EMove::Switches, FVector(196, 203, 24), FVector(150, 203, 34), FVector(170, 210, 34), nullptr, 0, Work, 25.f, 45.f, 1.8f, false },
			{ TEXT("flow"), TEXT("EO"), 0, FVector(172, -146, 2), -90.f, EMove::Write, None, None, FVector(172, -210, 32), TEXT("K_Defter"), 0, Work, 20.f, 40.f, 1.4f, false },
			{ TEXT("plants"), TEXT("SDO"), 0, FVector(132, 128, -30), 180.f, EMove::Stir, FVector(84, 146, 6), FVector(84, 118, -8), FVector(58, 134, -6), nullptr, 1, Work | Own, 24.f, 45.f, 1.7f, false },
			{ TEXT("window_front"), TEXT(""), 0, FVector(306, 4, 24), 0.f, EMove::Gaze, None, FVector(318, 12, 120), FVector(900, 40, 60), nullptr, 0, Own, 20.f, 45.f, 1.3f, false },
			// ---- yemek odası
			{ TEXT("computer"), TEXT("LCSD"), 0, FVector(-602, -122, 6), 180.f, EMove::Type, FVector(-645, -136, 2), FVector(-645, -110, 2), FVector(-660, -122, 10), nullptr, 0, Work, 30.f, 60.f, 2.f, false },
			{ TEXT("life_support"), TEXT("EO"), 0, FVector(-600, 122, 0), 180.f, EMove::Screw, FVector(-650, 104, 28), FVector(-650, 132, 12), FVector(-660, 122, 22), TEXT("Tornavida"), 1, Work, 28.f, 55.f, 2.2f, false },
			{ TEXT("cables"), TEXT("EO"), 0, FVector(-560, -46, 44), 60.f, EMove::Hold, FVector(-536, -34, 122), FVector(-520, -30, 122), FVector(-520, -30, 128), nullptr, 0, Work, 16.f, 30.f, 1.2f, false },
			{ TEXT("medkit"), TEXT("D"), 0, FVector(-268, 122, -8), 0.f, EMove::Hold, FVector(-219, 140, 18), FVector(-219, 104, 10), FVector(-200, 122, 16), nullptr, 0, Work, 22.f, 40.f, 2.2f, false },
			{ TEXT("samples"), TEXT("SD"), 0, FVector(-440, 126, -30), -90.f, EMove::Screw, FVector(-456, 62, -26), FVector(-430, 60, -24), FVector(-440, 52, -36), TEXT("Olcer"), 0, Work, 30.f, 55.f, 2.2f, false },
			{ TEXT("stores"), TEXT("ODS"), 0, FVector(-258, 118, -52), 0.f, EMove::Write, None, None, FVector(-205, 120, -84), TEXT("K_Defter"), 0, Work, 18.f, 32.f, 1.1f, false },
			{ TEXT("cook"), TEXT(""), 0, FVector(-290, -122, -4), 0.f, EMove::Switches, FVector(-238, -136, 14), FVector(-238, -108, 4), FVector(-220, -122, 10), nullptr, 0, Meal, 16.f, 28.f, 1.6f, false },
			{ TEXT("water"), TEXT(""), 0, FVector(-474, -128, -4), -90.f, EMove::Hold, FVector(-486, -180, -10), FVector(-462, -184, 2), FVector(-474, -190, -4), TEXT("Y_KupA"), 0, Meal | Work, 9.f, 15.f, 0.7f, false },
			{ TEXT("eat_a"), TEXT(""), 0, FVector(-566, 34, -30), 0.f, EMove::Eat, None, None, FVector(-440, 0, -10), TEXT("Y_Guvec"), 0, Meal, 45.f, 80.f, 3.f, true },
			{ TEXT("eat_b"), TEXT(""), 0, FVector(-314, -34, -30), 180.f, EMove::Eat, None, None, FVector(-440, 0, -10), TEXT("Y_Tavuk"), 0, Meal, 45.f, 80.f, 3.f, true },
			{ TEXT("eat_c"), TEXT(""), 0, FVector(-440, -114, -30), 90.f, EMove::Eat, None, None, FVector(-440, 0, -10), TEXT("Y_Seftali"), 0, Meal, 45.f, 80.f, 2.8f, true },
			{ TEXT("coffee"), TEXT(""), 0, FVector(-330, 112, -14), -150.f, EMove::Drink, None, None, FVector(-440, 0, 0), TEXT("Y_KahveB"), 1, Own | Work | Meal, 20.f, 35.f, 0.7f, false },
			{ TEXT("window_aft"), TEXT(""), 0, FVector(-552, 158, -10), 90.f, EMove::Gaze, FVector(-566, 208, 78), None, FVector(-555, 500, 36), nullptr, 0, Own, 20.f, 45.f, 1.5f, false },
			{ TEXT("window_mid"), TEXT(""), 0, FVector(-328, 158, -10), 90.f, EMove::Gaze, None, FVector(-314, 208, 78), FVector(-325, 500, 36), nullptr, 0, Own, 20.f, 45.f, 1.3f, false },
			{ TEXT("book"), TEXT(""), 0, FVector(-446, 128, -6), 20.f, EMove::Read, None, None, None, TEXT("K_Defter"), 0, Own, 35.f, 70.f, 1.8f, false },
			{ TEXT("report"), TEXT("CLDS"), 0, FVector(-566, -40, -24), 14.f, EMove::Read, None, None, None, TEXT("Tablet"), 0, Work, 25.f, 45.f, 1.2f, true },
			{ TEXT("wipe_table"), TEXT(""), 0, FVector(-440, -122, -26), 90.f, EMove::Wipe, FVector(-460, -74, -33), FVector(-430, -56, -33), FVector(-432, -54, -38), TEXT("#bez"), 1, Meal | Work, 14.f, 24.f, 0.8f, false },
			{ TEXT("stretch"), TEXT(""), 0, FVector(-250, -20, -10), 200.f, EMove::Stretch, None, None, FVector(-600, -60, 60), nullptr, 0, Own | Work, 12.f, 20.f, 0.5f, false },
			{ TEXT("bands"), TEXT(""), 0, FVector(110, -60, -10), 30.f, EMove::Pull, None, None, FVector(400, 40, 40), nullptr, 0, Own | Work, 30.f, 50.f, 0.7f, false },
			// ---- mürettebat bölümü
			{ TEXT("bed_a"), TEXT(""), 1, FVector(Aft - 104, -201, -88), 0.f, EMove::Sleep, None, None, None, nullptr, 0, Rest, 300.f, 600.f, 3.f, false },
			{ TEXT("bed_b"), TEXT(""), 1, FVector(Aft - 104, -201, 46), 0.f, EMove::Sleep, None, None, None, nullptr, 0, Rest, 300.f, 600.f, 3.f, false },
			{ TEXT("bed_c"), TEXT(""), 1, FVector(Aft - 104, 201, -88), 0.f, EMove::Sleep, None, None, None, nullptr, 0, Rest, 300.f, 600.f, 3.f, false },
			{ TEXT("locker"), TEXT(""), 1, FVector(Aft + 110, -112, -12), -90.f, EMove::Hold, FVector(Aft + 98, -160, 6), FVector(Aft + 124, -160, -6), FVector(Aft + 110, -180, 0), nullptr, 0, Own | Work, 15.f, 28.f, 1.f, false },
			{ TEXT("fix_part"), TEXT("EO"), 1, FVector(Aft + 36, 106, -50), -90.f, EMove::Screw, FVector(Aft + 26, 40, -54), FVector(Aft + 48, 42, -52), FVector(Aft + 36, 34, -60), TEXT("Tornavida"), 1, Work, 40.f, 70.f, 1.5f, true },
			{ TEXT("letters"), TEXT(""), 1, FVector(Aft - 60, 20, 6), 30.f, EMove::Write, None, None, None, TEXT("K_Defter"), 0, Own, 35.f, 60.f, 1.4f, false },
			// ---- seyir odası ve sera (Tools/a9_yan_mesh.py)
			{ TEXT("watch_desk"), TEXT("LSO"), 3, FVector(Hub + 66, -466, -74), 0.f, EMove::Type, FVector(Hub + 118, -484, -58), FVector(Hub + 118, -448, -58), FVector(Hub + 142, -466, -36), nullptr, 0, Work, 35.f, 70.f, 1.5f, true },
			{ TEXT("window_oval"), TEXT(""), 3, FVector(Hub - 20, -622, 6), -90.f, EMove::Gaze, None, FVector(Hub - 40, -664, 40), FVector(Hub - 60, -1300, 0), nullptr, 0, Own, 25.f, 50.f, 1.5f, false },
			{ TEXT("green_care"), TEXT("SDO"), 4, FVector(Hub - 92, 440, -22), 180.f, EMove::Stir, FVector(Hub - 134, 454, -62), FVector(Hub - 134, 426, -60), FVector(Hub - 160, 440, -72), nullptr, 1, Work | Own, 28.f, 55.f, 1.8f, false },
			{ TEXT("green_seed"), TEXT("SDO"), 4, FVector(Hub + 88, 366, -14), 180.f, EMove::Stir, FVector(Hub + 34, 380, -44), FVector(Hub + 34, 352, -44), FVector(Hub + 6, 366, -52), nullptr, 1, Work, 25.f, 45.f, 1.4f, false } };
		return D;
	}
	double Hour24(double H) { const double X = FMath::Fmod(H, 24.0); return X < 0.0 ? X + 24.0 : X; }
	bool InSpan(double H, double A, double B) { return A < B ? H >= A && H < B : H >= A || H < B; }
	/** Kişinin huyu: aynı kişi her gün aynı şeyleri sever. */
	double Habit(int32 Who, int32 Deed) { return 0.55 + 0.30 * static_cast<double>((static_cast<uint32>(Who) * 2654435761u ^ static_cast<uint32>(Deed) * 40503u) % 5u); }
	/** Ekipten bir kişi hep nöbettedir; nöbet haftada bir el değiştirir. */
	bool IsNight(int32 K, int32 N, double Hours) { return N > 1 && (K + FMath::FloorToInt32(Hours / 168.0)) % N == 0; }
	uint8 Phase(int32 K, int32 N, double Hours)
	{
		const double H = Hour24(Hours + (IsNight(K, N, Hours) ? 12.0 : 0.0));
		if (InSpan(H, 22.0, 6.0)) { return Rest; }
		if (InSpan(H, 7.0, 8.0) || InSpan(H, 13.0, 14.0) || InSpan(H, 19.0, 20.0)) { return Meal; }
		return InSpan(H, 8.0, 19.0) ? Work : Own;
	}
	bool InPassage(const FVector& P) { return P.X > -240.0 && P.X < 74.0 && FMath::Abs(P.Y) < 74.0; }
	const TCHAR* DeedName(int32 I)
	{
		switch (I) { case FireDeed: return TEXT("FIRE_RACK"); case SeatDeed: return TEXT("FIRE_SEAT"); case AidDeed: return TEXT("FIRE_AID"); case FightDeed: return TEXT("FIRE_FIGHT"); default: return Deeds().IsValidIndex(I) ? Deeds()[I].Id : TEXT("-"); }
	}
	FDeed Urgent(int32 I)
	{
		switch (I)
		{
		case SeatDeed: { FDeed D = Deeds()[0]; D.Min = D.Max = 9.f; return D; }
		case AidDeed: { FDeed D = *Deeds().FindByPredicate([](const FDeed& X) { return FCString::Strcmp(X.Id, TEXT("medkit")) == 0; }); D.Min = D.Max = 9.f; return D; }
		case FightDeed: return { TEXT("fight"), TEXT(""), 0, FVector(-560, 62, -4), 145.f, EMove::Spray, FVector(-592, 88, 14), FVector(-586, 80, 22), FireAt, TEXT("#tup"), 1, Work, 9.f, 9.f, 1.f, false };
		default: return { TEXT("fire"), TEXT(""), 0, FVector(-560, 40, 2), 135.f, EMove::Hold, FVector(-596, 82, 48), None, FireAt, nullptr, 0, Work, 9.f, 9.f, 1.f, false };
		}
	}
}

/** Oyuncu bu noktayı göremez mi? İki bölüm arasındaki kapı kapalıdır: geçiş yalnız görülmediğinde olur. */
bool AA9ItvOrbit::Unseen(const FVector& P) const
{
	if (Zone(P) != Zone(HeadP)) { return true; }
	// Arkanda ya da görüşün çok dışında kalan da görülmez (görüş yarısı 37 derece).
	const FVector To = P + FVector(0.0, 0.0, 10.0) - HeadP;
	if (To.Size() > 150.0 && FVector::DotProduct(To.GetSafeNormal(), FRotator(Pitch, Yaw, 0.f).Vector()) < 0.30) { return true; }
	if (!InFront()) { return false; }
	return HeadP.X > 40.0 ? P.X < -215.0 && FMath::Abs(P.Y) > 84.0 : HeadP.X < -215.0 && P.X > 20.0 && FMath::Abs(P.Y) > 84.0;
}

double AA9ItvOrbit::ShipHour() const
{
	const float Test = CVarHour.GetValueOnGameThread();
	return Test >= 0.f ? static_cast<double>(Test) : A9LunarMemory::Get().Base.Hours + LifeClock / SecondsAnHour;
}

/** Yol: masa, lamba, koltuk ve yuvarlak geçit dolaşılır. */
void AA9ItvOrbit::Route(FMind& M, const FVector& To, bool bSeat) const
{
	M.Path.Reset();
	FVector At = M.P;
	auto Add = [&](const FVector& P) { if (FVector::Dist(P, At) > 12.0) { M.Path.Add(P); At = P; } };
	auto SeatTop = [](const FVector& S) { return FVector(262.0, S.Y, 44.0); };
	const bool bSame = Zone(At) == Zone(To);
	if (!bSame || Zone(At) >= 2) { M.Path.Add(To); return; }
	if (At.X < QuartersX + 230.0)
	{
		// Bölümün ortasında masa: üstünden geçilir.
		if (FVector::Dist2D(At, To) > 110.0) { Add(FVector(FMath::Lerp(At.X, To.X, 0.5), FMath::Clamp(FMath::Lerp(At.Y, To.Y, 0.5), -50.0, 50.0), 22.0)); }
		Add(To);
		return;
	}
	const bool bFrom = At.X > -80.0, bInto = To.X > -80.0;
	if (bFrom && At.X > 270.0 && At.Z < -30.0) { Add(SeatTop(At)); }
	else if (bFrom && bInto && FVector::Dist(At, To) > 150.0) { Add(FVector(200.0, At.Y * 0.4, 14.0)); }
	auto Around = [&](const FVector& Goal)
	{
		// Doğru çizgi masaya ya da lambaya değiyorsa yanından dolaş.
		const FVector D = Goal - At;
		bool bHit = false;
		for (int32 q = 1; q < 16; ++q) { const FVector X = At + D * (q / 16.0); bHit = bHit || FMath::Square((X.X + 440.0) / 150.0) + FMath::Square(X.Y / 104.0) < 1.0; }
		if (!bHit) { return; }
		const double S = FMath::Abs(Goal.Y) > 60.0 ? FMath::Sign(Goal.Y) : (FMath::Abs(At.Y) > 60.0 ? FMath::Sign(At.Y) : (M.Id % 2 ? 1.0 : -1.0));
		const FVector A(-300.0, S * 116.0, 6.0), B(-582.0, S * 112.0, 6.0);
		if (At.X > -440.0) { if (At.X > -300.0 || FMath::Sign(At.Y) != S) { Add(A); } if (Goal.X < -470.0) { Add(B); } }
		else { if (At.X < -582.0 || FMath::Sign(At.Y) != S) { Add(B); } if (Goal.X > -410.0) { Add(A); } }
	};
	if (bFrom && !bInto) { Add(FVector(52.0, 0.0, 0.0)); Add(FVector(-222.0, 0.0, 0.0)); }
	else if (!bFrom && bInto) { Around(FVector(-222.0, 0.0, 0.0)); Add(FVector(-222.0, 0.0, 0.0)); Add(FVector(52.0, 0.0, 0.0)); if (To.Y * To.Y > 6400.0 && To.X < 240.0) { Add(FVector(120.0, To.Y * 0.4, 6.0)); } }
	if (!bInto) { Around(To); }
	if (bInto && bSeat) { Add(SeatTop(To)); }
	Add(To);
}

int32 AA9ItvOrbit::ChooseDeed(int32 K) const
{
	const FMind& M = Minds[K];
	const TArray<FDeed>& D = Deeds();
	const uint8 Now = Phase(K, Minds.Num(), ShipHour());
	TArray<double> W;
	W.Init(0.0, D.Num());
	double Sum = 0.0;
	for (int32 i = 0; i < D.Num(); ++i)
	{
		const FDeed& X = D[i];
		if (!(X.When & Now)) { continue; }
		bool bMine = !*X.Posts;
		for (const TCHAR* C = X.Posts; *C; ++C) { int32 At; bMine = bMine || M.Posts.FindChar(*C, At); }
		if (!bMine) { continue; }
		// Kapalı kapıdan geçiş görülmez: oyuncu iki yeri de görmüyorsa olur.
		if (M.Deed >= 0 && Zone(M.P) != Zone(X.P) && !(Unseen(M.P) && Unseen(X.P))) { continue; }
		bool bFree = true;
		for (int32 o = 0; o < Minds.Num(); ++o) { if (o != K && Minds[o].Deed >= 0 && FVector::Dist(Minds[o].Goal, X.P) < 88.0) { bFree = false; } }
		if (!bFree) { continue; }
		double V = X.Weight * Habit(M.Id, i) * (*X.Posts ? 1.5 : 1.0);
		if (const double* T = M.Last.Find(i)) { V *= FMath::Clamp((LifeClock - *T) / 240.0, i == M.Deed ? 0.0 : 0.04, 1.0); }
		// Uyuması gerekirken uyanık kalan yalnız yatak arar; yatak dolu ya da kapı görünürse sessiz bir iş bulur (aşağıda).
		W[i] = V;
		Sum += V;
	}
	if (Sum <= 0.0) { return -1; }
	double R = FMath::FRand() * Sum;
	for (int32 i = 0; i < D.Num(); ++i) { if ((R -= W[i]) <= 0.0 && W[i] > 0.0) { return i; } }
	return -1;
}

void AA9ItvOrbit::GiveDeed(int32 K, int32 Deed, bool bAtOnce)
{
	FMind& M = Minds[K];
	const FDeed D = Deed >= FireDeed ? Urgent(Deed) : Deeds()[Deed];
	if (Gate == K && (bAtOnce || !InPassage(M.P))) { Gate = -1; }      // geçidin içindeyken yön değiştirse de sıra onundur
	const bool bLeap = bAtOnce || Zone(D.P) != Zone(M.P);
	if (M.Deed >= 0) { M.Last.Add(M.Deed, LifeClock); }
	M.Deed = Deed;
	M.Goal = D.P;
	M.Left = FMath::FRandRange(D.Min, D.Max);
	M.Since = 0.f;
	M.Stuck = 0.f;
	M.V = FVector::ZeroVector;
	if (bLeap) { M.P = D.P; M.Path.Reset(); M.bThere = true; M.bLeapt = true; }
	else { Route(M, D.P, D.bSeat && D.P.X > 0.0); M.bThere = false; }
	if (Deed < FireDeed && Deeds()[Deed].Move == EMove::Sleep) { A9ShipTalk::Asleep().Add(M.Id); } else { A9ShipTalk::Asleep().Remove(M.Id); }
	UE_LOG(LogA9Life, Display, TEXT("[A9] HAYAT %02d (%s) saat %.1f: %s%s"), M.Id, *M.Posts, Hour24(ShipHour()), DeedName(Deed), bLeap ? TEXT(" (görülmeden)") : TEXT(""));
}

void AA9ItvOrbit::WakeCrew()
{
	Minds.SetNum(People.Num());
	Gate = -1;
	const TArray<A9ShipTalk::FPerson> All = A9ShipTalk::Aboard();
	for (int32 k = 0; k < People.Num(); ++k)
	{
		FMind& M = Minds[k];
		M.Id = People[k]->Who();
		if (const A9ShipTalk::FPerson* P = All.FindByPredicate([&M](const A9ShipTalk::FPerson& X) { return X.Id == M.Id; })) { M.Posts = P->Posts; }
		M.Deed = -1;
		M.Goal = FVector(0.0, 0.0, 9999.0);
	}
	for (int32 k = 0; k < Minds.Num(); ++k) { const int32 D = ChooseDeed(k); GiveDeed(k, D >= 0 ? D : 6 + k, true); Minds[k].Left *= FMath::FRandRange(0.35f, 1.f); }
}

/** Ekibin bir karesi: karar, yol, beden. */
void AA9ItvOrbit::Bodies(float Dt)
{
	if (People.Num() == 0) { return; }
	if (Minds.Num() != People.Num()) { WakeCrew(); }
	LifeClock += Dt;
	const FTransform Room = FTransform(FVector(RoomAt, 0, 0)) * GetActorTransform();
	const UA9ShipTalkSubsystem* Life = GetWorld()->GetSubsystem<UA9ShipTalkSubsystem>();
	const int32 Says = Life ? Life->Speaker() : -1, Hears = Life ? Life->Listener() : -1;
	const uint8 Fire = A9LunarMemory::Get().Base.Itv.FanStage;
	const bool bAlarm = Fire == 1 || Fire == 2;
	auto HeadOf = [&](int32 k) { return Minds[k].P + Minds[k].Q.RotateVector(FVector(8.0, 0.0, 62.0)); };
	auto Index = [&](int32 Id) { return Minds.IndexOfByPredicate([Id](const FMind& X) { return X.Id == Id; }); };
	CrewFights = false;
	if (const int32 Mouth1 = Index(Says); Mouth1 >= 0) { UA9SubtitleSubsystem::At(this, TEXT("sohbet"), Room.TransformPosition(HeadOf(Mouth1))); }
	for (int32 k = 0; k < People.Num(); ++k)
	{
		AA9CrewBody* B = People[k];
		FMind& M = Minds[k];
		if (!B) { continue; }
		M.Beat += Dt;
		M.Since += Dt;

		// ---- Karar. Alarm her işi keser: mühendis arızaya, pilot koltuğa, doktor ilk yardıma.
		int32 Want = -1;
		if (bAlarm && !(M.P.X < QuartersX + 230.0 && !Unseen(M.P)))
		{
			int32 At;
			const bool bEng = M.Posts.FindChar(TEXT('E'), At), bPilotM = M.Posts.FindChar(TEXT('L'), At) || M.Posts.FindChar(TEXT('C'), At);
			// Oyuncunun önüne geçmez: iki dakikaya yakın bekler, sonra tüpü kendisi alır (A9ItvFire: 150. saniyede söner).
			Want = bEng ? (Fire == 2 && StageFor > 112.f && !bCarry ? FightDeed : FireDeed) : bPilotM ? SeatDeed : AidDeed;
			// Kapının arkasından gelen, ancak vardığı yer görülmezken belirir.
			if (M.P.X < QuartersX + 230.0 && !Unseen(Urgent(Want).P)) { Want = -1; }
		}
		if (Want >= 0) { if (M.Deed != Want) { GiveDeed(k, Want, false); M.Hush = 1.6f; } M.Left = 6.f + 5.f * k; }
		else if (M.bThere)
		{
			const uint8 Now = Phase(k, Minds.Num(), ShipHour());
			const bool bAsleep = M.Deed >= 0 && M.Deed < FireDeed && Deeds()[M.Deed].Move == EMove::Sleep;
			// Sohbet ederken iş bitmez; uyku saatle biter.
			if (Says != M.Id && Hears != M.Id && M.Item < 0) { M.Left -= Dt; }
			if (bAsleep ? Now != Rest && Unseen(M.P) : M.Left <= 0.f || (Now == Rest && M.Left > 8.f && Unseen(M.P)))
			{
				int32 D = ChooseDeed(k);
				// Uyku saati ama kapı görünüyor: pencere, kitap ya da kahve.
				if (D < 0 && Now == Rest) { for (const TCHAR* N : { TEXT("book"), TEXT("window_aft"), TEXT("window_mid"), TEXT("window_front") }) { const int32 I = Deeds().IndexOfByPredicate([N](const FDeed& X) { return FCString::Strcmp(X.Id, N) == 0; }); if (I != M.Deed && !Minds.ContainsByPredicate([I](const FMind& X) { return X.Deed == I; })) { D = I; break; } } }
				if (D >= 0 && D != M.Deed) { GiveDeed(k, D, false); } else { M.Left = 10.f; }
			}
		}
		const FDeed D = M.Deed >= FireDeed ? Urgent(M.Deed) : Deeds()[FMath::Max(0, M.Deed)];

		// ---- Yol.
		FVector LookTo = None;
		double Flat = 0.0;
		if (!M.bThere)
		{
			while (M.Path.Num() > 1 && FVector::Dist(M.P, M.Path[0]) < 20.0) { M.Path.RemoveAt(0); }
			const FVector To = M.Path.Num() ? M.Path[0] : D.P;
			double Rest0 = FVector::Dist(M.P, To);
			for (int32 q = 1; q < M.Path.Num(); ++q) { Rest0 += FVector::Dist(M.Path[q - 1], M.Path[q]); }
			// Önünde biri varsa bekler; oyuncuya hep yol verir. Uzun sürerse yandan sıyrılır.
			const FVector Dir = (To - M.P).GetSafeNormal();
			bool bWait = false;
			auto Ahead = [&](const FVector& X, double R) { const FVector Q = X - M.P; return Q.Size() < R && FVector::DotProduct(Q, Dir) > 0.0; };
			// Oyuncuya beden boyunca bakılır: baş, kalçanın 62 cm önündedir.
			const FVector Crown = M.P + M.Q.RotateVector(FVector(0.0, 0.0, 66.0)), Mid = FMath::ClosestPointOnSegment(HeadP, M.P, Crown);
			const bool bYou = FVector::Dist(HeadP, Mid) < 98.0 && FVector::DotProduct(HeadP - Mid, Dir) > 0.0;
			bWait = bYou;
			for (int32 o = 0; o < k; ++o) { bWait = bWait || Ahead(Minds[o].P, 78.0); }
			M.Stuck = bWait ? M.Stuck + Dt : FMath::Max(0.f, M.Stuck - Dt);
			// Yuvarlak geçit bir kişiliktir: sırası gelmeyen işinin başında bekler.
			const bool bGate = M.Path.ContainsByPredicate([](const FVector& X) { return FMath::Abs(X.X - 52.0) < 0.5 || FMath::Abs(X.X + 222.0) < 0.5; });
			if (bGate && Gate < 0 && (InPassage(M.P) || !Minds.ContainsByPredicate([](const FMind& X) { return InPassage(X.P); }))) { Gate = k; }
			if (!bGate && Gate == k && (M.P.X > 82.0 || M.P.X < -262.0)) { Gate = -1; }
			const bool bHold = bGate && Gate != k;
			const double Top = (bAlarm ? 82.0 : 46.0) * FMath::Clamp(Rest0 / 55.0, 0.16, 1.0) * (bHold || bYou || (bWait && M.Stuck < 7.f) ? 0.0 : 1.0);
			// Oyuncu yolda duruyorsa ısrar etmez: başka iş bulur.
			if (bYou && M.Stuck > 9.f && !bAlarm)
			{
				const int32 Other = ChooseDeed(k);
				if (Other >= 0) { GiveDeed(k, Other, false); }
				M.Stuck = 0.f;
				continue;
			}
			// Başkasının yanından geçerken yana açılır.
			FVector Slip = None;
			for (int32 o = 0; o < Minds.Num() && !bHold; ++o)
			{
				if (o == k) { continue; }
				FVector Off = M.P - Minds[o].P;
				const double Gap = Off.Size();
				if (Gap > 96.0) { continue; }
				Off -= Dir * FVector::DotProduct(Off, Dir);
				if (Off.Size() < 2.0) { Off = FVector::CrossProduct(Dir, FVector::UpVector); }
				Slip += Off.GetSafeNormal() * (96.0 - Gap) * 0.7;
			}
			if (bWait && M.Stuck >= 7.f && Slip.IsNearlyZero()) { Slip = FVector::CrossProduct(Dir, FVector::UpVector) * 14.0; }
			if (!Slip.IsNearlyZero() && !Free(M.P + Slip * 0.8)) { Slip.X = Slip.Y = 0.0; Slip.Z = 22.0; if (!Free(M.P + Slip)) { Slip = None; } }
			M.V = FMath::VInterpTo(M.V, Dir * Top + Slip, Dt, 1.9f);
			M.P += M.V * Dt;
			if (Top > 1.0 && !D.bSeat && !Free(M.P)) { ++M.Clips; }
			++M.Frames;
			Flat = FMath::SmoothStep(45.0, 150.0, Rest0) * FMath::Clamp(M.V.Size() / 30.0, 0.0, 1.0) * (M.Path.Num() > 1 || Rest0 > 170.0 ? 1.0 : 0.5);
			LookTo = M.P + Dir * 260.0;
			if (Rest0 < 3.5 || (Rest0 < 12.0 && M.V.Size() < 5.0)) { M.bThere = true; M.V = None; M.Path.Reset(); M.Since = 0.f; if (Gate == k) { Gate = -1; } }
		}
		else if (M.Duck <= 0.f) { M.P = FMath::VInterpTo(M.P, D.P, Dt, 2.5f); }      // çekilen, eşya geçene kadar yerine dönmez

		// ---- Gövdenin yönü.
		FQuat Turn = FRotator(0.0, D.Yaw, 0.0).Quaternion();
		if (D.Move == EMove::Sleep && M.bThere) { Turn = FRotationMatrix::MakeFromZX(FVector(-1.0, 0.0, 0.0), FVector::UpVector).ToQuat(); }
		else if (!M.bThere && M.V.Size() > 4.0)
		{
			const FVector Way = M.V.GetSafeNormal();
			const FVector Tall = FMath::Lerp(FVector::UpVector, Way, Flat * 0.86).GetSafeNormal();
			FVector Face = FVector(Way.X, Way.Y, 0.0).GetSafeNormal(0.01, FVector::ForwardVector) * (1.0 - Flat) - FVector::UpVector * Flat;
			Turn = FRotationMatrix::MakeFromZX(Tall, Face).ToQuat();
		}
		M.Q = M.bLeapt ? Turn : FQuat::Slerp(M.Q, Turn, 1.0 - FMath::Exp(-Dt * (M.bThere ? 2.4 : 1.9))).GetNormalized();
		M.bLeapt = false;

		// ---- Eller, bakış, yüz.
		FA9BodyAct Act;
		const double T = M.Beat, Mine = M.Id * 1.7;
		auto Near = [&](double X, double Y, double Z) { return M.P + M.Q.RotateVector(FVector(X, Y, Z)); };
		auto Take = [&Act](int32 S, const FVector& P, float Curl) { if (!P.IsNearlyZero()) { Act.Hand[S] = P; Act.Use[S] = 1.f; Act.Curl[S] = Curl; } };
		const bool bSpeak = M.Id == Says, bHear = M.Id == Hears && Says >= 0;
		bool bProp = D.Prop != nullptr;
		if (!M.bThere)
		{
			// Uçarken: önce iten, sonra yolu yoklayan eller. Eşyası bir elindedir.
			const double Reach = FMath::Sin(T * 1.5 + Mine);
			Take(0, Near(26.0 + 8.0 * Reach, -22.0, 44.0 + 34.0 * Flat + 10.0 * Reach), 0.3f);
			Take(1, Near(28.0 - 8.0 * Reach, 22.0, 40.0 + 26.0 * Flat - 10.0 * Reach), bProp ? 0.75f : 0.3f);
			Act.Long = static_cast<float>(0.25 + 0.65 * Flat);
		}
		else
		{
			LookTo = D.Look;
			Act.Still = 0.55f;
			Act.Sit = D.bSeat ? 1.f : 0.f;
			const double Tick2 = FMath::Fmod(T, 2.6) / 2.6, Step2 = FMath::FloorToDouble(T / 2.6);
			auto Pick = [&](double A) { return FMath::Frac(FMath::Sin((Step2 + A) * 12.9898 + Mine) * 43758.5453); };
			switch (D.Move)
			{
			case EMove::Type:
				Take(0, D.L + FVector(0, 3.5 * FMath::Sin(T * 2.3), FMath::Max(0.0, FMath::Sin(T * 9.0)) * 1.4), 0.28f + 0.08f * static_cast<float>(FMath::Sin(T * 9.0)));
				Take(1, D.R + FVector(0, 3.5 * FMath::Sin(T * 1.9 + 1.0), FMath::Max(0.0, FMath::Sin(T * 7.6 + 1.0)) * 1.4), 0.28f + 0.08f * static_cast<float>(FMath::Sin(T * 7.6)));
				Act.Bend = 9.f; Act.Brow = -0.12f;
				if (Pick(3.0) > 0.7) { LookTo = D.L * 0.5 + D.R * 0.5; }
				break;
			case EMove::Switches:
			{
				// Bir düğme, bekle, sonuca bak, öteki düğme.
				const FVector Away2 = (M.P - D.P + FRotator(0, D.Yaw, 0).Vector()) * -9.0;
				const double Press = FMath::SmoothStep(0.45, 0.60, Tick2) * (1.0 - FMath::SmoothStep(0.72, 0.9, Tick2));
				Take(0, D.L + (Pick(9.0) > 0.6 ? Away2 * (1.0 - Press) : None), 0.35f);
				Take(1, D.R + FVector(0, 14.0 * (Pick(1.0) - 0.5), 12.0 * (Pick(2.0) - 0.5)) + Away2 * (1.0 - Press), 0.45f);
				if (Tick2 > 0.3 && Tick2 < 0.75) { LookTo = D.R; }
				Act.Bend = 7.f;
				break;
			}
			case EMove::Screw:
				Take(0, D.L, 0.55f);
				Take(1, D.R + FVector(1.2 * FMath::Sin(T * 2.2), 1.6 * FMath::Cos(T * 2.2), 0.8 * FMath::Sin(T * 4.4)), 0.72f);
				Act.Bend = 16.f; Act.Brow = -0.35f;
				LookTo = D.R;
				break;
			case EMove::Wipe:
				Take(0, D.L, 0.4f);
				Take(1, D.R + FVector(26.0 * FMath::Sin(T * 0.55) + 9.0 * FMath::Sin(T * 3.1), 12.0 * FMath::Cos(T * 3.1), 0.0), 0.25f);
				LookTo = Act.Hand[1];
				Act.Bend = 24.f;
				break;
			case EMove::Eat:
			case EMove::Drink:
			{
				// Poşet ağza gider, durur, iner; arada sofradakilere bakılır.
				const double C = FMath::Fmod(T + Mine * 3.0, 8.5), Up1 = FMath::SmoothStep(2.0, 3.1, C) * (1.0 - FMath::SmoothStep(4.3, 5.4, C));
				Take(D.Side, FMath::Lerp(Near(34.0, D.Side ? 13.0 : -13.0, 22.0), Near(19.0, D.Side ? 3.0 : -3.0, 52.0), Up1), 0.7f);
				if (D.Move == EMove::Eat) { Take(1 - D.Side, Near(32.0, D.Side ? -14.0 : 14.0, 14.0), 0.4f); }
				Act.Smile = 0.25f;
				if (Up1 < 0.3)
				{
					for (int32 o = 0; o < Minds.Num(); ++o) { if (o != k && Minds[o].bThere && FVector::Dist(Minds[o].P, M.P) < 330.0 && (Pick(5.0) > 0.45)) { LookTo = HeadOf(o); } }
				}
				break;
			}
			case EMove::Read:
				Take(0, Near(33.0, -9.0, 30.0), 0.62f);
				Take(1, Near(33.0, 10.0, 30.0) + M.Q.RotateVector(FVector(0.0, -9.0, 5.0)) * FMath::Max(0.0, FMath::Sin(T * 0.42) - 0.93) * 14.0, 0.62f);
				LookTo = Near(36.0, 3.0 * FMath::Sin(T * 1.1), 32.0 - 3.0 * FMath::Frac(T * 0.09));
				Act.Bend = 8.f;
				break;
			case EMove::Write:
				Take(0, Near(31.0, -8.0, 24.0), 0.62f);
				Take(1, Near(32.0 + 0.6 * FMath::Sin(T * 7.0), 1.0 + 7.0 * FMath::Frac(T * 0.22), 28.0 + 0.8 * FMath::Sin(T * 8.3)), 0.75f);
				if (D.Look.IsNearlyZero() || Pick(4.0) > 0.4) { LookTo = Near(33.0, 0.0, 27.0); }
				Act.Bend = 10.f;
				break;
			case EMove::Stir:
				Take(0, D.L + FVector(0, 5.0 * FMath::Sin(T * 0.8), 4.0 * FMath::Cos(T * 0.6)), 0.4f);
				Take(1, D.R + FVector(2.0 * FMath::Sin(T * 1.3), 9.0 * FMath::Sin(T * 0.5), 7.0 * FMath::Cos(T * 0.7)), 0.5f);
				LookTo = Act.Hand[1];
				Act.Smile = 0.2f; Act.Bend = 12.f;
				break;
			case EMove::Pull:
			{
				const double A = 0.5 - 0.5 * FMath::Cos(T * 1.7);
				Take(0, Near(34.0 - 14.0 * A, -12.0 - 42.0 * A, 42.0), 0.95f);
				Take(1, Near(34.0 - 14.0 * A, 12.0 + 42.0 * A, 42.0), 0.95f);
				Act.Brow = -0.4f * static_cast<float>(A);
				break;
			}
			case EMove::Stretch:
			{
				const double A = FMath::SmoothStep(-0.4, 0.8, FMath::Sin(T * 0.5));
				Take(0, Near(14.0 + 14.0 * (1.0 - A), -16.0, 30.0 + 72.0 * A), 0.1f);
				Take(1, Near(14.0 + 14.0 * (1.0 - A), 16.0, 30.0 + 72.0 * A), 0.1f);
				Act.Bend = static_cast<float>(-10.0 * A); Act.Long = static_cast<float>(A) * 0.8f;
				break;
			}
			case EMove::Gaze:
				Take(0, D.L, 0.85f);
				Take(1, D.R, 0.85f);
				Act.Smile = 0.3f; Act.Brow = 0.2f; Act.Still = 0.3f;
				break;
			case EMove::Sleep:
				Take(0, Near(15.0, -5.0, 16.0), 0.35f);
				Take(1, Near(17.0, 5.0, 24.0), 0.35f);
				Act.Long = 1.f; Act.Still = 1.f; Act.bShut = true;
				LookTo = Near(200.0, 0.0, 70.0);
				break;
			case EMove::Spray:
				Take(0, D.L, 0.7f);
				Take(1, D.R, 0.85f);
				Act.Brow = -0.7f; Act.Bend = 8.f;
				CrewFights = true;
				break;
			default:
				Take(0, D.L + FVector(3.0 * FMath::Sin(T * 0.45), 4.0 * FMath::Sin(T * 0.7), 3.0 * FMath::Cos(T * 0.5)), 0.5f);
				Take(1, D.R + FVector(3.0 * FMath::Cos(T * 0.4), 4.0 * FMath::Sin(T * 0.55 + 1.0), 3.0 * FMath::Sin(T * 0.6)), 0.5f);
				Act.Bend = 6.f;
				break;
			}
		}
		if (LookTo.IsNearlyZero()) { LookTo = Near(300.0, 0.0, 50.0); }

		// ---- İnsanlar: konuşana, dinleyene, yanından geçen oyuncuya bakılır. Alarmda ilk anda herkes sesin geldiği yere bakar.
		const bool bBed = Act.bShut;
		if (bSpeak || bHear)
		{
			const int32 O = Index(bSpeak ? Hears : Says);
			const FVector Him = O >= 0 ? HeadOf(O) : HeadP;
			if (FVector::Dist(Him, M.P) < 520.0) { LookTo = Him; }
			if (bSpeak && D.Move != EMove::Switches && D.Move != EMove::Type && !D.bSeat) { Act.Use[D.Side == 0 ? 1 : 0] *= 0.25f; }      // eşyasız el anlatır
			Act.Smile = FMath::Max(Act.Smile, bAlarm ? 0.f : 0.22f);
		}
		else if (M.Hush > 0.f) { M.Hush -= Dt; LookTo = FireAt; Act.Brow = 0.9f; }
		else if (!bBed && !bAlarm && M.bThere)
		{
			// Yaklaşan oyuncu: göz teması, küçük bir gülümseme, sonra işe dönüş.
			const double Far = FVector::Dist(HeadP, HeadOf(k));
			M.Met = Far < 165.0 ? M.Met + Dt : FMath::Max(0.f, M.Met - Dt * 0.12f);
			if (Far < 165.0 && M.Met < 3.6f) { LookTo = HeadP; Act.Smile = 0.55f; Act.Brow = 0.35f; }
		}
		if (bAlarm) { Act.Brow = FMath::Min(Act.Brow, -0.35f); Act.Smile = 0.f; }

		TossAct(k, Act, LookTo);
		const bool bSee = !Unseen(M.P);
		B->SetActorHiddenInGame(!bSee);
		UStaticMeshComponent* C = Prop(k, D.Prop);
		if (C) { C->SetVisibility(bSee && bProp); }
		if (!bSee) { M.Owed = 0.f; continue; }
		// Uzaktaki beden iki karede bir çözülür.
		M.Owed += Dt;
		if (FVector::Dist(HeadP, M.P) > 480.0 && ((GFrameCounter + k) & 1)) { continue; }
		B->Place(Room, M.P, M.Q);
		B->Step(M.Owed, Room.TransformPosition(LookTo), bSpeak, Life ? Life->Mouth() : FVector2D::ZeroVector, Act);
		M.Owed = 0.f;
		if (M.bThere && M.Since > 2.5f) { M.Miss = FMath::Max(B->Miss(0) * Act.Use[0], B->Miss(1) * Act.Use[1]); }
		if (C && bProp)
		{
			const FVector H = B->Palm(D.Side), Eyes = Room.TransformPosition(HeadOf(k));
			// Okunan şeyin yüzü okuyana döner (modellerin yüzü -X); alet ve poşet elin yönünde durur.
			const FQuat Up = Room.GetRotation() * M.Q;
			FQuat F = Up;
			if (D.Move == EMove::Read || D.Move == EMove::Write) { F = FRotationMatrix::MakeFromXZ((H - Eyes).GetSafeNormal(), Up.GetUpVector()).ToQuat(); }
			C->SetWorldLocationAndRotation(H + F.GetUpVector() * (D.Move == EMove::Read ? 2.0 : 0.0), F);
			if (D.Move == EMove::Spray) { CrewBottle = FTransform(F * FRotator(0.0, 180.0, 0.0).Quaternion(), H - F.GetUpVector() * 44.0); C->SetVisibility(false); }
		}
	}
	// Oyuncu kimsenin içinden geçmez: omuz omuza kalır, hafifçe itilir.
	for (const FMind& M : Minds)
	{
		if (Unseen(M.P)) { continue; }
		const FVector Near1 = FMath::ClosestPointOnSegment(HeadP, M.P, M.P + M.Q.RotateVector(FVector(0.0, 0.0, 70.0)));
		const FVector Off = HeadP - Near1;
		const double Gap = Off.Size();
		if (Gap >= 44.0 || Gap < 0.1) { continue; }
		const FVector To = HeadP + Off / Gap * FMath::Min(44.0 - Gap, 90.0 * Dt);
		if (Free(To)) { HeadP = To; }
		HeadV -= Off / Gap * FMath::Min(0.0, FVector::DotProduct(HeadV, Off / Gap));
	}
	// Ölçüm: iki beden arası en küçük uzaklık.
	for (int32 a = 0; a < Minds.Num(); ++a) { for (int32 b = a + 1; b < Minds.Num(); ++b) { Closest = FMath::Min(Closest, static_cast<float>(FVector::Dist(Minds[a].P, Minds[b].P))); } }
}

UStaticMeshComponent* AA9ItvOrbit::Prop(int32 K, const TCHAR* Name)
{
	while (Props.Num() <= K) { Props.Add(nullptr); PropName.Add(FString()); }
	const FString Want = Name ? Name : TEXT("");
	if (PropName[K] == Want) { return Props[K]; }
	PropName[K] = Want;
	if (Props[K]) { Props[K]->DestroyComponent(); Props[K] = nullptr; }
	if (Want.IsEmpty()) { return nullptr; }
	const bool bPlain = Want.StartsWith(TEXT("#"));
	UStaticMeshComponent* C = Put(bPlain ? TEXT("/Engine/BasicShapes/Cube") : *FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_%s"), *Want), Root, FTransform::Identity);
	if (!C) { return nullptr; }
	C->SetCastShadow(false);
	C->SetLightingChannels(false, true, false);
	if (bPlain)
	{
		// Bez: tulumun kumaş malzemesi, düz beyaz dokuyla.
		C->SetWorldScale3D(FVector(0.15, 0.12, 0.008));
		if (UMaterialInterface* X = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Crew/Materials/M_MH_Kumas.M_MH_Kumas"), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			UMaterialInstanceDynamic* I = UMaterialInstanceDynamic::Create(X, this);
			I->SetTextureParameterValue(TEXT("BC"), LoadObject<UTexture>(nullptr, TEXT("/Engine/EngineResources/WhiteSquareTexture.WhiteSquareTexture")));
			I->SetTextureParameterValue(TEXT("N"), LoadObject<UTexture>(nullptr, TEXT("/Game/Aether9/Crew/Textures/T_MH_Duz_N.T_MH_Duz_N")));
			C->SetMaterial(0, I);
		}
	}
	else { for (int32 m = 0; m < C->GetNumMaterials(); ++m) { if (UMaterialInstanceDynamic* X = C->CreateDynamicMaterialInstance(m)) { X->SetScalarParameterValue(TEXT("Guc"), 1.f); } } }
	Props[K] = C;
	return C;
}

FString AA9ItvOrbit::LifeText() const
{
	FString Q = FString::Printf(TEXT("saat %.1f, en yakın iki beden %.0f cm"), Hour24(ShipHour()), Closest);
	for (int32 k = 0; k < Minds.Num(); ++k)
	{
		const FMind& M = Minds[k];
		Q += FString::Printf(TEXT(" | %02d %s %s %s yer %s el açığı %.0f çarpma %d/%d bekleme %.0f%s"), M.Id, *M.Posts, DeedName(M.Deed), M.bThere ? TEXT("çalışıyor") : TEXT("yolda"), *M.P.ToCompactString(), M.Miss, M.Clips, M.Frames, M.Stuck, Unseen(M.P) ? TEXT(" görünmez") : TEXT(""));
	}
	return Q;
}

/** Sınama: kişi, iş adı. Boş ad: kendi seçsin. */
void AA9ItvOrbit::TestDeed(int32 K, const FString& Id, bool bAtOnce)
{
	if (!Minds.IsValidIndex(K)) { return; }
	const int32 I = Deeds().IndexOfByPredicate([&Id](const FDeed& X) { return Id == X.Id; });
	if (I >= 0) { GiveDeed(K, I, bAtOnce); Minds[K].Left = 600.f; } else { Minds[K].Left = 0.f; }
}

bool AA9ItvOrbit::LifeTest(FString& Out)
{
	// Her saat en az bir kişi uyanık; herkes günde 7-9 saat uyur, üç kez yer; her mesleğin en az üç işi var; işlerin yerleri çarpışmaz.
	bool bOk = true;
	for (int32 N = 2; N <= 4; ++N)
	{
		for (int32 Day = 0; Day < 21; Day += 7)
		{
			TArray<int32> Slept, Ate;
			Slept.Init(0, N);
			Ate.Init(0, N);
			for (int32 Q = 0; Q < 96; ++Q)
			{
				int32 Up = 0;
				for (int32 K = 0; K < N; ++K) { const uint8 W = Phase(K, N, Day * 24.0 + Q * 0.25); Up += W != Rest; Slept[K] += W == Rest; Ate[K] += W == Meal; }
				bOk = bOk && Up > 0;
			}
			for (int32 K = 0; K < N; ++K) { bOk = bOk && Slept[K] == 32 && Ate[K] == 12; }
		}
	}
	const FString All(TEXT("CLEDSO"));
	int32 Least = 99, Bad = 0;
	for (int32 c = 0; c < All.Len(); ++c)
	{
		int32 Own1 = 0;
		for (const FDeed& X : Deeds()) { int32 At; Own1 += (X.When & Work) && FString(X.Posts).FindChar(All[c], At); }
		Least = FMath::Min(Least, Own1);
	}
	for (const FDeed& X : Deeds()) { if (X.Move != EMove::Sleep && !X.bSeat && !Free(X.P)) { ++Bad; Out += FString(X.Id) + TEXT(" "); } }
	Out += FString::Printf(TEXT("%d iş, meslek başına en az %d, yeri dar %d"), Deeds().Num(), Least, Bad);
	return bOk && Least >= 3 && Bad == 0;
}
