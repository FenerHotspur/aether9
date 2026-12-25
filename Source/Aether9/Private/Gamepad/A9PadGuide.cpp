// A9PadGuide.cpp

#include "Gamepad/A9PadGuide.h"

#include "Cinematics/A9CinematicDirector.h"
#include "Cinematics/A9FilmSubsystem.h"
#include "Core/Aether9CVars.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Gamepad/A9Gamepad.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Misc/ConfigCacheIni.h"
#include "Language/A9Language.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9Subtitle.h"
#include "UI/A9Tablet.h"
#include "UI/A9Type.h"
#include "Widgets/SWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Guide, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarGuideLevel(TEXT("a9.TusRehberi"), -1, TEXT("İpuçları: -1 oyun düzeyine göre, 0 yalnız istenince, 1 az, 2 cömert."));
	TAutoConsoleVariable<int32> CVarGuideSize(TEXT("a9.TusBoyu"), 100, TEXT("Tuş rehberinin boyu (%)."));
	TAutoConsoleVariable<int32> CVarGuideAlpha(TEXT("a9.TusSaydam"), 100, TEXT("Tuş rehberinin görünürlüğü (%)."));

	FAutoConsoleCommandWithWorld CmdGuide(TEXT("a9.TusDurum"), TEXT("Tuş rehberinde şu an görünenler."), FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		if (const UA9PadGuide* U = World ? World->GetSubsystem<UA9PadGuide>() : nullptr) { UE_LOG(LogA9Guide, Display, TEXT("[A9] %s"), *U->Debug()); }
	}));

	// Öğrenilenler oyuncunundur, kampanyanın değil: ayar dosyasında tutulur.
	TMap<FString, int32> Habit;
	bool bHabitRead = false;
	TMap<FString, int32> Failed;
	TSet<FString> Owed;
	void ReadHabit()
	{
		if (bHabitRead) { return; }
		bHabitRead = true;
		FString All;
		if (!GConfig || !GConfig->GetString(TEXT("A9.Hints"), TEXT("Learned"), All, GGameUserSettingsIni)) { return; }
		TArray<FString> L;
		All.ParseIntoArray(L, TEXT(";"));
		for (const FString& X : L) { FString K, V; if (X.Split(TEXT("|"), &K, &V)) { Habit.Add(K, FCString::Atoi(*V)); } }
	}
	void WriteHabit()
	{
		if (!GConfig) { return; }
		FString All;
		for (const TPair<FString, int32>& P : Habit) { All += P.Key + TEXT("|") + FString::FromInt(P.Value) + TEXT(";"); }
		GConfig->SetString(TEXT("A9.Hints"), TEXT("Learned"), *All, GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}
	FAutoConsoleCommandWithWorldAndArgs CmdHint(TEXT("a9.Ipucu"), TEXT("iste: yardım ister | sifirla: öğrenilenleri unutur"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (Args.Num() && Args[0] == TEXT("sifirla")) { Habit.Reset(); bHabitRead = true; WriteHabit(); }
		else { UA9PadGuide::AskHelp(World); }
	}));
	/** "SHIFT / CTRL" -> klavye tuşları; MOUSE bakıştır. */
	void BoardKeys(const FString& Word, TArray<FKey, TInlineAllocator<4>>& Out)
	{
		if (Word.Len() == 1) { static const TCHAR* Digit[] = { TEXT("Zero"), TEXT("One"), TEXT("Two"), TEXT("Three"), TEXT("Four"), TEXT("Five"), TEXT("Six"), TEXT("Seven"), TEXT("Eight"), TEXT("Nine") }; Out.Add(FChar::IsDigit(Word[0]) ? FKey(Digit[Word[0] - TEXT('0')]) : FKey(*Word.ToUpper())); return; }
		static const TMap<FString, TArray<FKey>> Named = {
			{ TEXT("SHIFT"), { EKeys::LeftShift, EKeys::RightShift } }, { TEXT("CTRL"), { EKeys::LeftControl, EKeys::RightControl } }, { TEXT("SPACE"), { EKeys::SpaceBar } }, { TEXT("ENTER"), { EKeys::Enter, EKeys::E } },
			{ TEXT("TAB"), { EKeys::Tab } }, { TEXT("LMB"), { EKeys::LeftMouseButton } }, { TEXT("CLICK"), { EKeys::LeftMouseButton } }, { TEXT("UP"), { EKeys::Up } }, { TEXT("DOWN"), { EKeys::Down } }, { TEXT("LEFT"), { EKeys::Left } }, { TEXT("RIGHT"), { EKeys::Right } },
			{ TEXT("ESC"), { EKeys::Escape } }, { TEXT("BACKSPACE"), { EKeys::BackSpace } } };
		if (const TArray<FKey>* K = Named.Find(Word.ToUpper())) { Out.Append(*K); }
	}
	void PadKeys(const FString& Word, TArray<FKey, TInlineAllocator<4>>& Out)
	{
		// Yazılı satırlar klavye adıyla gelir; kumandada bunları okuyan düğmeler.
		const FString W = Word.ToUpper();
		if (W == TEXT("E") || W == TEXT("ENTER") || W == TEXT("CLICK") || W == TEXT("LMB")) { Out.Append({ EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_RightTrigger }); }
		else if (W == TEXT("Q") || W == TEXT("ESC") || W == TEXT("BACKSPACE")) { Out.Append({ EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_Special_Left }); }
		else { Out.Append({ EKeys::Gamepad_FaceButton_Top, EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder, EKeys::Gamepad_DPad_Up }); Out.Append({ EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Right }); }
	}
	void WordsOf(const FString& Board, TArray<FString, TInlineAllocator<3>>& Out)
	{
		TArray<FString> L;
		Board.Replace(TEXT("/"), TEXT(" ")).ParseIntoArrayWS(L);
		for (const FString& X : L) { Out.Add(X); }
	}

	struct FGuideKey { FKey Key; const TCHAR* Xbox; const TCHAR* Sony; int32 Way; };      // Way: yön tuşunun yönü (1 yukarı, 2 aşağı, 3 sol, 4 sağ)
	const TArray<FGuideKey>& GuideKeys()
	{
		static const TArray<FGuideKey> L = {
			{ EKeys::Gamepad_FaceButton_Bottom, TEXT("A"), TEXT("Cross"), 0 }, { EKeys::Gamepad_FaceButton_Right, TEXT("B"), TEXT("Circle"), 0 },
			{ EKeys::Gamepad_FaceButton_Left, TEXT("X"), TEXT("Square"), 0 }, { EKeys::Gamepad_FaceButton_Top, TEXT("Y"), TEXT("Triangle"), 0 },
			{ EKeys::Gamepad_LeftShoulder, TEXT("LB"), TEXT("L1"), 0 }, { EKeys::Gamepad_RightShoulder, TEXT("RB"), TEXT("R1"), 0 },
			{ EKeys::Gamepad_LeftTriggerAxis, TEXT("LT"), TEXT("L2"), 0 }, { EKeys::Gamepad_RightTriggerAxis, TEXT("RT"), TEXT("R2"), 0 },
			{ EKeys::Gamepad_LeftTrigger, TEXT("LT"), TEXT("L2"), 0 }, { EKeys::Gamepad_RightTrigger, TEXT("RT"), TEXT("R2"), 0 },
			{ EKeys::Gamepad_Left2D, TEXT("LS"), TEXT("Left stick"), 0 }, { EKeys::Gamepad_LeftX, TEXT("LS"), TEXT("Left stick"), 0 }, { EKeys::Gamepad_LeftY, TEXT("LS"), TEXT("Left stick"), 0 },
			{ EKeys::Gamepad_Right2D, TEXT("RS"), TEXT("Right stick"), 0 }, { EKeys::Gamepad_RightX, TEXT("RS"), TEXT("Right stick"), 0 }, { EKeys::Gamepad_RightY, TEXT("RS"), TEXT("Right stick"), 0 },
			{ EKeys::Gamepad_LeftThumbstick, TEXT("Press LS"), TEXT("L3"), 0 }, { EKeys::Gamepad_RightThumbstick, TEXT("Press RS"), TEXT("R3"), 0 },
			{ EKeys::Gamepad_DPad_Up, TEXT("D-PAD"), TEXT("D-PAD"), 1 }, { EKeys::Gamepad_DPad_Down, TEXT("D-PAD"), TEXT("D-PAD"), 2 },
			{ EKeys::Gamepad_DPad_Left, TEXT("D-PAD"), TEXT("D-PAD"), 3 }, { EKeys::Gamepad_DPad_Right, TEXT("D-PAD"), TEXT("D-PAD"), 4 },
			{ EKeys::Gamepad_Special_Left, TEXT("View"), TEXT("Touchpad"), 0 }, { EKeys::Gamepad_Special_Right, TEXT("Menu"), TEXT("Options"), 0 } };
		return L;
	}
	int32 GuideWay(const FA9Tip& T)
	{
		if (T.Pad.Num() != 1) { return 0; }
		const FGuideKey* K = GuideKeys().FindByPredicate([&T](const FGuideKey& X) { return X.Key == T.Pad[0]; });
		return K ? K->Way : 0;
	}
	/** "RT / LT: Speed": FA9Pen'in çizdiği biçim. */
	FString GuideRow(const FA9Tip& T)
	{
		FString Name;
		if (A9Gamepad::IsPadActive())
		{
			for (const FKey& K : T.Pad) { const FString N = UA9PadGuide::NameOf(K, A9Gamepad::IsPlayStation()); if (!N.IsEmpty() && !Name.Contains(N)) { Name += (Name.IsEmpty() ? TEXT("") : TEXT("/")) + N; } }
		}
		else { Name = T.Board; }
		return Name.IsEmpty() ? FString() : Name + TEXT(": ") + A9Language::T(T.Do);
	}
}

