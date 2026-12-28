// A9MainMenuWidget.h
// Sinematik ana menü (UMG, tamamen C++ ile kurulur). Katmanlar: dev Ay plakası + ayrı sürüklenen komuta modülü +
// yıldız uzantısı (21:9) + tek ucuz CRT/film greni malzemesi; üstünde SafeZone içinde sol-alt ızgara.
// Klavye, gamepad ve fare aynı tek seçimi yönetir; eylemler UA9MenuSubsystem'e iletilir.
//
//   Play Game      -> Continue / New Mission
//   Options        -> Video / Audio / Controls / Flight / Credits
//   Mission Select -> Lunar Descent / Final Approach
//   Flight Records -> Aether9_FlightLog kayıtları
//   Exit Program

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "A9MainMenuWidget.generated.h"

class UCanvasPanel;
class UCanvasPanelSlot;
class UImage;
class UBorder;
class UMaterialInstanceDynamic;
class USizeBox;
class UTextBlock;
class UTexture2D;
class UVerticalBox;
class UA9MenuSubsystem;
class UA9ArchiveWidget;
class UA9CodexWidget;
class UA9LetterWidget;
class UA9CareerWidget;
class UA9CrewWidget;
struct FStandaloneCompositeFont;

UENUM(BlueprintType)
enum class EA9MenuPanel : uint8
{
	Main,
	Settings,
	Credits,
	Controls,
	Play,
	Choose,
	Missions,
	Records,
	Letters,
	Personnel,
	Codex,
	Library,
	Crew,
	Join,
	Gamepad,
	Talk,
	Subtitles,
	Video,
	Audio,
	Flight,
	Helmet,
	Cameras,
	Display,
	Challenges,
	Briefing,
	Debrief,
	Qualifications,
	Films,
	Archive,
	Career,
	Statistics,
	LunarLog,
	Signals,
	Campaigns,
	Campaign,
	CampaignName,
	CampaignDelete
};

enum class EA9MenuItem : uint8
{
	Info,
	// Ana
	Play, Options, Missions, Records, WatchIntro, Films, Film, Archive, Photo, Exit, Letters, Letter, Personnel, Codex, Library, Crew, NextStep, School,
	// Play Game
	Choose, Continue, ShowHints, NewMission, Expedition, ContinueExpedition,
	// Mission Select
	Mission, Challenges, Begin, Qualifications, Career, CareerStep, Statistics, LunarLog, Signals, Site, Moonbase,
	// Options
	Video, Audio, Controls, Flight, Credits, Helmet, Display,
	// Değerler
	Quality, Resolution, WindowMode, FrameLimit, Volume, FlightModel, Guide, Device, Captions, InvertPitch, LookSpeed,
	Cameras, CameraKey, CameraPad, CameraSpeed, CameraDistance, CameraBlend, WindowSight, MotionBlur,
	HelmetOn, Reflections, HelmetEffects, AntiAliasing, Textures, Shadows, Effects, PostProcess, VSync, Upscaler, Cinematics,
	RadioLevel, MusicLevel, AmbientLevel, CommLevel, BreathLevel, MissionMusic, RadioEra, RadioDuck, SoundOut, AlarmLevel, SoundRange,
	Gamepad, PadCalibrate,
	Language, SubtitleLanguage,
	TalkPage, TalkMic, TalkDevice, TalkAsk, TalkAnswer, TalkText, TalkVoice, TalkSpeed,   // sıra A9Talk::SettingLabel ile aynı
	SubPage, SubSize, SubBack, SubColor, SubContrast, SubNames, SubHues, SubArrow,   // sıra A9Subs::SettingLabel ile aynı
	PadNames, PadRumble, PadSwap, PadInner, PadOuter, PadFlightCurve, PadLookCurve, PadLookX, PadLookY, PadInvertY, PadInvertX, PadSmooth, PadTrigLow, PadTrigHigh, FlightControl, Thruster, PadMotor, PadRoad, PadTrigger,   // sıra A9Gamepad::Settings ile aynı
	// Kariyer kayıtları
	Campaigns, Slot, SlotLoad, SlotNew, SlotSave, SlotName, SlotPick, SlotCopy, SlotDelete, SlotDeleteYes, SlotUndo, SlotAside, SlotBack
};

