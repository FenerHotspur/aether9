// A9RadioCatalog.cpp

#include "Radio/A9RadioCatalog.h"

#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

namespace
{
	/** Katalog TCHAR* tutar: oyuncunun metinleri oyun boyunca burada yaşar. */
	const TCHAR* Keep(const FString& S) { static TArray<TUniquePtr<FString>> All; All.Add(MakeUnique<FString>(S)); return **All.Last(); }
	const TCHAR* const Template = TEXT("# AETHER9 RADIO\r\n#\r\n# Your own stations. One line each:   Name | address | about\r\n# The address must be a direct stream (mp3, aac or m3u8), not a web page.\r\n# Lines that begin with # are not read. Start the game again after a change.\r\n#\r\n# Your own music: put mp3, m4a, wma, flac or wav files in the folder Muzik next to this file.\r\n#\r\n# Kendi istasyonlarin. Her satira bir tane:   Ad | adres | aciklama\r\n# Kendi muziklerin: dosyalari yandaki Muzik klasorune koy. Degisiklikten sonra oyunu yeniden ac.\r\n");
}

FString A9Radio::Folder()
{
	static FString F;
	if (F.IsEmpty())
	{
		F = FPaths::Combine(FPlatformProcess::UserDir(), TEXT("Aether9"), TEXT("Radyo"));
		// Deneme çalıştırması oyuncunun klasörüne dokunmaz.
		if (FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { F = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Radyo_Test"))); return F; }
		IFileManager& M = IFileManager::Get();
		M.MakeDirectory(*FPaths::Combine(F, TEXT("Muzik")), true);
		const FString List = FPaths::Combine(F, TEXT("istasyonlar.txt")), Given = FPaths::Combine(FPaths::RootDir(), TEXT("Radyo"), TEXT("istasyonlar.txt"));
		// Oyunun yanında bir liste varsa o, yoksa açıklamalı boş liste. Oyuncunun dosyasının üstüne yazılmaz.
		if (!M.FileExists(*List) && !(M.FileExists(*Given) && M.Copy(*List, *Given) == COPY_OK)) { FFileHelper::SaveStringToFile(Template, *List, FFileHelper::EEncodingOptions::ForceUTF8); }
	}
	return F;
}

bool A9Radio::ReadLine(const FString& Line, FString& Name, FString& Address, FString& About)
{
	const FString T = Line.TrimStartAndEnd();
	if (T.IsEmpty() || T[0] == TEXT('#')) { return false; }
	TArray<FString> P;
	T.ParseIntoArray(P, TEXT("|"), false);
	if (P.Num() < 2) { return false; }
	Name = P[0].TrimStartAndEnd().Left(40); Address = P[1].TrimStartAndEnd(); About = P.Num() > 2 ? P[2].TrimStartAndEnd().Left(80) : FString();
	return !Name.IsEmpty() && (Address.StartsWith(TEXT("http://")) || Address.StartsWith(TEXT("https://"))) && !Address.Contains(TEXT(" "));
}

bool A9Radio::HasLive() { return Stations().ContainsByPredicate([](const FA9RadioStation& S) { return S.Kind == EA9RadioKind::Live; }); }

const TArray<FA9RadioStation>& A9Radio::Stations()
{
	using K = EA9RadioKind;
	const TCHAR* Own = TEXT("Written for Aether9");
	static const TArray<FA9RadioStation> L = [Own]()
	{
	TArray<FA9RadioStation> Q = {
		{ TEXT("Score"), TEXT("AETHER9 SOUNDTRACK"), TEXT("On board"), TEXT("TAPE A"), K::Local, TEXT("Eight pieces written for this program"), TEXT(""), {
			{ TEXT("Night Shift"), Own, TEXT("MUZ_Earth_Operations"), TEXT("EARTH OPERATIONS") },
			{ TEXT("The Long Road Up"), Own, TEXT("MUZ_Launch"), TEXT("LAUNCH") },
			{ TEXT("Three Days Out"), Own, TEXT("MUZ_Lunar_Transit"), TEXT("LUNAR TRANSIT") },
			{ TEXT("Low Gate"), Own, TEXT("MUZ_Moon_Landing"), TEXT("MOON LANDING") },
			{ TEXT("Habitat"), Own, TEXT("MUZ_Moonbase"), TEXT("MOONBASE") },
			{ TEXT("Behind the Moon"), Own, TEXT("MUZ_Deep_Space"), TEXT("DEEP SPACE") },
			{ TEXT("Home Is Waiting"), Own, TEXT("MUZ_Earth_Return"), TEXT("EARTH RETURN") },
			{ TEXT("The Red Distance"), Own, TEXT("MUZ_Mars_Initiative"), TEXT("MARS INITIATIVE") } } },
		{ TEXT("Concert"), TEXT("CONCERT HALL"), TEXT("On board"), TEXT("TAPE B"), K::Concert, TEXT("Bach and Debussy, played for this game"), TEXT(""), {
			{ TEXT("Air, from Suite No. 3"), TEXT("Johann Sebastian Bach"), TEXT("KLS_Bach_Air"), TEXT("") },
			{ TEXT("Clair de lune"), TEXT("Claude Debussy"), TEXT("KLS_Debussy_Clair"), TEXT("") },
			{ TEXT("Prelude in C major"), TEXT("Johann Sebastian Bach"), TEXT("KLS_Bach_Prelude"), TEXT("") },
			{ TEXT("Arabesque No. 1"), TEXT("Claude Debussy"), TEXT("KLS_Debussy_Arabesque"), TEXT("") } } },
		{ TEXT("Earth69"), TEXT("AETHER EARTH SERVICE"), TEXT("Earth, 1969"), TEXT("S-BAND"), K::Period, TEXT("Fictional broadcast. Needs a radio path to Earth"), TEXT(""), {
			{ TEXT("Evening program for crews"), TEXT("Fictional, made for Aether9"), TEXT("PRG_Earth_Service_1969"), TEXT("") } } },
		{ TEXT("DRP2"), TEXT("DR P2"), TEXT("Denmark"), TEXT("88.0"), K::World, TEXT("Danish public radio. Classical music"), TEXT("https://www.dr.dk/lyd/p2"), {} },
		{ TEXT("WQXR"), TEXT("WQXR"), TEXT("United States"), TEXT("105.9"), K::World, TEXT("New York. Classical music"), TEXT("https://www.wqxr.org"), {} },
		{ TEXT("Orpheus"), TEXT("RADIO ORPHEUS"), TEXT("Russia"), TEXT("99.2"), K::World, TEXT("Moscow. Classical music since 1960"), TEXT("https://orpheusradio.ru"), {} },
		{ TEXT("Shanghai"), TEXT("CLASSICAL FM 94.7"), TEXT("China"), TEXT("94.7"), K::World, TEXT("Shanghai. Classical music"), TEXT(""), {} },
		{ TEXT("FMR"), TEXT("FINE MUSIC RADIO"), TEXT("South Africa"), TEXT("101.3"), K::World, TEXT("Cape Town. Classical music and jazz"), TEXT("https://www.fmr.co.za"), {} },
		{ TEXT("NHKFM"), TEXT("NHK FM"), TEXT("Japan"), TEXT("82.5"), K::World, TEXT("Japanese public radio. Its live stream is for listeners in Japan"), TEXT("https://www.nhk.or.jp/radio/"), {} },
		{ TEXT("BBC3"), TEXT("BBC RADIO 3"), TEXT("United Kingdom"), TEXT("90-93"), K::World, TEXT("British public radio. Classical music"), TEXT("https://www.bbc.co.uk/radio3"), {} },
		{ TEXT("FMusique"), TEXT("FRANCE MUSIQUE"), TEXT("France"), TEXT("91.7"), K::World, TEXT("French public radio. Classical music and jazz"), TEXT("https://www.radiofrance.fr/francemusique"), {} },
		{ TEXT("BRKlassik"), TEXT("BR-KLASSIK"), TEXT("Germany"), TEXT("102.3"), K::World, TEXT("Bavarian public radio. Classical music"), TEXT("https://www.br-klassik.de"), {} },
		{ TEXT("ABC"), TEXT("ABC CLASSIC"), TEXT("Australia"), TEXT("92.9"), K::World, TEXT("Australian public radio. Classical music"), TEXT("https://www.abc.net.au/listen/classic"), {} } };
	int32 At = 3;      // yerel üç programdan hemen sonra
	TArray<FString> Lines, Found;
	FFileHelper::LoadFileToStringArray(Lines, *FPaths::Combine(Folder(), TEXT("istasyonlar.txt")));
	for (const FString& Line : Lines)
	{
		FString Name, Address, About;
		if (At >= 43 || !ReadLine(Line, Name, Address, About)) { continue; }
		FA9RadioStation S{ Keep(TEXT("U_") + Name), Keep(Name), TEXT("Live"), TEXT("WEB"), K::Live, Keep(About), TEXT(""), {} };
		S.Stream = Address;
		Q.Insert(S, At++);
	}
	const FString Music = FPaths::Combine(Folder(), TEXT("Muzik"));
	for (const TCHAR* Ext : { TEXT("mp3"), TEXT("m4a"), TEXT("wma"), TEXT("flac"), TEXT("wav") }) { TArray<FString> One; IFileManager::Get().FindFiles(One, *FPaths::Combine(Music, FString(TEXT("*.")) + Ext), true, false); Found.Append(One); }
	Found.Sort();
	if (Found.Num())
	{
		FA9RadioStation S{ TEXT("MyMusic"), TEXT("MY MUSIC"), TEXT("On board"), TEXT("TAPE C"), K::Files, TEXT("Your own music folder"), TEXT(""), {} };
		for (const FString& F : Found) { S.Tracks.Add({ Keep(FPaths::GetBaseFilename(F)), TEXT(""), Keep(FPaths::ConvertRelativePathToFull(FPaths::Combine(Music, F))), TEXT("") }); }
		Q.Insert(S, 3);
	}
	return Q;
	}();
	return L;
}

int32 A9Radio::Find(const FString& Id) { return Stations().IndexOfByPredicate([&Id](const FA9RadioStation& S) { return Id.Equals(S.Id, ESearchCase::IgnoreCase); }); }
