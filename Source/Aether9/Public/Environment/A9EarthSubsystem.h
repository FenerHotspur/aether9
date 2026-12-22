// A9EarthSubsystem.h
// Ay göğündeki Dünya: gerçek NASA dokulu yüzey küresi + kendi hızında dönen bulut küresi + ince atmosfer kabuğu.
//
//  - Tek aktör, üç mesh; dünya başına bir kez kurulur, birikmez. Çarpışma ve gölge yok.
//  - Her kamerada aynı yönde ve aynı açısal boyutta görünür: 3000 km öteye, etkin kameraya göre yerleşir (Ay ufku onu doğru keser).
//  - Güneş yönü ve parlaklığı sahnenin en güçlü yönlü ışığından okunur: evre ve gece çizgisi yüzeydeki gölgelerle tutarlıdır.
//  - 1957 geri dönüşünde ve Dünya'ya dönüş görevinde (kendi göğü var) gizlenir.
//
// CVar: a9.DunyaBoyut <derece>     Komut: a9.Dunya durum | yon <yaw> <pitch> | gunes <yaw> <pitch> | boylam <derece> | normal

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9EarthSubsystem.generated.h"

class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API UA9EarthSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Varlıklar kurulu mu? Değilse menü eski Dünya'yı kullanır. */
	bool IsReady();
	/** Menü kadrajı: Dünya'nın dünya uzayındaki yönü ve o anki çapı (derece). Oyunda yön korunur. */
	void SetMenuFraming(const FVector& Direction, float DiameterDeg);

	UFUNCTION(BlueprintPure, Category = "Aether9|Earth") FVector GetDirection() const { return Dir; }
	UFUNCTION(BlueprintPure, Category = "Aether9|Earth") float GetDiameterDeg() const { return ShownDeg; }
	UFUNCTION(BlueprintPure, Category = "Aether9|Earth") bool IsVisible() const { return bVisible; }
	/** Aydınlık kesir (0 = yeni, 1 = dolun). */
	UFUNCTION(BlueprintPure, Category = "Aether9|Earth") float GetPhase() const;

	/** Doğrulama çekimleri için (oyunu değiştirmez). */
	void SetTestView(float Yaw, float Pitch);
	void SetTestSun(float Yaw, float Pitch);
	void SetLongitude(float Degrees) { SpinDeg = Degrees; }
	void ClearTest();

	/** Açılış filmi: yön, çap, güneş (sıfır vektör = sahnenin güneşi), boylam, gece ışığı çarpanı. */
	void SetCinematic(const FVector& Direction, float DiameterDeg, const FVector& Sun, float Longitude, float Night);
	void SetCinematicHidden() { bCinematic = true; CineDeg = 0.f; }
	void ClearCinematic() { bCinematic = false; ShownDeg = 0.f; Dir = FVector::ZeroVector; ReadSun(); }
	virtual bool IsTickableWhenPaused() const override { return bCinematic; }

private:
	bool Build();
	void ReadSun();

	UPROPERTY(Transient) TObjectPtr<AActor> Actor;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Surface;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Clouds;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Air;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Mids;

	FVector Dir = FVector::ZeroVector;
	FVector ToSun = FVector(-0.8, -0.56, 0.21);
	float SunLux = 75000.f;
	float SunTimer = 0.f;
	float ShownDeg = 0.f;
	float MenuDeg = 0.f;
	float SpinDeg = 0.f;
	float CloudDeg = 0.f;
	float MeshRadius = 100.f;
	bool bTried = false;
	bool bVisible = false;
	bool bTestSun = false;
	bool bCinematic = false;
	float CineDeg = 0.f;
	float CineNight = 0.f;
	FVector CineSun = FVector::ZeroVector;
	FVector CineDir = FVector::ForwardVector;
	float CineLon = 0.f;
};
