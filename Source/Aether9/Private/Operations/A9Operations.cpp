// A9Operations.cpp

#include "Operations/A9Operations.h"

#include "Moonbase/A9BaseSim.h"

bool A9Ops::bKeyboardBusy = false;

const TArray<FA9NavMission>& A9Ops::Missions()
{
	static const TArray<FA9NavMission> L = {
		{ TEXT("001"), TEXT("LUNAR TRANSFER"), TEXT("Plan a trip from Earth orbit to lunar orbit. Aim ahead of the Moon: it moves while the ship is on its way."),
			TEXT("In December 1968 Apollo 8 took the first crew to the Moon. The trip out took three days."),
			TEXT("Two-body paths. Lunar gravity counts only at arrival."), TEXT("LEADING THE TARGET"),
			TEXT("The Moon moves about 13 degrees along its orbit every day. A ship that aims at the Moon arrives at an empty place. So the ship leaves early and aims at the point where the Moon will be. A slower trip needs less fuel, and it needs a larger lead."), 40.f,
			{ { TEXT("TRIP TIME"), TEXT("DAYS"), 2.0, 5.0, 0.05, 4.0, 2 }, { TEXT("MOON AHEAD AT DEPARTURE"), TEXT("DEG"), 80.0, 160.0, 0.5, 100.0, 1 } },
			{ { TEXT("Speed in a round orbit 185 km above Earth"), TEXT("V = SQRT( 398600 / R )     R = 6378 + 185 KM"), TEXT("KM/S"), 1.0, -1 },
			  { TEXT("Lead angle: the ship sweeps %s deg while the Moon moves"), TEXT("LEAD = SWEEP - 13.176 * DAYS"), TEXT("DEG"), 0.8, 1 },
			  { TEXT("Fuel for the departure burn of %s km/s, ship 43000 kg, Isp 421 s"), TEXT("FUEL = M * ( EXP( 1000 * DV / ( ISP * 9.807 ) ) - 1 )"), TEXT("KG"), 2.0, -1 } } },
		{ TEXT("002"), TEXT("FIRST LUNAR CARGO"), TEXT("Load a lander for the base: at least 3000 kg of cargo, and enough fuel to stop at the surface."),
			TEXT("Konstantin Tsiolkovsky published the rocket equation in 1903. Every cargo plan since then has used it."),
			TEXT("Rocket equation, one stage. The descent needs 2.05 km/s from a 110 km orbit."), TEXT("THE ROCKET EQUATION"),
			TEXT("Fuel is heavy, and the engine must also carry the fuel that it has not burned yet. So each extra kilogram of cargo needs more than one kilogram of fuel. Only the ratio of the full mass to the empty mass counts."), 40.f,
			{ { TEXT("CARGO"), TEXT("KG"), 500.0, 8000.0, 100.0, 2000.0, 0 }, { TEXT("FUEL"), TEXT("KG"), 1000.0, 14000.0, 50.0, 3000.0, 0 } },
			{ { TEXT("Mass after the burn: the empty lander is 2600 kg"), TEXT("END = 2600 + CARGO"), TEXT("KG"), 0.5, -1 },
			  { TEXT("Mass ratio for 2.05 km/s with Isp 311 s"), TEXT("RATIO = EXP( 2050 / ( 311 * 9.807 ) )"), TEXT(""), 1.0, -1 },
			  { TEXT("Least fuel for this cargo"), TEXT("FUEL = END * ( RATIO - 1 )"), TEXT("KG"), 1.5, -1 } } },
		{ TEXT("003"), TEXT("LUNAR LANDING"), TEXT("The lander falls from 1500 m at 20 m/s. Choose where the engine starts and how hard it burns."),
			TEXT("Luna 9 made the first soft landing on the Moon in February 1966. It braked close to the surface."),
			TEXT("Straight fall, constant braking, 1.62 m/s2 of gravity."), TEXT("THE LATE BURN"),
			TEXT("Every second in the air costs fuel, because gravity pulls all the time. A late and strong burn saves fuel. A burn that starts too late does not stop the ship."), 40.f,
			{ { TEXT("ENGINE STARTS AT"), TEXT("M"), 200.0, 1500.0, 10.0, 1200.0, 0 }, { TEXT("THROTTLE"), TEXT("%"), 30.0, 100.0, 5.0, 70.0, 0 } },
			{ { TEXT("Net braking: full thrust gives 4.6 m/s2"), TEXT("NET = 4.6 * THROTTLE / 100 - 1.62"), TEXT("M/S2"), 1.0, -1 },
			  { TEXT("Lowest height to start the engine"), TEXT("H = ( 20^2 + 2 * 1.62 * 1500 ) / ( 2 * ( NET + 1.62 ) )"), TEXT("M"), 1.0, -1 },
			  { TEXT("Length of that burn"), TEXT("T = SQRT( 20^2 + 2 * 1.62 * ( 1500 - H ) ) / NET"), TEXT("S"), 2.0, -1 } } },
		{ TEXT("004"), TEXT("FAR SIDE EXPEDITION"), TEXT("Reach a research site at 27 S 163 E. Tilt the orbit so that it covers the site, then wait until the Moon turns the site under it."),
			TEXT("Chang'e 4 landed on the far side in January 2019. A relay satellite had to go there first."),
			TEXT("Round orbit at 110 km. The Moon turns once in 27.3 days."), TEXT("ORBIT TILT"),
			TEXT("An orbit reaches only as far north and south as its tilt. A new tilt is expensive, because the whole speed must change direction. Waiting costs no fuel: the Moon slowly turns under the orbit."), 50.f,
			{ { TEXT("ORBIT TILT"), TEXT("DEG"), 8.0, 90.0, 1.0, 20.0, 0 }, { TEXT("WAIT IN ORBIT"), TEXT("DAYS"), 0.0, 13.5, 0.25, 2.0, 2 } },
			{ { TEXT("Speed in a round orbit 110 km above the Moon"), TEXT("V = SQRT( 4902.8 / R )     R = 1737.4 + 110 KM"), TEXT("KM/S"), 1.0, -1 },
			  { TEXT("Burn to turn the orbit from 8 deg to your tilt"), TEXT("DV = 2 * V * SIN( ( TILT - 8 ) / 2 )"), TEXT("KM/S"), 2.0, -1 },
			  { TEXT("First pass: D = ASIN( TAN(27) / TAN(TILT) )"), TEXT("WAIT = ( 215 + D - 163 ) / 13.176     OR     ( 232 - D ) / 13.176, THE SMALLER ONE"), TEXT("DAYS"), 3.0, 1 } } },
		{ TEXT("005"), TEXT("EMERGENCY COURSE CORRECTION"), TEXT("The ship drifts sideways at 6.4 m/s. Choose the hour and the size of one correction burn."),
			TEXT("In April 1970 the crew of Apollo 13 corrected their course by hand. They used the edge of the Earth to aim."),
			TEXT("Straight-line drift over 73 hours. Tracking gets better with time (game rule)."), TEXT("EARLY OR EXACT"),
			TEXT("An early correction is small, but the error is not yet well measured. A late correction is exact, but it needs more fuel, because less time is left to close the gap."), 50.f,
			{ { TEXT("BURN AT HOUR"), TEXT("H"), 2.0, 70.0, 1.0, 40.0, 0 }, { TEXT("BURN SIZE"), TEXT("M/S"), 0.0, 60.0, 0.5, 6.5, 1 } },
			{ { TEXT("Miss at the Moon with no burn: 73 hours of drift"), TEXT("MISS = 6.4 * 73 * 3.6"), TEXT("KM"), 1.0, -1 },
			  { TEXT("Time left after your burn hour"), TEXT("LEFT = 73 - HOUR"), TEXT("H"), 0.5, -1 },
			  { TEXT("Burn that closes the gap in the time left"), TEXT("DV = 6.4 * 73 / LEFT"), TEXT("M/S"), 2.0, 1 } } },
		{ TEXT("006"), TEXT("BASE EXPANSION"), TEXT("Plan the flights that bring the next modules. Everything must fit, and the price must stay low."),
			TEXT("The International Space Station needed more than 40 assembly flights between 1998 and 2011."),
			TEXT("Masses, volumes and prices are those of your own cargo landers."), TEXT("LAUNCH LOGISTICS"),
			TEXT("A large lander costs less per kilogram, but only when it is full. A plan must respect mass, volume and the largest single piece. One heavy module can decide which lander is needed."), 50.f,
			{ { TEXT("COURIER, 500 KG"), TEXT(""), 0.0, 12.0, 1.0, 0.0, 0 }, { TEXT("HAULER, 4000 KG"), TEXT(""), 0.0, 8.0, 1.0, 2.0, 0 }, { TEXT("PERCHERON, 12000 KG"), TEXT(""), 0.0, 8.0, 1.0, 0.0, 0 } },
			{ { TEXT("Total mass of the modules on the list"), TEXT("ADD THE MASSES ON THE LEFT"), TEXT("KG"), 0.5, -1 },
			  { TEXT("Fewest Percheron flights by mass"), TEXT("N = TOTAL / 12000, ROUNDED UP"), TEXT(""), 0.1, -1 },
			  { TEXT("Price of your plan"), TEXT("PRICE = 40 * COURIER + 115 * HAULER + 230 * PERCHERON"), TEXT("M"), 0.5, -1 } } },
		{ TEXT("007"), TEXT("MARS TRANSFER WINDOW"), TEXT("Find a departure day and a trip time for Mars that the ship can fly. Departure up to 3.95 km/s, arrival up to 2.75 km/s."),
			TEXT("Curiosity left in November 2011 and Perseverance in July 2020. Good windows to Mars return about every 26 months."),
			TEXT("Real planet positions (JPL elements) and real transfer paths around the Sun."), TEXT("THE TRANSFER WINDOW"),
			TEXT("Walter Hohmann showed in 1925 that the cheapest path between two round orbits is half an ellipse that touches both. To Mars it takes about 259 days. Mars must be in the right place at the end, and that happens once in about 780 days."), 60.f,
			{ { TEXT("DEPARTURE, DAYS FROM TODAY"), TEXT("DAYS"), 0.0, 1600.0, 10.0, 200.0, 0 }, { TEXT("TRIP TIME"), TEXT("DAYS"), 120.0, 420.0, 10.0, 200.0, 0 } },
			{ { TEXT("Half an ellipse from Earth (1 AU) to Mars (1.5237 AU)"), TEXT("DAYS = 182.63 * ( ( 1 + 1.5237 ) / 2 )^1.5"), TEXT("DAYS"), 1.0, -1 },
			  { TEXT("Days between two windows: years of 365.26 and 686.98 days"), TEXT("S = 1 / ( 1 / 365.26 - 1 / 686.98 )"), TEXT("DAYS"), 1.0, -1 },
			  { TEXT("Departure burn: C3 is %s, round orbit 7.793 km/s"), TEXT("DV = SQRT( C3 + 2 * 7.793^2 ) - 7.793"), TEXT("KM/S"), 1.5, -1 } } },
		{ TEXT("008"), TEXT("MARS SUPPLY NETWORK"), TEXT("Send at least 25 t to Mars in every window. Use lunar oxygen, so that less must leave Earth."),
			TEXT("In 2021 a small device on Perseverance made oxygen from the air of Mars for the first time."),
			TEXT("Rocket equation, 2.1 km/s from lunar orbit. Oxygen rate and lift cost are game rules."), TEXT("FUEL FROM THE MOON"),
			TEXT("Most of the fuel mass is oxygen, and lunar soil is about 40 percent oxygen. Oxygen that is made on the Moon does not have to climb out of the deep gravity well of the Earth. This makes the Moon a harbour on the way to Mars."), 60.f,
			{ { TEXT("OXYGEN FROM THE MOON"), TEXT("%"), 0.0, 100.0, 5.0, 0.0, 0 }, { TEXT("CARGO TO MARS"), TEXT("T"), 5.0, 40.0, 1.0, 15.0, 0 } },
			{ { TEXT("Fuel: empty ship 22 t, 2.1 km/s, Isp 368 s"), TEXT("FUEL = ( 22 + CARGO ) * ( EXP( 2100 / ( 368 * 9.807 ) ) - 1 )"), TEXT("T"), 2.0, -1 },
			  { TEXT("Oxygen in it: 3.6 parts of oxygen to 1 part of methane"), TEXT("OXYGEN = FUEL * 3.6 / 4.6"), TEXT("T"), 2.0, -1 },
			  { TEXT("Days of work at 110 kg a day. Lifting it to orbit takes 2.6 times as much"), TEXT("DAYS = OXYGEN * SHARE / 100 * 2.6 * 1000 / 110"), TEXT("DAYS"), 2.0, -1 } } } };
	return L;
}

