// A9Upscale.h - görüntü büyütme yöntemi: TAA (ölçülmüş varsayılan), TSR, AMD FSR (eklenti varsa).
#pragma once

#include "CoreMinimal.h"

namespace A9Upscale
{
	enum class EMode : uint8 { TAA = 0, TSR = 1, FSR = 2 };

	/** AMD FSR eklentisi yüklü, DirectX 12 çalışıyor ve eklenti kendini kapatmamış. */
	AETHER9_API bool IsFsrAvailable();
	/** Oyuncunun seçtiği yöntem. Kullanılamıyorsa TAA çalışır, seçim saklanır. */
	AETHER9_API EMode Wanted();
	AETHER9_API EMode Active();
	AETHER9_API void SetWanted(EMode Mode);
	/** Seçilebilir bir sonraki yöntem; FSR yoksa atlanır. */
	AETHER9_API EMode Next(EMode From, int32 Direction);
	AETHER9_API const TCHAR* Name(EMode Mode);

	/** Kalite düzeyinin (0-3) iç çözünürlük yüzdesi. */
	AETHER9_API float PercentFor(EMode Mode, int32 QualityStep);
	/** Yöntemi ve iç çözünürlüğü uygular. Kare üretimi her zaman kapalıdır. */
	AETHER9_API void Apply(int32 QualityStep);
	/** Ölçüm için: 0 = kalite düzeyinin yüzdesi. */
	AETHER9_API void ForcePercent(float Percent);
	AETHER9_API FString Describe();

	/** Ekran kartının kendi belleğine göre başlangıç düzeyi (0-3). Yalnız ilk açılışta kullanılır. */
	AETHER9_API int32 StepForMemory(double DedicatedGB, bool bIntegrated);
	AETHER9_API int32 SuggestStep();
	/** Uyarlanır çözünürlük (a9.Uyarlanir): motorun kendi dinamik çözünürlüğü; düzeyin yüzdesi üst sınırdır. */
	AETHER9_API void Refresh();
}
