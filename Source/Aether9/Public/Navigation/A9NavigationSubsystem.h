// A9NavigationSubsystem.h
// Seyrüsefer (hedef nerede), güdüm (hangi düzeltme gerekir) ve bunların camdaki gösterimi.
//
//  - NAVIGATION: gerçek hedefin dünya koordinatı -> uzaklık, kerteriz, irtifa farkı, arazi eğimi.
//  - GUIDANCE (flight director): aracın gerçek konum, hız ve yöneliminden, hedefe varmak için itki ekseninin
//    ne kadar yatması gerektiğini hesaplar. Uçuş kontrolü oyuncudadır; bu sistem hiçbir girdi yazmaz.
//  - Gösterim: UA9NavigationWidget. Kokpitte ön cama, dış kamerada kadraja göre yerleşir.
//
// CVar: a9.Nisangah 0 = kapalı, 1 = uçuş modeline göre, 2 = tam.   Test: a9.Hedef dx dy | durum | olc

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9NavigationSubsystem.generated.h"

class ASpacecraftActor;
class UA9NavigationWidget;
struct FCollisionQueryParams;

UENUM(BlueprintType)
enum class EA9NavTarget : uint8
{
	None,
	/** Yörünge: Ay küresi. */
	Moon,
	/** İniş bölgesi. */
	Site
};

USTRUCT(BlueprintType)
struct FA9NavState
{
	GENERATED_BODY()

	EA9NavTarget Target = EA9NavTarget::None;
	FString Name;
	FVector World = FVector::ZeroVector;
	/** Görüş hattı uzaklığı (m). Yörüngede yüzeye irtifa. */
	float RangeM = 0.f;
	float GroundRangeM = 0.f;
	/** 0-360, dünya +X = 000. */
	float Heading = 0.f;
	float Bearing = 0.f;
	/** -180..180: hedef burnun sağında ise artı. */
	float Relative = 0.f;
	/** Hedef - araç (m). */
	float HeightDiffM = 0.f;
	float SiteSlopeDeg = 0.f;
	float AltitudeM = 0.f;
	bool bAltitudeValid = false;
	float VerticalSpeed = 0.f;
	float LateralSpeed = 0.f;
	float ForwardSpeed = 0.f;
	float HorizontalSpeed = 0.f;
	float BurnProgress = 0.f;
	bool bLanded = false;
	/** Flight director: itki ekseninin sağa (X) ve ileri (Y) yatma düzeltmesi, derece. */
	bool bDirector = false;
	FVector2D Director = FVector2D::ZeroVector;
	/** Yaklaşma profiline göre istenen düşey hız. */
	float WantedSink = 0.f;
	FString Status;
	bool bStatusGood = false;
};

/** Ekran yerleşimi: saf hesap (öz-testte denenir). */
struct FA9MarkerSolution
{
	bool bInFront = false;
	/** Görüş alanının içinde mi (bölge poligonu)? */
	bool bInside = false;
	/** Yerel piksel. bInside değilse bölge kenarındaki nokta. */
	FVector2D Position = FVector2D::ZeroVector;
	/** Kenar okunun yönü (ekran, y aşağı). */
	FVector2D Direction = FVector2D(1.0, 0.0);
};

UCLASS()
class AETHER9_API UA9NavigationSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	const FA9NavState& GetState() const { return State; }
	/** 0 gizli, 1 yalnız işaret (Advanced, dış görüş), 2 temel (Standard), 3 yardımlı (Guided). */
	int32 GetLevel() const;
	/** Gösterim şu an görünmeli mi (menü, sekans, 1957 ve Dünya'ya dönüşte hayır)? */
	bool IsDisplayAllowed() const;
	void OffsetTarget(const FVector2D& Metres);

	/** Nominal noktanın çevresinde, iniş ayağı açıklığında en düz yeri arar. */
	static bool FindFlatSite(const UWorld* World, const FCollisionQueryParams& Query, const FVector& Nominal, float YawDeg, int32 Rings, FVector& OutLocation, float& OutSlopeDeg);

	/** Dünya noktasını etkin kameraya göre çözer. Region: yerel pikselde dışbükey poligon. */
	static FA9MarkerSolution Solve(const FVector& World, const FVector& CameraLocation, const FQuat& CameraRotation, float HorizontalFovDeg, const FVector2D& Size, const TArray<FVector2D>& Region);
	/** Hedefe varmak için gereken yatma düzeltmesi (derece; X sağ, Y ileri). */
	static FVector2D WantedAccel(const FVector2D& OffsetM, const FVector2D& VelocityMps, float AltitudeM, float SinkMps);
	static FVector2D ComputeDirector(const FVector& OffsetM, const FVector& VelocityMps, const FQuat& CraftRotation, float AltitudeM, float SinkMps);
	/**
	 * İniş koridoru: flight director'a uyulursa aracın izleyeceği yol, yarım saniyelik adımlarla (m, araca göre). Yeni fizik değildir;
	 * aynı yatma sınırı (en çok 12 derece) ve aynı alçalma profili ileri yürütülür. Dönüş: yere varan hız (m/s).
	 */
	static FVector PredictPath(const FVector& OffsetM, const FVector& VelocityMps, TArray<FVector>& Out);
	/** Koridorun kapıları: dünya konumu (cm) ve yarı genişlik (cm). Yalnız yardımlı düzeyde dolar. */
	struct FGate { FVector At = FVector::ZeroVector; double Half = 0.0; };
	const TArray<FGate>& Gates() const { return Corridor; }
	const TArray<FVector>& Path() const { return Way; }
	static float NormalizeHeading(float Deg);

	FString DebugState() const;

private:
	void Acquire(ASpacecraftActor* Craft);

	FA9NavState State;
	TWeakObjectPtr<ASpacecraftActor> Craft;
	UPROPERTY(Transient) TObjectPtr<UA9NavigationWidget> Widget;
	FVector Site = FVector::ZeroVector;
	FString SiteName;
	float SiteSlope = 0.f;
	bool bSite = false;
	bool bSiteIsPad = false;
	uint8 LastPhase = 0;
	TArray<FGate> Corridor;
	TArray<FVector> Way;
	float CorridorTimer = 0.f;
};