const A9Ops::FGame& A9Ops::Game(int32 M)
{
	static const FGame L[N] = {
		{ 1, false, TEXT("The Moon never stands still. Fire when it reaches the marked arc. Then the ship and the Moon meet."), TEXT("ENTER: FIRE") },
		{ 1, false, TEXT("Fuel flows into the lander. Close the valve when there is enough to land, and before it is too heavy for the rocket."), TEXT("ENTER: CLOSE THE VALVE") },
		{ 0, true, TEXT("The lander is falling. Start the engine at the right height. Too late: it hits the ground. Too early: the fuel runs out."), TEXT("ENTER: ENGINE ON") },
		{ 1, false, TEXT("The Moon turns slowly under the ship. Go down when the landing site lies under the orbit."), TEXT("ENTER: GO DOWN") },
		{ 1, false, TEXT("The ship drifts off its course. The engine pushes it back. Stop it when the path points at the Moon."), TEXT("ENTER: ENGINE OFF") },
		{ 1, false, TEXT("Send enough flights to carry every module, and none that fly empty."), TEXT("ENTER: SEND THEM") },
		{ 0, false, TEXT("Earth and Mars move around the Sun. Leave on a day when the ship can reach Mars and stop there."), TEXT("ENTER: LEAVE FOR MARS") },
		{ 0, false, TEXT("Fill the ship with oxygen from the Moon. Stop before you ask for more than the base can make."), TEXT("ENTER: CLOSE THE VALVE") } };
	return L[FMath::Clamp(M, 0, N - 1)];
}

