// A9SurfaceWidget.cpp

#include "UI/A9SurfaceWidget.h"

#include "Gamepad/A9PadGuide.h"
#include "Gamepad/A9Gamepad.h"
#include "Language/A9Language.h"
#include "Semiotic/A9Semiotic.h"
#include "UI/A9Tablet.h"
#include "UI/A9Subtitle.h"
#include "UI/A9Type.h"

void UA9SurfaceWidget::Set(const FString& S, const FString& Gl, const FString& A, const FString& P, const FString& N, bool bWarn)
{
	SetVisibility(ESlateVisibility::HitTestInvisible);
	const double Now = FPlatformTime::Seconds();
	const float Dt = Last > 0.0 ? FMath::Clamp(static_cast<float>(Now - Last), 0.f, 0.1f) : 0.f;
	Last = Now;

	// "İş   42 m": uzaklık ayrı durur, her metrede satır yeniden belirmesin.
	FString Task = Gl, Dist;
	if (const int32 At = Gl.Find(TEXT("   "), ESearchCase::CaseSensitive, ESearchDir::FromEnd); At > 0) { Task = Gl.Left(At).TrimEnd(); Dist = Gl.Mid(At).TrimStartAndEnd(); }
	if (Task != GoalKey)
	{
		GoalKey = Task;
		GoalAge = 0.f;
		Goal = A9Language::T(A9Gamepad::Prompt(Task));
		UA9TabletSubsystem::Goal(this, Task, FString());
	}
	GoalAge += Dt;
	Range = A9Language::T(Dist);
	bAhead = A == TEXT("^");
	int32 Marks = 0;
	for (const TCHAR C : A) { Marks += C == TEXT('>') ? 1 : (C == TEXT('<') ? -1 : 0); }
	SideWant = FMath::Clamp(Marks / 3.f, -1.f, 1.f);
	Side = FMath::FInterpTo(Side, SideWant, Dt, 5.f);
	RangeOn = FMath::FInterpTo(RangeOn, A.IsEmpty() ? 0.f : 1.f, Dt, 6.f);

	TArray<FString> Rows;
	A9Language::T(A9Gamepad::Prompt(S)).ParseIntoArray(Rows, TEXT("   "), true);
	for (FString& R : Rows) { R.TrimStartAndEndInline(); }
	Rows.RemoveAll([](const FString& R) { return R.IsEmpty(); });
	if (Rows.Num() != StatusCount || bWarn != bWarning) { StatusCount = Rows.Num(); StatusAge = 0.f; }
	StatusAge += Dt;
	Status = MoveTemp(Rows);
	bWarning = bWarn;
	UA9TabletSubsystem::Status(this, S);

	const FString Shown = UA9PadGuide::Gate(this, P);      // tuş yalnız gerekince
	bPromptNow = !Shown.IsEmpty();
	if (bPromptNow) { Prompt = A9Language::T(A9Gamepad::Prompt(Shown)); if (!A9Type::Words()) { Prompt = FA9Pen::KeyOnly(Prompt); } }
	UA9TabletSubsystem::Here(this, P);
	bNoteNow = !N.IsEmpty();
	if (bNoteNow && NoteKey != N) { UA9TabletSubsystem::Heard(this, TEXT("NOTE"), N); Note = A9Language::T(N); }
	NoteKey = N;
	PromptOn = FMath::FInterpTo(PromptOn, bPromptNow ? 1.f : 0.f, Dt, bPromptNow ? 10.f : 14.f);
	NoteOn = FMath::FInterpTo(NoteOn, bNoteNow ? 1.f : 0.f, Dt, 4.f);
	Invalidate(EInvalidateWidgetReason::Paint);
}

