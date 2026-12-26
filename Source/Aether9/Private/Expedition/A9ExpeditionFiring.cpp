// A9ExpeditionFiring.cpp : ATEŞLEME ODASI 1, görev kontrol binasının üst katı. Binanın kapısından yürüyerek girilir.
// Oda gerçek yerinde durur: camlardan rampadaki gerçek roket ve üs görünür. Oyuncu içerideyken binanın dış modeli gizlenir. Model ve ışık: Tools/a9_ao_oda.py, a9_ao_pisir.py.
// Eksen: odanın kendisi, metre, sağ elli; +X rampaya bakan pencere, sıfır odanın ortası. Baş masada yoklama başlatılır: dokuz istasyon sırayla cevap verir, lambaları yanar.

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crew/A9CrewBody.h"
#include "Engine/World.h"
#include "Environment/A9Touch.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "Misc/Paths.h"
#include "Sound/SoundBase.h"
#include "UI/A9Subtitle.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Firing, Log, All);

namespace
{
	const FVector FiringAt(75.0, 104.0, 8.0);                                  // tünel ekseninde odanın ortası ve ön katın yüksekliği
	constexpr double FiringYaw = -22.2;                                        // rampaya döner, derece
	const FVector FiringDoor(81.0, 85.4, 0.0);                                 // binanın camlı kapısı, dışarıda
	constexpr double Tier = 0.54, TierX = -3.6;
	bool bUpstairs = false;                                                    // oyuncu odada: yer ve yürüme kuralı odanınki olur

	FVector2D ToFiring(double X, double Y) { return (FVector2D(X, Y) - FVector2D(FiringAt)).GetRotated(-FiringYaw); }
	FVector FromFiring(double X, double Y) { const FVector2D P = FVector2D(X, Y).GetRotated(FiringYaw) + FVector2D(FiringAt); return FVector(P.X, P.Y, 0.0); }
	FVector FiringUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }

	/** Konsollar: Tools/a9_ao_oda.py KON ile aynı sıra ve yer. */
	const FVector Desk[] = { { 5.2, -6.4, 0 }, { 5.2, 0, 0 }, { 5.2, 6.4, 0 }, { 0.8, -6.4, 0 }, { 0.8, 0, 0 }, { 0.8, 6.4, 0 }, { -6.3, -6.4, Tier }, { -6.3, 0, Tier }, { -6.3, 6.4, Tier } };
	struct FCall { int32 Station; const TCHAR* Who; const TCHAR* Line; };       // Station < 0: yönetici
	/** Yoklama: ses dosyaları SW_AO_Go_<sıra>. Hava satırının ikinci hali yağmurdadır (SW_AO_Go_Yagmur). */
	const FCall Calls[] = {
		{ 7, TEXT("LAUNCH DIRECTOR"), TEXT("All stations on the loop. Go or no go for crew access.") },
		{ 0, TEXT("PROPELLANT"), TEXT("Propellant, go. The tanks are full and very cold.") },
		{ 1, TEXT("GUIDANCE"), TEXT("Guidance, go. It knows where it is. It is quite proud of that.") },
		{ 2, TEXT("PAD SYSTEMS"), TEXT("Pad systems, go. The arm is out and the light is on.") },
		{ 3, TEXT("LIFE SUPPORT"), TEXT("Life support, go.") },
		{ 4, TEXT("TRACKING"), TEXT("Tracking, go. All the way around.") },
		{ 5, TEXT("TEST CONDUCTOR"), TEXT("Test conductor, go. No open items.") },
		{ 6, TEXT("FLIGHT SURGEON"), TEXT("Surgeon, go. If he ate his breakfast.") },
		{ 8, TEXT("WEATHER"), TEXT("Weather, go. Look out of the window.") },
		{ -1, TEXT("LAUNCH DIRECTOR"), TEXT("Thank you. Crew?") },
		{ -1, TEXT("LAUNCH DIRECTOR"), TEXT("Crew is standing in my firing room. Will somebody please give that man a ride to the pad.") } };
	/** Odadaki görevliler (Tools/a9_ao_kadro.py): oturanın sandalyesi modelde yerindedir. Station: yoklamada konuştuğu yer. */
	struct FFiringSeat { int32 Person, Station; FVector At; bool bSit; };
	const FFiringSeat FiringSeat[] = { { 43, 7, FVector(-6.95, 2.62, Tier), false }, { 44, 1, FVector(4.19, -1.35, 0.0), true }, { 45, 3, FVector(-0.21, -6.45, 0.0), true } };
	const TCHAR* const WetLine = TEXT("Weather. It is wet, and it is inside the limits. Go.");
	constexpr int32 WeatherCall = 8;
}

