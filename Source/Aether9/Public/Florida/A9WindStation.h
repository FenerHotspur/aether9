// A9WindStation.h : pilot balonla rüzgâr ölçümü (Ağır Kurtarma 4b). Dönemin yöntemi: bilinen hızla yükselen balon açıölçerle izlenir, iki okumadan o katmanın rüzgârı hesaplanır.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9WindStation.generated.h"

class ACameraActor;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9WindStation : public AActor
{
	GENERATED_BODY()
public:
	AA9WindStation();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Helyum vanası: aç, kapa. Balonun kaldırması pirinç ağırlığı masadan kaldırınca doğru dolmuştur. */
	void Valve();
	/** İp çözülür: balon gider, saat başlar. */
	bool Release();
	/** Göz mercekte ya da değil. */
	void Look(bool bOn);
	bool Looking() const { return bEye; }
	int32 Stage() const { return State; }      // 0 boş, 1 doluyor, 2 hazır, 3 havada, 4 bitti
	double LiftGrams() const { return Lift; }
	/** Dört okumadan kaçı merceğin içindeydi; ölçülen ve gerçek rüzgârın ortalama farkı, m/sn. */
	int32 Marks() const { return Good; }
	int32 Rungs() const { return Rung; }
	double Error() const { return Wrong; }
	FVector Spot(int32 Which) const;      // 0 tüp, 1 balon, 2 açıölçer; dünya, cm
	FVector Stand() const;
	/** Sınama oyuncusu: açıölçeri balona çevirir. */
	void Track(bool bOn) { bTrack = bOn; }
	FString Report() const;

private:
	FVector Wind(double Height) const;
	void Mark();
	void Say(const TCHAR* Name, const FVector& At, float Level, float Pitch = 1.f) const;
	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY() TMap<FName, TObjectPtr<UStaticMeshComponent>> Part;
	UPROPERTY() TObjectPtr<ACameraActor> Glass;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Cross;
	UPROPERTY() TObjectPtr<class UAudioComponent> Gas;
	int32 State = 0, Good = 0, Rung = 0; bool bOpen = false, bEye = false, bTrack = false;
	double Lift = 0.0, Wheel = 0.0, Clock = 0.0, Az = 0.0, El = 12.0, AzV = 0.0, ElV = 0.0, Wrong = 0.0, Bob = 0.0; FVector Up = FVector::ZeroVector, WasMark = FVector::ZeroVector;
	TArray<FVector> Real, Seen;
};
