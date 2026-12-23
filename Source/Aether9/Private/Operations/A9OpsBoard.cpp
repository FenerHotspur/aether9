// A9OpsBoard.cpp

#include "Operations/A9OpsBoard.h"

#include "Moonbase/A9BaseSim.h"
#include "Operations/A9Operations.h"
#include "Operations/A9VectorPen.h"

const A9OpsBoard::FPhoto A9OpsBoard::Photos[4] = { { 560, 74, 142, -2.f }, { 700, 62, 150, 1.6f }, { 34, 372, 132, -3.f }, { 172, 414, 118, 2.4f } };

namespace
{
	const FLinearColor Ink(0.030f, 0.032f, 0.042f, 0.92f), Pencil(0.09f, 0.09f, 0.10f, 0.78f), Red(0.42f, 0.030f, 0.022f, 0.86f), Blue(0.035f, 0.070f, 0.22f, 0.86f);
	const FLinearColor White(0.70f, 0.68f, 0.61f, 1.f), Lined(0.70f, 0.66f, 0.50f, 1.f), Yellow(0.66f, 0.52f, 0.20f, 1.f);

	/** Kâğıt: gölge, yaprak, kenar kararması, toplu iğne. */
	void Sheet(FA9VectorPen& P, float X, float Y, float Wd, float Ht, float Deg, const FLinearColor& C, int32 Pins, const FLinearColor& Pin)
	{
		P.Push(FVector2D(X, Y), Deg);
		const FLinearColor S0(0.f, 0.f, 0.f, 0.36f), S1(0.f, 0.f, 0.f, 0.f);
		P.Quad(FVector2D(3, Ht), FVector2D(Wd + 2, Ht), FVector2D(Wd + 8, Ht + 9), FVector2D(8, Ht + 9), S0, S1);
		P.Quad(FVector2D(Wd, 3), FVector2D(Wd, Ht + 1), FVector2D(Wd + 7, Ht + 7), FVector2D(Wd + 7, 8), S0, S1);
		P.Fill(0, 0, Wd, Ht, C);
		const FLinearColor D(0.22f, 0.16f, 0.08f, 0.10f), Z(0.22f, 0.16f, 0.08f, 0.f);
		P.Quad(FVector2D(0, Ht), FVector2D(Wd, Ht), FVector2D(Wd, Ht - 16), FVector2D(0, Ht - 16), D, Z);
		P.Quad(FVector2D(Wd, 0), FVector2D(Wd, Ht), FVector2D(Wd - 12, Ht), FVector2D(Wd - 12, 0), D, Z);
		auto Tack = [&](float Tx, float Ty) { for (int32 i = 0; i < 3; ++i) { P.Circle(FVector2D(Tx + 1.6f, Ty + 2.2f), 1.f + i * 1.3f, FLinearColor(0.f, 0.f, 0.f, 0.22f), 1.2f); } for (int32 i = 0; i < 4; ++i) { P.Circle(FVector2D(Tx, Ty), 0.4f + i * 0.9f, Pin, 1.2f); } P.Circle(FVector2D(Tx - 1.0f, Ty - 1.1f), 0.5f, FLinearColor(1.f, 1.f, 1.f, 0.6f), 0.7f); };
		if (Pins == 1) { Tack(Wd * 0.5f, 7); } else if (Pins == 2) { Tack(8, 8); Tack(Wd - 8, 8); }
	}
	void Tick(FA9VectorPen& P, float X, float Y, const FLinearColor& C) { P.Path({ FVector2D(X, Y + 5), FVector2D(X + 4, Y + 10), FVector2D(X + 13, Y - 3) }, C, 1.3f); }
	int32 NextJob(const FA9BaseRecord& B) { for (int32 i = 0; i < A9Ops::N; ++i) { if (A9Ops::Best(B, i) == 0 && A9Ops::Locked(B, i).IsEmpty()) { return i; } } return B.Ops.Log.Num() ? B.Ops.Log.Last().Mission : 0; }
}

