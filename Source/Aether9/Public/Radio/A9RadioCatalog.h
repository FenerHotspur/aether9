// A9RadioCatalog.h
// AETHER9 WORLD RADIO kataloğu. İki tür vardır:
//  - Yerel programlar: oyunla gelir, internet gerekmez, çalar.
//  - Dünya istasyonları: yalnız tanıtım kartı. Hiçbir yayıncıdan ticari oyunda kullanım izni alınmadı; bu yüzden yayın adresi
//    kodda yoktur ve oyun onları çalmaz. İzin gelirse bPermission ve yayın kaynağı eklenir (bkz. Documentation/VOICE_OF_EARTH_REPORT.md).
#pragma once

#include "CoreMinimal.h"

enum class EA9RadioKind : uint8
{
	Local,       // Aether9 müziği: gemideki bantlar
	Concert,     // kamu malı besteler, kendi yorumumuz: gemideki bantlar
	Period,      // 1969 programı (kurgusal), Dünya'dan gelir gibi: bağlantı ister
	World,       // gerçek istasyonun kartı
	Live,        // oyuncunun listesindeki internet yayını: Belgeler/Aether9/Radyo/istasyonlar.txt
	Files        // oyuncunun müzik klasörü: Belgeler/Aether9/Radyo/Muzik
};

struct FA9RadioTrack
{
	const TCHAR* Title;
	const TCHAR* Who;
	const TCHAR* Asset;
	/** Otomatik görev müziğinde kullanıldığı an. */
	const TCHAR* Moment;
};

struct FA9RadioStation
{
	const TCHAR* Id;
	const TCHAR* Name;
	const TCHAR* Country;
	const TCHAR* Band;           // kadranda görünen
	EA9RadioKind Kind;
	const TCHAR* About;
	const TCHAR* Site;
	TArray<FA9RadioTrack> Tracks;
	FString Stream;              // yalnız Live: oyuncunun yazdığı adres
};

namespace A9Radio
{
	AETHER9_API const TArray<FA9RadioStation>& Stations();
	/** Oyuncunun klasörü; yoksa açıklamalı boş bir listeyle kurulur. */
	AETHER9_API FString Folder();
	AETHER9_API bool HasLive();
	/** Listenin bir satırı: "Ad | adres | açıklama". # ile başlayan satır ve http olmayan adres alınmaz. */
	AETHER9_API bool ReadLine(const FString& Line, FString& Name, FString& Address, FString& About);
	AETHER9_API int32 Find(const FString& Id);
}
