// A9FlightLog.cpp

#include "Mission/A9FlightLog.h"

#include "Living/A9LunarMemory.h"
#include "Research/A9Tech.h"
#include "Save/A9SaveStore.h"
#include "Living/A9LunarMemory.h"
#include "Save/A9SaveStore.h"

namespace
{
	/** Etkin kariyerin günlüğü; aynı nesne bellekte tutulur (A9SaveStore). */
	UA9FlightLogSave* CareerLog() { return Cast<UA9FlightLogSave>(A9Save::Get(EA9SaveCat::Career)); }
}

void A9FlightLog::Add(const FA9FlightLogEntry& Entry)
{
	UA9FlightLogSave* Save = CareerLog();
	if (!Save) { return; }
	Save->Entries.Add(Entry);
	if (Save->Entries.Num() > 50) { Save->Entries.RemoveAt(0, Save->Entries.Num() - 50); }
	A9Save::Touch(EA9SaveCat::Career);
	// Uçulan her görev Ay üssüne üç gün kazandırır (en çok on gün birikir); üs bunu oyuncu dönünce işler.
	if (FA9BaseRecord& Base = A9LunarMemory::Get().Base; Base.bFounded) { Base.AwayHours = FMath::Min(Base.AwayHours + 72.f, 240.f); A9LunarMemory::Save(); }
	UE_LOG(LogTemp, Display, TEXT("[A9] Uçuş günlüğü: %d kayıt"), Save->Entries.Num());
}

TArray<FA9FlightLogEntry> A9FlightLog::Load()
{
	const UA9FlightLogSave* Save = CareerLog();
	return Save ? Save->Entries : TArray<FA9FlightLogEntry>();
}

void A9FlightLog::SetBest(const FString& MissionId, int32 Grade)
{
	// Araştırma ekipleri her başarılı uçuştan bilgi alır ve bir ay çalışır. Üssü kurulmuş eski kayıtta hiçbir şey kapanmaz.
	if (FA9BaseRecord& Base = A9LunarMemory::Get().Base; Grade > 0 && !A9Save::IsTest())
	{
		if (!Base.bFounded && !A9Tech::IsOn(Base)) { A9Tech::Begin(Base); }
		TArray<FString> News;
		A9Tech::OnMission(Base, MissionId, Grade, News);
		A9LunarMemory::Save();
	}
	UA9FlightLogSave* Save = Grade > 0 ? CareerLog() : nullptr;
	if (!Save || Save->Best.FindRef(MissionId) >= Grade) { return; }
	Save->Best.Add(MissionId, static_cast<uint8>(Grade));
	A9Save::Touch(EA9SaveCat::Career);
}

int32 A9FlightLog::GetBest(const FString& MissionId)
{
	const UA9FlightLogSave* Save = CareerLog();
	return Save ? Save->Best.FindRef(MissionId) : 0;
}

bool A9FlightLog::AddQualification(const FString& Id)
{
	UA9FlightLogSave* Save = CareerLog();
	if (!Save || Save->Qualifications.Contains(Id)) { return false; }
	Save->Qualifications.Add(Id);
	A9Save::Touch(EA9SaveCat::Career);
	return true;
}

TArray<FString> A9FlightLog::GetQualifications()
{
	const UA9FlightLogSave* Save = CareerLog();
	return Save ? Save->Qualifications : TArray<FString>();
}

void A9FlightLog::AddStat(const FString& Name, float Amount)
{
	UA9FlightLogSave* Save = CareerLog();
	if (!Save || Amount == 0.f) { return; }
	Save->Stats.FindOrAdd(Name) += Amount;
	A9Save::Touch(EA9SaveCat::Career);
}

void A9FlightLog::SetRecord(const FString& Name, float Value, bool bLower)
{
	UA9FlightLogSave* Save = CareerLog();
	if (!Save) { return; }
	const float* Old = Save->Stats.Find(Name);
	if (Old && (bLower ? *Old <= Value : *Old >= Value)) { return; }
	Save->Stats.Add(Name, Value);
	A9Save::Touch(EA9SaveCat::Career);
}

float A9FlightLog::GetStat(const FString& Name)
{
	const UA9FlightLogSave* Save = CareerLog();
	const float* V = Save ? Save->Stats.Find(Name) : nullptr;
	return V ? *V : -1.f;
}

TArray<uint8> A9FlightLog::GetPaint() { const UA9FlightLogSave* Save = CareerLog(); return Save ? Save->MayPaint : TArray<uint8>(); }

void A9FlightLog::SetPaint(const TArray<uint8>& Data)
{
	UA9FlightLogSave* Save = CareerLog();
	if (!Save) { return; }
	Save->MayPaint = Data;
	A9Save::Touch(EA9SaveCat::Career);
}
