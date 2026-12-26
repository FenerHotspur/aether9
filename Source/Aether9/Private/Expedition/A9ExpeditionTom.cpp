// A9ExpeditionTom.cpp - seferde yaşanan anları Thomas'a haber verir. Söyleyip söylememeye A9TomVoice karar verir (bir kez, sessiz bir anda).

#include "Expedition/A9ExpeditionController.h"

#include "Components/AudioComponent.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Player/A9Fall.h"
#include "Talk/A9TomVoice.h"

void AA9ExpeditionController::TickTom(float Dt)
{
	TickConnie(Dt);
	TomNext -= Dt;
	if (TomNext > 0.f) { return; }
	TomNext = 0.25f;
	auto Say = [this](const TCHAR* Key) { UA9TomVoice::Say(this, FName(Key)); };

	if (Tunnel && bWalk && LiftSide < -1)
	{
		const FVector Me = bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
		const bool bTrail = A9Base::InTrail(Me.X, Me.Y), bSilo = A9Base::InSilo(Me.X, Me.Y);
		if (bTrail)
		{
			const double Along = A9Base::TrailAlong(Me.X, Me.Y);
			if (Along > 3925.0) { Say(TEXT("lagoon")); }
			if (!bBike && SquirrelNow.SizeSquared() > 1.0 && FVector::Dist2D(SquirrelNow, Me) < 6.0) { Say(TEXT("squirrel")); }
		}
		else if (bSilo) { if (SiloAll > 0.98f) { Say(TEXT("silolamps")); if (A9Base::SiloHigh() < 2.0 && FVector2D::Distance(FVector2D(Me.X, Me.Y), FVector2D(-190.0, 150.0)) < 3.2) { Say(TEXT("siloecho")); } } else if (SiloPower < 0.f) { Say(TEXT("silodark")); } }
		else if (bSeated) { if (SeatFor > 7.f) { Say(TEXT("lake")); } }
		else if (WalkRoom() == A9Acoustics::ERoom::Hangar) { if (FVector2D::Distance(FVector2D(Me.X, Me.Y), FVector2D(118.7, 32.8)) < 3.4 && WalkTime > 8.f) { Say(TEXT("engine")); } }
		else if (Me.X < -52.4) { if (WalkTime > 25.0) { Say(TEXT("chairs")); } }
		else if (Me.X < -36.0 && Me.X > -51.0) { Say(TEXT("corridor")); }
		else if (Me.X < -8.0 && Me.X > -34.0) { Say(TEXT("tunnel")); }
		// Hava ve karanlık: yalnız açıkta, yürürken.
		if (!bSilo && Me.X > 1.0 && !bDriving && !bSeated && WalkRoom() == A9Acoustics::ERoom::None)
		{
			if (RainLoop && RainLoop->VolumeMultiplier > 0.12f && !bSnow) { Say(TEXT("rain")); }
			if (Dawn > 0.85f) { Say(TEXT("night")); }
		}
		if (bDriving && FMath::Abs(DriveV) > 3.0) { Say(TEXT("van")); }
		if (bBike && FMath::Abs(BikeNow.V) > 3.0) { Say(TEXT("bike")); }
		// Selamlayan kadro: görevli önce davrandıysa.
		for (const FA9StaffOne& S : Staff) { if (S.Body && S.Hello > 0.f && S.Hello < 0.6f && !bBike) { Say(TEXT("greeted")); break; } }
		// Birinin önünden yürüyerek geçmek: herkes yürüme uzmanıdır.
		const bool bSeen = !bBike && !bDriving && !bSeated && FVector::DistSquared(Me, TomWas) > 0.03 && Staff.ContainsByPredicate([&Me](const FA9StaffOne& S) { return S.Body && S.Hello <= 0.f && FVector2D::Distance(FVector2D(S.P.X * 0.01, -S.P.Y * 0.01), FVector2D(Me.X, Me.Y)) < 9.0; });
		TomSeen = bSeen ? TomSeen + 0.25f : 0.f;
		if (TomSeen > 4.f) { Say(TEXT("watched")); }
		// Bir yerde oyalanmak: yanında kimse yokken.
		const bool bStill = !bBike && !bDriving && !bSeated && FVector::DistSquared(Me, TomWas) < 0.04;
		TomStill = bStill ? TomStill + 0.25f : 0.f;
		TomWas = Me;
		if (TomStill > 45.f && !Staff.ContainsByPredicate([](const FA9StaffOne& S) { return S.Body != nullptr; })) { Say(TEXT("idle")); TomStill = 0.f; }
	}

	else if (bWalk && LiftSide >= -1 && FMath::Abs(LiftV) > 0.3) { Say(TEXT("padlift")); }

	// Uçuş: her aşamanın kendi sessiz anı.
	if (Phase == EA9ExPhase::Countdown) { if (PhaseTime > 14.f) { Say(TEXT("seated")); } }
	else if (Phase == EA9ExPhase::Landing)
	{
		if (const UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>())
		{
			if (Story->GetPhase() == EA9StoryPhase::Crisis) { Say(TEXT("alarm")); }
			if (Story->GetVerdict() == EA9LandingVerdict::Soft) { Say(TEXT("landed")); } else if (Story->GetVerdict() == EA9LandingVerdict::Hard) { Say(TEXT("landedhard")); }
		}
	}
	else if (Phase == EA9ExPhase::Docking) { if (PhaseTime > 25.f) { Say(TEXT("docking")); } }
	else if (Phase == EA9ExPhase::Complete) { if (PhaseTime > 2.f) { Say(TEXT("splash")); } }
	else if (Phase == EA9ExPhase::EarthOrbit) { if (PhaseTime > 2.f && PhaseTime < 12.f) { Say(TEXT("cutoff")); } else if (PhaseTime > 50.f) { Say(TEXT("earth")); } }
	else if (Phase == EA9ExPhase::Outbound) { if (PhaseTime > 20.f) { Say(TEXT("cardlost")); } if (PhaseTime > 110.f) { Say(TEXT("openmic")); } if (PhaseTime > 200.f) { Say(TEXT("switches")); } }
	else if (Phase == EA9ExPhase::LunarOrbit) { if (PhaseTime > 15.f && GetEarthSignal() <= 0.0) { Say(TEXT("farside")); } }
	else if (Phase == EA9ExPhase::LunarAscent) { if (PhaseTime > 25.f) { Say(TEXT("liftoff")); } }
	else if (Phase == EA9ExPhase::Inbound) { if (PhaseTime > 40.f) { Say(TEXT("home")); } }
	else if (Phase == EA9ExPhase::Surface && IsValid(Astronaut) && Astronaut->IsActive())
	{
		const AA9SurfaceAstronaut* A = Astronaut.Get();
		if (!A->IsAboard()) { TomMoon += 0.25f; if (TomMoon > 1.5f) { Say(TEXT("firststep")); } if (TomMoon > 150.f) { Say(TEXT("marble")); } }
		if (const UA9Fall* F = A->GetFall()) { if (F->Falls > TomFalls) { Say(TEXT("fell")); } TomFalls = F->Falls; }
		if (A->IsDriving()) { TomDrive += 0.25f; if (TomDrive > 6.f) { Say(TEXT("rover")); } } else if (TomDrive > 20.f) { Say(TEXT("parked")); TomDrive = 0.f; }
		if (A->GetOxygen() < 0.25f && A->GetOxygen() > 0.f) { Say(TEXT("lowair")); }
	}
}