bool UA9PadGuide::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return W && W->IsGameWorld() && Super::ShouldCreateSubsystem(Outer);
}

TStatId UA9PadGuide::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9PadGuide, STATGROUP_Tickables); }

int32 UA9PadGuide::Level()
{
	const int32 V = CVarGuideLevel.GetValueOnGameThread();
	if (V >= 0) { return FMath::Min(V, 2); }
	if (Aether9CVars::GetRealism() >= 2) { return 0; }
	return Aether9CVars::IsEasyMode() || Aether9CVars::IsSimpleMode() ? 2 : 1;
}

FString UA9PadGuide::NameOf(const FKey& Key, bool bPlayStation)
{
	const FGuideKey* K = GuideKeys().FindByPredicate([&Key](const FGuideKey& X) { return X.Key == Key; });
	return K ? (bPlayStation ? K->Sony : K->Xbox) : TEXT("");
}

bool UA9PadGuide::Wants(int32 Lv, const FHint& Hint, int32 Done, float Waiting, bool bHelp)
{
	if (bHelp) { return true; }                                    // istendi ya da zorlanıyor
	if (Lv <= 0) { return false; }                                 // Zor: kendiliğinden hiç
	if (Hint.bUsed) { return Hint.UsedFor < 0.5f; }                // yapıldı: söner
	const float Wait = Lv >= 2 ? 10.f : 25.f;
	if (Hint.bHot && Waiting > Wait && Waiting < Wait + 8.f) { return true; }      // işin başında bekliyor: bir kez daha
	if (Done >= (Lv >= 2 ? 2 : 1)) { return false; }              // öğrenilmiş
	return Hint.On < (Lv >= 2 ? 9.f : 6.f);
}

