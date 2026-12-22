// A9HistoricalArchive.cpp

#include "Archive/A9HistoricalArchive.h"

#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Mission/A9MissionProgram.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Archive, Log, All);

bool FA9HistoricalMission::CanLaunch() const
{
	return Status == EA9ArchiveStatus::Available && !Simulation.IsEmpty() && UA9MissionProgram::Find(*Simulation) >= 0;
}

const FA9HistoricalArchive& FA9HistoricalArchive::Get()
{
	static FA9HistoricalArchive Archive;
	if (Archive.Missions.Num() == 0) { Archive.Load(); }
	return Archive;
}

FString FA9HistoricalArchive::ImagePath(const FString& Name)
{
	return FPaths::ProjectContentDir() / TEXT("Data/Archive") / (Name + TEXT(".img"));
}

void FA9HistoricalArchive::Load()
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const FString Path = FPaths::ProjectContentDir() / TEXT("Data/HistoricalMissions.json");
	if (!FFileHelper::LoadFileToString(Text, *Path) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
	{
		UE_LOG(LogA9Archive, Warning, TEXT("[A9] Arsiv verisi okunamadi: %s"), *Path);
		return;
	}
	TMap<FString, FString> Titles;
	for (const TSharedPtr<FJsonValue>& V : Root->GetArrayField(TEXT("programs")))
	{
		const TSharedPtr<FJsonObject> P = V->AsObject();
		Programs.Emplace(P->GetStringField(TEXT("id")), P->GetStringField(TEXT("name")));
		Titles.Add(Programs.Last().Key, Programs.Last().Value);
	}
	for (const TSharedPtr<FJsonValue>& V : Root->GetArrayField(TEXT("missions")))
	{
		const TSharedPtr<FJsonObject> O = V->AsObject();
		auto S = [&O](const TCHAR* Field) { FString Out; O->TryGetStringField(Field, Out); return Out; };
		FA9HistoricalMission& M = Missions.AddDefaulted_GetRef();
		M.Id = S(TEXT("id")); M.Name = S(TEXT("name")); M.Date = S(TEXT("date")); M.DateLabel = S(TEXT("date_label")); M.Program = S(TEXT("program"));
		M.Country = S(TEXT("country")); M.Agency = S(TEXT("agency")); M.Vehicle = S(TEXT("vehicle")); M.Craft = S(TEXT("craft"));
		M.Crew = S(TEXT("crew")); M.Headline = S(TEXT("headline")); M.Objective = S(TEXT("objective")); M.Significance = S(TEXT("significance"));
		M.Outcome = S(TEXT("outcome")); M.Result = S(TEXT("result")); M.Art = S(TEXT("art")); M.Photo = S(TEXT("photo"));
		M.PhotoCaption = S(TEXT("photo_caption")); M.Simulation = S(TEXT("simulation"));
		M.ProgramTitle = Titles.FindRef(M.Program);
		O->TryGetNumberField(TEXT("year"), M.Year);
		M.Status = S(TEXT("status")) == TEXT("AVAILABLE") ? EA9ArchiveStatus::Available : EA9ArchiveStatus::ComingSoon;
		// "NASA / ESA" iki ayrı süzgeç değeridir
		TArray<FString> Parts;
		M.Country.ParseIntoArray(Parts, TEXT(" / "));
		for (const FString& P : Parts) { Countries.AddUnique(P); }
		M.Agency.ParseIntoArray(Parts, TEXT(" / "));
		for (const FString& P : Parts) { Agencies.AddUnique(P); }
		Years.AddUnique(M.Year);
	}
	Countries.Sort();
	Agencies.Sort();
	Years.Sort();
	UE_LOG(LogA9Archive, Display, TEXT("[A9] Arsiv: %d gorev, %d program, %d ulke"), Missions.Num(), Programs.Num(), Countries.Num());
}

int32 FA9HistoricalArchive::Find(const FString& Id) const
{
	return Missions.IndexOfByPredicate([&Id](const FA9HistoricalMission& M) { return M.Id == Id; });
}

TArray<int32> FA9HistoricalArchive::Query(const FA9ArchiveFilter& F) const
{
	auto Has = [](const FString& List, const FString& One)
	{
		TArray<FString> Parts;
		List.ParseIntoArray(Parts, TEXT(" / "));
		return Parts.Contains(One);
	};
	TArray<FString> Words;
	F.Search.ParseIntoArrayWS(Words);
	TArray<int32> Out;
	for (int32 i = 0; i < Missions.Num(); ++i)
	{
		const FA9HistoricalMission& M = Missions[i];
		if ((F.Year != 0 && M.Year != F.Year) || (!F.Program.IsEmpty() && M.Program != F.Program)) { continue; }
		if ((!F.Country.IsEmpty() && !Has(M.Country, F.Country)) || (!F.Agency.IsEmpty() && !Has(M.Agency, F.Agency))) { continue; }
		bool bAll = true;
		if (Words.Num() > 0)
		{
			const FString Hay = FString::Join(TArray<FString>{ M.Name, M.Craft, M.Crew, M.Headline, M.ProgramTitle, M.Vehicle, FString::FromInt(M.Year) }, TEXT(" "));
			for (const FString& W : Words) { bAll &= Hay.Contains(W, ESearchCase::IgnoreCase); }
		}
		if (bAll) { Out.Add(i); }
	}
	// Adı tam eşleşen kayıt en üste: "apollo 1" aramasında Apollo 1, Apollo 10'dan önce gelir
	const int32 Exact = Out.IndexOfByPredicate([&](int32 i) { return Missions[i].Name.Equals(F.Search.TrimStartAndEnd(), ESearchCase::IgnoreCase); });
	if (Exact > 0) { const int32 Id = Out[Exact]; Out.RemoveAt(Exact); Out.Insert(Id, 0); }
	return Out;
}
