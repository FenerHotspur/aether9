// A9ExpeditionWake.cpp : SILO-4 UYANIYOR (sahibin kararı, 26 Aralık 2026, 20:02). Ana şalter iki lamba yakar; hava vanası, yükselteç ve mikrofon gerisini uyandırır.
// Sıra kodun değil makinenin sırasıdır: yükselteç zorlanmış havayla soğur, basınç anahtarı hava yokken kolu geri attırır (o yılların lambalı vericilerindeki gibi). Lambalar ısınmadan ses çıkmaz.
// Hiçbir adım kilitlenmez: yanlış sırada denenen şey neyin eksik olduğunu söyler. Modeller: Tools/a9_sl_uyan.py, sesler: Tools/a9_sl_uyan_ses.py.

#include "Expedition/A9ExpeditionController.h"

#include "Components/AudioComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Wake, Log, All);

namespace
{
	const FVector WakeSiloAt(-190.0, 150.0, A9Base::SiloFloor);                // A9ExpeditionSilo.cpp SiloAt ile aynı
	constexpr double WakeWall = 21.72, ValveA = 82.5, BoxA = 97.5, ValveZ = 4.3, BoxZ = 9.0;      // duvar gözlerinin ortası, derece; birinci ve ikinci balkon
	const FVector MastAt(10.4, 6.4, 0.0), MikeAt(9.2, 4.0, 0.0);
	constexpr double MikeYaw = 90.0, WakeReach = 1.5;
	/** Acil duş (laboratuvar_kiti 01): duvarın önünde, başı kubbenin ortasına. Gerçeği gibi: bir çekişte açılır, ikincisinde kapanır; suyu buz gibidir. */
	constexpr double RainA = -22.0, RainR = 20.35;
	const FVector ChainOff(0.045, -0.24, 2.45), RainOff(0.0, -0.55, 0.0);
	const FVector WheelOff(0.0, -0.20, 1.12), NeedleOff(0.0, 0.008, 1.70), LeverOff(0.19, 0.165, 1.33);
	constexpr float AirFull = 92.f, AirNeed = 60.f, TubeWarm = 16.f, WheelTurns = 3.f, WheelTime = 4.2f;
	FVector WakeUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	FVector OnWall(double A, double Z) { const double R = FMath::DegreesToRadians(A); return FVector(WakeWall * FMath::Cos(R), WakeWall * FMath::Sin(R), Z); }
	FVector Turned2(const FVector& Off, double Yaw) { return FRotator(0.0, Yaw, 0.0).RotateVector(Off); }
	/** Anonun satırları: 0 Thomas mikrofonda, 1-3 gece bekçisinin bandı, sonra kapak açılır, 4 bekçi, 5 Thomas kendi kendine. */
	struct FWakeLine { const TCHAR* Sound; bool bTape; const TCHAR* Line; float Gap; };
	const FWakeLine WakeLines[] = {
		{ TEXT("SW_SL_UyT_4"), false, TEXT("Hello? This is Thomas Marlow. I'm in the basement."), 1.0f },
		{ TEXT("SW_SL_UyB_0"), true, TEXT("This is a recording. If you can hear it, somebody turned my valve. Thank you. It sticks."), 0.2f },
		{ TEXT("SW_SL_UyB_1"), true, TEXT("I'm the night man down here. I count five lamps, five tools, and one Marlow."), 0.4f },
		{ TEXT("SW_SL_UyB_2"), true, TEXT("He sits on the crate. He thinks nobody knows. So... Thomas. Look up."), 0.0f },
		{ TEXT("SW_SL_UyB_3"), true, TEXT("I write it in the book as ventilation."), 0.6f },
		{ TEXT("SW_SL_UyT_5"), false, TEXT("Ventilation. Sure."), 0.0f } };
}

