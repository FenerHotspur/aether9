// A9EarthReturnComponents.h
// Dünya'ya dönüşün görsel alt sistemleri. Her biri yalnızca AA9EarthReturnController'ın verdiği benzetim değerlerini gösterir;
// kendi başına sonuç üretmez. Blueprint çocukları: /Game/Aether9/EarthReturn/Blueprints/BP_*.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "A9EarthReturnComponents.generated.h"

class AA9EarthReturnController;
class UAudioComponent;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UNiagaraComponent;
class USceneComponent;
class UStaticMeshComponent;

UCLASS(Abstract)
class AETHER9_API UA9EarthReturnPart : public UActorComponent
{
	GENERATED_BODY()

public:
	virtual void Build(AA9EarthReturnController* InOwner) { Owner = InOwner; }
	virtual void Step(float Dt) {}

protected:
	UPROPERTY(Transient) TObjectPtr<AA9EarthReturnController> Owner;
};

/** Isı kalkanı: HeatProgress / Emissive / Ablation parametreleri, plazma kabuğu ve plazma parçacıkları. */
UCLASS(Blueprintable)
class AETHER9_API UA9HeatShieldController : public UA9EarthReturnPart
{
	GENERATED_BODY()

public:
	virtual void Build(AA9EarthReturnController* InOwner) override;
	virtual void Step(float Dt) override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat Shield") float EmissiveIntensity = 9.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat Shield") FLinearColor ThermalColor = FLinearColor(1.f, 0.26f, 0.05f);
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat Shield") float SurfaceRoughness = 0.85f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat Shield") float HeatDistortionIntensity = 0.4f;
	/** W/cm2: bu akıda parlama tam. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat Shield") float FullGlowHeatRate = 170.f;
	/** J/cm2: bu ısı yükünde yüzey tam aşınmış. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Heat Shield") float FullAblationLoad = 17000.f;

	UPROPERTY(BlueprintReadOnly, Category = "Heat Shield") float HeatProgress = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Heat Shield") float AblationAmount = 0.f;

private:
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Shield;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Plasma;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> ShieldMID;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> BodyMID;
	UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> PlasmaFx;
	bool bFxOn = false;
};

/** Paraşütler: 2 frenleme + 3 ana. Kubbe biçimi benzetimdeki açılma oranından hesaplanır (malzemede), birden belirmez. */
UCLASS(Blueprintable)
class AETHER9_API UA9ParachuteController : public UA9EarthReturnPart
{
	GENERATED_BODY()

public:
	virtual void Build(AA9EarthReturnController* InOwner) override;
	virtual void Step(float Dt) override;
	/** Suya inişte ana paraşütleri bırakır. */
	void ReleaseMains();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Parachute") float WindDeg = 3.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Parachute") float FlutterAmount = 1.f;

private:
	struct FCanopy { TObjectPtr<UStaticMeshComponent> Mesh; TObjectPtr<UMaterialInstanceDynamic> Cloth; TObjectPtr<UMaterialInstanceDynamic> Rope; float Phase = 0.f; };
	FCanopy MakeCanopy(const TCHAR* Material, const TCHAR* RopeMaterial, float RadiusScale, float LengthScale, float Phase);
	void Shape(FCanopy& C, float Stream, float Fill, float Flutter);

	TArray<FCanopy> Drogues;
	TArray<FCanopy> Mains;
	UPROPERTY(Transient) TArray<TObjectPtr<UObject>> KeepAlive;
	float ReleaseTime = -1.f;
	float DrogueGone = -1.f;
};

/** Suya temas: sıçrama parçacığı, su halkası, kapsülün dalgalarda oturması. */
UCLASS(Blueprintable)
class AETHER9_API UA9SplashdownController : public UA9EarthReturnPart
{
	GENERATED_BODY()

public:
	virtual void Build(AA9EarthReturnController* InOwner) override;
	virtual void Step(float Dt) override;
	void Impact(float SpeedMs);

	bool HasImpacted() const { return Since >= 0.f; }
	float TimeSinceImpact() const { return Since; }
	/** Dalga yüksekliği (cm); M_Ocean_Base ile aynı işlev. */
	static float WaveHeight(const FVector2D& Local, float Time);

private:
	UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> SplashFx;
	UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> RingFx;
	float Since = -1.f;
	float ImpactSpeed = 0.f;
};

/** Yüzdürme yakası, doğrultma balonları, sal, helikopter ve uzaktaki gemi. */
UCLASS(Blueprintable)
class AETHER9_API UA9RecoveryController : public UA9EarthReturnPart
{
	GENERATED_BODY()

public:
	virtual void Build(AA9EarthReturnController* InOwner) override;
	virtual void Step(float Dt) override;
	void BeginBalls() { if (BallTime < 0.f) { BallTime = 0.f; } }
	void BeginCollar();
	void BeginHelicopter();

	bool IsCollarInflated() const { return CollarTime > 5.f; }
	bool IsHelicopterOnStation() const { return HeliTime > ApproachSeconds; }
	FVector GetHelicopterLocation() const;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Recovery") float ApproachSeconds = 15.f;

private:
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Balls;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Collar;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Raft;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Heli;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rotor;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Ship;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> HeliSound;
	UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> Spray;
	float BallTime = -1.f;
	float CollarTime = -1.f;
	float HeliTime = -1.f;
	float Spin = 0.f;
};
