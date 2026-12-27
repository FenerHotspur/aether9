// A9MaySim.h : MAY yakıt şirketinin beyni (sahibin isteği, 27 Aralık 2026 12:41). Motordan bağımsız (yalnız <cmath>); sınama: Tools/a9_may_sirket_test.cpp.
// Üç garaj, üç tanker. Her garajın kendi kasası, stoğu, şoförü ve anlaşmaları vardır. Müşterinin deposu gerçekten azalır, sipariş verir, garajlar fiyat verir, ucuz olan alır.
// Tanker yolu gerçekten gider: konumu dışarıdan okunur, oyuncu yakınsa görünür, uzaksa yalnız hesaplanır; ikisi aynı kamyondur. Rastgele sayı yoktur: aynı başlangıç aynı günü verir.
// Eksen: tünel ekseni, metre, sağ elli. Yön: derece, 0 = +X, 90 = +Y. Yol, arka dingilin geçtiği çizgidir (kavisi direksiyon açısını verir).
// Sadeleştirmeler: Kamyon gerçek saniyede yürür, tüketim ve defter 12 kat hızlı akar (şirketin bir günü 2 saat). Bir seferde tek cins yakıt. Fiyatlar 1969 ABD düzeyine göre yuvarlanmıştır: Documentation/MAY_SIRKETI.md.
#pragma once
#include <cmath>

namespace A9MayCo
{
	constexpr double Pi = 3.14159265358979, Lane = 1.95, MainX = 47.25, Base = 4.48, Swing = 7.0, Clock = 12.0, Load = 5300.0, Gal = 3.785;
	constexpr double RoundY = 184.0, FarmY = 2294.5;      // iki dönüş yeri: üssün kavşağı, çiftliğin avlusu
	enum EFuel : int { Gasoline, Diesel, Jet, Rocket, FuelCount };
	constexpr int Depots = 3, Clients = 9;

	inline double Min(double A, double B) { return A < B ? A : B; }
	inline double Max(double A, double B) { return A > B ? A : B; }
	inline double Turn180(double D) { while (D > 180.0) { D -= 360.0; } while (D < -180.0) { D += 360.0; } return D; }
	struct FPose { double X = 0.0, Y = 0.0, Yaw = 0.0; };      // arka dingil

	// ---------------------------------------------------------------- yol
	/** Parça: boy, kavis (sola artı), vites (-1 geri), hız sınırı m/s. */
	struct FSeg { double L = 0.0, K = 0.0; int Gear = 1; double V = 0.0; };
	constexpr int SegMost = 48;
	inline FPose Along(const FPose& P, const FSeg& S, double D)
	{
		FPose O = P; const double A = P.Yaw * Pi / 180.0, G = S.Gear * D;
		if (std::fabs(S.K) < 1e-9) { O.X += G * std::cos(A); O.Y += G * std::sin(A); return O; }
		const double B = A + S.K * G;
		O.X += (std::sin(B) - std::sin(A)) / S.K; O.Y -= (std::cos(B) - std::cos(A)) / S.K; O.Yaw = Turn180(B * 180.0 / Pi);
		return O;
	}
	struct FPath
	{
		FPose From, End; FSeg Seg[SegMost]; int N = 0; double Len = 0.0; bool bBad = false;
		void Start(const FPose& P) { From = End = P; N = 0; Len = 0.0; bBad = false; }
		void Add(double L, double K, int Gear, double V)
		{
			if (L < 1e-6) { if (L < -0.02) { bBad = true; } return; }
			if (N && std::fabs(K) < 1e-9 && std::fabs(Seg[N - 1].K) < 1e-9 && Seg[N - 1].Gear == Gear && Seg[N - 1].V == V) { Seg[N - 1].L += L; }
			else if (N >= SegMost) { bBad = true; return; }
			else { Seg[N].L = L; Seg[N].K = K; Seg[N].Gear = Gear; Seg[N].V = V; ++N; }
			Len += L; const FSeg S = { L, K, Gear, V }; End = Along(End, S, L);
		}
		void Arc(double R, double Deg, bool bLeft, int Gear = 1, double V = 4.2) { Add(R * Deg * Pi / 180.0, (bLeft ? 1.0 : -1.0) * Gear / R, Gear, V); }
		/** Yana kayma: iki eşit yay. */
		void Shift(double Aside, double R, double V) { const double Deg = std::acos(1.0 - std::fabs(Aside) / (2.0 * R)) * 180.0 / Pi; Arc(R, Deg, Aside > 0.0, 1, V); Arc(R, Deg, Aside < 0.0, 1, V); }
		static double ShiftLen(double Aside, double R) { const double C = 1.0 - std::fabs(Aside) / (2.0 * R); return 2.0 * R * std::sqrt(1.0 - C * C); }
		FPose At(double S, double* K = nullptr, int* Which = nullptr) const
		{
			FPose P = From; int i = 0;
			for (; i < N && S > Seg[i].L; ++i) { S -= Seg[i].L; P = Along(P, Seg[i], Seg[i].L); }
			if (Which) { *Which = i; }
			if (i >= N) { if (K) { *K = 0.0; } return End; }
			if (K) { *K = Seg[i].K; }
			return Along(P, Seg[i], S < 0.0 ? 0.0 : S);
		}
	};
	/** Yolun hızı: kasabada 25, kırda 45, üste 20 mil. */
	inline double LimitAt(double Y) { return Y < 192.0 ? 8.9 : Y < 640.0 ? 11.1 : 19.0; }

