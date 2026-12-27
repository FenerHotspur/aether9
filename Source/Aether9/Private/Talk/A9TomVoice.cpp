// A9TomVoice.cpp

#include "Talk/A9TomVoice.h"

#include "Async/Async.h"
#include "Cinematics/A9CinematicDirector.h"
#include "Cinematics/A9FilmSubsystem.h"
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
#include "Sound/SoundWaveProcedural.h"
#include "Talk/A9CrewVoice.h"
#include "Talk/A9ShipTalk.h"
#include "Talk/A9StaffTalk.h"
#include "Talk/A9TalkSubsystem.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9Subtitle.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Tom, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarTom(TEXT("a9.Tom"), 1, TEXT("Thomas kendi kendine konuşur: 0 kapalı, 1 açık."));
	constexpr float TomGap = 40.f;            // iki söz arasında en az bu kadar sessizlik, s
	constexpr double TomPatience = 20.0;      // sırası bu sürede gelmeyen söz unutulur

	FAutoConsoleCommandWithWorldAndArgs CmdTom(TEXT("a9.TomSoyle"), TEXT("Thomas: <anahtar> | durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const UA9TomVoice* T = World ? World->GetSubsystem<UA9TomVoice>() : nullptr;
		if (!T) { return; }
		if (Args.Num() && Args[0] != TEXT("durum")) { UA9TomVoice::Say(World, FName(*Args[0])); }
		UE_LOG(LogA9Tom, Display, TEXT("[A9] %s"), *T->Debug());
	}));

	/** "[.8]" duraksama işaretlerini siler. Python'daki duz() ile aynı sonucu vermeli: ses anahtarı budur. */
	FString TomPlain(const FString& In)
	{
		FString R;
		bool bMark = false, bGap = false;
		for (const TCHAR C : In)
		{
			if (C == TEXT('[')) { bMark = true; continue; }
			if (C == TEXT(']')) { bMark = false; continue; }
			if (bMark) { continue; }
			if (FChar::IsWhitespace(C)) { bGap = R.Len() > 0; continue; }
			if (bGap) { R.AppendChar(TEXT(' ')); bGap = false; }
			R.AppendChar(C);
		}
		return R;
	}
}

const TMap<FName, TArray<A9Tom::FBlock>>& A9Tom::Script()
{
	static const TMap<FName, TArray<FBlock>> All = []()
	{
		TMap<FName, TArray<FBlock>> M;
		TArray<FString> Rows;
		FFileHelper::LoadFileToStringArray(Rows, *(FPaths::ProjectContentDir() / TEXT("Data/Talk/tom.txt")));
		FBlock* B = nullptr;
		for (const FString& L : Rows)
		{
			if (L.StartsWith(TEXT("@")))
			{
				FString Name = L.Mid(1), Mark;
				const bool bTense = Name.Contains(TEXT("!"));
				Name = Name.Replace(TEXT("!"), TEXT("")).TrimStartAndEnd();
				B = &M.FindOrAdd(FName(*Name)).AddDefaulted_GetRef();
				B->bTense = bTense;
			}
			else if (B && (L.StartsWith(TEXT("T|")) || L.StartsWith(TEXT("P|")) || L.StartsWith(TEXT("H|")) || L.StartsWith(TEXT("R|"))))
			{
				TArray<FString> P;
				L.ParseIntoArray(P, TEXT("|"), false);
				if (P.Num() < 4) { continue; }
				FLine& X = B->Lines.AddDefaulted_GetRef();
				X.bRadio = P[0] == TEXT("P");
				X.Who = P[0][0];
				X.Voice = TomPlain(P[1]);
				for (int32 i = 0; i < 3; ++i) { X.Text[i] = TomPlain(P[i + 1]); }
			}
		}
		return M;
	}();
	return All;
}

bool UA9TomVoice::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return W && W->IsGameWorld() && Super::ShouldCreateSubsystem(Outer);
}

TStatId UA9TomVoice::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9TomVoice, STATGROUP_Tickables); }

