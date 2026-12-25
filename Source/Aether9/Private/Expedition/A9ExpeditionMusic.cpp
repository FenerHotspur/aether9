// A9ExpeditionMusic.cpp - üssün ve orman yolunun hâlini dünya müziğine anlatır. Müzik kararı burada verilmez: A9WorldMusic.

#include "Expedition/A9ExpeditionController.h"

#include "Audio/A9WorldMusic.h"
#include "Mission/A9LandingGuideSubsystem.h"

void AA9ExpeditionController::TickMusic()
{
	UA9WorldMusic* M = UA9WorldMusic::Get(this);
	if (!M || !Tunnel) { return; }
	const FVector Me = bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	const bool bTrail = A9Base::InTrail(Me.X, Me.Y), bSilo = A9Base::InSilo(Me.X, Me.Y);
	const UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>();
	A9World::FSense S;
	S.bRide = bBike || bDriving;
	S.Speed = bBike ? static_cast<float>(FMath::Abs(BikeNow.V)) : bDriving ? static_cast<float>(FMath::Abs(DriveV)) * 0.55f : 0.f;      // araçta aynı duygu daha yüksek hızda gelir
	S.bOutside = !bSilo && Me.X > 1.0;
	const double Along = bTrail ? A9Base::TrailAlong(Me.X, Me.Y) : 0.0;
	S.Wide = bTrail ? static_cast<float>(FMath::SmoothStep(3500.0, 3900.0, Along)) : 0.f;
	S.bVoice = G && G->IsRadioTalking();
	S.bBlocked = bSeated || bCrane;                    // iskelede oturana su ve kuş yeter
	M->Feel(S);
	// İlk görüş anları, oturumda birer kez: lagün ağaçların arasından açılır; silonun son lambası da yanar.
	if (bTrail && Along > 3905.0) { M->Reveal(A9World::ETheme::Wonder, TEXT("Lagun")); }
	if (bSilo && SiloAll > 0.98f) { M->Reveal(A9World::ETheme::Both, TEXT("Silo4")); }
}
