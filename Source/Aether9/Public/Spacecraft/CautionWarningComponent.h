// CautionWarningComponent.h
// Uyarı ve ikaz mantığı (Caution & Warning). Tüm kaynaklardan gelen uyarıları toplar,
// MASTER ALARM mandalını yönetir ve uyarı paneline yayınlar.
//
// Kaynaklar:
//   - ShipSystemsComponent   : LOW_FUEL, RCS_PRESS_LOW, BATT_LOW, O2_LOW, HULL_TEMP
//   - Telemetri              : GIMBAL_LOCK (aşırı yatış)
//   - GuidanceComputer       : PROG_ALARM (1202 vb.)
//   - SpacecraftActor        : CONTACT (yüzeye temas)
//
// MASTER ALARM: kritik bir uyarı yeni yandığında mandallanır; üzerine fiziksel olarak
// basılana (MasterAlarm şalteri) kadar yanıp söner ve tek tonlu bip sesi verir.
// Susturmak arızayı gidermez: ilgili uyarı kutucuğu yanmaya devam eder.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h" // FSpacecraftTelemetry (UFUNCTION parametresi)
#include "CautionWarningComponent.generated.h"

class ABaseCockpitSwitch;
class UAudioComponent;
class UGuidanceComputerComponent;
class UShipSystemsComponent;
class USoundBase;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnAnnunciatorChanged, FName, WarningId, bool, bLit);

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API UCautionWarningComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UCautionWarningComponent();

	/** Bir uyarıyı yakar / söndürür. Sekanslar da kullanabilir. */
	UFUNCTION(BlueprintCallable, Category = "Caution Warning")
	void SetWarning(FName WarningId, bool bActive);

	UFUNCTION(BlueprintPure, Category = "Caution Warning")
	bool IsWarningActive(FName WarningId) const { return ActiveWarnings.Contains(WarningId); }

	UFUNCTION(BlueprintPure, Category = "Caution Warning")
	bool IsMasterAlarmActive() const { return bMasterAlarm; }

	/** MASTER ALARM'ı susturur (butona basılmış gibi). */
	UFUNCTION(BlueprintCallable, Category = "Caution Warning")
	void AcknowledgeMasterAlarm();

	/** MasterAlarm şalterini dinlemeye alır; diğer şalterler yok sayılır. */
	UFUNCTION(BlueprintCallable, Category = "Caution Warning")
	void RegisterSwitch(ABaseCockpitSwitch* Switch);

	/** Yanan uyarıların listesi (panel açılışta mevcut durumu okur). */
	UFUNCTION(BlueprintPure, Category = "Caution Warning")
	TArray<FName> GetActiveWarnings() const { return ActiveWarnings.Array(); }

	/** Her kutucuk değişiminde (MASTER_ALARM dahil). */
	UPROPERTY(BlueprintAssignable, Category = "Caution Warning")
	FOnAnnunciatorChanged OnAnnunciatorChanged;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Caution Warning")
	FName MasterAlarmSwitchId = TEXT("MasterAlarm");

	/** MASTER ALARM'ı TETİKLEMEYEN uyarılar (bilgi ışıkları). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Caution Warning")
	TSet<FName> NonCriticalWarnings;

	/** Dikeyden sapma bu açıyı geçince GIMBAL LOCK yanar (derece). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Caution Warning", meta = (ClampMin = "10.0", ClampMax = "89.0"))
	float GimbalLockTiltDeg = 70.f;

	/** Uyarının sönmesi için açının bu kadar altına inmesi gerekir (titreşimi önler). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Caution Warning", meta = (ClampMin = "0.0", ClampMax = "30.0"))
	float GimbalLockHysteresisDeg = 5.f;

	/** Döngülü, tek tonlu bip. Bara A enerjisizken susar. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Caution Warning|Audio")
	TObjectPtr<USoundBase> MasterAlarmSound;

private:
	UFUNCTION()
	void HandleSystemsWarning(FName WarningId, bool bActive);

	UFUNCTION()
	void HandleTelemetry(const FSpacecraftTelemetry& Telemetry);

	UFUNCTION()
	void HandleProgramAlarm(int32 AlarmCode, bool bActive);

	UFUNCTION()
	void HandlePowerChanged(bool bPowered);

	UFUNCTION()
	void HandleSwitchChanged(ABaseCockpitSwitch* Switch, int32 NewPosition, float NormalizedValue);

	void SetMasterAlarm(bool bActive);
	void UpdateAlarmTone();

	UPROPERTY(Transient)
	TObjectPtr<UShipSystemsComponent> Systems;

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> AlarmAudio;

	TSet<FName> ActiveWarnings;
	bool bMasterAlarm = false;
};
