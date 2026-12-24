// A9MarsSite.cpp

#include "Autonomy/A9MarsSite.h"

namespace
{
	using namespace A9MarsSite;
	struct FMarsKind { const TCHAR* Name; float DrawPerHour; float ChargeHours; float LifeHours; };
	/** Şarj payı / çalışma saati, dolum süresi, parçanın ömrü (çalışma saati). Oyun değerleri. */
	const FMarsKind Kinds[Count] = {
		{ TEXT("Excavator"), 0.12f, 4.f, 260.f }, { TEXT("Hauler"), 0.10f, 3.f, 150.f }, { TEXT("Processing plant"), 0.f, 0.f, 900.f }, { TEXT("Drone DRN-02"), 2.0f, 6.f, 60.f }, { TEXT("Service rover"), 0.08f, 4.f, 2500.f } };
	double MarsHash(int64 K) { const double X = FMath::Sin(static_cast<double>(K) * 12.9898 + 4.1414) * 43758.5453; return X - FMath::FloorToDouble(X); }
	constexpr double SlotH = 1700.0;           // yaklaşık 69 sol: bölgesel fırtına aralığı
}

const TCHAR* A9MarsSite::Name(int32 K) { return Kinds[FMath::Clamp(K, 0, Count - 1)].Name; }

const TCHAR* A9MarsSite::StateText(uint8 S)
{
	static const TCHAR* T[] = { TEXT("Waiting"), TEXT("Working"), TEXT("Charging"), TEXT("Sheltering from dust"), TEXT("Broken, waits for service"), TEXT("Being repaired"), TEXT("Stopped by you") };
	return T[FMath::Min<int32>(S, 6)];
}

void A9MarsSite::Init(FA9MarsSiteRecord& R) { while (R.Machines.Num() < Count) { R.Machines.AddDefaulted(); } }

float A9MarsSite::TauAt(double Hours)
{
	const int64 K = static_cast<int64>(FMath::FloorToDouble(Hours / SlotH));
	const double Start = (static_cast<double>(K) + 0.25 + 0.5 * MarsHash(K * 3 + 1)) * SlotH, Long = 120.0 + 240.0 * MarsHash(K * 3 + 2), T = Hours - Start;
	const double Peak = 2.0 + 3.0 * MarsHash(K * 3 + 3);
	double Tau = 0.5 + 0.12 * FMath::Sin(Hours / 310.0);
	// Hızlı kalkar, yavaş çöker.
	if (T > -18.0 && T < Long) { Tau += Peak * FMath::Clamp((T + 18.0) / 18.0, 0.0, 1.0) * FMath::Exp(-FMath::Max(0.0, T) / (Long * 0.35)); }
	return static_cast<float>(Tau);
}

double A9MarsSite::FrontKm(double Hours, double* Heading)
{
	// Cephe saniyede 10 m ilerler ve toz artmaya başladığı anda (doruktan 18 saat önce) sahaya varır.
	const int64 K = static_cast<int64>(FMath::FloorToDouble(Hours / SlotH));
	const double Start = (static_cast<double>(K) + 0.25 + 0.5 * MarsHash(K * 3 + 1)) * SlotH, Km = (Start - 18.0 - Hours) * 36.0;
	if (Heading) { *Heading = 360.0 * MarsHash(K * 7 + 5); }
	return Km > 0.0 && FrontHeight(Km) > 0.0 ? Km : -1.0;
}

double A9MarsSite::FrontHeight(double Km) { return FMath::Atan((8.0 - Km * Km / (2.0 * 3390.0)) / FMath::Max(Km, 4.0)); }

float A9MarsSite::PowerMade(const FA9MarsSiteRecord& R)
{
	// Güneş: sol 24,66 saat. Havadaki toz doğrudan ışığı keser, saçılan ışık bir bölümünü geri getirir.
	const double Sol = R.Hours / 24.66, High = FMath::Sin((Sol - FMath::FloorToDouble(Sol)) * 6.283185307 - 1.570796327);
	return ReactorKw + ArrayKw * static_cast<float>(FMath::Max(0.0, High) * FMath::Exp(-0.35 * FMath::Max(0.0, static_cast<double>(R.Tau) - 0.5))) * (1.f - R.PanelDust);
}

