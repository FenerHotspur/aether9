// A9Geology.cpp

#include "Industry/A9Geology.h"

#include "Moonbase/A9BaseSim.h"
#include "Research/A9Tech.h"

const TArray<FA9GeoType>& A9Geo::Types()
{
	static const TArray<FA9GeoType> L = {
		{ TEXT("Smooth dark ground"), TEXT("Old mare soil"),
			TEXT("Billions of years of small impacts ground the lava here to powder."),
			TEXT("Pyroxene 23 %, plagioclase 9 %, ilmenite 0.6 %, the rest glass and fused grains"),
			TEXT("About 1 % came from space as fine dust"),
			TEXT("Good for printing walls. Its oxygen needs a melting process: too little ilmenite for hydrogen"),
			TEXT("Apollo 15 soil 15471"), EA9Proof::Confirmed, { 46.1f, 1.6f, 12.9f, 16.2f, 11.f, 0.f }, 0.4f, 120.f, 0.f, 8.f },
		{ TEXT("Blocky ground, dark rocks"), TEXT("Mare basalt"),
			TEXT("Lava that filled the basin and cooled. Small impacts broke it loose again."),
			TEXT("Pyroxene 64 %, plagioclase 22 %, olivine 7 %, ilmenite and other dark grains 6 %"),
			TEXT("Nickel 72 ppm, cobalt 55 ppm: normal for lava"),
			TEXT("Richest iron here, and the best place to look for ilmenite"),
			TEXT("Apollo 15 rock 15016"), EA9Proof::Confirmed, { 44.6f, 2.3f, 8.5f, 22.7f, 11.2f, 9.3f }, 0.9f, 190.f, -1.f, 16.f },
		{ TEXT("Very bright patch on a slope"), TEXT("Anorthosite"),
			TEXT("Light crystals that floated up when the young Moon was molten. This is the first crust."),
			TEXT("Plagioclase 97 %, pyroxene 3 %"),
			TEXT("Almost no nickel. Nothing from space in it"),
			TEXT("Best source of aluminium here. Taking the metal out needs molten salt and much power"),
			TEXT("Apollo 15 grain 15223 and rock 15415"), EA9Proof::Confirmed, { 0.f, 0.1f, 32.1f, 2.3f, 1.5f, 17.7f }, 0.1f, 250.f, -0.6f, 20.f },
		{ TEXT("Faint green colour in the soil"), TEXT("Green volcanic glass"),
			TEXT("Drops from a fire fountain. The melt came from deep inside the Moon."),
			TEXT("Mostly glass beads, thinner than a pin"),
			TEXT("A thin coat of zinc and sulphur on the beads. It was volcanic gas"),
			TEXT("Rich in iron and easy to dig. A good feed for oxygen tests"),
			TEXT("Glass in Apollo 15 rock 15015"), EA9Proof::Confirmed, { 0.f, 0.4f, 7.5f, 20.4f, 0.f, 0.f }, 0.2f, 165.f, 0.f, 24.f },
		{ TEXT("Grey rubble, a little radioactive"), TEXT("KREEP basalt"),
			TEXT("The last liquid of the cooling Moon. It kept the elements that fit in no crystal."),
			TEXT("Plagioclase and pyroxene, with small potassium and phosphate grains"),
			TEXT("Thorium about 12 ppm. Potassium, phosphorus and rare earths are raised"),
			TEXT("Not an ore. Phosphorus and potassium may help the greenhouse one day"),
			TEXT("Apollo 15 rock 15386"), EA9Proof::Confirmed, { 50.8f, 2.2f, 14.8f, 10.6f, 8.2f, 9.7f }, 0.6f, 215.f, 0.f, 18.f },
		{ TEXT("Young crater, weak magnetic signal"), TEXT("Impact melt"),
			TEXT("Rock that melted in one second and froze as a sheet on the crater floor."),
			TEXT("Fine plagioclase and pyroxene, broken pieces of older rock"),
			TEXT("Nickel is raised a little. A trace of the body that struck"),
			TEXT("Hard and dense. Useful as filling below a landing pad"),
			TEXT("Apollo 15 grain 15223, impact melt"), EA9Proof::Confirmed, { 0.f, 0.9f, 17.5f, 6.7f, 10.6f, 11.3f }, 7.f, 290.f, 1.f, 20.f },
		{ TEXT("Young crater, weak magnetic signal"), TEXT("Soil with meteorite metal"),
			TEXT("A small iron-rich body struck here. Most of it became vapour. Some grains survived in the soil."),
			TEXT("Normal soil with grains of iron-nickel metal"),
			TEXT("Nickel far above the soil around it. Cobalt is raised. Iridium: a few parts in a billion"),
			TEXT("A magnet can collect the metal grains. The platinum metals are a clue, not an ore"),
			TEXT("Soil 15201. The extra metal belongs to the story"), EA9Proof::Plausible, { 46.4f, 1.3f, 17.1f, 11.5f, 10.7f, 10.7f }, 46.f, 330.f, 1.f, 40.f },
		{ TEXT("Smooth dark ground"), TEXT("Highland soil"),
			TEXT("Dust from the mountain front, mixed by impacts."),
			TEXT("Plagioclase 12 %, pyroxene 14 %, ilmenite 0.4 %, the rest glass and fused grains"),
			TEXT("Normal for old soil"),
			TEXT("More aluminium than mare soil, less iron. Fine for walls and blocks"),
			TEXT("Apollo 15 soil 15221"), EA9Proof::Confirmed, { 46.f, 1.1f, 18.f, 11.3f, 10.7f, 12.3f }, 0.3f, 145.f, 0.f, 8.f } };
	return L;
}