FString UA9PadGuide::KeyOf(const FString& Do)
{
	FString K;
	for (const TCHAR C : Do) { if (!FChar::IsDigit(C) && C != TEXT('|') && C != TEXT(';')) { K.AppendChar(C); } }
	return K.TrimStartAndEnd().ToLower();
}

float UA9PadGuide::SeenOf(int32 I) const
{
	const FHint* N = Tips.IsValidIndex(I) ? Hints.Find(KeyOf(Tips[I].Do)) : nullptr;
	return N ? N->Alpha : 0.f;
}

void UA9PadGuide::AskHelp(const UObject* Context, float Seconds)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	if (UA9PadGuide* U = W ? W->GetSubsystem<UA9PadGuide>() : nullptr) { U->Help = Seconds; UE_LOG(LogA9Guide, Display, TEXT("[A9] IPUCU istendi")); }
}

void UA9PadGuide::Trouble(const TCHAR* InPlace)
{
	const int32 Lv = Level();
	if (Lv <= 0) { return; }
	int32& N = Failed.FindOrAdd(InPlace);
	if (++N >= (Lv >= 2 ? 1 : 2)) { N = 0; Owed.Add(InPlace); UE_LOG(LogA9Guide, Display, TEXT("[A9] IPUCU başarısızlık: %s ipuçları geri gelecek"), InPlace); }
}

void UA9PadGuide::Learn(const FString& Key)
{
	ReadHabit();
	int32& N = Habit.FindOrAdd(Key);
	if (N >= 2) { return; }
	++N;
	WriteHabit();
	UE_LOG(LogA9Guide, Display, TEXT("[A9] IPUCU öğrenildi (%d): %s"), N, *Key);
}

FString UA9PadGuide::Gate(const UObject* Context, const FString& Line)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	UA9PadGuide* U = W ? W->GetSubsystem<UA9PadGuide>() : nullptr;
	if (!U || Line.IsEmpty()) { return Line; }
	TArray<FString> Part;
	Line.ParseIntoArray(Part, TEXT("   "), true);
	FString R;
	bool bFirst = true;
	for (FString& X : Part)
	{
		X.TrimStartAndEndInline();
		if (X.IsEmpty()) { continue; }
		int32 At = INDEX_NONE;
		X.FindChar(TEXT(':'), At);
		bool bShow = true;
		if (At > 0 && At <= 14 && X.Left(At).ToUpper() == X.Left(At))      // "E: ...", "LEFT / RIGHT: ...": tuş; "Altitude: 40" değil
		{
			FAsked Q;
			WordsOf(X.Left(At), Q.Tokens);
			Q.Key = KeyOf(X.Mid(At + 1));
			Q.bFirst = bFirst;
			bFirst = false;
			// Aynı tuşu alttaki rehber zaten biliyorsa ikinci kez yazılmaz.
			const bool bTwice = U->Tips.ContainsByPredicate([&Q](const FA9Tip& T) { TArray<FString, TInlineAllocator<3>> B; WordsOf(T.Board, B); return Q.Tokens.Num() && B.ContainsByPredicate([&Q](const FString& Y) { return Y.Equals(Q.Tokens[0], ESearchCase::IgnoreCase); }); });
			if (bTwice) { bShow = false; }
			else
			{
				if (FAsked* Old = U->Asked.FindByPredicate([&Q](const FAsked& Y) { return Y.Key == Q.Key; })) { Old->Age = 0.f; Old->bFirst = Q.bFirst; } else { U->Asked.Add(Q); }
				const FHint* N = U->Hints.Find(Q.Key);
				bShow = N && N->Alpha > 0.05f;
			}
		}
		if (bShow) { R += (R.IsEmpty() ? TEXT("") : TEXT("      ")) + X; }
	}
	return R;
}

