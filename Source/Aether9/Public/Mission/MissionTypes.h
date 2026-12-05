// MissionTypes.h
// Görev sistemi için ortak tipler: teknoloji seviyesi, görev adımı (tetikleyici + eylemler).
// Adımlar UMissionDataAsset içinde veri olarak tutulur; UMissionDirectorSubsystem sırayla işler.

#pragma once

#include "CoreMinimal.h"
#include "MissionTypes.generated.h"

/** Kokpitin dönemi. Blueprint'ler hangi panellerin ve ekranların var olacağına buna göre karar verir. */
UENUM(BlueprintType)
enum class ECockpitTechLevel : uint8
{
	/** 1957: vakum tüpleri, yalnızca analog ibreler, bilgisayar yok. */
	VacuumTube      UMETA(DisplayName = "1957 - Vacuum Tube"),
	/** 1969: transistör, yeşil fosfor CRT, DSKY. */
	Transistor      UMETA(DisplayName = "1969 - Transistor"),
	/** 1988: mikroişlemci, amber CRT, kaset veri. */
	Microprocessor  UMETA(DisplayName = "1988 - Microprocessor"),
	/** 2029: cam kokpit (yine de fiziksel yedek şalterlerle). */
	GlassCockpit    UMETA(DisplayName = "2029 - Glass Cockpit")
};

/** Bir adımın ilerlemesi için beklenen koşul. */
UENUM(BlueprintType)
enum class EMissionTrigger : uint8
{
	/** Hemen. */
	Immediate,
	/** Adım başladıktan TriggerValue saniye sonra. */
	StepTime,
	/** Görev saati TriggerValue saniyeyi geçince. */
	MissionTime,
	/** Yüzeye mesafe TriggerValue metrenin altına inince. */
	AltitudeBelow,
	/** Düşey hız TriggerValue m/s'nin altına inince (ör. -8 = 8 m/s'den hızlı alçalma). */
	VerticalSpeedBelow,
	/** Referans itkide kalan yakıt TriggerValue saniyenin altına inince. */
	FuelSecondsBelow,
	/** TriggerName kimlikli şalter açık (konum > 0). */
	SwitchOn,
	/** TriggerName kimlikli şalter kapalı (konum 0). */
	SwitchOff,
	/** TriggerName kimlikli şalter/kadran TriggerValue konumunda. */
	SwitchPositionEquals,
	/** Güdüm bilgisayarı programı TriggerValue. */
	ProgramEquals,
	/** TriggerName uyarısı yanık. */
	WarningActive,
	/** TriggerName uyarısı sönük. */
	WarningCleared,
	/** Araç yüzeye değdi. */
	Touchdown,
	/** DSKY'de PRO tuşuna basıldı. */
	ProceedPressed,
	/** Telsiz kuyruğu boşaldı (konuşma bitti). */
	RadioIdle,
	/** Blueprint'ten Notify Event (TriggerName) çağrıldı. */
	NamedEvent
};

UENUM(BlueprintType)
enum class EMissionActionType : uint8
{
	/** Name = telsiz satırı (DataTable satır adı). */
	PlayRadioLine,
	/** Value = alarm kodu (ör. 1202). */
	TriggerProgramAlarm,
	/** Value = RCS grubu (1..4): grup donar / sızdırır. */
	FailRCSQuad,
	/** Value = RCS grubu (1..4): arıza giderilir. */
	RestoreRCSQuad,
	/** Name = şalter kimliği: kilitle. */
	LockSwitch,
	/** Name = şalter kimliği: kilidi aç. */
	UnlockSwitch,
	/** Name = gövde kamerası kimliği. */
	ShowHullCamera,
	ReturnToCockpit,
	/** Name = uyarı kimliği. */
	SetWarning,
	/** Name = uyarı kimliği. */
	ClearWarning,
	/** Name = olay adı: On Mission Event yayınlanır (ses, efekt, Sequencer için). */
	BroadcastEvent,
	/** Görevin Time Jump Target'ına geç (karart, kaydet, sonraki dönem). */
	StartTimeJump,
	CompleteMission
};

USTRUCT(BlueprintType)
struct FMissionAction
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission")
	EMissionActionType Type = EMissionActionType::BroadcastEvent;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission")
	FName Name = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission")
	float Value = 0.f;

	/** Adım tetiklendikten kaç saniye sonra çalışsın. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission", meta = (ClampMin = "0.0"))
	float Delay = 0.f;
};

USTRUCT(BlueprintType)
struct FMissionStep
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission")
	FName StepId = NAME_None;

	/** Tasarımcı notu; oyunda gösterilmez. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission")
	FString Note;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission")
	EMissionTrigger Trigger = EMissionTrigger::Immediate;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission")
	FName TriggerName = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission")
	float TriggerValue = 0.f;

	/**
	 * > 0 ise: koşul bu kadar saniyede gerçekleşmezse adım yine de tetiklenir.
	 * Senaryonun oyuncu yüzünden kilitlenmesini önler.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission", meta = (ClampMin = "0.0"))
	float TimeoutSeconds = 0.f;

	/** Koşul gerçekleşince çalışacak eylemler. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mission")
	TArray<FMissionAction> Actions;
};