const TArray<FA9GeoMission>& A9Geo::Missions()
{
	static const TArray<FA9GeoMission> L = {
		{ TEXT("Geological Survey Alpha"), TEXT("Read the rock at four sites"), 40.f, 10.f, -1 },
		{ TEXT("First Core Samples"), TEXT("Bring three cores to SCI-02"), 50.f, 15.f, 0 },
		{ TEXT("First Meteorite Analysis"), TEXT("Find metal from space and finish all three tests on it"), 80.f, 40.f, 1 },
		{ TEXT("Ore Map"), TEXT("Know the minerals of the basalt and the anorthosite"), 60.f, 25.f, 1 } };
	return L;
}

const TCHAR* A9Geo::ProofText(EA9Proof P)
{
	static const TCHAR* T[] = { TEXT("CONFIRMED: measured in samples from the Moon"), TEXT("PLAUSIBLE: expected, not yet found as a deposit"), TEXT("EXPERIMENTAL: shown in tests on Earth"), TEXT("SPECULATIVE: invented for this story") };
	return T[static_cast<int32>(P)];
}

FString A9Geo::CanSurvey(const FA9BaseRecord& B)
{
	if (B.Industry.Sites.Num()) { return TEXT("Done"); }
	if (B.Industry.Survey >= 0.f) { return FString::Printf(TEXT("%.0f of %.0f h"), B.Industry.Survey, SurveyHours); }
	return A9Base::Running(B, EA9Building::Comms) ? FString() : FString(TEXT("Needs COMMS-06"));
}

bool A9Geo::StartSurvey(FA9BaseRecord& B)
{
	if (!CanSurvey(B).IsEmpty()) { return false; }
	B.Industry.Survey = 0.f;
	return true;
}

int32 A9Geo::Carried(const FA9BaseRecord& B)
{
	int32 C = 0;
	for (const FA9GeoSite& S : B.Industry.Sites) { C += (S.Steps & Core) && !(S.Steps & InLab) ? 1 : 0; }
	return C;
}

bool A9Geo::Measure(FA9BaseRecord& B, int32 Site, int32 Step)
{
	FA9IndustryRecord& I = B.Industry;
	if (!I.Sites.IsValidIndex(Site) || (I.Sites[Site].Steps & Step) || (Step != Spectrum && Step != Magnet && Step != Core)) { return false; }
	if (Step == Core)
	{
		if (I.Tubes <= 0 || Carried(B) >= CarryMax) { return false; }
		--I.Tubes;
	}
	I.Sites[Site].Steps |= Step;
	B.Science += Step == Core ? 3.f : 1.f;
	return true;
}

int32 A9Geo::HandOver(FA9BaseRecord& B)
{
	int32 C = 0;
	for (FA9GeoSite& S : B.Industry.Sites) { if ((S.Steps & Core) && !(S.Steps & InLab)) { S.Steps |= InLab; ++C; } }
	return C;
}

