// A9StaffTalk.cpp

#include "Talk/A9StaffTalk.h"

#include "Async/Async.h"
#include "Audio/A9AcousticsSubsystem.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "Living/A9LunarMemory.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Radio/A9RadioSubsystem.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWaveProcedural.h"
#include "Talk/A9CrewVoice.h"
#include "Talk/A9TomVoice.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9Subtitle.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9StaffTalk, Log, All);

namespace
{
	constexpr double StaffHear = 15.0;       // konuşma bu uzaklıkta başlar, m
	constexpr double StaffShy = 2.6;         // bu kadar yaklaşan birini görünce susup selam verirler, m
	constexpr float StaffBreath = 0.32f;     // iki kişinin sözü arasında, s
	const FName StaffTalkKey(TEXT("kadro_sohbet")), StaffHelloKey(TEXT("kadro_selam")), StaffChannel(TEXT("Staff"));

	FAutoConsoleCommandWithWorldAndArgs CmdStaffTalk(TEXT("a9.KadroKonus"), TEXT("Kaldırımdaki iki görevlinin konuşması: durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
	{
		if (const UA9StaffTalk* T = World ? World->GetSubsystem<UA9StaffTalk>() : nullptr) { UE_LOG(LogA9StaffTalk, Display, TEXT("[A9] %s"), *T->Debug()); }
	}));

	/** "[.5]" duraksama işaretlerini siler; ses anahtarı bu metindir (Python'daki duz() ile aynı). */
	FString StaffPlain(const FString& In)
	{
		FString R;
		bool bMark = false, bSpace = false;
		for (const TCHAR C : In)
		{
			if (C == TEXT('[')) { bMark = true; continue; }
			if (C == TEXT(']')) { bMark = false; continue; }
			if (bMark) { continue; }
			if (FChar::IsWhitespace(C)) { bSpace = R.Len() > 0; continue; }
			if (bSpace) { R.AppendChar(TEXT(' ')); bSpace = false; }
			R.AppendChar(C);
		}
		return R;
	}
}

const A9StaffTalk::FScript& A9StaffTalk::Script()
{
	static const FScript All = []()
	{
		FScript S;
		TArray<FString> Rows;
		FFileHelper::LoadFileToStringArray(Rows, *(FPaths::ProjectContentDir() / TEXT("Data/Talk/kadro.txt")));
		TArray<FLine>* B = nullptr;
		for (const FString& L : Rows)
		{
			if (L.StartsWith(TEXT("@"))) { B = &(L.StartsWith(TEXT("@hello")) ? S.Hellos : S.Talks).AddDefaulted_GetRef(); if (L.StartsWith(TEXT("@marlow"))) { S.Marlow = S.Talks.Num() - 1; } continue; }
			if (!B || !(L.StartsWith(TEXT("E|")) || L.StartsWith(TEXT("R|")))) { continue; }
			TArray<FString> P;
			L.ParseIntoArray(P, TEXT("|"), false);
			if (P.Num() < 4) { continue; }
			FLine& X = B->AddDefaulted_GetRef();
			X.Who = P[0] == TEXT("E") ? 0 : 1;
			X.Voice = StaffPlain(P[1]);
			for (int32 i = 0; i < 3; ++i) { X.Text[i] = StaffPlain(P[i + 1]); }
		}
		return S;
	}();
	return All;
}

bool UA9StaffTalk::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return W && W->IsGameWorld() && Super::ShouldCreateSubsystem(Outer);
}

TStatId UA9StaffTalk::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9StaffTalk, STATGROUP_Tickables); }

void UA9StaffTalk::Deinitialize() { End(false); Super::Deinitialize(); }

void UA9StaffTalk::Feed(const FVector& Engineer, const FVector& Guide, double Far, bool bTogether)
{
	At[0] = Engineer; At[1] = Guide; Away = Far; bPair = bTogether; Fed = 0.f;
}

bool UA9StaffTalk::Quiet() const
{
	const UWorld* W = GetWorld();
	const UA9MenuSubsystem* Menu = W->GetSubsystem<UA9MenuSubsystem>();
	const UA9LandingGuideSubsystem* Radio = W->GetSubsystem<UA9LandingGuideSubsystem>();
	const UA9TomVoice* Tom = W->GetSubsystem<UA9TomVoice>();
	return !((Menu && Menu->IsMenuOpen()) || (Radio && Radio->IsRadioTalking()) || (Tom && Tom->IsSpeaking()));
}