void UA9TomVoice::Say(const UObject* World, FName Key)
{
	const UWorld* W = World ? World->GetWorld() : nullptr;
	UA9TomVoice* T = W ? W->GetSubsystem<UA9TomVoice>() : nullptr;
	if (!T || CVarTom.GetValueOnGameThread() == 0 || T->Asked.Contains(Key)) { return; }
	const TArray<A9Tom::FBlock>* B = A9Tom::Script().Find(Key);
	const uint8* Told = A9LunarMemory::Get().Tom.Find(Key);
	if (!B || (Told && *Told >= B->Num())) { return; }
	T->Asked.Add(Key, T->Clock);
}

bool UA9TomVoice::Play(const UObject* World, FName Key)
{
	const UWorld* W = World ? World->GetWorld() : nullptr;
	UA9TomVoice* T = W ? W->GetSubsystem<UA9TomVoice>() : nullptr;
	const TArray<A9Tom::FBlock>* B = A9Tom::Script().Find(Key);
	if (!T || !B || !B->Num()) { UE_LOG(LogA9Tom, Error, TEXT("[A9] SAHNE SOZU YOK: %s"), *Key.ToString()); return false; }
	if (T->Voice) { T->Voice->Stop(); T->Voice = nullptr; }
	T->Now = &(*B)[0];
	T->Row = 0; T->Left = 0.f;
	UE_LOG(LogA9Tom, Display, TEXT("[A9] SAHNE %s"), *Key.ToString());
	T->Next();
	return true;
}

void UA9TomVoice::Hush(const UObject* World, float Seconds)
{
	const UWorld* W = World ? World->GetWorld() : nullptr;
	if (UA9TomVoice* T = W ? W->GetSubsystem<UA9TomVoice>() : nullptr) { T->Rest = FMath::Max(T->Rest, Seconds); }
}

bool UA9TomVoice::Talking(const UObject* World)
{
	const UWorld* W = World ? World->GetWorld() : nullptr;
	const UA9TomVoice* T = W ? W->GetSubsystem<UA9TomVoice>() : nullptr;
	return T && T->IsSpeaking();
}

bool UA9TomVoice::Quiet(bool bTense) const
{
	const UWorld* W = GetWorld();
	const UA9MenuSubsystem* Menu = W->GetSubsystem<UA9MenuSubsystem>();
	const UA9FilmSubsystem* Film = W->GetSubsystem<UA9FilmSubsystem>();
	const UA9CinematicDirector* Cine = W->GetSubsystem<UA9CinematicDirector>();
	const UA9LandingGuideSubsystem* Radio = W->GetSubsystem<UA9LandingGuideSubsystem>();
	const UA9ShipTalkSubsystem* Ship = W->GetSubsystem<UA9ShipTalkSubsystem>();
	const UA9TalkSubsystem* Talk = W->GetSubsystem<UA9TalkSubsystem>();
	if ((Menu && Menu->IsMenuOpen()) || (Film && Film->IsPlaying()) || (Cine && Cine->IsBusy()) || (Radio && Radio->IsRadioTalking()) || (Ship && Ship->IsTalking()) || (Talk && Talk->IsSpeaking())) { return false; }
	const UA9StaffTalk* Staff = W->GetSubsystem<UA9StaffTalk>();
	if (!bTense && Staff && Staff->IsTalking()) { return false; }      // başkaları konuşurken dinler
	return bTense || Rest <= 0.f;
}

void UA9TomVoice::Begin()
{
	// Önce gergin anın sözü, sonra en yeni an.
	FName Best;
	double When = -1.0;
	bool bBest = false;
	for (auto It = Asked.CreateIterator(); It; ++It)
	{
		if (Clock - It->Value > TomPatience) { It.RemoveCurrent(); continue; }
		const uint8 Told = A9LunarMemory::Get().Tom.FindRef(It->Key);
		const A9Tom::FBlock& B = A9Tom::Script()[It->Key][Told];
		if (!Quiet(B.bTense)) { continue; }
		if ((B.bTense && !bBest) || (B.bTense == bBest && It->Value > When)) { Best = It->Key; When = It->Value; bBest = B.bTense; }
	}
	if (Best.IsNone()) { return; }
	uint8& Told = A9LunarMemory::Get().Tom.FindOrAdd(Best);
	Now = &A9Tom::Script()[Best][Told++];
	A9LunarMemory::Save();
	Asked.Remove(Best);
	Row = 0;
	UE_LOG(LogA9Tom, Display, TEXT("[A9] TOM %s (%d)"), *Best.ToString(), Told);
	Next();
}

