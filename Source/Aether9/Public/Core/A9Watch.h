// A9Watch.h — sessiz hata bırakmayan nöbetçi. Uyarı ve hataları toplar, tekrarları sayar, takılmaları ve bozuk konumu izler.
// Sonuç: Saved/A9_Nobet.txt (yalnız bu bilgisayarda; hiçbir yere gönderilmez). Çıkış kapısı (Tools/a9_kapi.py) bu dosyayı okur.

#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "A9Watch.generated.h"

UCLASS()
class AETHER9_API UA9Watch : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Aynı hatanın sayı ve adres farkını siler; toplama anahtarı. */
	static FString Fold(const FString& Line);
	/** Bilerek yazılan oyun olayları (arıza, devrilme) hata sayılmaz. */
	static bool Matters(FName Category, ELogVerbosity::Type Verbosity, const FString& Line);
	/** Bir sistem kendi bulduğu hatayı bildirir. bTell: oyuncuya da söylenir. */
	static void Fault(const UObject* Context, const FString& What, bool bTell);
	int32 Kinds() const;
	FString Summary() const;
	static bool SelfTest(FString& Out);

private:
	void Look();
	void Write(bool bWait);

	TSharedPtr<class FA9WatchDevice, ESPMode::ThreadSafe> Device;
	FTSTicker::FDelegateHandle Tick;
	FVector Good = FVector::ZeroVector;
	FRotator GoodTurn = FRotator::ZeroRotator;
	TWeakObjectPtr<APawn> GoodPawn;
	TSet<FString> Told;
	int32 Frames = 0, Long = 0, Freeze = 0, Repaired = 0, Wrote = -1;
	double Worst = 0.0, Started = 0.0, Next = 0.0;
};
