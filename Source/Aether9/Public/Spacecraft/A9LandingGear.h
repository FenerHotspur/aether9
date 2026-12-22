// A9LandingGear.h
// İniş takımı geometrisi: ayak tabanlarının gerçek yeri, zemine oturma ve ölçüm.
#pragma once

#include "CoreMinimal.h"

class ASpacecraftActor;

namespace A9LandingGear
{
	/** Ayak tabanı merkezleri, araç yerelinde (cm). Bacak ağlarından okunur; bulunamazsa 0 döner. */
	AETHER9_API int32 Pads(const ASpacecraftActor* Craft, FVector (&Out)[4]);

	/** Her tabanın altındaki zemine uzaklığı (cm; eksi = gömülü). Dönüş: ölçülen taban sayısı. */
	AETHER9_API int32 Gaps(const ASpacecraftActor* Craft, double (&Out)[4]);

	/** Aracı bulunduğu yerde, dört ayağı görünen zemine değecek eğim ve yükseklikte oturtur. Zaten oturuyorsa dokunmaz. true = taşındı. */
	AETHER9_API bool Settle(ASpacecraftActor* Craft, bool bForce = false);
}
