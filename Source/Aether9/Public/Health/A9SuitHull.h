// A9SuitHull.h
// Elbisenin sızdırmazlığı: vizör kademeleri, delik, kaçak ve yama. Dünyadan bağımsız kural; sınama: SelfTest.
// Dayanak: elbise 25,5 kPa saf oksijen (Apollo A7L). Delikten kaçış boğulmuş akıştır. Regülatör yettiği sürece basınç düşmez, oksijen hızla azalır.
// Basitleştirme: kademelerin hasar eşikleri ve delik çapları seçilmiştir (Apollo'nun polikarbonat kaskında böyle bir ölçüm yok). Bkz. REALISM_REGISTER.
#pragma once

#include "CoreMinimal.h"

enum class EA9Visor : uint8 { Intact, MicroCrack, StructuralCrack, SealCompromise, CriticalBreach };

struct AETHER9_API FA9SuitHull
{
	static constexpr float SuitKPa = 25.5f;
	static constexpr float MetabolicKgS = 2.5e-5f;       // saatte 0,09 kg oksijen: yürüyen insan
	static constexpr float PatchSeconds = 4.f;

	float Damage = 0.f;          // 0..1
	float HoleMm = 0.f;
	float KPa = SuitKPa;
	int32 Patches = 2;
	bool bPatched = false;
	FVector2D Where = FVector2D(0.62, 0.42);             // çatlağın camdaki yeri

	EA9Visor Stage() const;
	/** Düşüşün cama düşen payı, 0..0,5: tek düşme sağlam camı asla delemez. Speed m/s; Face: 0 elleriyle karşıladı, 1 yüzüstü. */
	static float Impact(float SpeedMs, float Face, bool bRock);
	/** Hasar ekler. MaxHoleMm: dönüş payı bırakan en büyük delik (SafeHole). Kademe değiştiyse true. */
	bool Hit(float Amount, float MaxHoleMm);
	/** Boğulmuş akış, kg/s: C A P sqrt(k/(R T)) ... saf oksijen, 290 K. */
	static float LeakKgS(float HoleMm, float KPa);
	/** Oksijen tüketimine eklenen kat: 1 = insanın kendi tüketimi kadar daha. */
	float Burn() const;
	/** Elde olan süre ve dönüş süresine göre adil en büyük delik: yama yapılmasa da dönülebilir (pay: 1,35). */
	static float SafeHole(double HaveSeconds, double NeedSeconds);
	bool CanPatch() const { return Stage() >= EA9Visor::SealCompromise && !bPatched && Patches > 0; }
	void Patch();
	/** Üste: yeni vizör, yeni yamalar. */
	void Repair() { *this = FA9SuitHull(); }
	void Step(float Dt);
	static const TCHAR* Name(EA9Visor V);
	static bool SelfTest(FString& Out);
};
