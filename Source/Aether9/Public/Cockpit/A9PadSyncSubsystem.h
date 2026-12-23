// A9PadSyncSubsystem.h
// KUMANDA <-> FIZIKSEL KOKPIT ESLEMESI (PadSync). Tek, ayri bir dunya alt sistemi: kapatmak icin  a9.PadSync 0.
//
// Ucus modu:
//   Sol cubuk / X / B  -> ACA el kumandasi (CDR) egilir / burulur (pilotun girdisiyle ayni anda; klavye W/S/A/D/Q/E de ayni)
//   RT / LT            -> TTCA gaz kolu (CDR): durus acisi GERCEK gaz kolu degerini, ek sapma tetik basincini izler
//   A                  -> MASTER ALARM basmali butonu (CDR) iner, alarm susar
//   D-pad sol / sag    -> DSKY RSET / PRO tusu fiziksel olarak basilir
//   View (Back)        -> DSKY okuma sayfasi: V16 N60 > N61 > N67, tuslar sirayla fiziksel basilir
// Panel modu:
//   Sol cubuk          -> odak, o yondeki en yakin salter / tusa atlar
//   X                  -> odaktaki salterin emniyet kapagi ac / kapa
//   RT (analog)        -> odaktaki basmali tus tetik basinciyla kismen iner (gercek basis esikte)
//
// Geometri, malzeme, harita ve girdi varliklari (IMC / IA) DEGISMEZ: parcalar calisma aninda mesh adindan bulunur,
// yalniz goreli donus / konumlari oynatilir. Ekrana yazi / ipucu cizilmez (sifir yapay UI kurali).

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9PadSyncSubsystem.generated.h"

class AAstronautPawn;
class ASpacecraftActor;
class ABaseCockpitSwitch;
class APlayerController;
class USceneComponent;
class USoundBase;

UCLASS()
class AETHER9_API UA9PadSyncSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9PadSyncSubsystem, STATGROUP_Tickables); }
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override
	{
		return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
	}

	/** Test / dogrulama: tek satir durum (acilar derece, derinlik cm). */
	UFUNCTION(BlueprintPure, Category = "Aether9|PadSync")
	FString GetDebugState() const;

	// ---- Ayarlar ----
	float AcaTiltDeg = 14.f;        // sol cubuk tam -> el kumandasi egimi
	float AcaTwistDeg = 12.f;       // X / B -> burulma
	float AcaInterpSpeed = 18.f;
	float ThrottleTravelDeg = 16.f; // gaz 0..1 -> -16..+16 derece
	float ThrottlePressDeg = 5.f;   // tetik basinci ek sapmasi (RT - LT)
	float ThrottleInterpSpeed = 22.f;
	float AlarmDepthCm = 0.35f;
	float AlarmPressTime = 0.06f;
	float MinPressTime = 0.14f;     // kisa dokunusta da tus / buton tam inip geri gelsin
	float JumpThreshold = 0.6f;
	float JumpRepeat = 0.30f;
	float MacroKeyDown = 0.11f;
	float MacroKeyGap = 0.08f;

private:
	bool Resolve(AAstronautPawn* Pawn);
	void UpdateHandControllers(float Dt, const AAstronautPawn* Pawn);
	void UpdateFlightButtons(float Dt, APlayerController* PC, AAstronautPawn* Pawn);
	void UpdatePanel(float Dt, APlayerController* PC, AAstronautPawn* Pawn);
	void UpdateMacro(float Dt, AAstronautPawn* Pawn);
	void PressKey(int32 Slot, FName SwitchId, AAstronautPawn* Pawn);
	void ReleaseKey(int32 Slot, AAstronautPawn* Pawn);
	void ReleaseAll(AAstronautPawn* Pawn);
	void JumpFocus(AAstronautPawn* Pawn, const FVector2D& Dir);
	void Rumble(APlayerController* PC, float Intensity, float Duration) const;
	static FVector SwitchAimPoint(const ABaseCockpitSwitch* Sw);

	TWeakObjectPtr<ASpacecraftActor> Craft;
	TWeakObjectPtr<USceneComponent> AcaComp;
	TWeakObjectPtr<USceneComponent> ThrottleComp;
	TWeakObjectPtr<USceneComponent> AlarmComp;
	FQuat AcaBaseRot = FQuat::Identity;
	FQuat ThrottleBaseRot = FQuat::Identity;
	FVector AlarmBaseLoc = FVector::ZeroVector;
	bool bResolved = false;
	float ResolveRetry = 0.f;

	// el kumandasi / gaz kolu / alarm butonu anlik degerleri
	FVector AcaCur = FVector::ZeroVector; // X = pitch, Y = roll, Z = twist (derece)
	float ThrottleCurDeg = 0.f;
	float AlarmAlpha = 0.f;
	bool bAlarmHeld = false;
	float AlarmMinHold = 0.f;
	float KeyMinHold[2] = { 0.f, 0.f };
	int32 NumAlarmReleases = 0;
	bool bFlightArmed = false;      // A / D-pad: menu ya da panelden donuste tus birakilana kadar yok say

	TMap<int32, TWeakObjectPtr<ABaseCockpitSwitch>> HeldKeys; // 0 RSET, 1 PRO, 2 makro
	TArray<FName> MacroQueue;
	int32 MacroPage = -1;
	float MacroTimer = 0.f;
	bool bMacroKeyDown = false;

	float ViewDown = 0.f;
	float JumpCooldown = 0.f;
	bool bJumpArmed = true;
	TWeakObjectPtr<ABaseCockpitSwitch> PreviewSwitch;
	TWeakObjectPtr<const ABaseCockpitSwitch> JumpTarget; // kamera bas eksenine gore one kayik: nisan birkac karede yakinsar
	int32 JumpFrames = 0;

	UPROPERTY(Transient)
	TObjectPtr<USoundBase> ClickSound;

	// sayaclar (test)
	int32 NumAlarmPresses = 0;
	int32 NumAlarmAcks = 0;
	int32 NumRset = 0;
	int32 NumPro = 0;
	int32 NumMacros = 0;
	int32 NumJumps = 0;
	int32 NumGuard = 0;
	float LastPreview = 0.f;
	FName LastJumpId = NAME_None;
};
