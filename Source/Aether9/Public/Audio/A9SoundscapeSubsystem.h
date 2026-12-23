// A9SoundscapeSubsystem.h
// Kokpitin makineleri: her sistem kendi yerinden, kendi sesiyle duyulur ve gerçek araç durumunu izler (baralar, oksijen pompası, akü, ısı, itki, yakıt).
// Dışarıda (gövde kamerası, vakum) hiçbiri duyulmaz; kaskla boğuklaşır. Eski iki boyutlu kabin döngüsü altta zemin olarak kısılır.
//
// Kulaklıkta motorun ikili kulak eklentisi (kurulu ise) ya da kafa gölgesi süzgeci, hoparlörde yalnız yön kullanılır.
// Konsol: a9.Ses durum | ariza baraA|baraB|pompa 0|1 | cikis 0|1 | gece 0|1 | alarm 0..10
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9SoundscapeSubsystem.generated.h"

class UAudioComponent;
class USoundAttenuation;
class USoundBase;
class USoundEffectSubmixPreset;
class UShipSystemsComponent;

/** Oyuncunun ses ayarları (GameUserSettings, bölüm Aether9.Sound). */
namespace A9Sound
{
	struct FSettings { int32 Output = 0; int32 Alarm = 8; int32 Night = 0; };   // çıkış: 0 kulaklık, 1 hoparlör
	AETHER9_API FSettings& Get();
	AETHER9_API void Save();
	/** Alarm sesinin çarpanı, 0..1.25. */
	AETHER9_API float Alarm();
	AETHER9_API FString Label(int32 Row);
	AETHER9_API void Step(int32 Row, int32 Dir);
	/** Başın yönüne göre alçak geçiren süzgeç, Hz: önde açık, arkada boğuk. */
	AETHER9_API float HeadShadow(const FVector& Look, const FVector& ToSound);
}

UCLASS()
class AETHER9_API UA9SoundscapeSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual void Deinitialize() override;

	/** Eski kabin döngüsünün payı: makineler çalışıyorsa kısılır. */
	static float Bed(const UObject* Context);
	void Apply();
	FString State() const;

private:
	static constexpr int32 Machines = 7;
	bool Build();
	void Shot(int32 I, const FVector& At, float Volume, float Pitch = 1.f);

	UPROPERTY(Transient) TObjectPtr<AActor> Holder;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Loops[Machines];
	UPROPERTY(Transient) TObjectPtr<USoundBase> Shots[5];
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Field;
	UPROPERTY(Transient) TObjectPtr<USoundEffectSubmixPreset> Night;
	TWeakObjectPtr<UShipSystemsComponent> Ship;
	float Level[Machines] = {}, Spin[Machines] = {};
	float Clock = 0.f, Chatter = 0.f, Retry = 0.f, Unsteady = 1.f;
	int32 Relays = 0;
	bool bFailed = false, bWasA = false, bWasB = false, bFirst = true, bNight = false;
};