enum class EA9MenuRowKind : uint8 { Action, Stepper, Slider, Info };

USTRUCT()
struct FA9MenuRow
{
	GENERATED_BODY()

	UPROPERTY() TObjectPtr<USizeBox> Box;
	UPROPERTY() TObjectPtr<UImage> Bar;
	UPROPERTY() TObjectPtr<UTextBlock> Label;
	UPROPERTY() TObjectPtr<UTextBlock> Value;
	UPROPERTY() TObjectPtr<UTextBlock> ArrowL;
	UPROPERTY() TObjectPtr<UTextBlock> ArrowR;
	UPROPERTY() TObjectPtr<USizeBox> Track;
	UPROPERTY() TObjectPtr<USizeBox> Fill;
	EA9MenuItem Item = EA9MenuItem::Info;
	EA9MenuRowKind Kind = EA9MenuRowKind::Action;
	FString Description;
	FString Key;        // İngilizce adı
	int32 Param = -1;   // görev sırası
	bool bEnabled = true;

	bool IsSelectable() const { return bEnabled && Kind != EA9MenuRowKind::Info; }
};

UCLASS()
class AETHER9_API UA9MainMenuWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetOwnerSubsystem(UA9MenuSubsystem* InOwner) { Owner = InOwner; }

	/** Menü her açıldığında: ana panel, CONTINUE kullanılabilir mi? */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void ResetState(bool bContinueEnabled);

	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void MoveSelection(int32 Direction);

	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void SelectIndex(int32 Index);

	void ActivateSelected();
	/** Test: adı bununla başlayan satırı seçer ve açar. */
	bool OpenByName(const FString& Start);

	/** Seçili değeri değiştirir (-1 / +1). */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void AdjustSetting(int32 Direction);

	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void Back();

	UFUNCTION(BlueprintPure, Category = "Aether9|Menu")
	int32 GetSelectedIndex() const { return Index; }

	UFUNCTION(BlueprintPure, Category = "Aether9|Menu")
	EA9MenuPanel GetPanel() const { return Panel; }

	/** Test: "panel=Main sec=0 satir=Play Game deger= aygit=klavye" */
	UFUNCTION(BlueprintPure, Category = "Aether9|Menu")
	FString GetDebugState() const;
	/** Test: görev brifingini açar. */
	void ShowBriefing(int32 MissionIndex);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;
	virtual FReply NativeOnKeyChar(const FGeometry& InGeometry, const FCharacterEvent& InCharEvent) override;
	virtual FReply NativeOnMouseWheel(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual FReply NativeOnMouseMove(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual FReply NativeOnMouseButtonUp(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;

private:
	void BuildTree();
	void BuildRows();
	void CloseLetter();
	void AddRow(EA9MenuItem Item, EA9MenuRowKind Kind, const FString& Label, const FString& Description, bool bEnabled = true, const FString& Value = FString());
	void OpenPanel(EA9MenuPanel NewPanel);
	void AddMissionRow(int32 MissionIndex);
	EA9MenuPanel ParentPanel() const;
	int32 BriefIndex = 0;
	/** Brifing kariyerden açıldıysa basamak sırası. */
	int32 CareerIndex = -1;
	void Refresh();
	void RefreshValues();
	void RefreshPrompt();
	void SetGamepad(bool bInGamepad);
	void RunAfterFade(TFunction<void()> Action);
	void SetVolumeFromMouse(const FPointerEvent& InMouseEvent);
	void UpdateBackground(const FGeometry& MyGeometry);
	void UpdateInset(float Dt);
	// ---- Kariyer kayıtları ----
	struct FSlotCard { int32 State = 0; bool bPrevious = false; FString Name; TArray<TPair<FString, FString>> Lines; };
	void ReadSlots();
	void BuildCampaignRows();
	/** Başvuru formu bitti mi: ilk güne ya da görev seçimine geç. */
	void AfterForm();
	void RefreshCard();
	bool ActivateCampaign(EA9MenuItem Item);
	TArray<FSlotCard> Cards;
	int32 SlotNo = 1;
	int32 CardShown = -1;
	FString Typed;
	FString SlotNote;
	UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> CardPictures;
	UPROPERTY(Transient) TObjectPtr<UBorder> CardFrame;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> CardStack;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LoadText;
	int32 HitRow(const FPointerEvent& InMouseEvent) const;
	FString ValueFor(EA9MenuItem Item) const;
	UTexture2D* Tex(const TCHAR* Name) const;
	FSlateFontInfo Font(float Size, bool bMedium = false, int32 Spacing = 0) const;
	UTextBlock* MakeText(const FString& Text, const FSlateFontInfo& InFont, const FLinearColor& Color);
	UImage* MakeBlock(const FLinearColor& Color);

	// ---- Arka plan ----
	UPROPERTY(Transient) TObjectPtr<UImage> Moon;
	UPROPERTY(Transient) TObjectPtr<UImage> Module;
	UPROPERTY(Transient) TObjectPtr<UImage> Stars;
	UPROPERTY(Transient) TObjectPtr<UImage> Dim;
	UPROPERTY(Transient) TObjectPtr<UImage> Crt;
	UPROPERTY(Transient) TObjectPtr<UImage> BlackOut;
	/** Tarih arşivi terminali: Archive panelinde menünün üstünü kaplar. */
	UPROPERTY(Transient) TObjectPtr<UA9ArchiveWidget> Archive;
	UPROPERTY(Transient) TObjectPtr<UA9CodexWidget> Codex;
	/** Bir kez kurulan yazılar: dil değişince yeniden çevrilir. */
	TArray<TPair<TWeakObjectPtr<UTextBlock>, FString>> Standing;
	UTextBlock* Fix(UTextBlock* T, const TCHAR* English);
	UPROPERTY(Transient) TObjectPtr<UA9LetterWidget> Letter;
	UPROPERTY(Transient) TObjectPtr<UA9CareerWidget> Personnel;
	UPROPERTY(Transient) TObjectPtr<UA9CrewWidget> CrewCenter;
	/** Brifing ve arşivde sessiz klip kutusu. */
	UPROPERTY(Transient) TObjectPtr<UBorder> InsetFrame;
	UPROPERTY(Transient) TObjectPtr<UImage> InsetImage;
	int32 InsetWant = 0;
	float InsetHold = 0.f;
	float InsetAlpha = 0.f;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> CrtMID;
	// ---- İçerik ----
	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> Content;
	UPROPERTY(Transient) TObjectPtr<UWidget> TitleBlock;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> RowStack;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Header;
	UPROPERTY(Transient) TObjectPtr<UImage> Divider;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> DescriptionText;
	UPROPERTY(Transient) TObjectPtr<UWidget> PromptBox;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> PromptGlyph;
	UPROPERTY(Transient) TArray<FA9MenuRow> Rows;

	TSharedPtr<FStandaloneCompositeFont> MenuFont;
	TWeakObjectPtr<UA9MenuSubsystem> Owner;
	EA9MenuPanel Panel = EA9MenuPanel::Main;
	TMap<uint8, int32> LastIndex;
	int32 Index = 0;
	bool bContinue = false;
	bool bGamepad = false;
	bool bControlsGamepad = true;
	bool bDraggingVolume = false;
	float Time = 0.f;
	float PanelFade = 1.f;
	float BlackAlpha = 1.f;
	float BlackTarget = 0.f;
	float BlackSpeed = 1.f;
	float DimAlpha = 0.f;
	float FlickerAt = 7.f;
	TFunction<void()> PendingAction;
	FVector2D LastMousePos = FVector2D(-1.f, -1.f);
};
