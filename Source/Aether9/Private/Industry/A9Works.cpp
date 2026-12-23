// A9Works.cpp

#include "Industry/A9Works.h"

#include "Industry/A9Geology.h"
#include "Moonbase/A9BaseSim.h"

namespace
{
	// Oksidin içindeki oksijen payı: FeO 16.00/71.84, Al2O3 48.00/101.96.
	constexpr float OxInFeO = 0.2227f, OxInAl2O3 = 0.4707f;
	// Temel toprakta metal tanesi (olgun toprak) ve göktaşlı yerde (oyun değeri).
	constexpr float GrainSoil = 0.004f, GrainRich = 0.015f;

	struct FWorksMission { const TCHAR* Name; float Need; const TCHAR* Unit; float Reward, Science; };
	const FWorksMission& WorksMission(int32 P)
	{
		static const FWorksMission L[] = {
			{ TEXT("First Lunar Iron"), 10.f, TEXT("kg"), 60.f, 15.f },
			{ TEXT("Metal from the Sky"), 10.f, TEXT("kg"), 50.f, 20.f },
			{ TEXT("First Light Metal"), 20.f, TEXT("kg"), 80.f, 25.f },
			{ TEXT("The First Paved Path"), static_cast<float>(A9Works::PathSlabs), TEXT("slabs"), 60.f, 10.f } };
		return L[P];
	}
	float& WorksTotal(FA9WorksRecord& W, int32 P) { return P == A9Works::Melt ? W.Iron : (P == A9Works::Magnet ? W.Nickel : W.Alloy); }
}

int32 A9Works::OreType(const FA9BaseRecord& B)
{
	const FA9IndustryRecord& I = B.Industry;
	return I.Sites.IsValidIndex(I.Works.Dig) ? I.Sites[I.Works.Dig].Type : 0;
}

bool A9Works::IsRock(int32 Type) { return Type == 1 || Type == 2 || Type == 4 || Type == 5; }

A9Works::FYield A9Works::Yield(int32 Process, int32 Type, float TakenKg)
{
	const FA9GeoType& T = A9Geo::Types()[Type];
	const float FeO = T.Ox[3] * 0.01f, Al = T.Ox[2] * 0.01f;
	FYield Y;
	switch (Process)
	{
	case Melt:      // yalnız demir oksit çözülür: silisyum daha yüksek gerilim ister
		Y.Oxygen = FeO * OxInFeO;
		Y.Iron = FeO - Y.Oxygen;
		Y.Kwh = Y.Oxygen * CellKwh + MeltKwh;
		break;
	case Magnet:
		Y.Nickel = IsRock(Type) ? 0.f : (Type == 6 && TakenKg < RichKg ? GrainRich : GrainSoil);
		Y.Kwh = MagnetKwh;
		break;
	case Salt:      // toprak katı kalır; alüminyum ve demir birlikte alaşım olur
		Y.Oxygen = FeO * OxInFeO + Al * OxInAl2O3;
		Y.Alloy = FeO + Al - Y.Oxygen;
		Y.Kwh = Y.Oxygen * SaltKwh;
		break;
	default:
		Y.Block = 1.f;
		Y.Kwh = SinterKwh;
		break;
	}
	return Y;
}

bool A9Works::Ready(const FA9BaseRecord& B) { return A9Base::Running(B, EA9Building::Isru) && A9Base::Running(B, EA9Building::Storage); }

const TCHAR* A9Works::Name(int32 P)
{
	static const TCHAR* L[] = { TEXT("Melt the soil"), TEXT("Pull out metal grains"), TEXT("Molten salt"), TEXT("Bake paving slabs") };
	return L[P];
}

FString A9Works::CanRun(const FA9BaseRecord& B, int32 P)
{
	if (!Ready(B)) { return A9Base::Running(B, EA9Building::Isru) ? TEXT("Needs STORAGE-09") : TEXT("Needs ISRU-04"); }
	if (P == Magnet && IsRock(OreType(B))) { return TEXT("Needs loose soil"); }
	if (P == Salt && !(B.Industry.Missions & 8)) { return TEXT("After: Ore Map"); }
	if (P == Salt && A9Geo::Types()[OreType(B)].Ox[2] < 15.f) { return TEXT("Too little aluminium here"); }
	if (P == Sinter && IsRock(OreType(B))) { return TEXT("Needs loose soil"); }
	if (P == Sinter && B.Industry.Works.Slabs >= PathSlabs) { return TEXT("The path is finished"); }
	return FString();
}

FString A9Works::OreName(const FA9BaseRecord& B)
{
	const FA9IndustryRecord& I = B.Industry;
	return I.Sites.IsValidIndex(I.Works.Dig) ? FString::Printf(TEXT("Site %d, %s"), I.Works.Dig + 1, A9Geo::Types()[OreType(B)].Name) : FString(TEXT("Soil at the base"));
}