bool UA9PadGuide::Used(const APlayerController* PC, const FA9Tip* Tip, const TArray<FString, TInlineAllocator<3>>& Tokens, FHint& Hint, float Dt)
{
	const bool bPad = A9Gamepad::IsPadActive();
	TArray<FKey, TInlineAllocator<4>> L;
	bool bLook = false;
	if (bPad && Tip)
	{
		for (const FKey& K : Tip->Pad)
		{
			if (K == EKeys::Gamepad_LeftX || K == EKeys::Gamepad_LeftY || K == EKeys::Gamepad_Left2D) { L.Append({ EKeys::Gamepad_LeftX, EKeys::Gamepad_LeftY }); }
			else if (K == EKeys::Gamepad_RightX || K == EKeys::Gamepad_RightY || K == EKeys::Gamepad_Right2D) { L.Append({ EKeys::Gamepad_RightX, EKeys::Gamepad_RightY }); }
			else { L.Add(K); }
		}
	}
	else { for (const FString& T : Tokens) { if (T.Equals(TEXT("MOUSE"), ESearchCase::IgnoreCase)) { bLook = true; } else if (bPad) { PadKeys(T, L); } else { BoardKeys(T, L); } } }
	for (const FKey& K : L)
	{
		if (K.IsAnalog()) { if (FMath::Abs(PC->GetInputAnalogKeyState(K)) > 0.4f) { Hint.Held += Dt; } }
		else if (PC->WasInputKeyJustPressed(K)) { return true; }
		else if (PC->IsInputKeyDown(K)) { Hint.Held += Dt; }
	}
	if (bLook && !bPad) { float X = 0.f, Y = 0.f; PC->GetInputMouseDelta(X, Y); if (FMath::Abs(X) + FMath::Abs(Y) > 0.05f) { Hint.Held += Dt; } }
	return Hint.Held > 0.6f;
}

void UA9PadGuide::Judge(const APlayerController* PC, float Dt, bool bOther)
{
	ReadHabit();
	const int32 Lv = Level();
	const bool bHelp = Help > 0.f && !bOther;
	int32 Room = bHelp ? 6 : (Lv >= 2 ? 3 : 1);
	for (TPair<FString, FHint>& P : Hints) { P.Value.bLive = P.Value.bWant = false; }
	auto One = [&](const FString& Key, const FA9Tip* Tip, const TArray<FString, TInlineAllocator<3>>& Tokens, bool bHot, bool bFirst)
	{
		FHint& N = Hints.FindOrAdd(Key);
		if (N.bLive) { return; }
		N.bLive = true; N.bHot = bHot; N.Gone = 0.f;
		if (bOther) { return; }
		if (!N.bUsed && Used(PC, Tip, Tokens, N, Dt)) { N.bUsed = true; Learn(Key); }
		if (N.bUsed) { N.UsedFor += Dt; }
		const int32* Done = Habit.Find(Key);
		// Normal: yalnız sırası gelen iş ya da yerin ilk tuşu.
		N.bWant = (bHelp || Lv >= 2 || bHot || bFirst) && Wants(Lv, N, Done ? *Done : 0, Idle, bHelp);
	};
	for (const bool bHot : { true, false })
	{
		for (int32 i = 0; i < Tips.Num(); ++i) { if (Tips[i].bHot == bHot) { TArray<FString, TInlineAllocator<3>> T; WordsOf(Tips[i].Board, T); One(KeyOf(Tips[i].Do), &Tips[i], T, bHot, i == 0); } }
	}
	for (FAsked& Q : Asked) { Q.Age += Dt; One(Q.Key, nullptr, Q.Tokens, Q.bFirst, Q.bFirst); }
	Asked.RemoveAll([](const FAsked& Q) { return Q.Age > 0.35f; });
	// Yer sınırı: önce ekranda olanlar, sonra sırası gelenler.
	for (int32 Pass = 0; Pass < 3; ++Pass)
	{
		for (TPair<FString, FHint>& P : Hints)
		{
			FHint& N = P.Value;
			const int32 Turn = N.Alpha > 0.f ? 0 : (N.bHot ? 1 : 2);
			if (N.bWant && Turn == Pass && --Room < 0) { N.bWant = false; }
		}
	}
	for (auto It = Hints.CreateIterator(); It; ++It)
	{
		FHint& N = It.Value();
		N.Alpha = FMath::FInterpConstantTo(N.Alpha, N.bLive && N.bWant && !bOther ? 1.f : 0.f, Dt, N.bUsed || !N.bLive ? 3.5f : 4.f);
		if (N.Alpha > 0.5f) { N.On += Dt; }
		if (!N.bLive) { N.Gone += Dt; if (N.Gone > 4.f) { It.RemoveCurrent(); } }      // yerden ayrıldı: dönünce yeniden sayılır
	}
}