void A9MarsSite::Tick(FA9MarsSiteRecord& R, float Hours, TArray<FString>& Out)
{
	if (!R.bActive) { return; }
	Init(R);
	while (Hours > 0.f)
	{
		const float H = FMath::Min(Hours, 0.25f);
		Hours -= H;
		R.Hours += static_cast<double>(H);
		R.Tau = TauAt(R.Hours);
		if (!R.bStorm && R.Tau > 1.4f) { R.bStorm = true; ++R.Storms; Out.Add(TEXT("Mars: dust storm. The drone and the vehicles go to shelter")); }
		else if (R.bStorm && R.Tau < 1.0f) { R.bStorm = false; Out.Add(TEXT("Mars: the storm is over. The machines go back to work")); }
		const bool bSeen = FrontKm(R.Hours) > 0.0;
		if (bSeen && !R.bFront) { Out.Add(TEXT("Mars: a dust front is on the horizon. It arrives in about six hours")); }
		R.bFront = bSeen;
		R.PanelDust = FMath::Clamp(R.PanelDust + (0.00008f + 0.0006f * FMath::Max(0.f, R.Tau - 0.7f)) * H, 0.f, 0.7f);
		// Kalkış aracı: sahanın ilk ayından sonra yola çıkar; yerdeki tesisi, sahanın harcamadığı güçle çalışır.
		if (R.Ascent.State == 0 && R.Hours > 720.0) { A9Ascent::Send(R.Ascent); Out.Add(TEXT("Mars: the ascent vehicle is on its way. It will wait there for the crew")); }
		if (const FString Told = A9Ascent::Tick(R.Ascent, H, FMath::Max(0.f, PowerMade(R) - 15.f)); !Told.IsEmpty()) { Out.Add(TEXT("Mars: ") + Told); }
		if (R.Supply >= 0.f)
		{
			R.Supply -= H;
			if (R.Supply <= 0.f) { R.Supply = -1.f; R.Parts += 6.f; Out.Add(TEXT("Mars: six spare parts have landed")); }
		}
		else if (R.Parts < 3.f) { R.Supply = SupplyHours; Out.Add(TEXT("Mars: spare parts run low. Six are on the way, 210 days")); }
		float Kw = PowerMade(R), Used = 3.f;                         // telsiz, ısıtma
		FA9MarsMachine* M = R.Machines.GetData();
		// ---- makinelerin kendi kararı
		for (int32 K = 0; K < Count; ++K)
		{
			FA9MarsMachine& X = M[K];
			if (X.bStopped) { X.State = Stopped; continue; }
			if (R.Away & (1 << K)) { X.State = Idle; continue; }
			if (X.State == Stopped) { X.State = Idle; X.Left = 0.f; }
			if (X.State == Broken || X.State == Mended) { continue; }
			if (K == Drone) { X.Load = FMath::Max(0.f, X.Load - H); }      // iki uçuş arası, saat
			const bool bWheels = K != Plant;
			if (bWheels && R.bStorm && K != Mender) { if (X.State != Sheltering) { X.State = Sheltering; X.Left = 0.f; } }
			else if (X.State == Sheltering) { X.State = Idle; }
			if (bWheels && (X.State == Charging || (X.State == Idle && X.Charge < (K == Drone ? 0.95f : 0.7f)) || (X.State == Sheltering && X.Charge < 1.f)))
			{
				if (X.State != Sheltering) { X.State = Charging; }
				if (R.BatteryKwh > 20.f || Kw > Used + 8.f) { X.Charge = FMath::Min(1.f, X.Charge + H / Kinds[K].ChargeHours); Used += 6.f; }
				if (X.Charge >= 1.f && X.State == Charging) { X.State = Idle; }
				continue;
			}
			if (X.State == Sheltering) { continue; }
			// iş seç
			if (X.State == Idle)
			{
				if (K == Digger && R.PitT < 12.f) { X.State = Working; X.Left = 4.f; }
				else if (K == Hauler && R.PitT >= HaulT && R.HopperT < (R.Away & (1 << Plant) ? 60.f : 20.f)) { X.State = Working; X.Left = 0.75f; X.Load = HaulT; R.PitT -= HaulT; }
				else if (K == Plant && R.HopperT > 0.5f && (R.BatteryKwh > 60.f || Kw > PlantKw + 8.f)) { X.State = Working; X.Left = 6.f; }
				else if (K == Drone && X.Charge > 0.95f && X.Load <= 0.f) { X.State = Working; X.Left = 0.25f; }
				else if (K == Mender)
				{
					// En ağır iş önce: bozulan makine, sonra tozlu paneller.
					for (int32 J = 0; J < Count && X.State == Idle; ++J) { if (M[J].State == Broken && J != Mender && R.Parts >= 1.f) { M[J].State = Mended; X.State = Working; X.Left = 8.f; X.Load = static_cast<float>(J + 1); Out.Add(FString::Printf(TEXT("Mars: the service rover starts on the %s"), Name(J))); } }
					if (X.State == Idle && R.PanelDust > 0.25f && !R.bStorm) { X.State = Working; X.Left = 5.f; X.Load = 0.f; }
				}
			}
			if (X.State != Working) { continue; }
			// ---- iş: sonucu yığınlarda ve depolarda görülür
			X.Left -= H;
			X.Hours += H;
			X.Charge = FMath::Max(0.f, X.Charge - Kinds[K].DrawPerHour * H);
			X.Wear += H / Kinds[K].LifeHours * (1.f + 0.6f * FMath::Max(0.f, R.Tau - 0.6f));
			if (K == Digger) { R.PitT += DigTph * H * R.Together; R.DugT += DigTph * H * R.Together; }
			if (K == Plant)
			{
				const float T = FMath::Min(PlantTph * H * R.Together, R.HopperT);
				Used += PlantKw;
				R.HopperT -= T; R.DoneT += T; R.WaterKg += T * 1000.f * WaterShare;
				if (R.HopperT <= 0.01f || (R.BatteryKwh < 15.f && Kw < Used)) { X.Left = 0.f; }
			}
			if (X.Left <= 0.f)
			{
				X.State = Idle;
				if (K == Hauler) { R.HopperT += X.Load; X.Load = 0.f; }
				if (K == Drone) { X.Load = 48.f; ++R.Flights; R.Science += 0.4f; }
				if (K == Mender)
				{
					const int32 J = static_cast<int32>(X.Load) - 1;
					if (J >= 0) { R.Parts -= 1.f; ++R.Repairs; M[J].Wear = 0.f; M[J].State = Idle; M[J].Left = 0.f; Out.Add(FString::Printf(TEXT("Mars: the %s works again"), Name(J))); }
					else { R.PanelDust = 0.03f; }
					X.Load = 0.f;
				}
			}
			if (X.Wear >= 1.f && K != Mender)
			{
				if (K == Hauler && X.Load > 0.f) { R.PitT += X.Load; X.Load = 0.f; }
				X.State = Broken; X.Left = 0.f;
				Out.Add(FString::Printf(TEXT("Mars: the %s has stopped. It asks for service"), Name(K)));
			}
			X.Wear = FMath::Min(X.Wear, 1.f);
		}
		R.BatteryKwh = FMath::Clamp(R.BatteryKwh + (Kw - Used) * H, 0.f, BatteryMax);
	}
}

