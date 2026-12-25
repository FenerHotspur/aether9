// A9OpsTerminal.cpp

#include "Operations/A9OpsTerminal.h"

#include "Core/Aether9CVars.h"
#include "Gamepad/A9Gamepad.h"
#include "Moonbase/A9BaseSim.h"
#include "Operations/A9VectorPen.h"
#include "Transit/A9TransitBook.h"
#include "Async/Async.h"

namespace
{
	// Tek fosfor: yalnız parlaklık değişir, rengi tüpün malzemesi verir.
	const FLinearColor Full(1.f, 1.f, 1.f, 1.f), Mid(1.f, 1.f, 1.f, 0.62f), Low(1.f, 1.f, 1.f, 0.34f), Faint(1.f, 1.f, 1.f, 0.16f);
	const TCHAR* const TabName[] = { TEXT("MISSIONS"), TEXT("SKY MAP"), TEXT("LOGBOOK"), TEXT("CALCULATOR"), TEXT("TIME"), TEXT("TRAVEL") };
	const TCHAR* const GradeName[] = { TEXT("-"), TEXT("IT WORKS"), TEXT("GOOD"), TEXT("EXCELLENT") };
	using A9Orbit::EBody;
	using A9Orbit::FV;
}

void FA9OpsTerminal::Start(const FA9BaseRecord& B)
{
	Mode = Aether9CVars::IsSimpleMode() ? 0 : B.Ops.Mode;
	Open(EPage::Missions);
	bIdea = false;
	SkyDay = A9Ops::Today(B);
	for (int32 i = 0; i < A9Ops::N; ++i) { if (A9Ops::Best(B, i) == 0 && A9Ops::Locked(B, i).IsEmpty()) { Row = i; break; } }
}

void FA9OpsTerminal::Load(int32 M, const FA9BaseRecord& B)
{
	Mission = M;
	World = A9Ops::World(B);
	A9Nav::Prepare(World, M);
	const FA9NavMission& S = A9Ops::Missions()[M];
	for (int32 i = 0; i < 3; ++i) { X[i] = S.In.IsValidIndex(i) ? S.In[i].Start : 0.0; }
	Compute();
}

void FA9OpsTerminal::Compute()
{
	Out = A9Nav::Solve(Mission, X, World);
	A9Ops::Readout(Mission, X, Out, World, Lines);
}

bool FA9OpsTerminal::Hidden(int32 In) const
{
	if (Mode == 0) { return false; }
	for (const FA9NavAsk& Q : A9Ops::Missions()[Mission].Ask) { if (Q.Sets == In) { return true; } }
	return false;
}

void FA9OpsTerminal::FillAsk()
{
	AskCount = A9Nav::Answers(Mission, X, World, Right);
	AskDone = 0; Misses = 0;
	Entry.Reset(); Hint.Reset();
	bWrong = false;
}

FString FA9OpsTerminal::AskText(int32 I) const
{
	const FString T = A9Ops::Missions()[Mission].Ask[I].Ask;
	const double* V = Out.V;
	if (!T.Contains(TEXT("%s"))) { return T; }
	const FString N = Mission == 0 ? (I == 1 ? FString::Printf(TEXT("%.1f"), V[6]) : FString::Printf(TEXT("%.3f"), V[0])) : FString::Printf(TEXT("%.2f"), V[2]);
	return T.Replace(TEXT("%s"), *N);
}

void FA9OpsTerminal::DebugPlan(const FA9BaseRecord& B, int32 M, double A, double C, double D)
{
	Load(FMath::Clamp(M, 0, A9Ops::N - 1), B);
	X[0] = A; X[1] = C; X[2] = D;
	Compute();
	Open(EPage::Plan);
}

FString FA9OpsTerminal::State() const
{
	return FString::Printf(TEXT("sayfa %d, satır %d, görev %s, kip %d, X %.2f %.2f %.2f, not %d, sorun %d, soru %d/%d, yazı '%s' %s"), static_cast<int32>(Page), Row, A9Ops::Missions()[Mission].Code, Mode, X[0], X[1], X[2], Out.Grade, Out.Fail, AskDone, AskCount, *Entry, *Hint);
}

void FA9OpsTerminal::StartPlay()
{
	const bool bNew = Page != EPage::Play;
	if (!A9Ops::SetUpGame(Mission, World, X, ZoneLo, ZoneHi, FlowFrom, FlowTo)) { Open(EPage::Plan); return; }
	Open(EPage::Play);
	if (bNew) { Trials = 0; }
	Flow = X[A9Ops::Game(Mission).Axis];
	Phase = 0; PhaseT = 0.f; GoodAge = 9.f;
	Compute();
}

void FA9OpsTerminal::Tick(float Dt)
{
	if (Working && Working->IsReady()) { Fare = Working->Get(); Working.Reset(); Noise = 2; }
	if (Page == EPage::Play && Phase == 0)
	{
		// Pencere her görevde yaklaşık 1,8 saniye açık kalır; her denemeden sonra biraz daha uzun.
		const A9Ops::FGame& G = A9Ops::Game(Mission);
		const FA9NavInput& I = A9Ops::Missions()[Mission].In[G.Axis];
		PhaseT += Dt;
		GoodAge += Dt;
		if (PhaseT > 1.2f) { Flow += (G.bDown ? -1.0 : 1.0) * FMath::Max(ZoneHi - ZoneLo, I.Step) / (1.8 + 0.6 * Trials) * Dt; }
		if (Flow > FlowTo + I.Step * 0.5 || Flow < FlowFrom - I.Step * 0.5) { Flow = G.bDown ? FlowTo : FlowFrom; PhaseT = 0.f; GoodAge = 9.f; }
		const double V = FMath::Clamp(I.Min + FMath::RoundToDouble((Flow - I.Min) / I.Step) * I.Step, I.Min, I.Max);
		if (V != X[G.Axis]) { X[G.Axis] = V; Compute(); }
		if (A9Ops::GameWon(Mission, Out.Grade)) { if (GoodAge > 0.5f) { Noise = 2; } Good = V; GoodAge = 0.f; }
	}
	else if (Page == EPage::Play) { PhaseT += Dt; if (Phase == 1) { Age += Dt * 1.6f; } }
	Age += Dt;
	Blink = FMath::Fmod(Blink + Dt, 1.f);
	if (Page == EPage::Sky && bSkyRun) { SkyDay += Dt * 24.0; }
}

void FA9OpsTerminal::Type(TCHAR C)
{
	if (!Typing()) { return; }
	const FString Ok = TEXT("0123456789.+-*/^() ");
	if (!FChar::IsAlpha(C) && !Ok.Contains(FString::Chr(C))) { return; }
	if (Entry.Len() < 46) { Entry.AppendChar(FChar::ToUpper(C)); Noise = 1; }
	bWrong = false;
}

void FA9OpsTerminal::File(FA9BaseRecord& B)
{
	Paid = A9Ops::Commit(B, Mission, Mode, X, Out);
	Paper.Reset();
	const FA9NavMission& S = A9Ops::Missions()[Mission];
	Paper.Add(FString::Printf(TEXT("PLAN %s  %s"), S.Code, S.Title));
	for (int32 i = 0; i < S.In.Num(); ++i) { Paper.Add(FString::Printf(TEXT("%s  %.*f %s"), S.In[i].Name, S.In[i].Dec, X[i], S.In[i].Unit)); }
	for (const FA9NavLine& L : Lines) { Paper.Add(FString::Printf(TEXT("%s  %s"), *L.Name, *L.Value)); }
	bFiled = true;
	Noise = 4;
	Open(EPage::Result);
}

