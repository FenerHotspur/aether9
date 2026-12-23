// A9ExpeditionSave.cpp

#include "Expedition/A9ExpeditionSave.h"

#include "Save/A9SaveStore.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9ExSave, Log, All);

int32 FA9ExpeditionRecord::Science() const
{
	int32 S = SampleCount() * 12;
	if (Experiments & 1) { S += 15; }
	if (Experiments & 2) { S += 12; }
	if (Experiments & 4) { S += 3; }
	if (Experiments & 8) { S += 10; }
	return S;   // en çok 100
}

const TCHAR* FA9ExpeditionRecord::PhaseTitle(EA9ExPhase P)
{
	static const TCHAR* N[] = { TEXT("Launch Preparation"), TEXT("Countdown"), TEXT("Launch"), TEXT("Earth Orbit"), TEXT("Departure Burn"), TEXT("Outbound Journey"), TEXT("Lunar Orbit Insertion"),
		TEXT("Lunar Orbit"), TEXT("Lunar Landing"), TEXT("Lunar Surface"), TEXT("Lunar Ascent"), TEXT("Rendezvous and Docking"), TEXT("Homeward Burn"), TEXT("Journey Home"), TEXT("Earth Return"), TEXT("Complete"), TEXT("Failed"), TEXT("Meridian Station") };
	return N[FMath::Clamp(static_cast<int32>(P), 0, static_cast<int32>(UE_ARRAY_COUNT(N)) - 1)];
}

FString FA9ExpeditionRecord::TimeText() const
{
	const int64 M = static_cast<int64>(FMath::Max(MissionTime, 0.0) / 60.0);
	return M >= 1440 ? FString::Printf(TEXT("%lldd %02lldh %02lldm"), M / 1440, (M / 60) % 24, M % 60) : FString::Printf(TEXT("%lldh %02lldm"), M / 60, M % 60);
}

bool A9ExpeditionSave::Write(const FA9ExpeditionRecord& R)
{
	UA9ExpeditionSave* S = Cast<UA9ExpeditionSave>(A9Save::Get(EA9SaveCat::Expedition));
	if (!S) { return false; }
	S->Record = R;
	A9Save::Touch(EA9SaveCat::Expedition);
	UE_LOG(LogA9ExSave, Display, TEXT("[A9] Sefer kaydı: %s"), FA9ExpeditionRecord::PhaseTitle(R.Phase));
	return true;
}

bool A9ExpeditionSave::Read(FA9ExpeditionRecord& Out)
{
	const UA9ExpeditionSave* S = Exists() ? Cast<UA9ExpeditionSave>(A9Save::Get(EA9SaveCat::Expedition)) : nullptr;
	if (!S) { return false; }
	Out = S->Record;
	return true;
}

bool A9ExpeditionSave::Exists() { return A9Save::Has(EA9SaveCat::Expedition); }
void A9ExpeditionSave::Clear() { A9Save::Clear(EA9SaveCat::Expedition); }