namespace A9Base
{
	bool Upstairs() { return bUpstairs; }
	double FiringUp(double X, double Y)
	{
		const double L = ToFiring(X, Y).X;
		return FiringAt.Z + Tier * FMath::Clamp((-2.95 - L) / 0.68, 0.0, 1.0);
	}
	bool FiringFree(double X, double Y, double Grow)
	{
		const FVector2D P = ToFiring(X, Y);
		const double A = FMath::Abs(P.Y);
		if (P.X < -9.95 + Grow || P.X > 9.75 - Grow || A > 12.95 - Grow) { return false; }
		for (const FVector& D : Desk) { if (P.X > D.X - 0.60 - Grow && P.X < D.X + 0.70 + Grow && FMath::Abs(P.Y - D.Y) < 2.16 + Grow) { return false; } }
		if (P.X > TierX - 0.13 - Grow && P.X < TierX + 0.05 + Grow && (A < 2.12 + Grow || A > 4.28 - Grow)) { return false; }        // korkuluk; iki geçitten inilir
		if (P.X > TierX && P.X < -2.95 + Grow && (A < 2.12 + Grow || A > 4.28 - Grow)) { return false; }                             // basamağın yanı
		if (P.X < -9.35 + Grow && P.Y > -7.90 - Grow && P.Y < -5.85 + Grow) { return false; }                                        // dosya dolapları
		if (P.X < -9.15 + Grow && P.Y > 5.55 - Grow && P.Y < 7.85 + Grow) { return false; }                                          // kahve masası
		if (P.Y < -12.60 + Grow && P.X > -2.1 - Grow && P.X < 4.5 + Grow) { return false; }                                          // kitaplık
		if (FVector2D::Distance(P, FVector2D(-6.95, 2.62)) < 0.26 + Grow) { return false; }                                          // yönetmen
		if (P.Y > 12.20 - Grow && FMath::Abs(P.X) < 2.65 + Grow) { return false; }                                                   // ziyaretçi sırası
		return !(P.X > 9.0 - Grow && FMath::Abs(P.Y + 10.6) < 0.4 + Grow);
	}
}