void AA9ExpeditionController::BuildWake()
{
	auto Set = [this](const TCHAR* Name, const FVector& At, double Yaw)
	{
		UStaticMeshComponent* C = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_SL_")) + Name, Tunnel, FTransform(FRotator(0.0, -Yaw, 0.0), WakeUe(WakeSiloAt + At)), false);
		if (C) { C->SetLightingChannels(false, true, true); C->SetCastShadow(true); C->SetCustomPrimitiveDataFloat(0, 0.f); C->SetCustomPrimitiveDataFloat(1, 0.f); }
		else { UE_LOG(LogA9Wake, Error, TEXT("[A9] EKSIK MODEL: SM_SL_%s"), Name); }
		Silo.Add(C);
		return C;
	};
	const double Yv = ValveA - 90.0, Yb = BoxA - 90.0;
	Wake.Part[0] = Set(TEXT("UyVana"), OnWall(ValveA, ValveZ), Yv);
	Wake.Part[1] = Set(TEXT("UyCark"), OnWall(ValveA, ValveZ) + Turned2(WheelOff, Yv), Yv);
	Wake.Part[2] = Set(TEXT("UyIbre"), OnWall(ValveA, ValveZ) + Turned2(NeedleOff, Yv), Yv);
	Wake.Part[3] = Set(TEXT("UyKutu"), OnWall(BoxA, BoxZ), Yb);
	Wake.Part[4] = Set(TEXT("UyKol"), OnWall(BoxA, BoxZ) + Turned2(LeverOff, Yb), Yb);
	Wake.Part[5] = Set(TEXT("UyDirek"), MastAt, 20.0);
	Wake.Part[6] = Set(TEXT("UyMik"), MikeAt, MikeYaw);
	const FVector RainAt(RainR * FMath::Cos(FMath::DegreesToRadians(RainA)), RainR * FMath::Sin(FMath::DegreesToRadians(RainA)), 0.0);
	const double Yr = RainA - 90.0;
	Wake.Part[7] = Set(TEXT("UyDus"), RainAt, Yr);
	Wake.Part[8] = Set(TEXT("UyUcgen"), RainAt + Turned2(ChainOff, Yr), Yr);
	Wake.Part[9] = Set(TEXT("UySu"), RainAt + Turned2(RainOff, Yr), Yr);
	if (Wake.Part[9]) { Wake.Part[9]->SetCastShadow(false); Wake.Part[9]->SetVisibility(Wake.bRain); }
	Wake.Beacon = NewObject<USpotLightComponent>(this);
	Wake.Beacon->SetMobility(EComponentMobility::Movable);
	Wake.Beacon->SetupAttachment(Tunnel);
	Wake.Beacon->SetRelativeLocation(WakeUe(WakeSiloAt + MastAt + FVector(0.0, 0.0, 4.36)));
	Wake.Beacon->SetIntensityUnits(ELightUnits::Candelas);
	Wake.Beacon->SetIntensity(0.f);
	Wake.Beacon->SetLightColor(FLinearColor(1.f, 0.50f, 0.10f));
	Wake.Beacon->SetAttenuationRadius(3000.f);
	Wake.Beacon->SetOuterConeAngle(26.f);
	Wake.Beacon->SetInnerConeAngle(8.f);
	Wake.Beacon->SetCastShadows(false);
	Wake.Beacon->LightingChannels.bChannel0 = false;
	Wake.Beacon->LightingChannels.bChannel1 = true;
	Wake.Beacon->LightingChannels.bChannel2 = true;
	Wake.Beacon->RegisterComponent();
	if (Rec().bSiloAwake && Wake.Box < 0.f) { SiloPower = 7.f; Wake.Turn = 1.f; Wake.Air = AirFull; Wake.Box = 60.f; Wake.Said = 1; LightSilo(); }
	PoseWake();
}

