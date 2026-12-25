// A9Floor.cpp - üretim katının üsse bağlanması: tablolar, ortak su ve oksijen, güç, bitkiler. Kurallar A9Prod'da.

#include "Engine/DataTable.h"
#include "Moonbase/A9BaseSim.h"
#include "Production/A9Production.h"
#include "Research/A9Tech.h"

namespace
{
	const UDataTable* Table(const TCHAR* Name)
	{
		// Tablolar cook ile gelir; bir kez yüklenir ve kökte tutulur.
		static TMap<FString, UDataTable*> Kept;
		if (UDataTable** T = Kept.Find(Name)) { return *T; }
		UDataTable* T = LoadObject<UDataTable>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Production/Data/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (T) { T->AddToRoot(); }
		Kept.Add(Name, T);
		return T;
	}
	template <typename T> const T* Row(const TCHAR* Name, FName Id)
	{
		const UDataTable* D = Id.IsNone() ? nullptr : Table(Name);
		return D ? D->FindRow<T>(Id, TEXT("A9Floor"), false) : nullptr;
	}

	/** MCH_WT_ROSkid -> okunur ad; oda aynı adları gösterir. */
	FString Plain(FName Id)
	{
		static const TMap<FName, const TCHAR*> T = {
			{ TEXT("MCH_WS_Workbench"), TEXT("Workbench") }, { TEXT("MCH_WS_Electronics"), TEXT("Electronics bench") }, { TEXT("MCH_WS_MetalFab"), TEXT("Metal press") }, { TEXT("MCH_WS_3DPrinter"), TEXT("Printer") }, { TEXT("MCH_WS_RoboticsBay"), TEXT("Robot bench") },
			{ TEXT("MCH_HY_VerticalRack"), TEXT("Plant rack") }, { TEXT("MCH_HY_NutrientPump"), TEXT("Nutrient pump") }, { TEXT("MCH_WT_IceExtractor"), TEXT("Ice melter") }, { TEXT("MCH_WT_ROSkid"), TEXT("Water filter") }, { TEXT("MCH_WT_Condensation"), TEXT("Air dryer") },
			{ TEXT("MCH_LS_O2Electrolysis"), TEXT("Oxygen maker") }, { TEXT("MCH_LS_CO2Scrubber"), TEXT("CO2 filter") }, { TEXT("MCH_LS_PressureReg"), TEXT("Emergency oxygen") }, { TEXT("MCH_FD_ColdStorage"), TEXT("Freezer") }, { TEXT("MCH_FD_Dehydrator"), TEXT("Food dryer") } };
		const TCHAR* const* F = T.Find(Id);
		return F ? FString(*F) : FName::NameToDisplayString(Id.ToString(), false);
	}

	const FName TagWater(TEXT("PotableWater")), TagOxygen(TEXT("OxygenKg")), TagFresh(TEXT("FreshCrop")), TagNutrient(TEXT("Nutrient")), TagGrey(TEXT("GreyWater")), TagCo2(TEXT("CO2Kg"));

	/** Su ve oksijen üssün kendi depolarıdır: ayrı bir stok tutulmaz, işlem boyunca listeye konur ve geri yazılır. */
	struct FShared
	{
		FA9BaseRecord& B;
		explicit FShared(FA9BaseRecord& In) : B(In) { Put(TagWater, B.Water); Put(TagOxygen, B.Oxygen); }
		~FShared()
		{
			TArray<FA9StockItem>& S = B.Floor.Stock;
			B.Water = A9Prod::Have(S, TagWater);
			B.Oxygen = A9Prod::Have(S, TagOxygen);
			S.RemoveAll([](const FA9StockItem& I) { return I.Tag == TagWater || I.Tag == TagOxygen; });
			// Paketlenen yemek kilere gider.
			for (const TCHAR* R : { TEXT("DehydratedRation"), TEXT("FrozenRation") })
			{
				const float Kg = A9Prod::Have(S, R);
				if (Kg > 0.f) { B.Food += Kg / A9Floor::MealKg; A9Prod::Add(S, R, -Kg); }
			}
		}
		void Put(FName Tag, float V) { A9Prod::Add(B.Floor.Stock, Tag, V); }
	};
}

