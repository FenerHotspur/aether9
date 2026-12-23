// A9SaveSubsystem.h
// Kariyer yöneticisi: oynama süresi, künye, otomatik kayıt işareti, küçük resim, yeni/yükle/kopyala/sil. Dosya işi A9SaveStore'dadır.
#pragma once

#include "CoreMinimal.h"
#include "Save/A9SaveStore.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "A9SaveSubsystem.generated.h"

class STextBlock;
class SWidget;
class UA9CampaignMeta;

UCLASS()
class AETHER9_API UA9SaveSubsystem : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	virtual void Tick(float Dt) override;
	virtual bool IsTickable() const override { return bReady; }
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9SaveSubsystem, STATGROUP_Tickables); }

	static UA9SaveSubsystem* Get(const UObject* Context);
	UA9CampaignMeta* Meta() const;
	/** Hazır adlar: kumandayla yazmadan seçilir. */
	static const TArray<FString>& Names();

	/** Elle kayıt: her şey hemen yazılır ve doğrulanır. */
	bool SaveNow();
	/** Dünyayı baştan kurar; kariyer eski dünya tamamen kapandıktan sonra değişir (son yazmalar yanlış kariyere gidemez). */
	bool Load(int32 Campaign);
	bool NewCampaign(int32 Campaign);
	void Rename(const FString& Name);
	/** Menü açılırken: oyun karesinden küçük resim (arayüzsüz). */
	void TakePicture();
	/** Sağ altta kısa yazı. */
	void Notice(const FString& Text, bool bError);

private:
	void OnWritten(const FA9SaveResult& R);
	void Describe();
	int32 Signature() const;
	void Reopen(int32 Campaign);
	bool InFlight() const;

	bool bReady = false;
	bool bPicture = false;
	int32 LastSignature = 0;
	int32 Pending = 0;
	float Clock = 0.f;
	float NoticeLeft = 0.f;
	float Quiet = 0.f;
	FDelegateHandle Written, Shot, Cleanup;
	TSharedPtr<STextBlock> Line;
	TSharedPtr<SWidget> Box;
};
