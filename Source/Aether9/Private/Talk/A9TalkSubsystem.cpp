// A9TalkSubsystem.cpp

#include "Talk/A9TalkSubsystem.h"

#include "Career/A9Career.h"
#include "Language/A9Language.h"
#include "Async/Async.h"
#include "Core/Aether9CVars.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Gamepad/A9Gamepad.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Moonbase/A9BaseSim.h"
#include "Moonbase/A9BaseSite.h"
#include "Operations/A9Operations.h"
#include "Player/AstronautPawn.h"
#include "Radio/A9RadioSubsystem.h"
#include "Rendering/DrawElements.h"
#include "Sound/SoundWaveProcedural.h"
#include "Spacecraft/FailureDirectorComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Styling/CoreStyle.h"
#include "UI/A9Tablet.h"
#include "UI/A9Subtitle.h"
#include "UI/A9Type.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Talk, Log, All);

namespace
{
	const TCHAR* TalkSection = TEXT("Aether9.Talk");
	FAutoConsoleCommandWithWorldAndArgs CmdTalk(TEXT("a9.Konus"), TEXT("Houston'a yazıyla sorar: a9.Konus <cümle>"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UA9TalkSubsystem* T = World ? World->GetSubsystem<UA9TalkSubsystem>() : nullptr) { T->Ask(FString::Join(Args, TEXT(" "))); }
	}));
	/** Sınama: Windows'un sesi cümleyi söyler, tanıyıcı yazıya çevirir. İnsan sesiyle ve mikrofonla yapılan denemenin yerini tutmaz. */
	FAutoConsoleCommand CmdTalkHear(TEXT("a9.KonusDuy"), TEXT("Tanıma sınaması: kurulu seslerle üç dilde cümle"), FConsoleCommandDelegate::CreateLambda([]()
	{
		A9Voice::Installed();
		Async(EAsyncExecution::Thread, []()
		{
			struct FTry { EA9Tongue T; const TCHAR* Say; };
			static const FTry Tries[] = {
				{ EA9Tongue::English, TEXT("Houston, how much fuel do we have left?") }, { EA9Tongue::English, TEXT("What happens if I turn off main bus B?") },
				{ EA9Tongue::Danish, TEXT("Hvor meget ilt har vi tilbage?") }, { EA9Tongue::Danish, TEXT("Hvor h\u00F8jt er vi nu?") },
				{ EA9Tongue::Turkish, TEXT("Houston, ne kadar yak\u0131t\u0131m kald\u0131?") }, { EA9Tongue::Turkish, TEXT("Oksijen seviyesi nedir?") } };
			for (const FTry& X : Tries)
			{
				const TSharedPtr<A9Voice::IRecogniser> R = A9Voice::Best(X.T);
				const FA9VoiceToken* V = A9Voice::Pick(X.T, EA9Speaker::Houston);
				if (!V || !R || !R->Knows(X.T)) { UE_LOG(LogA9Talk, Display, TEXT("[A9] DUY dil %d: ses %d, tanıyıcı %d"), static_cast<int32>(X.T), V ? 1 : 0, R && R->Knows(X.T) ? 1 : 0); continue; }
				const FA9Speech Sp = A9Voice::Speak(X.Say, *V, 0, 0.f);
				TArray<int16> Ear;
				Ear.SetNumUninitialized(static_cast<int32>(static_cast<int64>(Sp.Pcm.Num()) * A9Voice::EarRate / A9Voice::SpeechRate));
				for (int32 i = 0; i < Ear.Num(); ++i)
				{
					const float At = static_cast<float>(i) * A9Voice::SpeechRate / A9Voice::EarRate;
					const int32 k = FMath::Min(static_cast<int32>(At), Sp.Pcm.Num() - 2);
					Ear[i] = static_cast<int16>(FMath::Lerp(static_cast<float>(Sp.Pcm[k]), static_cast<float>(Sp.Pcm[k + 1]), At - k));
				}
				FString Got; TOptional<EA9Tongue> Tongue; float Sure = 0.f;
				const double Start = FPlatformTime::Seconds();
				const bool bOk = R->Hear(Ear, X.T, Got, Tongue, Sure);
				UE_LOG(LogA9Talk, Display, TEXT("[A9] DUY %s dil %d (%.1f sn ses, %.2f sn hesap, güven %.2f) %d: \"%s\" -> \"%s\""), *R->Name(), static_cast<int32>(X.T), Ear.Num() / 16000.f, FPlatformTime::Seconds() - Start, Sure, bOk ? 1 : 0, X.Say, *Got);
			}
			UE_LOG(LogA9Talk, Display, TEXT("[A9] DUY bitti"));
		});
	}));
	FAutoConsoleCommandWithWorld CmdTalkState(TEXT("a9.KonusDurum"), TEXT("Konuşma sisteminin durumu."), FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		if (const UA9TalkSubsystem* T = World ? World->GetSubsystem<UA9TalkSubsystem>() : nullptr) { UE_LOG(LogA9Talk, Display, TEXT("[A9] KONUSMA %s"), *T->State()); }
	}));
	FAutoConsoleCommand CmdTalkSet(TEXT("a9.KonusAyar"), TEXT("Ayar: a9.KonusAyar <satır 0-6> <değer>"), FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
	{
		if (Args.Num() < 2) { return; }
		A9Talk::FSettings& S = A9Talk::Settings();
		int32* V[] = { &S.Mic, &S.Device, &S.Ask, &S.Answer, &S.Text, &S.Voice, &S.Speed };
		const int32 i = FCString::Atoi(*Args[0]);
		if (i >= 0 && i < 7) { *V[i] = FCString::Atoi(*Args[1]); }
	}));
}

