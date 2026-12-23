// A9NavProblem.h
// Sekiz görev hesabı: girdiler -> sonuç ve not. Yazı ve ekran bilmez; motor dışında sınanır (Tools/a9_oc_gorev_test.cpp).
#pragma once

#include "Operations/A9OrbitMath.h"

namespace A9Nav
{
	enum EProblem { Transfer, FirstCargo, Landing, FarSide, Correction, Expansion, MarsWindow, MarsSupply, ProblemCount };

	/** Dünyadan gelen sayılar: tarih ve taşınacak modüller. */
	struct FWorld
	{
		double Today = 0.0;                     // J2000'den gün
		int Pieces = 0;
		double Kg[16] = {}, M3[16] = {};        // taşınacak modüller
		double CapKg[3] = { 500, 4000, 12000 }, CapM3[3] = { 3, 30, 80 }, Price[3] = { 40, 115, 230 };
		double BestCost = -1.0;                 // Prepare doldurur
		double BestMars = -1.0, BestMarsDay = 0.0, BestMarsTrip = 0.0;
	};
	/** Pahalı en iyi değerler (bir kez). */
	AETHER9_API void Prepare(FWorld& W, int Problem);

	struct FOut
	{
		int Grade = 0;                          // 0 olmaz, 1 yeter, 2 iyi, 3 çok iyi
		int Fail = 0;                           // sorunun sırası; yazısı A9Operations.cpp içinde
		double V[10] = {};                      // göstergeler, sırası soruna göre
		double Days = 0.0, Dv = 0.0, Prop = 0.0;
	};
	AETHER9_API FOut Solve(int Problem, const double* X, const FWorld& W);

	/** Uçuş Dinamiği kipinin soruları: doğru yanıtlar (en çok 3). */
	AETHER9_API int Answers(int Problem, const double* X, const FWorld& W, double* Out);

	// Araç ve görev sabitleri: ekranda da aynı sayılar yazılır.
	constexpr double ShipKg = 43000.0, TliIsp = 421.0, TliMax = 3.22, LoiMax = 1.02;
	constexpr double LanderDry = 2600.0, LanderIsp = 311.0, DescentDv = 2.05, CargoLeast = 3000.0, LanderMax = 14500.0;
	constexpr double DropH = 1500.0, DropV = 20.0, FullAcc = 4.6, FuelRate = 11.0, FuelKg = 760.0;
	constexpr double SiteLat = 27.0, SiteLon = 163.0, FirstTilt = 8.0, FirstNode = 215.0, TurnMax = 1.0, LunarKm = 110.0;
	constexpr double SideMs = 6.4, CoastH = 73.0, FixMax = 25.0, FixMiss = 60.0;
	constexpr double MarsOutMax = 3.95, MarsInMax = 2.75;
	constexpr double DepotDry = 22.0, DepotIsp = 368.0, DepotDv = 2.1, LoxPart = 3.6 / 4.6, LoxKgDay = 110.0, LiftCost = 2.6, WindowDays = 780.0, SupplyLeast = 25.0;
	AETHER9_API double LunarDegPerDay();
	/** Uçakların taşıyamadığı parça sayısı; Used: yük, kg. */
	AETHER9_API int LeftBehind(const FWorld& W, const int* Ships);
}