bool FA9OpsTerminal::Key(EA9OpsKey K, FA9BaseRecord& B)
{
	const FA9NavMission& S = A9Ops::Missions()[Mission];
	Noise = 1;
	if (bIdea) { bIdea = false; return true; }
	const bool bSimple = Aether9CVars::IsSimpleMode();
	if (K == EA9OpsKey::Tab && Page <= EPage::Travel) { Open(static_cast<EPage>((static_cast<int32>(Page) + (bSimple && Page == EPage::Book ? 2 : 1)) % 6)); Entry.Reset(); if (Page == EPage::Travel) { AskWay(B); } return true; }
	if (K == EA9OpsKey::Mode && !Typing() && !bSimple)
	{
		Mode = 1 - Mode;
		B.Ops.Mode = static_cast<uint8>(Mode);
		if (Page == EPage::Plan) { Row = 0; }
		return true;
	}
	if (Typing() && K >= EA9OpsKey::Up && K <= EA9OpsKey::Right)
	{
		// Klavyesiz giriş: yukarı/aşağı son basamağı çevirir, sağ yeni basamak açar, sol siler.
		static const FString Wheel = TEXT("0123456789.");
		if (K == EA9OpsKey::Left) { if (Entry.Len()) { Entry.LeftChopInline(1); } }
		else if (K == EA9OpsKey::Right || Entry.IsEmpty()) { Entry.AppendChar(TEXT('0')); }
		else
		{
			const FString Last = Entry.Right(1);
			int32 At = 0;
			while (At < 10 && Wheel.Mid(At, 1) != Last) { ++At; }
			Entry.LeftChopInline(1);
			Entry += Wheel.Mid((At + (K == EA9OpsKey::Up ? 1 : 10)) % 11, 1);
		}
		bWrong = false;
		return true;
	}
	switch (Page)
	{
	case EPage::Missions:
		if (K == EA9OpsKey::Up) { Row = (Row + A9Ops::N - 1) % A9Ops::N; return true; }
		if (K == EA9OpsKey::Down) { Row = (Row + 1) % A9Ops::N; return true; }
		if (K == EA9OpsKey::Enter)
		{
			if (!A9Ops::Locked(B, Row).IsEmpty()) { Noise = 3; return true; }
			Load(Row, B);
			Open(EPage::Brief);
			return true;
		}
		return K != EA9OpsKey::Back;
	case EPage::Brief:
		if (bSimple) { Mode = 0; if (K == EA9OpsKey::Enter) { StartPlay(); return true; } }
		else if (K == EA9OpsKey::Left || K == EA9OpsKey::Right || K == EA9OpsKey::Up || K == EA9OpsKey::Down) { Mode = 1 - Mode; B.Ops.Mode = static_cast<uint8>(Mode); }
		if (K == EA9OpsKey::Enter) { Open(EPage::Plan); }
		if (K == EA9OpsKey::Back) { const int32 M = Mission; Open(EPage::Missions); Row = M; }
		return true;
	case EPage::Play:
		if (K == EA9OpsKey::Idea) { bIdea = true; return true; }
		if (K == EA9OpsKey::Back) { Open(EPage::Brief); return true; }
		if (K != EA9OpsKey::Enter) { return true; }
		if (Phase == 2) { StartPlay(); return true; }
		if (Phase == 1) { if (PhaseT > 0.4f) { File(B); } return true; }
		// El ekrandan biraz geç kalır: pencere az önce kapandıysa basış sayılır.
		if (!A9Ops::GameWon(Mission, Out.Grade) && GoodAge < 0.35f) { X[A9Ops::Game(Mission).Axis] = Good; Compute(); }
		PhaseT = 0.f; Age = 0.f;
		if (A9Ops::GameWon(Mission, Out.Grade)) { Phase = 1; Noise = 2; } else { Phase = 2; ++Trials; ++B.Ops.Tries; Noise = 3; }
		return true;
	case EPage::Plan:
	{
		int32 Shown[3], N = 0;
		for (int32 i = 0; i < S.In.Num(); ++i) { if (!Hidden(i)) { Shown[N++] = i; } }
		Row = FMath::Clamp(Row, 0, N - 1);
		const FA9NavInput& I = S.In[Shown[Row]];
		if (K == EA9OpsKey::Idea) { bIdea = true; return true; }
		if (K == EA9OpsKey::Up) { Row = (Row + N - 1) % N; return true; }
		if (K == EA9OpsKey::Down) { Row = (Row + 1) % N; return true; }
		const double D = K == EA9OpsKey::Left ? -1.0 : (K == EA9OpsKey::Right ? 1.0 : (K == EA9OpsKey::FastLeft ? -10.0 : (K == EA9OpsKey::FastRight ? 10.0 : 0.0)));
		if (D != 0.0) { double& V = X[Shown[Row]]; V = FMath::Clamp(FMath::RoundToDouble((V + D * I.Step) / I.Step) * I.Step, I.Min, I.Max); Compute(); return true; }
		if (K == EA9OpsKey::Back) { Open(EPage::Brief); return true; }
		if (K == EA9OpsKey::Enter)
		{
			if (Mode == 1) { FillAsk(); Open(EPage::Ask); return true; }
			if (Out.Grade == 0) { ++B.Ops.Tries; Noise = 3; return true; }
			File(B);
		}
		return true;
	}
	case EPage::Ask:
		if (K == EA9OpsKey::Back) { Open(EPage::Plan); return true; }
		if (K == EA9OpsKey::Erase) { if (Entry.Len()) { Entry.LeftChopInline(1); } bWrong = false; return true; }
		if (K == EA9OpsKey::Enter && AskDone < AskCount)
		{
			double V = 0.0;
			if (!A9Orbit::Calculate(*Entry, V)) { Hint = Entry.IsEmpty() ? TEXT("TYPE A NUMBER OR A FORMULA. EXAMPLE: SQRT( 398600 / 6563 )") : TEXT("THIS FORMULA IS NOT COMPLETE."); Noise = 3; return true; }
			const FA9NavAsk& Q = S.Ask[AskDone];
			const double Want = Right[AskDone], Off = Want != 0.0 ? (V / Want - 1.0) * 100.0 : V;
			if (FMath::Abs(Off) <= Q.TolPct || FMath::Abs(V - Want) < 0.011)
			{
				if (Q.Sets >= 0) { const FA9NavInput& I = S.In[Q.Sets]; X[Q.Sets] = FMath::Clamp(FMath::RoundToDouble(V / I.Step) * I.Step, I.Min, I.Max); Compute(); }
				++AskDone; Misses = 0; Entry.Reset(); Hint.Reset(); Noise = 2;
				if (AskDone == AskCount)
				{
					if (Out.Grade == 0) { Hint = TEXT("YOUR NUMBERS ARE RIGHT, BUT THE PLAN DOES NOT WORK:  ") + A9Ops::Trouble(Mission, Out); Noise = 3; }
					else { File(B); }
				}
				return true;
			}
			++Misses;
			bWrong = true;
			Noise = 3;
			// Önce yön, sonra büyüklük, üçüncüde sonuç: deneme cezalandırılmaz.
			Hint = Misses == 1 ? FString::Printf(TEXT("%.4g IS TOO %s. CHECK THE FORMULA."), V, Off > 0.0 ? TEXT("LARGE") : TEXT("SMALL"))
				: (Misses == 2 ? FString::Printf(TEXT("%.4g IS %.0f%% TOO %s. CHECK THE UNITS AND THE BRACKETS."), V, FMath::Abs(Off), Off > 0.0 ? TEXT("LARGE") : TEXT("SMALL"))
				: FString::Printf(TEXT("THE COMPUTER GETS %.5g. TRY TO REACH IT WITH THE FORMULA."), Want));
		}
		else if (K == EA9OpsKey::Enter) { Open(EPage::Plan); }
		return true;
	case EPage::Result:
		if (K == EA9OpsKey::Idea) { bIdea = true; return true; }
		if (K == EA9OpsKey::Enter || K == EA9OpsKey::Back) { const int32 M = Mission; Open(EPage::Missions); Row = M; for (int32 i = 0; i < A9Ops::N; ++i) { if (A9Ops::Best(B, i) == 0 && A9Ops::Locked(B, i).IsEmpty()) { Row = i; break; } } }
		return true;
	case EPage::Sky:
		if (K == EA9OpsKey::Left) { SkyDay -= 5.0; bSkyRun = false; }
		if (K == EA9OpsKey::Right) { SkyDay += 5.0; bSkyRun = false; }
		if (K == EA9OpsKey::FastLeft) { SkyDay -= 30.0; }
		if (K == EA9OpsKey::FastRight) { SkyDay += 30.0; }
		if (K == EA9OpsKey::Up) { SkyZoom = FMath::Min(1.f, SkyZoom + 0.25f); }
		if (K == EA9OpsKey::Down) { SkyZoom = FMath::Max(-1.f, SkyZoom - 0.25f); }
		if (K == EA9OpsKey::Mode || K == EA9OpsKey::Idea) { bSkyRun = !bSkyRun; }
		if (K == EA9OpsKey::Enter) { SkyPick = (SkyPick + 1) % 5; }
		return K != EA9OpsKey::Back;
	case EPage::Book:
		if (K == EA9OpsKey::Up) { Row = FMath::Max(0, Row - 1); }
		if (K == EA9OpsKey::Down) { Row = FMath::Min(FMath::Max(0, B.Ops.Log.Num() - 9), Row + 1); }
		return K != EA9OpsKey::Back;
	case EPage::Travel: return TravelKey(K, B);
	case EPage::Time:
		TimeKey(K, B);
		return K != EA9OpsKey::Back;
	case EPage::Calc:
		if (K == EA9OpsKey::Erase) { if (Entry.Len()) { Entry.LeftChopInline(1); } return true; }
		if (K == EA9OpsKey::Enter && Entry.Len())
		{
			double V = 0.0;
			const bool bOk = A9Orbit::Calculate(*Entry, V);
			CalcLog.Add(Entry + (bOk ? FString::Printf(TEXT("  =  %.8g"), V) : FString(TEXT("  =  ?"))));
			if (CalcLog.Num() > 11) { CalcLog.RemoveAt(0); }
			Noise = bOk ? 2 : 3;
			if (bOk) { Entry.Reset(); }
		}
		return K != EA9OpsKey::Back;
	default: return true;
	}
}