const FA9MachineData* A9Floor::Machine(FName Id) { return Row<FA9MachineData>(TEXT("DT_A9_Machines"), Id); }
const FA9RecipeData* A9Floor::Recipe(FName Id) { return Row<FA9RecipeData>(TEXT("DT_A9_Recipes"), Id); }
const FA9CropData* A9Floor::Crop(FName Id) { return Row<FA9CropData>(TEXT("DT_A9_Crops"), Id); }

TArray<FName> A9Floor::Recipes(FName Id, int32 Tier)
{
	TArray<FName> Out;
	if (const UDataTable* D = Table(TEXT("DT_A9_Recipes")))
	{
		for (const FName& N : D->GetRowNames()) { const FA9RecipeData* R = Recipe(N); if (R && static_cast<int32>(R->UnlockEra) <= Tier && A9Prod::Fits(Id, *R)) { Out.Add(N); } }
	}
	return Out;
}

TArray<FName> A9Floor::Crops(int32 Tier)
{
	TArray<FName> Out;
	if (const UDataTable* D = Table(TEXT("DT_A9_Crops")))
	{
		for (const FName& N : D->GetRowNames()) { const FA9CropData* C = Crop(N); if (C && static_cast<int32>(C->UnlockEra) <= Tier && N != FName(TEXT("DwarfFruitTree"))) { Out.Add(N); } }     // ağaç rafa sığmaz
	}
	return Out;
}

bool A9Floor::Unlocked(FName Id, int32 Tier) { const FA9MachineData* D = Machine(Id); return D && static_cast<int32>(D->UnlockEra) <= Tier; }

void A9Floor::Open(FA9BaseRecord& B)
{
	FA9FloorRecord& F = B.Floor;
	if (F.Beds.Num() != Beds) { F.Beds.SetNum(Beds); }
	if (const UDataTable* D = Table(TEXT("DT_A9_Machines")))
	{
		for (const FName& N : D->GetRowNames()) { if (!Find(B, N)) { FA9MachineSave M; M.Machine = N; F.Machines.Add(M); } }
	}
	if (F.bOpen) { return; }
	F.bOpen = true;
	// İlk sevkiyat: her tarif birkaç kez denenebilsin; bundan sonrası üretimden ve kargodan gelir.
	const TPair<const TCHAR*, float> First[] = {
		{ TEXT("DamagedCircuit"), 3.f }, { TEXT("Solder"), 2.f }, { TEXT("CopperWire"), 6.f }, { TEXT("AlloyIngot"), 12.f }, { TEXT("SealRubber"), 3.f }, { TEXT("PolymerFilament"), 6.f },
		{ TEXT("HousingUnit"), 2.f }, { TEXT("SiliconChip"), 2.f }, { TEXT("DamagedMotor"), 1.f }, { TEXT("DepletedBattery"), 2.f }, { TEXT("PackFilm"), 4.f }, { TEXT("GreyWater"), 40.f },
		{ TEXT("FilterMembrane"), 1.f }, { TEXT("FilterCanister"), 1.f }, { TEXT("CO2Kg"), 6.f }, { TEXT("Nutrient"), 60.f }, { TEXT("PressureValve"), 1.f }, { TEXT("HeatingCoil"), 1.f },
		{ TEXT("DrillBit"), 1.f }, { TEXT("CompressorUnit"), 1.f }, { TEXT("GrowLightBar"), 2.f }, { TEXT("PrintNozzle"), 1.f } };
	for (const auto& I : First) { A9Prod::Add(F.Stock, I.Key, I.Value); }
}

FA9MachineSave* A9Floor::Find(FA9BaseRecord& B, FName Id) { return B.Floor.Machines.FindByPredicate([Id](const FA9MachineSave& M) { return M.Machine == Id; }); }

bool A9Floor::Start(FA9BaseRecord& B, FName Id, FName RecipeId, FString& Why)
{
	FA9MachineSave* M = Find(B, Id);
	const FA9MachineData* D = Machine(Id);
	const FA9RecipeData* R = Recipe(RecipeId);
	if (!M || !D || !R) { Why = TEXT("Not available"); return false; }
	FShared Tanks(B);
	return A9Prod::Start(*M, *D, RecipeId, *R, B.Floor.Stock, Why);
}