void A9Works::NextOre(FA9BaseRecord& B)
{
	FA9IndustryRecord& I = B.Industry;
	for (int32 k = I.Works.Dig + 1; k < I.Sites.Num(); ++k) { if (I.Sites[k].Steps & A9Geo::Xrd) { I.Works.Dig = k; return; } }
	I.Works.Dig = -1;
}

float A9Works::Draw(const FA9BaseRecord& B, float Spare)
{
	const FA9WorksRecord& W = B.Industry.Works;
	// Önce akü yarıya kadar dolar, sonra fazlalık tesise gider.
	if (Spare <= 0.f || B.BatteryKwh < A9Base::BatteryMax(B) * 0.5f || !CanRun(B, W.Process).IsEmpty()) { return 0.f; }
	return FMath::Min(Spare, W.Process == Magnet ? MagnetKgh * MagnetKwh : PlantKw);
}

void A9Works::Tick(FA9BaseRecord& B, float H, float Kw, TArray<FString>& Out)
{
	FA9IndustryRecord& I = B.Industry;
	FA9WorksRecord& W = I.Works;
	if (Kw <= 0.f || H <= 0.f || W.Process >= ProcessCount) { return; }
	const int32 Type = OreType(B);
	const bool bSite = I.Sites.IsValidIndex(W.Dig);
	const FYield Y = Yield(W.Process, Type, bSite ? I.Sites[W.Dig].TakenKg : 0.f);
	// Aşınmış kırıcı ve elek aynı elektrikle daha az iş çıkarır.
	const float Kg = Kw * H / Y.Kwh * (1.f - 0.6f * W.Wear);
	W.FeedKg += Kg;
	W.Kwh += Kw * H;
	W.OxygenKg += Kg * Y.Oxygen;
	W.Iron += Kg * Y.Iron;
	W.Alloy += Kg * Y.Alloy;
	W.Nickel += Kg * Y.Nickel;
	W.Blocks += Kg * Y.Block;
	W.SlagKg += Kg * (1.f - Y.Oxygen - Y.Iron - Y.Alloy - Y.Nickel - Y.Block);
	B.LoxKg = FMath::Min(5000.f, B.LoxKg + Kg * Y.Oxygen);
	if (bSite) { I.Sites[W.Dig].TakenKg += Kg; }
	W.Wear = FMath::Min(1.f, W.Wear + (IsRock(Type) ? 0.0016f : 0.0004f) * (W.bCutters ? 0.5f : 1.f) * H);
	while (W.Blocks >= SlabKg && W.Slabs < PathSlabs) { W.Blocks -= SlabKg; ++W.Slabs; }
	const int32 P = W.Process;
	const FWorksMission& M = WorksMission(P);
	const float Have = P == Sinter ? static_cast<float>(W.Slabs) : WorksTotal(W, P);
	if (!(W.Missions & (1 << P)) && Have >= M.Need)
	{
		W.Missions |= 1 << P;
		B.Budget += M.Reward;
		B.Science += M.Science;
		Out.Add(FString::Printf(TEXT("%s: complete. Funding +%.0f M"), M.Name, M.Reward));
	}
}