	enum ELane : int { South, North, East, Down, West, AirIn, AirOut };
	enum EStop : int { Bay, Kerb, AirBay, Yard };
	/** Duruş yeri. Bay: ana yoldan geri geri girilen cep (Along = Y, Side +1 batı). Kerb: üssün halkasında yol kenarı. AirBay: havaalanı yolundaki cep. Yard: çiftliğin avlusu. In: cebin yol ortasından arka dingile derinliği. */
	struct FStop { EStop Kind; ELane On; double Along, Side, In; };

	constexpr double RowE = -1.10, ColD = 97.30, RowW = -47.50, AirRow = 127.5, AirX = 112.0;
	namespace Plan
	{
		constexpr double Rnd = 5.05, RndR = 12.0;
		/** Güneye ya da kuzeye Y'ye kadar; kavşaktan geçerken göbeğin sağından dolaşır. */
		inline void Main(FPath& P, double To)
		{
			const double Way = P.End.Yaw < 0.0 ? -1.0 : 1.0, Half = FPath::ShiftLen(Rnd, RndR);
			const double In = RoundY - Way * Half, Out = RoundY + Way * Half;
			auto Go = [&](double Y)      // hız sınırı bölge bölge
			{
				static const double Mark[2] = { 192.0, 640.0 };
				for (int k = 0; k < 2; ++k) { const double M = Way > 0.0 ? Mark[k] : Mark[1 - k]; if ((M - P.End.Y) * Way > 0.0 && (Y - M) * Way > 0.0) { P.Add((M - P.End.Y) * Way, 0.0, 1, LimitAt(P.End.Y + Way * 0.1)); } }
				P.Add((Y - P.End.Y) * Way, 0.0, 1, LimitAt(P.End.Y + Way * 0.1));
			};
			if ((In - P.End.Y) * Way >= -0.01 && (To - Out) * Way >= -0.01) { Go(In); P.Shift(-Rnd, RndR, 5.0); P.Shift(Rnd, RndR, 5.0); }
			else if ((Out - P.End.Y) * Way > 0.01 && (To - In) * Way > 0.01) { P.bBad = true; return; }      // kavşağın içinde ne durulur ne başlanır
			Go(To);
		}
		/** Göbeğin çevresinden geri dönüş: 7 m'lik yarım daire, sola. */
		inline void Around(FPath& P, double Y)
		{
			const double Way = P.End.Yaw < 0.0 ? -1.0 : 1.0, Half = FPath::ShiftLen(Rnd, RndR);
			Main(P, Y - Way * Half); P.Shift(-Rnd, RndR, 5.0); P.Arc(Swing, 180.0, true); P.Shift(-Rnd * -1.0, RndR, 5.0);
		}
		inline void Straight(FPath& P, double D, double V) { P.Add(D, 0.0, 1, V); }
	}

	/** Hedefe giriş; şerit ve yer uygunsa yolu tamamlar. */
	inline bool Enter(FPath& P, ELane Now, const FStop& G)
	{
		if (G.Kind == Bay && (Now == South || Now == North))
		{
			const double Way = Now == South ? -1.0 : 1.0, X = MainX + (Now == South ? -Lane : Lane);
			if ((G.Along + Way * Swing - P.End.Y) * Way < 0.0) { return false; }
			Plan::Main(P, G.Along + Way * Swing); if (P.bBad) { return false; }
			// Arka taraf cebe döner: kuyruk batıya gidecekse burun doğuya bakar.
			const bool bWest = G.Side > 0.0, bLeft = (Now == South) == bWest;      // geri giderken gövdenin döndüğü yan
			P.Arc(Swing, 90.0, bLeft ? true : false, -1, 1.7);
			const double Deep = std::fabs((MainX - G.Side * G.In) - P.End.X); (void)X;
			P.Add(Deep, 0.0, -1, 1.4);
			return !P.bBad && std::fabs(P.End.Y - G.Along) < 0.05;
		}
		if (G.Kind == Yard && Now == North)      // avlunun ortasında dönüş başlamadan durur
		{
			if (P.End.Y > G.Along) { return false; }
			Plan::Main(P, G.Along); return !P.bBad;
		}
		if (G.Kind == Kerb && Now == G.On)
		{
			const double D = Now == Down ? P.End.Y - G.Along : Now == West ? P.End.X - G.Along : -1.0;
			if (D < 0.0) { return false; }
			Plan::Straight(P, D, 6.0); return !P.bBad;
		}
		if (G.Kind == AirBay && Now == AirIn)
		{
			Plan::Straight(P, G.Along + Swing - P.End.X, 6.0); P.Arc(Swing, 90.0, true, -1, 1.7); P.Add(P.End.Y - (AirRow - G.In), 0.0, -1, 1.4);
			return !P.bBad;
		}
		return false;
	}

	/** Duruş yerinden çıkış: Way +1 kuzeye, -1 güneye. */
	inline bool Leave(FPath& P, const FStop& F, int Way, ELane& Now)
	{
		if (F.Kind == Bay)
		{
			const bool bWest = F.Side > 0.0; Now = Way > 0 ? North : South;
			const double X = MainX + (Way > 0 ? Lane : -Lane);
			P.Add(std::fabs(X - P.End.X) - Swing, 0.0, 1, 2.8); P.Arc(Swing, 90.0, bWest == (Way > 0), 1, 3.2);
			return !P.bBad;
		}
		if (F.Kind == AirBay) { if (Way > 0) { return false; } Now = AirOut; P.Add(AirRow + 1.9 - P.End.Y - Swing, 0.0, 1, 2.8); P.Arc(Swing, 90.0, true, 1, 3.2); return !P.bBad; }
		if (F.Kind == Yard) { if (Way > 0) { return false; } Now = South; Plan::Around(P, FarmY); return !P.bBad; }
		if (Way > 0) { return false; }
		Now = F.On; return true;
	}

