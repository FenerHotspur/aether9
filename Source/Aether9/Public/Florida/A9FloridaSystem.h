// A9FloridaSystem.h : Florida haritalarında çalışan dünya sistemlerinin ortak atası. A9Walker.cpp uzay sistemlerini Florida'da kurmaz; bu atadan gelenler her zaman kurulur.
// (Elle tutulan liste iki kez unutuldu: önce ses sistemi, sonra görev, 28 Aralık 2026.)
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9FloridaSystem.generated.h"

UCLASS(Abstract)
class AETHER9_API UA9FloridaSystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()
};
