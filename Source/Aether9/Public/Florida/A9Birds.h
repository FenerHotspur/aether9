// A9Birds.h : rıhtımın kuşları (YASAYAN_DUNYA.md, 5). Pelikan ve martı konar, bakınır, yakınından geçen araca, kornaya, sirene havalanır, suyun üstünde dolanır, ortalık durulunca geri konar.
// Uçuş: Reynolds 1987 (ayrılma, hizalanma, toplanma) ve kanat yükü; kanadı malzeme çırpar (Tools/a9_kus_kur.py), iskelet yoktur.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Birds.generated.h"

class USoundBase;
class UStaticMesh;
class UStaticMeshComponent;

USTRUCT()
struct FA9Bird
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Sit;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Fly;
	FVector P = FVector::ZeroVector, V = FVector::ZeroVector;
	int32 Kind = 0, Perch = -1;
	/** 0 konuk, 1 havada, 2 konmaya geliyor. */
	int32 State = 0;
	float Yaw = 0.f, YawTo = 0.f, Next = 2.f, Beat = 0.f, Flap = 0.f, Air = 0.f, Bank = 0.f, Nerve = 1.f;
};

UCLASS()
class AETHER9_API AA9Birds : public AActor
{
	GENERATED_BODY()
public:
	AA9Birds();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Konacak yerler (cm, dünya) ve hangi tür: X Y Z, W 0 pelikan, 1 martı, 2 ikisi de. */
	UPROPERTY(EditAnywhere, Category = "A9") TArray<FVector4> Perches;
	/** Üstünde dolandıkları su: orta ve yarıçap. */
	UPROPERTY(EditAnywhere, Category = "A9") FVector Water = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, Category = "A9") float Reach = 9000.f;
	UPROPERTY(EditAnywhere, Category = "A9") int32 Pelicans = 4;
	UPROPERTY(EditAnywhere, Category = "A9") int32 Gulls = 7;
	/** Gürültü: Reach cm içindeki konuk kuşlar kalkar; uzaktaki geç duyar (ses hızı). */
	static void Scare(const UObject* Context, const FVector& At, float ReachCm);
	FString State() const;
private:
	void Up(FA9Bird& B, const FVector& From);
	int32 Free(int32 Kind, const FVector& Near) const;
	UPROPERTY() TArray<FA9Bird> Flock;
	UPROPERTY() TArray<TObjectPtr<UStaticMesh>> Shape;
	UPROPERTY() TArray<TObjectPtr<USoundBase>> Rise;
	struct FCall { FVector At; float Reach, Age; }; TArray<FCall> Calls;
	double LastRise = -1.0; int32 Flushed = 0;
};
