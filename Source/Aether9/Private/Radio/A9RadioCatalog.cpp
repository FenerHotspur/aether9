// A9RadioCatalog.cpp

#include "Radio/A9RadioCatalog.h"

const TArray<FA9RadioStation>& A9Radio::Stations()
{
	using K = EA9RadioKind;
	const TCHAR* Own = TEXT("Written for Aether9");
	static const TArray<FA9RadioStation> L = {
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
	return L;
}

int32 A9Radio::Find(const FString& Id) { return Stations().IndexOfByPredicate([&Id](const FA9RadioStation& S) { return Id.Equals(S.Id, ESearchCase::IgnoreCase); }); }