// ---------------------------------------------------------------------------
// Çizim
// ---------------------------------------------------------------------------

void FA9OpsTerminal::DrawFrame(FA9VectorPen& P, const FA9BaseRecord& B, const TCHAR* Title, const TCHAR* Foot) const
{
	P.Text(TEXT("AETHER9 LUNAR OPERATIONS"), 46, 36, 15, Mid);
	P.Text(FString::Printf(TEXT("%s   %02d:00"), *A9Ops::DateText(A9Ops::Today(B)), FMath::FloorToInt32(FMath::Fmod(B.Hours, 24.0))), 978, 36, 15, Mid, 2);
	P.Line(FVector2D(46, 62), FVector2D(978, 62), Low);
	P.Text(Title, 46, 80, 24, Full, 0, 1.25f);
	P.Line(FVector2D(46, 712), FVector2D(978, 712), Low);
	P.Text(A9Gamepad::Prompt(Foot).ToUpper(), 46, 726, 12.5f, Mid);
}

void FA9OpsTerminal::DrawSky(FA9VectorPen& P, const FVector2D& O, float Px, double Day, bool bTrip) const
{
	// Güneş merkezli, yukarıdan. Yollar gerçek elemanlarla çizilir: Mars'ın kayması görünür.
	auto Put = [&](const FV& A) { return O + FVector2D(A.X, -A.Y) / A9Orbit::AU * Px; };
	P.Circle(O, 7, Full, 1.4f);
	for (int32 k = 0; k < 8; ++k) { const FVector2D D = FVector2D(FMath::Cos(k * UE_PI / 4), FMath::Sin(k * UE_PI / 4)); P.Line(O + D * 11, O + D * 16, Mid); }
	for (int32 i = 0; i < 5; ++i)
	{
		const EBody Id = static_cast<EBody>(i);
		const double Year = 365.25 * FMath::Pow(A9Orbit::BodyAU(Id), 1.5);
		if (A9Orbit::BodyAU(Id) * Px > 700.0) { continue; }
		TArray<FVector2D> Ring;
		FV A, V;
		for (int32 k = 0; k < 72; ++k) { A9Orbit::Planet(Id, Day + Year * k / 72.0, A, V); Ring.Add(Put(A)); }
		P.Path(Ring, Id == EBody::Earth || Id == EBody::Mars ? Low : Faint, 1.f, true);
		A9Orbit::Planet(Id, Day, A, V);
		const FVector2D At = Put(A);
		P.Circle(At, Id == EBody::Jupiter ? 9.f : (Id == EBody::Earth ? 6.f : 4.5f), Full, 1.3f);
		if (!bTrip || Id == EBody::Earth || Id == EBody::Mars) { P.Text(A9Orbit::BodyName(Id), static_cast<float>(At.X) + 12, static_cast<float>(At.Y) - 16, 12, Mid); }
	}
	if (!bTrip) { return; }
	const A9Orbit::FMarsTrip T = A9Orbit::MarsTrip(World.Today + X[0], X[1]);
	if (!T.bOk) { return; }
	FVector2D Last = Put(T.P1);
	const double Now = FMath::Fmod(Age * 0.16, 1.15);
	for (int32 k = 1; k <= 48; ++k)
	{
		FV A, V;
		A9Orbit::Propagate(T.P1, T.V1, T.Days * A9Orbit::Day * k / 48.0, A9Orbit::MuSun, A, V);
		const FVector2D At = Put(A);
		P.Line(Last, At, Out.Grade ? Full : Mid, 1.3f);
		if (FMath::Abs(k / 48.0 - Now) < 0.011) { P.Circle(At, 5, Full, 1.8f); }
		Last = At;
	}
	const FVector2D E = Put(T.P2);
	P.Line(E + FVector2D(-9, -9), E + FVector2D(9, 9), Full); P.Line(E + FVector2D(-9, 9), E + FVector2D(9, -9), Full);
	const bool bLeft = E.X > O.X + 60.0;
	P.Text(TEXT("ARRIVAL"), static_cast<float>(E.X) + (bLeft ? -14 : 14), static_cast<float>(E.Y) + 6, 12, Full, bLeft ? 2 : 0);
}

