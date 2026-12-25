// A9BaseSim.h
// Ay üssünün kuralları (dünyadan bağımsız): yapılar, kargo, stok, güç, hava, bakım. Zaman saat cinsindendir.
// Basım hızı ve robotlar Aether9'un kurgusal teknolojisidir; gerçekte kanıtlananlar Documentation/MOONBASE_REPORT.md içindedir.
#pragma once

#include "CoreMinimal.h"
#include "Industry/A9IndustryRecord.h"
#include "Itv/A9ItvYard.h"
#include "Operations/A9OpsRecord.h"
#include "Moonbase/A9Lab.h"
#include "Autonomy/A9AutoRecord.h"
#include "Drone/A9DroneRecord.h"
#include "Mars/A9MarsLandingSim.h"
#include "Research/A9TechRecord.h"
#include "Production/A9Production.h"
#include "Transit/A9TransitRecord.h"
#include "A9BaseSim.generated.h"

/** Sıra dokuların, meshlerin ve A9BasePaths.inl dizisinin sırasıdır; değiştirme. */
enum class EA9Building : uint8 { Habitat, Science, Power, Isru, Garage, Comms, Medical, Greenhouse, Storage, Landing, Count };

enum class EA9BuildState : uint8 { None, Staked, Printing, Shell, Unpacking, Fitted, Connected, Running };

enum class EA9Fault : uint8 { None, Leak, Dust, Drift, Wear };

enum class EA9CargoState : uint8 { None, Loading, Launch, Transfer, Orbit, Descent, Landed, Unloaded, Lost };

enum class EA9CrateState : uint8 { Aboard, OnGround, Moving, Delivered, Registered, Used };

struct FA9BuildingSpec
{
	const TCHAR* Code;
	const TCHAR* Name;
	const TCHAR* Purpose;
	int32 Phase;
	float RadiusM;          // yer seçiminde boş kalması gereken yarıçap
	float DoorM;            // merkezden kapının dışına (0 = kapı yok)
	bool bPressurised;
	int32 Module;           // gereken ithal kalem
	float UsesKw;
	float Reward;           // ilk çalıştırmada bütçeye eklenen
};

struct FA9ItemSpec
{
	const TCHAR* Name;
	const TCHAR* What;
	float Kg, M3, Cost;
	int32 Crate;            // 0 küçük, 1 orta, 2 büyük
	int32 For;              // yapı ya da -1
	float Water, Oxygen, Food, Parts;
};

struct FA9VehicleSpec
{
	const TCHAR* Name;
	const TCHAR* What;
	float Kg, M3, Cost;
	bool bNeedsPad;
	float DryKg, DeckCm, LegCm;
};

USTRUCT()
struct AETHER9_API FA9Crate
{
	GENERATED_BODY()
	UPROPERTY() int32 Id = 0;
	UPROPERTY() int32 Item = 0;
	UPROPERTY() uint8 State = 0;             // EA9CrateState
	UPROPERTY() FVector At = FVector::ZeroVector;
	UPROPERTY() float Yaw = 0.f;
	UPROPERTY() float Condition = 1.f;
};

USTRUCT()
struct AETHER9_API FA9CargoFlight
{
	GENERATED_BODY()
	UPROPERTY() uint8 State = 0;             // EA9CargoState
	UPROPERTY() int32 Vehicle = 0;
	UPROPERTY() TArray<int32> Items;
	UPROPERTY() float Hours = 0.f;           // bu aşamada geçen
	UPROPERTY() FVector Target = FVector::ZeroVector;
	UPROPERTY() float TouchdownMs = 0.f;
	UPROPERTY() float MissM = 0.f;
	UPROPERTY() float LaunchKg = 0.f;
	UPROPERTY() bool bPaid = false;          // teslimat kapandı
	UPROPERTY() float Good = 1.f;            // en kötü kasanın durumu
};

