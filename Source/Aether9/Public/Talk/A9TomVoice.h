// A9TomVoice.h
// Oyuncunun kendi sesi: Thomas Marlow, 1957-1969. Kendi kendine konuşur; insanların yanında ve gerçekten önemli anlarda susar.
// Metin: Content/Data/Talk/tom.txt. Ses: Content/Data/Voice/tom.bin (yalnız İngilizce; altyazı seçilen dildedir). Kurallar: Documentation/THOMAS_MARLOW.md
// Her söz bir kariyerde bir kez söylenir. Telsiz, film, sinematik ya da gemi sohbeti sürerken söze girmez; yeri 20 saniyede açılmazsa söz hiç söylenmez.
// CVar: a9.Tom 0|1     Konsol: a9.TomSoyle <anahtar>|durum
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "Talk/A9Voice.h"
#include "A9TomVoice.generated.h"

class UAudioComponent;

namespace A9Tom
{
	struct FLine { bool bRadio = false; TCHAR Who = TEXT('T'); FString Voice, Text[3]; };      // Voice: duraksama işaretleri silinmiş İngilizce; Text: altyazılar
	struct FBlock { bool bTense = false; TArray<FLine> Lines; };
	AETHER9_API const TMap<FName, TArray<FBlock>>& Script();
	AETHER9_API bool SelfTest(FString& Out);
}

UCLASS()
class AETHER9_API UA9TomVoice : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Bir an yaşandı. Sırası gelmemişse, söylenmişse ya da yeri değilse hiçbir şey olmaz. */
	static void Say(const UObject* World, FName Key);
	/** Kurulu sahne: söz hemen başlar, sıra ve ara beklemez. Metinde yoksa false. */
	static bool Play(const UObject* World, FName Key);
	/** Sahne sürerken Thomas'ın kendi anları bekler, s. */
	static void Hush(const UObject* World, float Seconds);
	static bool Talking(const UObject* World);
	bool IsSpeaking() const { return Left > 0.f || Job.IsValid(); }
	FString Debug() const;

private:
	struct FJob { TAtomic<bool> bDone{ false }; FA9Speech Speech; };
	bool Quiet(bool bTense) const;
	void Begin();
	void Next();

	TMap<FName, double> Asked;            // bekleyen anlar ve istendikleri saat
	const A9Tom::FBlock* Now = nullptr;
	int32 Row = 0;
	float Left = 0.f, Rest = 12.f;        // sözün kalanı; bir sonrakine kadar sessizlik, s
	double Clock = 0.0;
	TSharedPtr<FJob, ESPMode::ThreadSafe> Job;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Voice;
};
