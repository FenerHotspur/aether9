// A9Garment.h
// Su soğutmalı iç giysi: ince hortumlardan geçen su bedenin ısısını sırt çantasındaki süblimatöre taşır. Dünyadan bağımsız kural; sınama: SelfTest.
// Dayanak: Apollo yüzey görevlerinde ölçülen iş 780-1200 Btu/saat (229-352 W, NASA TN D-7883); sırt çantasının en yüksek ısı atımı 2000 Btu/saat (585 W, Apollo News Reference).
// Basitleştirme: ezilen hortumun payı seçilmiştir (ölçümü yok); beden tek sıcaklıklı bir depodur (70 kg, 3,5 kJ/kg/°C). Bkz. REALISM_REGISTER.
#pragma once

#include "CoreMinimal.h"

struct AETHER9_API FA9Garment
{
	static constexpr float WalkW = 270.f;          // iş çarpanı 1: yürüyüş
	static constexpr float CapacityW = 585.f;      // sağlam giysi
	static constexpr float KjPerDegree = 245.f;    // 70 kg beden
	static constexpr float FallFold = 0.32f;       // bir düşüşün ezdiği pay
	static constexpr float SeatFoldPerHour = 0.05f; // gezici koltuğunda katlı duran kalça hortumu

	/** Bedende biriken ısı, kJ; 0 olağan. 245 kJ bir derecedir. */
	float StoredKj = 0.f;

	/** Akan su payı: katlanma 0 sağlam, 1 bütün ilmekler ezik. En kötüsünde bile yan ilmekler çalışır. */
	static float Flow(float Fold) { return 1.f - 0.6f * FMath::Clamp(Fold, 0.f, 1.f); }
	/** Dt oyun saniyesi, Scale elbise saatinin hızı. Dönüş: suyun gerçekten taşıdığı ısının işe oranı (0..1+). */
	float Step(float Dt, float Heat, float Fold, float Scale);
	/** Ateş: 0 olağan, 1 bir derece ısınmış beden. Hızlı nefes oksijeni en çok %30 artırır. */
	float Fever() const { return FMath::Clamp(StoredKj / KjPerDegree, 0.f, 1.f); }
	float OxygenLoad() const { return 1.f + 0.3f * Fever(); }

	static bool SelfTest(FString& Out);
};
