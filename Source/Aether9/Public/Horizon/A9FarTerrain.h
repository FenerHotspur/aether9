// A9FarTerrain.h
// Uzak yüzün arazisi: gerçek LROC NAC yükseklik modeli (NAC_DTM_CHANGE6, Apollo havzasının kıyısı, Güney Kutbu-Aitken içinde).
// Yakın yüzün 24 parçası gizlenir, yerlerine aynı yerleşimde 24 parça konur. Harita dosyası değişmez, geri dönüş anlıktır.
#pragma once

#include "CoreMinimal.h"

namespace A9FarTerrain
{
	/** Görev seçilince çağrılır; durum zaten istenen gibiyse bir şey yapmaz. */
	AETHER9_API void Set(UWorld* World, bool bFar);
	/** Uzak yüzde miyiz: Dünya gökte yoktur, yakın yüzün eski yerleri burada görünmez. */
	AETHER9_API bool IsFar(const UWorld* World);
}
