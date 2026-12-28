// A9Haptics.h : tek dokunma motoru (sahip, 28 Aralık 2026 22:20). Araçlar fiziklerini verir, profil dosyadan gelir, çıktıyı A9Gamepad kumandaya yazar.
// Hesap A9HapticCore.h'dedir; burada Unreal ile bağı kurulur. Belge: Documentation/DOKUNMA_MOTORU.md
// Konsol: a9.Titresim durum | izle <sn> | vur <güç> <sn> | profil

#pragma once

#include "CoreMinimal.h"
#include "Haptics/A9HapticCore.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "A9Haptics.generated.h"

UENUM(BlueprintType)
enum class EA9Machine : uint8 { Car, Bicycle, Truck, Trailer, Crane, Helicopter, Aircraft, Spacecraft, Rover, Mars, Motorcycle };

/** Blueprint'in verebildiği telemetri: A9Haptic::FTelemetry'nin aynısı, aynı birimlerle. */
USTRUCT(BlueprintType)
struct FA9HapticState
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Rpm = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Torque = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Gas = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Brake = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Speed = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Rough = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Texture = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Jolt = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Spin = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Skid = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Impact = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Strain = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Flow = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Air = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Heat = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Thrust = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") float Blade = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") int32 Gear = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") bool bShift = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haptics") bool bGround = true;
};

UCLASS()
class AETHER9_API UA9Haptics : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	static UA9Haptics* Get(const UObject* Context);

	/** Oyuncunun içinde olduğu makine her karede verir; kesilince 0,15 sn sonra susar ve tetikler boşalır. */
	void Feed(A9Haptic::EMachine Which, const A9Haptic::FTelemetry& T);
	UFUNCTION(BlueprintCallable, Category = "Haptics", meta = (DisplayName = "Feed Machine")) void FeedMachine(EA9Machine Which, const FA9HapticState& State);
	/** Tek vuruş. Öncelik: 0 dokunma, 1 yol ve parça, 2 çarpma. */
	UFUNCTION(BlueprintCallable, Category = "Haptics") void Strike(float Strength, float Seconds, bool bHeavy, int32 Priority);
	/** Eski çağrıların sürekli titreşimi (A9Gamepad::SetHum). */
	void Hum(float Level) { HumWant = HumFor > 0.09f ? FMath::Max(HumWant, Level) : Level; HumFor = 0.1f; }

	/** A9Gamepad her karede bir kez çağırır. */
	A9Haptic::FOut Step(float Dt, bool bOff);
	UFUNCTION(BlueprintPure, Category = "Haptics") FString Report() const;
	/** Her karenin telemetrisini ve çıktısını Saved/Titresim.csv'ye yazar. */
	void Watch(float Seconds);
	const A9Haptic::FProfile& Profile(A9Haptic::EMachine Which) const { return Profiles[Which]; }
	int32 LoadProfiles();

private:
	A9Haptic::FMixer Mixer; A9Haptic::FProfile Profiles[A9Haptic::MachineCount]; A9Haptic::FTelemetry Now; A9Haptic::FOut Out;
	A9Haptic::EMachine Which_ = A9Haptic::Car; float FedFor = 0.f, HumWant = 0.f, HumFor = 0.f, WatchFor = 0.f, Clock = 0.f; TArray<FString> Rows;
};
