// A9HeliosDesk.h
// HELIOS-9: gemideki gözlem odasının sonda masası. Oyuncu emirleri sessizlikten önce yazar, sonda Güneş'in yanında yalnız kalır, sonuç o emirlerden hesaplanır.
// Saat üssün saatidir. Zar yoktur. Kurallar: A9Helios. Belge: Documentation/HELIOS_9.md
#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "A9HeliosDesk.generated.h"

class UA9BaseBoardWidget;

USTRUCT()
struct AETHER9_API FA9HeliosRecord
{
	GENERATED_BODY()
	/** 0 emir bekliyor, 1 sessizlik, 2 rapor okunmadı, 3 sonda kayıp (kardeşi yolda). */
	UPROPERTY() uint8 Stage = 0;
	UPROPERTY() double Until = 0.0;               // üs saati
	UPROPERTY() uint8 Near = 0, Wheels = 0, One = 0, Two = 0, Panel = 0, Memory = 0;
	UPROPERTY() int32 Passes = 0;
	UPROPERTY() int32 Lost = 0;
	UPROPERTY() float Gigabits = 0.f;
	/** Bit 0 manyetik alan, 1 parçacık, 2 resim: hangi bulgular eve ulaştı. */
	UPROPERTY() uint8 Found = 0;
	UPROPERTY() TArray<FString> Report;
	/** Kuyruklu yıldız Nivis: eve ulaşan ölçümler (bit 0 resim, 1 gaz, 2 matkap, 3 radar, 4 gönderildi). */
	UPROPERTY() uint8 Comet = 0;
};

namespace A9Helios
{
	struct AETHER9_API FOutcome { bool bLost = false; double Gigabits = 0.0, Fuel = 0.0, Hot = 0.0, Dark = 0.0; TArray<FString> Lines; };
	/** Verilen emirlerle 40 saatlik geçişi hesaplar. */
	AETHER9_API FOutcome Fly(const FA9HeliosRecord& R);
	AETHER9_API bool DeskTest(FString& Out);
}

UCLASS()
class AETHER9_API UA9HeliosDesk : public UActorComponent
{
	GENERATED_BODY()

public:
	void Open();
	bool IsOpen() const { return bOpen; }
	/** Oyuncu iniş aracının kamerasında. */
	bool IsAway() const { return Comet.IsValid() || Strike.IsValid(); }
	/** Çarpma görüntüsü bitince sonucu işler, masayı yeniden açar. Her karede çağrılır. */
	void Watch(bool bNow = false);
	/** Masa açıkken tuşlar burada; her karede çağrılır. */
	void Work();
	void Close();
	static FA9HeliosRecord& Rec();
	/** Süre dolduysa raporu hazırlar. */
	static void Advance(double Hours);
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	FString Debug(const TArray<FString>& Args);

private:
	void Fill();
	void Press();
	/** A9-NEO-442 dosyası: aynı masada ikinci sayfa (A9RockDesk.cpp). */
	void FillRock();
	void PressRock();
	void Outcome(uint8 Was);
	void Click();
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Board;
	TWeakObjectPtr<class AA9CometRun> Comet;
	TWeakObjectPtr<class AA9RockStrike> Strike;
	int32 Pick = 1;
	bool bOpen = false, bRock = false;
};