bool A9Floor::Repair(FA9BaseRecord& B, FName Id, FString& Why)
{
	FA9MachineSave* M = Find(B, Id);
	const FA9MachineData* D = Machine(Id);
	if (!M || !D) { Why = TEXT("Not available"); return false; }
	if (A9Prod::Repair(*M, *D, B.Floor.Stock, Why)) { return true; }
	// Doğru parça yoksa üssün genel yedek parçası uydurulur: iş görür, makineyi yenilemez.
	if (M->Condition <= 95.f && B.Parts >= 1.f)
	{
		B.Parts -= 1.f;
		M->Condition = FMath::Max(M->Condition, 70.f);
		++M->Repairs;
		M->State = static_cast<uint8>(M->Recipe.IsNone() ? EA9MachineState::Idle : EA9MachineState::Running);
		Why.Reset();
		return true;
	}
	return false;
}

float A9Floor::Growth(const FA9BedSave& Bed)
{
	const FA9CropData* C = Crop(Bed.Crop);
	return C ? FMath::Clamp(Bed.Hours / FMath::Max(C->GrowthHours, 1.f), 0.f, 1.f) : 0.f;
}

bool A9Floor::Sow(FA9BaseRecord& B, int32 Bed, FName CropId, FString& Why)
{
	if (!B.Floor.Beds.IsValidIndex(Bed) || !Crop(CropId)) { Why = TEXT("Not available"); return false; }
	if (!B.Floor.Beds[Bed].Crop.IsNone()) { Why = TEXT("Something already grows here"); return false; }
	FA9BedSave N;
	N.Crop = CropId;
	B.Floor.Beds[Bed] = N;
	Why.Reset();
	return true;
}

float A9Floor::Harvest(FA9BaseRecord& B, int32 Bed)
{
	if (!B.Floor.Beds.IsValidIndex(Bed)) { return 0.f; }
	FA9BedSave& X = B.Floor.Beds[Bed];
	const FA9CropData* C = Crop(X.Crop);
	if (!C || Growth(X) < 1.f) { return 0.f; }
	const float Kg = C->HarvestYieldKg * FMath::Lerp(0.35f, 1.f, X.Health);
	A9Prod::Add(B.Floor.Stock, TagFresh, Kg);
	X = FA9BedSave();
	return Kg;
}

float A9Floor::Draw(const FA9BaseRecord& B)
{
	float Kw = 0.f;
	for (const FA9MachineSave& M : B.Floor.Machines)
	{
		if (M.Recipe.IsNone() || M.State == static_cast<uint8>(EA9MachineState::Faulted) || M.State == static_cast<uint8>(EA9MachineState::Offline)) { continue; }
		if (const FA9RecipeData* R = Recipe(M.Recipe)) { Kw += R->PowerKW; }
	}
	for (const FA9BedSave& X : B.Floor.Beds) { if (const FA9CropData* C = Growth(X) < 1.f ? Crop(X.Crop) : nullptr) { Kw += C->PowerKW; } }
	return Kw;
}

