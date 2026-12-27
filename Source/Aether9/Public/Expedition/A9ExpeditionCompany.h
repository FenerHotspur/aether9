// A9ExpeditionCompany.h : şirketin tek kopyası ve hortumun sorduğu yerler (A9ExpeditionCompany.cpp, A9ExpeditionBowser.cpp).
#pragma once

#include "CoreMinimal.h"
#include "Expedition/A9MaySim.h"

namespace A9Company
{
	A9MayCo::FCompany& Now();
	/** Garajın içindeki dolum ağzı, tünel ekseninde. */
	FVector DepotCapAt(int32 Depot);
	/** Oyuncunun hortumu bu araçta mı açık (A9ExpeditionBowser.cpp)? */
	bool HoseOn(int32 Ride);
}
