// A9LunarMemory.cpp

#include "Living/A9LunarMemory.h"

#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Crc.h"
#include "Misc/Parse.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Memory, Log, All);

FString FA9MoonSite::Coordinates() const
{
	// 1 derece enlem = 30,3 km. Harita +X kuzey sayılır.
	const double Lat = 26.13 + Location.X * 0.01 / 30323.0, Lon = 3.63 + Location.Y * 0.01 / (30323.0 * FMath::Cos(FMath::DegreesToRadians(26.13)));
	return FString::Printf(TEXT("%.4f N, %.4f E"), Lat, Lon);
}

int32 FA9MoonSite::Pack(const FVector& P) const
{
	const int32 X = FMath::Clamp(FMath::RoundToInt32((P.X - Location.X) / 2.0), -32000, 32000), Y = FMath::Clamp(FMath::RoundToInt32((P.Y - Location.Y) / 2.0), -32000, 32000);
	return static_cast<int32>((static_cast<uint32>(static_cast<uint16>(static_cast<int16>(X))) << 16) | static_cast<uint16>(static_cast<int16>(Y)));
}

FVector FA9MoonSite::Unpack(int32 V) const
{
	const uint32 U = static_cast<uint32>(V);
	return FVector(Location.X + static_cast<int16>(U >> 16) * 2.0, Location.Y + static_cast<int16>(U & 0xFFFF) * 2.0, Location.Z);
}

uint32 UA9LunarMemorySave::ComputeCheck() const
{
	FString Text;
	FA9LunarMemoryRecord::StaticStruct()->ExportText(Text, &Record, nullptr, nullptr, PPF_None, nullptr);
	return FCrc::StrCrc32(*FString::Printf(TEXT("%d|%d|%s"), Version, Sequence, *Text));
}

namespace
{
	FA9LunarMemoryRecord GRecord;
	bool bRecordLoaded = false;

	bool MemoryTest()
	{
		const IConsoleVariable* Pilot = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.TestPilot"));
		return (Pilot && Pilot->GetInt() != 0) || FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"));
	}

	FString MemorySlot(int32 I, bool bSelf)
	{
		return FString(bSelf ? TEXT("Aether9_Moon_SelfTest_") : (MemoryTest() ? TEXT("Aether9_Moon_Test_") : TEXT("Aether9_Moon_"))) + (I == 0 ? TEXT("A") : TEXT("B"));
	}

	UA9LunarMemorySave* LoadMemory(const FString& Name)
	{
		if (!UGameplayStatics::DoesSaveGameExist(Name, 0)) { return nullptr; }
		UA9LunarMemorySave* S = Cast<UA9LunarMemorySave>(UGameplayStatics::LoadGameFromSlot(Name, 0));
		if (!S || S->Version != 1 || S->Check != S->ComputeCheck())
		{
			UE_LOG(LogA9Memory, Warning, TEXT("[A9] Ay kaydı bozuk, atlandı: %s"), *Name);
			return nullptr;
		}
		return S;
	}

	bool WriteMemory(const FA9LunarMemoryRecord& R, bool bSelf)
	{
		const UA9LunarMemorySave* A = LoadMemory(MemorySlot(0, bSelf));
		const UA9LunarMemorySave* B = LoadMemory(MemorySlot(1, bSelf));
		const int32 Target = !A ? 0 : (!B ? 1 : (A->Sequence < B->Sequence ? 0 : 1));
		const int32 Seq = FMath::Max(A ? A->Sequence : 0, B ? B->Sequence : 0) + 1;
		UA9LunarMemorySave* S = Cast<UA9LunarMemorySave>(UGameplayStatics::CreateSaveGameObject(UA9LunarMemorySave::StaticClass()));
		S->Record = R;
		S->Sequence = Seq;
		S->Check = S->ComputeCheck();
		if (!UGameplayStatics::SaveGameToSlot(S, MemorySlot(Target, bSelf), 0)) { return false; }
		const UA9LunarMemorySave* Back = LoadMemory(MemorySlot(Target, bSelf));
		return Back && Back->Sequence == Seq;
	}