void A9Floor::Tick(FA9BaseRecord& B, float Hours, bool bPower, TArray<FString>& News)
{
	if (!B.Floor.bOpen || Hours <= 0.f) { return; }
	Fuses(B, Hours, bPower, News);
	if (!bInRoom) { Air(B, Hours, News); }
	const bool bGarden = bPower && Live(B, 3);
	FShared Tanks(B);
	TArray<FA9StockItem>& S = B.Floor.Stock;
	for (FA9MachineSave& M : B.Floor.Machines)
	{
		const FA9MachineData* D = Machine(M.Machine);
		if (!D) { continue; }
		const FString Said = A9Prod::Tick(M, *D, Recipe(M.Recipe), S, Hours, bPower && Live(B, CircuitOf(M.Machine)));
		if (!Said.IsEmpty()) { News.Add(Said); }
	}
	// Mürettebatın verdiği: kişi başına günde yaklaşık 1 kg CO2 ve temizlenecek su (NASA BVAD'daki sıra). Depo sınırlı.
	const float Crew = static_cast<float>(A9Base::People(B));
	A9Prod::Add(S, TagCo2, FMath::Min(1.0f * Crew * Hours / 24.f, FMath::Max(0.f, 20.f - A9Prod::Have(S, TagCo2))));
	A9Prod::Add(S, TagGrey, FMath::Min(3.5f * Crew * Hours / 24.f, FMath::Max(0.f, 200.f - A9Prod::Have(S, TagGrey))));
	for (int32 i = 0; i < B.Floor.Beds.Num(); ++i)
	{
		FA9BedSave& X = B.Floor.Beds[i];
		const FA9CropData* C = Crop(X.Crop);
		if (!C) { continue; }
		const bool bRipe = Growth(X) >= 1.f;
		// Yaprakların terlettiği suyun çoğu yoğuşturucudan geri gelir; kapalı odada gerçek kayıp onda bir.
		const float W = C->WaterL_PerHour * Hours * 0.1f, N = C->NutrientUnits_PerHour * Hours;
		const bool bFed = A9Prod::Have(S, TagWater) > W + 5.f;                                           // son 5 kg su insanındır
		const bool bRich = A9Prod::Have(S, TagNutrient) >= N;                                            // besin bitince bitki ölmez, durur gibi yavaşlar
		if (bGarden && bFed)
		{
			A9Prod::Add(S, TagWater, -W);
			if (!bRipe)
			{
				if (bRich) { A9Prod::Add(S, TagNutrient, -N); }
				A9Prod::Add(S, TagOxygen, C->O2Bonus_PerHour * Hours);
				X.Hours += Hours * FMath::Lerp(0.4f, 1.f, X.Health) * (bRich ? 1.f : 0.25f);
				if (Growth(X) >= 1.f) { News.Add(FString::Printf(TEXT("%s: ready to pick"), *C->DisplayName.ToString())); }
			}
			X.Health = FMath::Min(1.f, X.Health + 0.02f * Hours);
		}
		else
		{
			const float Was = X.Health;
			X.Health = FMath::Max(0.f, X.Health - (bGarden ? 0.035f : 0.012f) * Hours);                    // susuzluk karanlıktan çabuk öldürür
			if (Was >= 0.5f && X.Health < 0.5f) { News.Add(FString::Printf(TEXT("%s: the leaves hang. %s"), *C->DisplayName.ToString(), bGarden ? TEXT("No water") : TEXT("No light"))); }
			if (X.Health <= 0.f) { News.Add(FString::Printf(TEXT("%s: the plants died"), *C->DisplayName.ToString())); X = FA9BedSave(); }
		}
	}
	Robots(B, Hours, bGarden, News);
}

void A9Floor::Robots(FA9BaseRecord& B, float Hours, bool bPower, TArray<FString>& News)
{
	const int32 Era = A9Tech::Era(B);
	TArray<FA9StockItem>& S = B.Floor.Stock;
	// Çalışan robot aşınır (DT_A9_Machines: saatte aşınma, eşik). Eşikte durur; tezgâh ve parça varsa bakım kolu onarır.
	auto Up = [&](const TCHAR* Id, const TCHAR* Name) -> bool
	{
		FA9MachineSave* M = Find(B, Id);
		const FA9MachineData* D = Machine(Id);
		if (!M || !D || !Unlocked(Id, Era) || !bPower) { return false; }
		if (M->State != static_cast<uint8>(EA9MachineState::Faulted))
		{
			M->Condition = FMath::Max(0.f, M->Condition - D->WearPerHour * Hours * 0.25f);          // günün dörtte birinde hareket halinde
			if (M->Condition > D->FailureThresholdPct) { return true; }
			M->State = static_cast<uint8>(EA9MachineState::Faulted);
			News.Add(FString::Printf(TEXT("%s stopped. It needs a new part"), Name));
		}
		const FA9MachineSave* Bench = Find(B, TEXT("MCH_WS_RoboticsBay"));
		FString Why;
		if (Bench && Unlocked(TEXT("MCH_WS_RoboticsBay"), Era) && Bench->State != static_cast<uint8>(EA9MachineState::Faulted) && A9Prod::Repair(*M, *D, S, Why)) { News.Add(FString::Printf(TEXT("The robot arm repaired it: %s"), Name)); }
		return false;
	};
	if (Up(TEXT("MCH_BT_AgriMonitor"), TEXT("The plant robot")))
	{
		for (FA9BedSave& X : B.Floor.Beds)
		{
			const FA9CropData* C = Crop(X.Crop);
			if (C && X.Health < 0.85f && !X.bTold) { X.bTold = true; News.Add(FString::Printf(TEXT("The plant robot: %s is getting weak"), *C->DisplayName.ToString())); }
			else if (X.Health > 0.95f) { X.bTold = false; }
		}
	}
	if (Up(TEXT("MCH_BT_LeakInspector"), TEXT("The inspector")))
	{
		for (FA9MachineSave& M : B.Floor.Machines)
		{
			const FA9MachineData* D = Machine(M.Machine);
			const bool bBot = M.Machine.ToString().Contains(TEXT("_BT_"));
			if (D && !bBot && M.State != static_cast<uint8>(EA9MachineState::Faulted) && M.Condition < D->FailureThresholdPct + 12.f && !M.bTold)
			{
				M.bTold = true;
				News.Add(FString::Printf(TEXT("The inspector: %s will stop soon, condition %.0f %%"), *Plain(M.Machine), M.Condition));
			}
			else if (M.Condition > 60.f) { M.bTold = false; }
		}
	}
	if (Up(TEXT("MCH_BT_CargoHauler"), TEXT("The cart")) && A9Prod::Have(S, TagFresh) >= 5.f)
	{
		FA9MachineSave* M = Find(B, TEXT("MCH_FD_Dehydrator"));
		const FA9MachineData* D = Machine(TEXT("MCH_FD_Dehydrator"));
		const FA9RecipeData* R = Recipe(TEXT("RCP_Food_Dehydrate"));
		FString Why;
		if (M && D && R && M->Recipe.IsNone() && M->State != static_cast<uint8>(EA9MachineState::Faulted) && A9Prod::Start(*M, *D, TEXT("RCP_Food_Dehydrate"), *R, S, Why)) { News.Add(TEXT("The cart took the harvest to the food dryer")); }
	}
}