void FA9OpsTerminal::DrawPlanMap(FA9VectorPen& P) const
{
	const float L = 46, T = 122, Wd = 520, Ht = 568;
	const FVector2D C(L + Wd * 0.5f, T + Ht * 0.5f);
	P.Box(L, T, Wd, Ht, Low);
	const double Ani = FMath::Min(1.0, Age * 0.8);
	switch (Mission)
	{
	case 0:
	{
		const FVector2D O(C.X - 6, C.Y + 6);
		const float R = 222;
		P.Circle(O, 15, Full, 1.4f); P.Circle(O, 24, Low);
		P.Text(TEXT("EARTH"), static_cast<float>(O.X) + 30, static_cast<float>(O.Y) + 14, 12, Mid);
		for (int32 k = 0; k < 60; ++k) { P.Circle(O, R, Low, 1.f, k * 6.f, k * 6.f + 3.f); }
		auto On = [&](double Deg, double Rad) { return O + FVector2D(FMath::Cos(FMath::DegreesToRadians(Deg)), -FMath::Sin(FMath::DegreesToRadians(Deg))) * Rad; };
		// Kalkış aşağıda (270 derece); yol saat yönünün tersine açılır.
		auto Path = [&](double Days, const FLinearColor& Col, float Thick, bool bShip)
		{
			const A9Orbit::FMoonTrip M = A9Orbit::MoonTrip(Days);
			if (!M.bOk) { return; }
			FVector2D Last;
			for (int32 k = 0; k <= 60; ++k)
			{
				const double Nu = M.Sweep * k / 60.0, Km = (A9Orbit::EarthR + 185.0) * (1.0 + M.E) / (1.0 + M.E * FMath::Cos(FMath::DegreesToRadians(Nu)));
				const FVector2D At = On(270.0 + Nu, FMath::Max(24.0, Km / A9Orbit::MoonDist * R));
				if (k) { P.Line(Last, At, Col, Thick); }
				if (bShip && k == FMath::RoundToInt(FMath::Fmod(Age * 0.22, 1.2) * 60.0)) { P.Circle(At, 5, Full, 1.8f); }
				Last = At;
			}
		};
		if (Mode == 0) { Path(2.6, Faint, 1.f, false); Path(3.1, Faint, 1.f, false); Path(4.9, Faint, 1.f, false); }
		Path(X[0], Full, 1.4f, true);
		const double Was = 270.0 + X[1], Is = Was + A9Nav::LunarDegPerDay() * X[0];
		if (!Hidden(1))
		{
			const FVector2D A = On(Was, R), Z = On(Is, R);
			P.Circle(A, 9, Mid); P.Text(TEXT("MOON AT DEPARTURE"), FMath::Clamp(static_cast<float>(A.X), L + 90.f, L + Wd - 90.f), static_cast<float>(A.Y) + 15, 11, Mid, 1);
			P.Circle(Z, 10, Full, 1.6f); P.Text(TEXT("MOON AT ARRIVAL"), FMath::Clamp(static_cast<float>(Z.X), L + 90.f, L + Wd - 90.f), static_cast<float>(Z.Y) - 27, 11, Full, 1);
			P.Circle(O, R + 14, Mid, 1.f, static_cast<float>(-Is), static_cast<float>(-Was));
		}
		break;
	}
	case 1:
	{
		// Yük terazisi: tank, yük, boş araç.
		const double Top = A9Nav::LanderMax, Px = 440.0 / Top;
		double Y = T + Ht - 50;
		const TCHAR* N[] = { TEXT("LANDER 2.6 T"), TEXT("CARGO"), TEXT("FUEL") };
		const double Kg[] = { A9Nav::LanderDry, X[0], X[1] };
		for (int32 i = 0; i < 3; ++i) { const double Hh = Kg[i] * Px; P.Box(C.X - 90, Y - Hh, 180, Hh, Full, 1.3f); for (double q = 14; q < Hh + 180 && i != 0; q += i == 2 ? 14 : 26) { const FVector2D A(C.X - 90 + FMath::Max(0.0, q - Hh), Y - FMath::Min(q, Hh)), Z(C.X - 90 + FMath::Min(q, 180.0), Y - FMath::Max(0.0, q - 180.0)); P.Line(A, Z, Faint); } P.Text(N[i], C.X + 104, Y - Hh * 0.5 - 7, 12, Mid); Y -= Hh; }
		P.Dash(FVector2D(L + 60, T + Ht - 50 - Top * Px), FVector2D(L + Wd - 40, T + Ht - 50 - Top * Px), Full, 12, 8);
		P.Text(TEXT("LAUNCH LIMIT 14500 KG"), L + 60, T + Ht - 50 - Top * Px - 20, 12, Mid);
		if (Mode == 0) { const double Y2 = T + Ht - 50 - (A9Nav::LanderDry + X[0] + Out.V[4]) * Px; P.Line(FVector2D(C.X - 130, Y2), FVector2D(C.X - 92, Y2), Full, 1.6f); P.Text(TEXT("NEEDED"), C.X - 136, Y2 - 7, 12, Full, 2); }
		break;
	}
	case 2:
	{
		const double G = T + Ht - 60, Px = 470.0 / 1500.0, Sx = L + 150;
		P.Line(FVector2D(L + 20, G), FVector2D(L + Wd - 20, G), Full, 1.4f);
		for (int32 k = 0; k < 18; ++k) { P.Line(FVector2D(L + 24 + k * 27, G), FVector2D(L + 14 + k * 27, G + 12), Low); }
		for (int32 k = 0; k <= 3; ++k) { P.Text(FString::Printf(TEXT("%d M"), k * 500), L + 74, G - k * 500 * Px - 7, 12, Low, 2); P.Line(FVector2D(L + 82, G - k * 500 * Px), FVector2D(L + 92, G - k * 500 * Px), Low); }
		const double Hb = FMath::Min(X[0], A9Nav::DropH), Stop = Out.V[2];
		// Hız-yükseklik eğrisi: sağa doğru hız.
		FVector2D Last(Sx + A9Nav::DropV * 3.6, G - 1500 * Px);
		for (int32 k = 1; k <= 60; ++k)
		{
			const double Hh = 1500.0 * (1.0 - k / 60.0), V2 = Hh >= Hb ? 400.0 + 3.24 * (1500.0 - Hh) : Out.V[0] * Out.V[0] - 2.0 * Out.V[1] * (Hb - Hh);
			if (V2 < 0.0) { P.Line(Last, FVector2D(Sx, G - FMath::Max(0.0, Stop) * Px), Full, 1.4f); Last = FVector2D(Sx, G - FMath::Max(0.0, Stop) * Px); P.Dash(Last, FVector2D(Sx, G), Mid, 5, 5); break; }
			const FVector2D At(Sx + FMath::Sqrt(V2) * 3.6, G - Hh * Px);
			P.Line(Last, At, Hh >= Hb ? Mid : Full, Hh >= Hb ? 1.f : 1.5f);
			Last = At;
		}
		P.Dash(FVector2D(Sx, G - Hb * Px), FVector2D(L + Wd - 30, G - Hb * Px), Mid, 7, 7);
		P.Text(TEXT("ENGINE ON"), L + Wd - 34, G - Hb * Px - 20, 12, Full, 2);
		P.Text(TEXT("SPEED"), L + Wd - 34, G + 24, 12, Low, 2);
		if (Out.Fail == 2) { P.Text(TEXT("IMPACT"), Last.X + 14, G - 24, 14, Full); }
		break;
	}
	case 3:
	{
		// Uzak yüz: 90 D ile 90 B arası, ortada 180.
		const float R = 218;
		P.Circle(C, R, Full, 1.3f);
		auto Put = [&](double Lat, double Lon, FVector2D& At) { const double A = FMath::DegreesToRadians(Lat), B = FMath::DegreesToRadians(Lon - 180.0); At = C + FVector2D(FMath::Cos(A) * FMath::Sin(B), -FMath::Sin(A)) * R; return FMath::Cos(A) * FMath::Cos(B) > 0.0; };
		for (int32 q = -60; q <= 60; q += 30) { FVector2D Last, At; bool bWas = false; for (int32 k = 0; k <= 36; ++k) { const bool b = Put(q, 90 + k * 5, At); if (b && bWas) { P.Line(Last, At, q ? Faint : Low); } Last = At; bWas = b; } }
		for (int32 q = 120; q <= 240; q += 30) { FVector2D Last, At; for (int32 k = 0; k <= 36; ++k) { Put(-90 + k * 5, q, At); if (k) { P.Line(Last, At, Faint); } Last = At; } }
		FVector2D Site;
		Put(-A9Nav::SiteLat, A9Nav::SiteLon, Site);
		P.Circle(Site, 7, Full, 1.6f); P.Line(Site + FVector2D(-13, 0), Site + FVector2D(13, 0), Full); P.Line(Site + FVector2D(0, -13), Site + FVector2D(0, 13), Full);
		P.Text(TEXT("SITE 27 S 163 E"), Site.X + 18, Site.Y - 6, 12, Full);
		FVector2D Last, At;
		bool bWas = false;
		const double Node = Mode == 0 || AskDone > 2 ? Out.V[4] : A9Nav::FirstNode, Ti = FMath::DegreesToRadians(X[0]);
		for (int32 k = 0; k <= 120; ++k)
		{
			const double U = FMath::DegreesToRadians(k * 3.0), Lat = FMath::RadiansToDegrees(FMath::Asin(-FMath::Sin(Ti) * FMath::Sin(U))), Lon = Node + FMath::RadiansToDegrees(FMath::Atan2(FMath::Cos(Ti) * FMath::Sin(U), FMath::Cos(U)));
			const bool b = Put(Lat, Lon, At);
			if (b && bWas) { P.Line(Last, At, Full, 1.3f); if (k == FMath::FloorToInt(FMath::Fmod(Age * 14.f, 120.f))) { P.Circle(At, 5, Full, 1.6f); } }
			Last = At; bWas = b;
		}
		P.Text(TEXT("FAR SIDE OF THE MOON"), C.X, T + Ht - 34, 12, Mid, 1);
		break;
	}
	case 4:
	{
		// Sol: Dünya, sağ: Ay. Dikey sapma büyütülmüştür.
		const double X0 = L + 40, X1 = L + Wd - 70, Y0 = C.Y + 120, Zoom = 190.0 / (A9Nav::SideMs * A9Nav::CoastH);
		P.Dash(FVector2D(X0, Y0), FVector2D(X1, Y0), Low, 8, 8);
		P.Circle(FVector2D(X1, Y0), 16, Full, 1.4f); P.Text(TEXT("MOON"), X1, Y0 + 24, 12, Mid, 1); P.Text(TEXT("PLANNED COURSE"), X0, Y0 + 12, 12, Low);
		const double U = X[0] / A9Nav::CoastH, Hx = FMath::Lerp(X0, X1, U), Off = A9Nav::SideMs * X[0] * Zoom, End = Off + (A9Nav::SideMs - X[1]) * (A9Nav::CoastH - X[0]) * Zoom;
		P.Line(FVector2D(X0, Y0), FVector2D(Hx, Y0 - Off), Full, 1.4f);
		P.Dash(FVector2D(Hx, Y0 - Off), FVector2D(X1, Y0 - A9Nav::SideMs * A9Nav::CoastH * Zoom), Mid, 6, 6);
		P.Text(TEXT("NO BURN"), X1 - 4, Y0 - A9Nav::SideMs * A9Nav::CoastH * Zoom - 22, 12, Mid, 2);
		P.Circle(FVector2D(Hx, Y0 - Off), 7, Full, 1.6f); P.Text(TEXT("BURN"), Hx - 4, Y0 - Off - 28, 12, Full, 1);
		if (!Hidden(1)) { P.Line(FVector2D(Hx, Y0 - Off), FVector2D(X1, FMath::Clamp(Y0 - End, T + 20.0, T + Ht - 20.0)), Full, 1.5f); }
		P.Text(TEXT("SIDE ERROR IS DRAWN LARGER"), L + 16, T + Ht - 24, 11, Low);
		break;
	}
	case 5:
	{
		P.Text(TEXT("MODULES TO DELIVER"), L + 20, T + 18, 13, Full);
		for (int32 i = 0; i < World.Pieces; ++i) { const double Y = T + 50 + i * 25; P.Text(FString::Printf(TEXT("%.0f KG"), World.Kg[i]), L + 108, Y, 13, Mid, 2); P.Text(FString::Printf(TEXT("%.1f M3"), World.M3[i]), L + 206, Y, 13, Low, 2); P.Box(L + 224, Y - 1, static_cast<float>(World.Kg[i] / 22.0), 15, Mid); }
		double Xx = L + 30;
		for (int32 c = 0; c < 3; ++c) { for (int32 k = 0; k < FMath::RoundToInt(X[c]) && Xx < L + Wd - 40; ++k) { const double S = c == 0 ? 18 : (c == 1 ? 32 : 50), Y = T + Ht - 44; P.Path({ FVector2D(Xx, Y), FVector2D(Xx + S * 0.2, Y - S * 0.6), FVector2D(Xx + S * 0.2, Y - S * 1.3), FVector2D(Xx + S * 0.8, Y - S * 1.3), FVector2D(Xx + S * 0.8, Y - S * 0.6), FVector2D(Xx + S, Y) }, Full); P.Line(FVector2D(Xx + S * 0.2, Y - S * 0.6), FVector2D(Xx + S * 0.8, Y - S * 0.6), Full); Xx += S + 10; } }
		P.Line(FVector2D(L + 20, T + Ht - 40), FVector2D(L + Wd - 20, T + Ht - 40), Mid);
		break;
	}
	case 6:
		DrawSky(P, C, 146.f, World.Today + X[0], true);
		P.Text(FString::Printf(TEXT("SKY ON %s"), *A9Ops::DateText(World.Today + X[0])), L + 14, T + 14, 12, Mid);
		break;
	case 7:
	{
		// Üç durak: Dünya, Ay, Mars; taşıma çizgilerinin kalınlığı kütledir.
		const FVector2D E(L + 90, T + 430), M(L + 210, T + 200), R(L + 430, T + 110);
		P.Circle(E, 46, Full, 1.4f); P.Text(TEXT("EARTH"), E.X, E.Y - 7, 13, Mid, 1); P.Circle(M, 24, Full, 1.4f); P.Text(TEXT("MOON"), M.X - 32, M.Y - 34, 13, Mid, 2); P.Circle(R, 30, Full, 1.4f); P.Text(TEXT("MARS"), R.X, R.Y + 40, 13, Mid, 1);
		auto Pipe = [&](const FVector2D& A, const FVector2D& B, double Tons, const FString& N, double Side) { const FVector2D D = (B - A).GetSafeNormal(), Q(-D.Y, D.X); const int32 K = FMath::Clamp(FMath::RoundToInt(Tons / 6.0), 1, 12); for (int32 i = 0; i < K; ++i) { const FVector2D S = Q * ((i - (K - 1) * 0.5) * 4.0); P.Dash(A + S + D * FMath::Fmod(Age * 22.0, 22.0), B + S, Mid, 14, 8); } const FVector2D Z = (A + B) * 0.5 + Q * Side; P.Text(N, Z.X, Z.Y, 13, Full); };
		Pipe(E + FVector2D(22, -50), M + FVector2D(-6, 30), Out.V[4], FString::Printf(TEXT("%.1f T"), Out.V[4]), 46.0);
		Pipe(M + FVector2D(32, -8), R + FVector2D(-38, 8), X[1] + Out.V[0], FString::Printf(TEXT("%.0f T CARGO"), X[1]), -92.0);
		P.Text(FString::Printf(TEXT("LUNAR OXYGEN  %.1f T"), Out.V[2]), M.X + 40, M.Y + 34, 13, Full);
		const double Full01 = FMath::Clamp(Out.V[2] / FMath::Max(Out.V[3], 1.0), 0.0, 1.3);
		P.Box(M.X + 40, M.Y + 60, 200, 16, Mid); P.Fill(M.X + 42, M.Y + 62, static_cast<float>(196 * FMath::Min(1.0, Full01) * Ani), 12, Low);
		P.Text(Full01 > 1.0 ? TEXT("MORE THAN POSSIBLE") : TEXT("OF ALL THE BASE CAN MAKE"), M.X + 40, M.Y + 84, 11, Mid);
		break;
	}
	default: break;
	}
}