bool A9MarsSite::SelfTest(FString& Out)
{
	// 400 gün kendi başına: kazı, taşıma, su, fırtına, arıza ve onarım; toprak kaybolmaz.
	FA9MarsSiteRecord R;
	R.bActive = true;
	TArray<FString> E;
	bool bOk = true, bShelter = true;
	float Low = BatteryMax;
	for (int32 i = 0; i < 9600; ++i)
	{
		Tick(R, 1.f, E);
		Low = FMath::Min(Low, R.BatteryKwh);
		if (R.bStorm) { bShelter &= R.Machines[Drone].State == Sheltering || R.Machines[Drone].State == Broken || R.Machines[Drone].State == Mended; }
	}
	const float Moving = R.Machines[Hauler].State == Working ? R.Machines[Hauler].Load : 0.f, Gap = R.DugT - R.PitT - R.HopperT - R.DoneT - Moving;
	bOk &= R.DugT > 200.f && R.WaterKg > 3000.f && R.Storms >= 2 && R.Repairs >= 3 && R.Flights > 20 && FMath::Abs(Gap) < 0.5f && bShelter && R.Parts >= 0.f && R.Supply < SupplyHours;
	// Her fırtınadan önce cephe ufukta görünür; vardığında hava hâlâ duru.
	double Seen = -1.0;
	int32 Fronts = 0;
	for (double H = 0.0; H < 9600.0; H += 0.25)
	{
		const bool bNow = FrontKm(H) > 0.0;
		if (bNow && Seen < 0.0) { Seen = H; }
		else if (!bNow && Seen >= 0.0) { ++Fronts; bOk &= H - Seen > 4.0 && H - Seen < 9.0 && TauAt(H) < 0.8f && TauAt(H + 14.0) > 1.4f; Seen = -1.0; }
	}
	bOk &= Fronts >= 5;
	// Durdurulan makine çalışmaz, ötekiler çalışır.
	FA9MarsSiteRecord S;
	S.bActive = true;
	Init(S);
	S.Machines[Digger].bStopped = true;
	for (int32 i = 0; i < 200; ++i) { Tick(S, 1.f, E); }
	bOk &= S.DugT == 0.f && S.Machines[Digger].State == Stopped;
	S.Machines[Digger].bStopped = false;
	for (int32 i = 0; i < 48; ++i) { Tick(S, 1.f, E); }
	bOk &= S.DugT > 5.f;
	Out = FString::Printf(TEXT("400 gün: kazılan %.0f t, su %.0f kg, fırtına %d, onarım %d, uçuş %d, toprak farkı %.2f t, akü en az %.0f kWh, parça %.0f"), R.DugT, R.WaterKg, R.Storms, R.Repairs, R.Flights, Gap, Low, R.Parts);
	return bOk;
}