void AA9ExpeditionController::ClearWake()
{
	for (TObjectPtr<UStaticMeshComponent>& C : Wake.Part) { C = nullptr; }     // gövdeleri Silo listesi siler
	if (Wake.Beacon) { Wake.Beacon->DestroyComponent(); Wake.Beacon = nullptr; }
	for (TObjectPtr<UAudioComponent>* C : { &Wake.Hiss, &Wake.Hum, &Wake.Drops }) { if (*C) { (*C)->Stop(); (*C)->DestroyComponent(); *C = nullptr; } }
	Wake.Line = -1; Wake.bRain = false;
}

/** İkinci lamba grubunun yanışından bu yana, saniye: < 0 sönük. */
float AA9ExpeditionController::WakeLamps() const { return Wake.Box < 0.f ? -1.f : Wake.Box - 0.6f; }

int32 AA9ExpeditionController::NearWake() const
{
	if (!Silo.Num() || bBike || !bWalk) { return 0; }
	const FVector At = InTunnelFrame(WalkAt) - WakeSiloAt;
	const double High = A9Base::SiloHigh();
	auto Close = [&](const FVector& P, double Z) { return FMath::Abs(High - Z) < 1.0 && FVector::Dist2D(At, P) < WakeReach; };
	if (Close(OnWall(ValveA, 0.0), ValveZ)) { return 1; }
	if (Close(OnWall(BoxA, 0.0), BoxZ)) { return 2; }
	if (Close(MikeAt, 0.0)) { return 3; }
	const double Rr = FMath::DegreesToRadians(RainA);
	return Close(FVector((RainR - 0.55) * FMath::Cos(Rr), (RainR - 0.55) * FMath::Sin(Rr), 0.0), 0.0) ? 4 : 0;
}

const TCHAR* AA9ExpeditionController::WakeHint() const
{
	switch (NearWake())
	{
	case 1: return Wake.Turn < 1.f ? TEXT("Hold: open the air valve") : TEXT("");
	case 2: return Wake.Box >= 0.f ? TEXT("") : SiloPower < 0.f ? TEXT("Public address (no power)") : Wake.Air < AirNeed ? TEXT("Public address (no air)") : TEXT("Switch on the public address");
	case 3: return Wake.Line >= 0 ? TEXT("") : TEXT("Press to talk");
	case 4: return Wake.bRain ? TEXT("Let go of the handle") : TEXT("Pull the shower handle");
	default: return nullptr;
	}
}

/** Kol ya da mikrofon. Vana basılı tutulur, TickWake okur. */
bool AA9ExpeditionController::UseWake()
{
	const int32 N = NearWake();
	if (N == 2 && Wake.Box < 0.f)
	{
		Wake.Throw = 1.f;                                                      // kol kalkar; basınç anahtarı kapalıysa geri düşer
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Kol"), 0.8f, 1.15f);
		if (SiloPower >= 0.f && Wake.Air >= AirNeed) { Wake.Box = 0.f; }
		UE_LOG(LogA9Wake, Display, TEXT("[A9] UYANIS kol: guc %.1f, hava %.0f psi, %s"), SiloPower, Wake.Air, Wake.Box >= 0.f ? TEXT("tuttu") : TEXT("geri dustu"));
		return true;
	}
	if (N == 3 && Wake.Line < 0 && Wake.Wait <= 0.f)
	{
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_UyBas"), Wake.Box >= TubeWarm ? 0.9f : 0.18f);
		if (Wake.Box >= TubeWarm) { Wake.Line = 0; Wake.Wait = 1.0f; }
		else if (Wake.Box >= 0.f) { Wake.Wait = 1.f + IndoorSay(TEXT("SW_SL_UyT_3"), TEXT("THOMAS"), TEXT("The tubes are cold. Give them a minute. They're older than the program."), false); }
		else { Wake.Wait = 1.f + IndoorSay(TEXT("SW_SL_UyT_2"), TEXT("THOMAS"), TEXT("Testing. I am talking to a stick."), false); }
		UE_LOG(LogA9Wake, Display, TEXT("[A9] UYANIS mikrofon: lamba %.0f sn"), Wake.Box);
		return true;
	}
	if (N == 4)
	{
		Wake.bRain = !Wake.bRain; Wake.Pull = 1.f;
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_UyZincir"), 0.8f);
		Wake.Cold = Wake.bRain ? 0.9f : 1.2f;
		UE_LOG(LogA9Wake, Display, TEXT("[A9] DUS %s"), Wake.bRain ? TEXT("acildi") : TEXT("kapandi"));
		return true;
	}
	return N == 1;
}