	inline void Seek(const FPath& P, ELane Now, const FStop& G, int Deep, FPath& Best)
	{
		if (P.bBad || (Best.N && P.Len >= Best.Len)) { return; }
		{ FPath T = P; if (Enter(T, Now, G) && (!Best.N || T.Len < Best.Len)) { Best = T; } }
		if (Deep <= 0) { return; }
		const double Half = FPath::ShiftLen(Plan::Rnd, Plan::RndR);
		if (Now == South)
		{
			if (P.End.Y > RoundY + Half) { FPath T = P; Plan::Around(T, RoundY); Seek(T, North, G, Deep - 1, Best); }
			if (P.End.Y > AirRow + 8.0) { FPath T = P; Plan::Main(T, AirRow - 1.9 + 8.0); T.Arc(8.0, 90.0, true); Seek(T, AirIn, G, Deep - 1, Best); }
			if (P.End.Y > RowE + 8.0) { FPath T = P; Plan::Main(T, RowE + 8.0); T.Arc(8.0, 90.0, true); Seek(T, East, G, Deep - 1, Best); }
		}
		else if (Now == North)
		{
			if (P.End.Y < FarmY - Half) { FPath T = P; Plan::Around(T, FarmY); Seek(T, South, G, Deep - 1, Best); }
			if (P.End.Y < AirRow - 9.0) { FPath T = P; Plan::Main(T, AirRow - 1.9 - Swing); T.Arc(Swing, 90.0, false); Seek(T, AirIn, G, Deep - 1, Best); }
			if (P.End.Y < RowE - Swing) { FPath T = P; Plan::Main(T, RowE - Swing); T.Arc(Swing, 90.0, false); Seek(T, East, G, Deep - 1, Best); }
		}
		else if (Now == East) { FPath T = P; Plan::Straight(T, ColD - Swing - T.End.X, 8.0); T.Arc(Swing, 90.0, false); Seek(T, Down, G, Deep - 1, Best); }
		else if (Now == Down) { FPath T = P; Plan::Straight(T, T.End.Y - (RowW + Swing), 6.0); T.Arc(Swing, 90.0, false); Seek(T, West, G, Deep - 1, Best); }
		else if (Now == West) { FPath T = P; Plan::Straight(T, T.End.X - (MainX + Lane + Swing), 6.0); T.Arc(Swing, 90.0, false); Seek(T, North, G, Deep - 1, Best); }
		else if (Now == AirOut)
		{
			{ FPath T = P; Plan::Straight(T, T.End.X - (MainX + Lane + Swing), 6.0); T.Arc(Swing, 90.0, false); Seek(T, North, G, Deep - 1, Best); }
			{ FPath T = P; Plan::Straight(T, T.End.X - (MainX - Lane + 8.0), 6.0); T.Arc(8.0, 90.0, true); Seek(T, South, G, Deep - 1, Best); }
		}
	}
	/** En kısa yol; bulunamazsa N = 0. */
	inline FPath Route(const FPose& At, const FStop& F, const FStop& G)
	{
		FPath Best;
		for (int Way = 1; Way >= -1; Way -= 2) { FPath P; P.Start(At); ELane Now = South; if (Leave(P, F, Way, Now)) { Seek(P, Now, G, 6, Best); } }
		return Best;
	}
	/** Yolda bırakılmış kamyon: şeride en yakın yerden başlar. */
	inline FPath RouteFrom(const FPose& At, const FStop& G)
	{
		FPath P, Best; FPose L = At; ELane Now;
		if (std::fabs(At.X - MainX) < 14.0 && At.Y > -30.0) { Now = At.Yaw < 0.0 ? South : North; L.X = MainX + (Now == South ? -Lane : Lane); L.Yaw = Now == South ? -90.0 : 90.0; }
		else if (std::fabs(At.Y - AirRow) < 12.0 && At.X > MainX) { Now = std::fabs(At.Yaw) < 90.0 ? AirIn : AirOut; L.Y = AirRow + (Now == AirIn ? -1.9 : 1.9); L.Yaw = Now == AirIn ? 0.0 : 180.0; }
		else if (At.X > MainX && std::fabs(At.Y - RowE) < 9.0) { Now = East; L.Y = RowE; L.Yaw = 0.0; }
		else if (std::fabs(At.X - ColD) < 9.0 && At.Y < 0.0) { Now = Down; L.X = ColD; L.Yaw = -90.0; }
		else if (std::fabs(At.Y - RowW) < 9.0) { Now = West; L.Y = RowW; L.Yaw = 180.0; }
		else { return Best; }
		P.Start(L); Seek(P, Now, G, 6, Best);
		return Best;
	}

