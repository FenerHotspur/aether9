// A9Codex.h
// Görev bilgi arşivi. Metin ve çizimler Content/Data/Codex/codex.txt dosyasındadır (Tools/a9_codex.py üretir ve denetler).
// Kendi ilerlemesini tutmaz: koşullar oyunun gerçek kayıtlarından okunur. Yalnız "hangi sayfanın kaç paragrafı okundu" personel dosyasında saklanır.
//
// Konsol: a9.Kodeks durum | hepsi 0|1 (yalnız test kaydı) | ac <kimlik> | bolum <A-G> | kaydir <adet>
#pragma once

#include "CoreMinimal.h"

enum class EA9CodexState : uint8 { Undiscovered, Available, Unlocked, Updated };
/** Bilginin türü: ekranda sözle ayrılır. */
enum class EA9CodexKind : uint8 { History, Science, Model, Fiction };

struct FA9CodexText { EA9CodexKind Kind; FString Text, Rule; };
struct FA9CodexEntry
{
	FString Id, Title, Line, Rule, How, Diagram, Live;
	int32 Chapter = 0;
	bool bOpen = false;
	TArray<FA9CodexText> Texts;
	TArray<TPair<FString, FString>> Specs;
	TArray<FString> Links, Sources;
};
/** Çizim komutu: L çizgi, D kesik, A ok, B kutu, F dolu, C daire/yay, E elips, T yazı, G gezegen, Z zaman çizgisi. Koordinatlar 900 x 562. */
struct FA9CodexMark { TCHAR Op = 0; TArray<float> N; FString Text, Live; };

namespace A9Codex
{
	constexpr int32 Chapters = 7;
	AETHER9_API const TCHAR* ChapterName(int32 C);
	AETHER9_API const TCHAR* KindName(EA9CodexKind K);
	AETHER9_API const TCHAR* StateName(EA9CodexState S);
	AETHER9_API const TArray<FA9CodexEntry>& All();
	AETHER9_API int32 Find(const FString& Id);
	AETHER9_API const TArray<FA9CodexMark>* Diagram(const FString& Name);

	/** Kayıtlardan toplanan gerçekler; ekran açılırken bir kez okunur. */
	AETHER9_API TMap<FString, float> Gather(const UWorld* World);
	AETHER9_API bool Meets(const FString& Rule, const TMap<FString, float>& Facts);
	AETHER9_API int32 KnownTexts(const FA9CodexEntry& E, const TMap<FString, float>& Facts);
	AETHER9_API EA9CodexState State(const FA9CodexEntry& E, const TMap<FString, float>& Facts);
	/** Yeni ya da büyümüş, daha okunmamış sayfa. */
	AETHER9_API bool IsNew(const FA9CodexEntry& E, const TMap<FString, float>& Facts);
	AETHER9_API int32 NewCount(const TMap<FString, float>& Facts);
	AETHER9_API void MarkRead(const FA9CodexEntry& E, const TMap<FString, float>& Facts);
	/** Oyunun o anki verisi: ad, değer. */
	AETHER9_API void Live(const FString& Block, const UWorld* World, TArray<TPair<FString, FString>>& Out);
	AETHER9_API bool SelfTest(FString& Out);
}
