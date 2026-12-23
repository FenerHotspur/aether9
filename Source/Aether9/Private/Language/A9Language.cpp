// A9Language.cpp

#include "Language/A9Language.h"

#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Language, Log, All);

namespace
{
	const TCHAR* LangSection = TEXT("Aether9.Language");
	struct FWild { FString Head, Tail, Out; };
	struct FBook { bool bRead = false; TMap<FString, FString> Rows; TArray<FWild> Wild; TMap<FString, FString> Seen; int32 Bad = 0; };
	FBook Books[3];
	int32 Now[2] = { -1, -1 }, TongueCount = 1;
	TSet<FString> Lost;

	/** Sayılar yerine #; değerler sırayla Out'a. Harfe bitişik sayılar (ITV-01, OPS-01, LM5) kodun parçasıdır ama aynı yolla geri konur. */
	FString Mask(const FString& S, TArray<FString>& Out)
	{
		FString R;
		for (int32 i = 0; i < S.Len();)
		{
			if (!FChar::IsDigit(S[i])) { R.AppendChar(S[i++]); continue; }
			int32 e = i;
			while (e < S.Len() && (FChar::IsDigit(S[e]) || ((S[e] == TEXT('.') || S[e] == TEXT(',')) && e + 1 < S.Len() && FChar::IsDigit(S[e + 1])))) { ++e; }
			Out.Add(S.Mid(i, e - i));
			R.AppendChar(TEXT('#'));
			i = e;
		}
		return R;
	}
	/** 1,234.5 -> 1.234,5 (Danca ve Türkçe yazım). */
	FString Number(const FString& N)
	{
		FString R = N;
		for (TCHAR& C : R) { C = C == TEXT('.') ? TEXT(',') : (C == TEXT(',') ? TEXT('.') : C); }
		return R;
	}
	FString Fill(const FString& Pattern, const TArray<FString>& N)
	{
		FString R;
		int32 k = 0;
		for (int32 i = 0; i < Pattern.Len(); ++i)
		{
			if (Pattern[i] != TEXT('#')) { R.AppendChar(Pattern[i]); continue; }
			int32 Use = k;
			if (i + 1 < Pattern.Len() && Pattern[i + 1] >= TEXT('1') && Pattern[i + 1] <= TEXT('9')) { Use = Pattern[++i] - TEXT('1'); } else { ++k; }
			R += N.IsValidIndex(Use) ? Number(N[Use]) : FString(TEXT("?"));
		}
		return R;
	}
	bool Letters(const FString& S) { for (const TCHAR C : S) { if (FChar::IsAlpha(C)) { return true; } } return false; }

	FBook& Read(int32 L)
	{
		FBook& B = Books[L];
		if (B.bRead || L == 0) { return B; }
		B.bRead = true;
		const FString Path = FPaths::ProjectContentDir() / TEXT("Data/Language") / (L == 1 ? TEXT("da.txt") : TEXT("tr.txt"));
		TArray<FString> Lines;
		if (!FFileHelper::LoadFileToStringArray(Lines, *Path)) { UE_LOG(LogA9Language, Error, TEXT("[A9] EKSIK DIL DOSYASI: %s"), *Path); return B; }
		for (const FString& X : Lines)
		{
			FString K, V;
			if (X.IsEmpty() || X[0] == TEXT(';') || !X.Split(TEXT("\t"), &K, &V)) { continue; }
			TArray<FString> Drop;
			K = Mask(K, Drop).ToLower();
			if (V.IsEmpty()) { ++B.Bad; continue; }
			int32 Star = INDEX_NONE;
			if (K.FindChar(TEXT('*'), Star)) { B.Wild.Add({ K.Left(Star), K.Mid(Star + 1), V }); }
			else { B.Rows.Add(K, V); }
		}
		B.Wild.Sort([](const FWild& A, const FWild& C) { return A.Head.Len() + A.Tail.Len() > C.Head.Len() + C.Tail.Len(); });
		UE_LOG(LogA9Language, Display, TEXT("[A9] Dil %d: %d satır, %d kalıp"), L, B.Rows.Num(), B.Wild.Num());
		return B;
	}

	/** Tam satır ya da kalıp; bulamazsa boş. Numbers: bütün satırın sayıları. */
	bool Find(const FBook& B, const FString& S, int32 L, FString& Out, int32 Depth);