	// ---------------------------------------------------------------- şirket
	struct FClientSpec { const char* Name; EFuel Fuel; double Full, Day; bool bState; FStop Stop; double PortX, PortY; };      // depo L, günlük tüketim L, devlet mi, dolum ağzı
	inline const FClientSpec& Client(int i)
	{
		static const FClientSpec C[Clients] = {
			{ "Halcyon filling station", Gasoline, 22000.0, 12500.0, false, { Bay, South, 413.0, -1.0, 11.6 }, 62.2, 409.0 },
			{ "Halcyon clinic", Diesel, 9000.0, 2600.0, true, { Bay, South, 507.5, -1.0, 11.4 }, 61.6, 510.6 },
			{ "Halcyon fire house", Gasoline, 8000.0, 1500.0, true, { Bay, South, 527.5, -1.0, 11.4 }, 60.4, 530.8 },
			{ "Future City builders", Diesel, 12000.0, 5200.0, false, { Bay, South, 1432.5, 1.0, 14.0 }, 36.4, 1437.6 },
			{ "Marlow farm", Diesel, 6500.0, 500.0, false, { Yard, North, 2279.6, 0.0, 0.0 }, 53.6, 2285.5 },
			{ "Cape motor pool", Gasoline, 15000.0, 6500.0, true, { Kerb, West, 80.0, 0.0, 0.0 }, 70.0, -44.2 },
			{ "Halcyon East Coast Railroad", Diesel, 30000.0, 9500.0, false, { Kerb, West, 90.0, 0.0, 0.0 }, 86.0, -53.4 },
			{ "Launch complex, fuel receipt", Rocket, 26000.0, 0.0, true, { Kerb, Down, -18.0, 0.0, 0.0 }, 93.6, -22.6 },
			{ "Cape airfield", Jet, 24000.0, 14000.0, true, { AirBay, AirIn, AirX, 0.0, 12.6 }, 107.6, 118.6 } };
		return C[i];
	}
	inline const FStop& Rack() { static const FStop S = { Kerb, Down, -33.0, 0.0, 0.0 }; return S; }      // demiryolunun dolum rampası
	constexpr double RackX = 102.6, RackY = -36.8;
	inline double DepotY(int i) { static const double Y[Depots] = { 222.5, 1036.5, 1756.5 }; return Y[i]; }
	constexpr double DoorIn = 14.0, DepotSide = 1.0;                                                      // kapı, yolun ortasından
	inline const FStop& Home(int i) { static const FStop S[Depots] = { { Bay, South, DepotY(0), DepotSide, DoorIn + 6.78 }, { Bay, South, DepotY(1), DepotSide, DoorIn + 6.78 }, { Bay, South, DepotY(2), DepotSide, DoorIn + 6.78 } }; return S[i]; }
	/** Dolar, litre başına: demiryolu rampasında toptan alış, vergisiz. Benzin 13,5 sent/galon: 1969 rafineri ortalaması 12,18 (Minerals Yearbook 1969) + tren; ötekiler tahmin (Documentation/MAY_SIRKETI.md). */
	inline double Cost(int F) { static const double C[FuelCount] = { 0.135 / Gal, 0.110 / Gal, 0.105 / Gal, 0.190 / Gal }; return C[F]; }

	enum EState : int { Idle, Drive, Fill, Pump, Unload, Service, Player, Left, StateCount };
	enum EGoal : int { ToDepot, ToRack, ToClient };
	struct FTruck
	{
		EState State = Idle; EGoal Goal = ToDepot; int Who = -1; FPose At; double S = 0.0, V = 0.0, K = 0.0, Rest = 0.0, Held = 0.0, Wait = 8.0;
		double Cargo = 0.0, Own = 150.0, Wear = 0.0, Km = 0.0, Pumped = 0.0; int Fuel = Gasoline; bool bHold = false, bOut = false; int Loads = 0; FPath Path;
		double Fix = 0.0;      // m: gerçek duruş ile çizgi arasında kalan (devralınan kamyon)
		FPose Off;
		double Pass = 0.0, PassFor = 0.0;      // m: yolda duran birinin solundan geçerken yana kayma ve geçişin kalan boyu
	};
	struct FDepot { double Cash = 4200.0, Stock[FuelCount] = { 0.0, 0.0, 0.0, 0.0 }, In = 0.0, OutFuel = 0.0, OutPay = 0.0, OutTruck = 0.0, Fixed = 0.0, DayNet = 0.0, Mark = 4200.0; int Done = 0, Late = 0; };
	struct FOrder { bool bOn = false; int Depot = -1; double Litres = 0.0, Price = 0.0, Age = 0.0; };      // Price: $/L
	struct FLine { double Hour = 0.0; int Depot = -1, Client = -1, Kind = 0; double Litres = 0.0, Money = 0.0; };      // Kind 0 teslimat, 1 alış, 2 bakım, 3 fırlatma, 4 anlaşma, 5 fırlatma ertelendi
	constexpr int LineMost = 24;
	constexpr double DepotTank = 16000.0, PumpRate = 19.0, FillRate = 25.0, OwnFull = 230.0, KmPerL = 2.1, ServiceKm = 260.0, NextLaunch = 60.0, LaunchNeeds = 21000.0;

