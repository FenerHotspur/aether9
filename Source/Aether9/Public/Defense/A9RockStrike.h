// A9RockStrike.h
// Çarpıcının son yirmi dört saniyesi: aracın saniyede bir gönderdiği resimler. Oyuncu yönetemez; ışık yolu dört dakikadır, bu çoktan oldu.
// Kaya ekranda gerçek açı boyundadır: 6,3 km/s ile 151 km'den temasa. Son resimler zeminin gevşek mi sert mi olduğunu gösterir.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9RockStrike.generated.h"

class ACameraActor;
class UA9BaseBoardWidget;
class UStaticMeshComponent;
struct FA9RockRecord;

UCLASS()
class AETHER9_API AA9RockStrike : public AActor
{
	GENERATED_BODY()

public:
	AA9RockStrike();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	static AA9RockStrike* Open(UWorld* World, const FA9RockRecord& R);
	/** Bitti: masa sonucu işler ve kapatır. */
	bool IsOver() const { return bOver; }
	void Leave();

private:
	void Picture(double Left);

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rock;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Dark;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Cover;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Cross;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Note;
	TWeakObjectPtr<AActor> Before;
	TArray<TWeakObjectPtr<class USkyLightComponent>> Skies;       // haritanın gök ışığı: görüntü boyunca kapalı
	FVector Aim = FVector::ZeroVector, Start = FVector::ZeroVector;       // m, kayanın yerelinde
	double Size = 1.0;
	float Clock = -1.5f;
	int32 Shown = -1, Craft = 1;
	bool bOver = false;
};