bool A9Ops::GameWon(int32 M, int32 Grade) { return Grade >= (M == A9Nav::Expansion || M == A9Nav::MarsSupply ? 2 : 1); }

FString A9Ops::GameTrouble(int32 M, const A9Nav::FOut& R)
{
	if (R.Grade == 1 && M == A9Nav::Expansion) { return TEXT("EVERYTHING FITS, BUT YOU PAY FOR EMPTY FLIGHTS."); }
	if (R.Grade == 1 && M == A9Nav::MarsSupply) { return TEXT("TOO LITTLE. THE BASE CAN MAKE MORE OXYGEN THAN THAT."); }
	return Trouble(M, R);
}

bool A9Ops::SetUpGame(int32 M, const A9Nav::FWorld& W, double* X, double& Lo, double& Hi, double& From, double& To)
{
	const TArray<FA9NavInput>& In = Missions()[M].In;
	const int32 A = Game(M).Axis, B = A == 0 ? 1 : 0;
	const FA9NavInput& I = In[A];
	const int32 Steps = FMath::RoundToInt((I.Max - I.Min) / I.Step);
	double Best = -1.0;
	double T[3] = {};
	const bool bMars = M == A9Nav::MarsWindow && W.BestMarsTrip > 0.0;
	for (double Q = bMars ? W.BestMarsTrip : In[B].Min; Q <= (bMars ? W.BestMarsTrip : In[B].Max) + 1e-6; Q += In[B].Step)
	{
		for (double C = 0.0; C <= (In.Num() > 2 ? In[2].Max : 0.0) + 1e-6; C += 1.0)
		{
			T[B] = Q; T[2] = C;
			int32 Run = 0, Top = 0;
			for (int32 k = 0; k <= Steps + 1; ++k)
			{
				T[A] = I.Min + k * I.Step;
				const int32 G = k <= Steps ? A9Nav::Solve(M, T, W).Grade : 0;
				if (GameWon(M, G)) { ++Run; Top = FMath::Max(Top, G); continue; }
				// Önce kaçırılabilir bir pencere, sonra iyi not, sonra şeridin beşte birine yakın genişlik.
				const double Score = (Run <= Steps ? 10000.0 : 0.0) + (k <= Steps ? 3000.0 : 0.0) + Top * 1000.0 - 1000.0 * FMath::Abs(Run / (Steps + 1.0) - 0.2);
				if (Run > 0 && Score > Best) { Best = Score; X[B] = Q; X[2] = C; Hi = T[A] - I.Step; Lo = Hi - (Run - 1) * I.Step; }
				Run = 0; Top = 0;
			}
		}
	}
	if (Best < 0.0) { return false; }
	const double Span = FMath::Max(Hi - Lo, I.Step);
	From = FMath::Max(I.Min, Lo - 3.0 * Span);
	To = FMath::Min(I.Max, Hi + 3.0 * Span);
	X[A] = Game(M).bDown ? To : From;
	return true;
}