	FString Piece(const FBook& B, const FString& S, int32 L, int32 Depth)
	{
		FString R;
		return !Letters(S) || Depth > 3 || !Find(B, S, L, R, Depth + 1) ? S : R;
	}

	bool Find(const FBook& B, const FString& S, int32 L, FString& Out, int32 Depth)
	{
		const FString Trim = S.TrimStartAndEnd();
		if (Trim.IsEmpty() || !Letters(Trim)) { Out = S; return true; }
		const bool bUpper = Trim.Len() > 1 && Trim.Equals(Trim.ToUpper(), ESearchCase::CaseSensitive);
		TArray<FString> N;
		const FString Key = Mask(Trim, N).ToLower();
		auto Done = [&](FString R)
		{
			if (bUpper) { R = A9Language::Upper(R, L); }
			else if (R.Len() && FChar::IsUpper(Trim[0]) && !FChar::IsUpper(R[0]) && (FChar::IsAlpha(R[0]) || R[0] > 0xBF) && Depth == 0) { R = A9Language::Upper(R.Left(1), L) + R.Mid(1); }
			const int32 A = S.Len() - S.TrimStart().Len(), Z = S.Len() - S.TrimEnd().Len();
			Out = S.Left(A) + R + S.Right(Z);
			return true;
		};
		if (const FString* V = B.Rows.Find(Key)) { return Done(Fill(*V, N)); }
		// Sondaki nokta, iki nokta: yazının kendisi biliniyorsa yeter.
		for (const TCHAR* E : { TEXT("."), TEXT(":"), TEXT("?") }) { if (Key.EndsWith(E)) { if (const FString* V = B.Rows.Find(Key.LeftChop(1))) { return Done(Fill(*V, N) + E); } } }
		for (const FWild& W : B.Wild)
		{
			if (Key.Len() < W.Head.Len() + W.Tail.Len() || (!W.Head.IsEmpty() && !Key.StartsWith(W.Head)) || (!W.Tail.IsEmpty() && !Key.EndsWith(W.Tail))) { continue; }
			// (FString::StartsWith / EndsWith boş metinde false döner: yıldız başta ya da sondaysa ayrıca bakılır.)
			// Yıldızın yakaladığı bölümü özgün metinden al: önündeki ve arkasındaki sayılar ayrılır.
			TArray<FString> HeadN, TailN;
			int32 At = 0, Used = 0;
			for (; At < Trim.Len() && Used < W.Head.Len(); ++Used)
			{
				if (W.Head[Used] == TEXT('#')) { const FString& X = N[HeadN.Num()]; HeadN.Add(X); At += X.Len(); } else { ++At; }
			}
			int32 To = Trim.Len();
			for (int32 k = W.Tail.Len() - 1; k >= 0; --k)
			{
				if (W.Tail[k] == TEXT('#')) { const FString& X = N[N.Num() - 1 - TailN.Num()]; TailN.Insert(X, 0); To -= X.Len(); } else { --To; }
			}
			if (To < At) { continue; }
			HeadN.Append(TailN);
			const FString Mid = Piece(B, Trim.Mid(At, To - At), L, Depth);
			return Done(Fill(W.Out, HeadN).Replace(TEXT("*"), *Mid));
		}
		// Aralarında geniş boşluk olan satırlar parça parça çevrilir: "E: open      Q: back"
		int32 Gap = Trim.Find(TEXT("      "));   // önce geniş aralık: "STAGE 1   ..." tek parçadır
		if (Gap < 0) { Gap = Trim.Find(TEXT("   ")); }
		if (Gap > 0)
		{
			int32 e = Gap;
			while (e < Trim.Len() && Trim[e] == TEXT(' ')) { ++e; }
			FString A, C;
			const bool a = Find(B, Trim.Left(Gap), L, A, Depth), c = Find(B, Trim.Mid(e), L, C, Depth);
			if (a || c) { Out = (a ? A : Trim.Left(Gap)) + Trim.Mid(Gap, e - Gap) + (c ? C : Trim.Mid(e)); return a && c; }
			return false;
		}
		for (const TCHAR* Cut : { TEXT(": "), TEXT(". "), TEXT(", ") })
		{
			const int32 P = Trim.Find(Cut);
			if (P <= 0) { continue; }
			FString A, C;
			const FString Left = Trim.Left(P), Right = Trim.Mid(P + 2);
			const bool a = Find(B, Left, L, A, Depth + 1), c = Find(B, Right, L, C, Depth + 1);
			// Tuş adı ("E: ...") çevrilmez; kalanı çevrilir.
			if ((a || Left.Len() <= 12) && c) { return Done((a ? A : Left) + Cut + C); }
			if (a && c) { return Done(A + Cut + C); }
		}
		return false;
	}

