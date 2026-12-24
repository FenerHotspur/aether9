// A9Fall.cpp

#include "Player/A9Fall.h"

#include "HAL/IConsoleManager.h"
#include "Player/A9VisorDust.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Expedition/A9SurfaceAstronaut.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Fall, Log, All);

namespace
{
	constexpr double MoonG = 162.0, EyeFall = 128.0;          // cm/s2; ayakta göz ile yerdeki göz arası, cm
	constexpr double KneelAt = -62.0;
	constexpr float LimpSeconds = 24.f;

	float MotionScale()
	{
		static const IConsoleVariable* V = nullptr;
		if (!V) { V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Sarsinti")); }
		return V ? FMath::Clamp(V->GetFloat() / 100.f, 0.f, 1.f) : 1.f;
	}
}

void UA9Fall::Go(EState S) { State = S; T = 0.f; }

void UA9Fall::OnStep(double Speed, const FVector& Way, double DownSlope, double Edge, bool bRock, double Harder)
{
	if (State != EState::Walk) { return; }
	// Yürüyen düşmez: Apollo yürüyüşlerinde düşmelerin hepsi acele ederken, eğilirken ya da eğimde oldu.
	const double Haste = FMath::Clamp((Speed - 190.0) / 140.0, 0.0, 1.0);
	const double Lift = FMath::Lerp(16.0, 9.0, Haste);         // ayağın yerden kalkışı, cm: hızlı ve uzun adımda ayak yere yakın geçer
	const bool bCaught = Haste > 0.25 && Edge > Lift && Edge < 60.0;
	const double Lean = FMath::Max(0.0, FMath::Abs(DownSlope) - 13.0) / 24.0;
	Unsteady += static_cast<float>(Haste * Lean * Harder * 0.42);
	if (bCaught) { Unsteady += static_cast<float>(0.75 * Harder * (0.6 + 0.4 * Haste)); bRockHit = bRock; }
	if (Unsteady < 1.f) { return; }
	Side = Clock - FMath::FloorToFloat(Clock) > 0.5f ? 1.f : -1.f;
	FallSpeed = Speed;
	bSlow = false;
	if (!bCaught) { bRockHit = false; }
	Go(EState::Stumble);
	if (OnSound) { OnSound(TEXT("SW_DU_Tokez"), 0.7f); }
	UE_LOG(LogA9Fall, Display, TEXT("[A9] TÖKEZLEME: hız %.0f, eğim %.0f, basamak %.0f, kaya %d"), Speed, DownSlope, Edge, bRock);
}

void UA9Fall::Drop(double Speed, bool bRock)
{
	FallSpeed = Speed;
	bRockHit = bRock;
	DropV = 0.0;
	++Falls;
	Go(EState::Falling);
}

void UA9Fall::Filter(FVector2D& Move, bool& bRun, bool& bJump, bool& bUse)
{
	if (State == EState::Walk) { return; }
	if (State == EState::Stumble)
	{
		// Kurtulma: çubuğu bırakan ya da koşmayı kesen toparlanır.
		if (Move.Size() < 0.35 || !bRun) { bSlow = true; }
		bJump = false;
		return;
	}
	if (State == EState::Kneel && (bUse || Move.X > 0.5)) { bUp = true; }
	Move = FVector2D::ZeroVector;
	bRun = bJump = bUse = false;
}

float UA9Fall::Pace() const
{
	if (State == EState::Stumble) { return 0.8f; }
	return 1.f - 0.38f * FMath::Clamp(Limp / LimpSeconds, 0.f, 1.f);
}

FRotator UA9Fall::EyeTurn() const
{
	const float K = MotionScale();
	const float Wob = State == EState::Walk ? Unsteady * 2.2f * FMath::Sin(Clock * 5.1f) + 0.9f * (Limp / LimpSeconds) * FMath::Sin(Clock * 2.3f) : 0.f;
	return FRotator(PitchNow + Fear * 0.35f * K * FMath::Sin(Clock * 2.9f), Fear * 0.25f * K * FMath::Sin(Clock * 1.7f), (RollNow + Wob) * K);
}

void UA9Fall::HoldPatch(float Dt, bool bHeld)
{
	if (!bHeld || !Hull.CanPatch() || State >= EState::Falling && State != EState::Kneel && State != EState::Down) { PatchT = FMath::Max(0.f, PatchT - Dt * 2.f); return; }
	if (PatchT <= 0.f && OnSound) { OnSound(TEXT("SW_DU_Yama"), 0.6f); }
	PatchT += Dt;
	if (PatchT < FA9SuitHull::PatchSeconds) { return; }
	PatchT = 0.f;
	Hull.Patch();
	if (OnNote) { OnNote(TEXT("The patch holds. Go back and change the visor")); }
	UE_LOG(LogA9Fall, Display, TEXT("[A9] YAMA tuttu: kalan yama %d, kaçak katı %.2f"), Hull.Patches, Hull.Burn());
}

FString UA9Fall::Prompt() const
{
	if (Hull.CanPatch() && (State == EState::Walk || State == EState::Kneel)) { return TEXT("F: Hold the patch on the visor"); }
	return State == EState::Kneel ? FString(TEXT("E: Stand up")) : FString();
}

void UA9Fall::Step(float Dt, bool bOnGround, double SafeHoleMm)
{
	Clock += Dt;
	T += Dt;
	HitMax = SafeHoleMm;
	Hull.Step(Dt);
	Limp = FMath::Max(0.f, Limp - Dt);
	if (State == EState::Walk) { Unsteady = FMath::Max(0.f, Unsteady - Dt * 0.55f); }
	const float Calm = Hull.Stage() >= EA9Visor::SealCompromise && !Hull.bPatched ? 0.45f : 0.f;
	Fear = FMath::FInterpConstantTo(Fear, IsDown() ? FMath::Max(Fear, 0.7f) : Calm, Dt, 0.05f);
	float WantP = 0.f, WantR = 0.f;
	switch (State)
	{
	case EState::Walk: Drop0 = FMath::FInterpTo(Drop0, 0.0, static_cast<double>(Dt), 6.0); break;
	case EState::Stumble:
		WantP = -13.f; WantR = 5.f * Side;
		if (T > 0.65f)
		{
			if (bSlow) { ++Saves; Unsteady = 0.35f; Limp = FMath::Max(Limp, 3.f); Go(EState::Walk); UE_LOG(LogA9Fall, Display, TEXT("[A9] Toparlandı")); }
			else { Drop(FallSpeed, bRockHit); }
		}
		break;
	case EState::Falling:
	{
		// Göz Ay'ın çekimiyle düşer: 1,26 saniye.
		DropV += MoonG * Dt;
		Drop0 -= DropV * Dt;
		WantP = -58.f * static_cast<float>(FMath::Clamp(-Drop0 / EyeFall, 0.0, 1.0)); WantR = 11.f * Side;
		if (Drop0 > -EyeFall) { break; }
		Drop0 = -EyeFall;
		// Çarpma hızı: düşey ve taşınan yatay hızın bir bölümü. Toparlanmaya çalışan elleriyle karşılar.
		const double Ms = FMath::Sqrt(FMath::Square(DropV) + FMath::Square(FallSpeed * 0.75)) * 0.01;
		const float Hurt = FA9SuitHull::Impact(static_cast<float>(Ms), bSlow ? 0.2f : 0.7f, bRockHit);
		Hull.Where = FVector2D(0.5 + 0.17 * Side, 0.40 + 0.1 * FMath::Sin(Clock * 7.f));
		const bool bWorse = Hull.Hit(Hurt, static_cast<float>(HitMax));
		Fear = 1.f;
		if (OnSound) { OnSound(TEXT("SW_DU_Darbe"), FMath::Clamp(0.5f + static_cast<float>(Ms) * 0.12f, 0.5f, 1.f)); if (bWorse) { OnSound(TEXT("SW_DU_Cam"), 0.8f); } }
		if (Visor.IsValid()) { Visor->Add(bRockHit ? 0.10f : 0.24f); }
		UE_LOG(LogA9Fall, Display, TEXT("[A9] DÜŞTÜ: çarpma %.2f m/s, kaya %d, cam payı %.2f, kademe %s, delik %.2f mm"), Ms, bRockHit, Hurt, FA9SuitHull::Name(Hull.Stage()), Hull.HoleMm);
		DropV = -DropV * 0.18;
		bReached = bUp = false;
		Go(EState::Down);
		break;
	}
	case EState::Down:
		// Hafif sekme, sersemlik; sonra el camı yoklar.
		DropV += MoonG * Dt; Drop0 = FMath::Max(-EyeFall, Drop0 - DropV * Dt);
		WantP = T < 1.7f ? -48.f : -16.f; WantR = 13.f * Side * (T < 1.7f ? 1.f : 0.6f);
		if (T > 1.7f && !bReached)
		{
			bReached = true;
			if (Visor.IsValid()) { Visor->Wipe(); }
			if (OnNote && Hull.Stage() != EA9Visor::Intact) { OnNote(Hull.Stage() >= EA9Visor::SealCompromise ? TEXT("The suit is leaking. Hold a patch on the crack") : Hull.Stage() == EA9Visor::StructuralCrack ? TEXT("The visor is cracked. It holds. Do not fall again") : TEXT("Fresh scratches on the visor. The seal holds")); }
		}
		if (T > 3.1f) { Go(EState::Kneel); }
		break;
	case EState::Kneel:
		Drop0 = FMath::FInterpTo(Drop0, KneelAt, static_cast<double>(Dt), 1.7);
		WantP = -8.f; WantR = 3.f * Side;
		if ((bUp && T > 0.7f) || T > 25.f) { Go(EState::Rise); if (OnSound) { OnSound(TEXT("SW_DU_Kalk"), 0.5f); } }
		break;
	case EState::Rise:
	{
		// Zorlanarak: yarı yolda bir an duraklar.
		const double K = FMath::Clamp(static_cast<double>(T) / 2.3, 0.0, 1.0), E = K < 0.5 ? 0.55 * FMath::SmoothStep(0.0, 0.42, K) : 0.55 + 0.45 * FMath::SmoothStep(0.58, 1.0, K);
		Drop0 = FMath::Lerp(KneelAt, 0.0, E);
		WantP = -10.f * static_cast<float>(1.0 - E); WantR = -4.f * Side * static_cast<float>(FMath::Sin(K * UE_DOUBLE_PI));
		if (K >= 1.0) { Unsteady = 0.f; Limp = LimpSeconds; Go(EState::Walk); }
		break;
	}
	}
	const float Rate = State == EState::Falling ? 5.f : State == EState::Down ? 2.2f : 3.f;
	PitchNow = FMath::FInterpTo(PitchNow, WantP, Dt, Rate);
	RollNow = FMath::FInterpTo(RollNow, WantR, Dt, Rate);
	// Kaçağın tıslaması: elbisenin içinde duyulur, dışarıda değil.
	if (Hull.HoleMm > 0.f && !Hull.bPatched) { Hiss -= Dt; if (Hiss <= 0.f && OnSound) { Hiss = 2.9f; OnSound(TEXT("SW_DU_Tislama"), FMath::Clamp(Hull.HoleMm * 0.4f, 0.12f, 0.5f)); } } else { Hiss = 0.f; }
}

FString UA9Fall::Debug() const
{
	static const TCHAR* const N[] = { TEXT("yürüyor"), TEXT("tökezliyor"), TEXT("düşüyor"), TEXT("yerde"), TEXT("dizde"), TEXT("kalkıyor") };
	return FString::Printf(TEXT("DÜŞME %s, dengesizlik %.2f, düşme %d, kurtulma %d | cam %s (%.2f), delik %.2f mm%s, basınç %.1f kPa, kat %.2f, yama %d, korku %.2f, tempo %.2f"), N[static_cast<int32>(State)], Unsteady, Falls, Saves, FA9SuitHull::Name(Hull.Stage()), Hull.Damage, Hull.HoleMm, Hull.bPatched ? TEXT(" yamalı") : TEXT(""), Hull.KPa, 1.f + Hull.Burn(), Hull.Patches, Fear, Pace());
}

bool UA9Fall::SelfTest(FString& Out)
{
	FString Bad;
	auto Say = [&](bool b, const TCHAR* N) { if (!b) { Bad += FString(TEXT(" ")) + N; } };
	auto Make = []() { return NewObject<UA9Fall>(GetTransientPackage()); };
	const FVector X = FVector::ForwardVector;
	// Yürüyen hiç düşmez; düz yerde koşan da düşmez.
	UA9Fall* A = Make();
	for (int32 i = 0; i < 4000; ++i) { A->OnStep(170.0, X, 25.0, 12.0, true, 1.5); A->Step(0.4f, true, 9.0); }
	for (int32 i = 0; i < 4000; ++i) { A->OnStep(330.0, X, 5.0, 2.0, false, 1.0); A->Step(0.45f, true, 9.0); }
	Say(A->Falls == 0 && A->State == EState::Walk, TEXT("duz"));
	// Dik inişte koşan düşer; işareti gören ve yavaşlayan kurtulur.
	auto Run = [&](bool bCareful)
	{
		UA9Fall* F = Make();
		for (int32 i = 0; i < 60 && F->Falls + F->Saves == 0; ++i)
		{
			F->OnStep(330.0, X, 26.0, 11.0, true, 1.0);
			for (int32 k = 0; k < 9; ++k) { FVector2D M(1, 0); bool bRun = true, bJump = false, bUse = false; if (bCareful && F->State == EState::Stumble) { M = FVector2D::ZeroVector; } F->Filter(M, bRun, bJump, bUse); F->Step(0.05f, true, 9.0); }
		}
		return F;
	};
	Say(Run(false)->Falls == 1, TEXT("dusmedi"));
	Say(Run(true)->Saves == 1, TEXT("kurtulmadi"));
	// Döngü kapanır: oyuncu hiçbir şeye basmasa da kalkar; basınca hemen kalkar. Kilitlenme yok.
	for (const bool bPress : { false, true })
	{
		UA9Fall* F = Make();
		F->Drop(300.0, true);
		float Sec = 0.f;
		for (; Sec < 60.f && F->State != EState::Walk; Sec += 0.05f) { FVector2D M(0, 0); bool r = false, j = false, u = bPress; F->Filter(M, r, j, u); F->Step(0.05f, true, 9.0); }
		Say(bPress ? Sec < 9.f : Sec < 34.f, TEXT("kalkma"));
		Say(F->Pace() < 0.7f && F->Hull.Stage() >= EA9Visor::MicroCrack, TEXT("sonrasi"));
		for (int32 i = 0; i < 600; ++i) { F->Step(0.05f, true, 9.0); }
		Say(F->Pace() > 0.99f && FMath::Abs(F->EyeOffset().Z) < 1.0, TEXT("toparlanma"));
	}
	Out = Bad.IsEmpty() ? FString(TEXT("yürüyen düşmez, inişte koşan düşer, yavaşlayan kurtulur, her düşen kalkar")) : TEXT("SORUN:") + Bad;
	return Bad.IsEmpty();
}

namespace
{
	FAutoConsoleCommandWithWorldAndArgs CmdFall(TEXT("a9.Dusme"), TEXT("Düşme: durum | dusur <m/s> <0|1 kaya> | hasar <0-1>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			for (TActorIterator<AA9SurfaceAstronaut> It(World); World && It; ++It)
			{
				UA9Fall* F = It->GetFall();
				if (!F) { return; }
				if (Args.Num() > 1 && Args[0] == TEXT("dusur")) { F->Drop(FCString::Atod(*Args[1]) * 100.0, Args.Num() > 2 && Args[2] == TEXT("1")); }
				else if (Args.Num() > 1 && Args[0] == TEXT("hasar")) { F->Hull.Hit(FCString::Atof(*Args[1]), FA9SuitHull::SafeHole(It->SecondsLeft(), It->SecondsHome())); }
				UE_LOG(LogA9Fall, Display, TEXT("[A9] %s"), *F->Debug());
				return;
			}
		}));
}