double A9Ops::Today(const FA9BaseRecord& B) { return A9Orbit::DaysFromDate(2029, 3, 1) + B.Hours / 24.0; }

FString A9Ops::DateText(double Days)
{
	static const TCHAR* const M[] = { TEXT("JAN"), TEXT("FEB"), TEXT("MAR"), TEXT("APR"), TEXT("MAY"), TEXT("JUN"), TEXT("JUL"), TEXT("AUG"), TEXT("SEP"), TEXT("OCT"), TEXT("NOV"), TEXT("DEC") };
	int Y, Mo, D;
	A9Orbit::DateFromDays(Days, Y, Mo, D);
	return FString::Printf(TEXT("%02d %s %d"), D, M[FMath::Clamp(Mo, 1, 12) - 1], Y);
}

A9Nav::FWorld A9Ops::World(const FA9BaseRecord& B)
{
	A9Nav::FWorld W;
	W.Today = Today(B);
	for (int32 i = 0; i < 3; ++i) { const FA9VehicleSpec& V = A9Base::Vehicles()[i]; W.CapKg[i] = V.Kg; W.CapM3[i] = V.M3; W.Price[i] = V.Cost; }
	// Önce gerçekten eksik modüller; üs tamamsa ikinci bir üssün listesi.
	for (int32 Pass = 0; Pass < 2 && W.Pieces < 3; ++Pass)
	{
		W.Pieces = 0;
		for (int32 i = 0; i < A9Base::N; ++i)
		{
			const FA9ItemSpec& X = A9Base::Items()[A9Base::Buildings()[i].Module];
			if (Pass == 0 && B.Buildings.IsValidIndex(i) && B.Buildings[i].State >= static_cast<uint8>(EA9BuildState::Fitted)) { continue; }
			W.Kg[W.Pieces] = X.Kg; W.M3[W.Pieces++] = X.M3;
		}
	}
	return W;
}

