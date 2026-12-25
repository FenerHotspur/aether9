// A9LunarMemory.h
// Ay'ın hafızası: her iniş yeri, geride kalan donanım, ayak ve tekerlek izleri, bulunan kayıtlar. Kariyerin
// "Moon" bölümüdür; kopyalar, sağlama ve arka planda yazma A9SaveStore'dadır. Yükseklikler saklanmaz; zeminden yeniden ölçülür.
#pragma once

#include "CoreMinimal.h"
#include "Defense/A9HeliosDesk.h"
#include "Defense/A9Rock.h"
#include "Health/A9Health.h"
#include "GameFramework/SaveGame.h"
#include "Horizon/A9HorizonSim.h"
#include "Moonbase/A9BaseSim.h"
#include "Station/A9StationSim.h"
#include "Talk/A9TalkMind.h"
#include "A9LunarMemory.generated.h"

USTRUCT()
struct AETHER9_API FA9MoonSite
{
	GENERATED_BODY()

	UPROPERTY() int32 Id = 0;
	UPROPERTY() FDateTime When = FDateTime(0);
	UPROPERTY() FString Mission;
	UPROPERTY() FVector Location = FVector::ZeroVector;   // araç merkezi, dünya (cm)
	UPROPERTY() FRotator Rotation = FRotator::ZeroRotator;
	/** Kalkıştan sonra alt kademe burada kalır. */
	UPROPERTY() bool bStageLeft = false;
	UPROPERTY() float TouchdownMs = 0.f;
	UPROPERTY() int32 Samples = 0;
	UPROPERTY() int32 Science = 0;
	/** 1 istasyon, 2 sismometre, 4 flama, 8 ay aracı. Konum: X, Y (dünya cm), Z = yön (derece). */
	UPROPERTY() int32 Left = 0;
	UPROPERTY() FVector Station = FVector::ZeroVector;
	UPROPERTY() FVector Seismo = FVector::ZeroVector;
	UPROPERTY() FVector Pennant = FVector::ZeroVector;
	UPROPERTY() FVector Rover = FVector::ZeroVector;
	UPROPERTY() float WalkedM = 0.f;
	UPROPERTY() float DroveM = 0.f;
	UPROPERTY() int32 Visits = 1;
	/** Araçtan 2 cm'lik adımlarla iki int16; en yeni sonda. */
	UPROPERTY() TArray<int32> Steps;
	UPROPERTY() TArray<uint8> StepYaw;
	/** Aracın yolu; MIN_int32 = kesinti. */
	UPROPERTY() TArray<int32> Tracks;

	FString Title() const { return FString::Printf(TEXT("Site %d"), Id); }
	/** Arazi modelinin dayandığı bölgeye göre yaklaşık koordinat (Apollo 15 bölgesi, 26.1 K 3.6 D). */
	FString Coordinates() const;
	int32 Pack(const FVector& P) const;
	FVector Unpack(int32 V) const;
};

/** Yaşanan olay: ad ve bir sayı. Dilden bağımsız. */
USTRUCT()
struct AETHER9_API FA9EventNote
{
	GENERATED_BODY()

	UPROPERTY() FString What;
	UPROPERTY() int32 Value = 0;
	UPROPERTY() FDateTime When = FDateTime(0);
};

/** Oyuncunun yerini değiştirdiği eşya: bırakıldığı yerde bulunur. */
USTRUCT()
struct AETHER9_API FA9ThingSave
{
	GENERATED_BODY()
	UPROPERTY() FName Room;
	UPROPERTY() uint8 Item = 0;              // odadaki sırası
	UPROPERTY() int8 Socket = -1;            // takılı olduğu yuva
	UPROPERTY() uint8 Mark = 0;              // eşyanın kendi hali (sigorta: EA9Fuse)
	UPROPERTY() FVector At = FVector::ZeroVector;
	UPROPERTY() FRotator Turn = FRotator::ZeroRotator;
};

/** Ay mağarası: kalıcı kampın hali. */
USTRUCT()
struct AETHER9_API FA9CaveRecord
{
	GENERATED_BODY()
	UPROPERTY() int32 Visits = 0;
	UPROPERTY() bool bEnd = false;           // dibine varıldı
	UPROPERTY() float Wh = 6.f;              // kamp aküsü, en çok 60
	UPROPERTY() float SunWh = 0.f;           // aynayla toplanan
};

