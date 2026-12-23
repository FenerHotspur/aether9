// Aether9CVars.cpp

#include "Core/Aether9CVars.h"

#include "HAL/IConsoleManager.h"

static TAutoConsoleVariable<int32> CVarA9ConvolutionBloom(
	TEXT("a9.ConvolutionBloom"),
	1,
	TEXT("Gövde kameralarında convolution (FFT) bloom: 0 = kapalı (standart bloom + güneş çizgisi sprite'ı), 1 = açık."),
	ECVF_Scalability);

static TAutoConsoleVariable<float> CVarA9CRTRefreshScale(
	TEXT("a9.CRT.RefreshScale"),
	1.f,
	TEXT("Kokpit CRT ekranlarının Render Target yenileme hızı çarpanı (0.25..1)."),
	ECVF_Scalability);

static TAutoConsoleVariable<float> CVarA9GaugeTickHz(
	TEXT("a9.Cockpit.GaugeTickHz"),
	30.f,
	TEXT("Analog göstergelerin güncelleme hızı (Hz). 0 = her kare."),
	ECVF_Scalability);

static TAutoConsoleVariable<int32> CVarA9CockpitRealLights(
	TEXT("a9.Cockpit.RealLights"),
	2,
	TEXT("Kokpitteki gerçek ışık bileşenleri: 0 = hiçbiri (pişirilmiş maske + emissive), 1 = yalnızca Light.Essential etiketliler (gölgesiz), 2 = hepsi."),
	ECVF_Scalability);

static TAutoConsoleVariable<int32> CVarA9Kolay(
	TEXT("a9.Kolay"),
	2,
	TEXT("2 = Easy Drive (bilgisayar uçurur, oyuncu yön verir). Kolay mod: 1 = arac kendini duz tutar (cubuk serbestken) ve yercekimi yarim (yavas inis), 0 = gercek simulasyon. Komut satiri: -ExecCmds=\"a9.Kolay 0\"."),
	ECVF_Default);

static TAutoConsoleVariable<int32> CVarA9Random(
	TEXT("a9.RastgeleAriza"),
	1,
	TEXT("a9.Kolay 0 iken: 1 = Advanced (rastgele arıza, seyir hatası), 0 = Standard (arızasız gerçek fizik)."),
	ECVF_Default);

namespace Aether9CVars
{
	int32 GetRealism()
	{
		return IsEasyMode() ? 0 : (CVarA9Random.GetValueOnGameThread() != 0 ? 2 : 1);
	}

	bool IsSimpleMode()
	{
		return CVarA9Kolay.GetValueOnAnyThread() == 2;
	}

	bool IsEasyMode()
	{
		return CVarA9Kolay.GetValueOnAnyThread() != 0;
	}

	bool AllowConvolutionBloom()
	{
		return CVarA9ConvolutionBloom.GetValueOnGameThread() != 0;
	}

	float GetCRTRefreshScale()
	{
		return FMath::Clamp(CVarA9CRTRefreshScale.GetValueOnGameThread(), 0.1f, 1.f);
	}

	float GetGaugeTickHz()
	{
		return FMath::Max(CVarA9GaugeTickHz.GetValueOnGameThread(), 0.f);
	}

	int32 GetCockpitRealLightLevel()
	{
		return FMath::Clamp(CVarA9CockpitRealLights.GetValueOnGameThread(), 0, 2);
	}
}
