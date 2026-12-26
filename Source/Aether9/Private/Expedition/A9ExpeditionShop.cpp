// A9ExpeditionShop.cpp : ELEKTRİK ATÖLYESİ (Tools/a9_el_atolye.py), Hangar B'nin batı kapısı. Osiloskop ve ölçü aleti çalışır: prob dört uca sırayla takılır, ekran ve ibre o ucun gerçek değerini gösterir.
// 0: 28 V doğru akım barası (üç fazlı doğrultucunun 360 Hz dalgası), 1: 400 Hz evirici 115 V etkin, 2: 5 V telemetri darbeleri, 3: giysi elektrodu: oyuncunun kendi kalbi.
// Nabız uydurma değildir: son dakikalarda ne kadar koştuysa odur (durunca yavaşça iner). Gerçekçilik kaydı: Documentation/REALISM_REGISTER.md.

#include "Expedition/A9ExpeditionController.h"

#include "Components/StaticMeshComponent.h"
#include "Expedition/A9ExpeditionRooms.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Shop, Log, All);

namespace
{
	constexpr int32 Leads = 4;
	struct FShopLead { const TCHAR* Name; float Volts, FullScale; const TCHAR* Sound; const TCHAR* Line; };
	/** Volts: ölçü aletinin gördüğü; FullScale: aletin o uçta seçili kademesi. */
	const FShopLead ShopLeads[Leads] = {
		{ TEXT("28 V bus"), 28.1f, 50.f, TEXT("SW_EL_Tom_0"), TEXT("Twenty-eight volts. Flat as Florida.") },
		{ TEXT("400 Hz inverter"), 115.2f, 250.f, TEXT("SW_EL_Tom_1"), TEXT("Four hundred cycles. A mosquito with a pension.") },
		{ TEXT("Telemetry"), 2.5f, 10.f, TEXT("SW_EL_Tom_2"), TEXT("That's the ship talking. It never asks how you are.") },
		{ TEXT("Suit lead"), 0.0f, 2.5f, TEXT("SW_EL_Tom_3"), TEXT("That's me. It looks busy.") } };
	const FVector2D ScopeAt(0.10, -2.05);
	const FVector ScopeSpot(0.10, -2.05, 0.92), MeterSpot(0.62, -2.13, 0.92);          // Tools/a9_el_atolye.py YER ile aynı
	/** İnterkom: her basışta bir çift söz. Sesler SW_EL_Dol_<sıra>; Dolores hoparlörden, Thomas odadan. Son çift tekrar edilmez: sonra yalnız cızırtı ve "I'm working." */
	struct FCallLine { bool bShe; const TCHAR* Line; float Gap; };
	const FCallLine CallLines[] = {
		{ false, TEXT("Electrical. Anybody there?"), 0.9f }, { true, TEXT("This is Dolores. No. What did you touch?"), 0.0f },
		{ false, TEXT("The scope."), 0.7f }, { true, TEXT("Then it works. Go to the Moon."), 0.0f },
		{ true, TEXT("Thomas. You have to let go of the button."), 0.0f },
		{ true, TEXT("I'm working."), 0.0f } };
	constexpr int32 CallFirst[] = { 0, 2, 4, 5 };
	constexpr double ScopeTurn = 0.10, MeterTurn = -0.16;                                // radyan
}

bool AA9ExpeditionController::NearScope() const
{
	if (!A9Rooms::InShop()) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	const FVector2D P = A9Rooms::ToRoom(L.X, L.Y);
	return P.X > -0.55 && P.X < 1.05 && P.Y < -1.05;
}

bool AA9ExpeditionController::NearCallbox() const
{
	if (!A9Rooms::InShop()) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	const FVector2D P = A9Rooms::ToRoom(L.X, L.Y);
	return P.X < -3.05 && FMath::Abs(P.Y - 0.24) < 0.55;
}

/** Bas-konuş: hoparlör tıklar, söz sırayla gider gelir. Konuşma sürerken basmak bir şey yapmaz. */
void AA9ExpeditionController::PushToTalk()
{
	if (!NearCallbox() || CallAt >= 0) { return; }
	CallAt = CallFirst[FMath::Min(CallTurn, 3)];
	++CallTurn;
	CallWait = 0.45f;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EL_Bas"), 0.8f);
	UE_LOG(LogA9Shop, Display, TEXT("[A9] INTERKOM basildi, soz %d"), CallAt);
}