void FA9OpsTerminal::DrawPlay(FA9VectorPen& P, const FA9BaseRecord& B) const
{
	const FA9NavMission& S = A9Ops::Missions()[Mission];
	const A9Ops::FGame& G = A9Ops::Game(Mission);
	const FA9NavInput& I = S.In[G.Axis];
	DrawFrame(P, B, *FString::Printf(TEXT("%s   %s"), S.Code, S.Title), TEXT("H: WHY    BACKSPACE: BACK"));
	DrawPlanMap(P);
	const bool bNow = A9Ops::GameWon(Mission, Out.Grade);
	if (Mission == 0)
	{
		// Ay bu yaya girince ateşle.
		const FVector2D O(300, 412);
		for (int32 k = 0; k < 4; ++k) { P.Circle(O, 212.f + k * 7.f, bNow ? Full : Mid, 2.f, static_cast<float>(-(270.0 + ZoneHi)), static_cast<float>(-(270.0 + ZoneLo))); }
	}
	P.Wrap(FString(G.Goal).ToUpper(), 590, 130, 388, 15.5f, 28, Full);
	// Şerit: dolu bölge doğru andır.
	const double Lo = FlowFrom, Hi = FMath::Max(FlowTo, FlowFrom + I.Step), Half = I.Step * 0.5;
	auto At = [&](double V) { const double U = FMath::Clamp((V - Lo) / (Hi - Lo), 0.0, 1.0); return static_cast<float>(594.0 + (G.bDown ? 1.0 - U : U) * 380.0); };
	const float Y = 400.f, Za = FMath::Min(At(ZoneLo - Half), At(ZoneHi + Half)), Zb = FMath::Max(At(ZoneLo - Half), At(ZoneHi + Half));
	P.Box(590, Y, 388, 40, Mid);
	P.Fill(Za, Y + 4, Zb - Za, 32, bNow ? Full : Low);
	const float M = At(Phase == 0 ? Flow : X[G.Axis]);
	P.Path({ FVector2D(M, Y - 4), FVector2D(M - 11, Y - 24), FVector2D(M + 11, Y - 24) }, Full, 2.f, true);
	P.Line(FVector2D(M, Y - 4), FVector2D(M, Y + 46), Full, 2.f);
	P.Text(FString::Printf(TEXT("%.*f %s"), I.Dec, X[G.Axis], I.Unit), 978, Y + 54, 14, Mid, 2);
	if (Phase == 2)
	{
		P.Wrap(A9Ops::GameTrouble(Mission, Out), 590, 500, 388, 16, 28, Full);
		P.Text(A9Gamepad::Prompt(TEXT("ENTER: TRY AGAIN")).ToUpper(), 784, 640, 21, Blink < 0.6f ? Full : Mid, 1, 1.4f);
	}
	else if (Phase == 1) { P.Text(TEXT("PERFECT TIMING"), 784, 510, 24, Full, 1, 1.5f); P.Text(A9Gamepad::Prompt(TEXT("ENTER: NEXT")).ToUpper(), 784, 640, 19, Mid, 1); }
	else
	{
		P.Text(bNow ? TEXT("NOW!") : TEXT("WAIT"), 784, 506, bNow ? 46.f : 26.f, bNow ? Full : Low, 1, bNow ? 1.8f : 1.f);
		P.Text(A9Gamepad::Prompt(G.Verb).ToUpper(), 784, 620, 19, bNow ? Full : Mid, 1, bNow ? 1.4f : 1.f);
	}
}