void UA9StaffTalk::Begin(bool bHello)
{
	const TArray<TArray<A9StaffTalk::FLine>>& From = bHello ? A9StaffTalk::Script().Hellos : A9StaffTalk::Script().Talks;
	if (From.Num() == 0) { return; }
	Lines = &From[A9LunarMemory::Get().Tom.FindRef(bHello ? StaffHelloKey : StaffTalkKey) % From.Num()];
	bHelloNow = bHello;
	Row = 0;
	Next();
}

void UA9StaffTalk::End(bool bFinished)
{
	if (Sound) { if (bFinished) { Sound->Stop(); } else { Sound->FadeOut(0.18f, 0.f); } Sound = nullptr; }
	if (Lines && bFinished)
	{
		const A9StaffTalk::FScript& S = A9StaffTalk::Script();
		const bool bAboutTom = !bHelloNow && S.Talks.IsValidIndex(S.Marlow) && Lines == &S.Talks[S.Marlow];
		Lines = nullptr;
		if (bAboutTom) { UA9TomVoice::Say(this, FName(TEXT("overheard"))); }
		// Yarıda kalan konuşma sonraki buluşmada baştan anlatılır.
		uint8& N = A9LunarMemory::Get().Tom.FindOrAdd(bHelloNow ? StaffHelloKey : StaffTalkKey);
		N = static_cast<uint8>((N + 1) % 250);
		A9LunarMemory::Save();
		UE_LOG(LogA9StaffTalk, Display, TEXT("[A9] KADRO SOHBETI bitti: %s %d"), bHelloNow ? TEXT("selam") : TEXT("konuşma"), N);
	}
	Lines = nullptr;
	Job.Reset();
	Shape.Reset();
	Left = 0.f;
	bGap = false;
	Rest = bHelloNow ? 6.f : 4.f;
}

void UA9StaffTalk::Next()
{
	if (!Lines || Row >= Lines->Num()) { End(true); return; }
	Job = MakeShared<FJob, ESPMode::ThreadSafe>();
	const FString Line = (*Lines)[Row].Voice;
	Async(EAsyncExecution::ThreadPool, [J = Job, Line]() { A9CrewVoice::Load(Line, A9CrewVoice::Staff, J->Speech); J->bDone = true; });
}

void UA9StaffTalk::Tick(float DeltaTime)
{
	Fed += DeltaTime;
	Rest = FMath::Max(0.f, Rest - DeltaTime);
	Greeted = FMath::Max(0.f, Greeted - DeltaTime);
	const bool bHere = Fed < 0.5f && bPair && Away < StaffHear * 1.35;
	if (!Lines)
	{
		if (!bHere || Rest > 0.f || !Quiet()) { return; }
		if (Away < StaffShy) { if (Greeted <= 0.f) { Greeted = 90.f; Begin(true); } }
		else if (Away < StaffHear) { Begin(false); }
		return;
	}
	// Uzaklaşan, ayrılan ya da yanlarına sokulan biri konuşmayı keser.
	if (!bHere || (!bHelloNow && Away < StaffShy)) { End(false); Rest = Away < StaffShy ? 0.45f : 4.f; return; }
	if (Job.IsValid())
	{
		if (!Job->bDone) { return; }
		const A9StaffTalk::FLine& L = (*Lines)[Row];
		Who = L.Who;
		Into = 0.f;
		bGap = false;
		const FA9Speech& S = Job->Speech;
		Left = S.bOk ? static_cast<float>(S.Seconds) : 1.2f + L.Voice.Len() * 0.055f;      // ses yoksa yalnız altyazı
		Shape.Reset();
		if (S.bOk)
		{
			const int32 Step = A9Voice::SpeechRate / 40;
			for (int32 i = 0; i < S.Pcm.Num(); i += Step)
			{
				double Sum = 0.0;
				const int32 To = FMath::Min(i + Step, S.Pcm.Num());
				for (int32 k = i; k < To; ++k) { Sum += FMath::Square(S.Pcm[k] / 32768.0); }
				Shape.Add(static_cast<float>(FMath::Clamp(FMath::Sqrt(Sum / FMath::Max(1, To - i)) * 6.0, 0.0, 1.0)));
			}
			if (!Field)
			{
				Field = NewObject<USoundAttenuation>(this);
				FSoundAttenuationSettings& F = Field->Attenuation;
				F.bAttenuate = true;
				F.bSpatialize = true;
				F.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound;
				F.dBAttenuationAtMax = -42.f;
				F.AttenuationShape = EAttenuationShape::Sphere;
				F.AttenuationShapeExtents = FVector(220.0, 0.0, 0.0);
				F.FalloffDistance = 2300.f;
				A9Acoustics::Send(F);
			}
			USoundWaveProcedural* W = NewObject<USoundWaveProcedural>(this);
			W->SetSampleRate(A9Voice::SpeechRate);
			W->NumChannels = 1;
			W->Duration = Left;
			W->SoundGroup = SOUNDGROUP_Voice;
			W->bLooping = false;
			W->QueueAudio(reinterpret_cast<const uint8*>(S.Pcm.GetData()), S.Pcm.Num() * 2);
			Sound = UGameplayStatics::SpawnSoundAtLocation(this, W, At[Who], FRotator::ZeroRotator, FMath::Max(0.001f, UA9RadioSubsystem::Ambient(this)), 1.f, 0.f, Field, nullptr, false);
		}
		static const TCHAR* const Names[2][3] = { { TEXT("Engineer"), TEXT("Ingeniør"), TEXT("Mühendis") }, { TEXT("Guide"), TEXT("Guide"), TEXT("Rehber") } };
		const int32 T = FMath::Clamp(A9Language::Subtitles(), 0, 2);
		UA9SubtitleSubsystem::Say(this, StaffChannel, A9Subs::EVoice::Person, Names[Who][T], L.Text[T], Left, Names[Who][0]);
		UA9SubtitleSubsystem::At(this, StaffChannel, At[Who]);
		++Said;
		UE_LOG(LogA9StaffTalk, Display, TEXT("[A9] KADRO SOHBETI %s (%s, %.1f m): %s"), Names[Who][0], S.bOk ? TEXT("ses") : TEXT("yalnız yazı"), Away, *L.Voice);
		Job.Reset();
		return;
	}
	Into += DeltaTime;
	if (Sound) { Sound->SetWorldLocation(At[Who]); }
	Left -= DeltaTime;
	if (Left > 0.f) { return; }
	if (!bGap) { bGap = true; Left = StaffBreath; if (Sound) { Sound->Stop(); Sound = nullptr; } return; }
	bGap = false;
	++Row;
	Next();
}