USTRUCT()
struct AETHER9_API FA9LunarMemoryRecord
{
	GENERATED_BODY()

	UPROPERTY() int32 NextId = 1;
	UPROPERTY() TArray<FA9MoonSite> Sites;      // en çok 12; en eski düşer
	/** Bulunan kayıtlar (A9LunarMemory::Finds sırası, bit başına bir). */
	UPROPERTY() int32 Found = 0;
	UPROPERTY() int32 QuietMoments = 0;
	UPROPERTY() int32 EarthLooks = 0;
	/** İniş ayağına kazınmış satır okundu (Thomas Marlow, 1969). Son mektubu getirir. */
	UPROPERTY() bool bLegRead = false;
	/** Ay üssü: aynı kayıt, aynı sağlama. */
	UPROPERTY() FA9BaseRecord Base;
	/** Meridian yörünge istasyonu. */
	UPROPERTY() FA9StationRecord Station;
	UPROPERTY() FA9HeliosRecord Helios;
	/** Karanlık kaya A9-NEO-442: gözlem, tartma, çarpma. */
	UPROPERTY() FA9RockRecord Rock;
	/** Dark Horizon ve Ares Gate programları. */
	UPROPERTY() FA9HorizonRecord Horizon;
	/** Houston'ın aklında kalan olaylar: dilden bağımsız, en çok 24. */
	UPROPERTY() TArray<FA9TalkNote> Talk;
	/** Oyuncunun ve üs mürettebatının bedeni, dozimetreleri ve günlük sağlık planı. */
	UPROPERTY() FA9HealthRecord Health;
	/** Kalkışta yıldız kaydı: Nora'nın mektubunu getirir. */
	UPROPERTY() bool bLaunchStar = false;
	/** Yüzeyde yaşanan olaylar, en çok 40. */
	UPROPERTY() TArray<FA9EventNote> Events;
	/** Yeri değişen eşyalar, en çok 200. */
	UPROPERTY() TArray<FA9ThingSave> Things;
	UPROPERTY() FA9CaveRecord Cave;
	/** Thomas'ın kendi kendine söyledikleri: anahtar ve kaç kez (A9TomVoice). */
	UPROPERTY() TMap<FName, uint8> Tom;
};

UCLASS()
class AETHER9_API UA9LunarMemorySave : public USaveGame
{
	GENERATED_BODY()

public:
	UPROPERTY() int32 Version = 2;
	/** v18 ve öncesi: yalnız içeri alırken okunur. */
	UPROPERTY() int32 Sequence = 0;
	UPROPERTY() uint32 Check = 0;
	UPROPERTY() FA9LunarMemoryRecord Record;
};

/** Yüzeyde bulunabilen eski cihaz. Kurgusal kayıt ile gerçek tarih ayrı alanlardadır. */
struct FA9Find
{
	const TCHAR* Name;
	const TCHAR* Mesh;
	double BearingDeg;
	double DistanceM;
	float BeatSeconds;          // sinyalin aralığı
	const TCHAR* Prompt;
	const TCHAR* Story;         // Aether9 kurgusu
	const TCHAR* History;       // gerçek olay
	const TCHAR* Line;          // telsiz
};

namespace A9LunarMemory
{
	constexpr int32 MaxSites = 12, MaxSteps = 1400, MaxTrack = 2600;

	AETHER9_API const TArray<FA9Find>& Finds();
	/** Etkin kariyerin kaydı. Kariyer değişince başvuru geçersizleşir: saklama. */
	AETHER9_API FA9LunarMemoryRecord& Get();
	AETHER9_API bool Save();
	/** Test yuvasını siler (yalnız -A9TestKayit). */
	AETHER9_API void ResetTest();
	AETHER9_API FA9MoonSite& AddSite(const FString& Mission, const FVector& Location, const FRotator& Rotation);
	AETHER9_API FA9MoonSite* Find(int32 Id);
	AETHER9_API int32 FoundCount();
	AETHER9_API bool SelfTest(FString& OutText);
}