// ---------------------------------------------------------------------------
// Ayarlar
// ---------------------------------------------------------------------------

A9Talk::FSettings& A9Talk::Settings()
{
	static FSettings S;
	static bool bRead = false;
	if (!bRead)
	{
		bRead = true;
		const TCHAR* K[] = { TEXT("Mic"), TEXT("Device"), TEXT("Ask"), TEXT("Answer"), TEXT("Text"), TEXT("Voice"), TEXT("Speed") };
		int32* V[] = { &S.Mic, &S.Device, &S.Ask, &S.Answer, &S.Text, &S.Voice, &S.Speed };
		if (GConfig && !FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { for (int32 i = 0; i < 7; ++i) { GConfig->GetInt(TalkSection, K[i], *V[i], GGameUserSettingsIni); } }
		S.Mic = FMath::Clamp(S.Mic, 0, 1); S.Ask = FMath::Clamp(S.Ask, 0, 3); S.Answer = FMath::Clamp(S.Answer, 0, 3); S.Text = FMath::Clamp(S.Text, 0, 1); S.Voice = FMath::Clamp(S.Voice, 0, 1); S.Speed = FMath::Clamp(S.Speed, 0, 10);
	}
	return S;
}

FString A9Talk::SettingLabel(int32 Row)
{
	const FSettings& S = Settings();
	static const TCHAR* const Lang[] = { TEXT("Automatic"), TEXT("English"), TEXT("Dansk"), TEXT("T\u00FCrk\u00E7e") };
	switch (Row)
	{
	case 0: return S.Mic ? TEXT("On, While You Hold the Button") : TEXT("Off");
	case 1:
	{
		const TArray<FString> D = FA9Ear::Devices();
		return D.Num() == 0 ? FString(TEXT("None Found")) : (D.IsValidIndex(S.Device) ? D[S.Device].Left(28) : FString(TEXT("Windows Standard")));
	}
	case 2: return Lang[S.Ask];
	case 3: return S.Answer ? FString(Lang[S.Answer]) : FString(TEXT("Same as Your Question"));
	case 4: return S.Text ? TEXT("On") : TEXT("Off");
	case 5: return S.Voice ? TEXT("On") : TEXT("Off");
	default: return FString::Printf(TEXT("%d"), S.Speed);
	}
}

void A9Talk::SettingStep(int32 Row, int32 Dir)
{
	FSettings& S = Settings();
	const int32 D = Dir < 0 ? -1 : 1;
	switch (Row)
	{
	case 0: S.Mic = 1 - S.Mic; break;
	case 1: { const int32 N = FA9Ear::Devices().Num() + 1; S.Device = (S.Device + 1 + D + N) % N - 1; break; }
	case 2: S.Ask = (S.Ask + D + 4) % 4; break;
	case 3: S.Answer = (S.Answer + D + 4) % 4; break;
	case 4: S.Text = 1 - S.Text; break;
	case 5: S.Voice = 1 - S.Voice; break;
	default: S.Speed = FMath::Clamp(S.Speed + D, 0, 10); break;
	}
	if (!GConfig || FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { return; }
	const TCHAR* K[] = { TEXT("Mic"), TEXT("Device"), TEXT("Ask"), TEXT("Answer"), TEXT("Text"), TEXT("Voice"), TEXT("Speed") };
	const int32 V[] = { S.Mic, S.Device, S.Ask, S.Answer, S.Text, S.Voice, S.Speed };
	for (int32 i = 0; i < 7; ++i) { GConfig->SetInt(TalkSection, K[i], V[i], GGameUserSettingsIni); }
	GConfig->Flush(false, GGameUserSettingsIni);
}

// ---------------------------------------------------------------------------
// Ekran satırı
// ---------------------------------------------------------------------------

int32 UA9TalkWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const bool bWords = A9Type::Words() || A9Subs::On();   // altyazı açıksa sözler görünür; değilse tablette
	// Kişinin sözünü A9Subtitle çizer; burada yalnız mikrofonun hâli, duyulan soru ve uyarılar kalır.
	const bool bSpoken = !Who.IsEmpty() && A9Subs::On();
	const FString Said = bWords && !bSpoken ? Line : FString(), Ear0 = bWords ? Heard : FString(), Name = bWords && !bSpoken ? Who : FString();
	if (Level < 0.f && Said.IsEmpty() && Ear0.IsEmpty()) { return Layer; }
	const FVector2D S = G.GetLocalSize();
	const float K = FMath::Max(0.55f, static_cast<float>(S.Y / 1080.0));
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	const FSlateFontInfo Big = A9Type::Style(TEXT("Regular"), FMath::RoundToInt(18 * K)), Small = A9Type::Style(TEXT("Bold"), FMath::RoundToInt(12 * K));
	auto Box = [&](double X, double Y, double W, double H, const FLinearColor& C) { FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(X, Y))), White, ESlateDrawEffect::None, C); };
	auto Text = [&](const FString& T, const FSlateFontInfo& F, double Y, const FLinearColor& C)
	{
		const FVector2D W = Measure->Measure(T, F);
		FSlateDrawElement::MakeText(Out, Layer + 2, G.ToPaintGeometry(FVector2f(W.X, W.Y), FSlateLayoutTransform(FVector2f((S.X - W.X) * 0.5, Y))), T, F, ESlateDrawEffect::None, C);
	};
	TArray<FString> Rows, Words;
	FString Now;
	Said.ParseIntoArray(Words, TEXT(" "));
	const double Wide = FMath::Min(S.X * 0.66, 1080.0 * K);
	for (const FString& W : Words) { if (!Now.IsEmpty() && Measure->Measure(Now + TEXT(" ") + W, Big).X > Wide) { Rows.Add(Now); Now.Reset(); } Now += (Now.IsEmpty() ? TEXT("") : TEXT(" ")) + W; }
	if (!Now.IsEmpty()) { Rows.Add(Now); }
	const double H = (Ear0.IsEmpty() ? 0 : 26) * K + (Name.IsEmpty() ? 0 : 24) * K + Rows.Num() * 31 * K + (Level >= 0.f ? 34 * K : 0) + 26 * K;
	double Y = S.Y * 0.885 - H;
	A9Subs::Occupy(Y / FMath::Max(1.0, S.Y));
	double Need = 0.0;
	for (const FString& R : Rows) { Need = FMath::Max(Need, static_cast<double>(Measure->Measure(R, Big).X)); }
	for (int32 q = 0; q < 4; ++q) { const double In = q * 22.0 * K, Ww = Need + 190.0 * K - In * 2.0; Box((S.X - Ww) * 0.5, Y, Ww, H, FLinearColor(0.f, 0.f, 0.f, 0.17f)); }
	Y += 12 * K;
	if (!Ear0.IsEmpty()) { Text(Ear0, Small, Y, FLinearColor(0.55f, 0.55f, 0.52f)); Y += 26 * K; }
	if (!Name.IsEmpty()) { Text(Name, Small, Y, FLinearColor(1.f, 0.60f, 0.20f)); Y += 24 * K; }
	for (const FString& R : Rows) { Text(R, Big, Y, FLinearColor(0.88f, 0.86f, 0.80f)); Y += 31 * K; }
	if (Level >= 0.f)
	{
		// Kayıt işareti: kırmızı nokta ve seviye
		const double W = 260 * K, X = (S.X - W) * 0.5;
		Box(X - 28 * K, Y + 8 * K, 12 * K, 12 * K, FLinearColor(0.85f, 0.07f, 0.04f));
		Box(X, Y + 12 * K, W, 4 * K, FLinearColor(0.16f, 0.16f, 0.15f));
		Box(X, Y + 12 * K, W * FMath::Clamp(Level, 0.02f, 1.f), 4 * K, FLinearColor(0.80f, 0.76f, 0.62f));
	}
	return Layer + 2;
}

