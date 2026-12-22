// RegolithDustComponent.h
// İniş motoru egzozunun Ay yüzeyinden kaldırdığı regolit tozu. Vakumda hava direnci yok:
// taneler balistik yayla, düşük açıyla dışa fırlar ve yalnızca Ay yerçekimiyle (1.62 m/s²) yere düşer;
// asılı kalan bulut oluşmaz. Görsel: dünya uzayında ince, hız yönünde uzanan çift yüzlü şeritler
// (InstancedStaticMesh, tek çizim çağrısı). Niagara kullanmaz; RX 560X sınıfı donanım için CPU'da birkaç
// yüz tanecik.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "RegolithDustComponent.generated.h"

class UInstancedStaticMeshComponent;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;
class UMaterialParameterCollection;
class UMaterialInterface;
class UStaticMesh;

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API URegolithDustComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	URegolithDustComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Anlık yoğunluk 0..1 (ses ve görüş efektleri için). */
	UFUNCTION(BlueprintPure, Category = "Dust")
	float GetIntensity() const { return Intensity; }

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust")
	TObjectPtr<UStaticMesh> StreakMesh;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust")
	TObjectPtr<UMaterialInterface> StreakMaterial;

	/**
	 * Zemine yapışık, dışa akan toz örtüsü (tek düzlem, tek çizim çağrısı). Apollo görüntülerindeki
	 * "yüzey kayıyor gibi" etkisini ve yakında görüşün kapanmasını verir. Parametreler: Intensity, Center (cm).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust")
	TObjectPtr<UMaterialInterface> SheetMaterial;

	/**
	 * Arazi materyali (M_A9_Regolit) tozu bu koleksiyondan okur: DustIntensity (0..1), DustCenter (cm).
	 * Toz yüzeye "boyanır": kraterleri ve tümsekleri birebir izler, ek çizim çağrısı yok.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust")
	TObjectPtr<UMaterialParameterCollection> DustCollection;

	/** m: örtü yarıçapı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust", meta = (ClampMin = "10.0"))
	float SheetRadiusM = 260.f;

	/** m: bu irtifanın altında toz kalkmaya başlar. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust", meta = (ClampMin = "1.0"))
	float StartAltitudeM = 38.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust", meta = (ClampMin = "16", ClampMax = "4000"))
	int32 MaxParticles = 2000;

	/** Tam itki ve sıfır irtifada saniyede doğan tanecik. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust", meta = (ClampMin = "0.0"))
	float SpawnRate = 1300.f;

	/** m/s: radyal fırlama hızı aralığı (tam yoğunlukta). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust")
	FVector2D RadialSpeed = FVector2D(18.0, 70.0);

	/** m/s: dik bileşen (vakumda düşük açı). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust")
	FVector2D UpSpeed = FVector2D(0.4, 3.5);

	/** sn: şerit boyu = hız × bu süre (göz kalıcılığı). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust", meta = (ClampMin = "0.0"))
	float StreakTime = 0.07f;

	/** m/s²: Ay yerçekimi. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dust")
	float Gravity = 1.62f;

protected:
	virtual void BeginPlay() override;

private:
	struct FGrain
	{
		FVector Pos;      // cm
		FVector Vel;      // cm/s
		float GroundZ;    // cm
		float Age;
		float Width;      // cm
		bool bAlive;
	};

	UPROPERTY(Transient)
	TObjectPtr<UInstancedStaticMeshComponent> Instances;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> Sheet;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> SheetMID;

	/** Immersion görünümü: ikinci (yüksek) ışınsal katman. */
	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> SheetHigh;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> SheetHighMID;

	bool bFine = false;

	TArray<FGrain> Grains;
	TArray<FTransform> Scratch;
	/** Bacak teması: ayakların altından alçak, yavaş, kısa bir regolit saçılması (vakumda balistik düşer). */
	UFUNCTION()
	void HandleTouchdown(float VerticalSpeed, float HorizontalSpeed);
	void Emit(const FVector& Origin, float GroundZ, const FVector& Dir, float RadialMs, float UpMs, float Width);

	float ContactScale = 0.f;
	bool bContactPending = false;
	float SpawnAccumulator = 0.f;
	float Intensity = 0.f;
	int32 NextSlot = 0;
	FRandomStream Rng;
};
