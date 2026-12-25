// A9PadGuide.cpp

#include "Gamepad/A9PadGuide.h"

#include "Cinematics/A9CinematicDirector.h"
#include "Cinematics/A9FilmSubsystem.h"
#include "Core/Aether9CVars.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Gamepad/A9Gamepad.h"
#include "HAL/IConsoleManager.h"
#include "Language/A9Language.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9Subtitle.h"
#include "UI/A9Tablet.h"
#include "UI/A9Type.h"
#include "Widgets/SWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Guide, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarGuideLevel(TEXT("a9.TusRehberi"), -1, TEXT("Tuş rehberi: -1 oyun düzeyine göre, 0 kapalı, 1 gerektiğinde, 2 hep."));
	TAutoConsoleVariable<int32> CVarGuideSize(TEXT("a9.TusBoyu"), 100, TEXT("Tuş rehberinin boyu (%)."));
	TAutoConsoleVariable<int32> CVarGuideAlpha(TEXT("a9.TusSaydam"), 100, TEXT("Tuş rehberinin görünürlüğü (%)."));

	FAutoConsoleCommandWithWorld CmdGuide(TEXT("a9.TusDurum"), TEXT("Tuş rehberinde şu an görünenler."), FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		if (const UA9PadGuide* U = World ? World->GetSubsystem<UA9PadGuide>() : nullptr) { UE_LOG(LogA9Guide, Display, TEXT("[A9] %s"), *U->Debug()); }
	}));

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
	return Aether9CVars::IsEasyMode() || Aether9CVars::IsSimpleMode() ? 2 : (Aether9CVars::GetRealism() < 2 ? 1 : 0);
}

FString UA9PadGuide::NameOf(const FKey& Key, bool bPlayStation)
{
	const FGuideKey* K = GuideKeys().FindByPredicate([&Key](const FGuideKey& X) { return X.Key == Key; });
	return K ? (bPlayStation ? K->Sony : K->Xbox) : TEXT("");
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
	if (U->Place != InPlace) { U->Place = InPlace; U->PlaceAge = 0.f; }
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
	bAsk = Lv > 0 && Ask <= 0.f;
	if (Ask <= 0.f) { Ask = 0.1f; }
	Since += Dt; PlaceAge += Dt; Clock += Dt; WayAge += Dt;
	WayShow = FMath::FInterpConstantTo(WayShow, Lv == 2 && WayAge < 0.3f ? 1.f : 0.f, Dt, 4.f);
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
	if (Wrong > 2.5f) { Wrong = 0.f; Help = 9.f; UE_LOG(LogA9Guide, Display, TEXT("[A9] TUS yardım büyüdü (%s)"), *Place); }

	if (const UA9TabletSubsystem* T = W->GetSubsystem<UA9TabletSubsystem>()) { Goal = T->Now; }
	const bool bHot = Tips.ContainsByPredicate([](const FA9Tip& T) { return T.bHot; });
	const bool bWant = !bOther && Tips.Num() > 0 && (Lv == 2 || (Lv == 1 && (bHot || PlaceAge < 6.f || Help > 0.f || Idle > 14.f)));
	Show = FMath::FInterpConstantTo(Show, bWant ? 1.f : 0.f, Dt, 5.f);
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
	if (!U || U->Show <= 0.01f || U->GetTips().Num() == 0) { return Layer; }
	FA9Pen P(Out, G, Layer);
	const double K = P.K, Grow = FMath::Clamp(CVarGuideSize.GetValueOnGameThread(), 60, 160) * 0.01 * (U->Help > 0.f ? 1.18 : 1.0), Pt = 17.0 * Grow, Gap = 40.0 * K * Grow;
	const float See = U->Show * FMath::Clamp(CVarGuideAlpha.GetValueOnGameThread(), 20, 100) * 0.01f;

	// En çok iki satır; ortalanır.
	struct FCell { int32 I; FString Text; double W; };
	TArray<TArray<FCell>> Rows;
	double Used = 0.0;
	for (int32 i = 0; i < U->GetTips().Num(); ++i)
	{
		FCell C{ i, GuideRow(U->GetTips()[i]), 0.0 };
		if (C.Text.IsEmpty()) { continue; }
		C.W = P.PromptWidth(C.Text, Pt);
		if (Rows.Num() == 0 || Used + Gap + C.W > P.S.X * 0.80) { if (Rows.Num() == 2) { break; } Rows.AddDefaulted(); Used = 0.0; }
		Used += (Used > 0.0 ? Gap : 0.0) + C.W;
		Rows.Last().Add(C);
	}
	if (Rows.Num() == 0) { return Layer; }
	const double Rh = Pt * 2.5 * K, Bottom = P.S.Y * 0.962, Top = Bottom - Rows.Num() * Rh;
	const bool bGoal = UA9PadGuide::Level() == 2 && !U->Goal.IsEmpty();
	const bool bWay = U->WayShow > 0.01f;
	A9Subs::Occupy((Top - (bGoal ? 40.0 * K * Grow : 8.0 * K) - (bWay ? 58.0 * K * Grow : 0.0)) / P.S.Y);

	// Arkada yumuşak bir karartı: kar, Ay tozu ve gökyüzü üstünde de okunur.
	P.Alpha = See;
	for (int32 i = 0; i < 6; ++i) { const double Y0 = Top - 26.0 * K + i * (P.S.Y - Top + 26.0 * K) / 6.0; P.Box(0.0, Y0, P.S.X, (P.S.Y - Top + 26.0 * K) / 6.0 + 1.0, FLinearColor(0.f, 0.f, 0.f, 0.045f * (i + 1) * See)); }
	if (bGoal)
	{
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
			P.Alpha = See * (T.bHot || New > 0.f ? 1.f : 0.82f);
			P.Prompt(C.Text, X + C.W * 0.5, Y, Pt, T.bHot ? FA9Pen::Amber : FA9Pen::Ivory, FA9Pen::Amber);
			// Sırası gelen tuşun altı çizilir: yalnız renge bağlı değildir.
			if (Call > 0.02f) { const double Uy = Y + Pt * 2.02 * K; P.Alpha = See * Call; P.Line({ FVector2D(X, Uy), FVector2D(X + C.W, Uy) }, FA9Pen::Amber, 1.6); }
			// Yön tuşunun hangi yönü: resmin o kenarında ok ucu.
			if (const int32 Way = A9Gamepad::IsPadActive() ? GuideWay(T) : 0; Way > 0)
			{
				const double Gh = Pt * 1.72 * 1.24 * K, Cx = X + Gh * 0.5, Cy = Y + Pt * 0.86 * K, R = Gh * 0.5, S = 5.0 * K * Grow;
				const FVector2D D = Way == 1 ? FVector2D(0, -1) : Way == 2 ? FVector2D(0, 1) : Way == 3 ? FVector2D(-1, 0) : FVector2D(1, 0), N(-D.Y, D.X), Tip = FVector2D(Cx, Cy) + D * (R + S);
				P.Alpha = See;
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
	for (const FA9Tip& T : Tips) { R += FString::Printf(TEXT("%s%s | "), T.bHot ? TEXT("* ") : TEXT(""), *GuideRow(T)); }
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
	Out = FString::Printf(TEXT("%d tuş, resimli ad %d, hatalı %d"), GuideKeys().Num(), Pictures, Bad);
	return Bad == 0 && Pictures >= 34 && NameOf(EKeys::Gamepad_FaceButton_Bottom, true) == TEXT("Cross") && NameOf(EKeys::Gamepad_FaceButton_Bottom, false) == TEXT("A") && NameOf(EKeys::W, false).IsEmpty();
}