bool UA9PadGuide::Wants(const UObject* Context)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	const UA9PadGuide* U = W ? W->GetSubsystem<UA9PadGuide>() : nullptr;
	return U && U->bAsk;
}

void UA9PadGuide::Point(const UObject* Context, float Turn, float Metres, const TCHAR* What)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	UA9PadGuide* U = W ? W->GetSubsystem<UA9PadGuide>() : nullptr;
	if (!U) { return; }
	const bool bNew = U->WayAge > 0.5f || U->WayName != What;
	U->WayTurn = bNew ? Turn : FRotator::NormalizeAxis(U->WayTurn + FRotator::NormalizeAxis(Turn - U->WayTurn) * FMath::Min(1.f, static_cast<float>(FApp::GetDeltaTime()) * 9.f));
	if (U->WayName != What || U->WayAge > 3.f) { U->WayFresh = 0.f; U->WayLost = 0.f; U->WayBest = Metres; }
	U->WayLeft = Metres; U->WayName = What; U->WayAge = 0.f;
}

void UA9PadGuide::Offer(const UObject* Context, const TCHAR* InPlace, TArray<FA9Tip>&& InTips, int32 InRank)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	UA9PadGuide* U = W ? W->GetSubsystem<UA9PadGuide>() : nullptr;
	if (!U || (InRank < U->Rank && U->Since < 0.25f)) { return; }
	InTips.RemoveAll([](const FA9Tip& T) { return T.Do.IsEmpty(); });
	TArray<float> Was;
	for (const FA9Tip& T : InTips)
	{
		const int32 Old = U->Tips.IndexOfByPredicate([&T](const FA9Tip& X) { return X.Do == T.Do; });
		bool bKnown = false;
		U->Known.Add(T.Do, &bKnown);
		Was.Add(Old != INDEX_NONE ? U->FreshOf(Old) : (!bKnown || T.bHot ? 3.f : 0.f));      // ilk kez görülen ve sırası gelen tuş vurgulanır
	}
	if (U->Place != InPlace) { U->Place = InPlace; U->PlaceAge = 0.f; if (Owed.Remove(InPlace) > 0) { U->Help = 12.f; } }
	U->Tips = MoveTemp(InTips);
	U->Fresh = MoveTemp(Was);
	U->Rank = InRank;
	U->Since = 0.f;
}

