// A9SuitHull.cpp

#include "Health/A9SuitHull.h"

EA9Visor FA9SuitHull::Stage() const
{
	return Damage < 0.10f ? EA9Visor::Intact : Damage < 0.32f ? EA9Visor::MicroCrack : Damage < 0.60f ? EA9Visor::StructuralCrack : Damage < 0.86f ? EA9Visor::SealCompromise : EA9Visor::CriticalBreach;
}

float FA9SuitHull::Impact(float SpeedMs, float Face, bool bRock)
{
	// Enerjiyle artar. Gevşek regolit darbeyi yutar; kayanın temas alanı küçüktür.
	const float Energy = FMath::Square(FMath::Max(0.f, SpeedMs - 0.8f) / 3.f);
	return FMath::Clamp(Energy * (bRock ? 0.80f : 0.20f) * FMath::Lerp(0.35f, 1.f, FMath::Clamp(Face, 0.f, 1.f)), 0.f, 0.5f);
}

float FA9SuitHull::LeakKgS(float Hole, float P)
{
	const double A = UE_DOUBLE_PI * FMath::Square(Hole * 0.0005);
	return static_cast<float>(A * P * 1000.0 * 0.6847 / FMath::Sqrt(259.8 * 290.0));
}

float FA9SuitHull::Burn() const { return LeakKgS(HoleMm, KPa) / MetabolicKgS * (bPatched ? 0.06f : 1.f); }

float FA9SuitHull::SafeHole(double Have, double Need)
{
	// Have: bugünkü tüketimle kalan süre. 1 + Burn <= Have / (Need * 1.35)
	const double Room = Have / FMath::Max(Need * 1.35, 1.0) - 1.0;
	if (Room <= 0.0) { return 0.f; }
	const double One = LeakKgS(1.f, SuitKPa) / MetabolicKgS;      // 1 mm deliğin katı
	return static_cast<float>(FMath::Sqrt(Room / One));
}

bool FA9SuitHull::Hit(float Amount, float MaxHole)
{
	const EA9Visor Was = Stage();
	Damage = FMath::Min(1.f, Damage + FMath::Clamp(Amount, 0.f, 0.5f));
	const EA9Visor Now = Stage();
	if (Now >= EA9Visor::SealCompromise)
	{
		const float Want = Now == EA9Visor::CriticalBreach ? 1.35f : 0.70f, Hole = FMath::Min(Want, FMath::Max(MaxHole, 0.f));
		if (Hole > HoleMm) { HoleMm = Hole; bPatched = false; }
		// Dönüş payı kalmıyorsa delik açılmaz: hasar bir alt kademede durur.
		if (HoleMm < 0.15f) { HoleMm = 0.f; Damage = 0.595f; }
	}
	return Stage() != Was;
}

void FA9SuitHull::Patch()
{
	if (!CanPatch()) { return; }
	--Patches;
	bPatched = true;
}

void FA9SuitHull::Step(float Dt)
{
	// Regülatör deliği besler: basınç yalnız biraz sarkar.
	const float Sag = FMath::Clamp(LeakKgS(HoleMm, SuitKPa) * (bPatched ? 0.06f : 1.f) / 1.0e-4f, 0.f, 1.5f) * 2.2f;
	KPa = FMath::FInterpTo(KPa, SuitKPa - Sag, Dt, 0.35f);
}

const TCHAR* FA9SuitHull::Name(EA9Visor V)
{
	static const TCHAR* const N[] = { TEXT("Visor sound"), TEXT("Visor scratched"), TEXT("Visor cracked"), TEXT("Slow leak"), TEXT("Fast leak") };
	return N[static_cast<int32>(V)];
}

bool FA9SuitHull::SelfTest(FString& Out)
{
	bool bOk = true;
	FString Bad;
	auto Say = [&](bool b, const TCHAR* N) { if (!b) { bOk = false; Bad += FString(TEXT(" ")) + N; } };
	// Yürürken toza düşme: cam en çok çizilir. Koşarken kayaya: çatlar ama delinmez.
	FA9SuitHull A;
	A.Hit(Impact(2.3f, 0.4f, false), 9.f);
	Say(A.Stage() <= EA9Visor::MicroCrack && A.HoleMm == 0.f, TEXT("toz"));
	FA9SuitHull B;
	B.Hit(Impact(9.f, 1.f, true), 9.f);
	Say(B.Stage() == EA9Visor::StructuralCrack && B.HoleMm == 0.f, TEXT("tek-dusme"));
	// Aynı kaskla sürdürülürse kademeler sırayla gelir.
	FA9SuitHull C;
	TArray<EA9Visor> Seen;
	for (int32 i = 0; i < 40; ++i) { C.Hit(0.05f, 9.f); if (Seen.Num() == 0 || Seen.Last() != C.Stage()) { Seen.Add(C.Stage()); } }
	Say(Seen.Num() == 5 && C.HoleMm > 1.f, TEXT("kademe"));
	// Kaçak: 0,7 mm delik saatte 0,09 kg'dan az fazlası; yama keser.
	const float Slow = LeakKgS(0.7f, SuitKPa) * 3600.f, Fast = LeakKgS(1.35f, SuitKPa) * 3600.f;
	Say(Slow > 0.06f && Slow < 0.12f && Fast > 0.25f && Fast < 0.42f, TEXT("akis"));
	const float Open = C.Burn();
	C.Patch();
	Say(C.Burn() < Open * 0.1f && C.Patches == 1 && !C.CanPatch(), TEXT("yama"));
	C.Hit(0.3f, 9.f);
	for (int32 i = 0; i < 200; ++i) { C.Step(0.1f); }
	Say(C.KPa > 20.f && C.KPa <= SuitKPa, TEXT("basinc"));
	// Adil pay: hangi uzaklıkta delinirse delinsin, yamasız da dönülür.
	int32 Fair = 0, All = 0;
	for (double Have = 60.0; Have < 1500.0; Have += 90.0)
	{
		for (double Need = 20.0; Need < Have; Need += 60.0)
		{
			FA9SuitHull D;
			D.Damage = 0.84f;
			D.Hit(0.5f, SafeHole(Have, Need));
			++All;
			Fair += Have / (1.0 + D.Burn()) >= Need * 1.2 || D.HoleMm == 0.f ? 1 : 0;
		}
	}
	Say(Fair == All, TEXT("adil"));
	C.Repair();
	Say(C.Stage() == EA9Visor::Intact && C.Patches == 2 && C.HoleMm == 0.f, TEXT("onarim"));
	Out = FString::Printf(TEXT("yavaş kaçak %.2f kg/sa, hızlı %.2f kg/sa, dönüş payı %d / %d%s"), Slow, Fast, Fair, All, *Bad);
	return bOk;
}