// ---------------------------------------------------------------- sigortalar
int32 A9Floor::CircuitOf(FName Id)
{
	const FString N = Id.ToString();
	return N.Contains(TEXT("_WS_")) ? 1 : (N.Contains(TEXT("_WT_")) || N.Contains(TEXT("_LS_")) ? 2 : 3);
}

EA9Fuse A9Floor::Fuse(const FA9BaseRecord& B, int32 C) { return B.Floor.Fuses.IsValidIndex(C) ? static_cast<EA9Fuse>(B.Floor.Fuses[C]) : EA9Fuse::Good; }
bool A9Floor::Live(const FA9BaseRecord& B, int32 C) { const EA9Fuse F = Fuse(B, C); return F == EA9Fuse::Good || F == EA9Fuse::Wire; }
float A9Floor::Heat(const FA9BaseRecord& B, int32 C) { return B.Floor.FuseHeat.IsValidIndex(C) ? B.Floor.FuseHeat[C] : 0.f; }

void A9Floor::SetFuse(FA9BaseRecord& B, int32 C, EA9Fuse State)
{
	if (C < 0 || C >= Circuits) { return; }
	while (B.Floor.Fuses.Num() < Circuits) { B.Floor.Fuses.Add(static_cast<uint8>(EA9Fuse::Good)); }
	while (B.Floor.FuseHeat.Num() < Circuits) { B.Floor.FuseHeat.Add(0.f); }
	if (B.Floor.Fuses[C] != static_cast<uint8>(State)) { B.Floor.Fuses[C] = static_cast<uint8>(State); B.Floor.FuseHeat[C] = 0.f; }      // yeni parça soğuktur
}

float A9Floor::Load(const FA9BaseRecord& B, int32 C)
{
	if (C == 0) { return LightKw; }
	float Kw = 0.f;
	for (const FA9MachineSave& M : B.Floor.Machines)
	{
		if (CircuitOf(M.Machine) != C || M.Recipe.IsNone() || M.State == static_cast<uint8>(EA9MachineState::Faulted) || M.State == static_cast<uint8>(EA9MachineState::Offline)) { continue; }
		if (const FA9RecipeData* R = Recipe(M.Recipe)) { Kw += R->PowerKW; }
	}
	if (C == 3) { for (const FA9BedSave& X : B.Floor.Beds) { if (const FA9CropData* P = Growth(X) < 1.f ? Crop(X.Crop) : nullptr) { Kw += P->PowerKW; } } }
	return Kw;
}