USTRUCT()
struct AETHER9_API FA9BaseBuilding
{
	GENERATED_BODY()
	UPROPERTY() uint8 State = 0;             // EA9BuildState
	UPROPERTY() FVector At = FVector::ZeroVector;
	UPROPERTY() float Yaw = 0.f;
	UPROPERTY() float Printed = 0.f;         // 0..1
	UPROPERTY() float Unpacked = 0.f;        // 0..1
	UPROPERTY() float Integrity = 1.f;
	UPROPERTY() float Condition = 1.f;       // donanım
	UPROPERTY() float PressureKpa = 0.f;
	UPROPERTY() float TempC = -20.f;
	UPROPERTY() uint8 Fault = 0;             // EA9Fault
	/** Yıpranan parçanın aşınması; 1 olunca arıza çıkar. Bakım sıfırlar. */
	UPROPERTY() float Wear = 0.f;
	UPROPERTY() bool bCabled = false;
};

/** Üssün kalıcı kaydı: Ay hafızasının (FA9LunarMemoryRecord) içinde saklanır, ayrı kayıt sistemi yoktur. */
USTRUCT()
struct AETHER9_API FA9BaseRecord
{
	GENERATED_BODY()
	UPROPERTY() bool bFounded = false;
	UPROPERTY() FVector Lander = FVector::ZeroVector;
	UPROPERTY() float LanderYaw = 0.f;
	UPROPERTY() double Hours = 0.0;          // float iken 341 günden sonra küçük adımlar kayboluyordu (23.12.2026)
	UPROPERTY() float Budget = 700.f;
	UPROPERTY() float FeedT = 0.f;           // elenmiş regolit
	UPROPERTY() float DugT = 0.f;            // toplam yerel malzeme
	UPROPERTY() float ImportedKg = 0.f;
	UPROPERTY() float Water = 60.f;
	UPROPERTY() float Oxygen = 40.f;
	UPROPERTY() float Food = 12.f;
	UPROPERTY() float Parts = 1.f;
	UPROPERTY() float BatteryKwh = 0.f;
	UPROPERTY() float ArrayDust = 0.f;       // 0..1 verim kaybı
	/** Elektrik kısıtlaması sürüyor; gece başladı; mürettebattan sonra kim elektrik alır (0 bilim, 1 sera, 2 oksijen); ek reaktörler. */
	UPROPERTY() bool bSaving = false;
	UPROPERTY() bool bDark = false;
	UPROPERTY() uint8 NightFirst = 0;
	UPROPERTY() int32 Reactors = 0;
	UPROPERTY() float Science = 0.f;
	UPROPERTY() bool bRobots = false;
	UPROPERTY() int32 NextCrate = 1;
	UPROPERTY() int32 Flights = 0;
	/** Son uykudan beri uyanık geçen üs saati; uyku yalnız yorgunken ve bir gecelik. */
	UPROPERTY() float Awake = 5.f;
	/** Oyuncu başka görevde uçarken üste geçen, henüz işlenmemiş saatler. */
	UPROPERTY() float AwayHours = 0.f;
	UPROPERTY() int32 Events = 0;
	UPROPERTY() int32 Repairs = 0;
	UPROPERTY() float NextFault = 150.f;
	UPROPERTY() int32 StagesDone = 0;
	UPROPERTY() int32 Deliveries = 0;
	/** Meridian istasyonundan yola çıkan kasalar: sıradaki uçuşa ücretsiz eklenir (yedek parça). */
	UPROPERTY() int32 Freight = 0;
	/** Dark Horizon donanımı: teslim alındı mı, deneme saati (-1 = başlamadı). */
	UPROPERTY() bool bRelayHere = false;
	UPROPERTY() bool bScienceHere = false;
	UPROPERTY() bool bCampHere = false;
	UPROPERTY() float RelayTest = -1.f;
	UPROPERTY() float ScienceTest = -1.f;
	/** Seyir odası: teslim alındı mı, kurulma payı, yeri. */
	UPROPERTY() bool bLoungeHere = false;
	UPROPERTY() float LoungeWork = 0.f;
	UPROPERTY() FVector LoungeAt = FVector::ZeroVector;
	UPROPERTY() float LoungeYaw = 0.f;
	/** Görev merkezi: planlar, defter, oda aşaması. */
	UPROPERTY() FA9OpsRecord Ops;
	/** Sanayi: jeoloji taraması, örnekler, laboratuvar. */
	UPROPERTY() FA9IndustryRecord Industry;
	/** Mars gemisi ITV-01: Ay yörüngesindeki yapım. */
	UPROPERTY() FA9ItvRecord Itv;
	/** Keşif araçları (A9DroneFlight). */
	UPROPERTY() FA9DroneRecord Drone;
	/** Mars inişi benzetimi (A9MarsLander). */
	UPROPERTY() FA9MarsLandingRecord MarsLanding;
	/** Otonom çalışma: görevler, çalışanlar, Mars robot sahası (A9Auto). */
	UPROPERTY() FA9AutoRecord Auto;
	/** Araştırma ve teknoloji (A9Tech). Boşsa eski kayıt: her şey açık. */
	UPROPERTY() FA9TechRecord Tech;
	/** SCI-02'nin deneyleri (A9Lab). */
	UPROPERTY() FA9LabRecord Lab;
	/** Atölye, su ve hava, sera katı (A9Floor). */
	UPROPERTY() FA9FloorRecord Floor;
	/** Ulaşım ağı: uçulan yollar, yolculuk defteri (A9TransitBook). */
	UPROPERTY() FA9TransitRecord Transit;
	/** Kitaplık: her kitapta kalınan yer (harf). */
	UPROPERTY() TArray<int32> BookAt;
	/** Yedek kaskın dolaba döneceği üs saati; 0 yerinde (A9BaseLocker). */
	UPROPERTY() float HelmetBack = 0.f;
	/** Soğutma giysisinin ezik hortum payı, 0..1 (A9Garment). */
	UPROPERTY() float TubeFold = 0.f;
	/** Motorlar için sıvı oksijen, kg (Ares Gate). */
	UPROPERTY() float LoxKg = 0.f;
	UPROPERTY() bool bDrop = false;          // oyuncunun seçtiği kargo iniş yeri
	UPROPERTY() FVector Drop = FVector::ZeroVector;
	UPROPERTY() TArray<FA9BaseBuilding> Buildings;
	UPROPERTY() TArray<FA9Crate> Crates;
	UPROPERTY() FA9CargoFlight Flight;
	UPROPERTY() TArray<FString> Log;
};

