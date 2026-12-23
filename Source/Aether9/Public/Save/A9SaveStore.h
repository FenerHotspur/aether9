// A9SaveStore.h
// Tek kayıt katmanı. Uçuş günlüğü, Ay hafızası (üs, istasyon, programlar), sefer ve iniş tarihi aynı kapıdan yazılır ve okunur.
//
//  - Her kariyerin her bölümü ayrı dosyadır ve üç kopya halinde döner (A/B/C): yeni kayıt hep en eskinin üstüne yazılır,
//    son iki sağlam kayıt yerinde kalır. Yarım kalan bir yazma onları bozamaz.
//  - Dosya başlığı şema numarası, sıra, zaman, oyun sürümü ve bütün içeriğin CRC'sini taşır.
//  - Yazma arka planda ve sıralıdır; her yazmanın ardından dosya geri okunup karşılaştırılır.
//  - Okunamayan ya da daha yeni bir sürümden gelen dosyanın üstüne asla yazılmaz.
//  - Eski (v18 ve öncesi) dosyalar ilk okumada içeri alınır; asılları silinmez.
#pragma once

#include "CoreMinimal.h"
#include "Templates/SubclassOf.h"

class USaveGame;

enum class EA9SaveCat : uint8 { Career, Moon, Expedition, History, Meta, Count };

enum class EA9SaveState : uint8
{
	Empty,       // hiç kayıt yok ya da silinmiş
	Ok,
	Recovered,   // en yeni kopya bozuk, bir önceki sağlam kopya okundu
	Damaged,     // dosya var, hiçbiri okunamıyor
	Newer        // daha yeni bir oyun sürümünün kaydı
};

struct FA9SaveResult
{
	EA9SaveCat Cat = EA9SaveCat::Career;
	int32 Campaign = 0;
	bool bOk = false;
	double Ms = 0.0;
	int32 Bytes = 0;
};

namespace A9Save
{
	constexpr int32 Campaigns = 5, Copies = 3;
	/** İçerik şeması. 1 = v18 ve öncesinin başlıksız dosyaları. */
	constexpr int32 Schema = 2;

	/** 1..Campaigns. */
	AETHER9_API int32 Active();
	/** Bekleyenleri yazar, bellekteki nesneleri bırakır, kariyeri değiştirir. Yalnız uçuş yokken çağrılır. */
	AETHER9_API void SetActive(int32 Campaign);
	/** Test uçuşları oyuncunun dosyalarına karışmaz (-A9TestKayit ya da a9.TestPilot). */
	AETHER9_API bool IsTest();

	/** Etkin kariyerin bölümü; yoksa boş nesne. Aynı nesne bellekte tutulur: değiştir, sonra Touch. */
	AETHER9_API USaveGame* Get(EA9SaveCat Cat);
	/** Kayıt içeriği var mı (silinmiş ve boş sayılmaz). */
	AETHER9_API bool Has(EA9SaveCat Cat);
	/** Değişti: kısa süre içinde yazılır. Aynı andaki çağrılar tek yazmada birleşir, değişmeyen içerik yazılmaz. */
	AETHER9_API void Touch(EA9SaveCat Cat);
	/** Bölümü boşaltır (biten sefer). Önceki kopyalar durur. */
	AETHER9_API void Clear(EA9SaveCat Cat);
	/** Bellektekini bırakır; sonraki erişim diskten okur. */
	AETHER9_API void Reread();
	/** Bekleyen her şeyi yazar ve bitmesini bekler. Yazma hatası yoksa true. */
	AETHER9_API bool Flush();

	/** Başka bir kariyerin bölümünü belleğe almadan okur; nesne döner ya da nullptr. */
	AETHER9_API USaveGame* Peek(int32 Campaign, EA9SaveCat Cat, EA9SaveState& OutState);
	/** Bütün bölümlerin en kötü durumu. */
	AETHER9_API EA9SaveState StateOf(int32 Campaign);
	AETHER9_API bool Delete(int32 Campaign);
	/** Boş yuvaya kopyalar. Dolu yuvaya yazmaz. */
	AETHER9_API bool Copy(int32 From, int32 To);
	/** Bir önceki sağlam kopyaya döner: silinmiş kariyer geri gelir. */
	AETHER9_API bool RestorePrevious(int32 Campaign);
	AETHER9_API bool HasPrevious(int32 Campaign);
	/** Okunamayan bölümleri "Damaged" adıyla kenara alır; sağlam bölümlere dokunmaz. */
	AETHER9_API int32 SetAside(int32 Campaign);

	/** Oyun iş parçacığında, her yazma bitince. */
	DECLARE_MULTICAST_DELEGATE_OneParam(FOnWritten, const FA9SaveResult&);
	AETHER9_API FOnWritten& OnWritten();
	/** Oyun örneği kapanırken: yaz, bırak. */
	AETHER9_API void Shutdown();
	AETHER9_API bool SelfTest(FString& OutText);
}
