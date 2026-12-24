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
	void BuildFuses(const FVector3f (&Six)[6]);
	void ShowFuses(float Dt, bool bGrid);
	void BuildHole(const FVector3f (&Six)[6]);
	void ShowHole(float Dt);
	void PlugWith(int32 Item);
	bool AtHole() const;
	void Sound(const TCHAR* Path, float Volume, float InPitch, const FVector& Where) const;

	/** Robotlar (A9WorksBots.cpp). */
	struct FBot
	{
		int32 Kind = 0, Stop = 0, Lit = -1;
		FVector P = FVector::ZeroVector;
		double Yaw = 0.0, Speed = 0.0, Roll = 0.0, Lift = 0.0;
		float T = 0.f, Wait = 0.f, Work = 0.f, Droop = 0.f, Spin = 0.f, Busy = 0.f;
		bool bWait = false;
		TArray<FTransform> Ref, World;
		TArray<FQuat> Q;
		TArray<FVector> D;
	};
	void BuildBots(class UMaterialInterface* Skin);
	void TickBots(float Dt, bool bPower);
	FString BotState() const;
	TArray<FBot> Bots;
	UPROPERTY(Transient) TArray<TObjectPtr<class UPoseableMeshComponent>> BotMesh;

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Parts;
	UPROPERTY(Transient) TMap<FName, TObjectPtr<UInstancedStaticMeshComponent>> Green;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Note;
	UPROPERTY(Transient) TObjectPtr<class UA9Touch> Touch;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Air;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Hum;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> BoardHum;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> Hiss;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Hole;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Board;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Lamps;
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
	float Juice = 1.f, Spark = 0.f, Buzz = 0.f, RoomLit = -1.f;
	int32 FirstFuse = -1, HoleSocket = -1, PatchShown = 0;
	bool bPlugged = false;
	int32 TestPower = -1;
};
