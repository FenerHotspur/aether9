// A9ShipTalk.cpp

#include "Talk/A9ShipTalk.h"

#include "Async/Async.h"
#include "Components/AudioComponent.h"
#include "Crew/A9CrewCenter.h"
#include "Crew/A9CrewGrowth.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "UI/A9MenuSubsystem.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Radio/A9RadioSubsystem.h"
#include "Sound/SoundWaveProcedural.h"
#include "Career/A9Career.h"
#include "Talk/A9TalkSubsystem.h"
#include "Talk/A9CrewVoice.h"
#include "Talk/A9Voice.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Ship, Log, All);

FString A9ShipTalk::FScene::Roles() const
{
	FString R;
	for (const FLine& L : Lines) { int32 At; if (!R.FindChar(L.Role, At)) { R.AppendChar(L.Role); } }
	if (bThird) { R.AppendChar(TEXT('T')); }
	return R;
}

namespace { TMap<FString, TArray<A9ShipTalk::FWord>> GWords; }
const TMap<FString, TArray<A9ShipTalk::FWord>>& A9ShipTalk::Words() { Library(); return GWords; }

const TArray<A9ShipTalk::FScene>& A9ShipTalk::Library(FString* Problem)
{
	static TArray<FScene> All;
	static FString Bad;
	static bool bRead = false;
	if (!bRead)
	{
		bRead = true;
		const FString Folder = FPaths::ProjectContentDir() / TEXT("Data/Talk");
		TArray<FString> Files;
		IFileManager::Get().FindFiles(Files, *(Folder / TEXT("ship_*.txt")), true, false);
		Files.Sort();
		for (const FString& File : Files)
		{
			TArray<FString> Rows;
			FFileHelper::LoadFileToStringArray(Rows, *(Folder / File));
			for (int32 n = 0; n < Rows.Num(); ++n)
			{
				const FString Row = Rows[n].TrimStartAndEnd();
				if (Row.IsEmpty() || Row[0] == TEXT(';')) { continue; }
				TArray<FString> X;
				Row.ParseIntoArray(X, TEXT("|"), false);
				const FString Where = FString::Printf(TEXT(" %s:%d"), *File, n + 1);
				if (Row[0] == TEXT('@'))
				{
					FScene& S = All.AddDefaulted_GetRef();
					if (X.Num() < 5) { Bad += Where; continue; }
					S.Id = X[0].Mid(1); S.Place = X[1]; S.Topic = X[2]; S.Bond = FCString::Atoi(*X[4]);
					FString Left, Right;
					if (X[3].Split(TEXT("mem:"), &Left, &Right))
					{
						FString Pick;
						if (Right.Split(TEXT("."), &S.After, &Pick)) { S.AfterChoice = static_cast<uint8>(FCString::Atoi(*Pick)); } else { S.After = Right; }
					}
					S.Mood = X[3] == TEXT("bond>1") ? 1 : (X[3] == TEXT("bond<0") ? -1 : 0);
					S.bThird = X[3] == TEXT("third");
					continue;
				}
				if (Row[0] == TEXT('='))
				{
					if (X.Num() != 4) { Bad += Where; continue; }
					FWord& W = GWords.FindOrAdd(X[0].Mid(1)).AddDefaulted_GetRef();
					for (int32 d = 0; d < 3; ++d) { W.Text[d] = X[d + 1]; }
					continue;
				}
				if (All.Num() == 0) { Bad += Where; continue; }
				FScene& S = All.Last();
				if (Row[0] == TEXT('*')) { S.Kind = static_cast<uint8>(FCString::Atoi(*Row.Mid(1))); continue; }
				if (X.Num() != 4) { Bad += Where; continue; }
				if (Row[0] == TEXT('?')) { const int32 i = Row[1] - TEXT('1'); if (i < 0 || i > 1) { Bad += Where; continue; } for (int32 d = 0; d < 3; ++d) { S.Option[i][d] = X[d + 1]; } continue; }
				FLine L;
				if (Row[0] == TEXT('>')) { L.Branch = static_cast<uint8>(Row[1] - TEXT('0')); X[0] = X[0].Mid(2).TrimStart(); }
				if (X[0].Len() != 1) { Bad += Where; continue; }
				L.Role = X[0][0];
				for (int32 d = 0; d < 3; ++d) { L.Text[d] = X[d + 1]; if (L.Text[d].IsEmpty()) { Bad += Where; } }
				S.Lines.Add(L);
			}
		}
		// <ad> geçen her konuşma, listedeki söz sayısı kadar ayrı konuşmadır.
		for (FScene& S : All)
		{
			for (const FLine& L : S.Lines)
			{
				int32 From = 0, Open, Close;
				while ((Open = L.Text[0].Find(TEXT("<"), ESearchCase::CaseSensitive, ESearchDir::FromStart, From)) != INDEX_NONE && (Close = L.Text[0].Find(TEXT(">"), ESearchCase::CaseSensitive, ESearchDir::FromStart, Open)) != INDEX_NONE)
				{
					FString N = L.Text[0].Mid(Open + 1, Close - Open - 1);
					N.Split(TEXT(":"), &N, nullptr);
					if (!GWords.Contains(N)) { Bad += TEXT(" liste:") + S.Id + TEXT("/") + N; }
					S.Slots.AddUnique(N);
					From = Close;
				}
			}
			S.Slots.StableSort([](const FString& A, const FString& B) { return !A.StartsWith(TEXT("_")) && B.StartsWith(TEXT("_")); });      // ilki konu; _ ile başlayan yalnız söyleyiş
		}
	}
	if (Problem) { *Problem = Bad; }
	return All;
}

