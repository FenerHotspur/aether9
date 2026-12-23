// A9HorizonSite.h
// DARK HORIZON yüzey işi: röle anteni, elektrik, üç sismometre, radyo teleskobu, sığınak, matkap, gömülü yapı ve dönüş yükü.
// Yüzey astronotuna takılır (ay üssüyle aynı arayüz). Bütün sonuçlar sefer kaydındaki FA9FarSideRecord içindedir; kurallar A9FarSide'dadır.
//
// Konsol: a9.UzakYuz durum | kamera <0..6> | kur (yalnız -A9TestKayit)
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Horizon/A9FarSide.h"
#include "A9HorizonSite.generated.h"

class AA9LunarRover;
class AA9SurfaceAstronaut;
class ACameraActor;
class UA9BaseBoardWidget;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9HorizonSite : public AActor
{
	GENERATED_BODY()

public:
	AA9HorizonSite();
	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	static AA9HorizonSite* Find(const UWorld* World);

	void Begin(AA9SurfaceAstronaut* InWho, const FVector& InLander, const FVector& InLadder);
	void SetRover(AA9LunarRover* R);

	// ---- astronot sorar ----
	FString Prompt(const FVector& P) const;
	bool Use(const FVector& P, double Yaw);
	bool HasInput() const { return Panel != EPanel::Closed; }
	bool HidesSuit() const { return ViewHold > 0.f; }
	FString GoalText(FVector& OutWhere, bool& bOutHere) const;
	FString StatusText() const;
	/** Giysinin dolduğu en yakın yer: merdivendeki hortum ya da kurulu sığınak. */
	FVector NearestAir(const FVector& P) const;
	FString Notice() const { return NoticeLeft > 0.f ? NoticeText : FString(); }
	bool PilotTick(float Dt, FVector& OutWhere, bool& bOutUse, bool& bOutDrive);
	/** Merdiven: yük seçilmeden araca binilmez. */
	bool CanLeave(FString& OutWhy) const;
	void AddKeepOut(TArray<TPair<FVector, double>>& Out) const;
	void DebugCamera(int32 I);
	/** Yalnız görüntü sınaması (-A9TestKayit): bütün donanımı önerilen yerlerine koyar. */
	void DebugBuild();
	FString DebugText() const;
	FA9FarSideRecord& Rec() const;

private:
	enum class EPanel : uint8 { Closed, Antenna, Pack };
	enum class EStep : uint8 { Antenna, Align, Power, Soil, Seismo1, Telescope1, Telescope2, Telescope3, Shelter, Storage, Seismo2, Seismo3, Source, Melt, Drill, Core, Samples, Tapes, Pack, Leave };

	UStaticMeshComponent* Part(const TCHAR* Mesh, const FTransform& T, bool bSolid = false);
	bool Ground(const FVector& At, FVector& P, FVector& N) const;
	EStep NextStep() const;
	/** Adımın önerilen yeri. */
	FVector SpotFor(EStep S) const;
	/** Boş = burada kurulabilir. */
	FString CheckPlace(EStep S, const FVector& At, FVector& OutP, FVector& OutN, bool bNeedGear = true) const;
	void SetUp(EStep S, const FVector& P, const FVector& N, double Yaw, bool bLoad);
	bool HasGear(const FVector& P) const;
	void Found();
	void PanelInput(float Dt);
	void FillPanel();
	void Say(const TCHAR* Line);
	void Tell(const FString& T, float Seconds = 6.f);
	void Sound(const TCHAR* Name, float Volume) const;
	void Save();
	void ShowView(const FVector& Eye, const FVector& At, float Seconds, float Fov = 48.f);
	void PoseDish();

	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Parts;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Dish;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Rocks;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Flags;
	UPROPERTY(Transient) TObjectPtr<UA9BaseBoardWidget> Board;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> View;
	UPROPERTY(Transient) TObjectPtr<AActor> ViewBefore;
	TWeakObjectPtr<AA9SurfaceAstronaut> Who;
	TWeakObjectPtr<AA9LunarRover> Rover;
	/** Kurulum canlandırması: 0..1 büyür. */
	struct FRise { TWeakObjectPtr<UStaticMeshComponent> C; float T = 0.f; };
	TArray<FRise> Rising;

	FVector Lander = FVector::ZeroVector, Ladder = FVector::ZeroVector, Source = FVector::ZeroVector, SourceN = FVector::UpVector;
	mutable TMap<uint8, FVector> Spots;   // önerilen kurulum yerleri
	FVector DishAt = FVector::ZeroVector, DrillAt = FVector::ZeroVector, SoilAt[4], TelescopeAt = FVector::ZeroVector, FixAt = FVector::ZeroVector;
	double FixError = 0.0;
	bool bFix = false, bLinked = false, bToldFade = false, bBeat = false;
	float Clock = 0.f, Coring = -1.f, NoticeLeft = 0.f, ViewHold = 0.f, BeatIn = 20.f, SaveIn = 30.f, Quality = 0.f, PilotT = 0.f, SaidAt = -100.f;
	int32 Pick = 0, PickedCargo = 0;
	FString NoticeText;
	TArray<const TCHAR*> Held;      // bağlantı yokken biriken telsiz
	EPanel Panel = EPanel::Closed;
};
