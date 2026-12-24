// A9WorksRoom.h
// Üretim katı: atölye, su ve hava, sera. Kurallar A9Floor / A9Prod'da; burada oda, yürüyüş, el işi ve görünen durum var.
// Konsol: a9.Atolye ac | git <x> <y> <yaw> <pitch> | ver | tarif | bas | basla <tarif> | ek <kat> <bitki> | saat <n> | boz <makine> | durum | cik
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9WorksRoom.generated.h"

class ACameraActor;
class UA9BaseBoardWidget;
class UInstancedStaticMeshComponent;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9WorksRoom : public AActor
{
	GENERATED_BODY()

public:
	AA9WorksRoom();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** Oda oyuncunun dünyasından uzakta kurulur; kapıdan geçiş kısa bir kararmadır. */
	static AA9WorksRoom* Open(UWorld* World);
	void Leave();
	FString Debug(const TArray<FString>& Args);

private:
	struct FThing { int32 Place = -1; FName Machine; UStaticMeshComponent* Mesh = nullptr; };

	void Keys(float Dt);
	void Look();
	void Show(float Dt);
	void Plants();
	void Words();
	void Use();
	void Sound(const TCHAR* Path, float Volume, float InPitch, const FVector& Where) const;

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Parts;
	UPROPERTY(Transient) TMap<FName, TObjectPtr<UInstancedStaticMeshComponent>> Green;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Note;
	UPROPERTY(Transient) TObjectPtr<class UA9Touch> Touch;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Air;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Hum;
	TWeakObjectPtr<AActor> Before;
	TArray<FThing> Things;
	TArray<int32> Racks;                 // Things sırası
	FVector At = FVector(-300.0, 0.0, 168.0);
	FVector Speed = FVector::ZeroVector;
	FString Said;
	float Yaw = 0.f, Pitch = 0.f, Clock = 0.f, SaidFor = 0.f, Work = 0.f, Step = 0.f, Rustle = 0.f, Drawer = 0.f;
	int32 Near = -1, Bed = -1, Choice = 0;
	uint32 Drawn = 0;
	bool bOpen = false, bFixed = false;
};