FA9ShipLife& A9ShipTalk::Life()
{
	static FA9ShipLife Loose;      // kariyer kaydı yoksa yalnız bu oturum
	FA9CrewFile* F = A9Crew::File();
	return F ? F->Life : Loose;
}

TSet<int32>& A9ShipTalk::Asleep() { static TSet<int32> S; return S; }

TArray<A9ShipTalk::FPerson> A9ShipTalk::Aboard()
{
	TArray<FPerson> R;
	const FA9CrewFile* F = A9Crew::File();
	if (F && F->bCertified)
	{
		static const TCHAR Letter[] = { TEXT('C'), TEXT('L'), TEXT('E'), TEXT('D'), TEXT('S'), TEXT('O') };
		for (int32 q = 0; q < A9Crew::Posts; ++q)
		{
			const int32 Id = A9Crew::Flying(*F, q);
			if (Id < 0) { continue; }
			FPerson* P = R.FindByPredicate([Id](const FPerson& X) { return X.Id == Id; });
			if (!P)
			{
				P = &R.AddDefaulted_GetRef();
				P->Id = Id;
				const FString Full = A9Crew::People()[Id].Name;
				int32 Space;
				P->Name = Full.FindLastChar(TEXT(' '), Space) ? Full.Mid(Space + 1) : Full;
				P->bFemale = Id % 2 == 1;             // aday listesi bir erkek bir kadın sırasındadır
				P->Manner = Id;
			}
			P->Posts.AppendChar(Letter[q]);
		}
	}
	if (R.Num() < 3)
	{
		R.Reset();
		// Sertifikalı ekip yoksa tersane ekibi: programın aday listesinden üç kişi (yüzleri olanlar). Solheim, Mensah ve Ferreyra üstedir.
		R.Add({ 1, TEXT("Aktuna"), TEXT("EO"), true, 1 });
		R.Add({ 2, TEXT("Broadnax"), TEXT("CL"), false, 2 });
		R.Add({ 3, TEXT("Wrzos"), TEXT("DS"), true, 3 });
	}
	return R;
}

float A9ShipTalk::Bond(const FA9ShipLife& L, int32 A, int32 B)
{
	const int32 Lo = FMath::Min(A, B), Hi = FMath::Max(A, B);
	for (const FA9ShipBond& X : L.Bonds) { if (X.A == Lo && X.B == Hi) { return X.Value; } }
	return 0.f;
}

namespace
{
	void AddBond(FA9ShipLife& L, int32 A, int32 B, float By)
	{
		const int32 Lo = FMath::Min(A, B), Hi = FMath::Max(A, B);
		if (Lo == Hi) { return; }
		FA9ShipBond* X = L.Bonds.FindByPredicate([Lo, Hi](const FA9ShipBond& Q) { return Q.A == Lo && Q.B == Hi; });
		if (!X) { X = &L.Bonds.AddDefaulted_GetRef(); X->A = Lo; X->B = Hi; }
		X->Value = FMath::Clamp(X->Value + By, -10.f, 10.f);
	}

	/** Rollere kişi: görevli olan, yoksa (kaptanlık dışında) kimse; A ve B serbesttir. Aynı kişi iki rol almaz. */
	bool Seats(const A9ShipTalk::FScene& S, const FA9ShipLife& L, const TArray<A9ShipTalk::FPerson>& Crew, const FA9ShipMoment* From, FRandomStream& R, TArray<int32>& Out)
	{
		const FString Roles = S.Roles();
		Out.Init(-1, Roles.Len());
		TArray<int32> Free;
		for (const A9ShipTalk::FPerson& P : Crew) { Free.Add(P.Id); }
		auto Take = [&](int32 i, int32 Id) { Out[i] = Id; Free.Remove(Id); };
		for (int32 i = 0; i < Roles.Len(); ++i)
		{
			int32 At;
			if (From && From->Roles.FindChar(Roles[i], At) && From->Cast.IsValidIndex(At)) { if (!Free.Contains(From->Cast[At])) { return false; } Take(i, From->Cast[At]); }
		}
		for (int32 i = 0; i < Roles.Len(); ++i)
		{
			if (Out[i] >= 0 || Roles[i] == TEXT('A') || Roles[i] == TEXT('B') || Roles[i] == TEXT('T')) { continue; }
			const A9ShipTalk::FPerson* Best = nullptr;
			for (const A9ShipTalk::FPerson& P : Crew) { int32 At; if (Free.Contains(P.Id) && P.Posts.FindChar(Roles[i], At) && (!Best || P.Posts.Len() < Best->Posts.Len())) { Best = &P; } }
			if (!Best) { return false; }
			Take(i, Best->Id);
		}
		for (int32 i = 0; i < Roles.Len(); ++i)
		{
			if (Out[i] >= 0) { continue; }
			if (Free.Num() == 0) { return false; }
			// Dosyası konuşulan kişi aday listesinden olmalı: üç kişilik asıl kadronun dosyası yok.
			TArray<int32> May = Free;
			if (Roles[i] == TEXT('T')) { May.RemoveAll([](int32 Id) { return Id >= 100; }); }
			if (May.Num() == 0) { return false; }
			Take(i, May[R.RandRange(0, May.Num() - 1)]);
		}
		if (S.Mood != 0 && Out.Num() > 1)
		{
			const float B = A9ShipTalk::Bond(L, Out[0], Out[1]);
			if ((S.Mood > 0 && B < 2.f) || (S.Mood < 0 && B > -1.f)) { return false; }
		}
		return true;
	}
}

