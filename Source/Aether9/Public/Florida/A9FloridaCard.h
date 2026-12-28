// A9FloridaCard.h : görev yazısının Florida'daki yeri. Stil, sıra ve imza oyunun kendisinindir (A9Moment, A9MomentWidget); uzayın sunum sistemi Florida'da kurulmadığı için onu yalnız çağırır.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9FloridaSystem.h"
#include "Presentation/A9Moment.h"
#include "A9FloridaCard.generated.h"

class UA9MomentWidget;

UCLASS()
class AETHER9_API UA9FloridaCard : public UA9FloridaSystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual void Deinitialize() override;
	virtual TStatId GetStatId() const override;
	static void Tell(const UObject* Context, EA9Moment Kind, const FString& Key, const FString& Title, const FString& Meta, const FString& Under, const TArray<FString>& Rows = TArray<FString>());
private:
	UPROPERTY(Transient) TObjectPtr<UA9MomentWidget> Page;
	A9Moments::FQueue Queue;
	double Now = 0.0;
};