// ---------------------------------------------------------------------------

bool UA9TalkSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return W && (W->WorldType == EWorldType::Game || W->WorldType == EWorldType::PIE);
}

TStatId UA9TalkSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9TalkSubsystem, STATGROUP_Tickables); }

void UA9TalkSubsystem::Deinitialize()
{
	TArray<int16> Drop;
	Ear.Close(Drop);
	Super::Deinitialize();
}

UShipSystemsComponent* UA9TalkSubsystem::Ship() const
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const APawn* P = PC ? PC->GetPawn() : nullptr;
	for (const AActor* X = P ? P->GetAttachParentActor() : nullptr; X; X = X->GetAttachParentActor()) { if (UShipSystemsComponent* C = X->FindComponentByClass<UShipSystemsComponent>()) { return C; } }
	return nullptr;
}

FA9TalkFacts UA9TalkSubsystem::Facts() const
{
	FA9TalkFacts F;
	const FA9LunarMemoryRecord& M = A9LunarMemory::Get();
	const FA9BaseRecord& B = M.Base;
	F.Hours = B.Hours;
	F.Date = A9Ops::Today(B);
	F.Notes = M.Talk;
	F.bBase = B.bFounded;
	F.Buildings = A9Base::RunningCount(B);
	F.BaseKw = A9Base::PowerMade(B); F.BaseUse = A9Base::PowerUsed(B); F.BaseO2 = B.Oxygen; F.BaseFood = A9Base::FoodDays(B);
	for (const FA9BaseBuilding& X : B.Buildings) { F.Faults += X.Fault ? 1 : 0; }
	F.ShipPieces = B.Itv.Joined; F.ShipLoads = B.Itv.Loads;
	for (int32 i = 0; i < 6; ++i) { F.ShipTests += (B.Itv.Tests >> i) & 1; }
	if (const UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this)) { F.bLink = R->Link().Quality > 0.05f; }
	const AA9BaseSite* Site = AA9BaseSite::Find(GetWorld());
	if (Site) { F.Objective = A9Base::NextStep(B); }
	else if (const UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { F.Objective = G->TaskText(); }
	const UShipSystemsComponent* S = Ship();
	if (!S || Site) { return F; }
	const FShipSystemsState& T = S->GetState();
	F.bCraft = true;
	F.bBusA = T.bBusAPowered; F.bBusB = T.bBusBPowered; F.bPump = T.bO2PumpRunning;
	F.FuelKg = T.MainFuelKg; F.FuelPart = T.MainFuelFraction; F.FuelSeconds = T.FuelSecondsRemaining; F.RcsPart = T.RCSFuelFraction;
	F.Battery = T.BatteryFraction; F.Watts = T.PowerDrawWatts; F.TankO2 = T.O2TankFraction; F.CabinO2 = T.CabinO2Level; F.CabinCO2 = T.CabinCO2; F.PumpWatts = T.PumpWatts; F.BusBWatts = T.BusBWatts; F.bOverload = S->WasOverload(); F.HullC = T.HullTempC;
	F.O2Hours = S->GetO2EnduranceHours();
	if (const USpacecraftTelemetryComponent* Tm = S->GetOwner()->FindComponentByClass<USpacecraftTelemetryComponent>())
	{
		const FSpacecraftTelemetry& V = Tm->GetTelemetry();
		FVector P, N;
		float D = 0.f;
		F.bAltitude = Tm->GetSurfacePoint(P, N, D);
		F.AltitudeM = D; F.SinkMs = -V.VerticalSpeed; F.SpeedMs = FMath::Sqrt(FMath::Square(V.VerticalSpeed) + FMath::Square(V.HorizontalSpeed));
		F.bLanded = F.bAltitude && D < 0.6f && F.SpeedMs < 0.15f;
	}
	return F;
}