A9ShipTalk::FPick A9ShipTalk::Choose(const FA9ShipLife& L, const TArray<FPerson>& Crew, const FString& Place, float Day, int32 Seed)
{
	FRandomStream R(Seed);
	FPick Best;
	float Score = -1.e9f;
	const int32 Count = L.Moments.Num();
	for (const FScene& S : Library())
	{
		if (S.Place != TEXT("any") && S.Place != Place) { continue; }
		const FA9ShipMoment* From = nullptr;
		if (!S.After.IsEmpty())
		{
			int32 Index = INDEX_NONE;
			for (int32 i = Count - 1; i >= 0 && Index < 0; --i) { if (L.Moments[i].Scene == S.After && (S.AfterChoice == 0 || L.Moments[i].Choice == S.AfterChoice)) { Index = i; } }
			// Devamı hemen gelmez: yarım gün ya da arada dört konuşma geçer.
			if (Index < 0 || (Day - L.Moments[Index].Day < 0.5f && Count - 1 - Index < 4)) { continue; }
			From = &L.Moments[Index];
		}
		for (int32 Try = 0; Try < (S.bThird ? 4 : 2); ++Try)
		{
			FPick P;
			P.Scene = &S;
			if (!Seats(S, L, Crew, From, R, P.Cast)) { continue; }
			P.Key = S.bThird ? FString::Printf(TEXT("%s/%d"), *S.Id, P.Cast.Last()) : S.Id;
			// Söz listesi: henüz söylenmemiş bir konu. Hepsi söylendiyse en eskisi.
			for (int32 w = 0; w < S.Slots.Num(); ++w)
			{
				const TArray<FWord>* List = GWords.Find(S.Slots[w]);
				if (!List || List->Num() == 0) { continue; }
				int32 At = R.RandRange(0, List->Num() - 1);
				if (w == 0)
				{
					int32 Old = At, Oldest = MAX_int32;
					for (int32 k = 0; k < List->Num(); ++k)
					{
						const int32 q = (At + k) % List->Num();
						const FString Key = FString::Printf(TEXT("%s#%d"), *S.Id, q);
						const int32 Told = L.Moments.FindLastByPredicate([&Key](const FA9ShipMoment& M) { return M.Scene == Key; });
						if (Told < Oldest) { Oldest = Told; Old = q; }
						if (Told == INDEX_NONE) { break; }
					}
					At = Old;
					P.Key = FString::Printf(TEXT("%s#%d"), *S.Id, At);
				}
				P.Words.Add(At);
			}
			float V = R.FRandRange(0.f, 3.f) + (From ? 2.5f : 0.f) + (S.Place == Place ? 1.f : 0.f) + (S.Mood != 0 ? 1.5f : 0.f);
			for (int32 i = Count - 1; i >= 0; --i)
			{
				const FA9ShipMoment& M = L.Moments[i];
				if (M.Scene == P.Key) { V -= 1000.f - FMath::Min(900.f, (Day - M.Day) * 5.f + (Count - i)); break; }      // anlatılmış olan ancak başka hiçbir şey kalmayınca, en eskisi
			}
			for (int32 i = FMath::Max(0, Count - 2); i < Count; ++i)
			{
				if (L.Moments[i].Topic == S.Topic) { V -= 2.f; }
				if (P.Cast.Num() > 1 && L.Moments[i].Cast.Num() > 1 && L.Moments[i].Cast.Contains(P.Cast[0]) && L.Moments[i].Cast.Contains(P.Cast[1])) { V -= 1.f; }
			}
			if (V > Score) { Score = V; Best = P; }
		}
	}
	// Söylenecek yeni bir şey yoksa susulur: otuz günden taze olan yinelenmez.
	if (Best.Scene && Score < -500.f) { for (int32 i = Count - 1; i >= 0; --i) { if (L.Moments[i].Scene == Best.Key) { if (Day - L.Moments[i].Day < 30.f) { return FPick(); } break; } } }
	return Best;
}

void A9ShipTalk::Warm(FA9ShipLife& L, int32 Person, float By) { AddBond(L, -1, Person, By); }

void A9ShipTalk::Remember(FA9ShipLife& L, const FPick& P, float Day, uint8 Choice)
{
	if (!P.Scene) { return; }
	L.Moments.RemoveAll([&P](const FA9ShipMoment& M) { return M.Scene == P.Key; });       // her konuşmanın yalnız sonuncusu saklanır: kayıt büyümez
	FA9ShipMoment& M = L.Moments.AddDefaulted_GetRef();
	M.Scene = P.Key; M.Topic = P.Scene->Topic; M.Roles = P.Scene->Roles(); M.Cast = P.Cast; M.Day = Day; M.Choice = Choice;
	if (P.Cast.Num() > 1) { AddBond(L, P.Cast[0], P.Cast[1], static_cast<float>(P.Scene->Bond)); }
	if (Choice > 0)
	{
		// Yanıtın yöneldiği kişi, ondan sonra ilk konuşandır.
		const FLine* To = P.Scene->Lines.FindByPredicate([Choice](const FLine& X) { return X.Branch == Choice; });
		int32 At;
		if (To && M.Roles.FindChar(To->Role, At)) { AddBond(L, -1, P.Cast[At], Choice == P.Scene->Kind ? 1.f : (P.Scene->Kind ? -0.5f : 0.5f)); }
	}
}

FString A9ShipTalk::Raw(const FString& Text, const FPick& P, int32 Language)
{
	FString R = Text;
	for (int32 w = 0; P.Scene && w < P.Scene->Slots.Num() && w < P.Words.Num(); ++w)
	{
		const TArray<FWord>* List = Words().Find(P.Scene->Slots[w]);
		if (!List || !List->IsValidIndex(P.Words[w])) { continue; }
		TArray<FString> Part;
		(*List)[P.Words[w]].Text[FMath::Clamp(Language, 0, 2)].ParseIntoArray(Part, TEXT("~"), false);
		for (int32 q = 0; q < Part.Num(); ++q) { R.ReplaceInline(*(TEXT("<") + P.Scene->Slots[w] + (q ? FString::Printf(TEXT(":%d>"), q) : FString(TEXT(">")))), *Part[q], ESearchCase::CaseSensitive); }
	}
	return R;
}