void A9Floor::Fuses(FA9BaseRecord& B, float Hours, bool bPower, TArray<FString>& News)
{
	static const TCHAR* Dead[Circuits] = { TEXT("A fuse melted: lights"), TEXT("A fuse melted: workshop"), TEXT("A fuse melted: water and air"), TEXT("A fuse melted: garden and kitchen") };
	for (int32 c = 0; c < Circuits; ++c) { SetFuse(B, c, Fuse(B, c)); }
	for (int32 c = 0; c < Circuits; ++c)
	{
		float& Q = B.Floor.FuseHeat[c];
		const EA9Fuse F = Fuse(B, c);
		const float R = bPower && Live(B, c) ? Load(B, c) / FuseKw : 0.f, Over = R * R - FuseHold * FuseHold;
		if (Over <= 0.f) { Q *= FMath::Exp(-Hours / 0.3f); continue; }
		const float Was = Q;
		Q = FMath::Min(4.f, Q + Over / FuseHours * Hours);
		if (F == EA9Fuse::Good && Q >= 1.f) { SetFuse(B, c, EA9Fuse::Blown); News.Add(Dead[c]); }
		else if (F == EA9Fuse::Wire && Q >= 1.f)
		{
			// Tel erimez; ısıyı o devrenin makineleri öder.
			if (Was < 1.f) { News.Add(TEXT("Smoke behind the fuse board. The wire does not melt, the machines pay for it")); }
			for (FA9MachineSave& M : B.Floor.Machines) { if (!M.Recipe.IsNone() && CircuitOf(M.Machine) == c) { M.Condition = FMath::Max(0.f, M.Condition - 12.f * Over * Hours); } }
		}
	}
}

bool A9Floor::FuseTest(FString& Out)
{
	auto Run = [](FA9BaseRecord& B, std::initializer_list<TPair<const TCHAR*, const TCHAR*>> L) { Open(B); for (const auto& P : L) { if (FA9MachineSave* M = Find(B, P.Key)) { M->Recipe = P.Value; M->State = static_cast<uint8>(EA9MachineState::Running); } } };
	auto Until = [](FA9BaseRecord& B, int32 C, float Max) { TArray<FString> N; float T = 0.f; while (T < Max && Fuse(B, C) == EA9Fuse::Good) { Fuses(B, 0.02f, true, N); T += 0.02f; } return T; };
	const TPair<const TCHAR*, const TCHAR*> O2(TEXT("MCH_LS_O2Electrolysis"), TEXT("RCP_LS_Electrolysis")), Co(TEXT("MCH_LS_CO2Scrubber"), TEXT("RCP_LS_CO2Scrub")), Ro(TEXT("MCH_WT_ROSkid"), TEXT("RCP_WT_PurifyGrey"));
	FA9BaseRecord One, Two, All, Wire;
	Run(One, { O2 }); Run(Two, { O2, Co }); Run(All, { O2, Co, Ro }); Run(Wire, { O2, Co, Ro });
	const float T1 = Until(One, 2, 48.f), T2 = Until(Two, 2, 48.f), T3 = Until(All, 2, 48.f);
	// Bir devre yanınca öbürleri yaşar; sökülen sigorta başka gözde çalışır.
	const bool bAlone = !Live(All, 2) && Live(All, 0) && Live(All, 1) && Live(All, 3);
	SetFuse(All, 3, EA9Fuse::Empty); SetFuse(All, 2, EA9Fuse::Good);
	const bool bSwap = Live(All, 2) && !Live(All, 3);
	SetFuse(Wire, 2, EA9Fuse::Wire);
	TArray<FString> N;
	for (int32 i = 0; i < 100; ++i) { Fuses(Wire, 0.02f, true, N); }
	const FA9MachineSave* M = Find(Wire, TEXT("MCH_LS_O2Electrolysis"));
	const bool bWire = Live(Wire, 2) && N.Num() == 1 && M && M->Condition < 90.f;
	FA9BaseRecord Old;
	const bool bOld = Live(Old, 0) && Live(Old, 3);
	Out = FString::Printf(TEXT("tek makine %.0f sa dayanır, iki %.1f sa, üç %.2f sa; yalnız o devre %d, yer değişir %d, tel makineyi yer %d (%.0f %%), eski kayıt %d"), T1, T2, T3, bAlone, bSwap, bWire, M ? M->Condition : -1.f, bOld);
	return T1 >= 47.9f && T2 > 1.f && T2 < 12.f && T3 < 0.6f && bAlone && bSwap && bWire && bOld;
}

// ---------------------------------------------------------------- hava kaçağı
float A9Floor::LeakFlow(const FA9BaseRecord& B)
{
	const float R = B.Floor.HoleMm * 0.0005f;
	return 0.8f * UE_PI * R * R * 0.685f * FMath::Sqrt(259.8f * 293.f) * (1.f - FMath::Clamp(B.Floor.Plug, 0.f, 1.f));
}

