// A9Tech.h
// Teknoloji ağacı (dünyadan bağımsız kurallar). Kariyer 1960'ların tekniğiyle başlar; makineler ve özerklik araştırmayla açılır.
// Akış: araştırma (bilgi ister) -> oyuncu ilk örneği onaylar (para ister) -> deneme -> kullanımda. Tarih bilgileri: Documentation/TECHNOLOGY.md
#pragma once

#include "CoreMinimal.h"
#include "Research/A9TechRecord.h"

struct FA9BaseRecord;

namespace A9Tech
{
	enum EState : uint8 { Closed, Research, Waiting, Testing, Fixing, Retest, Ready };
	enum ETeam : uint8 { Machines, Computers, Life, TeamCount };
	enum EBranch : uint8 { Spacecraft, Propulsion, Navigation, Computing, Robotics, Intelligence, Communication, Energy, LifeSupport, Exploration, Mining, Instruments, Materials, Medicine, Habitat, Logistics, BranchCount };
	enum EFind : int32 { NoFind = 0, CoreRead = 1, NightLived = 2, MarsSoil = 4, LongStay = 8 };

	/** Sıra kayda yazılır: yalnız sona ekle. */
	enum ETech : int32
	{
		Rockets, GuidanceComputer, Radio, AirCleaner, FuelCell, HandTools,
		Circuits, Manipulator, DrivenRover, Builders, SampleTubes, Microprocessor, AutoLanding, WaterRecovery, Exercise, Spectrometer,
		LongArm, AirRecovery, Batteries, Modules, Relays,
		TerrainSight, SelfDriving, FaultFinder, Scheduler, IonDrive,
		RobotCare, AutoSupply, SoilPrinter, SoilOxygen, LampPlants, SmallReactor, Rotorcraft, DustShield, RocketLanding,
		MarsMachines, MarsWater, Teamwork, Settlement,
		TechCount
	};

	struct FTech
	{
		const TCHAR* Name;
		uint8 Branch, Era, Team;
		float Hours, Data, Cost;
		TArray<int32> Needs;
		int32 Find;
		const TCHAR* History;        // gerçekte ne oldu
		const TCHAR* Gives;          // oyunda ne değişir
		const TCHAR* Flaw;           // ilk denemenin bulduğu kusur; boş = kusursuz geçer
		bool bAhead;                 // gerçekte daha yapılmadı ya da oyun tarihinden önceye alındı
	};

	AETHER9_API const TArray<FTech>& All();
	AETHER9_API const TCHAR* BranchName(int32 B);
	AETHER9_API const TCHAR* EraName(int32 E);
	AETHER9_API const TCHAR* TeamName(int32 T);
	AETHER9_API const TCHAR* StateText(uint8 S);
	AETHER9_API const TCHAR* FindText(int32 F);

	/** Yeni kariyer: 1960'ların tekniği. Eski kayıtta çağrılmaz. */
	AETHER9_API void Begin(FA9BaseRecord& B);
	/** Araştırma bu kariyerde işliyor mu; false = eski kayıt, her şey açık. */
	AETHER9_API bool IsOn(const FA9BaseRecord& B);
	AETHER9_API bool Has(const FA9BaseRecord& B, int32 Tech);
	/** Hazırsa Good, değilse 1. Eski kayıtta 1: denge değişmez. */
	AETHER9_API float Rate(const FA9BaseRecord& B, int32 Tech, float Good);
	/** Boş = açık; dolu = "Needs research: ..." */
	AETHER9_API FString Lock(const FA9BaseRecord& B, int32 Tech);

	/** İçinde bulunulan çağ, 1..7. */
	AETHER9_API int32 Era(const FA9BaseRecord& B);
	AETHER9_API int32 Project(const FA9BaseRecord& B, int32 Team);
	AETHER9_API float Speed(const FA9BaseRecord& B, int32 Team);
	AETHER9_API float HoursFor(const FA9BaseRecord& B, int32 Tech);
	/** Boş = başlatılabilir; dolu = sebep. */
	AETHER9_API FString CanStart(const FA9BaseRecord& B, int32 Tech);
	AETHER9_API bool Start(FA9BaseRecord& B, int32 Tech);
	AETHER9_API FString CanApprove(const FA9BaseRecord& B, int32 Tech);
	AETHER9_API bool Approve(FA9BaseRecord& B, int32 Tech);
	/** Ekiplerin önerisi; -1 yok. */
	AETHER9_API int32 Advice(const FA9BaseRecord& B, int32 Team);
	/** Biten uçuş: bilgi ve bir aylık çalışma getirir. */
	AETHER9_API void OnMission(FA9BaseRecord& B, const FString& Id, int32 Grade, TArray<FString>& Out);
	AETHER9_API void Tick(FA9BaseRecord& B, float Hours, TArray<FString>& Out);
	AETHER9_API bool SelfTest(FString& Out);
}
