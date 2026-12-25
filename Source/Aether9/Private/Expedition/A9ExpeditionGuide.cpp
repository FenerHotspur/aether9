// A9ExpeditionGuide.cpp - seferin uçuş aşamalarında tuş rehberi. Yürüyüş ve yüzey kendi tuşlarını kendi bildirir (Rank 2).

#include "Expedition/A9ExpeditionController.h"

#include "Core/Aether9CVars.h"
#include "Gamepad/A9PadGuide.h"

void AA9ExpeditionController::GuideTips(const FString& Ask)
{
	if (bWalk || Phase == EA9ExPhase::Surface || Phase == EA9ExPhase::Landing || Phase == EA9ExPhase::EarthReturn || Phase == EA9ExPhase::Station) { return; }
	// Oyunun o an sorduğu iş: "ENTER: GO FOR LAUNCH" -> A
	FString Do;
	for (const TCHAR* Key : { TEXT("ENTER: "), TEXT("E: ") }) { if (Ask.StartsWith(Key)) { Do = Ask.Mid(FCString::Strlen(Key)); break; } }
	const bool bSteer = Phase == EA9ExPhase::Docking && !bAssist, bCoast = Phase == EA9ExPhase::Outbound || Phase == EA9ExPhase::Inbound;
	const bool bHold = Phase == EA9ExPhase::Ascent || Phase == EA9ExPhase::TransLunarBurn || Phase == EA9ExPhase::OrbitInsertion || Phase == EA9ExPhase::LunarAscent || Phase == EA9ExPhase::HomeBurn;
	const bool bSpeed = bCoast && Aether9CVars::IsSimpleMode();      // yolculuk hızı yalnız o kipte tetiklerdedir
	UA9PadGuide::Offer(this, TEXT("Flight"), {
		{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("Enter"), Do, true },
		{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), bSteer ? TEXT("Steer to the ship") : bHold ? TEXT("Hold the nose on the mark") : TEXT("") },
		{ { EKeys::Gamepad_RightTrigger, EKeys::Gamepad_LeftTrigger }, bSpeed ? TEXT("Up / Down") : TEXT("SHIFT / CTRL"), bSteer ? TEXT("Closer / slower") : bSpeed ? TEXT("Time faster / slower") : TEXT("") },
		{ { EKeys::Gamepad_DPad_Right }, TEXT("P"), Phase == EA9ExPhase::Docking ? (bAssist ? TEXT("Dock it yourself") : TEXT("Let the ship dock")) : TEXT("") },
		{ { EKeys::Gamepad_LeftThumbstick }, TEXT("SPACE"), Phase == EA9ExPhase::Docking ? TEXT("Hold: pass the time") : TEXT("") },
		{ { EKeys::Gamepad_DPad_Down }, TEXT("M"), Phase == EA9ExPhase::EarthOrbit && !Rec().bStation ? TEXT("Visit the station") : TEXT("") },
		{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
		{ { EKeys::Gamepad_DPad_Up }, TEXT("V"), bCinematic ? TEXT("Back to the cockpit") : TEXT("Outside view") } }, 1);
}