FString A9ShipTalk::Fill(const FString& Text, const FPick& P, const TArray<FPerson>& Crew, int32 Language)
{
	FString R = Raw(Text, P, Language);
	if (!R.Contains(TEXT("{")) || !P.Scene) { return R; }
	const FString Roles = P.Scene->Roles();
	for (int32 i = 0; i < Roles.Len(); ++i)
	{
		const FPerson* Who = Crew.FindByPredicate([&](const FPerson& X) { return P.Cast.IsValidIndex(i) && X.Id == P.Cast[i]; });
		if (!Who) { continue; }
		R.ReplaceInline(*FString::Printf(TEXT("{%c}"), Roles[i]), *Who->Name, ESearchCase::CaseSensitive);
		if (Roles[i] == TEXT('T') && A9Crew::People().IsValidIndex(Who->Id))
		{
			const FA9Candidate& C = A9Crew::People()[Who->Id];
			R.ReplaceInline(TEXT("{past}"), *A9Language::In(C.Past, Language));
			R.ReplaceInline(TEXT("{good}"), *A9Language::In(C.Good, Language));
			R.ReplaceInline(TEXT("{seen}"), *A9Language::In(C.Seen, Language));
		}
	}
	const FA9CareerFile* F = A9Career::File();
	FString Me = F ? F->Name : FString(), Rest;
	if (Me.Split(TEXT(" "), &Rest, nullptr)) { Me = Rest; }
	static const TCHAR* const You[] = { TEXT("Commander"), TEXT("kaptajn"), TEXT("Komutan") };
	R.ReplaceInline(TEXT("{P}"), Me.IsEmpty() ? You[FMath::Clamp(Language, 0, 2)] : *Me, ESearchCase::CaseSensitive);
	return R;
}

bool A9ShipTalk::SelfTest(FString& Out)
{
	FString Bad;
	const TArray<FScene>& All = Library(&Bad);
	bool bOk = All.Num() >= 27 && Bad.IsEmpty();
	int32 Lines = 0;
	TSet<FString> Names;
	for (const FScene& S : All) { Names.Add(S.Id); }
	for (const FScene& S : All)
	{
		Lines += S.Lines.Num();
		int32 In[3] = { 0, 0, 0 };
		for (const FLine& L : S.Lines) { ++In[FMath::Min<int32>(L.Branch, 2)]; }
		const bool bFine = In[0] >= (S.Place == TEXT("toss") ? 1 : 2) && (S.HasChoice() ? In[1] > 0 && In[2] > 0 && !S.Option[1][2].IsEmpty() : In[1] + In[2] == 0) && (S.After.IsEmpty() || Names.Contains(S.After));
		if (!bFine) { Bad += TEXT(" ") + S.Id; bOk = false; }
	}
	if (Names.Num() != All.Num()) { bOk = false; Bad += TEXT(" cift-ad"); }
	// İki kadro: üç kişilik asıl ekip ve altı kişilik sertifikalı ekip. Yirmi günlük yaşam.
	TArray<FPerson> Trio = { { 100, TEXT("Solheim"), TEXT("E"), true, 1 }, { 101, TEXT("Mensah"), TEXT("DC"), false, 4 }, { 102, TEXT("Ferreyra"), TEXT("S"), true, 6 } };
	TArray<FPerson> Six = { { 21, TEXT("Thorley"), TEXT("C"), true, 21 }, { 0, TEXT("Rosendahl"), TEXT("L"), false, 0 }, { 1, TEXT("Aktuna"), TEXT("EO"), true, 1 }, { 3, TEXT("Wrzos"), TEXT("D"), true, 3 }, { 5, TEXT("Taveira"), TEXT("S"), true, 5 }, { 6, TEXT("Dalgleish"), TEXT("O"), false, 6 } };
	static const TCHAR* const Places[] = { TEXT("deck"), TEXT("galley"), TEXT("gym"), TEXT("night") };
	int32 Heard[2] = { 0, 0 }, Again = 0, Follow = 0, Quiet = 0;
	for (int32 k = 0; k < 2; ++k)
	{
		const TArray<FPerson>& Crew = k ? Six : Trio;
		FA9ShipLife L;
		TSet<FString> Seen;
		for (int32 i = 0; i < 100; ++i)
		{
			const float Day = i * 0.2f;
			const FPick P = Choose(L, Crew, Places[(i * 7) % 4], Day, 1000 * k + i);
			if (!P.Scene) { ++Quiet; continue; }
			if (Seen.Contains(P.Key)) { ++Again; }
			Seen.Add(P.Key);
			Follow += P.Scene->After.IsEmpty() ? 0 : 1;
			TSet<int32> One(P.Cast);
			if (One.Num() != P.Cast.Num()) { bOk = false; Bad += TEXT(" ayni-kisi:") + P.Key; }
			for (const FLine& X : P.Scene->Lines) { for (int32 d = 0; d < 3; ++d) { if (Fill(X.Text[d], P, Crew, d).FindLastCharByPredicate([](TCHAR Ch) { return Ch == TEXT('{') || Ch == TEXT('<'); }) != INDEX_NONE) { bOk = false; Bad += TEXT(" bos-yer:") + P.Key; } } }
			Remember(L, P, Day, P.Scene->HasChoice() ? 1 : 0);
		}
		Heard[k] = Seen.Num();
		if (k) { bOk &= Bond(L, -1, 3) > 0.f; }
	}
	// Tartışan ikili barışır: önce bağ düşer, sonra aynı kişilerle devam sahnesi bağı artıya taşır.
	{
		FA9ShipLife L;
		const FScene* Fight = All.FindByPredicate([](const FScene& S) { return S.Id == TEXT("argue"); });
		FPick P;
		if (Fight) { P.Scene = Fight; P.Key = Fight->Id; P.Cast = { 1, 0 }; Remember(L, P, 1.f, 1); }
		const float Low = Bond(L, 0, 1);
		bool bPeace = false;
		for (int32 i = 0; i < 60 && !bPeace; ++i) { const FPick Q = Choose(L, Six, TEXT("deck"), 2.f + i, i); if (!Q.Scene) { continue; } Remember(L, Q, 2.f + i, 1); bPeace = Q.Scene->Id == TEXT("sorry") && Q.Cast.Contains(0) && Q.Cast.Contains(1); }
		if (!(Low < 0.f && bPeace && Bond(L, 0, 1) > Low)) { bOk = false; Bad += TEXT(" barisma"); }
	}
	// Mars yolculuğu: 210 gün, günde altı sohbet. Kaç gün hiç yinelenmeden geçer, kayıt ne kadar büyür?
	int32 Unique = 0; float FirstAgain = -1.f, Nearest = 1000.f;
	{
		FA9ShipLife L;
		TMap<FString, float> Last;
		for (int32 i = 0; i < 1260; ++i)
		{
			const float Day = i / 6.f;
			const FPick P = Choose(L, Six, Places[(i * 7) % 4], Day, 77 + i);
			if (!P.Scene) { continue; }
			if (const float* Was = Last.Find(P.Key)) { Nearest = FMath::Min(Nearest, Day - *Was); if (FirstAgain < 0.f) { FirstAgain = Day; } }
			Last.Add(P.Key, Day);
			Remember(L, P, Day, P.Scene->HasChoice() ? 1 : 0);
		}
		Unique = Last.Num();
		bOk &= Nearest >= 29.9f && L.Moments.Num() == Unique && Unique >= 120;
	}
	bOk &= Again == 0 && Follow >= 6 && Heard[0] >= 12 && Heard[1] >= 24;
	Out = FString::Printf(TEXT("%d konusma, %d satir; uc kisiyle %d, alti kisiyle %d ayri; yineleme %d, devam %d, sessiz %d; 210 gun: %d ayri sohbet, ilk yineleme %.0f. gun, en yakin yineleme %.0f gun%s%s"), All.Num(), Lines, Heard[0], Heard[1], Again, Follow, Quiet, Unique, FirstAgain, Nearest, Bad.IsEmpty() ? TEXT("") : TEXT(" SORUN:"), *Bad);
	return bOk;
}