void AA9ExpeditionController::PoseWake()
{
	const double Yv = ValveA - 90.0, Yb = BoxA - 90.0;
	const float Shade = 0.05f + 0.75f * SiloAll;
	for (UStaticMeshComponent* C : Wake.Part) { if (C) { C->SetCustomPrimitiveDataFloat(0, Shade); } }
	if (Wake.Part[1]) { Wake.Part[1]->SetRelativeRotation(FRotator(0.0, -Yv, 0.0).Quaternion() * FQuat(FVector::RightVector, FMath::DegreesToRadians(-360.0 * WheelTurns * Wake.Turn))); }
	if (Wake.Part[2]) { Wake.Part[2]->SetRelativeRotation(FRotator(0.0, -Yv, 0.0).Quaternion() * FQuat(FVector::RightVector, FMath::DegreesToRadians(-135.0 + 270.0 * Wake.Air / 160.0))); }
	const float Up = Wake.Box >= 0.f ? 1.f : FMath::Clamp(Wake.Throw, 0.f, 1.f);
	if (Wake.Part[4]) { Wake.Part[4]->SetRelativeRotation(FRotator(0.0, -Yb, 0.0).Quaternion() * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-140.0 * (1.0 - FMath::SmoothStep(0.f, 1.f, Up))))); }
	const float Warm = Wake.Box < 0.f ? 0.f : FMath::Square(FMath::Clamp(Wake.Box / TubeWarm, 0.f, 1.f));
	if (Wake.Part[3]) { Wake.Part[3]->SetCustomPrimitiveDataFloat(1, 0.55f * Warm); }
	if (Wake.Part[8]) { const FVector Up8 = WakeSiloAt + FVector(RainR * FMath::Cos(FMath::DegreesToRadians(RainA)), RainR * FMath::Sin(FMath::DegreesToRadians(RainA)), 0.0) + Turned2(ChainOff, RainA - 90.0); Wake.Part[8]->SetRelativeLocation(WakeUe(Up8 - FVector(0.0, 0.0, 0.07 * (Wake.bRain ? 1.0 : 0.0) + 0.09 * FMath::Sin(UE_PI * Wake.Pull)))); }
	if (Wake.Part[9]) { Wake.Part[9]->SetVisibility(Wake.bRain); }
	const bool bTurn = Wake.Line >= 0 && Wake.Line <= 4;
	if (Wake.Part[5]) { Wake.Part[5]->SetCustomPrimitiveDataFloat(1, bTurn ? 0.7f + 0.3f * FMath::Sin(Clock * 6.28f) : 0.f); }
	if (Wake.Beacon) { Wake.Beacon->SetIntensity(bTurn ? 52000.f : 0.f); if (bTurn) { Wake.Beacon->SetRelativeRotation(FRotator(-4.0, FMath::Fmod(Clock * 210.0, 360.0), 0.0)); } }
}