void A9Works::Describe(const FA9BaseRecord& B, int32 P, TArray<FString>& Out)
{
	const FA9WorksRecord& W = B.Industry.Works;
	static const TCHAR* How[] = {
		TEXT("The soil melts at about 1400 C. A current splits the iron oxide. Oxygen goes to the tanks, iron sinks to the bottom."),
		TEXT("A magnet lifts iron-nickel grains out of loose soil. It needs almost no power, but there is little to find."),
		TEXT("The soil stays solid in hot calcium chloride at 950 C. What is left is an alloy, not pure aluminium."),
		TEXT("Hot soil sticks together below its melting point. Robots lay the slabs in front of the habitat.") };
	static const EA9Proof Proof[] = { EA9Proof::Experimental, EA9Proof::Plausible, EA9Proof::Experimental, EA9Proof::Experimental };
	Out.Add(FString(TEXT("#")) + Name(P));
	Out.Add(How[P]);
	Out.Add(A9Geo::ProofText(Proof[P]));
	const FString Why = CanRun(B, P);
	if (!Why.IsEmpty()) { Out.Add(FString()); Out.Add(Why); }
	else
	{
		const FYield Y = Yield(P, OreType(B), B.Industry.Sites.IsValidIndex(W.Dig) ? B.Industry.Sites[W.Dig].TakenKg : 0.f);
		Out.Add(FString());
		Out.Add(TEXT("#From 100 kg of this ore"));
		if (Y.Oxygen > 0.f) { Out.Add(FString::Printf(TEXT("Oxygen %.1f kg"), Y.Oxygen * 100.f)); }
		if (Y.Iron > 0.f) { Out.Add(FString::Printf(TEXT("Iron %.1f kg"), Y.Iron * 100.f)); }
		if (Y.Alloy > 0.f) { Out.Add(FString::Printf(TEXT("Aluminium alloy %.1f kg"), Y.Alloy * 100.f)); }
		if (Y.Nickel > 0.f) { Out.Add(FString::Printf(TEXT("Iron-nickel grains %.1f kg"), Y.Nickel * 100.f)); }
		if (Y.Block > 0.f) { Out.Add(FString::Printf(TEXT("Slabs %.0f"), 100.f / SlabKg)); }
		Out.Add(FString::Printf(TEXT("Power %.0f kWh"), Y.Kwh * 100.f));
	}
	const FWorksMission& M = WorksMission(P);
	FA9WorksRecord Copy = W;
	const float Have = P == Sinter ? static_cast<float>(W.Slabs) : WorksTotal(Copy, P);
	Out.Add(FString());
	Out.Add(FString(TEXT("#Mission: ")) + M.Name);
	Out.Add(W.Missions & (1 << P) ? FString(TEXT("Complete")) : FString::Printf(TEXT("%.0f of %.0f %s. Funding %.0f M"), FMath::Min(Have, M.Need), M.Need, M.Unit, M.Reward));
}

const TCHAR* A9Works::MakeName(int32 M)
{
	static const TCHAR* L[] = { TEXT("Cast a spare part"), TEXT("Build a solar panel"), TEXT("Make hard cutters"), TEXT("Service the plant") };
	return L[M];
}

FString A9Works::CanMake(const FA9BaseRecord& B, int32 M)
{
	const FA9WorksRecord& W = B.Industry.Works;
	if (!Ready(B)) { return TEXT("Needs the plant"); }
	switch (M)
	{
	case MakeCast: return W.Iron >= CastKg ? FString() : FString::Printf(TEXT("%.0f of %.0f kg iron"), W.Iron, CastKg);
	case MakeFrame:
		if (W.Frames >= FrameMax) { return TEXT("All places used"); }
		if (W.Alloy < FrameKg) { return FString::Printf(TEXT("%.0f of %.0f kg alloy"), W.Alloy, FrameKg); }
		return B.Parts >= FrameParts ? FString() : FString(TEXT("Needs 2 parts from Earth"));
	case MakeCutters:
		if (W.bCutters) { return TEXT("Fitted"); }
		return W.Nickel >= CutterKg ? FString() : FString::Printf(TEXT("%.0f of %.0f kg iron-nickel"), W.Nickel, CutterKg);
	default:
		if (W.Wear < 0.05f) { return TEXT("Not worn"); }
		return W.Cast > 0 || B.Parts >= 1.f ? FString() : FString(TEXT("Needs a spare part"));
	}
}

bool A9Works::Make(FA9BaseRecord& B, int32 M)
{
	if (!CanMake(B, M).IsEmpty()) { return false; }
	FA9WorksRecord& W = B.Industry.Works;
	switch (M)
	{
	case MakeCast: W.Iron -= CastKg; W.Used += CastKg; ++W.Cast; break;
	case MakeFrame: W.Alloy -= FrameKg; W.Used += FrameKg; B.Parts -= FrameParts; ++W.Frames; break;
	case MakeCutters: W.Nickel -= CutterKg; W.Used += CutterKg; W.bCutters = true; break;
	default: if (W.Cast > 0) { --W.Cast; } else { B.Parts -= 1.f; } W.Wear = 0.f; break;
	}
	return true;
}

void A9Works::DescribeMake(const FA9BaseRecord& B, int32 M, TArray<FString>& Out)
{
	const FA9WorksRecord& W = B.Industry.Works;
	Out.Add(FString(TEXT("#")) + MakeName(M));
	switch (M)
	{
	case MakeCast:
		Out.Add(TEXT("Brackets, wheels and tools are cast here. Seals and electronics still come from Earth."));
		Out.Add(FString::Printf(TEXT("%.0f kg of iron each. In store: %d"), CastKg, W.Cast));
		Out.Add(TEXT("Used for worn machines, core tubes and plant service"));
		break;
	case MakeFrame:
		Out.Add(TEXT("The frame is made here. The solar cells come from Earth: nobody makes good cells from raw lunar soil yet."));
		Out.Add(FString::Printf(TEXT("%.0f kg of alloy and 2 parts. Gives %.0f kW"), FrameKg, FrameKw));
		Out.Add(FString::Printf(TEXT("Built: %d of %d"), W.Frames, FrameMax));
		break;
	case MakeCutters:
		Out.Add(TEXT("Iron-nickel is tough. Cutters made of it halve the wear of the crusher."));
		break;
	default:
		Out.Add(TEXT("Lunar dust is sharp. Rock wears the crusher four times faster than soil."));
		Out.Add(FString::Printf(TEXT("Wear: %.0f %%. Work done per kWh: %.0f %%"), W.Wear * 100.f, (1.f - 0.6f * W.Wear) * 100.f));
		break;
	}
}

