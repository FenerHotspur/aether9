// A9Books.cpp

#include "Library/A9Books.h"

#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace
{
	/** Sıra Tools/a9_kitap_doku.py ile aynı: raftaki sırt ve metin dosyası. */
	const FA9Book Shelf[A9Books::Count] = {
		{ TEXT("The Odyssey"), TEXT("Homer"), TEXT("English by Samuel Butler, 1900") },
		{ TEXT("The Republic"), TEXT("Plato"), TEXT("English by Benjamin Jowett, 1894") },
		{ TEXT("Meditations"), TEXT("Marcus Aurelius"), TEXT("English by George Long, 1862") },
		{ TEXT("The Divine Comedy"), TEXT("Dante Alighieri"), TEXT("English by H. W. Longfellow, 1867") },
		{ TEXT("Gulliver's Travels"), TEXT("Jonathan Swift"), TEXT("1726") },
		{ TEXT("Pride and Prejudice"), TEXT("Jane Austen"), TEXT("1813") },
		{ TEXT("Robinson Crusoe"), TEXT("Daniel Defoe"), TEXT("1719") },
		{ TEXT("Don Quixote"), TEXT("Miguel de Cervantes"), TEXT("English by John Ormsby, 1885") },
		{ TEXT("Frankenstein"), TEXT("Mary Shelley"), TEXT("1818") },
		{ TEXT("Alice's Adventures in Wonderland"), TEXT("Lewis Carroll"), TEXT("1865") },
		{ TEXT("Les Miserables"), TEXT("Victor Hugo"), TEXT("English by Isabel F. Hapgood, 1887") },
		{ TEXT("Moby-Dick"), TEXT("Herman Melville"), TEXT("1851") },
		{ TEXT("War and Peace"), TEXT("Leo Tolstoy"), TEXT("English by Louise and Aylmer Maude, 1923") },
		{ TEXT("Crime and Punishment"), TEXT("Fyodor Dostoevsky"), TEXT("English by Constance Garnett, 1914") },
		{ TEXT("Twenty Thousand Leagues Under the Seas"), TEXT("Jules Verne"), TEXT("English by Lewis Mercier, 1872, slightly shortened") },
		{ TEXT("Dracula"), TEXT("Bram Stoker"), TEXT("1897") },
		{ TEXT("The Adventures of Sherlock Holmes"), TEXT("Arthur Conan Doyle"), TEXT("1892") },
		{ TEXT("The Time Machine"), TEXT("H. G. Wells"), TEXT("1895") },
		{ TEXT("The War of the Worlds"), TEXT("H. G. Wells"), TEXT("1898") } };
	FString BookFile(int32 I) { return FPaths::ProjectContentDir() / FString::Printf(TEXT("Data/Books/%02d.txt"), I); }
}

const FA9Book& A9Books::Book(int32 I) { return Shelf[FMath::Clamp(I, 0, Count - 1)]; }

int32 A9Books::Length(int32 I) { return static_cast<int32>(FMath::Max<int64>(0, IFileManager::Get().FileSize(*BookFile(I)))); }

bool A9Books::Exists(int32 I) { return Length(I) > 1000; }

const FString& A9Books::Text(int32 I)
{
	static FString Now;
	static int32 At = -1;
	if (I != At)
	{
		At = I;
		Now.Reset();
		if (FFileHelper::LoadFileToString(Now, *BookFile(I))) { Now.ReplaceInline(TEXT("\r"), TEXT("")); }
	}
	return Now;
}

int32 A9Books::Lay(const FString& T, int32 From, double Width, int32 Rows, TFunctionRef<double(const FString&)> Wide, TArray<FString>& Out)
{
	Out.Reset();
	int32 P = FMath::Clamp(From, 0, T.Len());
	while (P < T.Len() && FChar::IsWhitespace(T[P])) { ++P; }
	FString Line;
	int32 LineFrom = P;
	while (P < T.Len() && Out.Num() < Rows)
	{
		if (T[P] == TEXT('\n'))
		{
			if (!Line.IsEmpty()) { Out.Add(Line); Line.Reset(); if (Out.Num() >= Rows) { return P; } }
			else if (Out.Num()) { Out.Add(FString()); }
			LineFrom = ++P;
			continue;
		}
		if (T[P] == TEXT(' ')) { ++P; continue; }
		int32 E = P;
		while (E < T.Len() && T[E] != TEXT(' ') && T[E] != TEXT('\n')) { ++E; }
		const FString W = T.Mid(P, E - P), Try = Line.IsEmpty() ? W : Line + TEXT(" ") + W;
		if (!Line.IsEmpty() && Wide(Try) > Width) { Out.Add(Line); Line.Reset(); LineFrom = P; continue; }
		Line = Try;
		P = E;
	}
	if (!Line.IsEmpty() && Out.Num() < Rows) { Out.Add(Line); return P; }
	return Line.IsEmpty() ? P : LineFrom;
}

bool A9Books::SelfTest(FString& Out)
{
	// Hiçbir sözcük kaybolmaz ya da iki kez basılmaz: sayfalar arka arkaya eklenince metin geri gelir.
	const FString T = TEXT("One two three four five six.\n\nSeven eight nine\nten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen.\n\nNineteen");
	auto Wide = [](const FString& S) { return static_cast<double>(S.Len()); };
	FString Back;
	int32 At = 0, Pages = 0;
	bool bOk = true;
	while (At < T.Len() && Pages < 60)
	{
		TArray<FString> L;
		const int32 Next = Lay(T, At, 14.0, 3, Wide, L);
		bOk &= Next > At && L.Num() <= 3;
		for (const FString& S : L) { bOk &= S.Len() <= 14; if (!S.IsEmpty()) { Back += (Back.IsEmpty() ? TEXT("") : TEXT(" ")) + S; } }
		At = Next;
		++Pages;
	}
	const FString Flat = T.Replace(TEXT("\n\n"), TEXT(" ")).Replace(TEXT("\n"), TEXT(" "));
	bOk &= Back == Flat && Pages < 60;
	int32 Have = 0;
	bool bClean = true;
	for (int32 I = 0; I < Count; ++I) { if (Exists(I)) { ++Have; const FString& X = Text(I); bClean &= !X.Contains(TEXT("gutenberg")) && X.Len() > 1000; } }
	Out = FString::Printf(TEXT("%d sayfa, metin %s; %d/%d kitabın metni var"), Pages, Back == Flat ? TEXT("tam") : TEXT("eksik"), Have, Count);
	return bOk && bClean;
}