float A9Floor::LeakPull(const FA9BaseRecord& B, float Cm)
{
	// Yarım küreden toplanan akış; 5 g, 300 cm2 kağıt, sürükleme katsayısı 1,2.
	const float R = FMath::Max(Cm, 3.f) * 0.01f, V = LeakFlow(B) / (2.f * UE_PI * R * R), Rho = B.Floor.AirKpa * 1000.f / (259.8f * 293.f);
	return 0.5f * Rho * V * V * 0.03f * 1.2f / 0.005f * 100.f;
}

bool A9Floor::Puncture(FA9BaseRecord& B, float Mm)
{
	FA9FloorRecord& F = B.Floor;
	if (!F.bOpen || F.HoleMm > 0.f || F.Patches.Num() >= HoleSpots) { return false; }
	F.HoleMm = Mm; F.Plug = 0.f; F.PlugHours = 0.f; F.HoleHours = 0.f;
	F.HoleSpot = static_cast<uint8>((F.Patches.Num() * 5 + 2) % HoleSpots);
	return true;
}

bool A9Floor::Patch(FA9BaseRecord& B, FString& Why)
{
	FA9FloorRecord& F = B.Floor;
	if (F.HoleMm <= 0.f) { Why = TEXT("Nothing to repair"); return false; }
	if (F.Plug < 0.5f) { Why = TEXT("The air blows the sealant away. Cover the hole first"); return false; }
	if (A9Prod::Have(F.Stock, TEXT("SealRubber")) >= 0.5f) { A9Prod::Add(F.Stock, TEXT("SealRubber"), -0.5f); }
	else if (B.Parts >= 1.f) { B.Parts -= 1.f; }
	else { Why = TEXT("Needs seal rubber or one spare part"); return false; }
	F.Patches.AddUnique(F.HoleSpot);
	F.HoleMm = F.Plug = F.PlugHours = 0.f;
	Why.Reset();
	return true;
}

void A9Floor::Air(FA9BaseRecord& B, float Hours, TArray<FString>& News)
{
	FA9FloorRecord& F = B.Floor;
	if (F.HoleMm > 0.f)
	{
		if (F.PlugHours > 0.f && (F.PlugHours -= Hours) <= 0.f) { F.Plug = 0.f; F.PlugHours = 0.f; }
		const float Was = F.AirKpa;
		if (F.HoleHours == 0.f) { News.Add(TEXT("The pressure falls in the production floor. Something came through the wall")); }
		F.AirKpa *= FMath::Exp(-LeakFlow(B) / RoomM3 * 3600.f * Hours);
		if (Was >= OutKpa && F.AirKpa < OutKpa) { News.Add(TEXT("The production floor lost its air. The door is shut")); }
		// Oyuncu gelmezse mürettebat dört saat sonra dışarıdan yamalar.
		F.HoleHours += Hours;
		if (F.HoleHours > 4.f && A9Base::People(B) > 0 && B.Parts >= 1.f) { B.Parts -= 1.f; F.Patches.AddUnique(F.HoleSpot); F.HoleMm = F.Plug = 0.f; News.Add(TEXT("The crew closed the hole in the production floor from outside")); }
		// Mürettebat ya da yedek parça yoksa da oda sonsuza dek kapalı kalmaz: kaçak robotu 10 saatte sac kaynatır.
		else if (F.HoleHours > 10.f) { F.Patches.AddUnique(F.HoleSpot); F.HoleMm = F.Plug = F.PlugHours = 0.f; News.Add(TEXT("The leak robot welded a plate over the hole in the production floor")); }
	}
	else if (F.AirKpa < RoomKpa)
	{
		const float Up = FMath::Min(RoomKpa - F.AirKpa, 40.f * Hours), Kg = Up / RoomKpa * RoomKg;
		if (B.Oxygen > Kg + 5.f) { B.Oxygen -= Kg; F.AirKpa += Up; }
	}
}

