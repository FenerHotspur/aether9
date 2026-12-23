// A9Language.h
// Oyun yazılarının dili: İngilizce, Danca, Türkçe. Anahtar İngilizce cümlenin kendisidir (gettext yöntemi); çeviriler Content/Data/Language/da.txt ve tr.txt.
// Neden Unreal'ın FText hattı değil: yazıların çoğu sayılarla anında kurulan FString'lerdir ve tuval / çizgi yazıyla çizilir; çizimden hemen önce çevrilir, dil oyunda anında değişir.
// Dosya satırı: İngilizce<TAB>çeviri. # = sayı (sırayla; #2 = ikinci sayı), * = araya giren ad (o da çevrilir). Başında ; olan satır açıklamadır.
#pragma once

#include "CoreMinimal.h"

enum class EA9Tongue : uint8;

namespace A9Language
{
	/** 0 İngilizce, 1 Danca, 2 Türkçe. */
	AETHER9_API int32 Interface();
	AETHER9_API int32 Subtitles();
	AETHER9_API void Set(bool bSubtitles, int32 Language);
	AETHER9_API void Step(bool bSubtitles, int32 Dir);
	AETHER9_API FString Label(bool bSubtitles);
	/** Dil değiştikçe artar: önbelleği olan ekranlar yeniden kurulur. */
	AETHER9_API int32 Version();
	/** Arayüz dilinde; çevirisi yoksa İngilizcesi döner. */
	AETHER9_API FString T(const FString& English);
	AETHER9_API FString In(const FString& English, int32 Language);
	/** Kokpitteki çizgi yazı tipi (TextRender) yalnız Latin-1 bilir: İ ı ğ ş yerine I i g s. */
	AETHER9_API FString Plain(const FString& S);
	AETHER9_API FString Upper(const FString& S, int32 Language);
	/** Çevirisi bulunamayan ve ekranda görülen yazılar (yalnız test kaydında tutulur). */
	AETHER9_API const TSet<FString>& Missing();
	AETHER9_API bool SelfTest(FString& Out);
}
