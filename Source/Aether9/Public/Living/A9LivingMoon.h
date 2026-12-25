// A9LivingMoon.h
// Yaşayan Ay: önceki uçuşlardan kalanları (alt kademe, cihazlar, izler) ve eski sinyalleri dünyaya kurar; yeni inişe eskilerin
// yakınında ama üstünde olmayan bir yer seçer; inişten sonraki sessiz anı ve Dünya'yı izleme kamerasını yönetir.
//
// Konsol: a9.Ay durum | kur | sil (yalnız test) | sessiz | dunya
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9LivingMoon.generated.h"

class ACameraActor;
class ASpacecraftActor;
class UA9QuietWidget;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;
struct FA9MoonSite;

/** Üste Ay gecesi: 1 gündüz, 0 gece. Üs ayarlar ve kapanırken 1'e döndürür; vizör ve kask lambası okur. */
inline float GA9SunNow = 1.f;

/** Ay'ın büyük dokuları (66 MB). Ay sahnesinde tam çözünürlükte tutulur; oyuncu Dünya yörüngesindeyken bırakılır, akış onları küçültür. */
namespace A9MoonMaps { AETHER9_API void Hold(bool bFull, bool bWait = false); }

UCLASS()
class AETHER9_API UA9LivingMoonSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Bu uçuşun iniş bölgesi. Yalnız kalıcı iz bırakan görevlerde (sefer, Moon and Home) eski yerlerden kaçınır. */
	FVector PickHome(const FVector& Base);

	/** İniş kaydı: aynı yerde kayıt varsa onu döndürür. */
	FA9MoonSite* SiteAt(const FVector& CraftLocation, const FRotator& CraftRotation, const TCHAR* Mission, float TouchdownMs);
	void StageLeftBehind(const FVector& CraftLocation);
	/** Kalanları yeniden kurar. SkipId: oyuncunun o anda üzerinde çalıştığı yer (cihazlarını astronot koyar, izleri yine kurulur). */
	void Rebuild(int32 SkipId = -1, int32 LiveRoverId = -1);
	/** Araca çok yakın eski parçaları gizler (iç içe geçmesin). */
	void ClearAround(const FVector& CraftLocation);

	bool GroundAt(const FVector& At, FVector& OutPoint, FVector& OutNormal) const;
	FVector GetBaseHome() const { return BaseHome; }
	/** Yüzeyden güneşe ve Dünya'ya birim yön. */
	FVector SunDirection() const;
	FVector EarthDirection() const;
	const TArray<FVector>& FindPlaces() const { return FindAt; }
	static UInstancedStaticMeshComponent* MakePrints(AActor* Owner, bool bWheel);
	static FTransform PrintTransform(const FVector& P, const FVector& N, double Yaw, bool bWheel);

	// ---- Sessiz an ----
	/** Yumuşak inişten sonra. false = oynatılmadı (eski kısa sekans kullanılır). */
	bool StartQuietMoment(ASpacecraftActor* Craft, float Delay);
	bool IsQuiet() const { return Quiet >= 0.f || QuietDelay >= 0.f; }

	// ---- Dünya'yı izleme ----
	bool IsWatchingEarth() const { return bWatch; }
	void SetWatchingEarth(bool bOn);

private:
	struct FPrintJob { FVector P; double Yaw; bool bWheel; };

	UStaticMeshComponent* Add(const TCHAR* MeshPath, const FTransform& T, float CullM);
	void BuildSite(const FA9MoonSite& S, bool bGearOnly);
	void PlaceFinds();
	void TickPrints();
	void TickQuiet(float Dt);
	void EndQuiet(const TCHAR* Why);
	void TickWatch(float Dt);
	void ShowLines(const FString& A, const FString& B, float Alpha, float Bars);
	ACameraActor* View();
	void Say(const TCHAR* Line) const;

	UPROPERTY(Transient) TObjectPtr<AActor> Remains;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Steps;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Wheels;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Eye;
	UPROPERTY(Transient) TObjectPtr<UA9QuietWidget> Lines;
	TWeakObjectPtr<ASpacecraftActor> Craft;
	TWeakObjectPtr<AActor> ViewBefore;
	TArray<FPrintJob> Jobs;
	int32 JobAt = 0;
	int32 LiveRover = -1;      // bu yerin aracı sürülebilir kopyadır
	TArray<FVector> FindAt;
	FVector BaseHome = FVector::ZeroVector;
	float Quiet = -1.f, QuietDelay = -1.f;
	int32 QuietShot = -1;
	int32 QuietSaid = 0;
	bool bWatch = false;
	float WatchTime = 0.f, WatchFov = 60.f, WantFov = 15.f;
	FVector2D WatchLook = FVector2D::ZeroVector;
	FRotator WatchFrom = FRotator::ZeroRotator;
};