void AA9ExpeditionController::TickWake(float Dt)
{
	if (!Silo.Num()) { return; }
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	auto Down = [&](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC && !IsMenuUp() && PC->IsInputKeyDown(K)) { return true; } } return false; };
	const float Was = Wake.Turn, AirWas = Wake.Air, BoxWas = Wake.Box;
	// Çark: basılı tutulur; bırakınca olduğu yerde kalır.
	if (Wake.Turn < 1.f && NearWake() == 1 && (Wake.Test > 0.f || Down({ EKeys::E, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Bottom })))
	{
		Wake.Turn = FMath::Min(1.f, Wake.Turn + Dt / WheelTime);
		if (FMath::FloorToInt32(Wake.Turn * 6.f) != FMath::FloorToInt32(Was * 6.f) || Was <= 0.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_UyCark"), 0.75f, 0.9f + 0.18f * Wake.Turn); }
		if (Wake.Turn >= 1.f) { UE_LOG(LogA9Wake, Display, TEXT("[A9] UYANIS vana acik")); }
	}
	Wake.Test = FMath::Max(0.f, Wake.Test - Dt);
	// Hat dolar: akış vananın açıklığının karesiyle, basınç hedefe yaklaşır.
	Wake.Air += (AirFull - Wake.Air) * (1.f - FMath::Exp(-Dt * FMath::Square(Wake.Turn) / 5.0f));
	const float Rush = Wake.Turn * FMath::Clamp((AirFull - Wake.Air) / AirFull, 0.f, 1.f);
	if (Wake.Turn > 0.f && !Wake.Hiss) { Wake.Hiss = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_UyHava")); }
	if (Wake.Hiss) { Wake.Hiss->SetVolumeMultiplier(FMath::Max(0.9f * Rush + (Wake.Air > AirNeed ? 0.07f : 0.f), 0.001f)); Wake.Hiss->SetPitchMultiplier(0.85f + 0.35f * Wake.Air / AirFull); }
	if (AirWas < AirNeed && Wake.Air >= AirNeed) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_UyNefes"), 0.9f); Wake.Next = 3.4f; UE_LOG(LogA9Wake, Display, TEXT("[A9] UYANIS hava %.0f psi"), Wake.Air); }
	if (Wake.Next > 0.f && (Wake.Next -= Dt) <= 0.f) { IndoorSay(TEXT("SW_SL_UyT_1"), TEXT("THOMAS"), TEXT("There. She's breathing."), false); }
	// Ana şalterden sonra bir kez: iki lamba yetmez.
	if (SiloPower > 5.5f && !(Wake.Said & 1)) { Wake.Said |= 1; if (Wake.Box < 0.f) { IndoorSay(TEXT("SW_SL_UyT_0"), TEXT("THOMAS"), TEXT("Two lamps. The silo is still asleep."), false); } }
	Wake.Throw = Wake.Box >= 0.f ? 1.f : FMath::Max(0.f, Wake.Throw - Dt * 2.2f);
	if (Wake.Box >= 0.f)
	{
		Wake.Box = FMath::Min(Wake.Box + Dt, 600.f);
		if (BoxWas < 4.f) { for (int32 i = 2; i < 5; ++i) { const float T = 0.6f + 0.9f * (i - 2) + 0.2f; if (BoxWas < T && Wake.Box >= T) { PlayOne(i % 2 ? TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Lamba_2") : TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Lamba_1"), 0.8f); } } LightSilo(); }
		if (!Wake.Hum) { Wake.Hum = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_UyHis")); }
		const float Warm = FMath::Clamp(Wake.Box / TubeWarm, 0.f, 1.f);
		if (Wake.Hum) { Wake.Hum->SetVolumeMultiplier(FMath::Max((Wake.Line >= 0 ? 0.55f : 0.16f) * Warm * Warm, 0.001f)); }
		if (BoxWas < TubeWarm && Wake.Box >= TubeWarm) { UE_LOG(LogA9Wake, Display, TEXT("[A9] UYANIS lambalar sicak")); }
	}
	// Duş: su sesi ve Thomas'ın yorumu; yorum yalnız suyun altındaysa ve bir kez.
	Wake.Pull = FMath::Max(0.f, Wake.Pull - Dt * 1.8f);
	if (Wake.bRain && !Wake.Drops) { Wake.Drops = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_UySu")); }
	if (Wake.Drops)
	{
		const double Rr = FMath::DegreesToRadians(RainA);
		const double Far = FVector::Dist2D(InTunnelFrame(WalkAt) - WakeSiloAt, FVector((RainR - 0.55) * FMath::Cos(Rr), (RainR - 0.55) * FMath::Sin(Rr), 0.0));
		Wake.Drops->SetVolumeMultiplier(Wake.bRain ? static_cast<float>(FMath::Clamp(1.1 / (1.0 + 0.35 * Far), 0.05, 1.0)) : 0.001f);
	}
	if (Wake.Cold > 0.f && (Wake.Cold -= Dt) <= 0.f)
	{
		const uint32 Bit = Wake.bRain ? 2u : 4u;
		if (!(Wake.Said & Bit) && Wake.Line < 0 && (Wake.bRain || (Wake.Said & 2u)))
		{
			Wake.Said |= Bit;
			if (Wake.bRain) { IndoorSay(TEXT("SW_SL_UyD_0"), TEXT("THOMAS"), TEXT("Cold! Cold. Cold. Good pressure, though."), false); }
			else { IndoorSay(TEXT("SW_SL_UyD_1"), TEXT("THOMAS"), TEXT("Nora will ask. I'll say it rained."), false); }
		}
	}
	if (Wake.Wait > 0.f) { Wake.Wait -= Dt; }
	if (Wake.Line >= 0 && Wake.Wait <= 0.f)
	{
		if (Wake.Line == 4 && SiloOpen < 1.f) { if (!SiloTurn) { TurnSiloHatch(); } Wake.Wait = 0.5f; }        // "Look up": kapak açılana kadar bant susar
		else if (Wake.Line >= UE_ARRAY_COUNT(WakeLines))
		{
			Wake.Line = -1;
			Rec().bSiloAwake = true;
			UE_LOG(LogA9Wake, Display, TEXT("[A9] UYANIS tamam"));
		}
		else
		{
			const FWakeLine& L = WakeLines[Wake.Line];
			Wake.Wait = L.Gap + IndoorSay(L.Sound, L.bTape ? TEXT("THE NIGHT MAN, RECORDED") : TEXT("THOMAS"), L.Line, L.bTape || Wake.Line == 0);
			UE_LOG(LogA9Wake, Display, TEXT("[A9] UYANIS soz %d"), Wake.Line);
			++Wake.Line;
			if (Wake.Line == 1 && Rec().bSiloAwake) { Wake.Line = -1; }          // bant bir kez çalar; sonra mikrofon yalnız mikrofondur
		}
	}
	PoseWake();
}

/** Sınama: 1 vananın önü, 2 kutunun önü, 3 mikrofonun önü, 4 vanayı 6 sn çevir, 5 kullan, 6 lambalar sıcak, 0 yazı. */
FString AA9ExpeditionController::WakeTest(int32 K)
{
	auto Stand = [this](const FVector& P, double Z) { A9Base::SiloHigh() = Z; PutWalker(WakeSiloAt + P); };
	if (K == 1) { const FVector P = OnWall(ValveA, 0.0); Stand(P * (20.85 / WakeWall), ValveZ); }
	else if (K == 2) { const FVector P = OnWall(BoxA, 0.0); Stand(P * (20.85 / WakeWall), BoxZ); }
	else if (K == 3) { Stand(MikeAt + FVector(1.0, 0.0, 0.0), 0.0); }
	else if (K == 7) { const double Rr = FMath::DegreesToRadians(RainA); Stand(FVector((RainR - 1.0) * FMath::Cos(Rr), (RainR - 1.0) * FMath::Sin(Rr), 0.0), 0.0); }
	else if (K == 4) { Wake.Test = 6.f; }
	else if (K == 5) { UseWake(); }
	else if (K == 6) { Wake.Box = FMath::Max(Wake.Box, TubeWarm); }
	return FString::Printf(TEXT("UYANIS yakin %d, vana %.2f, hava %.0f psi, kutu %.1f, satir %d, kapak %.2f, yuksek %.2f"), NearWake(), Wake.Turn, Wake.Air, Wake.Box, Wake.Line, SiloOpen, A9Base::SiloHigh());
}
