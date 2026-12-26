// A9ExpeditionRooms.h : içine girilen odaların ekseni, öbür dosyalar için (A9ExpeditionIndoor.cpp).
#pragma once

#include "CoreMinimal.h"

namespace A9Rooms
{
	bool InShop();
	bool InComputer();
	bool InLab();
	bool InStation();
	bool InQuarters();
	bool InMission();
	/** Oda ekseninden (m) parçaların bağlı olduğu tünel bileşeninin eksenine (cm). */
	FVector RoomUe(const FVector& Local);
	/** Oda ekseninden tünel eksenine, metre (PutWalker için). */
	FVector ToTunnelOf(const FVector2D& Local);
	FVector2D ToRoom(double X, double Y);
}
