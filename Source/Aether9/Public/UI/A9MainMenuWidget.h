// A9MainMenuWidget.h
// Ana menü (UMG, tamamen C++ ile kurulur; tasarımcı varlığı gerekmez). Sol üstte yay + yıldız parlaması
// ve geniş aralıklı AETHER9 logosu, sol hizalı menü yığını (CONTINUE / NEW GAME / SETTINGS / CREDITS / QUIT),
// seçili satırda sağa doğru sönen kum/altın çubuk ve ▶ işareti, sol altta sürüm yazısı.
// Klavye, gamepad ve fare ile gezilir; eylemler UA9MenuSubsystem'e iletilir.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "A9MainMenuWidget.generated.h"

class UBorder;
class UImage;
class USizeBox;
class UTextBlock;
class UTexture2D;
class UVerticalBox;
class UA9MenuSubsystem;

UENUM(BlueprintType)
enum class EA9MenuPanel : uint8
{
	Main,
	Settings,
	Credits,
	Controls
};

USTRUCT()
struct FA9MenuRow
{
	GENERATED_BODY()

	UPROPERTY() TObjectPtr<USizeBox> Box;
	UPROPERTY() TObjectPtr<UImage> Bar;
	UPROPERTY() TObjectPtr<UImage> Arrow;
	UPROPERTY() TObjectPtr<UImage> Divider;
	UPROPERTY() TObjectPtr<UTextBlock> Label;
	bool bEnabled = true;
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

	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void ActivateSelected();

	/** Ayarlar panelinde değeri değiştirir (-1 / +1). */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void AdjustSetting(int32 Direction);

	UFUNCTION(BlueprintCallable, Category = "Aether9|Menu")
	void Back();

	UFUNCTION(BlueprintPure, Category = "Aether9|Menu")
	int32 GetSelectedIndex() const;

	UFUNCTION(BlueprintPure, Category = "Aether9|Menu")
	EA9MenuPanel GetPanel() const { return Panel; }

	/** Test: "panel=Main sec=1 satir=NEW GAME devam=0 ..." */
	UFUNCTION(BlueprintPure, Category = "Aether9|Menu")
	FString GetDebugState() const;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;
	virtual FReply NativeOnMouseMove(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;

private:
	void BuildTree();
	FA9MenuRow MakeRow(UVerticalBox* Parent, const FString& Text, float Width, float Height, float Gap);
	UBorder* MakePanel(const FString& Title, UVerticalBox*& OutBody);
	void Refresh();
	void RefreshSettingsLabels();
	void OpenPanel(EA9MenuPanel NewPanel);
	TArray<FA9MenuRow>& ActiveRows();
	const TArray<FA9MenuRow>& ActiveRows() const;
	int32& ActiveIndexRef();
	int32 HitRow(const FPointerEvent& InMouseEvent) const;
	UTexture2D* Tex(const TCHAR* Name) const;
	FSlateFontInfo Font(int32 Size, const TCHAR* Face, int32 Spacing) const;

	UPROPERTY(Transient) TArray<FA9MenuRow> MainRows;
	UPROPERTY(Transient) TArray<FA9MenuRow> SettingsRows;
	UPROPERTY(Transient) TArray<FA9MenuRow> CreditsRows;
	UPROPERTY(Transient) TArray<FA9MenuRow> ControlsRows;
	UPROPERTY(Transient) TObjectPtr<UBorder> SettingsPanel;
	UPROPERTY(Transient) TObjectPtr<UBorder> CreditsPanel;
	UPROPERTY(Transient) TObjectPtr<UBorder> ControlsPanel;
	UPROPERTY(Transient) TObjectPtr<UImage> Scanlines;
	UPROPERTY(Transient) TObjectPtr<UImage> StarFlare;

	TWeakObjectPtr<UA9MenuSubsystem> Owner;
	EA9MenuPanel Panel = EA9MenuPanel::Main;
	int32 MainIndex = 0;
	int32 SettingsIndex = 0;
	int32 CreditsIndex = 0;
	int32 ControlsIndex = 0;
	float Time = 0.f;
	FVector2D LastMousePos = FVector2D(-1.f, -1.f);
};
