// A9MissionProgram.h
// Görev programı: oynanabilir görevlerin listesi, "Moon and Home" (iniş + Dünya'ya dönüş) zinciri, meydan okumalar,
// gerçek uçuş değerlerinden puan, kalıcı nitelikler (rozet) ve rütbe. Var olan hikâye döngüsünü ve Dünya'ya dönüş
// durum makinesini değiştirmez; yalnızca başlangıç koşulu verir ve sonucu okur.
//
// Konsol: a9.Gorev [kimlik | durum]

#pragma once

#include "CoreMinimal.h"
#include "Expedition/A9ExpeditionSave.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9MissionProgram.generated.h"

class ASpacecraftActor;
class AStaticMeshActor;
struct FA9FlightLogEntry;
struct FA9CrewTask;

enum class EA9MissionStart : uint8 { Orbit, Approach, EarthReturn, Expedition, Segment };

struct FA9MissionSpec
{
	const TCHAR* Id;
	const TCHAR* Title;
	const TCHAR* Summary;      // menü açıklaması
	const TCHAR* Situation;
	const TCHAR* Objective;
	const TCHAR* Limits;
	EA9MissionStart Start = EA9MissionStart::Orbit;
	bool bChallenge = false;
	bool bReturnHome = false;  // başarılı inişten sonra Dünya'ya dönüş gelir
	float FuelScale = 1.f;      // Guided (yarım yerçekimi)
	float FuelScaleReal = 1.f;  // Standard / Advanced
	const TCHAR* Fault = TEXT("");
	float EntryAngleDeg = 0.f; // 0 = varsayılan
	float PadForwardM = 0.f;
	float PadRightM = 0.f;
	bool bPowerUp = false;     // karanlık kabin: gerçek şalterlerle açılış listesi

	bool bCareer = false;      // yalnız Career listesinde görünür
	bool bBase = false;        // ay üssü: ziyaret kuralları + A9BaseSite
	bool bVisit = false;       // eski iniş yerini ziyaret: menüde LUNAR LOG başlatır, puan yok
	bool bHorizon = false;     // Dark Horizon: on şart kalıcı kayıtta tutmadan başlamaz
	bool bSchool = false;      // uçuş okulu: alçakta asılı başlar, alarm ve geri dönüş yok (A9Coach)
	bool bFree = false;        // serbest uçuş: yakıt yenilenir, puan ve kayıt yok
	EA9ExPhase SegFrom = EA9ExPhase::Preflight;   // Start == Segment: seferin bu aşamasıyla başlar,
	EA9ExPhase SegTo = EA9ExPhase::Complete;      // bu aşama başarıyla bitince görev biter

	bool HasPad() const { return PadForwardM != 0.f || PadRightM != 0.f; }
};

/** Kariyer basamağı: gerçek olay (tarih) ile kurgusal uçuş ayrı ayrı yazılır. */
struct FA9CareerStep
{
	int32 Year;
	const TCHAR* MissionId;    // UA9MissionProgram görevi (kurgu)
	const TCHAR* RealDate;
	const TCHAR* RealEvent;    // tarihte gerçekten olan
};

/** Bir uçuş bölümünün puanı. */
struct FA9Score
{
	int32 Points = 0;          // 0..100
	bool bPassed = false;
	bool bAssisted = true;
};

