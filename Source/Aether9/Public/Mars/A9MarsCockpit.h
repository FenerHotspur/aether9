// A9MarsCockpit.h
// Mars iniş aracının kabini (sahibin MarsCockpit kütüphanesi): model, ibreler, durum küresi, üç tüp ekran, uyarı lambaları, kollar.
// Okunabilen her gösterge benzetimin değerini gösterir. Yerleşim: Tools/a9_mc_mesh.py -> Belge/yerlesim.json
#pragma once

#include "Components/SceneComponent.h"
#include "CoreMinimal.h"
#include "Mars/A9MarsLandingSim.h"
#include "A9MarsCockpit.generated.h"

class UMaterialInstanceDynamic;
class UStaticMesh;
class UStaticMeshComponent;
class UTextureRenderTarget2D;

/** Bir karede göstergelere giden değerler. */
struct FA9MarsPanel
{
	A9MarsLanding::FState S;
	A9MarsLanding::FInput In;
	FVector Wind = FVector::ZeroVector, Fall = FVector::ZeroVector;
	double Agl = 0.0, Slope = 0.0, Turning = 0.0;      // m, derece, derece/s
	bool bDust = false, bDown = false, bGuard = false, bAbort = false, bFast = false;
};

UCLASS()
class AETHER9_API UA9MarsCockpit : public USceneComponent
{
	GENERATED_BODY()

public:
	/** Pilotun gözü, kabin ekseninde cm. */
	static const FVector EyeAt;
	bool Build(TFunctionRef<void(UMaterialInstanceDynamic*)> Light);
	void Show(bool bShow);
	/** Ground: yerel metre -> zemin yüksekliği (arazi ekranı birkaç noktayı her karede okur). */
	void Work(float Dt, const FA9MarsPanel& P, const FQuat& Ship, TFunctionRef<double(double, double)> Ground);
	/** Panel ışığı: 0 kapalı, 1 kısık, 2 tam. */
	void NextLight();
	/** Bu yön (kabin ekseninde) ön camlardan geçiyor mu. */
	static bool ThroughGlass(const FVector& Dir);
	bool IsReady() const { return Shell != nullptr; }

private:
	UStaticMeshComponent* Part(const TCHAR* Name, const FVector& At, bool bShadow, TFunctionRef<void(UMaterialInstanceDynamic*)> Light);
	void Draw(const FA9MarsPanel& P);
	/** İpe asılı kalem: kabinin ivmesiyle ve dönüşüyle sallanır; hiçbir animasyon yoktur. */
	void Swing(float Dt, const FA9MarsPanel& P, const FQuat& Ship);

	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Shell;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Ball;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Lever;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Stick;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Guard;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Button;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Pencil;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Needles;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Bars;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> All;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Mats;
	UPROPERTY(Transient) TObjectPtr<UTextureRenderTarget2D> Tubes;

	static constexpr int32 Grid = 17;
	double Map[Grid * Grid] = {};
	FVector2D MapAt = FVector2D(1.0e9, 0.0);
	int32 MapNext = 0;
	bool bMapFull = false;
	TArray<FVector2D> Track;                 // uçulan yol: uzaklık, yükseklik (m)
	float Shown[8] = {}, Tilt[2] = {}, Lift = 0.f, Press = 0.f, DrawIn = 0.f, Sweep = 0.f;
	int32 Lamp = 1;
	FVector Bob = FVector(0, 0, -1), BobV = FVector::ZeroVector;      // dünya ekseninde birim yön ve hızı (1/s)
	FQuat WasShip = FQuat::Identity;
	FVector PivotV = FVector::ZeroVector;
	bool bSwung = false;
};
