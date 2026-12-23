// A9GeoField.h
// Jeoloji sahası: taramanın işaretlediği yerleri araziye koyar, oyuncunun ölçümünü ve karot sondajını yürütür.
// Kurallar A9Geology'de, kayıt FA9BaseRecord::Industry içindedir. Sesi, yazıyı ve girdiyi AA9BaseSite verir.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9GeoField.generated.h"

class AA9BaseSite;
class UAudioComponent;
class UInstancedStaticMeshComponent;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9GeoField : public AActor
{
	GENERATED_BODY()

public:
	AA9GeoField();
	void Begin(AA9BaseSite* InSite);
	/** Üs her karede çağırır; dolu dönüş = oyuncuya söylenecek söz. */
	FString Work(float Dt, const FVector& Player);
	FString Prompt(const FVector& P) const;
	bool Use(const FVector& P);
	/** Seçili hedef varsa yazısı ve yeri. */
	bool Goal(FString& OutText, FVector& OutWhere) const;
	FString Debug() const;

private:
	int32 Near(const FVector& P) const;
	void PlaceSites();
	void BuildSite(int32 I);
	/** Sanayinin görünen ürünü: habitat önündeki yol taşları ve depodaki metal külçeleri. */
	void ShowWorks();
	UInstancedStaticMeshComponent* Stack(const TCHAR* Material);
	UStaticMeshComponent* Part(const TCHAR* Path, const FTransform& T, bool bSolid);

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Parts;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rig;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Motor;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Slabs;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Bars;
	int32 PathNow = 0, BarsNow = 0;
	TWeakObjectPtr<AA9BaseSite> Site;
	int32 Built = 0;
	int32 Job = 0, JobSite = -1;      // süren adım (A9Geo::EStep)
	float JobT = 0.f;
};