void AA9ExpeditionController::BuildFiring()
{
	if (Firing.Num() || !Tunnel) { return; }
	const FTransform Frame(FRotator(0.0, -FiringYaw, 0.0), FiringUe(FiringAt));
	auto Add = [&](const TCHAR* Name, const FVector& At, double Yaw)
	{
		UStaticMeshComponent* C = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/")) + Name, Tunnel, FTransform(FRotator(0.0, -Yaw, 0.0), FiringUe(At)) * Frame, false);
		if (C) { C->SetLightingChannels(false, true, false); C->SetCastShadow(false); }
		Firing.Add(C);
		return C;
	};
	if (!Add(TEXT("SM_AO_Oda"), FVector::ZeroVector, 0.0)) { UE_LOG(LogA9Firing, Error, TEXT("[A9] EKSIK MODEL: SM_AO_Oda")); }
	// Gerçek geri sayım saati (basın yerindekiyle aynı sayaç), pencerelerin üstünde. Modeli basın yerinin eksenindedir: ortası (85,99, -19,93, 2,98), yüzü -X'e bakar.
	FiringClock = Add(TEXT("SM_DV_Saat"), FVector(10.28, 0.0, 4.20) - FVector(85.988, -19.9345, 2.975), 0.0);
	for (const FVector& D : Desk) { FiringLamp.Add(Add(TEXT("SM_SL_Pilot"), D + FVector(0.215, 0.56, 1.345), -90.0)); }
	for (const FFiringSeat& Q : FiringSeat)
	{
		AA9CrewBody* B = AA9CrewBody::Has(Q.Person) ? GetWorld()->SpawnActor<AA9CrewBody>() : nullptr;
		if (B && !B->Init(Q.Person)) { B->Destroy(); B = nullptr; }
		if (!B) { UE_LOG(LogA9Firing, Error, TEXT("[A9] EKSIK MODEL: gorevli %d"), Q.Person); }
		FiringCrew.Add(B);
	}
	CountShown = MAX_int32;
	if (!FiringHum) { FiringHum = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_AO_Oda")); if (FiringHum) { FiringHum->SetVolumeMultiplier(0.42f); } }
	ShowPoll();
	UE_LOG(LogA9Firing, Display, TEXT("[A9] ATESLEME ODASI kuruldu, %d parca"), Firing.Num());
}

void AA9ExpeditionController::ClearFiring()
{
	if (FiringVoice) { FiringVoice->Stop(); FiringVoice->DestroyComponent(); FiringVoice = nullptr; }
	if (FiringHum) { FiringHum->Stop(); FiringHum->DestroyComponent(); FiringHum = nullptr; }
	for (UStaticMeshComponent* C : Firing) { if (C) { C->DestroyComponent(); } }
	Firing.Reset();
	for (AA9CrewBody* B : FiringCrew) { if (B) { B->Destroy(); } }
	FiringCrew.Reset();
	FiringLamp.Reset();
	FiringClock = nullptr;
	PollAt = -1; PollLeft = 0.f; FiringMove = 0.f; CountShown = MAX_int32;
	bUpstairs = false;
	if (ControlHouse) { ControlHouse->SetVisibility(true); }
}

void AA9ExpeditionController::PassFiring(bool bUp)
{
	if (bUp) { BuildFiring(); } else { ClearFiring(); }
	bUpstairs = bUp && Firing.Num() > 0;
	if (ControlHouse) { ControlHouse->SetVisibility(!bUpstairs); }
	PutWalker(bUpstairs ? FromFiring(-8.9, 0.0) : FVector(FiringDoor.X, FiringDoor.Y - 1.3, 0.0));
	WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - (bUpstairs ? FiringYaw : -90.0)));
	WalkPitch = 0.f;
	WalkSpeed = FVector::ZeroVector;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.40f, 1.1f);
	UE_LOG(LogA9Firing, Display, TEXT("[A9] ATESLEME ODASI %s, yer uygun %d"), bUpstairs ? TEXT("iceri") : TEXT("disari"), WalkerFits() ? 1 : 0);
}

bool AA9ExpeditionController::IsUpstairs() const { return bUpstairs; }

/** Baş masanın önünde, camlara dönük. */
bool AA9ExpeditionController::NearPoll() const
{
	if (!bUpstairs || PollAt >= 0) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	const FVector2D P = ToFiring(L.X, L.Y);
	return P.X > -8.6 && P.X < -6.8 && FMath::Abs(P.Y) < 2.1;
}

void AA9ExpeditionController::CallPoll()
{
	if (!NearPoll()) { return; }
	PollAt = 0; PollLeft = 0.f; PollDone = 0;
	PlayOne(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.5f);
	UE_LOG(LogA9Firing, Display, TEXT("[A9] YOKLAMA basladi"));
}

/** Lambalar: bekleyen istasyon kehribar, cevap veren yeşil. */
void AA9ExpeditionController::ShowPoll()
{
	for (int32 i = 0; i < FiringLamp.Num(); ++i)
	{
		if (!FiringLamp[i]) { continue; }
		const bool bGo = (PollDone & (1 << i)) != 0;
		const float V[] = { 1.f, bGo ? 0.12f : 2.2f, bGo ? 2.0f : 0.95f, bGo ? 0.30f : 0.08f };
		for (int32 k = 0; k < 4; ++k) { FiringLamp[i]->SetCustomPrimitiveDataFloat(k, V[k]); }
	}
}

