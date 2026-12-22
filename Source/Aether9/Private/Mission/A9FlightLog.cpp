// A9FlightLog.cpp

#include "Mission/A9FlightLog.h"

#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace
{
	const TCHAR* FlightLogSlot = TEXT("Aether9_FlightLog");
	const TCHAR* FlightLogTestSlot = TEXT("Aether9_FlightLog_Test");

	/** Test uçuşları (test pilotu ya da -A9TestKayit) oyuncunun kaydına karışmaz. */
	const TCHAR* ActiveSlot()
	{
		const IConsoleVariable* Pilot = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.TestPilot"));
		return (Pilot && Pilot->GetInt() != 0) || FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit")) ? FlightLogTestSlot : FlightLogSlot;
	}

	UA9FlightLogSave* LoadSlot(const TCHAR* Slot)
	{
		UA9FlightLogSave* Save = UGameplayStatics::DoesSaveGameExist(Slot, 0)
			? Cast<UA9FlightLogSave>(UGameplayStatics::LoadGameFromSlot(Slot, 0)) : nullptr;
		return Save ? Save : Cast<UA9FlightLogSave>(UGameplayStatics::CreateSaveGameObject(UA9FlightLogSave::StaticClass()));
	}
}

void A9FlightLog::Add(const FA9FlightLogEntry& Entry)
{
	const TCHAR* Slot = ActiveSlot();
	UA9FlightLogSave* Save = LoadSlot(Slot);
	if (!Save) { return; }
	Save->Entries.Add(Entry);
	if (Save->Entries.Num() > 50) { Save->Entries.RemoveAt(0, Save->Entries.Num() - 50); }
	const bool bOk = UGameplayStatics::SaveGameToSlot(Save, Slot, 0);
	UE_LOG(LogTemp, Display, TEXT("[A9] Uçuş günlüğü: %s, %d kayıt (%s)"), Slot, Save->Entries.Num(), bOk ? TEXT("yazıldı") : TEXT("YAZILAMADI"));
}

TArray<FA9FlightLogEntry> A9FlightLog::Load()
{
	const UA9FlightLogSave* Save = LoadSlot(ActiveSlot());
	return Save ? Save->Entries : TArray<FA9FlightLogEntry>();
}

void A9FlightLog::SetBest(const FString& MissionId, int32 Grade)
{
	UA9FlightLogSave* Save = Grade > 0 ? LoadSlot(ActiveSlot()) : nullptr;
	if (!Save || Save->Best.FindRef(MissionId) >= Grade) { return; }
	Save->Best.Add(MissionId, static_cast<uint8>(Grade));
	UGameplayStatics::SaveGameToSlot(Save, ActiveSlot(), 0);
}

int32 A9FlightLog::GetBest(const FString& MissionId)
{
	const UA9FlightLogSave* Save = LoadSlot(ActiveSlot());
	return Save ? Save->Best.FindRef(MissionId) : 0;
}

bool A9FlightLog::AddQualification(const FString& Id)
{
	UA9FlightLogSave* Save = LoadSlot(ActiveSlot());
	if (!Save || Save->Qualifications.Contains(Id)) { return false; }
	Save->Qualifications.Add(Id);
	return UGameplayStatics::SaveGameToSlot(Save, ActiveSlot(), 0);
}

TArray<FString> A9FlightLog::GetQualifications()
{
	const UA9FlightLogSave* Save = LoadSlot(ActiveSlot());
	return Save ? Save->Qualifications : TArray<FString>();
}

void A9FlightLog::AddStat(const FString& Name, float Amount)
{
	UA9FlightLogSave* Save = LoadSlot(ActiveSlot());
	if (!Save || Amount == 0.f) { return; }
	Save->Stats.FindOrAdd(Name) += Amount;
	UGameplayStatics::SaveGameToSlot(Save, ActiveSlot(), 0);
}

void A9FlightLog::SetRecord(const FString& Name, float Value, bool bLower)
{
	UA9FlightLogSave* Save = LoadSlot(ActiveSlot());
	if (!Save) { return; }
	const float* Old = Save->Stats.Find(Name);
	if (Old && (bLower ? *Old <= Value : *Old >= Value)) { return; }
	Save->Stats.Add(Name, Value);
	UGameplayStatics::SaveGameToSlot(Save, ActiveSlot(), 0);
}

float A9FlightLog::GetStat(const FString& Name)
{
	const UA9FlightLogSave* Save = LoadSlot(ActiveSlot());
	const float* V = Save ? Save->Stats.Find(Name) : nullptr;
	return V ? *V : -1.f;
}