	struct FCompany
	{
		double Hour = 6.0; FTruck Truck[Depots]; FDepot Depot[Depots]; FOrder Order[Clients]; double Stock[Clients]; double Rail = 60000.0, RailNext = 5.0, Launch = NextLaunch; int Launches = 0, Slips = 0; FLine Book[LineMost]; int Lines = 0;
		FCompany()
		{
			static const double Start[Clients] = { 0.42, 0.55, 0.62, 0.36, 0.70, 0.33, 0.48, 0.10, 0.40 };
			for (int i = 0; i < Clients; ++i) { Stock[i] = Client(i).Full * Start[i]; }
			for (int i = 0; i < Depots; ++i) { Truck[i].At = Park(i); Truck[i].Rest = 6.0 + 25.0 * i; for (int f = 0; f < FuelCount; ++f) { Depot[i].Stock[f] = f == Rocket ? 0.0 : 5300.0; } }
		}
		static FPose Park(int i) { FPose P; P.X = MainX - DepotSide * Home(i).In; P.Y = DepotY(i); P.Yaw = DepotSide > 0.0 ? 0.0 : 180.0; return P; }
		double Day() const { return std::floor(Hour / 24.0); }
		double OfDay() const { return Hour - 24.0 * Day(); }
		void Write(int D, int C, int Kind, double Litres, double Money)
		{
			if (Lines == LineMost) { for (int i = 1; i < LineMost; ++i) { Book[i - 1] = Book[i]; } --Lines; }
			Book[Lines].Hour = Hour; Book[Lines].Depot = D; Book[Lines].Client = C; Book[Lines].Kind = Kind; Book[Lines].Litres = Litres; Book[Lines].Money = Money; ++Lines;
		}
		/** Garajın verdiği litre fiyatı: alış + yol + işçilik + kâr. İhtiyaç arttıkça kâr artar, devlet işi tavanlıdır. */
		double Quote(int D, int C) const
		{
			const double Km = 2.0 * std::fabs((Client(C).Stop.Kind == Bay || Client(C).Stop.Kind == Yard ? Client(C).Stop.Along : 0.0) - DepotY(D)) / 1000.0 + 2.0;
			const double Need = 1.0 - Stock[C] / Client(C).Full, Haul = (Km * 0.22 + 13.0) / Load, Gain = (0.018 + 0.022 * Need * (Client(C).bState ? 0.6 : 1.0)) / Gal;
			return Cost(Client(C).Fuel) + Haul + Gain;
		}
		bool Busy(EGoal G, int Who) const { for (int i = 0; i < Depots; ++i) { const FTruck& T = Truck[i]; if (T.Goal == G && (G == ToRack || T.Who == Who) && T.State != Idle && T.State != Service && T.State != Unload && !(G == ToDepot)) { return true; } } return false; }