int32 A9Geo::NextTest(const FA9GeoSite& S) { return !(S.Steps & Xrf) ? Xrf : (!(S.Steps & Xrd) ? Xrd : (!(S.Steps & Mass) ? Mass : 0)); }
float A9Geo::TestHours(int32 Step) { return Step == Xrf ? 2.f : (Step == Xrd ? 5.f : 12.f); }
const TCHAR* A9Geo::TestName(int32 Step) { return Step == Xrf ? TEXT("X-ray fluorescence") : (Step == Xrd ? TEXT("X-ray diffraction") : TEXT("Mass spectrometer")); }

FString A9Geo::CanAnalyse(const FA9BaseRecord& B, int32 Site)
{
	const FA9IndustryRecord& I = B.Industry;
	if (!I.Sites.IsValidIndex(Site) || !(I.Sites[Site].Steps & InLab)) { return TEXT("Bring a core first"); }
	if (!NextTest(I.Sites[Site])) { return TEXT("All tests done"); }
	if (I.LabSite >= 0) { return TEXT("The laboratory is busy"); }
	return A9Base::Running(B, EA9Building::Science) ? FString() : FString(TEXT("Needs SCI-02"));
}

bool A9Geo::Analyse(FA9BaseRecord& B, int32 Site)
{
	if (!CanAnalyse(B, Site).IsEmpty()) { return false; }
	B.Industry.LabSite = Site;
	B.Industry.LabHours = 0.f;
	return true;
}

bool A9Geo::MakeTubes(FA9BaseRecord& B)
{
	if (B.Industry.Works.Cast > 0) { --B.Industry.Works.Cast; }
	else if (B.Parts >= 1.f) { B.Parts -= 1.f; }
	else { return false; }
	B.Industry.Tubes += A9Tech::IsOn(B) && A9Tech::Has(B, A9Tech::SampleTubes) ? 5 : TubesPerPart;
	return true;
}

float A9Geo::PowerUsed(const FA9BaseRecord& B) { return B.Industry.LabSite >= 0 && A9Base::Running(B, EA9Building::Science) ? LabKw : 0.f; }

void A9Geo::Tick(FA9BaseRecord& B, float H, bool bPower, TArray<FString>& Out)
{
	FA9IndustryRecord& I = B.Industry;
	if (I.Survey >= 0.f && I.Sites.Num() == 0 && bPower && A9Base::Running(B, EA9Building::Comms))
	{
		I.Survey += H;
		if (I.Survey >= SurveyHours)
		{
			// Sıra kariyere göre karışır: aynı yer adı her oyunda başka bir şey çıkar.
			FRandomStream R(FMath::RoundToInt32(FMath::Abs(B.Lander.X) * 0.1) + FMath::RoundToInt32(FMath::Abs(B.Lander.Y) * 0.1) * 31 + 1969);
			TArray<uint8> Order;
			for (int32 k = 0; k < SiteCount; ++k) { Order.Add(static_cast<uint8>(k)); }
			for (int32 k = SiteCount - 1; k > 0; --k) { Order.Swap(k, R.RandRange(0, k)); }
			for (const uint8 T : Order) { FA9GeoSite& S = I.Sites.AddDefaulted_GetRef(); S.Type = T; }
			Out.Add(FString::Printf(TEXT("Orbital survey complete: %d places to look at"), SiteCount));
		}
	}
	if (I.Sites.IsValidIndex(I.LabSite) && bPower && A9Base::Powered(B, EA9Building::Science))
	{
		FA9GeoSite& S = I.Sites[I.LabSite];
		const int32 Test = NextTest(S);
		I.LabHours += H * A9Tech::Rate(B, A9Tech::Spectrometer, 1.5f);
		if (Test == 0) { I.LabSite = -1; }
		else if (I.LabHours >= TestHours(Test))
		{
			S.Steps |= Test;
			B.Science += Types()[S.Type].Science * (Test == Mass ? 0.5f : 0.25f);
			Out.Add(FString::Printf(TEXT("SCI-02: %s finished for site %d"), TestName(Test), I.LabSite + 1));
			I.LabSite = -1;
			I.LabHours = 0.f;
		}
	}
	for (int32 m = 0; m < MissionCount; ++m)
	{
		float Part = 0.f;
		if (I.Missions & (1 << m)) { continue; }
		MissionState(B, m, Part);
		if (Part < 1.f) { continue; }
		const FA9GeoMission& M = Missions()[m];
		I.Missions |= 1 << m;
		B.Budget += M.Reward;
		B.Science += M.Science;
		Out.Add(FString::Printf(TEXT("%s: complete. Funding +%.0f M"), M.Name, M.Reward));
	}
}

