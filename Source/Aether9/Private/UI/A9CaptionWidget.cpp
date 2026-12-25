// A9CaptionWidget.cpp

#include "UI/A9CaptionWidget.h"


namespace
{
	struct FA9CaptionRow { const TCHAR* Line; const TCHAR* Text; bool bCrew; };

	// Kaynak: Tools/a9_telsiz_uret.py (seslerin metni). Biri değişirse öteki de değişmeli.
	const FA9CaptionRow Captions[] = {
		{ TEXT("OrbitGo"), TEXT("Aether 9, Houston. You are go for descent. Throttle up to full, and hold it."), false },
		{ TEXT("OrbitHalf"), TEXT("Nine, Houston. Halfway through the burn. Looking good from here."), false },
		{ TEXT("P63"), TEXT("Aether 9, you are go to continue powered descent. Use the throttle to hold your rate."), false },
		{ TEXT("Fast"), TEXT("Nine, you're coming down too fast. Give her more throttle."), false },
		{ TEXT("Slow"), TEXT("Nine, you're slowing down early. Ease the throttle back."), false },
		{ TEXT("Alarm"), TEXT("We see your 1202. We are go on that alarm. Press reset, and keep flying."), false },
		{ TEXT("P64"), TEXT("Nine, you're through high gate. Start slowing her down."), false },
		{ TEXT("P66"), TEXT("The computer has your throttle now. Keep her level, and kill the drift."), false },
		{ TEXT("Drift"), TEXT("Watch your drift, nine."), false },
		{ TEXT("Alt100"), TEXT("One hundred meters. Looking good."), false },
		{ TEXT("Alt50"), TEXT("Fifty meters. Nice and easy."), false },
		{ TEXT("Alt20"), TEXT("Twenty meters. You should be seeing some dust."), false },
		{ TEXT("Fuel60"), TEXT("Sixty seconds of fuel."), false },
		{ TEXT("Fuel30"), TEXT("Thirty seconds."), false },
		{ TEXT("FuelOut"), TEXT("Nine, your tanks are dry! Hold her level and brace!"), false },
		{ TEXT("Contact"), TEXT("Contact light. Engine stop."), true },
		{ TEXT("Soft"), TEXT("Copy, we have you down, Aether 9. That was a beautiful landing."), false },
		{ TEXT("Hard"), TEXT("Copy, we have you down, nine. That was a hard one. Check your landing gear."), false },
		{ TEXT("Crash"), TEXT("Aether 9, Houston. Aether 9, do you read? Nine, Houston, please respond."), false },
		{ TEXT("ER_Coast"), TEXT("Aether 9, Houston. You are on the corridor. Entry angle, six point five degrees."), false },
		{ TEXT("ER_Sep"), TEXT("Nine, Houston. You are go for service module separation."), false },
		{ TEXT("ER_SepCrew"), TEXT("Separation. She's away clean."), true },
		{ TEXT("ER_Align"), TEXT("Turn her around, nine. Heat shield forward."), false },
		{ TEXT("ER_Interface"), TEXT("Entry interface in thirty seconds. We'll lose you in the blackout. See you on the other side."), false },
		{ TEXT("ER_Blackout"), TEXT("Aether 9, Houston. Standing by."), false },
		{ TEXT("ER_Reacquire"), TEXT("Aether 9, Houston, we have your signal! How do you read?"), false },
		{ TEXT("ER_ReadCrew"), TEXT("Loud and clear, Houston. That was quite a ride."), true },
		{ TEXT("ER_HighG"), TEXT("Watch your load, nine. Roll her lift up."), false },
		{ TEXT("ER_Skip"), TEXT("Nine, you're climbing out. Roll her lift down, now!"), false },
		{ TEXT("ER_Drogue"), TEXT("Drogues are out. Good drogues."), false },
		{ TEXT("ER_DrogueCall"), TEXT("Nine, you are clear for drogues. Deploy."), false },
		{ TEXT("ER_Mains"), TEXT("Three good mains, nine. Beautiful."), false },
		{ TEXT("ER_MainsCrew"), TEXT("Mains are out. Reefed. Waiting on full."), true },
		{ TEXT("ER_Ocean"), TEXT("Five hundred feet. Stand by for splashdown."), false },
		{ TEXT("ER_Splash"), TEXT("Splashdown! Aether 9 is home."), false },
		{ TEXT("ER_Collar"), TEXT("Swimmers are in the water. Collar is going on."), false },
		{ TEXT("ER_Heli"), TEXT("Aether 9, this is Recovery One. We have you in sight."), false },
		{ TEXT("ER_Home"), TEXT("Welcome home, Aether 9."), false },
		{ TEXT("ER_Lost"), TEXT("Aether 9, Houston. Aether 9, Houston. Comm check, over."), false },
		// Kaynak: Tools/a9_ex_telsiz_uret.py
		{ TEXT("EX_Welcome"), TEXT("Good morning, Aether 9. Weather is clear, and the vehicle is ready. Let's wake her up."), false },
		{ TEXT("EX_PreCrew"), TEXT("Copy, Houston. Starting the checklist."), true },
		{ TEXT("EX_Checks"), TEXT("Your board is green, nine. All stations report go for launch."), false },
		{ TEXT("EX_Count"), TEXT("Ten. Nine. Eight. Ignition sequence start. Six. Five. Four. Three. Two. One. Zero. Lift off! We have a lift off."), false },
		{ TEXT("EX_Tower"), TEXT("Tower clear. Houston has you, nine."), false },
		{ TEXT("EX_MaxQ"), TEXT("Coming up on maximum pressure. She'll shake a little."), false },
		{ TEXT("EX_Stage1"), TEXT("First stage is spent. Stand by for staging."), false },
		{ TEXT("EX_StageCrew"), TEXT("Good staging. Second stage is lit."), true },
		{ TEXT("EX_Stage2"), TEXT("Second stage away. Third stage looks good."), false },
		{ TEXT("EX_Pitch"), TEXT("Nine, you're off the line. Follow the arrow."), false },
		{ TEXT("EX_Orbit"), TEXT("Shutdown. Aether 9, you are in orbit."), false },
		{ TEXT("EX_OrbitCrew"), TEXT("Roger, Houston. The view is something else."), true },
		{ TEXT("EX_TliGo"), TEXT("Aether 9, Houston. You are go for the Moon."), false },
		{ TEXT("EX_TliBurn"), TEXT("Ignition confirmed. Thrust is good."), false },
		{ TEXT("EX_TliCut"), TEXT("Good burn, nine. You are on your way to the Moon."), false },
		{ TEXT("CS_Warn"), TEXT("Meridian, Houston. The storm has thickened the upper air, and a cloud of debris is not where we thought. It crosses your orbit in thirty seven minutes. We say one in nine hundred. Your own radar will know better before we do. Decide early."), false },
		{ TEXT("CS_Upset"), TEXT("Your star cameras are blind and the attitude computer has restarted. Do not trust its zero until you have seen the horizon yourself."), false },
		{ TEXT("CS_Five"), TEXT("Five minutes. Whatever you have done, it is done."), false },
		{ TEXT("CS_Clear"), TEXT("That was the last of it. Meridian, you are whole. It comes round again in ninety three minutes, thinner and wider."), false },
		{ TEXT("CS_Hit"), TEXT("You are losing propellant. Close the tank valves at the panel. Go."), false },
		{ TEXT("CS_Wrong"), TEXT("Meridian, your orbit moved the wrong way. Look at the horizon and try again."), false },
		{ TEXT("CS_Back"), TEXT("Second pass is behind you. Get some sleep, Meridian."), false },
		{ TEXT("HE_Sent"), TEXT("Orders received. It will do what you wrote, and nothing else. We will hear from it in forty hours."), false },
		{ TEXT("RK_Launch"), TEXT("They are away. Almost six hundred kilograms of metal and a camera each, and nothing inside that explodes."), false },
		{ TEXT("RK_Strike"), TEXT("Contact. The picture stopped in the middle of a stone. That is exactly what we wanted."), false },
		{ TEXT("RK_Clear"), TEXT("It has gone by, and it missed the gap. Nobody down there will ever know its name. Well done."), false },
		{ TEXT("RK_Back"), TEXT("It went through. Not today, and not this year. But it is coming back, and now we know it better."), false },
		{ TEXT("PS_Safe"), TEXT("The wave has passed. Every window on the north side is gone, and nobody was standing behind one. Whoever pulled that handle: thank you."), false },
		{ TEXT("PS_Late"), TEXT("The wave has passed. The siren came late. Nine people are cut by glass, all of them will be fine. It would have been many more."), false },
		{ TEXT("PS_Hurt"), TEXT("The wave has passed. Thirty one people are cut by glass. They had gone to the windows to look at the light."), false },
		{ TEXT("PS_False"), TEXT("Pad, that is the alarm. We see nothing wrong down there. Let go of the handle, please."), false },
		{ TEXT("CK_Go"), TEXT("Lander is away. It weighs less than a letter down there. Do not hurry it."), false },
		{ TEXT("CK_Bounce"), TEXT("It touched, and it is rising again. There is nothing to do now but wait."), false },
		{ TEXT("CK_Lift"), TEXT("The drill did not go in. The lander went up."), false },
		{ TEXT("CK_DownSun"), TEXT("It has stopped. There is sun on the cells. We are standing on a comet."), false },
		{ TEXT("CK_DownDark"), TEXT("It has stopped, in the shadow of the cliff. What is in the battery is all there is. Choose well."), false },
		{ TEXT("CK_Home"), TEXT("We have all of it. Good night, little one."), false },
		{ TEXT("SL_Start"), TEXT("The probe slid down that slope and went silent. The Sun has never reached the place it lies in. We can hear you only while you can see a mast that sees us. Go carefully."), false },
		{ TEXT("SL_Link"), TEXT("Good, there you are. Faint, but clear."), false },
		{ TEXT("SL_Key"), TEXT("The key is on its way. The clamps should open now."), false },
		{ TEXT("SL_Heavy"), TEXT("That is a heavy load for the last slope. It is your decision."), false },
		{ TEXT("SL_Sun"), TEXT("and if you can hear any of this, keep driving. You are almost. Wait. There you are. There you are!"), false },
		{ TEXT("SL_Home"), TEXT("The log is complete. It slid for nine minutes, and it kept writing the whole way down."), false },
		{ TEXT("SL_Walk"), TEXT("Leave the rover. Follow your masts, they are still blinking. We will fetch it another day."), false },
		{ TEXT("PS_Flash"), TEXT("Halcyon Control to everyone outside. That was an air burst. You have seen the light. The sound is still coming. Get down, and stay away from glass."), false },
		{ TEXT("PS_Ten"), TEXT("Ten seconds. Hold on to something."), false },
		{ TEXT("PS_Clear"), TEXT("The wave has passed. Everyone call in. Slowly, one at a time."), false },
		{ TEXT("EX_BusTrip"), TEXT("Nine, we show main bus B off line. Reset the breaker when you can."), false },
		{ TEXT("EX_BusOk"), TEXT("Bus B is back. Nice work."), false },
		{ TEXT("EX_BusGround"), TEXT("We reset bus B from the ground, nine. Watch your batteries."), false },
		{ TEXT("EX_Mcc"), TEXT("Nine, your path is off by a hair. We need a small correction burn."), false },
		{ TEXT("EX_MccOk"), TEXT("That's it. You are right down the middle."), false },
		{ TEXT("EX_LoiGo"), TEXT("You are go for lunar orbit. You'll burn behind the Moon, out of contact. See you on the other side."), false },
		{ TEXT("EX_LoiCrew"), TEXT("Ignition. We're on our own now."), true },
		{ TEXT("EX_LoiOk"), TEXT("Aether 9, Houston. We have your signal. Good orbit!"), false },
		{ TEXT("EX_Undock"), TEXT("You are go for undocking, nine. The Moon is yours."), false },
		{ TEXT("EX_Eva"), TEXT("Nine, you're go for the surface. Watch your footing on the ladder."), false },
		{ TEXT("EX_EvaCrew"), TEXT("I'm on the surface. It's fine powder. My boots leave clear prints."), true },
		{ TEXT("EX_Sample"), TEXT("Good sample. The geologists are smiling."), false },
		{ TEXT("EX_Station"), TEXT("We have a signal from your station. All instruments are talking."), false },
		{ TEXT("EX_Seismo"), TEXT("Seismometer is live. We can see your footsteps on the trace."), false },
		{ TEXT("EX_Flag"), TEXT("We see it, nine. That's a fine picture."), false },
		{ TEXT("EX_Inspect"), TEXT("Copy your inspection. The lander looks healthy from here."), false },
		{ TEXT("EX_Oxygen"), TEXT("Nine, watch your oxygen. Start back to the lander."), false },
		{ TEXT("EX_OxygenLow"), TEXT("Oxygen is critical, nine. Get inside now!"), false },
		{ TEXT("EX_EvaDone"), TEXT("Hatch closed. Good work out there."), false },
		{ TEXT("EX_AscentGo"), TEXT("You are go for lift off from the Moon."), false },
		{ TEXT("EX_AscentCrew"), TEXT("Engine arm. Ascent. Proceed. We're off!"), true },
		{ TEXT("EX_AscentOk"), TEXT("Shutdown. You are in orbit, nine. The command ship is waiting."), false },
		{ TEXT("EX_Range"), TEXT("Closing nicely. Keep her slow and centered."), false },
		{ TEXT("EX_Fast"), TEXT("Too fast, nine. Slow down."), false },
		{ TEXT("EX_Docked"), TEXT("Capture! Good docking. Welcome back aboard."), false },
		{ TEXT("EX_TeiGo"), TEXT("Aether 9, you are go for the burn that brings you home."), false },
		{ TEXT("EX_TeiOk"), TEXT("Good burn. You are coming home, nine."), false },
		{ TEXT("EX_Vent"), TEXT("Nine, venting has pushed you off the corridor. Trim your entry angle."), false },
		{ TEXT("EX_VentOk"), TEXT("Entry angle looks good. The corridor is yours."), false },
		{ TEXT("EX_CommCrew"), TEXT("Houston, you're breaking up. Houston, do you read?"), true },
		{ TEXT("EX_CommOk"), TEXT("There you are, nine. We lost you for a while. Reading you loud and clear."), false },
		{ TEXT("IS_Go"), TEXT("Aether nine, Houston. Meridian has a port open for you."), false },
		{ TEXT("IS_Range"), TEXT("Meridian has you in sight, nine. Come in slow, on the center line."), false },
		{ TEXT("IS_Docked"), TEXT("Latches are closed. Welcome to Meridian Station."), false },
		{ TEXT("DH_Los"), TEXT("Nine, you go behind the Moon in ten seconds. We will be listening on the relay. Good luck."), false },
		{ TEXT("DH_Relay"), TEXT("Relay is away. It sees you, and it sees us."), false },
		{ TEXT("DH_Link"), TEXT("Aether nine, Houston, through the relay. We hear you. Welcome to the far side."), false },
		{ TEXT("DH_Beat"), TEXT("Nine, your seismometer shows a knock. Every forty one seconds. We don't know what it is."), false },
		{ TEXT("DH_Second"), TEXT("Two stations now. One more, and we can place it."), false },
		{ TEXT("DH_Fix"), TEXT("Three stations. We have a position. It's close to you, nine."), false },
		{ TEXT("DH_Source"), TEXT("It's the rock itself. The Sun warms the edge, the cold part holds, and it cracks. It has done that for ages."), false },
		{ TEXT("DH_Core"), TEXT("That core goes back to the first days of the Moon. Handle it with care."), false },
		{ TEXT("DH_Pack"), TEXT("You can't lift all of it. Choose what matters most."), false },
		{ TEXT("DH_Leave"), TEXT("Boxes are sealed. You are go to leave the far side, nine."), false },
		{ TEXT("DH_Earthrise"), TEXT("There you are! The whole room is standing."), false },
		{ TEXT("IS_Welcome"), TEXT("Come on in, nine. Propellant is through the orange door. Three of your crates are waiting in the middle."), false },
		{ TEXT("IS_Pump"), TEXT("Valves open. Pumps are running."), false },
		{ TEXT("IS_Full"), TEXT("Transfer complete. Your tank is sealed."), false },
		{ TEXT("IS_Stowed"), TEXT("That is the last crate. The crew thanks you, nine."), false },
		{ TEXT("IS_Grown"), TEXT("That delivery lets us expand. Look outside when you leave."), false },
		{ TEXT("IS_EarthCrew"), TEXT("You can see the whole coast from here."), true },
		{ TEXT("IS_Undock"), TEXT("You are clear of the port, nine. Safe trip to the Moon."), false },
		{ TEXT("MB_Order"), TEXT("Copy your order, nine. The crew at the pad is loading it now."), false },
		{ TEXT("MB_Cargo"), TEXT("Cargo lander on final approach. Look up, nine."), false },
		{ TEXT("MB_Down"), TEXT("Touchdown. Your cargo is on the Moon."), false },
		{ TEXT("MB_Lost"), TEXT("We lost the cargo lander, nine. We will build another one."), false },
		{ TEXT("MB_Robots"), TEXT("Printer, digger and carrier are awake. They know their jobs."), true },
		{ TEXT("MB_Staked"), TEXT("Stakes are in. The printer can start."), true },
		{ TEXT("MB_Shell"), TEXT("The last layer is down. That wall was dust a few days ago."), true },
		{ TEXT("MB_Works"), TEXT("We see it working from here, nine. Well done."), false },
		{ TEXT("MB_Leak"), TEXT("Pressure is dropping in one of your buildings. Check the door seal."), false },
		{ TEXT("MB_Phase1"), TEXT("You have an outpost, nine. Somebody can live there now."), false },
		{ TEXT("MB_Phase2"), TEXT("Garage, stores, oxygen, laboratory. That is a research base."), false },
		{ TEXT("MB_Phase3"), TEXT("Ten buildings, all working. Nobody has to come home early any more."), false },
		{ TEXT("EX_QuietGround"), TEXT("We see you down safely, nine. Nothing on the flight plan for a minute. Look around."), false },
		{ TEXT("EX_QuietCrew"), TEXT("It's so quiet here. I can see the whole Earth."), true },
		{ TEXT("EX_RoverOut"), TEXT("The rover is down and open. All four wheels look good."), true },
		{ TEXT("EX_OldSite"), TEXT("Nine, one of our old landing sites is close to you. Your tracks should still be there."), false },
		{ TEXT("EX_FindScout"), TEXT("Scout three. Nobody has touched it since it landed. Read us the last page of the log."), false },
		{ TEXT("EX_FindZarya"), TEXT("That is not one of ours, nine. Krasnograd never told anyone about it."), false },
		{ TEXT("EX_FindMirror"), TEXT("Thank you, nine. The laser station already sees a stronger return."), false },
		{ TEXT("EX_FindQuake"), TEXT("Three years of tape. The geologists here are cheering, nine."), false },
		{ TEXT("EX_FindWreck"), TEXT("Poor Scout one. Bring the recorder home, nine."), false },
		{ TEXT("EX_FindPlaque"), TEXT("We read you, nine. A few people in this room built that lander."), false },
		{ TEXT("EX_FindRover"), TEXT("So that is where they left it. They walked for two hours, nine. Both of them made it."), false },
		{ TEXT("EX_Lost"), TEXT("Aether 9, Houston. We've lost your data. Nine, please respond."), false },
	};
}

bool UA9CaptionWidget::Row(FName Line, FString& Who, FString& Text)
{
	for (const FA9CaptionRow& R : Captions)
	{
		if (Line != R.Line) { continue; }
		// Kurtarma helikopteri kendi adıyla konuşur; yanlışlıkla Houston yazıyordu.
		Who = Line == TEXT("ER_Heli") ? TEXT("RECOVERY ONE") : (R.bCrew ? TEXT("CREW") : TEXT("HOUSTON"));
		Text = R.Text;
		return true;
	}
	return false;
}

FString UA9CaptionWidget::TextFor(FName Line)
{
	FString Who, Text;
	return Row(Line, Who, Text) ? Who + TEXT(":  ") + Text : FString();
}

TArray<FName> UA9CaptionWidget::All()
{
	TArray<FName> R;
	for (const FA9CaptionRow& X : Captions) { R.Add(X.Line); }
	return R;
}