void UA9TalkSubsystem::Show(const FString& InWho, const FString& InLine, const FString& InHeard, float Seconds, bool InPerson)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!Panel && PC) { Panel = CreateWidget<UA9TalkWidget>(PC, UA9TalkWidget::StaticClass()); if (Panel) { Panel->SetVisibility(ESlateVisibility::HitTestInvisible); Panel->AddToViewport(12); } }
	if (!Panel) { return; }
	// Yanıt kendi dilindedir; sistem yazıları (kişi adı yoksa) arayüz dilinde.
	Panel->Who = InWho; Panel->Line = InWho.IsEmpty() ? A9Language::T(InLine) : InLine; Panel->Heard = InLine.IsEmpty() && InHeard != LastHeard ? A9Language::T(InHeard) : InHeard;
	if (!Panel->Line.IsEmpty() && Panel->Line != Told) { Told = Panel->Line; UA9TabletSubsystem::Heard(this, InWho.IsEmpty() ? FString(TEXT("NOTE")) : InWho, Panel->Line); }
	ShowLeft = Seconds;
	Panel->Redraw();
	if (!InWho.IsEmpty() && !InLine.IsEmpty()) { UA9SubtitleSubsystem::Say(this, TEXT("sohbet"), InPerson ? A9Subs::EVoice::Person : A9Subs::EVoice::Radio, InWho, InLine, Seconds - (InPerson ? 0.8f : 1.2f)); }
}

void UA9TalkSubsystem::Stop()
{
	if (Voice) { Voice->FadeOut(0.08f, 0.f); Voice = nullptr; }
	Talking = 0.f;
	Speaking.Reset();
	bPending = false;
	UA9SubtitleSubsystem::Clear(this, TEXT("sohbet"));
}

