// A9LunarMemory.cpp

#include "Living/A9LunarMemory.h"

#include "Kismet/GameplayStatics.h"
#include "Save/A9SaveStore.h"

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
			TEXT("The Apollo 11 plaque, on the leg of the descent stage, says the crew came in peace for all mankind."), TEXT("EX_FindPlaque") },
		{ TEXT("Rover 2"), TEXT("SM_EX_Arac_Kirik"), 96.0, 250.0, 2.8f, TEXT("Read the last page of the log"),
			TEXT("The front wheel folded in a hidden crater, 1968. The crew walked home, and left the beacon on so somebody could find it."),
			TEXT("On Apollo 17, in December 1972, the crew mended a broken rover fender with maps, tape and clamps."), TEXT("EX_FindRover") } };
	return L;
}

FA9LunarMemoryRecord& A9LunarMemory::Get()
{
	// Kayıt nesnesi A9SaveStore'da yaşar: kariyer değişince yenisi gelir, eski içerik karışamaz.
	return CastChecked<UA9LunarMemorySave>(A9Save::Get(EA9SaveCat::Moon))->Record;
}

bool A9LunarMemory::Save() { A9Save::Touch(EA9SaveCat::Moon); return true; }

void A9LunarMemory::ResetTest()
{
	if (!A9Save::IsTest()) { return; }
	A9Save::Clear(EA9SaveCat::Moon);
	Get() = FA9LunarMemoryRecord();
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
int32 A9LunarMemory::FoundCount() { return static_cast<int32>(FMath::CountBits64(static_cast<uint32>(Get().Found))); }

bool A9LunarMemory::SelfTest(FString& Out)
{
	FA9LunarMemoryRecord R;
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
	// Belleğe yazılıp geri okunan kayıt aynı mı (dosya düzeni A9Save::SelfTest'te sınanır).
	UA9LunarMemorySave* Out1 = Cast<UA9LunarMemorySave>(UGameplayStatics::CreateSaveGameObject(UA9LunarMemorySave::StaticClass()));
	Out1->Record = R;
	Out1->Record.Found = 9;
	TArray<uint8> Bytes;
	const bool bWrote = UGameplayStatics::SaveGameToMemory(Out1, Bytes);
	const UA9LunarMemorySave* Got = bWrote ? Cast<UA9LunarMemorySave>(UGameplayStatics::LoadGameFromMemory(Bytes)) : nullptr;
	const bool bOk = Got && Got->Record.Found == 9 && Got->Record.Sites.Num() == 1 && Got->Record.Sites[0].Steps == S.Steps && Got->Record.Sites[0].bStageLeft;
	Out = FString::Printf(TEXT("yaz/oku %d (%d bayt), konum hatası en çok %.1f cm"), bOk ? 1 : 0, Bytes.Num(), Worst);
	return bOk && Worst < 1.6;
}