void AA9ExpeditionController::MoveProbe()
{
	if (!NearScope() || ShopSwap > 0.f) { return; }
	ShopLead = (ShopLead + 1) % Leads;
	ShopSwap = 0.55f;                                                          // prob çıkar, öbür uca girer: bu sürede ekran boştur
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EL_Prob"), 0.7f);
	UE_LOG(LogA9Shop, Display, TEXT("[A9] PROB %d %s, %.1f V, nabiz %.0f"), ShopLead, ShopLeads[ShopLead].Name, ShopLeads[ShopLead].Volts, ShopPulse);
}

void AA9ExpeditionController::TickShop(float Dt)
{
	// Nabız: yürüyüşün hızından, birinci derece gecikmeyle. Çıkış hızlı (18 sn), iniş yavaş (45 sn).
	const FVector Now = InTunnelFrame(WalkAt);
	const double Speed = FVector::Dist2D(Now, ShopWas) / FMath::Max(Dt, 0.001f);
	ShopWas = Now;
	const float Want = bDriving || Speed > 9.0 ? 72.f : 64.f + 62.f * static_cast<float>(FMath::Clamp((Speed - 0.6) / 3.6, 0.0, 1.0));
	ShopPulse += (Want - ShopPulse) * (1.f - FMath::Exp(-Dt / (Want > ShopPulse ? 18.f : 45.f)));
	if (!A9Rooms::InShop()) { ShopTrace = nullptr; ShopNeedle = nullptr; ShopLead = 0; CallAt = -1; return; }
	if (!ShopTrace)
	{
		auto Part = [&](const TCHAR* Name, const FVector& Spot, double Turn, const FVector& Off)
		{
			// Parçanın kendi ekseni: yüzü -Y. Tezgâhta yarım tur ve küçük bir dönüş alır.
			const double A = PI + Turn;
			const FVector At(Spot.X + Off.X * FMath::Cos(A) - Off.Y * FMath::Sin(A), Spot.Y + Off.X * FMath::Sin(A) + Off.Y * FMath::Cos(A), Spot.Z + Off.Z);
			return AddRoomPart(Name, At, FMath::RadiansToDegrees(A));
		};
		ShopTrace = Part(TEXT("SM_EL_Iz"), ScopeSpot, ScopeTurn, FVector(-0.0543, -0.0025, 0.1908));
		ShopNeedle = Part(TEXT("SM_EL_Ibre"), MeterSpot, MeterTurn, FVector(-0.0005, -0.0022, 0.1186));
		ShopBase = ShopNeedle ? ShopNeedle->GetRelativeRotation().Quaternion() : FQuat::Identity;
		ShopNeedleAt = 0.f; ShopSwap = 0.f;
		if (!ShopTrace || !ShopNeedle) { UE_LOG(LogA9Shop, Error, TEXT("[A9] EKSIK MODEL: osiloskop izi ya da ibre")); return; }
	}
	if (CallAt >= 0 && (CallWait -= Dt) <= 0.f)
	{
		const FCallLine& C = CallLines[CallAt];
		CallWait = IndoorSay(FString::Printf(TEXT("SW_EL_Dol_%d"), CallAt), C.bShe ? TEXT("DOLORES, ELECTRICAL SHOP") : TEXT("THOMAS"), C.Line, C.bShe) + C.Gap;
		CallAt = C.Gap > 0.f ? CallAt + 1 : -1;
	}
	ShopBeat = FMath::Fmod(ShopBeat + Dt * ShopPulse / 60.0, 4096.0);
	const bool bSwap = ShopSwap > 0.f;
	if (bSwap && (ShopSwap -= Dt) <= 0.f && !(ShopSaid & (1u << ShopLead)))
	{
		ShopSaid |= 1u << ShopLead;
		IndoorSay(ShopLeads[ShopLead].Sound, TEXT("THOMAS"), ShopLeads[ShopLead].Line, false);
	}
	// İbre: yaylı ve hafif sönümlü döner bobin; hedefi geçer, geri gelir.
	const float Goal = bSwap ? 0.f : ShopLeads[ShopLead].Volts / ShopLeads[ShopLead].FullScale + (ShopLead == 3 ? 0.f : 0.0015f * FMath::Sin(Clock * 2.1f));
	const float H = FMath::Min(Dt, 0.033f);
	ShopNeedleGo += ((Goal - ShopNeedleAt) * 170.f - ShopNeedleGo * 14.f) * H;
	ShopNeedleAt = FMath::Clamp(ShopNeedleAt + ShopNeedleGo * H, -0.02f, 1.04f);
	ShopNeedle->SetRelativeRotation(ShopBase * FRotator(46.0 - 92.0 * ShopNeedleAt, 0.0, 0.0).Quaternion());
	ShopTrace->SetCustomPrimitiveDataFloat(4, bSwap ? 9.f : static_cast<float>(ShopLead));
	ShopTrace->SetCustomPrimitiveDataFloat(5, ShopPulse);
	ShopTrace->SetCustomPrimitiveDataFloat(6, static_cast<float>(FMath::Fmod(ShopBeat, 64.0)));
	ShopTrace->SetCustomPrimitiveDataFloat(7, static_cast<float>(FMath::Fmod(Clock, 600.f)));
}

