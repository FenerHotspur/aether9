// A9ExpeditionCargo.h : sandık, palet ve forklift (A9ExpeditionCargo.cpp). Tünel ekseni, metre.
#pragma once

#include "CoreMinimal.h"

namespace A9Cargo
{
	/** Forkliftin o kareki hali: ön dingilin yeri, yönü, kolun isteği (+1 yukarı). */
	struct FForkIn { FVector At = FVector::ZeroVector; double Yaw = 0.0; float Lift = 0.f; double Speed = 0.0; };
	/** Yerdeki sandıklar yürüyene ve araca engeldir. */
	bool Hits(double X, double Y, double Grow);
	/** Taşınan yük buraya sığmaz mı. */
	bool Blocked(const FVector& At);
	/** Çatalın üstündeki sandık; -1 boş. */
	int32 Held();
	/** Yükün ortası, forkliftin ekseninde. */
	FVector Offset();
	/** Çatal bir paletin altına tam girmiş. */
	bool Ready();
	bool IsOpen(int32 Which);
	/** Vinç: kancanın tam altındaki sandık (kapağı kapalı, üstü boş); yoksa -1. */
	int32 Under(double X, double Y, double HookZ);
	/** Vincin tuttuğu sandığı yerleştirir; bGrounded: altına değdi mi. */
	void Hang(int32 Which, const FVector& Lid, bool& bGrounded);
	double LidOf(int32 Which);
	void LetGo(int32 Which);
}

namespace A9Weld
{
	bool Hits(double X, double Y, double Grow);
	bool Mended();                                                            // jeneratörün çeki oku kaynadı mı
}

namespace A9Chain
{
	bool Hits(double X, double Y, double Grow);
}

namespace A9Yard
{
	/** Jeneratör römorkunun kendi ekseninden (dingil sıfır, +X çeki oku) tünel eksenine. */
	FVector OnGen(const FVector& Local);
	double GenHeading();
	bool Towed();
	void Tow(bool bOn);
	/** Çekicinin kancasını izler. */
	void Follow(const FVector& Hook, double PullYaw, double Up, float Dt);
	/** Jeneratör ve variller yürüyene ve araca engeldir. */
	bool Hits(double X, double Y, double Grow);
}