		void Demand(double H)
		{
			for (int i = 0; i < Clients; ++i)
			{
				const FClientSpec& C = Client(i); const double O = OfDay();
				const double Beat = C.Fuel == Jet || C.Stop.Kind == Kerb ? 1.0 : (O > 6.0 && O < 20.0 ? 1.5 : 0.3);      // gündüz çok, gece az; ortalaması 1
				Stock[i] = Max(Stock[i] - C.Day / 24.0 * Beat * H, 0.0);
				FOrder& Q = Order[i];
				if (Q.bOn) { Q.Age += H; continue; }
				const double Room = C.Full - Stock[i], Low = C.Fuel == Rocket ? Launch : 1e9;
				if (C.Fuel == Rocket ? (Stock[i] < LaunchNeeds && Low < 48.0) : (Stock[i] < 0.62 * C.Full && Room >= Load))
				{
					int Best = -1; double P = 1e9;
					for (int d = 0; d < Depots; ++d) { int Has = 0; for (int k = 0; k < Clients; ++k) { Has += Order[k].bOn && Order[k].Depot == d ? 1 : 0; } const double W = Quote(d, i) * (1.0 + 0.12 * Has); if (Has < 4 && W < P) { P = W; Best = d; } }
					if (Best >= 0) { Q.bOn = true; Q.Depot = Best; Q.Litres = Min(Room, Load); Q.Price = Quote(Best, i); Q.Age = 0.0; Write(Best, i, 4, Q.Litres, Q.Price * Q.Litres); }
				}
			}
			if (Hour >= RailNext) { RailNext += 8.0; Rail = Min(Rail + 38000.0, 120000.0); }      // sekiz saatte bir yük treni: 10.000 galonluk sarnıç vagonu
			Launch -= H;
			if (Launch <= 0.0)
			{
				if (Stock[7] >= LaunchNeeds) { Stock[7] -= LaunchNeeds; Launch = NextLaunch; ++Launches; Write(-1, 7, 3, LaunchNeeds, 0.0); }
				else { Launch = 12.0; ++Slips; Write(-1, 7, 5, Stock[7], 0.0); }      // yakıt yoksa fırlatma 12 saat bekler; can kaybı yoktur
			}
		}
		void Pay(double H, double Was)
		{
			for (int d = 0; d < Depots; ++d)
			{
				const double Wage = (3.40 + 2.30) * H * 9.0 / 24.0, Rent = 11.0 / 24.0 * H;      // şoför ve sahacı 9 saat; kira, sigorta
				FDepot& P = Depot[d]; P.Cash -= Wage + Rent; P.OutPay += Wage; P.Fixed += Rent;
				if (std::floor(Hour / 24.0) > std::floor(Was / 24.0)) { P.DayNet = P.Cash - P.Mark; P.Mark = P.Cash; }
			}
		}
		FStop StopOf(int i) const { const FTruck& T = Truck[i]; return T.Goal == ToDepot ? Home(i) : T.Goal == ToRack ? Rack() : Client(T.Who).Stop; }
		bool Send(int i, EGoal G, int Who)
		{
			FTruck& T = Truck[i]; const FStop From = StopOf(i); const EGoal WasG = T.Goal; const int WasW = T.Who;
			const FPose At = T.At; T.Goal = G; T.Who = Who; const FPath P = Route(At, From, StopOf(i));
			if (!P.N) { T.Goal = WasG; T.Who = WasW; return false; }
			T.Path = P; T.S = 0.0; T.V = 0.0; T.State = Drive; T.Rest = 0.0; T.Off = FPose(); T.Pass = T.PassFor = 0.0; return true;
		}
		void Dispatch(int i)
		{
			FTruck& T = Truck[i]; FDepot& D = Depot[i];
			if (T.Wear >= ServiceKm) { T.State = Service; T.Rest = 150.0; const double Bill = 64.0; D.Cash -= Bill; D.OutTruck += Bill; Write(i, -1, 2, 0.0, -Bill); return; }
			// önce elindeki işlerden en acili: deposu en boş olan, fırlatma yaklaşıyorsa o
			int Best = -1; double Worst = -1.0;
			for (int c = 0; c < Clients; ++c)
			{
				if (!Order[c].bOn || Order[c].Depot != i || Busy(ToClient, c)) { continue; }
				const double Rank = c == 7 ? 1.2 - Launch / 60.0 : 1.0 - Stock[c] / Client(c).Full + Order[c].Age / 48.0;
				if (Rank > Worst) { Worst = Rank; Best = c; }
			}
			if (Best >= 0)
			{
				const int F = Client(Best).Fuel; const double Want = Order[Best].Litres;
				if (T.Cargo > 1.0 && T.Fuel == F) { if (T.Cargo >= Want * 0.6) { Send(i, ToClient, Best); return; } }
				if (T.Cargo < 1.0 && D.Stock[F] >= Want) { T.Fuel = F; T.Pumped = 0.0; T.State = Fill; T.Rest = 0.0; T.Who = Best; return; }
				if (T.Cargo < 1.0 && !Busy(ToRack, 0) && Rail >= Load && D.Cash > Load * Cost(F)) { T.Fuel = F; Send(i, ToRack, Best); return; }
			}
			// iş yoksa en eksik yakıtı alıp gelir
			if (T.Cargo > 1.0) { T.State = Unload; T.Rest = 0.0; return; }
			int Low = -1; double Least = 0.5 * DepotTank;
			for (int f = 0; f < FuelCount; ++f) { if (f == Rocket) { continue; } if (D.Stock[f] < Least) { Least = D.Stock[f]; Low = f; } }
			if (Low >= 0 && !Busy(ToRack, 0) && Rail >= Load && D.Cash > Load * Cost(Low) + 200.0) { T.Fuel = Low; Send(i, ToRack, -1); return; }
			T.Rest = 12.0;
		}
		/** Kamyonun müşteriye verdiği litre faturalanır. */
		void Bill(int i, int C, double L)
		{
			FOrder& Q = Order[C]; const double P = (Q.bOn ? Q.Price : Quote(i, C)) * L; Depot[i].Cash += P; Depot[i].In += P;
		}
		void Finish(int i, int C) { FTruck& T = Truck[i]; if (T.Pumped < 1.0) { return; } ++T.Loads; ++Depot[i].Done; if (Order[C].bOn && Order[C].Age > 36.0) { ++Depot[i].Late; } Write(i, C, 0, T.Pumped, T.Pumped * (Order[C].bOn ? Order[C].Price : Quote(i, C))); if (Order[C].bOn && T.Pumped >= 0.6 * Order[C].Litres) { Order[C] = FOrder(); } else { Order[C].Litres = Max(Order[C].Litres - T.Pumped, 0.0); if (Order[C].Litres < 200.0) { Order[C] = FOrder(); } } T.Pumped = 0.0; }
		/** Vana açıkken bir adım; kapanması gerekiyorsa false. Oyuncu da şoför de bunu kullanır. */
		bool Give(int i, int C, double Dt)
		{
			FTruck& T = Truck[i]; if (T.Cargo <= 0.01 || T.Fuel != Client(C).Fuel || Stock[C] >= Client(C).Full - 0.01) { return false; }
			const double L = Min(Min(PumpRate * Dt, T.Cargo), Client(C).Full - Stock[C]); T.Cargo -= L; T.Pumped += L; Stock[C] += L; Bill(i, C, L); return true;
		}
		/** Rampadan alım. */
		bool Take(int i, double Dt)
		{
			FTruck& T = Truck[i]; const double L = Min(Min(FillRate * Dt, Load - T.Cargo), Rail), P = L * Cost(T.Fuel); if (L <= 0.0 || (Load - T.Cargo) < 0.01 || Depot[i].Cash < P) { return false; }
			T.Cargo += L; T.Pumped += L; Rail -= L; Depot[i].Cash -= P; Depot[i].OutFuel += P; return true;
		}
		bool DepotFill(int i, double Dt) { FTruck& T = Truck[i]; const double L = Min(Min(FillRate * Dt, Load - T.Cargo), Depot[i].Stock[T.Fuel]); if (L <= 0.0) { return false; } T.Cargo += L; Depot[i].Stock[T.Fuel] -= L; return true; }
		bool DepotEmpty(int i, double Dt) { FTruck& T = Truck[i]; const double L = Min(Min(FillRate * Dt, T.Cargo), DepotTank - Depot[i].Stock[T.Fuel]); if (L <= 0.0) { return false; } T.Cargo -= L; Depot[i].Stock[T.Fuel] += L; return true; }
		void OwnTank(int i)
		{
			FTruck& T = Truck[i]; const double L = Min(OwnFull - T.Own, Depot[i].Stock[Diesel]); if (L > 1.0) { T.Own += L; Depot[i].Stock[Diesel] -= L; Depot[i].OutTruck += L * Cost(Diesel); }
		}
		void Move(int i, double Dt)
		{
			FTruck& T = Truck[i];
			if (T.Rest > 0.0) { T.Rest -= Dt; T.V = 0.0; return; }
			int W = 0; T.Path.At(T.S, &T.K, &W);
			if (W >= T.Path.N) { Arrive(i); return; }
			// önündeki yavaş yerler: fren mesafesi 0,9 m/s2
			double Ahead = -T.S; for (int k = 0; k < W; ++k) { Ahead += T.Path.Seg[k].L; }
			double Top = T.Path.Seg[W].V; double End = Ahead + T.Path.Seg[W].L;
			for (int k = W + 1; k <= T.Path.N && End < 260.0; ++k)
			{
				const double Next = k == T.Path.N || T.Path.Seg[k].Gear != T.Path.Seg[W].Gear ? 0.0 : T.Path.Seg[k].V;
				Top = Min(Top, std::sqrt(Next * Next + 2.0 * 0.9 * Max(End - 0.02, 0.0)));
				if (Next == 0.0) { break; }
				End += T.Path.Seg[k].L;
			}
			double Want = Max(Top, 0.12);
			if (T.bHold) { T.Held += Dt; Want = 0.0; if (T.Held > T.Wait && T.Path.Seg[W].Gear > 0 && std::fabs(T.K) < 1e-9 && Ahead + T.Path.Seg[W].L > 44.0 && Clear(i)) { T.PassFor = 34.0; T.Held = 0.0; } } else { T.Held = Max(T.Held - 0.2 * Dt, 0.0); }
			T.V = T.V < Want ? Min(Want, T.V + 0.62 * Dt) : Max(Want, T.V - (T.bHold ? 3.4 : 1.1) * Dt);
			double Go = T.V * Dt; const double Left = Ahead + T.Path.Seg[W].L;
			if (Go >= Left) { Go = Left + 1e-7; if (W + 1 < T.Path.N && T.Path.Seg[W + 1].Gear != T.Path.Seg[W].Gear) { T.V = 0.0; T.Rest = 1.6; } }      // vites değişimi
			T.S += Go; T.At = T.Path.At(T.S, &T.K);
			if (T.Fix > 0.0) { T.Fix = Max(T.Fix - Go / 14.0, 0.0); const double F = T.Fix * T.Fix * (3.0 - 2.0 * T.Fix); T.At.X += T.Off.X * F; T.At.Y += T.Off.Y * F; T.At.Yaw = Turn180(T.At.Yaw + T.Off.Yaw * F); }
			if (T.PassFor > 0.0) { T.PassFor -= Go; }
			{ const double To = T.PassFor > 0.0 ? 3.35 : 0.0, Was = T.Pass; T.Pass += Max(Min(To - T.Pass, Go * 0.26), -Go * 0.26); if (T.Pass > 1e-4) { const double A = T.At.Yaw * Pi / 180.0; T.At.X -= std::sin(A) * T.Pass; T.At.Y += std::cos(A) * T.Pass; if (Go > 1e-6) { T.At.Yaw = Turn180(T.At.Yaw + std::atan((T.Pass - Was) / Go) * 180.0 / Pi); } } }
			T.Km += Go / 1000.0; T.Wear += Go / 1000.0; T.Own = Max(T.Own - Go / 1000.0 / KmPerL, 5.0);
			if (T.S >= T.Path.Len - 0.01) { Arrive(i); }
		}
		void Arrive(int i)
		{
			FTruck& T = Truck[i]; T.V = 0.0; T.K = 0.0; T.At = T.Path.End; T.Fix = 0.0; T.Rest = 7.0;      // iner, toprak kablosunu takar, hortumu bağlar
			T.State = T.Goal == ToDepot ? (T.Cargo > 1.0 ? Unload : Idle) : T.Goal == ToRack ? Fill : Pump; T.Pumped = 0.0;
			if (T.Goal == ToDepot) { OwnTank(i); T.Who = -1; }
		}
		void Work(int i, double Dt)
		{
			FTruck& T = Truck[i];
			if (T.State == Player || T.State == Left) { return; }
			if (T.State == Drive) { Move(i, Dt); return; }
			if (T.Rest > 0.0) { T.Rest -= Dt; return; }
			switch (T.State)
			{
			case Idle: Dispatch(i); break;
			case Service: T.Wear = 0.0; T.State = Idle; T.Rest = 5.0; break;
			case Fill:
				if (T.Goal == ToRack) { if (Take(i, Dt)) { return; } if (T.Pumped > 1.0) { Write(i, -1, 1, T.Pumped, -T.Pumped * Cost(T.Fuel)); T.Pumped = 0.0; } if (T.Who >= 0 && Order[T.Who].bOn && T.Cargo > 0.5 * Order[T.Who].Litres) { const int C = T.Who; if (!Busy2(i, C)) { Send(i, ToClient, C); return; } } Send(i, ToDepot, -1); }
				else { const int C = T.Who; if (T.Cargo < Min(Order[C].bOn ? Order[C].Litres : 0.0, Load) - 0.01 && DepotFill(i, Min(Dt, 1.0))) { return; } if (Order[C].bOn && T.Cargo > 0.5 * Order[C].Litres && !Busy2(i, C)) { Send(i, ToClient, C); } else { T.State = Idle; T.Who = -1; } }
				break;
			case Pump: if (Give(i, T.Who, Dt)) { return; } Finish(i, T.Who); T.Rest = 6.0; Send(i, ToDepot, -1); T.Rest = 6.0; break;
			case Unload: if (DepotEmpty(i, Dt)) { return; } T.State = Idle; T.Rest = 8.0; break;
			default: break;
			}
		}
		bool Busy2(int Me, int C) const { for (int i = 0; i < Depots; ++i) { if (i != Me && Truck[i].Goal == ToClient && Truck[i].Who == C && (Truck[i].State == Drive || Truck[i].State == Pump)) { return true; } } return false; }
		/** Sollamaya yer var mı: karşıdan 170 m içinde gelen kamyon yoksa. */
		bool Clear(int i) const
		{
			const FTruck& T = Truck[i]; const double A = T.At.Yaw * Pi / 180.0;
			for (int k = 0; k < Depots; ++k)
			{
				if (k == i || Truck[k].State != Drive) { continue; }
				const double Dx = Truck[k].At.X - T.At.X, Dy = Truck[k].At.Y - T.At.Y, F = Dx * std::cos(A) + Dy * std::sin(A), S = std::fabs(-Dx * std::sin(A) + Dy * std::cos(A));
				if (F > -5.0 && F < 170.0 && S < 24.0 && (std::fabs(Turn180(Truck[k].At.Yaw - T.At.Yaw)) > 60.0 || Truck[k].V > 0.3)) { return false; }
			}
			return true;
		}
		/** Kamyonlar birbirinin önünde durur; 25 saniye sonra şoförler anlaşır. */
		bool Meets(int i) const
		{
			const FTruck& T = Truck[i]; if (T.State != Drive) { return false; }
			int W = 0; T.Path.At(T.S, nullptr, &W); const double G = W < T.Path.N ? T.Path.Seg[W].Gear : 1, A = T.At.Yaw * Pi / 180.0;
			for (int k = 0; k < Depots; ++k)
			{
				if (k == i || (Truck[k].State == Idle && Truck[k].Goal == ToDepot)) { continue; }
				const double Dx = Truck[k].At.X - T.At.X, Dy = Truck[k].At.Y - T.At.Y, F = (Dx * std::cos(A) + Dy * std::sin(A)) * G, S = std::fabs(-Dx * std::sin(A) + Dy * std::cos(A));
const bool bMoves = Truck[k].State == Drive && Truck[k].V > 0.1;
				if (T.PassFor > 0.0 && S > 1.2) { continue; }
				// Aynı anda birbirini bekleyen iki kamyondan numarası küçük olan önce gider.
				if (Truck[k].State == Drive && Truck[k].bHold && T.Held > 20.0 + 20.0 * i) { continue; }
				if (F > 0.0 && F < 13.0 + T.V * T.V / 2.4 && S < 2.7 && (bMoves || Truck[k].State != Drive || Truck[k].Rest > 0.0 || Truck[k].V < 0.1)) { return true; }
			}
			return false;
		}
		/** Oyuncu direksiyona geçti: şoför iner. */
		void Board(int i) { FTruck& T = Truck[i]; if (T.State == Pump && T.Goal == ToClient) { Finish(i, T.Who); } if (T.State == Fill && T.Goal == ToRack && T.Pumped > 1.0) { Write(i, -1, 1, T.Pumped, -T.Pumped * Cost(T.Fuel)); T.Pumped = 0.0; } T.State = Player; T.V = 0.0; }
		/** Oyuncu indi ve uzaklaştı: şoför kaldığı yerden sürer. Kamyon yoldan uzaktaysa false; orada bekler. */
		bool Return(int i)
		{
			FTruck& T = Truck[i]; const FPose Own = Park(i);
			if (std::fabs(T.At.X - Own.X) < 1.6 && std::fabs(T.At.Y - Own.Y) < 0.9 && std::fabs(Turn180(T.At.Yaw - Own.Yaw)) < 12.0) { T.Goal = ToDepot; T.Who = -1; T.Path.Start(Own); Arrive(i); return true; }
			const EGoal G = T.Goal; const int W = T.Who; T.Goal = ToDepot; T.Who = -1;
			if (T.Cargo > 1.0) { for (int c = 0; c < Clients; ++c) { if (Order[c].bOn && Order[c].Depot == i && Client(c).Fuel == T.Fuel && !Busy2(i, c)) { T.Goal = ToClient; T.Who = c; break; } } }
			FPath P = RouteFrom(T.At, StopOf(i));
			if (!P.N) { T.Goal = G; T.Who = W; T.State = Left; return false; }
			T.Path = P; T.S = 0.0; T.V = 0.0; T.Fix = 1.0; T.Off.X = T.At.X - P.From.X; T.Off.Y = T.At.Y - P.From.Y; T.Off.Yaw = Turn180(T.At.Yaw - P.From.Yaw); T.State = Drive; T.Rest = 3.0; return true;
		}
		void Tick(double Dt)
		{
			for (double Left = Min(Dt, 30.0); Left > 1e-4; Left -= 0.1)
			{
				const double D = Min(Left, 0.1), H = D * Clock / 3600.0, Was = Hour;
				Hour += H; Demand(H); Pay(H, Was);
				for (int i = 0; i < Depots; ++i) { Truck[i].bHold = Truck[i].bOut || Meets(i); Work(i, D); }
			}
		}
	};
	/** Ön dingilin yeri: aracın kendi ekseninin başı. */
	inline FPose Front(const FPose& P) { FPose O = P; O.X += Base * std::cos(P.Yaw * Pi / 180.0); O.Y += Base * std::sin(P.Yaw * Pi / 180.0); return O; }
	inline FPose Rear(const FPose& P) { FPose O = P; O.X -= Base * std::cos(P.Yaw * Pi / 180.0); O.Y -= Base * std::sin(P.Yaw * Pi / 180.0); return O; }
}