int32 A9Ops::Best(const FA9BaseRecord& B, int32 M)
{
	const FA9OpsRecord& O = B.Ops;
	return FMath::Max<int32>(O.Best.IsValidIndex(M) ? O.Best[M] : 0, O.BestFd.IsValidIndex(M) ? O.BestFd[M] : 0);
}

int32 A9Ops::DoneCount(const FA9BaseRecord& B) { int32 C = 0; for (int32 i = 0; i < N; ++i) { C += Best(B, i) > 0 ? 1 : 0; } return C; }

FString A9Ops::Locked(const FA9BaseRecord& B, int32 M)
{
	auto After = [&B](int32 Need) { return Best(B, Need) > 0 ? FString() : FString::Printf(TEXT("PLAN %s FIRST"), Missions()[Need].Code); };
	auto Works = [&B](EA9Building X) { return A9Base::Running(B, X) ? FString() : FString::Printf(TEXT("%s MUST RUN"), A9Base::Buildings()[static_cast<int32>(X)].Code); };
	auto Two = [](const FString& X, const FString& Y) { return X.IsEmpty() ? Y : X; };
	switch (M)
	{
	case 0: return FString();
	case 1: return After(0);
	case 2: return After(1);
	case 3: return Two(After(0), Works(EA9Building::Comms));
	case 4: return After(1);
	case 5: return Two(After(1), Works(EA9Building::Habitat));
	case 6: return Two(After(4), Works(EA9Building::Science));
	case 7: return Two(After(6), Works(EA9Building::Isru));
	default: return TEXT("-");
	}
}

int32 A9Ops::StageReady(const FA9BaseRecord& B)
{
	if (DoneCount(B) < 3 || !A9Base::Running(B, EA9Building::Power) || !A9Base::Running(B, EA9Building::Comms)) { return 1; }
	return 2;
}

const TCHAR* A9Ops::StageName(int32 S) { return S >= 2 ? TEXT("STAGE 02   EXPANDED WORKSTATION") : TEXT("STAGE 01   FIRST WORKSTATION"); }

FString A9Ops::NextStage(const FA9BaseRecord& B)
{
	if (B.Ops.Stage >= 2) { return TEXT("THIS ROOM HAS ALL THE EQUIPMENT THAT EXISTS TODAY"); }
	return FString::Printf(TEXT("NEXT EQUIPMENT:  PLANS %d/3   POWER-03 %s   COMMS-06 %s"), FMath::Min(3, DoneCount(B)), A9Base::Running(B, EA9Building::Power) ? TEXT("OK") : TEXT("--"), A9Base::Running(B, EA9Building::Comms) ? TEXT("OK") : TEXT("--"));
}

FString A9Ops::Trouble(int32 M, const A9Nav::FOut& R)
{
	const double* V = R.V;
	switch (M * 10 + R.Fail)
	{
	case 1: return TEXT("TOO SLOW. THE PATH DOES NOT REACH THE MOON.");
	case 2: return V[4] > 0.0 ? TEXT("THE MOON HAS ALREADY PASSED. USE A SMALLER LEAD.") : TEXT("YOU ARRIVE BEFORE THE MOON. USE A LARGER LEAD.");
	case 3: return TEXT("THE DEPARTURE BURN IS LARGER THAN THE STAGE CAN GIVE. TAKE MORE TIME.");
	case 4: return TEXT("YOU ARRIVE TOO FAST TO STOP. TAKE MORE TIME OR AIM BETTER.");
	case 11: return TEXT("OVER 14500 KG. THE LAUNCHER CANNOT LIFT IT.");
	case 12: return TEXT("THE FUEL ENDS BEFORE THE SURFACE.");
	case 13: return TEXT("IT LANDS, BUT THE BASE NEEDS AT LEAST 3000 KG.");
	case 21: return TEXT("THE ENGINE IS WEAKER THAN GRAVITY AT THIS THROTTLE.");
	case 22: return FString::Printf(TEXT("TOO LATE. IT HITS THE GROUND AT %.0f M/S."), V[3]);
	case 23: return TEXT("TOO EARLY. THE FUEL ENDS WHILE IT HOVERS.");
	case 31: return TEXT("THE ORBIT NEVER PASSES OVER 27 S. TILT IT MORE.");
	case 32: return TEXT("THIS TURN COSTS MORE THAN 1.0 KM/S.");
	case 33: return FString::Printf(TEXT("THE ORBIT PASSES %.0f KM AWAY FROM THE SITE."), V[3]);
	case 41: return TEXT("THE SMALL ENGINES HAVE ONLY 25 M/S.");
	case 42: return TEXT("THE COURSE IS NOT YET MEASURED WELL ENOUGH. WAIT A LITTLE.");
	case 43: return V[2] > R.Dv * 1000.0 ? TEXT("THE BURN IS TOO SMALL FOR THE TIME LEFT.") : TEXT("THE BURN IS TOO LARGE. THE SHIP CROSSES THE COURSE.");
	case 51: return FString::Printf(TEXT("%.0f MODULES STAY BEHIND."), V[1]);
	case 61: return TEXT("NO PATH FOR THESE DAYS.");
	case 62: return FString::Printf(TEXT("DEPARTURE NEEDS %.1f KM/S. EARTH AND MARS ARE BADLY PLACED."), V[0]);
	case 63: return FString::Printf(TEXT("YOU REACH MARS TOO FAST: %.1f KM/S TO STOP."), V[1]);
	case 71: return TEXT("THE BASE CANNOT MAKE THAT MUCH OXYGEN BEFORE THE NEXT WINDOW.");
	case 72: return TEXT("THE SETTLEMENT NEEDS AT LEAST 25 T IN EVERY WINDOW.");
	default: return FString();
	}
}

