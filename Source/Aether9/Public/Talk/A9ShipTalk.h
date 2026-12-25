// A9ShipTalk.h
// Gemideki hayat: ekibin kendi arasındaki konuşmaları, hafızası ve ilişkileri. Metinler Content/Data/Talk/ship_*.txt (üç dil), kurallar burada.
// İnternet ve yapay zekâ servisi yok: konuşma o günkü yer, görev, geçmiş ve ilişkiye göre seçilir. Konsol: a9.Sohbet durum | liste | sec <ad> | cevap <1|2> | hiz <x> | yer <ad>
#pragma once

#include "CoreMinimal.h"
#include "Crew/A9CrewFile.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9ShipTalk.generated.h"

class UAudioComponent;

namespace A9ShipTalk
{
	/** Gemideki kişi. Id: aday sırası, ya da 100+ (sertifikalı ekip yokken üç kişilik asıl kadro). Posts: C L E D S O harfleri. */
	struct FPerson { int32 Id = -1; FString Name, Posts; bool bFemale = false; int32 Manner = 0; };
	struct FLine { TCHAR Role = 0; FString Text[3]; uint8 Branch = 0; };
	struct FScene
	{
		FString Id, Place, Topic, After;   // After: hangi konuşmadan sonra gelir
		uint8 AfterChoice = 0;
		int32 Bond = 0, Mood = 0;          // Mood: 0 her zaman, 1 yakın olanlar, -1 arası bozuk olanlar
		uint8 Kind = 0;                    // güven kazandıran yanıt
		bool bThird = false;
		TArray<FLine> Lines;
		FString Option[2][3];
		TArray<FString> Slots;             // <liste> adları, geçiş sırasıyla; ilki konuşmanın konusudur
		bool HasChoice() const { return !Option[0][0].IsEmpty(); }
		FString Roles() const;
	};
	struct FPick { const FScene* Scene = nullptr; TArray<int32> Cast; FString Key; TArray<int32> Words; };       // Cast: Roles() sırasında kişi numarası

	AETHER9_API const TArray<FScene>& Library(FString* Problem = nullptr);
	/** Söz listeleri: =ad|English|Dansk|Türkçe satırları. Konuşmadaki <ad> buradan dolar; aynı söz yeniden seçilmez. */
	struct FWord { FString Text[3]; };
	AETHER9_API const TMap<FString, TArray<FWord>>& Words();
	AETHER9_API TArray<FPerson> Aboard();
	AETHER9_API FPick Choose(const FA9ShipLife& Life, const TArray<FPerson>& Crew, const FString& Place, float Day, int32 Seed);
	/** Konuşma bitti: hafıza ve ilişki. Choice: 0 oyuncu susmuş. */
	AETHER9_API void Remember(FA9ShipLife& Life, const FPick& P, float Day, uint8 Choice);
	/** Oyuncuyla arası: şaka ısıtır, inat soğutur. */
	AETHER9_API void Warm(FA9ShipLife& Life, int32 Person, float By);
	AETHER9_API float Bond(const FA9ShipLife& Life, int32 A, int32 B);     // -1 oyuncu
	/** Listeler dolu, adlar ({E}, {P}) daha boş: kayıtlı sesin anahtarı. */
	AETHER9_API FString Raw(const FString& Text, const FPick& P, int32 Language);
	AETHER9_API FString Fill(const FString& Text, const FPick& P, const TArray<FPerson>& Crew, int32 Language);
	AETHER9_API FA9ShipLife& Life();
	/** Uyuyanlar konuşmaya katılmaz (A9ItvLife). */
	AETHER9_API TSet<int32>& Asleep();
	AETHER9_API bool SelfTest(FString& Out);
}

UCLASS()
class AETHER9_API UA9ShipTalkSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual void Deinitialize() override;

	/** Gemi içi her karede bildirir: oyuncunun bulunduğu yer (deck, galley, gym, night). Boş: gemide değil. */
	void At(const FString& Place);
	/** Yanıt bekleniyorsa iki seçenek, bekleme yoksa false. */
	bool Options(FString& OutA, FString& OutB) const;
	void Answer(int32 InChoice);
	/** Olay konuşması: süren sohbeti keser (yer "alarm", ship_3.txt). Kadro eksikse sessiz kalır. */
	void Call(const FString& Id);
	/** Tek kişinin sözü (yer "toss"): A rolünü bu kişi söyler. Oyuncudan yanıt beklenirken araya girmez. */
	bool CallAs(const FString& Id, int32 Person);
	void SetAlarm(bool bOn) { bAlarm = bOn; }
	bool IsTalking() const { return Now.Scene != nullptr; }
	/** Şu an konuşan (A9ShipTalk::FPerson::Id) ya da -1; ağız: açıklık ve yayılma, 0-1 (sesin kendisinden). */
	int32 Speaker() const { return SpeakLeft > 0.f ? SpeakerId : -1; }
	FVector2D Mouth() const;
	int32 Listener() const;
	FString Debug(const TArray<FString>& Args);

private:
	struct FJob;
	/** Görünen dilde bilgisayar sesi yoksa ekip İngilizce konuşur, altyazı seçilen dilde kalır. */
	int32 Spoken() const;
	void Begin(const A9ShipTalk::FPick& P);
	void Finish();
	void Next();
	void Prepare();
	void Hush();

	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Voice;
	TSharedPtr<FJob> Job;
	A9ShipTalk::FPick Now;
	TArray<A9ShipTalk::FPerson> Crew;
	TArray<const A9ShipTalk::FLine*> Queue;
	FString Where, Scene;
	int32 Told = 0;
	uint8 Choice = 0;
	bool bWaiting = false, bAsked = false, bAlarm = false;
	int32 SpeakerId = -1;
	float SpeakLeft = 0.f, SpeakAt = 0.f;
	TArray<FVector2f> Shape;      // saniyede 30: ses gücü ve tiz payı
	float Gap = 12.f, LineLeft = 0.f, WaitLeft = 0.f, Away = 0.f, Speed = 1.f;
};