/** Görevliler: oturan masasında çalışır, ayaktaki yönetmen camlara bakar; yaklaşana döner, yoklamada sırası gelince konuşur. */
void AA9ExpeditionController::TickFiringCrew(float Dt)
{
	if (!Tunnel || FiringCrew.Num() != UE_ARRAY_COUNT(FiringSeat)) { return; }
	const FTransform Frame = FTransform(FRotator(0.0, -FiringYaw, 0.0), FiringUe(FiringAt)) * Tunnel->GetComponentTransform();
	const FVector W = InTunnelFrame(WalkAt);
	const FVector2D You = ToFiring(W.X, W.Y);
	const FVector Eye(You.X * 100.0, -You.Y * 100.0, (A9Base::FiringUp(W.X, W.Y) - FiringAt.Z) * 100.0 + 160.0);
	const int32 Now = PollAt > 0 && FiringVoice && FiringVoice->IsPlaying() ? (Calls[PollAt - 1].Station < 0 ? 7 : Calls[PollAt - 1].Station) : -1;
	for (int32 i = 0; i < FiringCrew.Num(); ++i)
	{
		AA9CrewBody* B = FiringCrew[i];
		if (!B) { continue; }
		const FFiringSeat& Q = FiringSeat[i];
		const double T = GetWorld()->GetTimeSeconds() + i * 7.3, Far = FVector2D::Distance(You, FVector2D(Q.At));
		const FVector At = FiringUe(Q.At);
		FA9BodyAct Act;
		Act.Still = 1.f;
		const bool bTalk = Now == Q.Station;
		double Turn = 0.0;
		FVector Hips = At, Look = At + FVector(900.0, 200.0 * FMath::Sin(T * 0.13), Q.bSit ? 105.0 : 175.0);
		if (Q.bSit)
		{
			Hips.Z += 58.0;
			Act.Sit = 1.f; Act.Bend = 6.f;
			// Sol el kâğıtta, sağ el düğmeler arasında gezer; ara sıra camdan rampaya bakar.
			const double Hop = FMath::Floor(T / 3.1), Pick = FMath::Frac(FMath::Sin(Hop * 12.9898) * 43758.5453), Go = FMath::SmoothStep(0.0, 0.35, FMath::Frac(T / 3.1));
			const double PickWas = FMath::Frac(FMath::Sin((Hop - 1.0) * 12.9898) * 43758.5453), Y = FMath::Lerp(PickWas, Pick, Go) * 24.0;
			Act.Hand[0] = At + FVector(56.0, -17.0, 77.5); Act.Use[0] = 1.f; Act.Curl[0] = 0.35f;
			Act.Hand[1] = At + FVector(61.0, 9.0 + Y, 78.5 + 1.6 * FMath::Max(0.0, FMath::Sin(T * 8.0)) * (Pick > 0.4 ? 1.0 : 0.0)); Act.Use[1] = 1.f; Act.Curl[1] = 0.45f;
			if (FMath::Fmod(T, 17.0) < 11.0) { Look = At + FVector(92.0, 20.0 * FMath::Sin(T * 0.4), 101.0); }
		}
		else
		{
			Hips.Z += B->HipUp() - 1.0;
			Act.Stand = 1.f;
			if (Far < 3.2) { Turn = FMath::RadiansToDegrees(FMath::Atan2(Eye.Y - At.Y, Eye.X - At.X)); }
			FiringTurn += static_cast<float>(FMath::Clamp(FMath::FindDeltaAngleDegrees(static_cast<double>(FiringTurn), Turn) * 2.6, -80.0, 80.0) * Dt);
			Turn = FiringTurn;
			const FVector R = FRotator(0.0, Turn + 90.0, 0.0).Vector();
			for (int32 s = 0; s < 2; ++s) { Act.Foot[s] = At + R * (s ? 10.5 : -10.5); }
			Hips += R * (1.6 * FMath::Sin(T * 0.31));
		}
		if (Far < 3.4 || (bTalk && Q.Station == 7)) { Look = Eye; Act.Brow = 0.25f; Act.Smile = Far < 2.2 ? 0.35f : 0.f; }
		B->SetPower(FMath::Lerp(1.05f, 0.80f, Dawn));
		B->Place(Frame, Hips, static_cast<float>(Turn));
		const FVector2D Mouth = bTalk ? FVector2D(FMath::Clamp(0.12 + 0.55 * FMath::Abs(FMath::Sin(T * 10.3)) * (0.55 + 0.45 * FMath::Sin(T * 3.7)), 0.0, 0.7), 0.5 + 0.3 * FMath::Sin(T * 5.9)) : FVector2D::ZeroVector;
		B->Step(Dt, Frame.TransformPosition(Look), bTalk, Mouth, Act);
	}
}

