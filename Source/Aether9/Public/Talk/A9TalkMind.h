// A9TalkMind.h
// Mürettebatla konuşmanın beyni: bir cümle ve oyunun gerçek durumundan bir yanıt. İnternet, ses ya da dünya gerektirmez; bilmediğini söyler.
// İngilizce, Danca, Türkçe. Olgular dilden bağımsızdır; cümle en son, sorulan dilde kurulur.
#pragma once

#include "CoreMinimal.h"
#include "A9TalkMind.generated.h"

enum class EA9Tongue : uint8 { English, Danish, Turkish };
enum class EA9Speaker : uint8 { Houston, Engineer, Dynamics, Science, Doctor, Radio, Count };
enum class EA9Topic : uint8
{
	None, Greeting, Thanks, Who, Status, Fuel, Oxygen, Power, LoseA, LoseB, Heat, Flight, Objective, Time, Link, Base, Ship, ReachMars, Meteorite, Memory, Simple, Again, Wait, Health, Act, Count
};

/** Kalıcı olay: metin değil, tür ve sayı. Hangi dilde konuşulduğundan bağımsızdır. */
USTRUCT()
struct AETHER9_API FA9TalkNote
{
	GENERATED_BODY()
	UPROPERTY() double Hours = 0.0;      // oyunun kalıcı saati
	UPROPERTY() uint8 Kind = 0;          // A9Talk::ENote
	UPROPERTY() float Value = 0.f;
};

/** Oyunun o anki hâli. bCraft false ise uçuş değerleri bilinmiyor demektir. */
struct AETHER9_API FA9TalkFacts
{
	bool bCraft = false, bBusA = false, bBusB = false, bPump = false, bLanded = false, bAltitude = false, bBase = false, bOverload = false;
	float FuelKg = 0.f, FuelPart = 0.f, FuelSeconds = 0.f, RcsPart = 0.f, Battery = 0.f, Watts = 0.f, TankO2 = 0.f, O2Hours = 0.f, CabinO2 = 1.f, CabinCO2 = 0.f, PumpWatts = 0.f, BusBWatts = 0.f, HullC = 20.f;
	float AltitudeM = 0.f, SinkMs = 0.f, SpeedMs = 0.f;
	FString Objective;                   // oyunun kendi görev yazısı (İngilizce)
	double Date = 0.0;                   // J2000 gün
	double Hours = 0.0;
	float LinkDelaySec = 1.3f; bool bLink = true;
	int32 Buildings = 0; float BaseKw = 0.f, BaseUse = 0.f, BaseO2 = 0.f, BaseFood = 0.f; int32 Faults = 0;
	int32 ShipPieces = 0, ShipLoads = 0, ShipTests = 0;
	TArray<FA9TalkNote> Notes;
};

struct AETHER9_API FA9TalkReply
{
	EA9Speaker Who = EA9Speaker::Houston;
	EA9Tongue Tongue = EA9Tongue::English;
	EA9Topic Topic = EA9Topic::None;
	FString Text;
	bool bKnown = false;                 // yanıt oyunun verisine ya da kuralına dayanıyor
};

namespace A9Talk
{
	enum class ENote : uint8 { None, BusALost, BusBLost, PumpStopped, LowFuel, Landing, PieceJoined };
	AETHER9_API const TCHAR* Name(EA9Speaker S, EA9Tongue T);
	/** Isınan radar (1 gürültülü, 2 kesildi) ve zorlanan bilgisayar (3) için öğüt. */
	AETHER9_API FString CraftAdvice(int32 Sign, EA9Tongue T, int32 Help);
	/** Zorlanan pompa ve aşırı yük için öğüt. Help: 0 yalnız bilgi, 1 ipucu, 2 adım adım. */
	AETHER9_API FString PumpAdvice(const FA9TalkFacts& F, EA9Tongue T, int32 Help);
	/** Sözcüklere bakarak dili bulur; emin değilse Fallback. */
	AETHER9_API EA9Tongue Guess(const FString& Said, EA9Tongue Fallback);
	AETHER9_API EA9Topic TopicOf(const FString& Said, EA9Tongue T);
	/** Seslenilen kişi; adı geçmiyorsa Count. */
	AETHER9_API EA9Speaker Addressed(const FString& Said);
	AETHER9_API EA9Speaker Expert(EA9Topic T);
	AETHER9_API bool SelfTest(FString& Out);
}

/** Bir konuşma: son konu ve dil hatırlanır (devam soruları, "daha basit anlat"). */
class AETHER9_API FA9TalkMind
{
public:
	/** Heard: ses tanımanın bulduğu dil; bilinmiyorsa boş bırakılır. */
	FA9TalkReply Answer(const FString& Said, const FA9TalkFacts& F, TOptional<EA9Tongue> Heard = TOptional<EA9Tongue>());
	/** Aynı yanıtı başka dilde kurar. */
	FA9TalkReply Repeat(const FA9TalkReply& R, const FA9TalkFacts& F, EA9Tongue T);
	EA9Tongue Tongue = EA9Tongue::English;

private:
	FString Tell(EA9Topic T, EA9Tongue L, const FA9TalkFacts& F, bool bSimple, bool& bKnown) const;
	EA9Topic Last = EA9Topic::None;
	EA9Speaker LastWho = EA9Speaker::Houston;
	FString LastText;
};