FVector2D UA9StaffTalk::Mouth() const
{
	if (Speaker() < 0) { return FVector2D::ZeroVector; }
	if (Shape.Num() == 0) { return FVector2D(FMath::Max(0.0, FMath::Sin(Into * 17.0) * 0.5 + FMath::Sin(Into * 7.3) * 0.4), 0.3); }
	const float K = Into * 40.f;
	const int32 i = FMath::Clamp(static_cast<int32>(K), 0, Shape.Num() - 1), n = FMath::Min(i + 1, Shape.Num() - 1);
	const float V = FMath::Lerp(Shape[i], Shape[n], FMath::Frac(K));
	return FVector2D(V, 0.25 + 0.35 * V);
}

FString UA9StaffTalk::Debug() const
{
	return FString::Printf(TEXT("KADRO SOHBETI konuşuyor %d kişi %d satır %d söylenen %d uzaklık %.1f yan yana %d"), IsTalking() ? 1 : 0, Speaker(), Row, Said, Away, bPair ? 1 : 0);
}

bool A9StaffTalk::SelfTest(FString& Out)
{
	int32 Total = 0, Mute = 0, Untold = 0, Alone = 0;
	double Longest = 0.0;
	const FScript& S = Script();
	for (const TArray<TArray<FLine>>* Set : { &S.Talks, &S.Hellos })
	{
		for (const TArray<FLine>& B : *Set)
		{
			double Sum = 0.0;
			int32 Seen = 0;
			for (const FLine& L : B)
			{
				++Total;
				Seen |= 1 << L.Who;
				FA9Speech V;
				if (!A9CrewVoice::Load(L.Voice, A9CrewVoice::Staff, V) || V.Seconds < 0.25) { ++Mute; }
				Sum += V.Seconds + StaffBreath;
				for (const FString& T : L.Text) { if (T.IsEmpty() || T.Contains(TEXT("["))) { ++Untold; } }
			}
			if (Set == &S.Talks) { Longest = FMath::Max(Longest, Sum); if (Seen != 3) { ++Alone; } }
		}
	}
	Out = FString::Printf(TEXT("%d konuşma, %d selam, %d söz, sessiz %d, çevirisi eksik %d, tek kişilik %d, en uzunu %.0f sn"), S.Talks.Num(), S.Hellos.Num(), Total, Mute, Untold, Alone, Longest);
	return S.Talks.Num() >= 5 && S.Hellos.Num() >= 4 && Mute == 0 && Untold == 0 && Alone == 0 && Longest < 46.0;      // yan yana 46-53 sn dururlar
}