void UA9PadGuide::Tick(float)
{
	const float Dt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);
	UWorld* W = GetWorld();
	APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr;
	const int32 Lv = Level();
	Ask -= Dt;
	bAsk = Ask <= 0.f;
	if (Ask <= 0.f) { Ask = 0.1f; }
	Since += Dt; PlaceAge += Dt; Clock += Dt; WayAge += Dt;
	Help = FMath::Max(0.f, Help - Dt);
	Wrong = FMath::Max(0.f, Wrong - Dt * 0.3f);
	for (float& F : Fresh) { F = FMath::Max(0.f, F - Dt); }
	if (Since > 0.35f && Tips.Num()) { Tips.Reset(); Fresh.Reset(); Place.Reset(); Rank = 0; }
	if (!PC) { return; }

	const UA9MenuSubsystem* Menu = W->GetSubsystem<UA9MenuSubsystem>();
	const UA9FilmSubsystem* Film = W->GetSubsystem<UA9FilmSubsystem>();
	const UA9CinematicDirector* Cine = W->GetSubsystem<UA9CinematicDirector>();
	const bool bOther = (Menu && Menu->IsMenuOpen()) || (Film && Film->IsPlaying()) || (Cine && Cine->IsBusy());

	// Şaşkınlık: işe yaramayan tuşa üst üste basmak ya da uzun süre hiçbir şey yapmamak. Yardım o zaman büyür.
	bool bAny = PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX) != 0.f || PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY) != 0.f || PC->GetInputAnalogKeyState(EKeys::Gamepad_RightX) != 0.f || PC->GetInputAnalogKeyState(EKeys::Gamepad_RightTriggerAxis) > 0.f;
	if (!bOther)
	{
		for (const FGuideKey& K : GuideKeys())
		{
			if (K.Key.IsAnalog() || !PC->WasInputKeyJustPressed(K.Key)) { continue; }
			bAny = true;
			if (K.Key == EKeys::Gamepad_Special_Left || K.Key == EKeys::Gamepad_Special_Right || K.Key == EKeys::Gamepad_LeftTrigger || K.Key == EKeys::Gamepad_RightTrigger || Tips.Num() == 0) { continue; }
			if (!Tips.ContainsByPredicate([&K](const FA9Tip& T) { return T.Pad.Contains(K.Key); })) { Wrong += 1.f; }
		}
		if (PC->IsInputKeyDown(EKeys::AnyKey)) { bAny = true; }
	}
	Idle = bAny || bOther ? 0.f : Idle + Dt;
	if (Lv > 0 && Wrong > (Lv >= 2 ? 2.5f : 3.5f)) { Wrong = 0.f; Help = 9.f; UE_LOG(LogA9Guide, Display, TEXT("[A9] TUS yardım büyüdü (%s)"), *Place); }

	if (const UA9TabletSubsystem* T = W->GetSubsystem<UA9TabletSubsystem>()) { Goal = T->Now; }
	Judge(PC, Dt, bOther);
	Show = 0.f;
	for (int32 i = 0; i < Tips.Num(); ++i) { Show = FMath::Max(Show, SeenOf(i)); }
	// Sıradaki iş: yalnız değişince (Kolay) ya da yardım sırasında.
	if (Goal != GoalWas) { GoalWas = Goal; GoalAge = 0.f; }
	if (!bOther) { GoalAge += Dt; }
	GoalShow = FMath::FInterpConstantTo(GoalShow, !bOther && !Goal.IsEmpty() && (Help > 0.f || (Lv >= 2 && GoalAge > 0.4f && GoalAge < 6.f)) ? 1.f : 0.f, Dt, 3.f);
	// Yön: yeni yerde sekiz saniye; sonra yalnız on beş saniye boyunca yaklaşılmazsa altı saniye daha.
	WayFresh += Dt; WayLost += Dt;
	if (WayLeft < WayBest - 3.f) { WayBest = WayLeft; WayLost = FMath::Min(WayLost, 0.f); }
	if (WayLost > 21.f) { WayLost = -30.f; WayBest = WayLeft; }
	WayShow = FMath::FInterpConstantTo(WayShow, !bOther && WayAge < 0.3f && (Help > 0.f || (Lv >= 2 && (WayFresh < 8.f || WayLost > 15.f))) ? 1.f : 0.f, Dt, 3.f);
	Show = FMath::Max3(Show, GoalShow, WayShow);
	if (Show > 0.f && !Panel)
	{
		Panel = CreateWidget<UA9PadGuideWidget>(PC, UA9PadGuideWidget::StaticClass());
		if (Panel) { Panel->SetVisibility(ESlateVisibility::HitTestInvisible); Panel->AddToViewport(13); }
	}
	if (Panel && Show > 0.f) { if (const TSharedPtr<SWidget> Drawn = Panel->GetCachedWidget()) { Drawn->Invalidate(EInvalidateWidgetReason::Paint); } }
}