FString A9Geo::Title(const FA9GeoSite& S) { return S.Steps & Xrd ? Types()[S.Type].Name : Types()[S.Type].Hint; }

FString A9Geo::StateText(const FA9BaseRecord& B, int32 Site)
{
	const FA9IndustryRecord& I = B.Industry;
	const FA9GeoSite& S = I.Sites[Site];
	if (I.LabSite == Site) { const int32 T = NextTest(S); return FString::Printf(TEXT("%.0f of %.0f h"), I.LabHours, TestHours(T)); }
	if (S.Steps & Mass) { return TEXT("Known"); }
	if (S.Steps & InLab) { return FString::Printf(TEXT("Next: %.0f h test"), TestHours(NextTest(S))); }
	if (S.Steps & Core) { return TEXT("Core in hand"); }
	if (S.Steps & (Spectrum | Magnet)) { return TEXT("Field data"); }
	return I.Track == Site ? TEXT("Going there") : TEXT("Not visited");
}

void A9Geo::Report(const FA9GeoSite& S, TArray<FString>& Out)
{
	const FA9GeoType& T = Types()[S.Type];
	Out.Add(FString(TEXT("#")) + Title(S));
	if (S.Steps & Xrd) { Out.Add(T.Why); }
	else if (!S.Steps) { Out.Add(TEXT("Seen from orbit only. Go there and measure")); }
	static const TCHAR* Names[] = { TEXT("Silicon oxide"), TEXT("Titanium oxide"), TEXT("Aluminium oxide"), TEXT("Iron oxide"), TEXT("Magnesium oxide"), TEXT("Calcium oxide") };
	if (S.Steps & Xrf)
	{
		Out.Add(TEXT("#Chemistry, laboratory"));
		for (int32 k = 0; k < 6; ++k) { if (T.Ox[k] > 0.f) { Out.Add(FString::Printf(TEXT("%s %.1f %%"), Names[k], T.Ox[k])); } }
	}
	else if (S.Steps & Spectrum)
	{
		// Elde taşınan cihaz kabadır: tam sayıya yuvarlar, hafif elementleri görmez.
		Out.Add(TEXT("#Chemistry, field reading"));
		Out.Add(FString::Printf(TEXT("Iron oxide about %.0f %%"), T.Ox[3]));
		Out.Add(FString::Printf(TEXT("Aluminium oxide about %.0f %%"), T.Ox[2]));
		Out.Add(T.Ox[1] >= 0.5f ? FString::Printf(TEXT("Titanium oxide about %.0f %%"), T.Ox[1]) : FString(TEXT("Titanium: below the limit of the instrument")));
	}
	if (S.Steps & Magnet) { Out.Add(FString::Printf(TEXT("Magnetic field: %.1f nT above the ground around it"), T.Nt)); }
	if (S.Steps & Xrd) { Out.Add(TEXT("#Minerals")); Out.Add(T.Minerals); }
	if (S.Steps & Mass) { Out.Add(TEXT("#Traces")); Out.Add(T.Trace); Out.Add(TEXT("#What it is good for")); Out.Add(T.Use); Out.Add(TEXT("")); Out.Add(ProofText(T.Proof)); Out.Add(FString::Printf(TEXT("Numbers from: %s"), T.Sample)); }
}

