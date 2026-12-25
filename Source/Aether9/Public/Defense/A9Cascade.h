// A9Cascade.h
// CASCADE-09, "37 dakika" (sahibin 25 Aralık 2026 tarihli görevi): alçak yörüngede enkaz ve güneş fırtınası. Yalnız kurallar. Belge: Documentation/CASCADE_09.md
#pragma once

#include "CoreMinimal.h"

namespace A9Cascade
{
	constexpr double EarthMu = 3.986e14, EarthR = 6.378e6;
	/** Yörünge dönme hızı, rad/s. */
	AETHER9_API double Turn(double AltitudeKm);
	/** İleri yönde Dv m/s itkiden T saniye sonra ilk yörüngeye göre yer, km: X ileri, Y yukarı (Clohessy-Wiltshire). */
	AETHER9_API FVector2D Shift(double AltitudeKm, double Dv, double T);
	/** Bulutun içinden geçerken en az bir parçanın çarpma olasılığı: yüzey yoğunluğu (parça/m2) ile kesit. */
	AETHER9_API double HitChance(double PerM2, double AreaM2);
	/** Kaçıştan sonra yoğunluk: çan eğrisi, bulutun yarıçapı km. */
	AETHER9_API double Thin(double PerM2, double MissKm, double CloudKm);
	/** Hava direnciyle günde kaybedilen yükseklik, km. Storm: yoğunluk katı. */
	AETHER9_API double DropPerDay(double AltitudeKm, double KgPerM2, double Storm);
	/** Yörüngeden dönüşte giriş açısı, derece: yavaşlama Dv ile 120 km'de. */
	AETHER9_API double EntryAngle(double AltitudeKm, double DeorbitDv);
	/** Güneş fırtınasında istasyonun içinde kan yapıcı organ dozunun hızı, mGy-Eq/saat. Behind: yakıt depolarına ne kadar yaslanıldı, 0..1; TankKg: depoda kalan. */
	AETHER9_API double StormRate(double TankKg, double Behind);
	AETHER9_API bool SelfTest(FString& Out);
}
