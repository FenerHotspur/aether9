// A9Post.cpp

#include "Letters/A9Post.h"

#include "HAL/FileManager.h"
#include "Media/A9Papers.h"
#include "Media/A9MediaSet.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Post, Log, All);

namespace
{
	struct FNoraLine { FString Topic, Line; TArray<FString> Words; };
	const TArray<FNoraLine>& NoraBook()
	{
		static TArray<FNoraLine> Book;
		if (!Book.Num())
		{
			TArray<FString> Rows;
			FFileHelper::LoadFileToStringArray(Rows, *FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Data/Talk/nora.txt")));
			for (const FString& R : Rows)
			{
				TArray<FString> P;
				if (!R.StartsWith(TEXT("@")) || R.ParseIntoArray(P, TEXT("|"), false) != 3) { continue; }
				FNoraLine L; L.Topic = P[0].Mid(1); L.Line = P[2];
				P[1].ParseIntoArray(L.Words, TEXT(","));
				Book.Add(L);
			}
			if (!Book.Num()) { UE_LOG(LogA9Post, Error, TEXT("[A9] EKSIK VERI: Data/Talk/nora.txt")); }
		}
		return Book;
	}
	FString PostDir() { return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("A9Letters")); }
	FString NiceDay(int32 Add)
	{
		const TCHAR* Months[] = { TEXT("January"), TEXT("February"), TEXT("March"), TEXT("April"), TEXT("May"), TEXT("June"), TEXT("July"), TEXT("August"), TEXT("September"), TEXT("October"), TEXT("November"), TEXT("December") };
		const int32 D = A9Media::Today();                                         // YYYYAAGG, oyunun günü
		const FDateTime T = FDateTime(D / 10000, FMath::Clamp(D / 100 % 100, 1, 12), FMath::Clamp(D % 100, 1, 28)) + FTimespan::FromDays(Add);
		return FString::Printf(TEXT("%d %s %d"), T.GetDay(), Months[T.GetMonth() - 1], T.GetYear());
	}
}

FA9Reply A9Post::Answer(const FString& Text, int32 Order)
{
	FA9Reply R;
	R.Date = NiceDay(0); R.Open = TEXT("Dear Dad,"); R.Close = TEXT("Love,"); R.Sign = TEXT("Nora");
	const FString Low = TEXT(" ") + Text.ToLower().Replace(TEXT("\r"), TEXT(" ")).Replace(TEXT("\n"), TEXT(" ")) + TEXT(" ");
	int32 Letters = 0;
	for (TCHAR C : Low) { Letters += FChar::IsWhitespace(C) ? 0 : 1; }
	TArray<TPair<int32, FString>> Found;                                          // geçtiği sırayla: Nora mektubu baştan okur
	TArray<FString> News;
	FString Short, Long, None;
	for (const FNoraLine& L : NoraBook())
	{
		if (L.Topic == TEXT("news")) { News.Add(L.Line); continue; }
		if (L.Topic == TEXT("short")) { Short = L.Line; continue; }
		if (L.Topic == TEXT("long")) { Long = L.Line; continue; }
		if (L.Topic == TEXT("none")) { None = L.Line; continue; }
		int32 At = INDEX_NONE;
		for (const FString& W : L.Words)
		{
			// Sözcüğün başından eşleşir: "ear" "dear"ı bulmaz.
			for (int32 F = Low.Find(W, ESearchCase::CaseSensitive); F != INDEX_NONE; F = Low.Find(W, ESearchCase::CaseSensitive, ESearchDir::FromStart, F + 1)) { if (F == 0 || !FChar::IsAlpha(Low[F - 1])) { At = At == INDEX_NONE ? F : FMath::Min(At, F); break; } }
		}
		if (At != INDEX_NONE) { Found.Add({ At, L.Line }); }
	}
	Found.Sort([](const TPair<int32, FString>& A, const TPair<int32, FString>& B) { return A.Key < B.Key; });
	TArray<FString> Body;
	if (Letters < 45) { Body.Add(Short); } else if (Letters > 900) { Body.Add(Long); }
	for (int32 i = 0; i < FMath::Min(2, Found.Num()); ++i) { Body.Add(Found[i].Value); }
	if (!Found.Num() && Letters >= 45) { Body.Insert(None, 0); }
	if (News.Num()) { Body.Add(News[FMath::Abs(Order) % News.Num()]); }
	R.Body = FString::Join(Body, TEXT("\n"));
	return R;
}

bool A9Post::Send(const FString& Text)
{
	const FString Stem = FDateTime::Now().ToString(TEXT("%Y-%m-%d_%H%M%S"));
	const FString File = FPaths::Combine(PostDir(), Stem + TEXT(".txt"));
	if (!FFileHelper::SaveStringToFile(Text, *File, FFileHelper::EEncodingOptions::ForceUTF8)) { UE_LOG(LogA9Post, Error, TEXT("[A9] MEKTUP KAYDEDILEMEDI: %s"), *File); return false; }
	TArray<FString> Old;
	IFileManager::Get().FindFiles(Old, *FPaths::Combine(PostDir(), TEXT("*.nora")), true, false);
	const FA9Reply R = Answer(Text, Old.Num());
	const FString Out = R.Date + LINE_TERMINATOR + R.Open + LINE_TERMINATOR + R.Close + LINE_TERMINATOR + R.Sign + LINE_TERMINATOR + R.Body;
	const bool bBack = FFileHelper::SaveStringToFile(Out, *FPaths::Combine(PostDir(), Stem + TEXT(".nora")), FFileHelper::EEncodingOptions::ForceUTF8);
	UE_LOG(LogA9Post, Display, TEXT("[A9] MEKTUP postada: %d karakter, cevap %s"), Text.Len(), bBack ? TEXT("yola cikti") : TEXT("YAZILAMADI"));
	return true;
}

bool A9Post::Latest(FA9Reply& Out, double WaitMinutes)
{
	TArray<FString> Files;
	IFileManager::Get().FindFiles(Files, *FPaths::Combine(PostDir(), TEXT("*.nora")), true, false);
	Files.Sort();
	for (int32 i = Files.Num() - 1; i >= 0; --i)
	{
		const FString Path = FPaths::Combine(PostDir(), Files[i]);
		if ((FDateTime::UtcNow() - IFileManager::Get().GetTimeStamp(*Path)).GetTotalMinutes() < WaitMinutes) { continue; }
		TArray<FString> L;
		if (!FFileHelper::LoadFileToStringArray(L, *Path) || L.Num() < 5) { continue; }
		Out.Date = L[0]; Out.Open = L[1]; Out.Close = L[2]; Out.Sign = L[3]; Out.File = Path;
		L.RemoveAt(0, 4);
		Out.Body = FString::Join(L, TEXT("\n"));
		Out.bRead = IFileManager::Get().FileExists(*(Path + TEXT(".okundu")));
		return true;
	}
	return false;
}

void A9Post::MarkRead(const FA9Reply& Reply)
{
	if (!Reply.File.IsEmpty() && !Reply.bRead) { FFileHelper::SaveStringToFile(TEXT("1"), *(Reply.File + TEXT(".okundu"))); }
}