uint32 A9OpsBoard::Stamp(const FA9BaseRecord& B)
{
	return static_cast<uint32>(FMath::FloorToInt32(B.Hours / 24.f)) * 7919u + B.Ops.Log.Num() * 131u + A9Ops::DoneCount(B) * 17u + B.Ops.Stage * 5u + static_cast<uint32>(B.Flight.State) * 1009u + NextJob(B) * 3u;
}

void A9OpsBoard::Under(FA9VectorPen& P)
{
	for (const FPhoto& F : Photos)
	{
		P.Push(FVector2D(F.X, F.Y), F.Deg);
		const float Ht = F.Size * 0.75f;
		const FLinearColor S0(0.f, 0.f, 0.f, 0.40f), S1(0.f, 0.f, 0.f, 0.f);
		P.Quad(FVector2D(0, Ht), FVector2D(F.Size, Ht), FVector2D(F.Size + 8, Ht + 10), FVector2D(8, Ht + 10), S0, S1);
		P.Quad(FVector2D(F.Size, 0), FVector2D(F.Size, Ht), FVector2D(F.Size + 7, Ht + 6), FVector2D(F.Size + 7, 8), S0, S1);
		P.Fill(-4, -4, F.Size + 8, Ht + 8, FLinearColor(0.74f, 0.73f, 0.69f));
	}
	P.Pop();
}

