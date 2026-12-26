// A9Watch.cpp

#include "Core/A9Watch.h"

#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/OutputDevice.h"
#include "Misc/ScopeLock.h"
#include "Misc/Paths.h"
#include "Save/A9SaveStore.h"
#include "Save/A9SaveSubsystem.h"
#include "Tasks/Task.h"

#include <atomic>

DEFINE_LOG_CATEGORY_STATIC(LogA9Watch, Log, All);

/** Günlüğe yazılan her uyarıyı her iş parçacığından duyar; kendisi günlüğe yazmaz. */
class FA9WatchDevice : public FOutputDevice
{
public:
	struct FKind { FString First; int32 Count = 0; double At = 0.0; bool bError = false; };
	static constexpr int32 MaxKinds = 96;

	virtual bool CanBeUsedOnAnyThread() const override { return true; }
	virtual bool CanBeUsedOnMultipleThreads() const override { return true; }
	virtual void Serialize(const TCHAR* V, ELogVerbosity::Type Verbosity, const FName& Category) override
	{
		const ELogVerbosity::Type Level = static_cast<ELogVerbosity::Type>(Verbosity & ELogVerbosity::VerbosityMask);
		if (Level == ELogVerbosity::NoLogging || Level > ELogVerbosity::Warning) { return; }
		const FString Line(V);
		if (!UA9Watch::Matters(Category, Level, Line)) { return; }
		Add(Category.ToString() + TEXT(": ") + Line.Left(240).Replace(TEXT("\n"), TEXT(" ")), Level <= ELogVerbosity::Error);
	}
	void Add(const FString& Line, bool bError)
	{
		const FString Key = UA9Watch::Fold(Line);
		FScopeLock L(&Lock);
		if (FKind* K = Seen.Find(Key)) { ++K->Count; K->bError |= bError; return; }
		if (Seen.Num() >= MaxKinds) { ++Dropped; return; }
		FKind& K = Seen.Add(Key);
		if (bError && Line.Contains(TEXT("EKSIK"))) { bMissing = true; }
		K.First = Line; K.Count = 1; K.At = FPlatformTime::Seconds(); K.bError = bError;
	}
	TMap<FString, FKind> Copy(int32& OutDropped) const { FScopeLock L(&Lock); OutDropped = Dropped; return Seen; }
	int32 Num() const { FScopeLock L(&Lock); return Seen.Num(); }

	std::atomic<bool> bMissing{ false };                                                           // eksik parça: oyuncuya bir kez söylenir

private:
	mutable FCriticalSection Lock;
	TMap<FString, FKind> Seen;
	int32 Dropped = 0;
};

namespace
{
	FAutoConsoleCommandWithWorldAndArgs CmdWatch(TEXT("a9.Nobet"), TEXT("Nöbetçinin gördükleri: durum | dene (sınama hatası)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (Args.Num() && Args[0] == TEXT("dene")) { UA9Watch::Fault(World, TEXT("sinama hatasi"), true); }
			const UGameInstance* G = World ? World->GetGameInstance() : nullptr;
			if (const UA9Watch* W = G ? G->GetSubsystem<UA9Watch>() : nullptr) { UE_LOG(LogA9Watch, Display, TEXT("[A9] NOBET %s"), *W->Summary()); }
		}));
}

FString UA9Watch::Fold(const FString& Line)
{
	FString Out;
	Out.Reserve(Line.Len());
	bool bNumber = false;
	for (const TCHAR Ch : Line)
	{
		const bool bDigit = FChar::IsDigit(Ch) || (bNumber && (Ch == TEXT('.') || Ch == TEXT(',')));
		if (bDigit && !bNumber) { Out.AppendChar(TEXT('#')); }
		if (!bDigit) { Out.AppendChar(Ch); }
		bNumber = bDigit;
	}
	return Out.Left(160);
}

bool UA9Watch::Matters(FName Category, ELogVerbosity::Type Verbosity, const FString& Line)
{
	const FString C = Category.ToString();
	if (C == TEXT("LogA9Watch")) { return false; }
	if (Line.Contains(TEXT("ARIZA")) || Line.Contains(TEXT("DEVR"))) { return false; }                 // görevin kendi olayları
	if (Verbosity <= ELogVerbosity::Error) { return true; }
	if (C.StartsWith(TEXT("LogA9")) || Line.Contains(TEXT("[A9]"))) { return true; }
	if (C == TEXT("LogScript") || C == TEXT("LogStreaming") || C == TEXT("LogUObjectGlobals")) { return true; }
	return Line.Contains(TEXT("missing usage flag")) || Line.Contains(TEXT("orphaned sound")) || Line.Contains(TEXT("named 'a9."));
}

void UA9Watch::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Device = MakeShared<FA9WatchDevice, ESPMode::ThreadSafe>();
	GLog->AddOutputDevice(Device.Get());
	Started = FPlatformTime::Seconds();
	Tick = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateWeakLambda(this, [this](float Dt)
	{
		const double Age = FPlatformTime::Seconds() - Started;
		if (Age > 20.0 && FApp::HasFocus())                                                          // açılış yüklemesi ayrı ölçülür
		{
			++Frames;
			if (Dt > 0.050f) { ++Long; }
			if (Dt > 0.250f) { ++Freeze; }
			Worst = FMath::Max(Worst, static_cast<double>(Dt));
		}
		if (Age >= Next) { Next = Age + 1.0; Look(); }
		return true;
	}));
}

