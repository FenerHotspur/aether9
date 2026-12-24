// A9MarsLander.h
// MHLV'nin motorlu inişi (uçuş benzetimi): araç, kameralar, ekran, toz. Fizik A9MarsLandingSim'de.
// Test: a9.Inis9 ac | durum | gor <0-2> | kip <0-2> | it <ileri> <sag> <gaz> <sn> | isaret <x> <y> | git <yukseklik> | kapat
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "GameFramework/Actor.h"
#include "Mars/A9MarsLandingSim.h"
#include "A9MarsLander.generated.h"

class AA9MarsGround;
class ACameraActor;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API UA9MarsLanderHud : public UUserWidget
{
	GENERATED_BODY()
public:
	TWeakObjectPtr<class AA9MarsLander> Of;
	void Redraw() { Invalidate(EInvalidateWidgetReason::Paint); }
protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
};

UCLASS()
class AETHER9_API AA9MarsLander : public AActor
{
	GENERATED_BODY()

public:
	AA9MarsLander();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	static AA9MarsLander* Open(UWorld* World);
	void Close();
	bool IsOpen() const { return bOpen; }
	FString Debug(const TArray<FString>& Args);

	// ---- ekran okur ----
	/** 0 alt kamera, 1 pencere, 2 dışarıdan, 3 kabin. */
	int32 View() const { return Eye0; }
	const A9MarsLanding::FState& State() const { return S; }
	A9MarsLanding::EEnd End() const { return Over; }
	double Height() const { return S.P.Z - Floor; }
	/** Müzik için gerginlik, 0..1: yere yaklaştıkça ve depo boşaldıkça artar. */
	float Tension() const;
	double SlopeHere() const { return Slope; }
	double Miss() const { return FVector::Dist2D(S.P, S.Target); }
	double Down() const { return HitDown; }
	double Slide() const { return HitSlide; }
	const FString& Note() const { return Said; }
	bool Project(const FVector& Metres, FVector2D& Out) const;
	/** Kabinde: nokta ön camlardan görünüyor mu. Öteki kameralarda hep evet. */
	bool Sees(const FVector& Metres) const;
	/** Bu hızla ve bu itkiyle yere değeceği yer (metre); kılavuzun değil, aracın kendi yolu. */
	const FVector& Impact() const { return Fall; }

private:
	bool Setup();
	void Keys(float Dt, A9MarsLanding::FInput& In);
	void Pose(float Dt);
	void Dust(float Dt);
	void Touch();
	double GroundAt(double X, double Y) const;
	double SlopeAt(const FVector& P, FVector* OutUp = nullptr, double* OutZ = nullptr) const;
	void Tell(const FString& T, float Seconds) { Said = T; SaidLeft = Seconds; }
	void Sound(const TCHAR* Path, float Volume, float Pitch = 1.f) const;
	FVector ToCm(const FVector& M) const { return Origin + M * 100.0; }

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Hull;
	UPROPERTY(Transient) TObjectPtr<class UA9MarsCockpit> Cabin;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Flames;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> FlameMat;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Cloud;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> CloudMat;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9MarsLanderHud> Hud;
	UPROPERTY(Transient) TObjectPtr<AA9MarsGround> Mars;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Motor;
	TWeakObjectPtr<AActor> Before;
	A9MarsLanding::FState S;
	A9MarsLanding::EEnd Over = A9MarsLanding::EEnd::None;
	struct FPuff { FVector P, V; float Age = 0.f, Life = 0.f, Size = 0.f, Seed = 0.f, Thick = 0.f; };
	TArray<FPuff> Puffs;
	FVector Origin = FVector::ZeroVector, Fall = FVector::ZeroVector, RestUp = FVector::UpVector;
	double Floor = 0.0, Slope = 0.0, HitDown = 0.0, HitSlide = 0.0, RestZ = 0.0, Think = 0.0, Spawn = 0.0, Orbit = 35.0, Swing = 0.0, Tip = -8.0;
	int32 Eye0 = 0;
	FVector Wind = FVector::ZeroVector, LastUp = FVector::UpVector;
	float GuardLeft = 0.f;
	A9MarsLanding::FInput Now;
	bool bOpen = false, bTold = false;
	float SaidLeft = 0.f, Since = 0.f, After = 0.f, TestLeft = 0.f;
	A9MarsLanding::FInput TestIn;
	FString Said;
};