	bool ReadMemory(FA9LunarMemoryRecord& Out, bool bSelf)
	{
		const UA9LunarMemorySave* A = LoadMemory(MemorySlot(0, bSelf));
		const UA9LunarMemorySave* B = LoadMemory(MemorySlot(1, bSelf));
		const UA9LunarMemorySave* S = !A ? B : (!B ? A : (A->Sequence > B->Sequence ? A : B));
		if (!S) { return false; }
		Out = S->Record;
		return true;
	}
}

const TArray<FA9Find>& A9LunarMemory::Finds()
{
	static const TArray<FA9Find> L = {
		{ TEXT("Scout 3"), TEXT("SM_EX_Sonda"), 62.0, 165.0, 1.1f, TEXT("Read the camera log"),
			TEXT("Unmanned lander, 1966. Its last picture shows only its own shadow, growing longer. The battery died at sunset."),
			TEXT("Luna 9 made the first soft landing on the Moon on 3 February 1966 and sent the first pictures from its surface."), TEXT("EX_FindScout") },
		{ TEXT("Zarya beacon"), TEXT("SM_EX_Verici"), 338.0, 205.0, 0.6f, TEXT("Listen to the carrier tone"),
			TEXT("Set down by the Krasnograd agency and never announced. It still answers to the tone of 1957."),
			TEXT("Sputnik 1 sent its radio pulses for about three weeks after 4 October 1957."), TEXT("EX_FindZarya") },
		{ TEXT("Mirror array"), TEXT("SM_EX_Yansitici"), 24.0, 118.0, 1.7f, TEXT("Clean the mirrors"),
			TEXT("64 corner mirrors. A small pilot transmitter helps ground stations aim. The mirrors need no power at all."),
			TEXT("Mirrors left by Apollo 11, 14 and 15 are still used to measure the distance to the Moon with lasers."), TEXT("EX_FindMirror") },
		{ TEXT("Listening post"), TEXT("SM_EX_Kayitci"), 262.0, 236.0, 2.3f, TEXT("Read the recorder"),
			TEXT("Three years of moonquakes on tape. The strongest came from the far side, every 27 days, as Earth pulled."),
			TEXT("The Apollo seismometers recorded deep moonquakes tied to the tides until they were switched off on 30 September 1977."), TEXT("EX_FindQuake") },
		{ TEXT("Scout 1"), TEXT("SM_EX_Enkaz"), 140.0, 285.0, 3.1f, TEXT("Recover the flight recorder"),
			TEXT("It was meant to land. The engine shut down 40 m too high. The recorder kept a heartbeat for later."),
			TEXT("Luna 2 was the first object to reach the Moon. It struck the surface on 14 September 1959."), TEXT("EX_FindWreck") },
		{ TEXT("The plaque"), TEXT("SM_EX_Plaket"), 196.0, 190.0, 4.0f, TEXT("Read the plaque"),
			TEXT("Engraved by the people who built the lander. One line: We went as far as you could see."),
			TEXT("The Apollo 11 plaque, on the leg of the descent stage, says the crew came in peace for all mankind."), TEXT("EX_FindPlaque") } };
	return L;
}

FA9LunarMemoryRecord& A9LunarMemory::Get()
{
	if (!bRecordLoaded)
	{
		bRecordLoaded = true;
		GRecord = FA9LunarMemoryRecord();
		const bool bHad = ReadMemory(GRecord, false);
		int32 Steps = 0, Tracks = 0;
		for (const FA9MoonSite& S : GRecord.Sites) { Steps += S.Steps.Num(); Tracks += S.Tracks.Num(); }
		UE_LOG(LogA9Memory, Display, TEXT("[A9] Ay hafızası: %s, %d iniş yeri, %d adım, %d iz noktası, %d buluntu"), bHad ? TEXT("okundu") : TEXT("yeni"), GRecord.Sites.Num(), Steps, Tracks, FoundCount());
	}
	return GRecord;
}