void UA9TomVoice::Next()
{
	if (!Now || Row >= Now->Lines.Num()) { Now = nullptr; Rest = TomGap; return; }
	Job = MakeShared<FJob, ESPMode::ThreadSafe>();
	const FString Line = Now->Lines[Row].Voice;
	Async(EAsyncExecution::ThreadPool, [J = Job, Line]() { A9CrewVoice::Load(Line, A9CrewVoice::Tom, J->Speech); J->bDone = true; });
}

void UA9TomVoice::Tick(float DeltaTime)
{
	Clock += DeltaTime;
	if (Job.IsValid())
	{
		if (!Job->bDone || !Now) { return; }
		const A9Tom::FLine& L = Now->Lines[Row];
		// Ses yoksa söz yalnız altyazıdır; söylenmiş gibi yapılmaz.
		Left = Job->Speech.bOk ? static_cast<float>(Job->Speech.Seconds) : 1.2f + L.Voice.Len() * 0.055f;
		if (Job->Speech.bOk)
		{
			const TArray<int16>& P = Job->Speech.Pcm;
			USoundWaveProcedural* W = NewObject<USoundWaveProcedural>(this);
			W->SetSampleRate(A9Voice::SpeechRate);
			W->NumChannels = 1;
			W->Duration = Left;
			W->SoundGroup = SOUNDGROUP_Voice;
			W->bLooping = false;
			W->QueueAudio(reinterpret_cast<const uint8*>(P.GetData()), P.Num() * 2);
			Voice = UGameplayStatics::SpawnSound2D(this, W, FMath::Max(0.001f, UA9RadioSubsystem::Comm(this)) * (L.bRadio ? 0.75f : 0.9f), 1.f, 0.f, nullptr, false, false);
		}
		const FString Who = L.bRadio ? TEXT("Pete") : L.Who == TEXT('H') ? TEXT("Holm") : L.Who == TEXT('R') ? TEXT("Ruth") : TEXT("Thomas");
		UA9SubtitleSubsystem::Say(this, TEXT("Tom"), L.bRadio ? A9Subs::EVoice::Radio : A9Subs::EVoice::Person, Who, L.Text[FMath::Clamp(A9Language::Subtitles(), 0, 2)], Left, Who);
		Job.Reset();
		return;
	}
	if (Left > 0.f)
	{
		Left -= DeltaTime;
		if (Left <= 0.f) { if (Voice) { Voice->Stop(); Voice = nullptr; } ++Row; Next(); }
		return;
	}
	Rest = FMath::Max(0.f, Rest - DeltaTime);
	if (Asked.Num()) { Begin(); }
}

FString UA9TomVoice::Debug() const
{
	int32 Told = 0;
	for (const TPair<FName, uint8>& X : A9LunarMemory::Get().Tom) { Told += X.Value; }
	return FString::Printf(TEXT("TOM konuşuyor %d, bekleyen %d, söylenen %d, ara %.0f sn, sesli cümle %d"), IsSpeaking() ? 1 : 0, Asked.Num(), Told, Rest, A9CrewVoice::Count(A9CrewVoice::Tom));
}

bool A9Tom::SelfTest(FString& Out)
{
	int32 Blocks = 0, Lines = 0, Mute = 0, Untold = 0;
	for (const TPair<FName, TArray<FBlock>>& K : Script())
	{
		for (const FBlock& B : K.Value)
		{
			++Blocks;
			for (const FLine& L : B.Lines)
			{
				++Lines;
				FA9Speech S;
				if (!A9CrewVoice::Load(L.Voice, A9CrewVoice::Tom, S) || S.Seconds < 0.3) { ++Mute; }
				for (const FString& T : L.Text) { if (T.IsEmpty() || T.Contains(TEXT("["))) { ++Untold; } }
			}
		}
	}
	Out = FString::Printf(TEXT("%d an, %d söz, sessiz %d, çevirisi eksik %d"), Blocks, Lines, Mute, Untold);
	return Blocks >= 40 && Lines >= 50 && Mute == 0 && Untold == 0;
}
