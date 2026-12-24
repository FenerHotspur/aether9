// A9Moment.cpp

#include "Presentation/A9Moment.h"

const FA9MomentSpec& A9Moments::Spec(EA9Moment K)
{
	using S = EA9MomentStyle;
	static const FA9MomentSpec T[] = {
		{ TEXT("Enter"),       S::Sound,       TEXT("IMZ_Giris"),         0.6f, 2,  60.f, 20.f, false },
		{ TEXT("Accepted"),    S::Sound,       TEXT("IMZ_Kabul"),         2.6f, 6,   4.f, 10.f, false },
		{ TEXT("Started"),     S::Dossier,     TEXT("IMZ_Basla"),         8.6f, 7,  10.f, 40.f, true },
		{ TEXT("GoalNew"),     S::Mark,        TEXT("IMZ_HedefYeni"),     1.8f, 2,   4.f,  5.f, false },
		{ TEXT("GoalChanged"), S::Mark,        TEXT("IMZ_HedefDegisti"),  1.6f, 1,   6.f,  4.f, false },
		{ TEXT("GoalDone"),    S::Mark,        TEXT("IMZ_HedefBitti"),    2.0f, 3,   3.f,  6.f, false },
		{ TEXT("Complete"),    S::Ceremony,    TEXT("IMZ_Tamam"),        12.5f, 9,  15.f, 60.f, true },
		{ TEXT("Failed"),      S::Still,       TEXT("IMZ_Kayip"),         9.0f, 9,  15.f, 30.f, true },
		{ TEXT("Checkpoint"),  S::Mark,        TEXT("IMZ_Kontrol"),       2.0f, 2,  10.f,  6.f, false },
		{ TEXT("Place"),       S::Map,         TEXT("IMZ_Yer"),           8.4f, 5,  12.f, 30.f, true },
		{ TEXT("Milestone"),   S::Map,         TEXT("IMZ_Yer"),           8.4f, 6,  12.f, 30.f, true },
		{ TEXT("TechFound"),   S::Teleprinter, TEXT("IMZ_Buluntu"),       8.0f, 5,   8.f, 60.f, true },
		{ TEXT("TechReady"),   S::Teleprinter, TEXT("IMZ_Teknoloji"),     8.5f, 6,   8.f, 60.f, true },
		{ TEXT("Research"),    S::Teleprinter, TEXT("IMZ_Bilim"),         8.5f, 5,   8.f, 60.f, true },
		{ TEXT("BaseGrown"),   S::Survey,      TEXT("IMZ_Us"),            8.4f, 6,   8.f, 60.f, true },
		{ TEXT("MarsLanding"), S::Ceremony,    TEXT("IMZ_Mars"),         14.0f, 9,  15.f, 60.f, true },
		{ TEXT("Docking"),     S::Mark,        TEXT("IMZ_Kenetlenme"),    4.6f, 7,  10.f, 12.f, false },
		{ TEXT("AllClear"),    S::Mark,        TEXT("IMZ_Cozuldu"),       4.0f, 6,  20.f,  8.f, false },
		{ TEXT("CrewDeed"),    S::Letter,      TEXT("IMZ_Ekip"),          6.4f, 4,  20.f, 60.f, true },
		{ TEXT("Story"),       S::Letter,      TEXT("IMZ_Anlati"),        9.6f, 8,  20.f, 60.f, true } };
	static_assert(UE_ARRAY_COUNT(T) == static_cast<int32>(EA9Moment::Count));
	return T[FMath::Clamp(static_cast<int32>(K), 0, static_cast<int32>(EA9Moment::Count) - 1)];
}

float A9Moments::ExitAt(EA9Moment K)
{
	const FA9MomentSpec& S = Spec(K);
	switch (S.Style)
	{
	case EA9MomentStyle::Ceremony: return S.Seconds - 3.6f;     // satırlar sırayla ayrılır
	case EA9MomentStyle::Mark: return S.Seconds - 0.6f;
	case EA9MomentStyle::Sound: return S.Seconds;
	default: return S.Seconds - 2.0f;
	}
}