void A9OpsBoard::Over(FA9VectorPen& P, const FA9BaseRecord& B)
{
	const int32 Job = NextJob(B);
	const FA9NavMission& M = A9Ops::Missions()[Job];
	const FA9NavPlan* Last = B.Ops.Log.Num() ? &B.Ops.Log.Last() : nullptr;
	const double Now = A9Ops::Today(B);
	const FLinearColor PinR(0.45f, 0.02f, 0.02f), PinB(0.02f, 0.06f, 0.30f), PinG(0.03f, 0.20f, 0.05f), PinY(0.60f, 0.34f, 0.02f);

	for (const FPhoto& F : Photos) { P.Push(FVector2D(F.X, F.Y), F.Deg); for (int32 i = 0; i < 4; ++i) { P.Circle(FVector2D(F.Size * 0.5f, 5), 0.4f + i * 0.9f, PinR, 1.2f); } }

	// Plaka
	P.Push(FVector2D(292, 12), 0.f);
	P.Fill(2, 3, 440, 40, FLinearColor(0.f, 0.f, 0.f, 0.4f));
	P.Fill(0, 0, 440, 40, FLinearColor(0.55f, 0.54f, 0.50f));
	P.Box(3, 3, 434, 34, Ink, 0.7f);
	P.Text(TEXT("LUNAR MISSION OPERATIONS"), 220, 8, 13, Ink, 1, 1.5f);
	P.Text(FString::Printf(TEXT("MISSION BOARD   STAGE %02d"), FMath::Max(1, B.Ops.Stage)), 220, 26, 7.5f, Ink, 1);

	// Sıradaki görevin sayfası: uçuş planı düzeni
	Sheet(P, 26, 70, 292, 284, -0.7f, White, 2, PinB);
	P.Text(TEXT("NAV"), 18, 14, 9, Ink, 0, 1.3f);
	P.Text(TEXT("FLIGHT PLAN"), 134, 13, 10, Ink, 1, 1.5f);
	P.Text(FString::Printf(TEXT("MISSION %s"), M.Code), 276, 15, 7.5f, Ink, 2, 1.2f);
	P.Text(M.Title, 146, 32, 8.5f, Ink, 1, 1.2f);
	P.Line(FVector2D(16, 48), FVector2D(276, 48), Ink, 0.7f);
	{
		// Şekil: iki yörünge, varış noktası, önde gitme açısı.
		const FVector2D O(120, 142);
		P.Circle(O, 9, Ink); P.Circle(O, 80, Ink, 0.8f); P.Line(O - FVector2D(96, 0), O + FVector2D(96, 0), Ink, 0.6f); P.Dash(O, O + FVector2D(0, -92), Ink, 5, 4, 0.6f);
		TArray<FVector2D> T;
		for (int32 i = 0; i <= 26; ++i) { const float U = i / 26.f, A = FMath::DegreesToRadians(90.f - 172.f * U), R = 13.f / (1.f - 0.838f * FMath::Pow(U, 0.62f)); T.Add(O + FVector2D(FMath::Cos(A) * FMath::Min(R, 80.f), FMath::Sin(A) * FMath::Min(R, 80.f))); }
		P.Path(T, Ink, 1.2f);
		P.Circle(O + FVector2D(11, -79), 6, Ink); P.Circle(O + FVector2D(66, -46), 6, Ink, 0.7f);
		P.Circle(O, 90, Ink, 0.7f, -80.f, -36.f);
		P.Text(TEXT("ARRIVAL"), 144, 50, 6.5f, Ink); P.Text(TEXT("DEPARTURE"), 196, 100, 6.5f, Ink); P.Text(TEXT("LEAD"), 182, 66, 6.5f, Ink); P.Text(TEXT("EARTH"), 134, 148, 6.5f, Ink);
		P.Text(TEXT("FIGURE 1-1"), 120, 230, 6.5f, Ink, 1);
	}
	{
		// Sorulan büyüklükler: boş kutular ya da son planın sayıları
		P.Box(196, 122, 84, 104, Ink, 0.8f);
		const bool bHave = Last && Last->Mission == Job;
		const float V[] = { bHave ? Last->X0 : 0.f, bHave ? Last->X1 : 0.f, bHave ? Last->X2 : 0.f };
		for (int32 i = 0; i < M.In.Num(); ++i)
		{
			const float Y = 130 + i * 32;
			P.Text(FString::Printf(TEXT("X%d"), i + 1), 202, Y, 6.5f, Ink);
			for (int32 k = 0; k < 4; ++k) { P.Line(FVector2D(216 + k * 15, Y + 18), FVector2D(227 + k * 15, Y + 18), Ink, 0.7f); }
			if (bHave) { P.Text(FString::Printf(TEXT("%.*f"), M.In[i].Dec, V[i]), 246, Y + 6, 10, Blue, 1, 1.f, 0.8f); }
		}
		P.Text(bHave ? TEXT("FILED") : TEXT("OPEN"), 238, 212, 8, bHave ? Red : Pencil, 1, 1.4f);
	}
	P.Wrap(FString(M.Order).ToUpper(), 18, 244, 262, 6.6f, 11.5f, Ink);

	// Görev listesi
	Sheet(P, 334, 74, 204, 204, 0.8f, Lined, 1, PinG);
	for (int32 i = 0; i < 9; ++i) { P.Line(FVector2D(6, 38 + i * 19), FVector2D(198, 38 + i * 19), FLinearColor(0.10f, 0.20f, 0.42f, 0.30f), 0.6f); }
	P.Text(TEXT("what we must work out"), 16, 20, 9.5f, Blue, 0, 1.f, 1.1f);
	for (int32 i = 0; i < A9Ops::N; ++i)
	{
		const float Y = 43 + i * 19;
		const bool bOpen = A9Ops::Locked(B, i).IsEmpty();
		P.Text(FString::Printf(TEXT("%d  %s"), i + 1, *FString(A9Ops::Missions()[i].Title).ToLower()), 14, Y, 7.6f, bOpen ? Blue : FLinearColor(0.035f, 0.070f, 0.22f, 0.40f), 0, 1.f, 0.9f);
		if (A9Ops::Best(B, i)) { Tick(P, 182, Y, Red); }
	}
	if (Job < A9Ops::N && A9Ops::Best(B, Job) == 0) { P.Path({ FVector2D(8, 41 + Job * 19), FVector2D(100, 38 + Job * 19), FVector2D(192, 42 + Job * 19), FVector2D(194, 53 + Job * 19), FVector2D(100, 57 + Job * 19), FVector2D(7, 54 + Job * 19) }, Red, 1.f, true); }

	// Son hesap: elle
	Sheet(P, 322, 296, 226, 250, -1.4f, White, 2, PinY);
	P.Text(TEXT("last calculation"), 20, 20, 11, Pencil, 0, 1.f, 1.2f);
	P.Line(FVector2D(18, 38), FVector2D(150, 37), Pencil);
	if (Last)
	{
		const FA9NavMission& Q = A9Ops::Missions()[Last->Mission % A9Ops::N];
		float Y = 52;
		auto Put = [&](const FString& T, const FLinearColor& C) { P.Text(T, 20, Y, 10, C, 0, 1.f, 1.2f); Y += 24; };
		Put(FString::Printf(TEXT("%s  %s"), Q.Code, *FString(Q.Title).ToLower()), Pencil);
		const float V[] = { Last->X0, Last->X1, Last->X2 };
		for (int32 i = 0; i < Q.In.Num(); ++i) { Put(FString::Printf(TEXT("x%d = %.*f %s"), i + 1, Q.In[i].Dec, V[i], *FString(Q.In[i].Unit).ToLower()), Pencil); }
		Put(FString::Printf(TEXT("dv = %.2f km/s"), Last->Dv), Pencil);
		Put(FString::Printf(TEXT("fuel = %.0f kg"), Last->Prop), Pencil);
		P.Text(Last->Grade == 3 ? TEXT("excellent!") : (Last->Grade == 2 ? TEXT("good") : TEXT("it works")), 120, Y + 10, 15, Red, 0, 1.3f, 1.4f);
		P.Path({ FVector2D(116, Y + 33), FVector2D(160, Y + 31), FVector2D(208, Y + 34) }, Red, 1.2f);
	}
	else
	{
		P.Text(TEXT("v = sqrt( mu / r )"), 20, 56, 11, Pencil, 0, 1.f, 1.2f); P.Text(TEXT("398600 / 6563 = 60.7"), 20, 84, 10, Pencil, 0, 1.f, 1.2f); P.Text(TEXT("v = 7.79 km/s"), 20, 110, 11, Pencil, 0, 1.f, 1.2f); P.Box(14, 104, 122, 24, Red, 1.1f);
		P.Text(TEXT("the Moon: 13 deg a day"), 20, 150, 10, Pencil, 0, 1.f, 1.2f); P.Text(TEXT("3 days -> 40 deg!"), 20, 176, 10, Red, 0, 1.f, 1.2f); P.Text(TEXT("aim ahead of it"), 20, 206, 12, Red, 0, 1.2f, 1.3f);
	}

	// Takvim: gerçek ay, geçen günler çizili, kargo inişi işaretli
	{
		int Y, Mo, D;
		A9Orbit::DateFromDays(Now, Y, Mo, D);
		const double First = A9Orbit::DaysFromDate(Y, Mo, 1);
		const int32 Lead = ((FMath::FloorToInt(First + 0.75) + 5) % 7 + 7) % 7;   // 1 Ocak 2000 cumartesi; pazartesi = 0
		const int32 Len = FMath::RoundToInt(A9Orbit::DaysFromDate(Mo == 12 ? Y + 1 : Y, Mo == 12 ? 1 : Mo + 1, 1) - First);
		Sheet(P, 566, 214, 206, 176, 1.1f, White, 2, PinR);
		P.Text(TEXT("CARGO AND LAUNCH WINDOWS"), 103, 14, 7.2f, Ink, 1, 1.2f);
		P.Text(A9Ops::DateText(Now).RightChop(3), 103, 28, 10, Ink, 1, 1.4f);
		const TCHAR* const Wk = TEXT("MTWTFSS");
		for (int32 i = 0; i < 7; ++i) { P.Text(FString::Chr(Wk[i]), 22 + i * 27, 46, 7, i > 4 ? Red : Ink, 1); }
		for (int32 i = 0; i <= 6; ++i) { P.Line(FVector2D(8, 58 + i * 18), FVector2D(198, 58 + i * 18), Ink, 0.5f); }
		for (int32 i = 0; i <= 7; ++i) { P.Line(FVector2D(8 + i * 27.1f, 58), FVector2D(8 + i * 27.1f, 166), Ink, 0.5f); }
		const float Eta = A9Base::HoursToLanding(B);
		const double Lands = Eta >= 0.f ? Now + Eta / 24.0 : -1.0;
		for (int32 i = 1; i <= Len; ++i)
		{
			const int32 C = (Lead + i - 1) % 7, R = (Lead + i - 1) / 7;
			const float Cx = 21.5f + C * 27.1f, Cy = 63 + R * 18;
			P.Text(FString::Printf(TEXT("%d"), i), Cx, Cy, 7.5f, C > 4 ? Red : Ink, 1);
			if (i < D) { P.Line(FVector2D(Cx - 9, Cy + 10), FVector2D(Cx + 9, Cy - 2), Pencil, 0.8f); }
			if (i == D) { P.Box(Cx - 11, Cy - 3, 22, 14, Blue, 1.1f); }
			if (Lands >= 0.0 && FMath::FloorToInt(Lands - First) == i - 1) { P.Circle(FVector2D(Cx, Cy + 4), 9, Red, 1.3f); P.Circle(FVector2D(Cx + 0.8f, Cy + 4.6f), 9.6f, Red, 0.8f, 20.f, 330.f); }
		}
	}
	// Mars pencereleri (gerçek hesap: yakıtı en az isteyen günler)
	Sheet(P, 790, 206, 200, 138, -1.0f, Lined, 1, PinB);
	P.Text(TEXT("windows to Mars"), 16, 20, 11, Blue, 0, 1.f, 1.1f);
	P.Text(TEXT("25 dec 2030   283 days"), 16, 46, 9, Blue, 0, 1.f, 1.f); P.Text(TEXT("17 apr 2033   200 days"), 16, 68, 9, Blue, 0, 1.f, 1.f); P.Text(TEXT("28 jun 2035   202 days"), 16, 90, 9, Blue, 0, 1.f, 1.f);
	P.Text(TEXT("one chance in 780 days"), 16, 114, 9, Red, 0, 1.f, 1.f);

	// Kargo kartı
	Sheet(P, 786, 362, 206, 96, 1.5f, White, 1, PinG);
	P.Text(TEXT("NEXT CARGO"), 16, 18, 8, Ink, 0, 1.3f);
	{
		const float Eta = A9Base::HoursToLanding(B);
		P.Text(Eta >= 0.f ? FString::Printf(TEXT("lands in %.0f hours"), Eta) : FString(TEXT("nothing on the way")), 16, 38, 10, Pencil, 0, 1.f, 1.1f);
		P.Text(FString::Printf(TEXT("route: %.0f hours"), A9Ops::CargoHours(B)), 16, 60, 10, Pencil, 0, 1.f, 1.1f);
	}
	// Sarı notlar
	Sheet(P, 566, 416, 104, 96, -2.2f, Yellow, 0, PinR);
	P.Text(TEXT("check the"), 12, 16, 10, Ink, 0, 1.f, 1.1f); P.Text(TEXT("units first."), 12, 34, 10, Ink, 0, 1.f, 1.1f); P.Text(TEXT("always."), 12, 52, 10, Ink, 0, 1.f, 1.1f); P.Text(TEXT("- M.S."), 58, 74, 9, Ink, 0, 1.f, 1.1f);
	Sheet(P, 690, 432, 84, 78, 3.0f, Yellow, 0, PinR);
	P.Text(TEXT("1 AU ="), 10, 16, 9, Ink, 0, 1.f, 1.f); P.Text(TEXT("149.6"), 10, 34, 11, Ink, 0, 1.f, 1.f); P.Text(TEXT("million km"), 10, 54, 8, Ink, 0, 1.f, 1.f);
	Sheet(P, 806, 478, 176, 74, -1.6f, White, 1, PinY);
	P.Text(TEXT("STAGE"), 14, 18, 7, Ink, 0, 1.2f);
	P.Wrap(A9Ops::NextStage(B), 14, 32, 154, 7.2f, 13, Ink);
	P.Pop();
}