void FA9OpsTerminal::DrawSkyPage(FA9VectorPen& P, const FA9BaseRecord& B) const
{
	const FVector2D O(400, 410);
	const float Px = 150.f * FMath::Pow(2.f, SkyZoom * 1.4f);
	DrawSky(P, O, Px, SkyDay, false);
	const FLinearColor Dark(0.f, 0.f, 0.f, 1.f);
	float Y = 130;
	auto Row2 = [&](const TCHAR* N, const FString& V) { P.Text(N, 740, Y, 12, Low); P.Text(V, 740, Y + 18, 16, Full); Y += 52; };
	Row2(TEXT("DATE"), A9Ops::DateText(SkyDay));
	const EBody Id = static_cast<EBody>(SkyPick);
	FV Pe, Ve, Pb, Vb;
	A9Orbit::Planet(EBody::Earth, SkyDay, Pe, Ve);
	A9Orbit::Planet(Id, SkyDay, Pb, Vb);
	Row2(TEXT("SELECTED"), A9Orbit::BodyName(Id));
	Row2(TEXT("DISTANCE TO THE SUN"), FString::Printf(TEXT("%.1f MILLION KM"), A9Orbit::Len(Pb) / 1e6));
	Row2(TEXT("SPEED"), FString::Printf(TEXT("%.1f KM/S"), A9Orbit::Len(Vb)));
	if (Id != EBody::Earth)
	{
		const double D = A9Orbit::Len(A9Orbit::Sub(Pb, Pe));
		Row2(TEXT("DISTANCE TO THE EARTH"), FString::Printf(TEXT("%.1f MILLION KM"), D / 1e6));
		Row2(TEXT("RADIO, ONE WAY"), FString::Printf(TEXT("%.1f MINUTES"), D / 299792.458 / 60.0));
		Row2(TEXT("SAME POSITION EVERY"), FString::Printf(TEXT("%.0f DAYS"), A9Orbit::Synodic(365.256, 365.256 * FMath::Pow(A9Orbit::BodyAU(Id), 1.5))));
	}
	else { Row2(TEXT("MOON, ANGLE"), FString::Printf(TEXT("%.0f DEG"), A9Orbit::MoonAngle(SkyDay))); }
	const FVector2D E = O + FVector2D(Pb.X, -Pb.Y) / A9Orbit::AU * Px;
	P.Box(E.X - 14, E.Y - 14, 28, 28, Mid);
}