bool A9Moments::FQueue::Push(const FA9MomentCard& C, double Now)
{
	const int32 K = static_cast<int32>(C.Kind);
	if (!C.Key.IsEmpty() && Seen.Contains(C.Key)) { ++Dropped; return false; }
	if (bEver[K] && Now - Last[K] < Spec(C.Kind).Gap) { ++Dropped; return false; }
	if (!C.Key.IsEmpty()) { Seen.Add(C.Key); }
	bEver[K] = true;
	Last[K] = Now;
	FA9MomentCard N = C;
	N.At = Now;
	// Önemli olan öne geçer; eşitlerde sıra korunur.
	int32 I = 0;
	while (I < Line.Num() && Spec(Line[I].Kind).Priority >= Spec(C.Kind).Priority) { ++I; }
	Line.Insert(N, I);
	if (Line.Num() > 5) { Line.SetNum(5); ++Dropped; }
	return true;
}

bool A9Moments::FQueue::Tick(double Now, bool bOpen)
{
	if (bShowing)
	{
		if (!bRush && Line.Num() && Spec(Line[0].Kind).Priority >= 8 && Spec(Line[0].Kind).Priority > Spec(Card.Kind).Priority)
		{
			// Kart hemen kaybolmaz: kendi çıkışını şimdi yapar.
			const double Exit = ExitAt(Card.Kind);
			if (Now - Began < Exit) { Began = Now - Exit; Ends = Began + Spec(Card.Kind).Seconds; }
			bRush = true;
		}
		if (Now < Ends) { return false; }
		bShowing = bRush = false;
		Rest = Now + 0.7;                 // iki an arasında bir nefes
	}
	for (int32 i = Line.Num() - 1; i >= 0; --i) { if (Now - Line[i].At > Spec(Line[i].Kind).Patience) { Line.RemoveAt(i); ++Dropped; } }
	if (!bOpen || Now < Rest || Line.Num() == 0) { return false; }
	Card = Line[0];
	Line.RemoveAt(0);
	Began = Now;
	Ends = Now + Spec(Card.Kind).Seconds;
	bShowing = true;
	++Shown;
	return true;
}

void A9Moments::FScore::Tick(float Dt, float Raw, bool bExploring, bool bHush)
{
	// Tehlike hızlı gelir, yavaş gider: müzik oyuncudan önce rahatlamaz.
	Danger += (FMath::Clamp(Raw, 0.f, 1.f) - Danger) * (1.f - FMath::Exp(-Dt / (Raw > Danger ? 1.6f : 6.f)));
	const bool bCalm = Danger < 0.08f && Raw <= 0.f;
	Quiet = bCalm && bExploring ? Quiet + Dt : 0.f;
	if (!bCalm || !bExploring) { Breath = 0.f; }
	if (Breath > 0.f) { Breath -= Dt; if (Breath <= 0.f) { Quiet = 0.f; } }
	else if (Quiet > Next)
	{
		Breath = 48.f;
		++Played;
		Next = 260.f + 130.f * FMath::Frac(0.618034f * Played);     // dört buçuk ile altı buçuk dakika arasında sessizlik
	}
	const float Swell = Breath > 0.f ? FMath::SmoothStep(0.f, 9.f, FMath::Min(48.f - Breath, Breath)) : 0.f, Hush = bHush ? 0.22f : 1.f;
	const float Want[4] = { Swell * Hush, Swell * (Played % 2 ? 1.f : 0.6f) * Hush, FMath::SmoothStep(0.10f, 0.50f, Danger) * Hush, FMath::SmoothStep(0.55f, 0.95f, Danger) * Hush };
	for (int32 i = 0; i < 4; ++i) { Level[i] += (Want[i] - Level[i]) * (1.f - FMath::Exp(-Dt / (Want[i] > Level[i] ? 1.4f : 2.2f))); if (Level[i] < 0.0015f && Want[i] <= 0.f) { Level[i] = 0.f; } }
}