int32 UA9SurfaceWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	using A9Type::EFace;
	using A9Type::Font;
	FA9Pen P(Out, G, Layer);
	const double K = P.K, Mid = P.S.X * 0.5;

	// Görev: ortadan iki yana açılan ince çizgi, üstünde tek satır. Yedi saniyede söner.
	const bool bWords = A9Type::Words();
	const float In = FMath::SmoothStep(0.f, 0.9f, GoalAge), Fade = FMath::Clamp((7.5f - GoalAge) / 1.5f, 0.f, 1.f);
	const double Y = P.S.Y * 0.835;
	if (RangeOn > 0.05f || (bWords && !Goal.IsEmpty() && Fade > 0.05f)) { A9Subs::Occupy(0.835 - (bWords && Fade > 0.05f ? 0.055 : 0.012)); }
	if (bWords && !Goal.IsEmpty() && Fade > 0.f)
	{
		P.Alpha = In * Fade;
		const FSlateFontInfo F = Font(EFace::Light, 25.0 * K, 90);
		TArray<FString> Rows = P.Wrap(Goal, F, 1000.0 * K);
		double Top = Y - 16.0 * K - Rows.Num() * 34.0 * K;
		for (const FString& R : Rows) { P.Text(R, F, Mid, Top, FA9Pen::Ivory, 0.5); Top += 34.0 * K; }
	}
	// Yön: işaret hedefin yanına kayar; hedef önündeyken parlar.
	if (RangeOn > 0.01f)
	{
		const double Half = 120.0 * K;
		const FLinearColor C = bAhead ? FA9Pen::Amber : FA9Pen::Ivory;
		P.Alpha = RangeOn * (Fade > 0.f ? In : 1.f) * 0.75f;
		P.Line({ FVector2D(Mid - Half * In, Y), FVector2D(Mid + Half * In, Y) }, FLinearColor(FA9Pen::Ivory.R, FA9Pen::Ivory.G, FA9Pen::Ivory.B, 0.40f), 1.0);
		P.Line({ FVector2D(Mid, Y - 4.0 * K), FVector2D(Mid, Y + 4.0 * K) }, FLinearColor(FA9Pen::Ivory.R, FA9Pen::Ivory.G, FA9Pen::Ivory.B, 0.55f), 1.0);
		const double X = Mid + Side * Half, R = 5.5 * K;
		P.Alpha = RangeOn;
		P.Line({ FVector2D(X, Y - R), FVector2D(X + R, Y), FVector2D(X, Y + R), FVector2D(X - R, Y), FVector2D(X, Y - R) }, C, bAhead ? 2.4 : 1.6);
		P.Alpha = RangeOn * 0.75f;
		if (bWords) { P.Text(Range, Font(EFace::Mono, 13.0 * K, 60), Mid, Y + 12.0 * K, FA9Pen::Ivory, 0.5); }
	}
	// Düğme
	if (PromptOn > 0.01f) { P.Alpha = PromptOn; P.Prompt(Prompt, Mid, P.S.Y * 0.62 + (1.f - PromptOn) * 8.0 * K, 19.0, FA9Pen::Ivory, FA9Pen::Amber); }
	// Olan biten: sessiz bir satır, üstte.
	if (bWords && NoteOn > 0.01f)
	{
		P.Alpha = NoteOn;
		const FSlateFontInfo F = Font(EFace::Light, 21.0 * K, 60);
		double Yn = P.S.Y * 0.13;
		for (const FString& R : P.Wrap(Note, F, 900.0 * K)) { P.Text(R, F, Mid, Yn, FA9Pen::Ivory, 0.5); Yn += 30.0 * K; }
	}
	// Sayılar: sol altta küçük daktilo; tehlikede şekliyle birlikte kırmızı ve kalıcı.
	const bool bDriving = Status.ContainsByPredicate([](const FString& R) { return R.Contains(TEXT("KM/H")) || R.Contains(TEXT("KM/T")) || R.Contains(TEXT("KM/SA")); });
	const float Show = bWarning || bDriving ? 1.f : FMath::Clamp((9.f - StatusAge) / 1.5f, 0.f, 1.f);
	if (!bWords)
	{
		// Tehlike: yalnız sekizgen, nefes gibi yanar. Sesi ve eldeki göstergesi ayrıdır; sayısı tablettedir.
		if (bWarning)
		{
			TArray<FVector2D> Sh;
			for (const FVector2D& V : A9Semiotic::Shape(EA9State::Critical)) { Sh.Add(FVector2D(76.0 * K, P.S.Y - 76.0 * K) + V * 15.0 * K); }
			if (Sh.Num()) { Sh.Add(FVector2D(Sh[0])); P.Alpha = 0.72f + 0.28f * FMath::Sin(StatusAge * 4.f); P.Line(Sh, A9Semiotic::Linear(EA9State::Critical), 3.0); }
		}
	}
	else if (Show > 0.01f)
	{
		const double X = 64.0 * K;
		double Ys = P.S.Y - 64.0 * K - Status.Num() * 23.0 * K;
		for (int32 i = 0; i < Status.Num(); ++i)
		{
			const bool bHot = bWarning && i == 0;
			P.Alpha = Show * (bHot ? 1.f : 0.72f);
			const FLinearColor C = bHot ? A9Semiotic::Linear(EA9State::Critical) : FA9Pen::Ivory;
			if (bHot)
			{
				TArray<FVector2D> Sh;
				for (const FVector2D& V : A9Semiotic::Shape(EA9State::Critical)) { Sh.Add(FVector2D(X - 18.0 * K, Ys + 10.0 * K) + V * 8.0 * K); }
				if (Sh.Num()) { Sh.Add(FVector2D(Sh[0])); P.Line(Sh, C, 2.0); }
			}
			P.Text(Status[i], Font(EFace::Mono, 14.0 * K, 40), X, Ys, C);
			Ys += 23.0 * K;
		}
	}
	return Layer + 4;
}