// ---------------------------------------------------------------- dünyadaki yönetici
struct UA9ShipTalkSubsystem::FJob { TAtomic<bool> bDone{ false }; FA9Speech Speech; const A9ShipTalk::FLine* Line = nullptr; };

namespace
{
	FAutoConsoleCommandWithWorldAndArgs CmdShipTalk(TEXT("a9.Sohbet"), TEXT("Gemi sohbeti: durum | liste | sec <ad> | cevap <1|2> | hiz <x> | yer <deck|galley|gym|night|->"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9ShipTalkSubsystem* S = World ? World->GetSubsystem<UA9ShipTalkSubsystem>() : nullptr;
			UE_LOG(LogA9Ship, Display, TEXT("[A9] SOHBET %s"), S ? *S->Debug(Args) : TEXT("dunya yok"));
		}));

	const FA9VoiceToken* VoiceFor(int32 Language, const A9ShipTalk::FPerson& P)
	{
		const EA9Tongue T = static_cast<EA9Tongue>(FMath::Clamp(Language, 0, 2));
		const int32 Code = A9Voice::CodeOf(T);
		TArray<const FA9VoiceToken*> Same, Any;
		for (const FA9VoiceToken& V : A9Voice::Installed())
		{
			if (V.Language != Code && !(T == EA9Tongue::English && (V.Language & 0x3ff) == 0x09)) { continue; }
			Any.Add(&V);
			if (V.bFemale == P.bFemale) { Same.Add(&V); }
		}
		const TArray<const FA9VoiceToken*>& From = Same.Num() ? Same : Any;
		return From.Num() ? From[P.Manner % From.Num()] : nullptr;
	}

	/** Bu dilde kurulu bir ses var mı. */
	bool HasVoice(int32 Language) { const A9ShipTalk::FPerson Any; return VoiceFor(Language, Any) != nullptr; }

	bool IsNear(const FString& Where, const FString& Scene) { return Scene == TEXT("any") || Scene == TEXT("night") || Where == Scene; }
}

bool UA9ShipTalkSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld();
}

TStatId UA9ShipTalkSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9ShipTalkSubsystem, STATGROUP_Tickables); }
void UA9ShipTalkSubsystem::Deinitialize() { Hush(); Super::Deinitialize(); }

int32 UA9ShipTalkSubsystem::Spoken() const { const int32 L = FMath::Clamp(A9Language::Interface(), 0, 2); return HasVoice(L) ? L : 0; }

void UA9ShipTalkSubsystem::Hush()
{
	if (Voice) { Voice->FadeOut(0.15f, 0.f); Voice = nullptr; }
	Job.Reset();
	LineLeft = 0.f;
	SpeakLeft = 0.f;
}

void UA9ShipTalkSubsystem::At(const FString& Place) { Where = Place; Away = 0.f; }