void UA9TalkSubsystem::Press()
{
	Stop();
	const A9Talk::FSettings& S = A9Talk::Settings();
	if (!S.Mic) { Show(FString(), TEXT("The microphone is off. Turn it on in Options, Audio, Talk to Houston"), FString(), 4.f); return; }
	FString Problem;
	if (!Ear.Open(S.Device, Problem)) { LastProblem = Problem; Show(FString(), Problem, FString(), 4.f); return; }
	Show(FString(), FString(), TEXT("Listening"), 20.f);
	if (const TSharedPtr<A9Voice::IRecogniser> R = A9Voice::Best(Mind.Tongue)) { Async(EAsyncExecution::Thread, [R]() { R->Warm(); }); }
	if (Panel) { Panel->Level = 0.f; }
}

void UA9TalkSubsystem::Release()
{
	if (Panel) { Panel->Level = -1.f; }
	if (!Ear.IsOpen()) { return; }
	TArray<int16> Pcm;
	Ear.Close(Pcm);
	int32 Peak = 0;
	for (const int16 X : Pcm) { Peak = FMath::Max(Peak, FMath::Abs(static_cast<int32>(X))); }
	if (Pcm.Num() < A9Voice::EarRate * 3 / 10) { Show(FString(), FString(), FString(), 0.f); return; }
	if (Peak < 260) { LastProblem = TEXT("silent"); Show(FString(), TEXT("The microphone is silent. Check it in Windows"), FString(), 4.f); return; }
	const int32 Want = A9Talk::Settings().Ask;
	const EA9Tongue Prefer = Want ? static_cast<EA9Tongue>(Want - 1) : Mind.Tongue;
	const TSharedPtr<A9Voice::IRecogniser> R = A9Voice::Best(Prefer);
	if (!R || !R->Knows(Prefer))
	{
		static const TCHAR* const N[] = { TEXT("English"), TEXT("Danish"), TEXT("Turkish") };
		LastProblem = TEXT("no recogniser");
		Show(FString(), FString::Printf(TEXT("Windows has no offline speech recognition for %s on this computer"), N[static_cast<int32>(Prefer)]), FString(), 6.f);
		return;
	}
	Show(FString(), FString(), TEXT("One moment"), 14.f);
	Hearing = MakeShared<FJob>();
	TSharedPtr<FJob> Job = Hearing;
	Async(EAsyncExecution::Thread, [Job, R, Prefer, Pcm = MoveTemp(Pcm)]()
	{
		const double Start = FPlatformTime::Seconds();
		Job->bOk = R->Hear(Pcm, Prefer, Job->Text, Job->Tongue, Job->Sure);
		Job->Seconds = FPlatformTime::Seconds() - Start;
		Job->bDone = true;
	});
}

void UA9TalkSubsystem::Ask(const FString& Said, TOptional<EA9Tongue> Heard)
{
	Stop();
	++Asked;
	LastHeard = Said;
	const FA9TalkFacts F = Facts();
	FA9TalkReply R = Mind.Answer(Said, F, Heard);
	const int32 Force = A9Talk::Settings().Answer;
	if (Force && static_cast<int32>(R.Tongue) != Force - 1) { FA9TalkMind Other = Mind; R = Other.Repeat(R, F, static_cast<EA9Tongue>(Force - 1)); }
	LastLine = R.Text;
	UE_LOG(LogA9Talk, Display, TEXT("[A9] SORU \"%s\" -> %s: \"%s\" (konu %d, dil %d, veri %d)"), *Said, A9Talk::Name(R.Who, R.Tongue), *R.Text, static_cast<int32>(R.Topic), static_cast<int32>(R.Tongue), R.bKnown);
	Send(R, F, Said);
}

void UA9TalkSubsystem::Send(const FA9TalkReply& R, const FA9TalkFacts& F, const FString& Said)
{
	Pending = R;
	bPending = true;
	// Ses Dünya'ya gidip gelir; Ay'da bu iki buçuk saniyedir. Telsiz görev sesiyle meşgulse sıra beklenir.
	Delay = F.bLink ? FMath::Clamp(F.LinkDelaySec * 2.f, 0.4f, 2.6f) : 0.6f;
	if (!Said.IsEmpty()) { Show(FString(), FString(), Said, 16.f); }
	if (A9Talk::Settings().Voice)
	{
		if (const FA9VoiceToken* V = A9Voice::Pick(R.Tongue, R.Who))
		{
			Speaking = MakeShared<FJob>();
			TSharedPtr<FJob> Job = Speaking;
			const FA9VoiceToken Token = *V;
			const UA9RadioSubsystem* Rd = UA9RadioSubsystem::Get(this);
			const float Quality = Rd ? Rd->Link().Quality : 1.f, Pitch = static_cast<float>((static_cast<int32>(R.Who) * 3) % 7) - 2.f;
			const int32 Rate = A9Talk::Settings().Speed - 5;
			Async(EAsyncExecution::Thread, [Job, Token, Text = R.Text, Quality, Pitch, Rate]()
			{
				Job->Speech = A9Voice::Speak(Text, Token, Rate, Pitch);
				if (Job->Speech.bOk) { A9Voice::Radio(Job->Speech.Pcm, Quality); }
				Job->bDone = true;
			});
		}
		else { LastProblem = TEXT("no voice for this language"); }
	}
}