void UA9Watch::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(Tick);
	if (Device) { GLog->RemoveOutputDevice(Device.Get()); }
	Write(true);
	Device.Reset();
	Super::Deinitialize();
}

/** Saniyede bir: oyuncunun yeri sayı olarak sağlam mı; değilse son sağlam yere döner. */
void UA9Watch::Look()
{
	const UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr;
	if (APawn* P = PC ? PC->GetPawn() : nullptr)
	{
		const FVector At = P->GetActorLocation();
		if (!At.ContainsNaN() && !P->GetActorRotation().ContainsNaN()) { Good = At; GoodTurn = P->GetActorRotation(); GoodPawn = P; }
		else if (GoodPawn == P)
		{
			P->SetActorLocationAndRotation(Good, GoodTurn, false, nullptr, ETeleportType::TeleportPhysics);
			++Repaired;
			Fault(this, TEXT("oyuncunun konumu bozuldu, son saglam yere alindi"), false);
		}
	}
	if (Device && Device->bMissing.exchange(false)) { Fault(this, TEXT("sahnenin bir parcasi yuklenemedi"), true); }
	const int32 N = Kinds();
	if (N != Wrote && FMath::Fmod(FPlatformTime::Seconds() - Started, 5.0) < 1.1) { Wrote = N; Write(false); }
}

void UA9Watch::Fault(const UObject* Context, const FString& What, bool bTell)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	const UGameInstance* G = W ? W->GetGameInstance() : Cast<UGameInstance>(Context ? Context->GetOuter() : nullptr);
	UA9Watch* Me = G ? G->GetSubsystem<UA9Watch>() : nullptr;
	if (!Me || !Me->Device) { UE_LOG(LogA9Watch, Error, TEXT("[A9] %s"), *What); return; }
	Me->Device->Add(TEXT("Oyun: ") + What, true);
	UE_LOG(LogA9Watch, Error, TEXT("[A9] %s"), *What);
	if (bTell && !Me->Told.Contains(What))
	{
		Me->Told.Add(What);
		if (UA9SaveSubsystem* S = G->GetSubsystem<UA9SaveSubsystem>()) { S->Notice(TEXT("SOMETHING WENT WRONG HERE.  YOUR PROGRESS IS SAFE"), true); }
	}
}

int32 UA9Watch::Kinds() const { return Device ? Device->Num() : 0; }

FString UA9Watch::Summary() const
{
	return FString::Printf(TEXT("tur %d | kare %d | 50 ms ustu %d | 250 ms ustu %d | en uzun %.0f ms | onarilan %d"), Kinds(), Frames, Long, Freeze, Worst * 1000.0, Repaired);
}

void UA9Watch::Write(bool bWait)
{
	if (!Device) { return; }
	int32 Dropped = 0;
	const TMap<FString, FA9WatchDevice::FKind> Seen = Device->Copy(Dropped);
	FString Out = TEXT("OZET | ") + Summary() + TEXT("\n");
	for (const TPair<FString, FA9WatchDevice::FKind>& K : Seen)
	{
		Out += FString::Printf(TEXT("%s | %d kez | %.0f. sn | %s\n"), K.Value.bError ? TEXT("HATA") : TEXT("UYARI"), K.Value.Count, K.Value.At - Started, *K.Value.First);
	}
	if (Dropped) { Out += FString::Printf(TEXT("HATA | %d kez | 0. sn | Nobet: liste doldu, fazlasi yazilmadi\n"), Dropped); }
	const FString File = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("A9_Nobet.txt"));
	UE::Tasks::FTask Job = UE::Tasks::Launch(TEXT("A9Nobet"), [Out = MoveTemp(Out), File]() { FFileHelper::SaveStringToFile(Out, *File, FFileHelper::EEncodingOptions::ForceUTF8); }, UE::Tasks::ETaskPriority::BackgroundLow);
	if (bWait) { Job.Wait(); }
}

bool UA9Watch::SelfTest(FString& Out)
{
	const bool bFold = Fold(TEXT("A 12.5 m, 3")) == Fold(TEXT("A 907 m, 41")) && Fold(TEXT("A 1")) != Fold(TEXT("B 1"));
	const bool bEvent = !Matters(TEXT("LogTemp"), ELogVerbosity::Warning, TEXT("Aether9 ARIZA: ProgramAlarm1202"));
	const bool bOwn = Matters(TEXT("LogA9Save"), ELogVerbosity::Warning, TEXT("x")) && Matters(TEXT("LogEngine"), ELogVerbosity::Error, TEXT("x")) && !Matters(TEXT("LogEngine"), ELogVerbosity::Warning, TEXT("x"));
	FA9WatchDevice D;
	for (int32 i = 0; i < 50; ++i) { D.Serialize(*FString::Printf(TEXT("[A9] EKSIK %d"), i), ELogVerbosity::Error, TEXT("LogTemp")); }
	D.Serialize(TEXT("[A9] baska"), ELogVerbosity::Warning, TEXT("LogTemp"));
	D.Serialize(TEXT("[A9] bilgi"), ELogVerbosity::Display, TEXT("LogTemp"));
	const bool bCount = D.Num() == 2;
	Out = FString::Printf(TEXT("katlama %d olay %d kaynak %d sayim %d (%d tur)"), bFold, bEvent, bOwn, bCount, D.Num());
	return bFold && bEvent && bOwn && bCount;
}