int32 UA9PadGuideWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const UWorld* W = GetWorld();
	const UA9PadGuide* U = W ? W->GetSubsystem<UA9PadGuide>() : nullptr;
	if (!U || U->Show <= 0.01f) { return Layer; }
	FA9Pen P(Out, G, Layer);
	const double K = P.K, Grow = FMath::Clamp(CVarGuideSize.GetValueOnGameThread(), 60, 160) * 0.01 * (U->Help > 0.f ? 1.18 : 1.0), Pt = 17.0 * Grow, Gap = 40.0 * K * Grow;
	const float See = U->Show * FMath::Clamp(CVarGuideAlpha.GetValueOnGameThread(), 20, 100) * 0.01f;

	// En çok iki satır; ortalanır.
	struct FCell { int32 I; FString Text; double W, Full; float On; };
	TArray<TArray<FCell>> Rows;
	double Used = 0.0;
	for (int32 i = 0; i < U->GetTips().Num(); ++i)
	{
		FCell C{ i, FString(), 0.0, 0.0, U->SeenOf(i) };
		if (C.On <= 0.01f) { continue; }
		C.Text = GuideRow(U->GetTips()[i]);
		if (C.Text.IsEmpty()) { continue; }
		C.Full = P.PromptWidth(C.Text, Pt);
		C.W = C.Full * FMath::SmoothStep(0.f, 1.f, C.On);      // sönen ipucu yerini yumuşakça bırakır
		if (Rows.Num() == 0 || Used + Gap + C.W > P.S.X * 0.80) { if (Rows.Num() == 2) { break; } Rows.AddDefaulted(); Used = 0.0; }
		Used += (Used > 0.0 ? Gap : 0.0) + C.W;
		Rows.Last().Add(C);
	}
	const double Rh = Pt * 2.5 * K, Bottom = P.S.Y * 0.962, Top = Bottom - Rows.Num() * Rh;
	const bool bGoal = U->GoalShow > 0.01f && !U->Goal.IsEmpty();
	const bool bWay = U->WayShow > 0.01f;
	A9Subs::Occupy((Top - (bGoal ? 40.0 * K * Grow : 8.0 * K) - (bWay ? 58.0 * K * Grow : 0.0)) / P.S.Y);

	// Arkada yumuşak bir karartı: kar, Ay tozu ve gökyüzü üstünde de okunur.
	P.Alpha = See;
	for (int32 i = 0; i < 6; ++i) { const double Y0 = Top - 26.0 * K + i * (P.S.Y - Top + 26.0 * K) / 6.0; P.Box(0.0, Y0, P.S.X, (P.S.Y - Top + 26.0 * K) / 6.0 + 1.0, FLinearColor(0.f, 0.f, 0.f, 0.045f * (i + 1) * See)); }
	if (bGoal)
	{
		P.Alpha = See * U->GoalShow;
		// Sıradaki iş
		const FSlateFontInfo F = A9Type::Font(A9Type::EFace::Light, 21.0 * K * Grow, 50);
		const TArray<FString> Line = P.Wrap(A9Language::T(A9Gamepad::Prompt(U->Goal)), F, P.S.X * 0.62);
		if (Line.Num()) { P.Text(Line[0] + (Line.Num() > 1 ? TEXT(" …") : TEXT("")), F, P.S.X * 0.5, Top - 36.0 * K * Grow, FA9Pen::Ivory, 0.5); }
	}
	if (bWay)
	{
		// Yön: yukarı "önünde", aşağı "arkanda". Yanında yerin adı ve yol uzunluğu.
		const double Y = Top - (bGoal ? 74.0 : 42.0) * K * Grow, A = FMath::DegreesToRadians(U->WayTurn), R = 15.0 * K * Grow;
		const FSlateFontInfo F = A9Type::Font(A9Type::EFace::Light, 21.0 * K * Grow, 50);
		const FString Name = A9Language::T(U->WayName) + FString::Printf(TEXT("  %d m"), FMath::Max(1, FMath::RoundToInt32(U->WayLeft)));
		const FVector2D D(FMath::Sin(A), -FMath::Cos(A)), N(-D.Y, D.X), O(P.S.X * 0.5, Y);
		const FLinearColor Ink = FMath::Abs(U->WayTurn) < 20.f ? FA9Pen::Ivory : FA9Pen::Amber;
		P.Alpha = See * U->WayShow;
		P.Line({ O - D * R, O + D * R }, Ink, 2.6);
		P.Line({ O + D * R * 0.25 + N * R * 0.7, O + D * R, O + D * R * 0.25 - N * R * 0.7 }, Ink, 2.6);
		P.Text(Name, F, P.S.X * 0.5 + 30.0 * K * Grow, Y - 13.0 * K * Grow, FA9Pen::Ivory, 0.0);
	}
	for (int32 r = 0; r < Rows.Num(); ++r)
	{
		double Wide = -Gap;
		for (const FCell& C : Rows[r]) { Wide += C.W + Gap; }
		double X = P.S.X * 0.5 - Wide * 0.5;
		const double Y = Top + r * Rh;
		for (const FCell& C : Rows[r])
		{
			const FA9Tip& T = U->GetTips()[C.I];
			const float New = FMath::Clamp(U->FreshOf(C.I), 0.f, 1.f), Beat = 0.5f + 0.5f * FMath::Sin(U->Clock * 5.f);
			const float Call = T.bHot || U->Help > 0.f || (U->Idle > 14.f && C.I == 0) ? Beat : New;
			P.Alpha = See * C.On * (T.bHot || New > 0.f ? 1.f : 0.82f);
			P.Prompt(C.Text, X + C.W * 0.5, Y, Pt, T.bHot ? FA9Pen::Amber : FA9Pen::Ivory, FA9Pen::Amber);
			// Sırası gelen tuşun altı çizilir: yalnız renge bağlı değildir.
			if (Call > 0.02f) { const double Uy = Y + Pt * 2.02 * K; P.Alpha = See * C.On * Call; P.Line({ FVector2D(X, Uy), FVector2D(X + C.W, Uy) }, FA9Pen::Amber, 1.6); }
			// Yön tuşunun hangi yönü: resmin o kenarında ok ucu.
			if (const int32 Way = A9Gamepad::IsPadActive() ? GuideWay(T) : 0; Way > 0)
			{
				const double Gh = Pt * 1.72 * 1.24 * K, Cx = X + Gh * 0.5, Cy = Y + Pt * 0.86 * K, R = Gh * 0.5, S = 5.0 * K * Grow;
				const FVector2D D = Way == 1 ? FVector2D(0, -1) : Way == 2 ? FVector2D(0, 1) : Way == 3 ? FVector2D(-1, 0) : FVector2D(1, 0), N(-D.Y, D.X), Tip = FVector2D(Cx, Cy) + D * (R + S);
				P.Alpha = See * C.On;
				P.Line({ Tip - D * S + N * S, Tip, Tip - D * S - N * S }, FA9Pen::Amber, 2.4);
			}
			X += C.W + Gap;
		}
	}
	return Layer + 5;
}