FString A9Geo::MissionState(const FA9BaseRecord& B, int32 M, float& Part)
{
	const FA9IndustryRecord& I = B.Industry;
	Part = 0.f;
	if (I.Missions & (1 << M)) { Part = 1.f; return TEXT("Complete"); }
	const FA9GeoMission& X = Missions()[M];
	if (X.Needs >= 0 && !(I.Missions & (1 << X.Needs))) { return FString::Printf(TEXT("After: %s"), Missions()[X.Needs].Name); }
	int32 Read = 0, Lab = 0, Meteor = 0, Ore = 0;
	for (const FA9GeoSite& S : I.Sites)
	{
		Read += S.Steps & Spectrum ? 1 : 0;
		Lab += S.Steps & InLab ? 1 : 0;
		if (S.Type == 6) { Meteor = (S.Steps & Xrf ? 1 : 0) + (S.Steps & Xrd ? 1 : 0) + (S.Steps & Mass ? 1 : 0); }
		if ((S.Type == 1 || S.Type == 2) && (S.Steps & Xrd)) { ++Ore; }
	}
	const int32 Now[] = { Read, Lab, Meteor, Ore }, Need[] = { 4, 3, 3, 2 };
	Part = FMath::Min(1.f, static_cast<float>(Now[M]) / Need[M]);
	// Hangi yerin göktaşı olduğu ilk incelemeler bitene kadar söylenmez.
	return M == 2 ? FString(TEXT("Open")) : FString::Printf(TEXT("%d of %d"), FMath::Min(Now[M], Need[M]), Need[M]);
}

bool A9Geo::SelfTest(FString& OutText)
{
	FA9BaseRecord B;
	A9Base::Init(B);
	B.Lander = FVector(12345, -6789, 0);
	TArray<FString> E;
	bool bOk = Types().Num() == SiteCount && Missions().Num() == MissionCount;
	for (const FA9GeoType& T : Types()) { float Sum = 0.f; for (const float X : T.Ox) { Sum += X; } bOk &= Sum <= 100.5f; }
	bOk &= !CanSurvey(B).IsEmpty() && !StartSurvey(B);                     // haberleşme olmadan tarama yok
	A9Base::At(B, EA9Building::Comms).State = static_cast<uint8>(EA9BuildState::Running);
	bOk &= StartSurvey(B) && !StartSurvey(B);
	Tick(B, 10.f, false, E);
	bOk &= B.Industry.Sites.Num() == 0;                                    // elektriksiz ilerlemez
	for (int32 k = 0; k < 12; ++k) { Tick(B, 0.5f, true, E); }
	bOk &= B.Industry.Sites.Num() == SiteCount;
	uint32 Seen = 0;
	for (const FA9GeoSite& S : B.Industry.Sites) { Seen |= 1u << S.Type; }
	bOk &= Seen == 0xFFu;
	if (!bOk) { OutText = TEXT("tarama"); return false; }
	int32 Took = 0;
	B.Parts = 2.f;
	const float Money = B.Budget;
	for (int32 i = 0; i < SiteCount; ++i)
	{
		bOk &= Measure(B, i, Spectrum) && !Measure(B, i, Spectrum) && Measure(B, i, Magnet);
		if (B.Industry.Tubes == 0) { bOk &= !Measure(B, i, Core) && MakeTubes(B); }
		if (Carried(B) == CarryMax) { bOk &= !Measure(B, i, Core); Took += HandOver(B); }
		bOk &= Measure(B, i, Core);
		Tick(B, 0.5f, true, E);
	}
	Took += HandOver(B);
	bOk &= Took == SiteCount && !Analyse(B, 0);                            // laboratuvar binası yok
	A9Base::At(B, EA9Building::Science).State = static_cast<uint8>(EA9BuildState::Running);
	int32 Guard = 0;
	for (int32 i = 0; i < SiteCount; ++i)
	{
		while (NextTest(B.Industry.Sites[i]) && ++Guard < 2000) { if (B.Industry.LabSite < 0) { bOk &= Analyse(B, i); bOk &= !Analyse(B, (i + 1) % SiteCount); } Tick(B, 0.5f, true, E); }
	}
	Tick(B, 0.5f, true, E);
	float Pay = 0.f;
	for (const FA9GeoMission& M : Missions()) { Pay += M.Reward; }
	bOk &= B.Industry.Missions == (1 << MissionCount) - 1 && FMath::IsNearlyEqual(B.Budget - Money, Pay, 0.01f) && B.Industry.Tubes == 0 && FMath::IsNearlyEqual(Guard * 0.5f, SiteCount * 19.f, 0.6f);
	OutText = FString::Printf(TEXT("%d yer, %d karot, laboratuvar %.0f sa, görev %d, ödül %.0f M, kalan tüp %d"), B.Industry.Sites.Num(), Took, Guard * 0.5f, B.Industry.Missions, B.Budget - Money, B.Industry.Tubes);
	return bOk;
}