void FA9OpsTerminal::Draw(FA9VectorPen& P, const FA9BaseRecord& B) const
{
	const FA9NavMission& S = A9Ops::Missions()[Mission];
	if (bIdea)
	{
		DrawFrame(P, B, S.Idea, TEXT("ANY KEY: BACK"));
		P.Wrap(FString(S.IdeaText).ToUpper(), 96, 190, 830, 18, 34, Full);
		return;
	}
	const TCHAR* const ModeName = Mode ? TEXT("FLIGHT DYNAMICS") : TEXT("EXPLORER");
	if (Page <= EPage::Travel)
	{
		const TCHAR* const Foot[] = { TEXT("UP DOWN: CHOOSE     ENTER: OPEN     TAB: NEXT PAGE     BACKSPACE: STAND UP"), TEXT("LEFT RIGHT: 5 DAYS    UP DOWN: ZOOM    ENTER: NEXT PLANET    M: RUN TIME    TAB: PAGE"), TEXT("UP DOWN: SCROLL     TAB: NEXT PAGE     BACKSPACE: STAND UP"), TEXT("TYPE A FORMULA     ENTER: WORK IT OUT     TAB: NEXT PAGE     BACKSPACE: STAND UP"), TEXT("LEFT RIGHT: VIEW     UP DOWN: DAY OR LINE     ENTER: TODAY     TAB: PAGE"), TEXT("UP DOWN: LINE     LEFT RIGHT: CHANGE     ENTER: GO     TAB: PAGE     BACKSPACE: STAND UP") };
		DrawFrame(P, B, TEXT(""), Foot[static_cast<int32>(Page)]);
		float Tx = 46;
		for (int32 i = 0; i < 6; ++i) { if (i == static_cast<int32>(EPage::Calc) && Aether9CVars::IsSimpleMode()) { continue; } const bool b = i == static_cast<int32>(Page); const float Wd = P.Text(TabName[i], Tx, 80, 18, b ? Full : Low, 0, b ? 1.3f : 1.f); if (b) { P.Line(FVector2D(Tx, 107), FVector2D(Tx + Wd, 107), Full); } Tx += Wd + 30; }
	}
	switch (Page)
	{
	case EPage::Missions:
	{
		for (int32 i = 0; i < A9Ops::N; ++i)
		{
			const float Y = 138 + i * 50;
			const FA9NavMission& Q = A9Ops::Missions()[i];
			const FString Lock = A9Ops::Locked(B, i);
			const int32 G = A9Ops::Best(B, i);
			const FLinearColor C = !Lock.IsEmpty() ? Low : (i == Row ? Full : Mid);
			if (i == Row) { P.Box(40, Y - 12, 944, 40, Lock.IsEmpty() ? Full : Low); }
			P.Text(Q.Code, 58, Y, 17, C); P.Text(Q.Title, 128, Y, 17, C, 0, i == Row ? 1.25f : 1.f);
			P.Text(!Lock.IsEmpty() ? Lock : (G ? FString(GradeName[G]) : FString(TEXT("OPEN"))), 966, Y + 1, 14, C, 2);
		}
		P.Line(FVector2D(46, 548), FVector2D(978, 548), Low);
		P.Wrap(FString(Aether9CVars::IsSimpleMode() ? A9Ops::Game(Row).Goal : A9Ops::Missions()[Row].Order).ToUpper(), 46, 566, 930, 15, 25, Mid);
		P.Text(A9Ops::StageName(B.Ops.Stage), 46, 652, 13, Mid);
		P.Text(A9Ops::NextStage(B), 46, 678, 13, Low);
		break;
	}
	case EPage::Sky: DrawSkyPage(P, B); break;
	case EPage::Time: DrawTimePage(P, B); break;
	case EPage::Travel: DrawTravel(P, B); break;
	case EPage::Book:
	{
		const FA9OpsRecord& O = B.Ops;
		P.Text(FString::Printf(TEXT("PLANS FILED %d     MISSIONS SOLVED %d OF %d     IDEAS LEARNED %d     ATTEMPTS %d"), O.Log.Num(), A9Ops::DoneCount(B), A9Ops::N, FMath::CountBits(static_cast<uint64>(O.Ideas)), O.Tries), 46, 134, 14, Mid);
		if (O.Log.Num() == 0) { P.Text(TEXT("NOTHING FILED YET. YOUR PLANS ARE KEPT HERE."), 46, 190, 16, Mid); }
		for (int32 n = 0; n < 9; ++n)
		{
			const int32 i = O.Log.Num() - 1 - n - Row;
			if (!O.Log.IsValidIndex(i)) { break; }
			const FA9NavPlan& L = O.Log[i];
			const float Y = 174 + n * 34;
			P.Text(A9Ops::DateText(A9Orbit::DaysFromDate(2029, 3, 1) + L.AtHours / 24.0), 46, Y, 13, Low);
			P.Text(FString::Printf(TEXT("%s  %s"), A9Ops::Missions()[L.Mission % A9Ops::N].Code, A9Ops::Missions()[L.Mission % A9Ops::N].Title), 192, Y, 13, Full);
			P.Text(L.Mode ? TEXT("FLIGHT DYN.") : TEXT("EXPLORER"), 560, Y, 13, Mid);
			P.Text(FString::Printf(TEXT("%.2f KM/S"), L.Dv), 806, Y, 13, Mid, 2);
			P.Text(GradeName[FMath::Clamp<int32>(L.Grade, 0, 3)], 978, Y, 13, Full, 2);
		}
		P.Line(FVector2D(46, 496), FVector2D(978, 496), Low);
		P.Text(TEXT("IDEAS"), 46, 512, 14, Mid);
		for (int32 i = 0; i < A9Ops::N; ++i) { const bool b = (O.Ideas >> i) & 1; P.Text(b ? A9Ops::Missions()[i].Idea : TEXT(". . . . . . ."), 46 + (i % 2) * 470, 542 + (i / 2) * 30, 14, b ? Full : Low); }
		P.Text(O.CargoDays > 1.f ? FString::Printf(TEXT("CARGO FLIGHTS USE YOUR ROUTE: %.2f DAYS, %+.0f M PER FLIGHT"), O.CargoDays, A9Ops::CargoExtra(B)) : FString(TEXT("CARGO FLIGHTS USE THE STANDARD ROUTE: 74 HOURS")), 46, 676, 13, Mid);
		break;
	}
	case EPage::Calc:
		for (int32 i = 0; i < CalcLog.Num(); ++i) { P.Text(CalcLog[i], 46, 150 + i * 34, 17, i == CalcLog.Num() - 1 ? Full : Mid); }
		P.Box(46, 556, 932, 46, Mid);
		P.Text(Entry + (Blink < 0.5f ? TEXT("_") : TEXT("")), 62, 570, 18, Full);
		P.Text(TEXT("+ - * / ^ ( )   SQRT  SIN  COS  TAN  ASIN  ACOS  ATAN  LN  LOG  EXP  PI    ANGLES IN DEGREES"), 46, 626, 12.5f, Low);
		P.Text(TEXT("EARTH: MU 398600, R 6378 KM    MOON: MU 4902.8, R 1737.4 KM, 384400 KM AWAY    G0 9.807"), 46, 656, 12.5f, Low);
		break;
	case EPage::Play: DrawPlay(P, B); break;
	case EPage::Brief:
	{
		if (Aether9CVars::IsSimpleMode())
		{
			DrawFrame(P, B, *FString::Printf(TEXT("%s   %s"), S.Code, S.Title), TEXT("ENTER: START     BACKSPACE: BACK"));
			float Q = P.Wrap(FString(A9Ops::Game(Mission).Goal).ToUpper(), 46, 170, 920, 22, 38, Full) + 40;
			P.Text(TEXT("THE COMPUTER DOES THE MATH. YOU CHOOSE THE MOMENT."), 46, Q, 17, Mid);
			P.Text(A9Gamepad::Prompt(TEXT("ENTER: START")).ToUpper(), 512, 440, 30, Blink < 0.6f ? Full : Mid, 1, 1.5f);
			P.Text(TEXT("REAL HISTORY"), 46, 580, 13, Low); P.Wrap(FString(S.History).ToUpper(), 46, 604, 920, 14, 24, Mid);
			break;
		}
		DrawFrame(P, B, *FString::Printf(TEXT("%s   %s"), S.Code, S.Title), TEXT("LEFT RIGHT: CHANGE MODE     ENTER: START     BACKSPACE: BACK"));
		float Y = 140;
		P.Text(TEXT("TASK"), 46, Y, 13, Low); Y = P.Wrap(FString(S.Order).ToUpper(), 46, Y + 24, 920, 17, 28, Full) + 18;
		P.Text(TEXT("REAL HISTORY"), 46, Y, 13, Low); Y = P.Wrap(FString(S.History).ToUpper(), 46, Y + 24, 920, 15, 25, Mid) + 18;
		P.Text(TEXT("HOW EXACT IS THIS"), 46, Y, 13, Low); P.Wrap(FString(S.Model).ToUpper(), 46, Y + 24, 920, 14, 24, Mid);
		for (int32 i = 0; i < 2; ++i)
		{
			const float Bx = 46 + i * 476;
			const bool b = i == Mode;
			P.Box(Bx, 520, 456, 150, b ? Full : Low, b ? 1.5f : 1.f);
			P.Text(i ? TEXT("FLIGHT DYNAMICS") : TEXT("EXPLORER"), Bx + 20, 540, 19, b ? Full : Low, 0, b ? 1.25f : 1.f);
			P.Wrap(i ? TEXT("YOU WORK OUT THE NUMBERS. THE FORMULAS ARE ON THE SCREEN AND THE COMPUTER CHECKS YOU.") : TEXT("THE COMPUTER CALCULATES. YOU TURN THE KNOBS, LOOK AT THE MAP AND DECIDE."), Bx + 20, 578, 420, 14, 24, b ? Mid : Low);
		}
		break;
	}
	case EPage::Plan:
	{
		DrawFrame(P, B, *FString::Printf(TEXT("%s   %s"), S.Code, S.Title), Mode ? TEXT("LEFT RIGHT: CHANGE, SHIFT x10    ENTER: NUMBERS    H: WHY    M: MODE    BACKSPACE: BACK") : TEXT("LEFT RIGHT: CHANGE, SHIFT x10    ENTER: FILE IT    H: WHY    M: MODE    BACKSPACE: BACK"));
		P.Text(ModeName, 978, 84, 14, Mid, 2);
		DrawPlanMap(P);
		float Y = 128;
		int32 n = 0;
		for (int32 i = 0; i < S.In.Num(); ++i)
		{
			if (Hidden(i)) { continue; }
			const FA9NavInput& I = S.In[i];
			const bool b = n++ == Row;
			P.Text(I.Name, 590, Y, 13, b ? Full : Mid);
			P.Text(FString::Printf(TEXT("%.*f %s"), I.Dec, X[i], I.Unit), 978, Y + 22, 19, b ? Full : Mid, 2, b ? 1.3f : 1.f);
			const float U = static_cast<float>((X[i] - I.Min) / (I.Max - I.Min));
			P.Line(FVector2D(590, Y + 56), FVector2D(978, Y + 56), Low);
			for (int32 k = 0; k <= 10; ++k) { P.Line(FVector2D(590 + k * 38.8, Y + 52), FVector2D(590 + k * 38.8, Y + 56), Low); }
			P.Path({ FVector2D(590 + U * 388, Y + 55), FVector2D(583 + U * 388, Y + 68), FVector2D(597 + U * 388, Y + 68) }, b ? Full : Mid, 1.4f, true);
			Y += 92;
		}
		P.Line(FVector2D(590, Y), FVector2D(978, Y), Low);
		Y += 18;
		if (Mode == 0)
		{
			for (const FA9NavLine& L : Lines)
			{
				P.Text(L.Name, 590, Y, 12.5f, Mid);
				P.Text(L.Value, 950, Y, 13.5f, L.Mood == 2 ? (Blink < 0.6f ? Full : Low) : Full, 2);
				if (L.Mood == 1) { P.Path({ FVector2D(960, Y + 7), FVector2D(966, Y + 13), FVector2D(978, Y) }, Full, 1.3f); }
				if (L.Mood == 2) { P.Line(FVector2D(962, Y), FVector2D(976, Y + 13), Full, 1.4f); P.Line(FVector2D(976, Y), FVector2D(962, Y + 13), Full, 1.4f); }
				Y += 31;
			}
			const FString Why = Out.Grade ? FString::Printf(TEXT("THE PLAN WORKS: %s. PRESS ENTER TO FILE IT."), GradeName[Out.Grade]) : A9Ops::Trouble(Mission, Out);
			P.Wrap(Why, 590, FMath::Max(Y + 14, 590.f), 388, 14.5f, 25, Full);
		}
		else { P.Wrap(TEXT("CHOOSE THESE VALUES. THEN WORK OUT THE REST YOURSELF. THE COMPUTER DOES NOT SHOW THE RESULT BEFORE YOU HAVE IT."), 590, Y, 388, 14, 25, Mid); }
		break;
	}
	case EPage::Ask:
	{
		DrawFrame(P, B, *FString::Printf(TEXT("%s   %s"), S.Code, S.Title), A9Gamepad::IsPadActive() ? TEXT("UP DOWN: TURN THE DIGIT    RIGHT: NEXT DIGIT    LEFT: ERASE    ENTER: CHECK    BACKSPACE: BACK") : TEXT("TYPE A NUMBER OR A FORMULA     ENTER: CHECK     BACKSPACE: CHANGE THE PLAN"));
		P.Text(ModeName, 978, 84, 14, Mid, 2);
		float Xs = 46;
		for (int32 i = 0; i < S.In.Num(); ++i) { if (!Hidden(i) || AskDone == AskCount) { Xs += P.Text(FString::Printf(TEXT("%s %.*f %s"), S.In[i].Name, S.In[i].Dec, X[i], S.In[i].Unit), Xs, 128, 13, Mid) + 34; } }
		if (Mission == 5) { FString M; for (int32 i = 0; i < World.Pieces; ++i) { M += FString::Printf(TEXT("%s%.0f"), i ? TEXT(" + ") : TEXT("KG:  "), World.Kg[i]); } P.Text(M, 46, 154, 13, Mid); }
		float Y = 196;
		for (int32 i = 0; i < FMath::Min(AskCount, AskDone + 1); ++i)
		{
			const FA9NavAsk& Q = S.Ask[i];
			const bool b = i == AskDone;
			P.Text(FString::Printf(TEXT("%d"), i + 1), 46, Y, 17, b ? Full : Low);
			P.Text(AskText(i).ToUpper(), 82, Y, 15, b ? Full : Low);
			P.Text(Q.Formula, 82, Y + 32, 14, b ? Mid : Low);
			if (b)
			{
				P.Box(82, Y + 62, 700, 46, bWrong ? Full : Mid, bWrong ? 1.7f : 1.f);
				P.Text(Entry + (Blink < 0.5f ? TEXT("_") : TEXT("")), 98, Y + 76, 18, Full);
				P.Text(Q.Unit, 768, Y + 77, 15, Low, 2);
				double V = 0.0;
				if (Entry.Len() > 3 && A9Orbit::Calculate(*Entry, V)) { P.Text(FString::Printf(TEXT("= %.6g"), V), 978, Y + 77, 15, Mid, 2); }
				Y += 128;
			}
			else { P.Text(FString::Printf(TEXT("%.5g %s"), Right[i], Q.Unit), 978, Y + 30, 16, Full, 2); Y += 78; }
		}
		if (!Hint.IsEmpty()) { P.Wrap(Hint, 82, FMath::Max(Y + 10, 560.f), 880, 16, 28, Full); }
		if (AskDone == AskCount && Out.Grade == 0) { P.Text(A9Gamepad::Prompt(TEXT("ENTER: CHANGE THE PLAN")).ToUpper(), 82, 660, 15, Mid); }
		break;
	}
	case EPage::Result:
	{
		DrawFrame(P, B, TEXT("PLAN FILED"), TEXT("ENTER: NEXT     H: WHY IT WORKS"));
		P.Text(FString::Printf(TEXT("%s   %s"), S.Code, S.Title), 46, 134, 19, Full);
		P.Text(GradeName[FMath::Clamp(Out.Grade, 0, 3)], 978, 130, 26, Full, 2, 1.4f);
		if (Aether9CVars::IsSimpleMode())
		{
			float Q = P.Wrap(FString(S.IdeaText).ToUpper(), 46, 200, 920, 17, 31, Full) + 34;
			P.Text(Paid > 0.f ? FString::Printf(TEXT("THE PROGRAM PAYS %.0f M FOR THIS WORK."), Paid) : FString(TEXT("YOUR LOGBOOK KEEPS THIS PLAN.")), 46, FMath::Max(Q, 500.f), 18, Full);
			P.Text(A9Gamepad::Prompt(TEXT("ENTER: NEXT")).ToUpper(), 512, 620, 26, Blink < 0.6f ? Full : Mid, 1, 1.4f);
			break;
		}
		const int32 Seen = FMath::FloorToInt(Age * 6.f);
		float Y = 190;
		for (int32 i = 0; i < S.In.Num() + Lines.Num() && i <= Seen; ++i)
		{
			const bool b = i < S.In.Num();
			P.Text(b ? FString(S.In[i].Name) : Lines[i - S.In.Num()].Name, 46, Y, 14, Mid);
			P.Text(b ? FString::Printf(TEXT("%.*f %s"), S.In[i].Dec, X[i], S.In[i].Unit) : Lines[i - S.In.Num()].Value, 640, Y, 15, Full, 2);
			Y += 32;
		}
		if (Seen > S.In.Num() + Lines.Num())
		{
			P.Text(Paid > 0.f ? FString::Printf(TEXT("THE PROGRAM PAYS %.0f M FOR THIS WORK."), Paid) : FString(TEXT("YOUR LOGBOOK KEEPS THIS PLAN.")), 46, 520, 16, Full);
			if (Mission == 0) { P.Text(FString::Printf(TEXT("CARGO FLIGHTS NOW FLY THIS ROUTE: %.0f HOURS, %+.0f M EACH."), A9Ops::CargoHours(B), A9Ops::CargoExtra(B)), 46, 552, 16, Full); }
			P.Text(FString::Printf(TEXT("NEW IDEA IN THE LOGBOOK: %s"), S.Idea), 46, 600, 16, Mid);
		}
		break;
	}
	default: break;
	}
}
