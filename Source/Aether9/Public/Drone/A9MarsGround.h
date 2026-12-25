// A9MarsGround.h
// Mars'ın kurgusal bir düzlüğü: arazi, kayalar, gökyüzü, toz hortumu, kendi güneşi. Haritanın 60 km üstünde kurulur; oradakiler gizlenir, kapanınca geri gelir.
// Görünüş: sahibin Mars paketleri. Kaynaklar ve sınırlar: Documentation/REALISM_REGISTER.md
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9MarsGround.generated.h"

class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9MarsGround : public AActor
{
	GENERATED_BODY()

public:
	AA9MarsGround();
	bool Begin();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	/** Kepçenin yeri, dünya ekseni (cm). */
	const FVector& DigSpot() const { return DigAt; }
	/** Pistte duran iniş aracı: iniş benzetiminde gizlenir, oyuncu onu kendi uçurur. */
	void ShowLander(bool bShow);
	/** Güneş: yükseklik ve yön, derece. InDust: havadaki toz, 0-1. */
	void SetSun(double Height, double Heading, double InDust);
	/** Yerel saat (6.2 doğuş, 18.5 batış), güneşin yüksekliği ve yönü (derece), kırağı payı (0-1). */
	static double LocalHour(int32 Flight);
	static double HeightAt(double Hour);
	static double HeadingAt(double Hour);
	static float FrostAt(double Hour);
	void SetFrost(float Share) { Frost = Share; }
	/** Toz cephesi: uzaklık km (0 ve altı: yok), yön derece. */
	void SetFront(double Km, double Heading);
	const FVector& ToSun() const { return Sun; }
	double Dust() const { return Haze; }
	/** Yerel noktanın (cm) zemini, dünya eksenine göre. */
	FVector OnGround(double X, double Y) const;
	/** Aynı gökyüzü ve pus başka malzemelere (drone gövdesi). */
	void Light(UMaterialInstanceDynamic* D) const;

private:
	void BuildWorks();
	void TickWorks(float Dt);
	FQuat Lay(const FVector& At, double Yaw, double R) const;
	UStaticMeshComponent* Put(const TCHAR* Name, bool bSolid);
	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Land;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Dome;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Devils;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Town;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Parked;
	UPROPERTY(Transient) TArray<TObjectPtr<UInstancedStaticMeshComponent>> Rocks;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Mats;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> TrackMat;      // gezicinin zikzak izi: güneşi ayrı adla okur
	UPROPERTY(Transient) TObjectPtr<class UDirectionalLightComponent> Lamp;
	// ---- cevher tesisi ve robotlar (A9MarsWorks.cpp)
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Works;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> PlantC;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> DigC;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Arm[3];
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> MastC;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> BermC;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HaulC;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HeapC;
	UPROPERTY(Transient) TObjectPtr<class UA9Grains> Grain;
	FVector DigAt = FVector::ZeroVector, HopAt = FVector::ZeroVector, HeapAt = FVector::ZeroVector;
	double DigYaw = 0.0, WorksYaw = 0.0, HaulWay = 0.0;
	float DigT = 0.f, GrainIn = 0.f;
	TArray<TWeakObjectPtr<AActor>> Hidden;
	TArray<TWeakObjectPtr<class ULightComponent>> Dark;
	FVector Sun = FVector(0.5, 0.3, 0.8);
	double Haze = 0.12, Clock = 0.0;
	float Frost = 0.f;
};
