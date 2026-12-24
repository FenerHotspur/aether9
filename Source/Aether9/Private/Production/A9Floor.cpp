// A9Floor.cpp - üretim katının üsse bağlanması: tablolar, ortak su ve oksijen, güç, bitkiler. Kurallar A9Prod'da.

#include "Engine/DataTable.h"
#include "Moonbase/A9BaseSim.h"
#include "Production/A9Production.h"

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
	FShared Tanks(B);
	TArray<FA9StockItem>& S = B.Floor.Stock;
	for (FA9MachineSave& M : B.Floor.Machines)
	{
		const FA9MachineData* D = Machine(M.Machine);
		if (!D) { continue; }
		const FString Said = A9Prod::Tick(M, *D, Recipe(M.Recipe), S, Hours, bPower);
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
		const bool bFed = A9Prod::Have(S, TagWater) > W + 5.f && A9Prod::Have(S, TagNutrient) >= N;      // son 5 kg su insanındır
		if (bPower && bFed)
		{
			A9Prod::Add(S, TagWater, -W);
			if (!bRipe)
			{
				A9Prod::Add(S, TagNutrient, -N);
				A9Prod::Add(S, TagOxygen, C->O2Bonus_PerHour * Hours);
				X.Hours += Hours * FMath::Lerp(0.4f, 1.f, X.Health);
				if (Growth(X) >= 1.f) { News.Add(FString::Printf(TEXT("%s: ready to pick"), *C->DisplayName.ToString())); }
			}
			X.Health = FMath::Min(1.f, X.Health + 0.02f * Hours);
		}
		else
		{
			const float Was = X.Health;
			X.Health = FMath::Max(0.f, X.Health - (bPower ? 0.035f : 0.012f) * Hours);                    // susuzluk karanlıktan çabuk öldürür
			if (Was >= 0.5f && X.Health < 0.5f) { News.Add(FString::Printf(TEXT("%s: the leaves hang. %s"), *C->DisplayName.ToString(), bPower ? TEXT("No water or nutrient") : TEXT("No light"))); }
			if (X.Health <= 0.f) { News.Add(FString::Printf(TEXT("%s: the plants died"), *C->DisplayName.ToString())); X = FA9BedSave(); }
		}
	}
}
