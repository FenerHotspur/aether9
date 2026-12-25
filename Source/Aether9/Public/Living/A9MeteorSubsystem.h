// A9MeteorSubsystem.h
// Seyrek göktaşları. Ay'da hava yoktur: iz bırakmadan gelir, çok kısa parlar, taşı toprağı yay çizerek saçar; ses gelmez,
// yalnız zemin bir süre sonra çok hafif titrer. Dünya yörüngesinde ise aşağıda, hava içinde yanan bir çizgi görünür.
// Oyuncuya ve yapılara asla çarpmaz (en az 1,8 km). Sıklık gerçekten fazladır; oyun için seçilmiştir.
//
// Konsol: a9.Meteor durum | ay [metre] | yorunge | kalkis      a9.MeteorDk <dakika> (0 = kapalı)
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9MeteorSubsystem.generated.h"

class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UPointLightComponent;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API UA9MeteorSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Şimdi bir tane düşür. DistanceM <= 0: rastgele. false = burada olmaz (menü, film, uzay). */
	bool StrikeMoon(double DistanceM = 0.0);
	/** Yakına düşen mikro göktaşı (sahibin A9-L-MIC-001 resmi): 70 ms parlama, dar koni, duman yok. bFlash = false: uzak çarpmadan savrulan yavaş tane, parlamaz. */
	bool StrikeNear(double DistanceM = 0.0, bool bFlash = true);
	bool StreakBelow();
	/** Kalkışta, bulutların üstünde: başın üstünde, 95 km'de yanan tek bir iz. Bakılan göğün kıyısından geçer; ses gelmez (hava yolu en az beş dakika). */
	bool StreakAbove();
	FString DebugText() const;

private:
	enum class EKind : uint8 { None, Moon, Earth, FarMoon };
	struct FClod { FVector P, V; float Size = 0.f; bool bDown = false; };

	bool Allowed() const;
	bool InSpace(bool& bMoonBelow, FQuat& Frame, double& AltitudeM) const;
	bool Build();
	void Clear();
	void TickMoon(float Dt, const FVector& Eye);
	void TickSky(float Dt, const FVector& Eye);
	void Tremble();
	static float NextGap();

	UPROPERTY(Transient) TObjectPtr<AActor> Actor;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Glow;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> GlowMID;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Dust;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> Light;

	EKind Kind = EKind::None;
	float Age = 0.f, Life = 0.f, Power = 1.f, TremorAt = -1.f;
	/** 1: ufuktaki büyük çarpma. Yakındakinde küçük: bütün ölçüler bununla çarpılır. */
	float Scale = 1.f;
	bool bShine = true;
	FVector At = FVector::ZeroVector, SkyA = FVector::ZeroVector, SkyB = FVector::ZeroVector;
	TArray<FClod> Clods;
	int32 Moons = 0, Earths = 0;
};
