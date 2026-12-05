// SpacecraftWarnings.h
// Uyarı kimlikleri. Alt sistemler, uyarı bileşeni ve uyarı paneli aynı adları kullanır.

#pragma once

#include "CoreMinimal.h"

namespace Aether9Warnings
{
	inline const FName MasterAlarm(TEXT("MASTER_ALARM"));
	inline const FName ProgramAlarm(TEXT("PROG_ALARM"));
	inline const FName LowFuel(TEXT("LOW_FUEL"));
	inline const FName RCSPressLow(TEXT("RCS_PRESS_LOW"));
	inline const FName GimbalLock(TEXT("GIMBAL_LOCK"));
	inline const FName Contact(TEXT("CONTACT"));
	inline const FName BatteryLow(TEXT("BATT_LOW"));
	inline const FName O2Low(TEXT("O2_LOW"));
	inline const FName HullTemp(TEXT("HULL_TEMP"));
	/** İnişte düşey hız güvenli sınırın altında (N69 R3, varsayılan -5 m/s). */
	inline const FName SinkRate(TEXT("SINK_RATE"));
	/** Bara A / B sigortası attı ya da jeneratör kaybı. */
	inline const FName BusAFail(TEXT("BUS_A_FAIL"));
	inline const FName BusBFail(TEXT("BUS_B_FAIL"));
	/** İniş motoru itkisi beklenenin altında (yanma odası basıncı). */
	inline const FName EngineThrust(TEXT("ENG_THRUST"));
	/** İniş radarı verisi geçersiz ya da makullük testinden geçmedi (DSKY ALT lambası). */
	inline const FName RadarData(TEXT("LR_DATA"));
}
