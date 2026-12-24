// A9Cave.h - "The Hollow Sea": üssün yakınında çökmüş bir lav tüneli. Sabit sıcaklık, kalın tavan, ışık yok.
// Kendi yerinde kurulur (harita dosyası değişmez); iple inilir. Güneş ağızdan girer, folyo ayna onu derine taşır, güneş pilli akü toplar.
// Konsol: a9.Magara ac | git <x> <y> <yaw> <pitch> | el <n> | birak | gunes <0-1> | durum | cik
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Cave.generated.h"

class ACameraActor;
class UA9BaseBoardWidget;
class UA9Touch;
class UPointLightComponent;
class USpotLightComponent;
class UStaticMeshComponent;

/** Kurallar: dünyadan bağımsız, sınanır. */
namespace A9CaveRules
{
	constexpr double SunLux = 130000.0, FoilM2 = 0.36, FoilShine = 0.85, FoilBlur = 1.6, SunHalf = 0.27;   // derece: buruşuk folyo, güneş diski
	constexpr double CellM2 = 0.21, CellGood = 0.10, FullWh = 60.0, LampW = 4.0, WattM2 = 1361.0, TempC = 17.0;
	/** Işığın geliş yönü (dünya birimi, aşağı bakar). */
	AETHER9_API FVector SunDown();
	AETHER9_API FVector Mirror(const FVector& In, const FVector& Normal);
	/** Aynadan L cm ötedeki lekenin yarıçapı, cm. */
	AETHER9_API double SpotRadius(double L);
	/** Güneş gözesinin gücü, W. Off: göze ile ışın ekseni arası, cm. */
	AETHER9_API double CellWatts(double L, double Off, double Face, double Sun);
	/** Aynanın etkin alanı: güneşe ne kadar dönük. */
	AETHER9_API bool SelfTest(FString& Out);
}

UCLASS()
class AETHER9_API AA9Cave : public AActor
{
	GENERATED_BODY()

public:
	AA9Cave();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	static AA9Cave* Open(UWorld* World);
	void Leave();
	FString Debug(const TArray<FString>& Args);

private:
	void Keys(float Dt);
	void Light(float Dt);
	void Words();
	bool Floor(const FVector& Local, double& Z, FVector& N) const;
	bool Clear(const FVector& From, const FVector& To, const UStaticMeshComponent* Skip) const;
	void Sound(const TCHAR* Name, float Volume, float InPitch) const;

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rock;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Leg;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Rope;
	UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> Skin;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Note;
	UPROPERTY(Transient) TObjectPtr<UA9Touch> Touch;
	UPROPERTY(Transient) TObjectPtr<USpotLightComponent> Head;
	UPROPERTY(Transient) TObjectPtr<USpotLightComponent> Beam;
	UPROPERTY(Transient) TObjectPtr<USpotLightComponent> Glint;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> Camp;
	TWeakObjectPtr<AActor> Before;
	FVector At = FVector::ZeroVector, Speed = FVector::ZeroVector;
	FString Said;
	float Yaw = 0.f, Pitch = 0.f, Clock = 0.f, SaidFor = 0.f, Step = 0.f, Watts = 0.f, Sun = 1.f, TestSun = -1.f, Look = 0.f;
	bool bOpen = false, bLamp = true, bCampOn = true, bGlint = false;
};