void A9Ops::Readout(int32 M, const double* X, const A9Nav::FOut& R, const A9Nav::FWorld& W, TArray<FA9NavLine>& Out)
{
	Out.Reset();
	const double* V = R.V;
	auto Add = [&Out](const TCHAR* Name, const FString& T, bool bGood, bool bBad = false) { Out.Add({ Name, T, bBad ? 2 : (bGood ? 1 : 0) }); };
	auto F = [](const TCHAR* Unit, double A, int32 Dec) { return FString::Printf(TEXT("%.*f %s"), Dec, A, Unit); };
	switch (M)
	{
	case 0:
		if (R.Fail == 1) { break; }
		Add(TEXT("LEAVE EARTH"), F(TEXT("KM/S"), V[0], 2), V[0] <= A9Nav::TliMax, V[0] > A9Nav::TliMax);
		Add(TEXT("STOP AT THE MOON"), F(TEXT("KM/S"), V[1], 2), V[1] + V[3] <= A9Nav::LoiMax, V[1] + V[3] > A9Nav::LoiMax);
		Add(TEXT("MISS DISTANCE"), F(TEXT("KM"), V[2], 0), V[2] < 6000.0, V[2] > 14000.0);
		Add(TEXT("FUEL FOR DEPARTURE"), F(TEXT("KG"), R.Prop, 0), false);
		Add(TEXT("SPARE SPEED"), F(TEXT("%"), V[7], 1), V[7] > 2.0, V[7] < 0.0);
		break;
	case 1:
		Add(TEXT("LAUNCH MASS"), F(TEXT("KG"), V[1], 0), V[1] <= A9Nav::LanderMax, V[1] > A9Nav::LanderMax);
		Add(TEXT("SPEED IN THE TANK"), F(TEXT("KM/S"), V[2], 2), V[2] >= A9Nav::DescentDv, V[2] < A9Nav::DescentDv);
		Add(TEXT("NEEDED"), F(TEXT("KM/S"), A9Nav::DescentDv, 2), false);
		Add(TEXT("RESERVE"), F(TEXT("%"), V[3], 1), V[3] >= 3.0, V[3] < 0.0);
		Add(TEXT("CARGO"), F(TEXT("KG"), X[0], 0), X[0] >= A9Nav::CargoLeast, X[0] < A9Nav::CargoLeast);
		break;
	case 2:
		Add(TEXT("SPEED AT ENGINE START"), F(TEXT("M/S"), V[0], 0), false);
		Add(TEXT("STOPS AT HEIGHT"), V[2] > 0.0 ? F(TEXT("M"), V[2], 0) : FString(TEXT("BELOW GROUND")), V[2] >= 8.0, V[2] < 0.0);
		Add(TEXT("SPEED AT THE GROUND"), F(TEXT("M/S"), V[3] > 0.0 ? V[3] : 1.0, 1), V[3] <= 3.0, V[3] > 3.0);
		Add(TEXT("FUEL BURNED"), F(TEXT("KG"), V[4], 0), V[4] < A9Nav::FuelKg, V[4] > A9Nav::FuelKg);
		Add(TEXT("FUEL LEFT"), F(TEXT("%"), FMath::Max(0.0, V[5]), 0), V[5] > 25.0, V[5] < 0.0);
		break;
	case 3:
		Add(TEXT("TURN BURN"), F(TEXT("KM/S"), V[1], 2), V[1] <= A9Nav::TurnMax, V[1] > A9Nav::TurnMax);
		Add(TEXT("ORBIT REACHES"), F(TEXT("DEG SOUTH"), X[0], 0), X[0] >= A9Nav::SiteLat, X[0] < A9Nav::SiteLat);
		if (R.Fail != 1) { Add(TEXT("PASS DISTANCE"), F(TEXT("KM"), V[3], 0), FMath::Abs(V[2]) < 1.7, FMath::Abs(V[2]) > 3.0); }
		Add(TEXT("WAIT"), F(TEXT("DAYS"), X[1], 2), X[1] < 9.0);
		break;
	case 4:
		Add(TEXT("TIME LEFT"), F(TEXT("H"), V[0], 0), false);
		Add(TEXT("MISS WITH NO BURN"), F(TEXT("KM"), V[1], 0), false);
		Add(TEXT("TRACKING ERROR"), F(TEXT("KM"), V[3], 0), V[3] < 40.0, V[3] > A9Nav::FixMiss);
		Add(TEXT("MISS AFTER THE BURN"), F(TEXT("KM"), V[4], 0), V[4] <= A9Nav::FixMiss, V[4] > A9Nav::FixMiss);
		Add(TEXT("BURN"), F(TEXT("M/S"), X[1], 1), X[1] <= A9Nav::FixMax, X[1] > A9Nav::FixMax);
		break;
	case 5:
		Add(TEXT("MODULES"), FString::Printf(TEXT("%d, %.0f KG"), W.Pieces, V[0]), false);
		Add(TEXT("LEFT BEHIND"), F(TEXT(""), V[1], 0), V[1] < 0.5, V[1] > 0.5);
		Add(TEXT("LIFT ORDERED"), F(TEXT("KG"), V[5], 0), false);
		Add(TEXT("FLIGHTS"), F(TEXT(""), V[4], 0), false);
		Add(TEXT("PRICE"), F(TEXT("M"), V[2], 0), V[1] < 0.5 && V[2] <= V[3] * 1.2);
		break;
	case 6:
		Add(TEXT("LEAVE ON"), DateText(W.Today + X[0]), false);
		Add(TEXT("ARRIVE ON"), DateText(W.Today + X[0] + X[1]), false);
		if (R.Fail == 1) { break; }
		Add(TEXT("LEAVE EARTH"), F(TEXT("KM/S"), V[0], 2), V[0] <= A9Nav::MarsOutMax, V[0] > A9Nav::MarsOutMax);
		Add(TEXT("STOP AT MARS"), F(TEXT("KM/S"), V[1], 2), V[1] <= A9Nav::MarsInMax, V[1] > A9Nav::MarsInMax);
		Add(TEXT("TOGETHER"), F(TEXT("KM/S"), V[3], 2), R.Grade > 0);
		break;
	case 7:
		Add(TEXT("FUEL NEEDED"), F(TEXT("T"), V[0], 1), false);
		Add(TEXT("LUNAR OXYGEN TO DIG"), F(TEXT("T"), V[2], 1), V[2] <= V[3], V[2] > V[3]);
		Add(TEXT("THE BASE CAN MAKE"), F(TEXT("T"), V[3], 1), false);
		Add(TEXT("LEAVES EARTH"), F(TEXT("T"), V[4], 1), false);
		Add(TEXT("EARTH TONS PER CARGO TON"), F(TEXT(""), V[5], 2), V[5] < 1.6);
		break;
	default: break;
	}
}

