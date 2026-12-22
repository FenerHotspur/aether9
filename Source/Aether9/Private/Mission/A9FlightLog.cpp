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

	UA9FlightLogSave* LoadSlot(const TCHAR* Slot)
	{
		UA9FlightLogSave* Save = UGameplayStatics::DoesSaveGameExist(Slot, 0)
			? Cast<UA9FlightLogSave>(UGameplayStatics::LoadGameFromSlot(Slot, 0)) : nullptr;
		return Save ? Save : Cast<UA9FlightLogSave>(UGameplayStatics::CreateSaveGameObject(UA9FlightLogSave::StaticClass()));
	}
}

void A9FlightLog::Add(const FA9FlightLogEntry& Entry)
{
	const IConsoleVariable* Pilot = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.TestPilot"));
	const TCHAR* Slot = (Pilot && Pilot->GetInt() != 0) ? FlightLogTestSlot : FlightLogSlot;
	UA9FlightLogSave* Save = LoadSlot(Slot);
	if (!Save) { return; }
	Save->Entries.Add(Entry);
	if (Save->Entries.Num() > 50) { Save->Entries.RemoveAt(0, Save->Entries.Num() - 50); }
	const bool bOk = UGameplayStatics::SaveGameToSlot(Save, Slot, 0);
	UE_LOG(LogTemp, Display, TEXT("[A9] Uçuş günlüğü: %s, %d kayıt (%s)"), Slot, Save->Entries.Num(), bOk ? TEXT("yazıldı") : TEXT("YAZILAMADI"));
}

TArray<FA9FlightLogEntry> A9FlightLog::Load()
{
	const UA9FlightLogSave* Save = LoadSlot(FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit")) ? FlightLogTestSlot : FlightLogSlot);
	return Save ? Save->Entries : TArray<FA9FlightLogEntry>();
}