void UA9TalkSubsystem::Call(EA9Speaker Who, int32 Help, int32 Sign)
{
	const FA9TalkFacts F = Facts();
	FA9TalkReply R;
	R.Who = Who;
	const int32 Force = A9Talk::Settings().Answer;
	R.Tongue = Force ? static_cast<EA9Tongue>(Force - 1) : Mind.Tongue;
	R.Topic = EA9Topic::Power;
	R.Text = Sign ? A9Talk::CraftAdvice(Sign, R.Tongue, Help) : A9Talk::PumpAdvice(F, R.Tongue, Help);
	R.bKnown = true;
	if (R.Text.IsEmpty() || bPending) { return; }
	UE_LOG(LogA9Talk, Display, TEXT("[A9] YERDEN: %s"), *R.Text);
	Send(R, F, FString());
}

void UA9TalkSubsystem::Greet()
{
	FA9CareerFile* C = A9Career::File();
	if (!C || C->bGreeted || C->Past == 0 || bPending) { return; }
	const int32 Force = A9Talk::Settings().Answer;
	FA9TalkReply R;
	R.Tongue = Force ? static_cast<EA9Tongue>(Force - 1) : static_cast<EA9Tongue>(FMath::Clamp(A9Language::Interface(), 0, 2));
	static const TCHAR* Say[3][3] = {
		{ TEXT("Good morning, {0}. This is Houston. You have flown worse machines than this one. Start with main bus A."), TEXT("Good morning, {0}. This is Houston. Nothing has power yet, and you know why that matters. Start with main bus A."), TEXT("Good morning, {0}. This is Houston. You will ask why everything is dark: we never wake a ship until someone is watching. Start with main bus A.") },
		{ TEXT("Godmorgen, {0}. Det er Houston. Du har fl\u00f8jet v\u00e6rre maskiner end denne. Begynd med hovedbus A."), TEXT("Godmorgen, {0}. Det er Houston. Intet har str\u00f8m endnu, og du ved, hvorfor det er vigtigt. Begynd med hovedbus A."), TEXT("Godmorgen, {0}. Det er Houston. Du vil sp\u00f8rge, hvorfor alt er m\u00f8rkt: vi v\u00e6kker aldrig et skib, f\u00f8r nogen holder \u00f8je. Begynd med hovedbus A.") },
		{ TEXT("G\u00fcnayd\u0131n {0}. Buras\u0131 Houston. Sen bundan daha k\u00f6t\u00fc makineler u\u00e7urdun. Ana bara A ile ba\u015fla."), TEXT("G\u00fcnayd\u0131n {0}. Buras\u0131 Houston. Hen\u00fcz hi\u00e7bir \u015feyde elektrik yok, bunun neden \u00f6nemli oldu\u011funu biliyorsun. Ana bara A ile ba\u015fla."), TEXT("G\u00fcnayd\u0131n {0}. Buras\u0131 Houston. Neden karanl\u0131k diye soracaks\u0131n: biri izlemeden gemiyi uyand\u0131rmay\u0131z. Ana bara A ile ba\u015fla.") } };
	FString First = C->Name, Rest;
	C->Name.Split(TEXT(" "), &First, &Rest);
	R.Text = FString(Say[static_cast<int32>(R.Tongue)][FMath::Clamp<int32>(C->Past, 1, 3) - 1]).Replace(TEXT("{0}"), *First);
	R.bKnown = true;
	C->bGreeted = true;
	A9Career::Changed();
	UE_LOG(LogA9Talk, Display, TEXT("[A9] KARSILAMA: %s"), *R.Text);
	Send(R, Facts(), FString());
}