void AA9ExpeditionController::TickFiring(float Dt)
{
	const FVector Me = InTunnelFrame(WalkAt);
	if (bUpstairs) { TickFiringCrew(Dt); }
	if (FiringMove > 0.f)
	{
		FiringMove -= Dt;
		if (FiringMove <= 0.f) { FiringMove = 0.f; PassFiring(!bUpstairs); Fade(1.f, 0.f, 1.1f); }
		return;
	}
	if (bUpstairs && PollAt >= 0)
	{
		PollLeft -= Dt;
		if (PollLeft <= 0.f)
		{
			if (PollAt > 0 && Calls[PollAt - 1].Station >= 0) { PollDone |= 1 << Calls[PollAt - 1].Station; ShowPoll(); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Lamba_1"), 0.16f, 1.8f); }
			if (PollAt >= UE_ARRAY_COUNT(Calls)) { PollAt = -1; UE_LOG(LogA9Firing, Display, TEXT("[A9] YOKLAMA bitti, lambalar %x"), PollDone); }
			else
			{
				const FCall& C = Calls[PollAt];
				const bool bWet = PollAt == WeatherCall && RainLoop && RainLoop->VolumeMultiplier > 0.03f;
				const FString Path = bWet ? FString(TEXT("/Game/Aether9/Expedition/Audio/SW_AO_Go_Yagmur")) : FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_AO_Go_%d"), PollAt);
				const FString Line = bWet ? WetLine : C.Line;
				USoundBase* S = LoadObject<USoundBase>(nullptr, *(Path + TEXT(".") + FPaths::GetBaseFilename(Path)), nullptr, LOAD_NoWarn | LOAD_Quiet);
				if (!S) { UE_LOG(LogA9Firing, Error, TEXT("[A9] EKSIK SES: %s"), *Path); }
				const float Long = S ? S->GetDuration() : 1.2f + 0.06f * Line.Len();
				if (S) { FiringVoice = UGameplayStatics::SpawnSound2D(this, S, 0.95f, 1.f, 0.f, nullptr, false, true); }
				const int32 T = A9Language::Subtitles();
				UA9SubtitleSubsystem::Say(this, TEXT("yoklama"), A9Subs::EVoice::Radio, A9Language::In(C.Who, T), A9Language::In(Line, T), Long);
				PollLeft = Long + (PollAt == 9 ? 1.7f : 0.45f);                          // "Mürettebat?" sorusundan sonra oda bir an susar
				++PollAt;
			}
		}
	}
	if (bDriving || bCrane || bBike || bSeated || !bWalk || LiftSide >= -1) { return; }
	bool bGo = false;
	if (bUpstairs) { const FVector2D P = ToFiring(Me.X, Me.Y); bGo = P.X < -9.45 && FMath::Abs(P.Y) < 0.65; }
	else { bGo = !Silo.Num() && FMath::Abs(Me.X - FiringDoor.X) < 1.5 && Me.Y > FiringDoor.Y && Me.Y < FiringDoor.Y + 1.2; }
	if (bGo) { FiringMove = 0.55f; Fade(0.f, 1.f, 0.45f); }
}

/** Dokunulan eşya: baş masanın kupası, vardiya kupası, baret, unutulmuş fener. Yerler Tools/a9_ao_oda.py ile aynıdır. */
void AA9ExpeditionController::LayFiring()
{
	RoomTouch = NewObject<UA9Touch>(this);
	RoomTouch->Gravity = 981.f;
	RoomTouch->Range = 3200.0;
	RoomTouch->Throw = 520.0;
	RoomTouch->SetupAttachment(Tunnel);
	RoomTouch->SetRelativeLocationAndRotation(FiringUe(FiringAt), FRotator(0.0, -FiringYaw, 0.0));
	RoomTouch->RegisterComponent();
	auto Box = [this](double X0, double X1, double Y0, double Y1, double Z0, double Z1) { RoomTouch->Solid(FBox(FVector(X0, -Y1, Z0) * 100.0, FVector(X1, -Y0, Z1) * 100.0)); };
	Box(TierX, 10.3, -13.0, 13.0, -0.4, 0.0); Box(-10.0, TierX, -13.0, 13.0, 0.1, Tier);
	Box(-10.3, -10.0, -13.0, 13.0, 0.0, 5.2); Box(10.0, 10.6, -13.0, 13.0, 0.0, 5.2); Box(-10.0, 10.5, 13.0, 13.3, 0.0, 5.2); Box(-10.0, 10.5, -13.3, -13.0, 0.0, 5.2);
	for (const FVector& D : Desk) { Box(D.X - 0.58, D.X + 0.0, D.Y - 2.12, D.Y + 2.12, D.Z + 0.69, D.Z + 0.7385); Box(D.X + 0.08, D.X + 0.66, D.Y - 2.12, D.Y + 2.12, D.Z, D.Z + 1.27); }
	Box(-9.93, -9.17, 5.6, 7.8, Tier + 0.70, Tier + 0.76); Box(-10.0, -9.35, -7.9, -5.85, Tier, Tier + 1.34); Box(-2.05, 4.45, -13.0, -12.6, 0.0, 0.935); Box(-2.6, 2.6, 12.24, 12.66, 0.38, 0.47);
	struct FLay { const TCHAR* Name; FVector At; double Yaw; };
	const FLay Lay[] = { { TEXT("SM_SL_Kupa"), FVector(-6.52, 0.62, Tier + 0.785), 40.0 }, { TEXT("SM_SL_Kupa"), FVector(-9.42, 7.0, Tier + 0.805), 200.0 }, { TEXT("SM_SL_Kupa"), FVector(4.98, -0.62, 0.785), 110.0 }, { TEXT("SM_SL_Baret"), FVector(0.6, -12.8, 1.01), 15.0 },
		{ TEXT("SM_SL_Fener"), FVector(-1.1, 12.42, 0.57), 70.0 }, { TEXT("SM_SL_Tornavida"), FVector(0.58, 5.1, 0.76), 30.0 } };
	for (const FLay& L : Lay)
	{
		const int32 I = RoomTouch->Put(*FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/%s.%s"), L.Name, L.Name), FiringUe(L.At), FRotator(0.0, -L.Yaw, 0.0));
		if (I == INDEX_NONE) { UE_LOG(LogA9Firing, Error, TEXT("[A9] EKSIK MODEL: %s"), L.Name); continue; }
		RoomTouch->Body(I)->SetCustomPrimitiveDataFloat(0, 0.9f);
		RoomTouch->Body(I)->SetCustomPrimitiveDataFloat(1, 0.f);
	}
	RoomEye = GetWorld()->SpawnActor<ACameraActor>();
}

FString AA9ExpeditionController::FiringText() const
{
	const FVector L = InTunnelFrame(WalkAt);
	const FVector2D P = ToFiring(L.X, L.Y);
	return FString::Printf(TEXT("ATESLEME iceride %d yer %.2f %.2f yukseklik %.2f uygun %d parca %d yoklama %d lamba %x yakin %d"), bUpstairs ? 1 : 0, P.X, P.Y, WalkAt.Z, WalkerFits() ? 1 : 0, Firing.Num(), PollAt, PollDone, NearPoll() ? 1 : 0);
}

/** Sınama: 1 içeri, 2 dışarı, 3 yoklama, 4 x y oda ekseninde yer. */
FString AA9ExpeditionController::FiringTest(int32 What, double X, double Y)
{
	if ((What == 1) != bUpstairs && What <= 2 && What >= 1) { PassFiring(What == 1); }
	else if (What == 3) { CallPoll(); }
	else if (What == 4 && bUpstairs) { PutWalker(FromFiring(X, Y)); }
	return FiringText();
}