namespace A9Base
{
	constexpr int32 N = static_cast<int32>(EA9Building::Count);
	constexpr int32 LoungeItem = 18, ReactorItem = 19;
	/** Güneş dizisi ile POWER-03'ün küçük reaktörü (kurgu; örnek alınan plan: NASA Lunar Reactor-1, 20 kW). Toplam eskisi gibi 62 kW. */
	constexpr float ArrayKw = 50.f, NightKw = 12.f, ReactorKw = 20.f, Standby = 0.10f;
	constexpr int32 MaxReactors = 2;
	constexpr float LoungeHours = 8.f;
	constexpr float PrintTph = 4.f, DigTph = 4.6f, UnpackHours = 6.f, WorkKpa = 34.5f;
	AETHER9_API const TArray<FA9BuildingSpec>& Buildings();
	AETHER9_API const TArray<FA9ItemSpec>& Items();
	AETHER9_API const TArray<FA9VehicleSpec>& Vehicles();
	/** Basılacak kütle: modelin kordon hacmi x 2.0 t/m3. */
	AETHER9_API float ShellTonnes(int32 Building);
	AETHER9_API int32 ShellLayers(int32 Building);
	/** Yazıcı ucu, yapı yerelinde (cm). Progress 0..1. */
	AETHER9_API FVector NozzleAt(int32 Building, float Progress);

	AETHER9_API void Init(FA9BaseRecord& B);
	AETHER9_API FA9BaseBuilding& At(FA9BaseRecord& B, EA9Building I);
	AETHER9_API bool Running(const FA9BaseRecord& B, EA9Building I);
	AETHER9_API int32 RunningCount(const FA9BaseRecord& B);
	/** 1 karakol, 2 araştırma üssü, 3 yerleşim, 4 tamam */
	AETHER9_API int32 Phase(const FA9BaseRecord& B);
	/** Beş aşamalı gelişim. 1 iniş yeri, 2 yaşam, 3 sanayi, 4 yerleşim, 5 ileri karakol, 6 hepsi tamam. */
	AETHER9_API int32 Stage(const FA9BaseRecord& B);
	AETHER9_API const TCHAR* StageName(int32 S);
	/** Aşamanın hedefleri: metin ve bitti mi. */
	AETHER9_API void StageGoals(const FA9BaseRecord& B, int32 S, TArray<TPair<FString, bool>>& Out);
	/** Kargonun inmesine kalan saat; uçuş yoksa -1. */
	AETHER9_API float HoursToLanding(const FA9BaseRecord& B);
	AETHER9_API int32 PrintJob(const FA9BaseRecord& B);

