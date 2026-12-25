// A9SoyuzCabin.h - "Soyuz 11, alternatif tarih": plan, boş kabinle prova, uçuş, anma. Kural: mürettebat her zorlukta ve her yolda eve döner (bkz. A9HistoricFlights.h).
// Gerçek kişilerin ağzına söz konmaz; anlatıcı satırları ve levhalar vardır. Ölüm anı gösterilmez.
// Arşivden açılır (Tarihi Görevler > Soyuz 11). Konsol: a9.Soyuz ac | plan <bit> | asama <n> | cevir <-1|0|1> | hizli <x> | gor <yaw> <pitch> | durum | cik
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Historic/A9HistoricFlights.h"
#include "Historic/A9SoyuzChute.h"
#include "A9SoyuzCabin.generated.h"

class ACameraActor;
class UAudioComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;
class UTexture2D;

UENUM()
enum class EA9SoyuzStage : uint8 { Brief, Plan, Rehearsal, Report, Hatch, SealCheck, Undock, Coast, Retro, Descent, Home, Memorial };

UCLASS()
class AETHER9_API UA9HistoricPage : public UUserWidget
{
	GENERATED_BODY()
public:
	UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> Faces;
	TWeakObjectPtr<class AA9SoyuzCabin> Of;
protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
};

UCLASS()
class AETHER9_API AA9SoyuzCabin : public AActor
{
	GENERATED_BODY()

public:
	AA9SoyuzCabin();
	static AA9SoyuzCabin* Open(UWorld* World, const FString& FlightId);
	static AA9SoyuzCabin* Find(UWorld* World);
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	void Leave();
	FString Debug(const TArray<FString>& Args);

	EA9SoyuzStage Stage = EA9SoyuzStage::Brief;
	A9Historic::FSoyuzAir Air;
	A9Historic::FSoyuzChute Chute;          // yalnız Soyuz 1
	bool bOne = false;                      // Soyuz 1: tek kişi, paraşüt zinciri; değilse Soyuz 11: kabin havası
	bool Holds() const { return bOne ? Chute.Passed() : Air.Passed(); }
	const A9Historic::FFlight* Flight = nullptr;
	uint8 Plan = 0;
	int32 Row = 0;
	float StageTime = 0.f;
	FString Refused;
	bool IsPage() const { return Stage == EA9SoyuzStage::Brief || Stage == EA9SoyuzStage::Plan || Stage == EA9SoyuzStage::Report || Stage == EA9SoyuzStage::Memorial; }

private:
	bool Setup(const FString& FlightId);
	void WorkOrient(float Dt);
	void WorkChute(float Dt);
	double HeightNow() const;
	void Go(EA9SoyuzStage New);
	void Keys(float Dt);
	void Work(float Dt);
	void Pose(float Dt);
	void Tell(const FString& What);
	void Lamp(int32 I, float On);
	void Sound(const TCHAR* Path, float Volume, float Pitch = 1.f) const;
	UStaticMeshComponent* Part(const TCHAR* Name, const FVector& At, const FQuat& Turn = FQuat::Identity);

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9HistoricPage> Page;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Wheel;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Valve;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Globe;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Needles;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Mats;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Lamps;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Hiss;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Fan;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Motor;
	TWeakObjectPtr<AActor> Before;
	FString Told;
	double Turns = 3.2, Orbital = 101.3, Now = 0.0, Rate = 1.0, G = 0.0;
	float Tilt = 0.f, TiltRate = 0.f, Level = 0.f;
	float Yaw = 0.f, Pitch = 0.f, Clock = 0.f, Shake = 0.f, TestRate = 1.f, Turning = 0.f, TestTurn = 0.f, Glow = 0.f, LampOn[8] = {};
	bool bOpen = false, bFullyOpened = false, bPressed = false, bParted = false, bChute = false;
};
