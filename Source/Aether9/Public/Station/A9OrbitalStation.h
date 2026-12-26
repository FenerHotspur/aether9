// A9OrbitalStation.h
// Meridian istasyonunun kendisi: dış gövde, içinde yüzülen bölümler, kapaklar, kasalar, yakıt panosu ve birinci şahıs görünüm.
// Ağırlıksızlıkta hareket: itme ve sönüm; duvarlar çözümsel kutularla tutulur (model çarpışması yok, tünelleme olmaz).
// Yerel eksenler: +X yanaşma kapısı, -X komuta ve yaşam, -Y yakıt, +Y kargo (model betiğinde Y ters: FBX içe aktarımı Y işaretini çevirir), +Z atölye, -Z Dünya kubbesi. cm.
//
// Konsol: a9.Istasyon git | durum | sil | nokta <ad> | bak <sapma> <yükseliş>     a9.IstasyonPilot 1 (test: tüm işleri yapar)
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Station/A9StationSim.h"
#include "A9OrbitalStation.generated.h"

class UA9BaseBoardWidget;
class UA9SurfaceWidget;
class UAudioComponent;
class UCameraComponent;
class UPointLightComponent;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9OrbitalStation : public AActor
{
	GENERATED_BODY()

public:
	AA9OrbitalStation();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	static FA9StationRecord& Rec();
	static AA9OrbitalStation* Find(const UWorld* World);
	/** Yanaşma kapısının yerel konumu (+X yönüne bakar). */
	static constexpr double PortX = 662.0;

	/** Gemiden içeri: görünüm ve denetim bu aktöre geçer. InShipKg gemi deposudur; aktarma doğrudan ona yazılır. */
	void Enter(float* InShipKg, float InShipMax, const FVector& InSun);
	void Leave();
	bool IsInside() const { return bInside; }
	/** Oyuncu tünelden gemisine döndü. */
	bool WantsShip() const { return bWantsShip; }
	void SetSun(const FVector& S) { Sun = S; }
	void Refresh();
	/** Test ve ekran görüntüsü: içerideki bir noktaya koyar. */
	bool Spot(const FString& Name);
	void NextPane(int32 By);
	/** Sınama: başı oynatır (cm, derece). */
	bool IsGazing() const { return bGaze; }
	void GazeTest(bool bOn, const FVector& Head, const FVector2D& Turn) { if (bOn != bGaze) { Gaze(bOn); } LeanTo = Lean = Head; Glance = Turn; }
	void Look(float InYaw, float InPitch) { ViewYaw = InYaw; ViewPitch = InPitch; bFree = true; }
	FString DebugText() const;
	int32 GetStowed() const { return StowCount; }
	float GetPumped() const { return VisitKg; }

private:
	enum class EPanel : uint8 { Closed, Fuel, Status, Watch };
	UStaticMeshComponent* Part(const TCHAR* Mesh, USceneComponent* Parent = nullptr, const FTransform& T = FTransform::Identity);
	static bool InVolume(const FVector& P);
	static FTransform SlotAt(int32 Slot);
	static FVector ArrivedAt(int32 I);
	static FVector LoadAt(int32 I);
	void Input(float Dt, FVector& Move, bool& bUse);
	void Move(float Dt, const FVector& Wish);
	void Pilot(float Dt, FVector& Wish, bool& bUse);
	FString Prompt() const;
	void Use();
	void FillPanel();
	void PanelInput();
	void Tell(const FString& T, float Seconds = 5.f) { Note = T; NoteLeft = Seconds; }
	void Sound(const TCHAR* Path, float Volume, float Pitch = 1.f) const;
	void Say(const TCHAR* Line) const;
	void Save() const;
	FVector Facing() const { return FRotator(ViewPitch, ViewYaw, 0.f).Vector(); }
	int32 SlotInView(bool bFree_, bool bMoonOnly) const;
	/** Seyir penceresi (sahibin A9-CAS resmi): kubbede E ile cama yaslanılır, baş birkaç santim oynar. */
	void Gaze(bool bOn);
	void TickGaze(float Dt);
	double GlideTo = 0.0;
	bool bGlide = false;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Pane;
	UPROPERTY() TArray<TObjectPtr<class UMaterialInstanceDynamic>> PaneMID;
	FVector Lean = FVector::ZeroVector, LeanTo = FVector::ZeroVector;
	FVector2D Glance = FVector2D::ZeroVector;
	float EyeFov = 0.f;
	bool bGaze = false;

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY() TObjectPtr<UCameraComponent> Eye;
	/** CASCADE-09: enkaz nöbeti. */
	UPROPERTY() TObjectPtr<class UA9CascadeWatch> Watch;
	float Stayed = 0.f, WingEdge = 0.f, GazeFor = 0.f;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Wing;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Inside;
	TArray<float> LampCd;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> RackMesh;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> WaitMesh;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> LoadMesh;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> ExtraTank;
	UPROPERTY(Transient) TArray<TObjectPtr<UPointLightComponent>> Lights;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HatchIn;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HatchOut;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Carried;
	/** Yakıt panosu: 5 ibre, 6 kol, 3 lamba. Hepsi gerçek değeri gösterir. */
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Dial;
	/** Bütün panoların ortak malzemesi: istasyon saati (UTC) buradan yürür. */
	UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> PanelMID;
	void PanelClock();
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Lever;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Lamp;
	void FuelPanel(float Dt);
	float DialAt[5] = { 0, 0, 0, 0, 0 }, LeverAt[6] = { 0, 0, 0, 0, 0, 0 }, PurgeLeft = 0.f;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Air;
	/** Süzülen küçük eşya. */
	UPROPERTY(Transient) TObjectPtr<class UA9Touch> Touch;
	UPROPERTY(Transient) TObjectPtr<class ACameraActor> TouchEye;
	void BuildTouch();
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> PumpSound;
	UPROPERTY(Transient) TObjectPtr<UA9SurfaceWidget> Strip;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Board;

	float* ShipKg = nullptr;
	float ShipMax = 0.f, ShipStart = 0.f, VisitKg = 0.f;
	FVector Sun = FVector(0.8, 0.56, 0.2);
	FVector At = FVector(610, 0, 0), Vel = FVector::ZeroVector;
	float ViewYaw = 180.f, ViewPitch = 0.f, Clock = 0.f;
	float CreakAt = 0.f;                      // duvara yaslanınca gıcırtı peş peşe çalmaz
	float OpenIn = 0.f, OpenOut = 0.f;
	bool bOpenIn = false, bOpenOut = false;
	bool bInside = false, bWantsShip = false, bFree = false, bPumping = false, bServiced = false, bSawEarth = false;
	float GoalKg = 0.f, ServiceT = -1.f;
	uint8 Hands = 0;
	int32 StowCount = 0;
	EPanel Panel = EPanel::Closed;
	int32 Pick = 0;
	FString Note;
	float NoteLeft = 0.f;
	int32 PilotStep = 0;
	float PilotT = 0.f;
	TArray<FVector> Path;
};