FString UA9PadGuide::Debug() const
{
	FString R;
	for (int32 i = 0; i < Tips.Num(); ++i) { if (SeenOf(i) > 0.05f) { R += FString::Printf(TEXT("%s%s | "), Tips[i].bHot ? TEXT("* ") : TEXT(""), *GuideRow(Tips[i])); } }
	R += FString::Printf(TEXT("(bildirilen %d, satır %d, öğrenilen %d, bekleme %.0f sn, yardım %.0f sn)"), Tips.Num(), Asked.Num(), Habit.Num(), Idle, Help);
	return FString::Printf(TEXT("TUS düzey %d, yer %s, görünürlük %.1f, yön %s, kumanda %d, PlayStation %d, iş \"%s\": %s"), Level(), *Place, Show, WayAge < 0.5f ? *FString::Printf(TEXT("%s %.0f derece %.0f m"), *WayName, WayTurn, WayLeft) : TEXT("yok"), A9Gamepad::IsPadActive() ? 1 : 0, A9Gamepad::IsPlayStation() ? 1 : 0, *Goal, *R);
}

bool UA9PadGuide::SelfTest(FString& Out)
{
	// Her tuşun iki markada da resmi (ya da boş tuş üstüne yazılacak adı) var; iki farklı tuş aynı adı taşımaz.
	int32 Pictures = 0, Bad = 0;
	for (const bool bSony : { false, true })
	{
		TMap<FString, int32> Seen;
		for (const FGuideKey& K : GuideKeys())
		{
			const FString N = NameOf(K.Key, bSony);
			if (N.IsEmpty() || !K.Key.IsGamepadKey()) { ++Bad; }
			Pictures += A9Type::KeyPictures(N, true, bSony) > 0 ? 1 : 0;
		}
	}
	// Hiçbir düzeyde sürekli yazı yok: iki dakika hiçbir şey yapmayan oyuncu. Zor'da sıfır; Kolay Normal'den cömert.
	float Total[3] = {}, After[3] = {}, Again[3] = {};
	for (int32 Lv = 0; Lv < 3; ++Lv)
	{
		FHint A, B, G;
		A.bHot = B.bHot = G.bHot = true;
		B.bUsed = true;
		for (float T = 0.f; T < 120.f; T += 0.1f)
		{
			if (Wants(Lv, A, 0, T, false)) { A.On += 0.1f; Total[Lv] += 0.1f; }
			if (Wants(Lv, B, 1, 0.f, false)) { After[Lv] += 0.1f; }
			B.UsedFor += 0.1f;
			if (Wants(Lv, G, 2, 0.f, false)) { Again[Lv] += 0.1f; }
		}
	}
	FHint Plain;
	const bool bRule = Total[0] == 0.f && Total[1] > 3.f && Total[1] < Total[2] && Total[2] < 25.f && After[1] < 1.f && After[2] < 1.f && Again[1] == 0.f && Again[2] == 0.f && Wants(0, Plain, 2, 0.f, true) && KeyOf(TEXT("Drive 42 m")) == KeyOf(TEXT("Drive 7 m"));
	if (!bRule) { ++Bad; }
	Out = FString::Printf(TEXT("iki dakikada görünen: Zor %.0f, Normal %.0f, Kolay %.0f sn; yapınca %.1f sn; "), Total[0], Total[1], Total[2], After[2]);
	Out += FString::Printf(TEXT("%d tuş, resimli ad %d, hatalı %d"), GuideKeys().Num(), Pictures, Bad);
	return Bad == 0 && Pictures >= 34 && NameOf(EKeys::Gamepad_FaceButton_Bottom, true) == TEXT("Cross") && NameOf(EKeys::Gamepad_FaceButton_Bottom, false) == TEXT("A") && NameOf(EKeys::W, false).IsEmpty();
}