bool A9LunarMemory::Save()
{
	const bool bOk = WriteMemory(Get(), false);
	UE_LOG(LogA9Memory, Display, TEXT("[A9] Ay hafızası yazıldı: %d iniş yeri, %s"), GRecord.Sites.Num(), bOk ? TEXT("geri okundu") : TEXT("YAZILAMADI"));
	return bOk;
}

void A9LunarMemory::ResetTest()
{
	if (!MemoryTest()) { return; }
	for (int32 i = 0; i < 2; ++i) { UGameplayStatics::DeleteGameInSlot(MemorySlot(i, false), 0); }
	GRecord = FA9LunarMemoryRecord();
	bRecordLoaded = true;
}

FA9MoonSite& A9LunarMemory::AddSite(const FString& Mission, const FVector& Location, const FRotator& Rotation)
{
	FA9LunarMemoryRecord& R = Get();
	while (R.Sites.Num() >= MaxSites) { R.Sites.RemoveAt(R.Sites[0].Mission == TEXT("Moonbase") ? 1 : 0); }   // üssün izleri düşmez
	FA9MoonSite& S = R.Sites.AddDefaulted_GetRef();
	S.Id = R.NextId++;
	S.When = FDateTime::Now();
	S.Mission = Mission;
	S.Location = Location;
	S.Rotation = Rotation;
	return S;
}

FA9MoonSite* A9LunarMemory::Find(int32 Id) { return Get().Sites.FindByPredicate([Id](const FA9MoonSite& S) { return S.Id == Id; }); }
int32 A9LunarMemory::FoundCount() { return static_cast<int32>(FMath::CountBits64(static_cast<uint32>(GRecord.Found))); }

bool A9LunarMemory::SelfTest(FString& Out)
{
	for (int32 i = 0; i < 2; ++i) { UGameplayStatics::DeleteGameInSlot(MemorySlot(i, true), 0); }
	FA9LunarMemoryRecord R, Got;
	FA9MoonSite S;
	S.Id = 1; S.Location = FVector(1000.0, -2000.0, 300.0); S.Left = 5; S.bStageLeft = true;
	double Worst = 0.0;
	for (int32 i = 0; i < 500; ++i)
	{
		const FVector P(1000.0 + FMath::Sin(i * 0.7) * 60000.0, -2000.0 + FMath::Cos(i * 1.3) * 60000.0, 0.0);
		S.Steps.Add(S.Pack(P));
		S.StepYaw.Add(static_cast<uint8>(i));
		Worst = FMath::Max(Worst, FVector::Dist2D(P, S.Unpack(S.Steps.Last())));
	}
	R.Sites.Add(S);
	bool bOk = WriteMemory(R, true);
	R.Found = 9;
	bOk &= WriteMemory(R, true) && ReadMemory(Got, true) && Got.Found == 9 && Got.Sites.Num() == 1 && Got.Sites[0].Steps.Num() == 500 && Got.Sites[0].bStageLeft;
	if (UA9LunarMemorySave* Bad = LoadMemory(MemorySlot(1, true))) { Bad->Record.Found = 0; UGameplayStatics::SaveGameToSlot(Bad, MemorySlot(1, true), 0); }
	const bool bBack = ReadMemory(Got, true) && Got.Found == 0 && Got.Sites.Num() == 1;
	for (int32 i = 0; i < 2; ++i) { UGameplayStatics::DeleteGameInSlot(MemorySlot(i, true), 0); }
	Out = FString::Printf(TEXT("yaz/oku %d, bozuk yuvada geri düşme %d, konum hatası en çok %.1f cm"), bOk ? 1 : 0, bBack ? 1 : 0, Worst);
	return bOk && bBack && Worst < 1.6;
}