void UA9TalkSubsystem::Reply(const FA9TalkReply& R)
{
	float Seconds = 2.5f + R.Text.Len() * 0.06f;
	if (Speaking && Speaking->Speech.bOk)
	{
		const TArray<int16>& P = Speaking->Speech.Pcm;
		USoundWaveProcedural* W = NewObject<USoundWaveProcedural>(this);
		W->SetSampleRate(A9Voice::SpeechRate);
		W->NumChannels = 1;
		W->Duration = static_cast<float>(P.Num()) / A9Voice::SpeechRate;
		W->SoundGroup = SOUNDGROUP_Voice;
		W->bLooping = false;
		W->QueueAudio(reinterpret_cast<const uint8*>(P.GetData()), P.Num() * 2);
		Voice = UGameplayStatics::SpawnSound2D(this, W, FMath::Max(0.001f, UA9RadioSubsystem::Comm(this)), 1.f, 0.f, nullptr, false, false);
		Seconds = W->Duration;
		LastSpeak = Speaking->Speech.Seconds;
	}
	else if (Speaking) { LastProblem = Speaking->Speech.Problem; UE_LOG(LogA9Talk, Warning, TEXT("[A9] Seslendirme olmadı: %s"), *LastProblem); }
	Speaking.Reset();
	Talking = Seconds;
	if (A9Talk::Settings().Text || !Voice) { Show(A9Talk::Name(R.Who, R.Tongue), R.Text, LastHeard, Seconds + 1.2f); } else { Show(FString(), FString(), FString(), 0.f); }
}

void UA9TalkSubsystem::Note(A9Talk::ENote Kind, float Value)
{
	FA9LunarMemoryRecord& M = A9LunarMemory::Get();
	const uint8 K = static_cast<uint8>(Kind);
	if (M.Talk.Num() && M.Talk.Last().Kind == K && M.Base.Hours - M.Talk.Last().Hours < 0.2) { return; }
	M.Talk.Add({ M.Base.Hours, K, Value });
	while (M.Talk.Num() > 24) { M.Talk.RemoveAt(0); }
	A9LunarMemory::Save();
	UE_LOG(LogA9Talk, Display, TEXT("[A9] Houston not aldı: olay %d, %.2f"), K, Value);
}

void UA9TalkSubsystem::Watch(float Dt)
{
	WatchIn -= Dt;
	if (WatchIn > 0.f) { return; }
	WatchIn = 0.5f;
	const int32 Pieces = A9LunarMemory::Get().Base.Itv.Joined;
	if (WasPieces >= 0 && Pieces > WasPieces) { Note(A9Talk::ENote::PieceJoined, static_cast<float>(Pieces)); }
	WasPieces = Pieces;
	const UShipSystemsComponent* S = Ship();
	const UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>();
	if (!S || !Story) { bWatching = false; return; }
	const FShipSystemsState& T = S->GetState();
	const float Down = Story->GetTouchdownReport().Num() ? FMath::Abs(Story->GetTouchdownReport()[0]) : 0.f;
	if (bWatching)
	{
		// Yer, telemetriden görür ve kendiliğinden söyler. Kolayda adım adım, Standart'ta ipucu, Apollo'da yalnız bilgi.
		const UFailureDirectorComponent* D = S->GetOwner() ? S->GetOwner()->FindComponentByClass<UFailureDirectorComponent>() : nullptr;
		const int32 Help = Aether9CVars::IsEasyMode() || (D && D->GetDifficulty() == EA9Difficulty::Training) ? 2 : (D && D->GetDifficulty() == EA9Difficulty::Apollo ? 0 : 1);
		if (S->WasOverload() && !bToldTrip) { bToldTrip = true; Call(EA9Speaker::Engineer, Help); }
		else if (!S->WasOverload() && T.PumpWatts > 270.f && !bToldPump) { bToldPump = true; Call(EA9Speaker::Engineer, Help); }
		if (!S->WasOverload()) { bToldTrip = false; }
		if (T.PumpDrag < 1.05f) { bToldPump = false; }
		if (D)
		{
			// Isınan radar ve zorlanan bilgisayar: aynı belirti bir kez söylenir, düzelince yeniden söylenebilir.
			const A9Wear::ERadar Radar = D->GetWear().Radar;
			const int32 Sign = Radar == A9Wear::ERadar::Cut ? 2 : (Radar == A9Wear::ERadar::Noisy ? 1 : (D->GetComputerLoad() > 1.f ? 3 : 0));
			if (Sign && Sign != ToldSign) { Call(Sign == 3 ? EA9Speaker::Houston : EA9Speaker::Engineer, Help, Sign); }
			ToldSign = Sign;
		}
		if (bWasA && !T.bBusAPowered) { Note(A9Talk::ENote::BusALost, 0.f); }
		if (bWasB && !T.bBusBPowered) { Note(A9Talk::ENote::BusBLost, 0.f); }
		else if (bWasPump && !T.bO2PumpRunning && T.bBusBPowered) { Note(A9Talk::ENote::PumpStopped, 0.f); }
		const bool bNowLow = T.MainFuelFraction < 0.08f;
		if (bNowLow && !bLow) { Note(A9Talk::ENote::LowFuel, T.MainFuelFraction); }
		bLow = bNowLow;
		if (Down > 0.01f && !FMath::IsNearlyEqual(Down, WasDown, 0.001f)) { Note(A9Talk::ENote::Landing, Down); }
	}
	else { bLow = T.MainFuelFraction < 0.08f; }
	bWatching = Clock > 4.f;
	bWasA = T.bBusAPowered; bWasB = T.bBusBPowered; bWasPump = T.bO2PumpRunning; WasDown = Down;
}