float A9Ops::Commit(FA9BaseRecord& B, int32 M, int32 Mode, const double* X, const A9Nav::FOut& R)
{
	FA9OpsRecord& O = B.Ops;
	++O.Tries;
	if (R.Grade <= 0 || M < 0 || M >= N) { return 0.f; }
	const bool bFirst = Best(B, M) == 0;
	O.Best.SetNumZeroed(N);
	O.BestFd.SetNumZeroed(N);
	TArray<uint8>& L = Mode ? O.BestFd : O.Best;
	const bool bFirstFd = Mode && L[M] == 0;
	L[M] = FMath::Max<uint8>(L[M], static_cast<uint8>(R.Grade));
	O.Ideas |= 1 << M;
	FA9NavPlan P;
	P.Mission = static_cast<uint8>(M); P.Mode = static_cast<uint8>(Mode); P.Grade = static_cast<uint8>(R.Grade);
	P.X0 = static_cast<float>(X[0]); P.X1 = static_cast<float>(X[1]); P.X2 = static_cast<float>(X[2]);
	P.Days = static_cast<float>(R.Days); P.Dv = static_cast<float>(R.Dv); P.Prop = static_cast<float>(R.Prop); P.AtHours = static_cast<float>(B.Hours);
	O.Log.Add(P);
	if (O.Log.Num() > 60) { O.Log.RemoveAt(0); }
	// Ay rotası gerçek kargo uçuşlarının rotası olur.
	if (M == 0) { O.CargoDays = static_cast<float>(X[0]); }
	const float Pay = (bFirst ? Missions()[M].Reward : 0.f) + (bFirstFd ? 20.f : 0.f);
	B.Budget += Pay;
	B.Log.Add(FString::Printf(TEXT("Plan %s filed: %s%s"), Missions()[M].Code, *FString(Missions()[M].Title).ToLower(), Pay > 0.f ? *FString::Printf(TEXT(", %.0f M"), Pay) : TEXT("")));
	return Pay;
}

