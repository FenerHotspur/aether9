// A9HistoricalArchive.h
// Historical Missions arşivinin verisi. Kaynak: Content/Data/HistoricalMissions.json (Tools/a9_arsiv_uret.py).
// Tarih bilgisi burada, simülasyon ise UA9MissionProgram'dadır; ikisi yalnızca "simulation" alanıyla bağlanır.
// Bir görevi açmak için: status = AVAILABLE ve simulation = var olan bir görev kimliği. Toplu açma yoktur.

#pragma once

#include "CoreMinimal.h"

enum class EA9ArchiveStatus : uint8 { ComingSoon, Available };

struct FA9HistoricalMission
{
	FString Id, Name, Date, DateLabel, Program, ProgramTitle, Country, Agency, Vehicle, Craft, Crew, Headline, Objective, Significance, Outcome, Result, Art, Photo, PhotoCaption, Simulation;
	int32 Year = 0;
	EA9ArchiveStatus Status = EA9ArchiveStatus::ComingSoon;

	/** Yalnızca durumu AVAILABLE olan ve gerçekten oynanabilir bir göreve bağlı kayıt başlatılabilir. */
	bool CanLaunch() const;
	bool IsNasaModel() const { return Art.StartsWith(TEXT("n_")); }
};

struct FA9ArchiveFilter
{
	FString Search, Program, Country, Agency;
	int32 Year = 0;
	bool IsEmpty() const { return Search.IsEmpty() && Program.IsEmpty() && Country.IsEmpty() && Agency.IsEmpty() && Year == 0; }
};

class AETHER9_API FA9HistoricalArchive
{
public:
	static const FA9HistoricalArchive& Get();

	TArray<FA9HistoricalMission> Missions;          // tarih sırasında
	TArray<TPair<FString, FString>> Programs;       // kimlik, başlık
	TArray<FString> Countries, Agencies;
	TArray<int32> Years;

	/** Eşleşen kayıtların sıraları, tarih sırasında. Aramada her kelime ayrı ayrı aranır. */
	TArray<int32> Query(const FA9ArchiveFilter& Filter) const;
	int32 Find(const FString& Id) const;
	static FString ImagePath(const FString& Name);

private:
	void Load();
};