bool UA9ShipTalkSubsystem::Options(FString& OutA, FString& OutB) const
{
	if (!bWaiting || !Now.Scene) { return false; }
	const int32 L = FMath::Clamp(A9Language::Interface(), 0, 2);
	OutA = A9ShipTalk::Fill(Now.Scene->Option[0][L], Now, Crew, L);
	OutB = A9ShipTalk::Fill(Now.Scene->Option[1][L], Now, Crew, L);
	return true;
}

void UA9ShipTalkSubsystem::Answer(int32 InChoice)
{
	if (!bWaiting || !Now.Scene || InChoice < 0 || InChoice > 2) { return; }
	bWaiting = false;
	Choice = static_cast<uint8>(InChoice);
	if (Choice > 0) { for (const A9ShipTalk::FLine& L : Now.Scene->Lines) { if (L.Branch == Choice) { Queue.Add(&L); } } }
	LineLeft = 0.5f;
	Prepare();
	UE_LOG(LogA9Ship, Display, TEXT("[A9] SOHBET yanit %d"), InChoice);
}

void UA9ShipTalkSubsystem::Begin(const A9ShipTalk::FPick& P)
{
	Now = P;
	Scene = P.Scene->Place == TEXT("any") ? Where : P.Scene->Place;
	Queue.Reset();
	for (const A9ShipTalk::FLine& L : P.Scene->Lines) { if (L.Branch == 0) { Queue.Add(&L); } }
	Choice = 0;
	bWaiting = bAsked = false;
	LineLeft = 0.3f;
	++Told;
	FString Names;
	for (const int32 Id : P.Cast) { if (const A9ShipTalk::FPerson* W = Crew.FindByPredicate([Id](const A9ShipTalk::FPerson& X) { return X.Id == Id; })) { Names += TEXT(" ") + W->Name; } }
	UE_LOG(LogA9Ship, Display, TEXT("[A9] SOHBET basladi: %s (%s),%s"), *P.Key, *Scene, *Names);
	Prepare();
}

void UA9ShipTalkSubsystem::Call(const FString& Id)
{
	const A9ShipTalk::FScene* S = A9ShipTalk::Library().FindByPredicate([&Id](const A9ShipTalk::FScene& X) { return X.Id == Id; });
	if (!S || Where.IsEmpty()) { return; }
	Hush();
	Now = A9ShipTalk::FPick();
	Queue.Reset();
	bWaiting = false;
	Crew = A9ShipTalk::Aboard();
	FRandomStream R(FMath::Rand());
	A9ShipTalk::FPick P;
	P.Scene = S;
	P.Key = S->Id;
	if (!Seats(*S, A9ShipTalk::Life(), Crew, nullptr, R, P.Cast)) { UE_LOG(LogA9Ship, Display, TEXT("[A9] SOHBET: %s icin kadro eksik"), *Id); Gap = 30.f; return; }
	Begin(P);
	Scene = TEXT("any");
}

bool UA9ShipTalkSubsystem::CallAs(const FString& Id, int32 Person)
{
	const A9ShipTalk::FScene* S = A9ShipTalk::Library().FindByPredicate([&Id](const A9ShipTalk::FScene& X) { return X.Id == Id; });
	if (!S || Where.IsEmpty() || bWaiting) { return false; }
	Hush();
	Queue.Reset();
	Crew = A9ShipTalk::Aboard();
	if (!Crew.ContainsByPredicate([Person](const A9ShipTalk::FPerson& X) { return X.Id == Person; })) { return false; }
	A9ShipTalk::FPick P;
	P.Scene = S;
	P.Key = S->Id;
	P.Cast = { Person };
	Begin(P);
	Scene = TEXT("any");
	return true;
}

void UA9ShipTalkSubsystem::Prepare()
{
	Job.Reset();
	if (Queue.Num() == 0 || !A9Talk::Settings().Voice) { return; }
	const A9ShipTalk::FLine* L = Queue[0];
	int32 Slot;
	if (!Now.Scene->Roles().FindChar(L->Role, Slot)) { return; }
	const A9ShipTalk::FPerson* Who = Crew.FindByPredicate([&](const A9ShipTalk::FPerson& X) { return X.Id == Now.Cast[Slot]; });
	// Kayıtlı ses: aynı kişi her zaman aynı sesle konuşur.
	const FString Line = A9ShipTalk::Raw(L->Text[0], Now, 0);
	const int32 Mouth = Who ? A9CrewVoice::VoiceOf(Who->bFemale, Who->Manner) : 0;
	if (Who && A9CrewVoice::Has(Line, Mouth))
	{
		Job = MakeShared<FJob>();
		Job->Line = L;
		Async(EAsyncExecution::ThreadPool, [J = Job, Line, Mouth]() { A9CrewVoice::Load(Line, Mouth, J->Speech); J->bDone = true; });
		return;
	}
	const int32 Lang = Spoken();
	const FA9VoiceToken* V = Who ? VoiceFor(Lang, *Who) : nullptr;
	if (!V) { return; }
	Job = MakeShared<FJob>();
	Job->Line = L;
	// Ses kimliği: kurulu ses + kişiye özgü perde ve hız. Aynı cinsten ses yoksa perde kaydırılır.
	const float Pitch = static_cast<float>((Who->Manner * 5) % 9) - 4.f + (V->bFemale == Who->bFemale ? 0.f : (Who->bFemale ? 6.f : -6.f));
	const int32 Rate = FMath::Clamp(A9Talk::Settings().Speed - 5 + (Who->Manner * 3) % 3 - 1, -10, 10);
	Async(EAsyncExecution::Thread, [J = Job, Token = *V, Text = A9ShipTalk::Fill(L->Text[Lang], Now, Crew, Lang), Rate, Pitch]() { J->Speech = A9Voice::Speak(Text, Token, Rate, Pitch); J->bDone = true; });
}