float A9Ops::CargoHours(const FA9BaseRecord& B) { return B.Ops.CargoDays > 1.f ? B.Ops.CargoDays * 24.f : 74.f; }

float A9Ops::CargoExtra(const FA9BaseRecord& B)
{
	if (B.Ops.CargoDays <= 1.f) { return 0.f; }
	const A9Orbit::FMoonTrip T = A9Orbit::MoonTrip(FMath::Min<double>(B.Ops.CargoDays, 4.97)), S = A9Orbit::MoonTrip(74.0 / 24.0);
	return static_cast<float>(FMath::RoundToInt((T.Total - S.Total) * 80.0));
}

bool A9Ops::SelfTest(FString& OutText)
{
	// Her görev Explorer kipinde kazanılabilir; Flight Dynamics yanıtları da kendi ipucuyla bulunur; kilitler çözülür; ödül bir kez ödenir.
	FA9BaseRecord B;
	A9Base::Init(B);
	int32 Won = 0, Asked = 0, Games = 0;
	bool bOk = Missions().Num() == N && !Locked(B, 1).IsEmpty() && Locked(B, 0).IsEmpty();
	for (int32 M = 0; M < N; ++M)
	{
		const FA9NavMission& S = Missions()[M];
		A9Nav::FWorld W = World(B);
		A9Nav::Prepare(W, M);
		A9Nav::FOut Top;
		double TopX[3] = {};
		const double C1 = S.In.Num() > 2 ? S.In[2].Max : 0.0;
		for (double A = S.In[0].Min; A <= S.In[0].Max + 1e-6 && Top.Grade < 3; A += S.In[0].Step) { for (double D = S.In[1].Min; D <= S.In[1].Max + 1e-6 && Top.Grade < 3; D += S.In[1].Step) { for (double C = 0.0; C <= C1; C += 1.0) { const double X[3] = { A, D, C }; const A9Nav::FOut R = A9Nav::Solve(M, X, W); if (R.Grade > Top.Grade) { Top = R; FMemory::Memcpy(TopX, X, sizeof(X)); } } } }
		double Gx[3] = {}, Lo = 0.0, Hi = 0.0, From = 0.0, To = 0.0;
		if (SetUpGame(M, W, Gx, Lo, Hi, From, To)) { Gx[Game(M).Axis] = Lo; const bool bLo = GameWon(M, A9Nav::Solve(M, Gx, W).Grade); Gx[Game(M).Axis] = Hi; const bool bHi = GameWon(M, A9Nav::Solve(M, Gx, W).Grade); Games += bLo && bHi && (From < Lo - 1e-6 || To > Hi + 1e-6) ? 1 : 0; }
		TArray<FA9NavLine> Lines;
		Readout(M, TopX, Top, W, Lines);
		double Right[3] = {};
		Asked += A9Nav::Answers(M, TopX, W, Right);
		const float Before = B.Budget, Pay = Commit(B, M, 0, TopX, Top), Again = Commit(B, M, 0, TopX, Top);
		const bool bWon = Top.Grade == 3 && Lines.Num() >= 4 && Pay == S.Reward && Again == 0.f && FMath::IsNearlyEqual(B.Budget, Before + Pay, 0.01f);
		Won += bWon ? 1 : 0;
	}
	double Calc = 0.0;
	bOk = bOk && Won == N && Games == N && Asked >= 22 && DoneCount(B) == N && B.Ops.Ideas == (1 << N) - 1 && CargoHours(B) > 40.f && A9Orbit::Calculate(TEXT("sqrt(398600/6563)"), Calc) && FMath::IsNearlyEqual(Calc, 7.793, 0.002);
	OutText = FString::Printf(TEXT("%d / %d görev kazanıldı, %d zamanlama oyunu, %d soru, kargo rotası %.0f saat, hesap makinesi %.3f"), Won, N, Games, Asked, CargoHours(B), Calc);
	return bOk;
}
