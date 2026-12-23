// Aether9CVars.h
// Oyuna özel konsol değişkenleri. Device Profile'lardan (Series X / Series S / PC)
// ayarlanır; kod bunları okuyarak maliyeti platforma göre ölçekler.
//
//   a9.ConvolutionBloom      0/1  Gövde kameralarında FFT (convolution) bloom kullanılsın mı?
//   a9.CRT.RefreshScale      0..1 CRT Render Target yenileme hızı çarpanı
//   a9.Cockpit.GaugeTickHz   Hz   Analog göstergelerin güncelleme hızı (0 = her kare)
//   a9.Cockpit.RealLights    0..2 Kokpitteki gerçek ışık bileşenleri: 0 = hiçbiri (yalnızca pişirilmiş
//                                 maske + emissive), 1 = yalnızca Light.Essential etiketliler, gölgesiz,
//                                 2 = hepsi (Lumen platformları)

#pragma once

#include "CoreMinimal.h"

namespace Aether9CVars
{
	AETHER9_API bool AllowConvolutionBloom();
	AETHER9_API float GetCRTRefreshScale();
	AETHER9_API float GetGaugeTickHz();
	AETHER9_API int32 GetCockpitRealLightLevel();
	/** Kolay mod (a9.Kolay, varsayilan 1): yonelim otomatik duz tutulur, Ay yercekimi yarim -> yavas, affedici inis. Fizik/fiziksel thread'den guvenli. */
	AETHER9_API bool IsEasyMode();
	/** Easy Drive: denge, gaz ve iniş bilgisayarda; çubuk yalnız nereye gidileceğini söyler. Fizik aynıdır. */
	AETHER9_API bool IsSimpleMode();
	/** 0 = Guided (yardımlı), 1 = Standard (gerçek fizik, arıza yok), 2 = Advanced (gerçek fizik + rastgele arıza ve seyir hatası). */
	AETHER9_API int32 GetRealism();
}
