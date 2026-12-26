// A9ExpeditionRooms.h : içine girilen odaların ekseni, öbür dosyalar için (A9ExpeditionIndoor.cpp).
#pragma once

#include "CoreMinimal.h"

namespace A9Rooms
{
	bool InShop();
	bool InComputer();
	bool InLab();
	bool InQuarters();
	FVector2D ToRoom(double X, double Y);
}
