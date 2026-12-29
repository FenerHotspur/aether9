// A9Sky.h : Florida'nın tek göğü, tek saati, tek havası. Güneş ışığını, gök kubbesini, bulut gölgesini ve bütün yüzeylerin okuduğu MPC_FL_Hava'yı her karede aynı FState'ten yazar.
// Hesap: A9SunSim.h, A9SkyState.h. Kural: Documentation/GUNES_VE_GOK.md
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Sky.generated.h"

class ADirectionalLight;
class UMaterialParameterCollection;
class UStaticMeshComponent;
class UTextureRenderTarget2D;

UCLASS()
class AETHER9_API AA9Sky : public AActor
{
	GENERATED_BODY()
public:
	/** Şimşek; gök gürültüsü uzaklığa göre sonra gelir. */
	void Bolt(double Metres);
	AA9Sky();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	static AA9Sky* Get(const UWorld* World);

	/** Yerel saat, 0-24. */
	double Hour = 9.0;
	int32 Year = 1969, Month = 7, Day = 14;
	/** Oyun saatinin hızı: bir gün iki saat sürer. Saat hiç atlamaz (sahibin kuralı, 27 Aralık 2026 18:09); tek istisna oyuncunun uyuması. */
	double Rate = 12.0;
	/** 0-1; eksi: günün kendi bulutu. */
	double Cover = -1.0;

	/** Adıyla yüklenen varlıklar (gök malzemeleri, sesler): harita tutar, paketleme atlamaz. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") TArray<TObjectPtr<UObject>> Keep;

	float Night() const { return NightNow; }
	float Celsius() const { return Heat; }
	float WindSpeed() const { return Blow; }
	/** Rüzgârın gittiği yön, dünya ekseninde, uzunluğu m/s. */
	FVector2D WindTo() const { return Air; }
	double SunHeight() const { return SunUp; }
	/** Yağış ve yerin ıslaklığı, 0-1. Yağmur dinince toprak yarım saatte kurur (oyun saati). */
	float Raining() const { return Rain; }
	float Soaked() const { return Soak; }
	/** Sınama: 0-1, eksi: takvimin kendi sağanağı. */
	double Pour = -1.0;
	FString Report() const;
	/** Uyku: göz kapalıyken geçen saat. Başka hiçbir yer çağırmaz. */
	void Pass(double Hours) { Hour += Hours; Turn(); ForgetSteps(); }

private:
	void Apply(bool bAll);
	void Turn();
	void Eye(float Dt);
	float Wide = 0.f;
	/** Yağmur: çizgisi, sesi, ıslaklığı, uzaktan gök gürültüsü. Çatının altına düşmez. */
	void Weather(float Dt);
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Shower; UPROPERTY() TObjectPtr<class UAudioComponent> Patter;
	/** Şimşek: bulut bir an içinden aydınlanır, gök gürültüsü ses hızıyla (343 m/s) sonra gelir. En çok iki parlama: göze zarar vermez. Yakına düşmez (2,5-9 km), çünkü eldeki kayıtlar uzak göktür. */
	float BoltIn = 9.f, BoltT = 9.f, BoltK = 0.f, ClapIn = -1.f; double BoltFar = 0.0;
	float Rain = 0.f, Soak = 0.f, Gather = 0.f, Dry = 0.f, MapGather = -1.f; bool bAskedRain = false;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Dome;
	UPROPERTY() TObjectPtr<UMaterialParameterCollection> Air_;
	UPROPERTY() TObjectPtr<UMaterialParameterCollection> Old;
	UPROPERTY() TObjectPtr<UTextureRenderTarget2D> Map;
	UPROPERTY() TObjectPtr<UMaterialInterface> MapMat;
	TWeakObjectPtr<ADirectionalLight> Lamp;
	FVector2D Air = FVector2D::ZeroVector, Drift = FVector2D::ZeroVector;
	float NightNow = 0.f, Heat = 25.f, Blow = 2.f;
	double SunUp = 0.0, MapHour = -99.0, MapCover = -9.0;
	double Shown[4] = { 0, 0, 0, 0 };
	/** Süreklilik ölçüsü: iki kare arasında ışığın en büyük değişimi (derece, oran). Saat atlarsa burada görünür. */
	double WasUp = -999.0, WasLevel = -1.0;
public:
	double StepUp = 0.0, StepLevel = 0.0;
	void ForgetSteps() { StepUp = StepLevel = 0.0; WasUp = -999.0; WasLevel = -1.0; }
};