bool A9Moments::SelfTest(FString& Out)
{
	FString Bad;
	auto Say = [&Bad](bool b, const TCHAR* W) { if (!b) { Bad += FString(TEXT(" ")) + W; } };
	auto Make = [](EA9Moment K, const TCHAR* Key) { FA9MomentCard C; C.Kind = K; C.Key = Key; return C; };
	// Aynı olay bir kez; iki kart hiç üst üste binmez; önemli olan önce.
	FQueue Q;
	Say(Q.Push(Make(EA9Moment::GoalDone, TEXT("a")), 0.0) && !Q.Push(Make(EA9Moment::GoalDone, TEXT("a")), 100.0), TEXT("tekrar"));
	Q.Push(Make(EA9Moment::Place, TEXT("b")), 0.1);
	Q.Push(Make(EA9Moment::Complete, TEXT("c")), 0.2);
	Say(!Q.Tick(0.3, false) && Q.Current() == nullptr, TEXT("menude"));
	Say(Q.Tick(0.4, true) && Q.Current()->Kind == EA9Moment::Complete, TEXT("oncelik"));
	int32 Starts = 1; double LastStart = 0.4, Least = 99.0;
	for (double t = 0.5; t < 40.0; t += 0.05) { if (Q.Tick(t, true)) { ++Starts; Least = FMath::Min(Least, t - LastStart); LastStart = t; } }
	Say(Starts == 2 && Least > 12.5, TEXT("sira"));                       // hedef 6 saniyede bayatladı, yer adı gösterildi
	// Görev kaybı ekrandakini keser ama çıkışını yaptırır.
	FQueue R;
	R.Push(Make(EA9Moment::BaseGrown, TEXT("x")), 0.0); R.Tick(0.0, true);
	R.Push(Make(EA9Moment::Failed, TEXT("y")), 1.0);
	double Came = -1.0;
	for (double t = 1.0; t < 12.0 && Came < 0.0; t += 0.05) { if (R.Tick(t, true)) { Came = t; } }
	Say(Came > 2.5 && Came < 4.0, TEXT("kesme"));
	// Müzik: olay yokken uzun süre sessiz, tehlikede katman katman gelir, geçince söner.
	FScore M; float Silent = 0.f;
	for (int32 i = 0; i < 60 * 1200; ++i) { M.Tick(1.f / 60.f, 0.f, true, false); Silent += M.IsSilent() ? 1.f / 60.f : 0.f; }
	Say(Silent > 900.f && M.Played >= 2, TEXT("sessizlik"));
	FScore D;
	for (int32 i = 0; i < 60 * 12; ++i) { D.Tick(1.f / 60.f, 0.4f, true, false); }
	const bool bOne = D.Level[2] > 0.4f && D.Level[3] < 0.05f;
	for (int32 i = 0; i < 60 * 12; ++i) { D.Tick(1.f / 60.f, 1.f, true, false); }
	const bool bTwo = D.Level[2] > 0.95f && D.Level[3] > 0.9f;
	for (int32 i = 0; i < 60 * 45; ++i) { D.Tick(1.f / 60.f, 0.f, true, false); }
	Say(bOne && bTwo && D.IsSilent(), TEXT("gerilim"));
	for (int32 i = 0; i < static_cast<int32>(EA9Moment::Count); ++i) { const FA9MomentSpec& S = Spec(static_cast<EA9Moment>(i)); Say(S.Sound && S.Seconds > 0.f && ExitAt(static_cast<EA9Moment>(i)) > 0.f, S.Name); }
	Out = FString::Printf(TEXT("yirmi dakikada %.0f sn sessiz, %d sakin parca; kesme %.1f s;%s"), Silent, M.Played, Came, Bad.IsEmpty() ? TEXT(" tamam") : *(FString(TEXT(" SORUN:")) + Bad));
	return Bad.IsEmpty();
}