void UA9ShipTalkSubsystem::Next()
{
	const A9ShipTalk::FLine* L = Queue[0];
	Queue.RemoveAt(0);
	const int32 Lang = FMath::Clamp(A9Language::Subtitles(), 0, 2);      // altyazının kendi dili (arayüzün dili kullanılıyordu)
	const FString Text = A9ShipTalk::Fill(L->Text[Lang], Now, Crew, Lang);
	const bool bHere = IsNear(Where, Scene);
	float Seconds = 1.6f + Text.Len() * 0.055f;
	if (Job && Job->Line == L && Job->bDone && Job->Speech.bOk)
	{
		const TArray<int16>& P = Job->Speech.Pcm;
		USoundWaveProcedural* W = NewObject<USoundWaveProcedural>(this);
		W->SetSampleRate(A9Voice::SpeechRate);
		W->NumChannels = 1;
		W->Duration = static_cast<float>(P.Num()) / A9Voice::SpeechRate;
		W->SoundGroup = SOUNDGROUP_Voice;
		W->bLooping = false;
		W->QueueAudio(reinterpret_cast<const uint8*>(P.GetData()), P.Num() * 2);
		// Yan odadan boğuk ve kısık duyulur; yaklaşınca netleşir.
		Voice = UGameplayStatics::SpawnSound2D(this, W, FMath::Max(0.001f, UA9RadioSubsystem::Comm(this)) * (bHere ? 1.f : 0.3f), 1.f, 0.f, nullptr, false, false);
		if (Voice) { Voice->SetLowPassFilterEnabled(!bHere); Voice->SetLowPassFilterFrequency(900.f); }
		Seconds = FMath::Max(W->Duration, Lang == Spoken() ? 0.f : 1.f + Text.Len() * 0.045f);
	}
	Shape.Reset();
	if (Job && Job->Line == L && Job->bDone && Job->Speech.bOk)
	{
		const TArray<int16>& P = Job->Speech.Pcm;
		const int32 Hop = FMath::Max(A9Voice::SpeechRate / 30, 1);
		float Top = 0.02f;
		for (int32 a = 0; a + Hop <= P.Num(); a += Hop)
		{
			double Sum = 0.0; int32 Cross = 0;
			for (int32 k = 1; k < Hop; ++k) { const double V = P[a + k] / 32768.0; Sum += V * V; Cross += (P[a + k] >= 0) != (P[a + k - 1] >= 0) ? 1 : 0; }
			const float Rms = static_cast<float>(FMath::Sqrt(Sum / Hop));
			Top = FMath::Max(Top, Rms);
			Shape.Add(FVector2f(Rms, FMath::Clamp(static_cast<float>(Cross) / Hop * 6.f - 0.3f, 0.f, 1.f)));
		}
		for (FVector2f& V : Shape) { V.X = FMath::Pow(V.X / Top, 0.7f); }
	}
	int32 Slot;
	const A9ShipTalk::FPerson* Who = Now.Scene->Roles().FindChar(L->Role, Slot) ? Crew.FindByPredicate([&](const A9ShipTalk::FPerson& X) { return X.Id == Now.Cast[Slot]; }) : nullptr;
	if (bHere) { if (UA9TalkSubsystem* T = GetWorld()->GetSubsystem<UA9TalkSubsystem>()) { T->Overhear(Who ? Who->Name : FString(), Text, Seconds + 0.8f); } }
	UE_LOG(LogA9Ship, Display, TEXT("[A9] SOHBET %s: %s (%.1f sn%s)"), Who ? *Who->Name : TEXT("?"), *Text, Seconds, Voice ? TEXT("") : TEXT(", ses yok"));
	const bool bDeep = Now.Scene->Topic == TEXT("deep") || Now.Scene->Topic == TEXT("philosophy") || Now.Scene->Topic == TEXT("family");
	LineLeft = Seconds + (bDeep ? 0.9f : 0.35f);
	SpeakerId = Who ? Who->Id : -1; SpeakAt = 0.f;
	SpeakLeft = Shape.Num() ? Shape.Num() / 30.f : Seconds * 0.85f;
	Prepare();
}

FVector2D UA9ShipTalkSubsystem::Mouth() const
{
	if (SpeakLeft <= 0.f) { return FVector2D::ZeroVector; }
	if (Shape.Num() == 0) { const double T = SpeakAt; return FVector2D(FMath::Max(0.0, FMath::Sin(T * 17.0) * 0.5 + FMath::Sin(T * 7.3) * 0.4), 0.3 + 0.3 * FMath::Sin(T * 5.1)); }      // ses kapalıysa hece ritmi
	const FVector2f V = Shape[FMath::Clamp(FMath::RoundToInt(SpeakAt * 30.f), 0, Shape.Num() - 1)];
	return FVector2D(V.X * (1.f - 0.6f * V.Y), V.Y * FMath::Min(1.f, V.X * 3.f));
}

/** Konuşanın karşısındaki: sahnenin öteki kişisi. */
int32 UA9ShipTalkSubsystem::Listener() const
{
	for (const int32 Id : Now.Cast) { if (Id != SpeakerId) { return Id; } }
	return -1;
}