void UA9TalkSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World && World->HasBegunPlay() ? World->GetFirstPlayerController() : nullptr;
	if (!PC) { return; }
	const float Dt = FMath::Min(DeltaTime, 0.1f);
	Clock += Dt;
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	const bool bMenu = Menu && Menu->IsMenuOpen();
	if (!bMenu) { Watch(Dt); }

	const bool bPad = PC->IsInputKeyDown(EKeys::Gamepad_LeftShoulder) && PC->IsInputKeyDown(EKeys::Gamepad_RightShoulder);
	const bool bWant = !bMenu && (PC->IsInputKeyDown(EKeys::RightControl) || bPad);
	HeldFor = bWant ? HeldFor + Dt : 0.f;
	if (bWant && !bHeld && HeldFor > 0.12f) { bHeld = true; Press(); }
	else if (!bWant && bHeld) { bHeld = false; Release(); }
	if (Ear.IsOpen() && Panel) { Panel->Level = Ear.Level(); Panel->Redraw(); if (HeldFor > 14.5f) { bHeld = false; HeldFor = -100.f; Release(); } }

	if (Hearing && Hearing->bDone)
	{
		const TSharedPtr<FJob> Job = Hearing;
		Hearing.Reset();
		LastHear = Job->Seconds;
		UE_LOG(LogA9Talk, Display, TEXT("[A9] DUYULDU %d \"%s\" güven %.2f, %.2f sn"), Job->bOk, *Job->Text, Job->Sure, Job->Seconds);
		if (Job->bOk) { Ask(Job->Text, Job->Tongue); }
		else { const TCHAR* const Again[] = { TEXT("Sorry, we did not catch that. Say again?"), TEXT("Undskyld, det fik vi ikke fat i. Gentag, tak."), TEXT("\u00D6z\u00FCr dileriz, anlayamad\u0131k. Tekrar eder misiniz?") }; Show(TEXT("Houston"), Again[static_cast<int32>(Mind.Tongue)], FString(), 4.f); }
	}
	if (bPending)
	{
		Delay -= Dt;
		const UA9LandingGuideSubsystem* G = World->GetSubsystem<UA9LandingGuideSubsystem>();
		if (Delay <= 0.f && (!Speaking || Speaking->bDone) && !(G && G->IsRadioTalking() && Delay > -9.f)) { bPending = false; Reply(Pending); }
	}
	Talking = FMath::Max(0.f, Talking - Dt);
	if (Talking <= 0.f && Voice) { Voice->Stop(); Voice = nullptr; }
	if (ShowLeft > 0.f && !Ear.IsOpen())
	{
		ShowLeft -= Dt;
		if (ShowLeft <= 0.f && Panel) { Panel->Who.Reset(); Panel->Line.Reset(); Panel->Heard.Reset(); Panel->Level = -1.f; Panel->Redraw(); }
	}
}

FString UA9TalkSubsystem::State() const
{
	const TSharedPtr<A9Voice::IRecogniser> R = A9Voice::Best(EA9Tongue::English);
	FString D = R ? TEXT(" ") + R->Name() : FString();
	for (const FString& X : FA9Ear::Devices()) { D += TEXT(" [") + X + TEXT("]"); }
	return FString::Printf(TEXT("soru %d | konuşuyor %.1f | tanıma %.2f sn, seslendirme %.2f sn | ses var en %d da %d tr %d | tanıyıcı en %d da %d tr %d | mikrofon%s | not %d | sorun %s"), Asked, Talking, LastHear, LastSpeak,
		A9Voice::Pick(EA9Tongue::English, EA9Speaker::Houston) ? 1 : 0, A9Voice::Pick(EA9Tongue::Danish, EA9Speaker::Houston) ? 1 : 0, A9Voice::Pick(EA9Tongue::Turkish, EA9Speaker::Houston) ? 1 : 0,
		R && R->Knows(EA9Tongue::English) ? 1 : 0, R && R->Knows(EA9Tongue::Danish) ? 1 : 0, R && R->Knows(EA9Tongue::Turkish) ? 1 : 0, D.IsEmpty() ? TEXT(" yok") : *D, A9LunarMemory::Get().Talk.Num(), LastProblem.IsEmpty() ? TEXT("yok") : *LastProblem);
}