/** Bilgisayar odası: bant dolapları işi parça parça okur (hızlanır, durur, geri sarar), saat bilgisayarın saatini gösterir. Yerler Tools/a9_bi_bilgi.py ile aynı. */
void AA9ExpeditionController::TickComputer(float Dt)
{
	if (!A9Rooms::InComputer()) { Reels.Reset(); return; }
	if (!Reels.Num())
	{
		for (int32 i = 0; i < 4; ++i)
		{
			const double X = -1.62 + 0.80 * i;
			Reels.Add(AddRoomPart(TEXT("SM_BI_MakaraA"), FVector(X - 0.1625, 1.897, 1.3996), 0.0));
			Reels.Add(AddRoomPart(TEXT("SM_BI_MakaraB"), FVector(X + 0.1560, 1.897, 1.3986), 0.0));
			ReelGo[i] = 0.0; ReelRest[i] = 0.6f * i;
		}
		Reels.Add(AddRoomPart(TEXT("SM_BI_Akrep"), FVector(3.946, 0.95, 2.34), -90.0));
		Reels.Add(AddRoomPart(TEXT("SM_BI_Yelkovan"), FVector(3.943, 0.95, 2.34), -90.0));
		for (UStaticMeshComponent* C : Reels) { if (!C) { UE_LOG(LogA9Shop, Error, TEXT("[A9] EKSIK MODEL: makara ya da saat kolu")); Reels.Reset(); return; } }
		ReelYaw = Reels[0]->GetRelativeRotation().Yaw;
	}
	auto Spin = [](UStaticMeshComponent* C, double Base, double Deg) { C->SetRelativeRotation(FQuat(FVector::UpVector, FMath::DegreesToRadians(Base)) * FQuat(FVector::RightVector, FMath::DegreesToRadians(Deg))); };
	for (int32 i = 0; i < 4; ++i)
	{
		// Bir kayıt okunur: 0,1-0,9 sn sürer, sonra kısa bekleyiş; ara sıra uzun geri sarma. Motor saniyenin onda birinde tam hıza çıkar.
		if ((ReelRest[i] -= Dt) <= 0.f)
		{
			const bool bRun = FMath::Abs(ReelGo[i]) < 1.0;
			const bool bBack = bRun && FMath::FRand() < 0.07f;
			ReelGo[i] = bRun ? (bBack ? -620.0 : 260.0) : 0.0;
			ReelRest[i] = bRun ? (bBack ? FMath::FRandRange(2.5f, 5.f) : FMath::FRandRange(0.12f, 0.9f)) : FMath::FRandRange(0.10f, 1.6f);
		}
		ReelTurn[i] = FMath::Fmod(ReelTurn[i] + ReelGo[i] * Dt, 360.0);
		Spin(Reels[2 * i], ReelYaw, ReelTurn[i]);
		Spin(Reels[2 * i + 1], ReelYaw, ReelTurn[i] * 1.0);
	}
	const FDateTime Now = FDateTime::Now();
	const double Min = Now.GetMinute() + Now.GetSecond() / 60.0;
	Spin(Reels[8], ReelYaw + 90.0, 30.0 * ((Now.GetHour() % 12) + Min / 60.0));
	Spin(Reels[9], ReelYaw + 90.0, 6.0 * Min);
}