void UA9ShipTalkSubsystem::Finish()
{
	const FA9CrewFile* F = A9Crew::File();
	A9ShipTalk::Remember(A9ShipTalk::Life(), Now, F ? static_cast<float>(A9Crew::Day(*F)) : 0.f, Choice);
	if (F) { A9Crew::Changed(); }
	UE_LOG(LogA9Ship, Display, TEXT("[A9] SOHBET bitti: %s, yanit %d"), *Now.Key, Choice);
	Now = A9ShipTalk::FPick();
	Queue.Reset();
	Hush();
	// Sessizlik de konuşmanın parçası: çeyrek ile bir dakika arası.
	Gap = FMath::FRandRange(18.f, 70.f);
}

void UA9ShipTalkSubsystem::Tick(float DeltaTime)
{
	const UWorld* World = GetWorld();
	if (!World || !World->HasBegunPlay()) { return; }
	const float Dt = FMath::Min(DeltaTime, 0.1f) * Speed;
	SpeakLeft -= DeltaTime; SpeakAt += DeltaTime;
	Away += DeltaTime;
	if (Away > 1.f && !Where.IsEmpty()) { Where.Reset(); }
	if (Where.IsEmpty()) { if (Now.Scene) { Now = A9ShipTalk::FPick(); Queue.Reset(); bWaiting = false; Hush(); } Gap = FMath::Max(Gap, 8.f); return; }
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	if (Menu && Menu->IsMenuOpen()) { return; }
	// Telsiz ve görev sesi önce gelir: sohbet cümle arasında bekler, sonra sürer.
	const UA9TalkSubsystem* Radio = World->GetSubsystem<UA9TalkSubsystem>();
	if (Radio && Radio->IsSpeaking()) { LineLeft = FMath::Max(LineLeft, 0.8f); return; }
	if (!Now.Scene)
	{
		if (bAlarm) { Gap = FMath::Max(Gap, 14.f); return; }      // alarmda havadan sudan konuşulmaz
		Gap -= Dt;
		if (Gap > 0.f) { return; }
		Crew = A9ShipTalk::Aboard();
		Crew.RemoveAll([](const A9ShipTalk::FPerson& X) { return A9ShipTalk::Asleep().Contains(X.Id); });
		const FA9CrewFile* F = A9Crew::File();
		// Bazen konuşma yan odadadır: oyuncu yarısında içeri girer.
		FString Room = Where;
		if (Where == TEXT("deck") && FMath::FRand() < 0.25f) { Room = TEXT("galley"); }
		const A9ShipTalk::FPick P = A9ShipTalk::Choose(A9ShipTalk::Life(), Crew, Room, F ? static_cast<float>(A9Crew::Day(*F)) : 0.f, FMath::Rand());
		if (P.Scene) { Begin(P); } else { Gap = 90.f; }
		return;
	}
	if (bWaiting) { WaitLeft -= Dt; if (WaitLeft <= 0.f || !IsNear(Where, Scene)) { Answer(0); } return; }
	LineLeft -= Dt;
	if (LineLeft > 0.f) { return; }
	if (Queue.Num() > 0) { if (Job && !Job->bDone) { return; } Next(); return; }
	if (Now.Scene->HasChoice() && !bAsked && IsNear(Where, Scene)) { bAsked = bWaiting = true; WaitLeft = 14.f; return; }
	Finish();
}

FString UA9ShipTalkSubsystem::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	if (A == TEXT("cevap") && Args.Num() > 1) { Answer(FCString::Atoi(*Args[1])); }
	else if (A == TEXT("hiz") && Args.Num() > 1) { Speed = FMath::Clamp(FCString::Atof(*Args[1]), 0.1f, 50.f); }
	else if (A == TEXT("yer") && Args.Num() > 1) { At(Args[1] == TEXT("-") ? FString() : Args[1]); Away = -600.f; }
	else if (A == TEXT("sec") && Args.Num() > 1)
	{
		Crew = A9ShipTalk::Aboard();
		const A9ShipTalk::FScene* S = A9ShipTalk::Library().FindByPredicate([&](const A9ShipTalk::FScene& X) { return X.Id == Args[1]; });
		if (!S) { return TEXT("yok: ") + Args[1]; }
		A9ShipTalk::FPick P;
		P.Scene = S; P.Key = S->Id;
		FRandomStream R(FMath::Rand());
		for (const FString& W : S->Slots) { const TArray<A9ShipTalk::FWord>* List = A9ShipTalk::Words().Find(W); P.Words.Add(List && List->Num() ? R.RandRange(0, List->Num() - 1) : 0); }
		if (P.Words.Num()) { P.Key = FString::Printf(TEXT("%s#%d"), *S->Id, P.Words[0]); }
		const FA9ShipMoment* From = A9ShipTalk::Life().Moments.FindByPredicate([S](const FA9ShipMoment& M) { return M.Scene == S->After; });
		if (!Seats(*S, A9ShipTalk::Life(), Crew, From, R, P.Cast)) { return TEXT("kadro uymuyor: ") + Args[1]; }
		Hush();
		Begin(P);
	}
	else if (A == TEXT("liste")) { FString R; for (const A9ShipTalk::FScene& S : A9ShipTalk::Library()) { R += FString::Printf(TEXT(" %s[%s,%s]"), *S.Id, *S.Place, *S.Topic); } return R; }
	const FA9ShipLife& L = A9ShipTalk::Life();
	FString B;
	for (const FA9ShipBond& X : L.Bonds) { B += FString::Printf(TEXT(" %d-%d:%.1f"), X.A, X.B, X.Value); }
	return FString::Printf(TEXT("yer %s, simdi %s, sira %d, bekliyor %d, ara %.0f, anilar %d, baglar%s"), Where.IsEmpty() ? TEXT("-") : *Where, Now.Scene ? *Now.Key : TEXT("-"), Queue.Num(), bWaiting ? 1 : 0, Gap, L.Moments.Num(), *B);
}