	void Load()
	{
		if (Now[0] >= 0) { return; }
		Now[0] = 0; Now[1] = 0;
		if (GConfig && !FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit")))
		{
			// İlk açılış: Windows'un dili Danca ya da Türkçe ise onunla başla.
			if (!GConfig->GetInt(LangSection, TEXT("Interface"), Now[0], GGameUserSettingsIni)) { const FString C = FPlatformMisc::GetDefaultLanguage(); Now[0] = C.StartsWith(TEXT("da")) ? 1 : (C.StartsWith(TEXT("tr")) ? 2 : 0); }
			if (!GConfig->GetInt(LangSection, TEXT("Subtitles"), Now[1], GGameUserSettingsIni)) { Now[1] = Now[0]; }
		}
		int32 Arg = 0;
		if (FParse::Value(FCommandLine::Get(), TEXT("A9Dil="), Arg)) { Now[0] = Now[1] = Arg; }
		Now[0] = FMath::Clamp(Now[0], 0, 2); Now[1] = FMath::Clamp(Now[1], 0, 2);
	}

	FAutoConsoleCommand CmdLanguage(TEXT("a9.Dil"), TEXT("Dil: a9.Dil 0|1|2 (İngilizce, Danca, Türkçe) | eksik (görülen çevrilmemiş yazıları Saved/A9_DilEksik.txt'ye yazar) | dene <yazı>"), FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
	{
		if (Args.Num() && Args[0] == TEXT("eksik")) { TArray<FString> L = Lost.Array(); L.Sort(); FFileHelper::SaveStringArrayToFile(L, *(FPaths::ProjectSavedDir() / TEXT("A9_DilEksik.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM); }
		else if (Args.Num() > 1 && Args[0] == TEXT("dene")) { TArray<FString> R = Args; R.RemoveAt(0); UE_LOG(LogA9Language, Display, TEXT("[A9] DIL dene: %s"), *A9Language::T(FString::Join(R, TEXT(" ")))); }
		else if (Args.Num()) { A9Language::Set(false, FCString::Atoi(*Args[0])); A9Language::Set(true, FCString::Atoi(*Args[0])); }
		UE_LOG(LogA9Language, Display, TEXT("[A9] DIL arayüz %d altyazı %d, görülen eksik %d"), A9Language::Interface(), A9Language::Subtitles(), Lost.Num());
	}));
}

int32 A9Language::Interface() { Load(); return Now[0]; }
int32 A9Language::Subtitles() { Load(); return Now[1]; }
int32 A9Language::Version() { return TongueCount; }

void A9Language::Set(bool bSubtitles, int32 L)
{
	Load();
	Now[bSubtitles ? 1 : 0] = FMath::Clamp(L, 0, 2);
	++TongueCount;
	if (!GConfig || FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { return; }
	GConfig->SetInt(LangSection, TEXT("Interface"), Now[0], GGameUserSettingsIni);
	GConfig->SetInt(LangSection, TEXT("Subtitles"), Now[1], GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
}

void A9Language::Step(bool bSubtitles, int32 Dir) { Load(); Set(bSubtitles, (Now[bSubtitles ? 1 : 0] + (Dir < 0 ? 2 : 1)) % 3); }

FString A9Language::Label(bool bSubtitles)
{
	static const TCHAR* const N[] = { TEXT("English"), TEXT("Dansk"), TEXT("T\u00FCrk\u00E7e") };
	return N[bSubtitles ? Subtitles() : Interface()];
}

/** FChar::ToUpper yalnız ASCII bilir: æ ø å ç ö ü ş ğ burada. */
static TCHAR Big(TCHAR C)
{
	if (C >= 0xE0 && C <= 0xFE && C != 0xF7) { return static_cast<TCHAR>(C - 0x20); }
	return C == 0x015F || C == 0x011F ? static_cast<TCHAR>(C - 1) : FChar::ToUpper(C);
}

FString A9Language::Plain(const FString& S)
{
	FString R = S;
	for (TCHAR& C : R)
	{
		switch (static_cast<uint32>(C))
		{
		case 0x0130: C = TEXT('I'); break;
		case 0x0131: C = TEXT('i'); break;
		case 0x011E: C = TEXT('G'); break;
		case 0x011F: C = TEXT('g'); break;
		case 0x015E: C = TEXT('S'); break;
		case 0x015F: C = TEXT('s'); break;
		default: break;
		}
	}
	return R;
}

FString A9Language::Upper(const FString& S, int32 L)
{
	FString R;
	for (const TCHAR C : S) { R.AppendChar(L == 2 && C == TEXT('i') ? static_cast<TCHAR>(0x0130) : (C == static_cast<TCHAR>(0x0131) ? TEXT('I') : Big(C))); }
	return R;
}

FString A9Language::T(const FString& English) { return In(English, Interface()); }

FString A9Language::In(const FString& English, int32 L)
{
	if (L <= 0 || L > 2 || English.IsEmpty()) { return English; }
	FBook& B = Read(L);
	if (const FString* Old = B.Seen.Find(English)) { return *Old; }
	FString R;
	const bool bFound = Find(B, English, L, R, 0);
	if (R.IsEmpty()) { R = English; }
	bool bForeign = false;
	for (const TCHAR C : English) { bForeign |= C > 0xbf && C < 0x2000; }   // zaten çevrilmiş metin ikinci kez gelebilir
	if (!bFound && !bForeign && Lost.Num() < 4000) { TArray<FString> N; Lost.Add(Mask(English, N)); }
	if (B.Seen.Num() > 6000) { B.Seen.Reset(); }   // sayaçlar önbelleği şişirmesin
	B.Seen.Add(English, R);
	return R;
}

const TSet<FString>& A9Language::Missing() { return Lost; }

bool A9Language::SelfTest(FString& Out)
{
	// Kurallar gerçek dosyalardan bağımsız sınanır.
	FBook B;
	B.bRead = true;
	auto Add = [&B](const TCHAR* K, const TCHAR* V) { TArray<FString> D; const FString M = Mask(K, D).ToLower(); int32 S = 0; if (M.FindChar(TEXT('*'), S)) { B.Wild.Add({ M.Left(S), M.Mid(S + 1), V }); } else { B.Rows.Add(M, V); } };
	Add(TEXT("back"), TEXT("geri")); Add(TEXT("open"), TEXT("a\u00E7")); Add(TEXT("# of # kW used"), TEXT("#2 kW'\u0131n # kadar\u0131")); Add(TEXT("Order: *"), TEXT("Sipari\u015F: *")); Add(TEXT("Habitat"), TEXT("ya\u015Fam mod\u00FCl\u00FC"));
	Add(TEXT("inner hatch"), TEXT("i\u00E7 kapak")); Add(TEXT("Mass # t"), TEXT("K\u00FCtle # t")); Add(TEXT("* joined, # of #"), TEXT("* birle\u015Fti, #/#"));
	struct FC { const TCHAR* In; const TCHAR* Want; };
	const FC C[] = { { TEXT("E: open      Q: back"), TEXT("E: a\u00E7      Q: geri") }, { TEXT("45 of 62 kW used"), TEXT("62 kW'\u0131n 45 kadar\u0131") }, { TEXT("Order: Habitat"), TEXT("Sipari\u015F: ya\u015Fam mod\u00FCl\u00FC") },
		{ TEXT("INNER HATCH"), TEXT("\u0130\u00C7 KAPAK") }, { TEXT("Mass 1,234.5 t"), TEXT("K\u00FCtle 1.234,5 t") }, { TEXT("Habitat joined, 2 of 8"), TEXT("Ya\u015Fam mod\u00FCl\u00FC birle\u015Fti, 2/8") } };
	int32 Good = 0;
	FString Miss;
	for (const FC& X : C) { FString R; const bool b = Find(B, X.In, 2, R, 0); if (b && R == X.Want) { ++Good; } else { Miss += FString::Printf(TEXT(" [%s -> %s]"), X.In, *R); } }
	FString Unknown;
	const bool bKeeps = !Find(B, TEXT("Nothing like this"), 2, Unknown, 0);
	const int32 Da = Read(1).Rows.Num() + Read(1).Wild.Num(), Tr = Read(2).Rows.Num() + Read(2).Wild.Num();
	Out = FString::Printf(TEXT("%d / 6 kural, bilinmeyen olduğu gibi kalır %d, Danca %d satır, Türkçe %d satır%s"), Good, bKeeps, Da, Tr, *Miss);
	return Good == 6 && bKeeps && Da > 100 && Da == Tr;
}