bool A9Floor::AirTest(FString& Out)
{
	FA9BaseRecord B;
	B.Oxygen = 100.f; B.Parts = 2.f;
	Open(B);
	TArray<FString> N;
	FString Why;
	const bool bHole = Puncture(B, 60.f) && !Puncture(B, 60.f);
	const float Far = LeakPull(B, 40.f), Close = LeakPull(B, 10.f);
	float T = 0.f;
	while (B.Floor.AirKpa > OutKpa && T < 5.f) { Air(B, 0.01f, N); T += 0.01f; }
	const bool bShut = N.Num() == 2, bBlown = !Patch(B, Why);                          // iki haber: basınç düşüyor, kapı kapandı; önü açıkken macun tutmaz
	B.Floor.Plug = 0.8f; B.Floor.PlugHours = 0.05f;
	const float P0 = B.Floor.AirKpa;
	Air(B, 0.02f, N);
	const float Slow = P0 - B.Floor.AirKpa;
	Air(B, 0.04f, N);
	const bool bTears = B.Floor.Plug == 0.f;                                             // kağıt bir süre dayanır
	B.Floor.Plug = 0.95f;
	const bool bFixed = Patch(B, Why) && B.Floor.HoleMm == 0.f && B.Floor.Patches.Num() == 1;
	for (int32 i = 0; i < 100; ++i) { Air(B, 0.01f, N); }
	const bool bBack = B.Floor.AirKpa > RoomKpa - 0.1f && B.Oxygen < 95.f;
	// Kimse yok, parça yok: oda yine de kurtulur.
	FA9BaseRecord Alone;
	Alone.Oxygen = 100.f; Alone.Parts = 0.f;
	Open(Alone);
	Puncture(Alone, 60.f);
	for (int32 i = 0; i < 1300; ++i) { Air(Alone, 0.01f, N); }
	const bool bAlone = Alone.Floor.HoleMm == 0.f && Alone.Floor.AirKpa > OutKpa;
	Out = FString::Printf(TEXT("60 mm delik: kapı %.0f dk sonra kapanır; kağıda ivme 40 cm'de %.1f, 10 cm'de %.0f cm/s2; açıkken macun tutmaz %d, kağıt yırtılır %d (%.2f kPa), yama %d, hava döner %d"), T * 60.f, Far, Close, bBlown, bTears, Slow, bFixed, bBack);
	return bHole && T > 0.1f && T < 0.5f && Close > 162.f && Far < 40.f && bShut && bBlown && Slow < 0.6f && bTears && bFixed && bBack && bAlone;
}

bool A9Floor::RobotsTest(FString& Out)
{
	FA9BaseRecord B;
	B.Water = 200.f;
	Open(B);
	TArray<FString> News;
	auto Said = [&News](const TCHAR* W) { return News.ContainsByPredicate([W](const FString& X) { return X.Contains(W); }); };
	A9Prod::Add(B.Floor.Stock, TagFresh, 6.f);
	Robots(B, 1.f, true, News);
	const bool bCart = Said(TEXT("The cart took")) && A9Prod::Have(B.Floor.Stock, TagFresh) < 1.5f;
	FString Why;
	Sow(B, 0, TEXT("Lettuce"), Why);
	B.Floor.Beds[0].Health = 0.8f;
	if (FA9MachineSave* M = Find(B, TEXT("MCH_WT_ROSkid"))) { M->Condition = 30.f; }
	Robots(B, 0.5f, true, News);
	const bool bPlant = Said(TEXT("getting weak")), bWarn = Said(TEXT("will stop soon"));
	News.Reset();
	Robots(B, 0.5f, false, News);
	const bool bDark = News.Num() == 0;
	A9Prod::Add(B.Floor.Stock, TEXT("FunctionalMotor"), 1.f);
	if (FA9MachineSave* M = Find(B, TEXT("MCH_BT_CargoHauler"))) { M->Condition = 25.1f; }
	Robots(B, 2.f, true, News);
	Robots(B, 0.5f, true, News);
	const FA9MachineSave* Cart = Find(B, TEXT("MCH_BT_CargoHauler"));
	const bool bMend = Said(TEXT("stopped")) && Said(TEXT("repaired it")) && Cart && Cart->Condition > 95.f && A9Prod::Have(B.Floor.Stock, TEXT("FunctionalMotor")) < 0.5f;
	Out = FString::Printf(TEXT("taşıyıcı %d, bitki uyarısı %d, aşınma uyarısı %d, elektriksiz susar %d, kol onarır %d"), bCart, bPlant, bWarn, bDark, bMend);
	return bCart && bPlant && bWarn && bDark && bMend;
}
