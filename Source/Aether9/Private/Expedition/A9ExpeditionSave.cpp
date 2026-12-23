// A9ExpeditionSave.cpp

#include "Expedition/A9ExpeditionSave.h"

#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Crc.h"
#include "Misc/Parse.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9ExSave, Log, All);

int32 FA9ExpeditionRecord::Science() const
{
	int32 S = SampleCount() * 12;
	if (Experiments & 1) { S += 15; }
	if (Experiments & 2) { S += 12; }
	if (Experiments & 4) { S += 3; }
	if (Experiments & 8) { S += 10; }
	return S;   // en çok 100
}

const TCHAR* FA9ExpeditionRecord::PhaseTitle(EA9ExPhase P)
{
	static const TCHAR* N[] = { TEXT("Launch Preparation"), TEXT("Countdown"), TEXT("Launch"), TEXT("Earth Orbit"), TEXT("Departure Burn"), TEXT("Outbound Journey"), TEXT("Lunar Orbit Insertion"),
		TEXT("Lunar Orbit"), TEXT("Lunar Landing"), TEXT("Lunar Surface"), TEXT("Lunar Ascent"), TEXT("Rendezvous and Docking"), TEXT("Homeward Burn"), TEXT("Journey Home"), TEXT("Earth Return"), TEXT("Complete"), TEXT("Failed"), TEXT("Meridian Station") };
	return N[FMath::Clamp(static_cast<int32>(P), 0, static_cast<int32>(UE_ARRAY_COUNT(N)) - 1)];
}

FString FA9ExpeditionRecord::TimeText() const
{
	const int64 M = static_cast<int64>(FMath::Max(MissionTime, 0.0) / 60.0);
	return M >= 1440 ? FString::Printf(TEXT("%lldd %02lldh %02lldm"), M / 1440, (M / 60) % 24, M % 60) : FString::Printf(TEXT("%lldh %02lldm"), M / 60, M % 60);
}

uint32 UA9ExpeditionSave::ComputeCheck() const
{
	FString Text;
	FA9ExpeditionRecord::StaticStruct()->ExportText(Text, &Record, nullptr, nullptr, PPF_None, nullptr);
	return FCrc::StrCrc32(*FString::Printf(TEXT("%d|%d|%s"), Version, Sequence, *Text));
}

namespace
{
	FString Slot(int32 I, bool bSelfTest = false)
	{
		const IConsoleVariable* Pilot = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.TestPilot"));
		const bool bTest = (Pilot && Pilot->GetInt() != 0) || FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"));
		return FString(bSelfTest ? TEXT("Aether9_Expedition_SelfTest_") : (bTest ? TEXT("Aether9_Expedition_Test_") : TEXT("Aether9_Expedition_"))) + (I == 0 ? TEXT("A") : TEXT("B"));
	}

	UA9ExpeditionSave* LoadOne(const FString& Name)
	{
		if (!UGameplayStatics::DoesSaveGameExist(Name, 0)) { return nullptr; }
		UA9ExpeditionSave* S = Cast<UA9ExpeditionSave>(UGameplayStatics::LoadGameFromSlot(Name, 0));
		if (!S || S->Version != 1 || S->Check != S->ComputeCheck())
		{
			UE_LOG(LogA9ExSave, Warning, TEXT("[A9] Sefer kaydı bozuk, atlandı: %s"), *Name);
			return nullptr;
		}
		return S;
	}

	bool WriteTo(const FA9ExpeditionRecord& R, bool bSelfTest)
	{
		const UA9ExpeditionSave* A = LoadOne(Slot(0, bSelfTest));
		const UA9ExpeditionSave* B = LoadOne(Slot(1, bSelfTest));
		const int32 Seq = FMath::Max(A ? A->Sequence : 0, B ? B->Sequence : 0) + 1;
		// Eskiyi (ya da bozuk olanı) ez; en yeni sağlam kayıt yerinde kalır.
		const int32 Target = !A ? 0 : (!B ? 1 : (A->Sequence < B->Sequence ? 0 : 1));
		UA9ExpeditionSave* S = Cast<UA9ExpeditionSave>(UGameplayStatics::CreateSaveGameObject(UA9ExpeditionSave::StaticClass()));
		S->Record = R;
		S->Sequence = Seq;
		S->Check = S->ComputeCheck();
		if (!UGameplayStatics::SaveGameToSlot(S, Slot(Target, bSelfTest), 0)) { return false; }
		const UA9ExpeditionSave* Back = LoadOne(Slot(Target, bSelfTest));
		return Back && Back->Sequence == Seq;
	}

	bool ReadFrom(FA9ExpeditionRecord& Out, bool bSelfTest)
	{
		const UA9ExpeditionSave* A = LoadOne(Slot(0, bSelfTest));
		const UA9ExpeditionSave* B = LoadOne(Slot(1, bSelfTest));
		const UA9ExpeditionSave* S = !A ? B : (!B ? A : (A->Sequence > B->Sequence ? A : B));
		if (!S) { return false; }
		Out = S->Record;
		return true;
	}
}

bool A9ExpeditionSave::Write(const FA9ExpeditionRecord& R)
{
	const bool bOk = WriteTo(R, false);
	UE_LOG(LogA9ExSave, Display, TEXT("[A9] Sefer kaydı: %s, %s"), FA9ExpeditionRecord::PhaseTitle(R.Phase), bOk ? TEXT("yazıldı ve geri okundu") : TEXT("YAZILAMADI"));
	return bOk;
}

bool A9ExpeditionSave::Read(FA9ExpeditionRecord& Out) { return ReadFrom(Out, false); }
bool A9ExpeditionSave::Exists() { return UGameplayStatics::DoesSaveGameExist(Slot(0), 0) || UGameplayStatics::DoesSaveGameExist(Slot(1), 0); }
void A9ExpeditionSave::Clear() { for (int32 i = 0; i < 2; ++i) { UGameplayStatics::DeleteGameInSlot(Slot(i), 0); } }

bool A9ExpeditionSave::SelfTest(FString& Out)
{
	for (int32 i = 0; i < 2; ++i) { UGameplayStatics::DeleteGameInSlot(Slot(i, true), 0); }
	FA9ExpeditionRecord R, Got;
	R.Phase = EA9ExPhase::Outbound; R.Samples = 5; R.EntryAngle = -6.4f; R.LandingLocation = FVector(1.0, 2.0, 3.0);
	bool bOk = WriteTo(R, true);
	R.Phase = EA9ExPhase::Surface; R.Samples = 31;
	bOk &= WriteTo(R, true);
	bOk &= ReadFrom(Got, true) && Got.Phase == EA9ExPhase::Surface && Got.SampleCount() == 5;
	const bool bFull = bOk;
	// En yeni yuvayı boz (B): önceki kayda düşmeli.
	if (UA9ExpeditionSave* Bad = LoadOne(Slot(1, true))) { Bad->Record.Samples = 0; UGameplayStatics::SaveGameToSlot(Bad, Slot(1, true), 0); }
	const bool bFallback = ReadFrom(Got, true) && Got.Phase == EA9ExPhase::Outbound && Got.Samples == 5;
	Out = FString::Printf(TEXT("yaz/oku %d, bozuk yuvada geri düşme %d"), bFull ? 1 : 0, bFallback ? 1 : 0);
	for (int32 i = 0; i < 2; ++i) { UGameplayStatics::DeleteGameInSlot(Slot(i, true), 0); }
	return bFull && bFallback;
}
