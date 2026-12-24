// A9Slosh.h - kaptaki sıvının yüzeyi: gerçek çalkantı sıklığıyla sallanan tek kip. Dünyadan bağımsız, sınanabilir.
// Dik silindirde ilk yanal kip: w^2 = (g * 1.841 / R) * tanh(1.841 * H / R)  (Lamb, Hydrodynamics; NASA SP-106).
// Sadeleştirme: yüzey düz kalır, yalnız eğilir; sönüm katsayısı (0.06) ayarlanmış bir değerdir, ölçülmüş değil.
#pragma once

#include "CoreMinimal.h"

struct AETHER9_API FA9Slosh
{
	FVector Up = FVector::UpVector;       // yüzeyin dikmesi, dünya
	FVector Spin = FVector::ZeroVector;   // rad/s
	double Level = 0.0;                   // yüzeyin kaptaki yüksekliği, cm
	double Spilled = 0.0;                 // dökülen yükseklik, cm

	/** Çalkantının açısal hızı, rad/s. G: cm/s², R ve H: cm. */
	static double Omega(double G, double R, double H);
	/** Felt: kaptaki sıvının duyduğu ivme (yerçekimi eksi kabın ivmesi), cm/s². Axis: kabın ekseni. Rim: ağız yüksekliği. */
	void Step(const FVector& Felt, const FVector& Axis, double R, double H, double Rim, double Dt);
	static bool SelfTest(FString& Out);
};
