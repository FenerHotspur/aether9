// A9Semiotic.h
// Aether9 işaret dilinin tek merkezi (sahibin kararı, 2026-12-24). Kurallar ve kaynaklar: Documentation/SEMIOTIC_STANDARD.md
// Durum rengi, şekli, sayısı ve sesi yalnız buradan alınır; hiçbir ekran kendi kehribarını ya da kırmızısını yazmaz.
// Renk tek başına anlam taşımaz: her durumun şekli ve işaret sayısı da vardır.
#pragma once

#include "CoreMinimal.h"

/** Bir sistemin durumu. Sıra önceliktir: büyük olan küçüğü örter. */
enum class EA9State : uint8
{
	Off,        // gri: kapalı ya da kullanılamıyor
	Neutral,    // beyaz: kimlik, açıklama
	Info,       // mavi: bilgi ve yön bulma
	Normal,     // yeşil: çalışıyor
	Caution,    // kehribar: dikkat, birazdan bir şey yap
	Critical    // kırmızı: şimdi yap
};

/** Oyuncunun dokunabildiği bir şeyin durumu (Apollo bayrakları: gri çalışıyor, çizgili kapalı, kırmızı bozuk). */
enum class EA9Control : uint8 { Active, Inactive, Locked, Damaged, Unavailable };

/** Seslerin anlamı. Toplam 10'un altında kalır; aynı ses iki anlama gelmez. */
enum class EA9Tone : uint8 { Warning, Caution, Done, Refused, Radio, Click };

namespace A9Semiotic
{
	AETHER9_API FColor Color(EA9State S);
	AETHER9_API FLinearColor Linear(EA9State S, float Alpha = 1.f);
	/** Yazılı ekranlarda durumun sayısı: dikkat bir, kritik üç işaret. Yoksa boş. */
	AETHER9_API const TCHAR* Mark(EA9State S);
	/** "! TOO FAST" gibi: işaret + metin. Metin boşsa boş döner. */
	AETHER9_API FString Say(EA9State S, const FString& Text);
	/** İngilizce ad; ekranda A9Language çevirir. */
	AETHER9_API const TCHAR* Name(EA9State S);
	AETHER9_API const TCHAR* Name(EA9Control C);
	AETHER9_API EA9State State(EA9Control C);
	/** Durumun şekli, -1..1 kutusunda kapalı çokgen: daire, halka, üçgen, sekizgen, eşkenar dörtgen, çizgi. Boyut ve ekran bağımsız. */
	AETHER9_API TArray<FVector2D> Shape(EA9State S);
	AETHER9_API const TCHAR* TonePath(EA9Tone T);
	AETHER9_API void Play(const UObject* Context, EA9Tone T, float Volume = 1.f);
	/** Renkler birbirinden ayrılıyor mu, şekiller ve sesler tek mi, renk körlüğünde parlaklık sırası bozuluyor mu. */
	AETHER9_API bool SelfTest(FString& Out);
}