UCLASS()
class AETHER9_API UA9MissionProgram : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	static const TArray<FA9MissionSpec>& All();
	static int32 Find(const FString& Id);
	/** Boş = uçulabilir. Dolu = kilidin sebebi; hiçbir başlatma yolu bunu atlayamaz. */
	static FString LockReason(int32 Index);

	/** Görevi seçer (uçuşu menü başlatır). */
	void Select(int32 Index);
	int32 GetActiveIndex() const { return Active; }
	const FA9MissionSpec* GetActive() const { return All().IsValidIndex(Active) ? &All()[Active] : nullptr; }

	// ---- Uçuştan gelen olaylar ----
	void OnDescentStart(ASpacecraftActor* Craft, float NominalFuelKg);
	void OnLunarResult(const FA9FlightLogEntry& Entry);
	void OnOrbitStart(ASpacecraftActor* Craft);

	// ---- Kokpit açılışı (gerçek şalter durumu okunur) ----
	struct FPowerStep { const TCHAR* SwitchId; const TCHAR* Title; const TCHAR* Where; };
	static const TArray<FPowerStep>& PowerSteps();
	/** Aracın listesinde olmayan (sonradan takılan) şalterleri de bulur. */
	static class ABaseCockpitSwitch* FindSwitch(const ASpacecraftActor* Craft, FName Id);
	/** Şalterleri kapatır ve açılış listesini başlatır (karanlık kabin, sefer hazırlığı). */
	void BeginPowerUp(ASpacecraftActor* InCraft);
	bool IsPowerUpActive() const { return PowerStep >= 0; }
	int32 GetPowerStep() const { return PowerStep; }
	/** Son adım: PRO. Listenin sonunda değilse false. */
	bool ConfirmPowerUp();

	/** Sonuçtan çıkılırken: zincir Dünya'ya dönüşle sürüyorsa başlatır ve true döner. */
	bool TryContinueHome();
	bool WillContinueHome() const;
	void OnReturnResult(const FA9FlightLogEntry& Entry, bool bRecovered, bool bFilm = true);
	/** Dünya'ya dönüş giriş açısı (görev ya da Advanced dağılımı). */
	float GetEntryAngle(float Nominal) const;

	// ---- İniş hedefi ----
	bool HasPad() const { return bPad; }
	FVector GetPadLocation() const { return PadLocation; }
	/** Hedefe uzaklık (m); ileri / sağ araç yönüne göre. */
	bool GetPadOffset(float& OutForwardM, float& OutRightM, float& OutDistanceM) const;

	// ---- Sonuç ----
	FString GetResultText() const;
	bool HasDebrief() const { return Debrief.Num() > 0; }
	/** Menüde bir kez gösterilir: etiket + değer. */
	const TArray<TPair<FString, FString>>& GetDebrief() const { return Debrief; }
	void ClearDebrief() { Debrief.Reset(); }

	// ---- Saf hesaplar (test edilebilir) ----
	static FA9Score ScoreLanding(const FA9FlightLogEntry& E, float PadDistanceM);
	static FA9Score ScoreReturn(const FA9FlightLogEntry& E, bool bRecovered);
	/** 0 yok, 1 Qualified, 2 Skilled, 3 Exceptional. */
	static int32 GradeOf(const FA9Score& S);
	static const TCHAR* GradeName(int32 Grade);
	static const TCHAR* RankName(int32 QualificationCount);
	/** Kimlik, ad, koşul. */
	struct FQualification { const TCHAR* Id; const TCHAR* Name; const TCHAR* How; };
	static const TArray<FQualification>& Qualifications();

	/** Tam seferin canlı kaydı. */
	FA9ExpeditionRecord& Expedition() { return ExpeditionRecord; }
	const FA9ExpeditionRecord& GetExpedition() const { return ExpeditionRecord; }
	/** Seferin tek bir bölümü (kariyer). Oyuncunun sefer kaydına dokunmaz. */
	bool IsSegment() const { return GetActive() && GetActive()->Start == EA9MissionStart::Segment; }
	bool IsFreeFlight() const { return GetActive() && GetActive()->bFree; }
	void OnSegmentResult(int32 Points, const TArray<TPair<FString, FString>>& Rows);

	// ---- Kariyer ----
	static const TArray<FA9CareerStep>& Career();
	/** Tamamlanan basamak sayısı; sıradaki basamak bu sıradadır. */
	static int32 CareerProgress();

	bool IsExpedition() const { return GetActive() && GetActive()->Start == EA9MissionStart::Expedition; }

	FString DebugState() const;

private:
	void PlacePad(ASpacecraftActor* Craft);
	void ClearPad();
	void Award(const TCHAR* Id);
	void CommitLunar();
	/** Uçan ekibin kaydı ve değerlendirmeye bir satır. */
	void CrewRow(const TCHAR* Title, int32 Points, bool bPassed, float Hours, const TArray<FA9CrewTask>& Tasks);
	void CheckCareer();

	int32 Active = 0;
	FA9ExpeditionRecord ExpeditionRecord;
	bool bPad = false;
	FVector PadLocation = FVector::ZeroVector;
	TArray<TWeakObjectPtr<AStaticMeshActor>> PadActors;
	TWeakObjectPtr<ASpacecraftActor> Craft;
	bool bFaultPending = false;
	int32 PowerStep = -1;
	float PowerTime = 0.f;
	void TickPowerUp(float Dt);
	bool IsPowerStepDone(int32 Step) const;

	FA9Score Lunar;
	FA9Score Home;
	float PadDistance = -1.f;
	float LastFuel = 0.f;
	float FreeFuelKg = 0.f;
	float FreeClock = 0.f;
	bool bLunarPending = false;
	float PendingTime = 0.f;
	TArray<FString> NewAwards;
	TArray<TPair<FString, FString>> Debrief;
};