	/** Dizinin gördüğü güneş, 0..1; üssün tarihinden ve yerinden hesaplanır. */
	AETHER9_API float SunShare(const FA9BaseRecord& B);
	AETHER9_API float PowerMade(const FA9BaseRecord& B);
	/** Güneş tepedeyken üretilen. */
	AETHER9_API float PowerDay(const FA9BaseRecord& B);
	/** Her şey açıkken gereken; şimdi gerçekten kullanılan. */
	AETHER9_API float PowerWanted(const FA9BaseRecord& B);
	AETHER9_API float PowerUsed(const FA9BaseRecord& B);
	/** Çalışıyor ve elektriği kesilmemiş. */
	AETHER9_API bool Powered(const FA9BaseRecord& B, EA9Building I);
	AETHER9_API const TCHAR* NightName(int32 First);
	/** Üste yaşayanlar, oyuncu dâhil; yaşam alanı yokken 0. */
	AETHER9_API int32 People(const FA9BaseRecord& B);
	/** Yemek kaç gün yeter. Stok bir kişilik gündür. */
	AETHER9_API float FoodDays(const FA9BaseRecord& B);
	AETHER9_API float BatteryMax(const FA9BaseRecord& B);

	/** Boş = verilebilir; dolu = sebep. */
	AETHER9_API FString CanStake(const FA9BaseRecord& B, int32 Building);
	AETHER9_API FString CanOrder(const FA9BaseRecord& B, int32 Vehicle, const TArray<int32>& Load);
	AETHER9_API bool Order(FA9BaseRecord& B, int32 Vehicle, const TArray<int32>& Load);
	AETHER9_API void Stake(FA9BaseRecord& B, int32 Building, const FVector& Where, float Yaw);
	AETHER9_API FString CanUnpack(const FA9BaseRecord& B, int32 Building);
	AETHER9_API bool Unpack(FA9BaseRecord& B, int32 Building);
	AETHER9_API bool Register(FA9BaseRecord& B, int32 CrateId);
	/** Dark Horizon donanım denemesi (0 röle, 1 bilim seti). Boş = başlatılabilir / başladı; dolu = sebep. */
	AETHER9_API FString CanTestKit(const FA9BaseRecord& B, int32 Kit);
	AETHER9_API bool TestKit(FA9BaseRecord& B, int32 Kit);
	/** İniş bitti: kasaları oluşturur. Sert iniş kargoya zarar verir. */
	AETHER9_API void Touchdown(FA9BaseRecord& B, const FVector& Where, float Ms, float MissM, float TiltDeg);
	/** Test: basınç ve sistem denemesi bitti. */
	AETHER9_API bool Commission(FA9BaseRecord& B, int32 Building);
	AETHER9_API bool Repair(FA9BaseRecord& B, int32 Building, FString& OutWhy);

	/** Olay metinleri (yeni kayıtlar) OutEvents'e eklenir. */
	AETHER9_API void Tick(FA9BaseRecord& B, float Hours, TArray<FString>& OutEvents);
	AETHER9_API FString NextStep(const FA9BaseRecord& B);
	AETHER9_API const TCHAR* StateText(uint8 S);
	AETHER9_API const TCHAR* FaultText(uint8 F);
	/** Arızalar şansla değil aşınmayla gelir: bu yapıda hangi parça aşınır ve ne kadar aşındı (güneş dizisinde toz). */
	AETHER9_API EA9Fault FaultKind(int32 Building);
	AETHER9_API const TCHAR* PartName(int32 Building);
	AETHER9_API float WearOf(const FA9BaseRecord& B, int32 Building);
	/** Arıza çıkmadan bakım. Dolu dönüş metni OutWhy. */
	AETHER9_API bool Service(FA9BaseRecord& B, int32 Building, FString& OutWhy);
	constexpr float WearNotice = 0.70f, DustFault = 0.35f;
	AETHER9_API const TCHAR* CargoText(uint8 S);
	/** On yapıyı da kuran hızlı oyun: kazanılabilir mi, kütle ve bütçe tutarlı mı? */
	AETHER9_API bool SelfTest(FString& OutText);
}
