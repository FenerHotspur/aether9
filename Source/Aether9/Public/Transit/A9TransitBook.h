// A9TransitBook.h
// Ulaşım ağının kuralları: hangi yol açık, ne tutar, yolculuk kayda nasıl geçer. Hesap A9Transit'tedir; uçuş ve sahne değişimi çağırana aittir.
#pragma once

#include "CoreMinimal.h"
#include "Transit/A9Transit.h"

struct FA9BaseRecord;

namespace A9TransitBook
{
	/** Yolculuk şekli. */
	enum EWay : int32 { Instant, Assisted, Faster, Manual, Cinematic, WayCount };
	AETHER9_API const TCHAR* WayName(int32 Way);
	AETHER9_API const TCHAR* WayText(int32 Way);

	/** İki komşu durak arasındaki parçanın sırası (0-4); yön fark etmez. */
	AETHER9_API int32 Edge(int32 From, int32 To);
	/** Boş = bu parça izinli; dolu = izni veren iş. */
	AETHER9_API FString Needs(const FA9BaseRecord& B, int32 EdgeIndex);
	/** Bütün yol için: boş = bu şekilde gidilebilir, dolu = eksik koşul. */
	AETHER9_API FString Blocked(const FA9BaseRecord& B, const A9Transit::FQuote& Q, int32 Way);

	/** Milyon; kolay seviyede yarısı. Yalnız anında yolculukta alınır: kendi uçan oyuncu gemisinin yakıtını zaten harcar. */
	AETHER9_API float Price(const A9Transit::FQuote& Q, bool bEasy);
	/** Anında yolculuk: ücreti düşer, üssün saatini ilerletir, deftere yazar. */
	AETHER9_API void Settle(FA9BaseRecord& B, const A9Transit::FAsk& A, const A9Transit::FQuote& Q, bool bEasy);
	/** Oyuncu bu parçayı kendi uçtu. */
	AETHER9_API void Flew(FA9BaseRecord& B, int32 From, int32 To);
	AETHER9_API bool SelfTest(FString& Out);
}