bool A9Works::SelfTest(FString& OutText)
{
	bool bOk = true;
	// Erimiş toprak, demirce zengin lavda yayımlanan ~52 kWh/kg değerine uymalı; açık renkli taşta çok pahalı.
	const FYield Lava = Yield(Melt, 1, 0.f), Pale = Yield(Melt, 2, 0.f), Al = Yield(Salt, 2, 0.f);
	const float LavaKwh = Lava.Kwh / Lava.Oxygen, PaleKwh = Pale.Kwh / Pale.Oxygen;
	bOk &= FMath::Abs(LavaKwh - 52.f) < 2.f && PaleKwh > 120.f && Al.Alloy > 0.17f && Al.Alloy < 0.20f;
	FA9BaseRecord B;
	A9Base::Init(B);
	bOk &= Draw(B, 20.f) == 0.f;      // tesis yok
	for (const EA9Building X : { EA9Building::Power, EA9Building::Isru, EA9Building::Storage }) { A9Base::At(B, X).State = static_cast<uint8>(EA9BuildState::Running); }
	bOk &= Draw(B, 20.f) == 0.f;      // akü boş
	B.BatteryKwh = 400.f;
	for (int32 k = 0; k < A9Geo::SiteCount; ++k) { FA9GeoSite& S = B.Industry.Sites.AddDefaulted_GetRef(); S.Type = static_cast<uint8>(k); }
	NextOre(B);
	bOk &= B.Industry.Works.Dig == -1;      // mineralleri bilinmeyen yer kazılmaz
	for (FA9GeoSite& S : B.Industry.Sites) { S.Steps = A9Geo::Xrd; }
	FA9WorksRecord& W = B.Industry.Works;
	const float Money = B.Budget;
	TArray<FString> E;
	bOk &= !CanRun(B, Salt).IsEmpty();      // Ore Map olmadan tuz süreci yok
	B.Industry.Missions = 8;
	const int32 Ore[] = { 1, 6, 2, 0 };
	int32 Hours[4] = {};
	for (int32 p = 0; p < ProcessCount; ++p)
	{
		W.Process = static_cast<uint8>(p);
		for (int32 k = 0; k < 10 && W.Dig != Ore[p]; ++k) { NextOre(B); }
		bOk &= W.Dig == Ore[p] && CanRun(B, p).IsEmpty();
		while (!(W.Missions & (1 << p)) && ++Hours[p] < 4000) { Tick(B, 1.f, Draw(B, 17.f), E); }
	}
	W.Process = Magnet;
	W.Dig = 1;
	bOk &= !CanRun(B, Magnet).IsEmpty() && Draw(B, 17.f) == 0.f;      // taşta mıknatıs çalışmaz
	const double Mass = static_cast<double>(W.FeedKg) - W.SlagKg - W.OxygenKg - W.Iron - W.Alloy - W.Nickel - W.Blocks - W.Slabs * SlabKg;
	bOk &= W.Missions == 15 && FMath::Abs(Mass) < 1.0 && FMath::IsNearlyEqual(B.Budget - Money, 250.f, 0.01f) && W.Wear > 0.f;
	// Atölye: malzeme yetmeden olmaz, yetince tam düşer.
	W.Iron = 45.f; W.Alloy = 61.f; W.Nickel = 16.f; B.Parts = 2.f;
	const float Kw0 = A9Base::PowerMade(B);
	bOk &= Make(B, MakeCast) && !Make(B, MakeCast) && Make(B, MakeFrame) && !Make(B, MakeFrame) && Make(B, MakeCutters) && !Make(B, MakeCutters);
	bOk &= Make(B, MakeService) && W.Cast == 0 && W.Wear == 0.f && B.Parts == 0.f && A9Base::PowerMade(B) > Kw0 + 4.f;
	OutText = FString::Printf(TEXT("lav %.1f kWh/kg O2, açık taş %.0f, süreler %d / %d / %d / %d sa, kütle farkı %.3f kg, ödül %.0f M"), LavaKwh, PaleKwh, Hours[0], Hours[1], Hours[2], Hours[3], Mass, B.Budget - Money);
	return bOk;
}
