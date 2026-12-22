// A9MainMenuWidget.cpp

#include "UI/A9MainMenuWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/Font.h"
#include "Engine/Texture2D.h"
#include "InputCoreTypes.h"
#include "UI/A9MenuSubsystem.h"

namespace
{
	const TCHAR* UIRoot = TEXT("/Game/_Project/UI/Menu/");
	const FLinearColor ColText(0.86f, 0.82f, 0.74f, 1.f);        // sıcak kırık beyaz
	const FLinearColor ColTextSel(0.075f, 0.062f, 0.045f, 1.f);  // altın çubuk üstünde koyu
	const FLinearColor ColDim(0.55f, 0.50f, 0.42f, 1.f);         // sürüm / ikincil yazı
	const TCHAR* MainLabels[] = { TEXT("CONTINUE"), TEXT("NEW GAME"), TEXT("SETTINGS"), TEXT("CONTROLS"), TEXT("CREDITS"), TEXT("QUIT") };

	bool IsKey(const FKey& K, std::initializer_list<FKey> Keys)
	{
		for (const FKey& X : Keys) { if (K == X) { return true; } }
		return false;
	}
}

UTexture2D* UA9MainMenuWidget::Tex(const TCHAR* Name) const
{
	const FString Path = FString::Printf(TEXT("%s%s.%s"), UIRoot, Name, Name);
	return LoadObject<UTexture2D>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
}

FSlateFontInfo UA9MainMenuWidget::Font(int32 Size, const TCHAR* Face, int32 Spacing) const
{
	UObject* FontObj = LoadObject<UObject>(nullptr, TEXT("/Engine/EngineFonts/Roboto.Roboto"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	FSlateFontInfo Info(FontObj, Size, FName(Face));
	Info.LetterSpacing = Spacing;
	return Info;
}

TSharedRef<SWidget> UA9MainMenuWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		BuildTree();
	}
	return Super::RebuildWidget();
}

// ---------------------------------------------------------------------------
// Ağaç kurulumu (1920x1080 tasarım ölçeği; UMG DPI ölçeği diğer çözünürlüklere uyarlar)
// ---------------------------------------------------------------------------

void UA9MainMenuWidget::BuildTree()
{
	UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Kok"));
	WidgetTree->RootWidget = Root;

	auto AddFull = [&](UWidget* W)
	{
		UCanvasPanelSlot* S = Root->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
		S->SetOffsets(FMargin(0.f));
		return S;
	};
	auto AddAt = [&](UWidget* W, FVector2D Pos, FVector2D Size, bool bAutoSize = false)
	{
		UCanvasPanelSlot* S = Root->AddChildToCanvas(W);
		S->SetPosition(Pos);
		S->SetSize(Size);
		S->SetAutoSize(bAutoSize);
		return S;
	};
	auto MakeImage = [&](const TCHAR* TexName, const TCHAR* Name)
	{
		UImage* I = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), FName(Name));
		if (UTexture2D* T = Tex(TexName)) { I->SetBrushFromTexture(T, false); }
		I->SetVisibility(ESlateVisibility::HitTestInvisible);
		return I;
	};

	// ---- Okunabilirlik: sol taraf ve kenarlar kararır (ucuz, tek doku) ----
	AddFull(MakeImage(TEXT("T_A9_UI_Vinyet"), TEXT("Vinyet")));

	// ---- İnce CRT tarama çizgileri (döşenmiş 4 px doku, çok düşük opaklık) ----
	Scanlines = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Tarama"));
	if (UTexture2D* T = Tex(TEXT("T_A9_UI_Tarama")))
	{
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = FVector2D(4.f, 4.f);
		B.Tiling = ESlateBrushTileType::Both;
		Scanlines->SetBrush(B);
	}
	Scanlines->SetVisibility(ESlateVisibility::HitTestInvisible);
	Scanlines->SetRenderOpacity(0.06f);
	AddFull(Scanlines);

	// ---- Logo: yay + yıldız parlaması, geniş aralıklı yazı, ince çizgi ----
	AddAt(MakeImage(TEXT("T_A9_UI_Yay"), TEXT("LogoYay")), FVector2D(160.f, 178.f), FVector2D(480.f, 141.f));
	StarFlare = MakeImage(TEXT("T_A9_UI_Yildiz"), TEXT("LogoYildiz"));
	AddAt(StarFlare, FVector2D(400.f - 64.f, 206.f - 64.f), FVector2D(128.f, 128.f));

	UTextBlock* Title = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Baslik"));
	Title->SetText(FText::FromString(TEXT("AETHER9")));
	Title->SetFont(Font(52, TEXT("Light"), 760));
	Title->SetColorAndOpacity(FSlateColor(FLinearColor(0.93f, 0.90f, 0.83f, 1.f)));
	Title->SetShadowOffset(FVector2D(0.f, 0.f));
	AddAt(Title, FVector2D(160.f, 310.f), FVector2D(0.f, 0.f), true);

	AddAt(MakeImage(TEXT("T_A9_UI_Cizgi"), TEXT("LogoCizgi")), FVector2D(68.f, 399.f), FVector2D(650.f, 2.f));

	// ---- Menü yığını ----
	UVerticalBox* Stack = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("MenuYigini"));
	AddAt(Stack, FVector2D(145.f, 497.f), FVector2D(360.f, 384.f));
	for (const TCHAR* L : MainLabels)
	{
		MainRows.Add(MakeRow(Stack, L, 360.f, 50.f, 12.f));
	}

	// ---- Ayarlar paneli ----
	UVerticalBox* SetBody = nullptr;
	SettingsPanel = MakePanel(TEXT("SETTINGS"), SetBody);
	AddAt(SettingsPanel, FVector2D(760.f, 380.f), FVector2D(620.f, 492.f));
	for (int32 i = 0; i < 6; ++i)
	{
		SettingsRows.Add(MakeRow(SetBody, TEXT(""), 548.f, 46.f, 10.f));
	}

	// ---- Jenerik paneli ----
	UVerticalBox* CredBody = nullptr;
	CreditsPanel = MakePanel(TEXT("CREDITS"), CredBody);
	AddAt(CreditsPanel, FVector2D(760.f, 380.f), FVector2D(620.f, 470.f));
	UTextBlock* Cred = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("JenerikYazi"));
	Cred->SetText(FText::FromString(TEXT(
		"AETHER9  -  ALTERNATE SPACE HISTORY\n\n"
		"GAME DIRECTION & DESIGN  -  SefBlood\n"
		"SYSTEMS, TECH ART & AUDIO  -  built with Claude (Anthropic)\n"
		"ENGINE  -  Unreal Engine 5.8\n\n"
		"All agencies, emblems, call signs and markings\n"
		"in this game are fictional.")));
	Cred->SetFont(Font(13, TEXT("Regular"), 120));
	Cred->SetColorAndOpacity(FSlateColor(ColText));
	Cred->SetAutoWrapText(true);
	if (UVerticalBoxSlot* S = CredBody->AddChildToVerticalBox(Cred)) { S->SetPadding(FMargin(4.f, 4.f, 4.f, 22.f)); }
	CreditsRows.Add(MakeRow(CredBody, TEXT("BACK"), 548.f, 46.f, 0.f));

	// ---- Kontroller paneli (ekran ustu ipucu yok kurali: eslemeler yalniz burada, menude gosterilir) ----
	UVerticalBox* CtlBody = nullptr;
	ControlsPanel = MakePanel(TEXT("CONTROLS"), CtlBody);
	AddAt(ControlsPanel, FVector2D(760.f, 190.f), FVector2D(760.f, 720.f));
	UTextBlock* Ctl = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("KontrolYazi"));
	Ctl->SetText(FText::FromString(TEXT(
		"XBOX CONTROLLER  -  FLIGHT\n"
		"LEFT STICK  -  attitude hand controller (pitch / roll)\n"
		"X  /  B  -  hand controller twist (yaw left / right)\n"
		"RT  /  LT  -  throttle handle up / down (analog)\n"
		"A  -  MASTER ALARM push button\n"
		"D-PAD LEFT  /  RIGHT  -  DSKY RSET  /  PRO key\n"
		"VIEW  -  DSKY readout: N60 > N61 > N67\n"
		"RB (hold)  -  look at DSKY\n"
		"D-PAD UP  /  DOWN  -  hull camera  /  cockpit\n"
		"R3  -  recentre head          MENU  -  pause\n\n"
		"XBOX CONTROLLER  -  PANEL  (hold LB, or Y to lock)\n"
		"RIGHT STICK  -  look          LEFT STICK  -  jump to next control\n"
		"A  /  RT  -  flip switch  /  press key\n"
		"X  -  safety guard          D-PAD LEFT  /  RIGHT  -  turn knob\n"
		"LT  -  zoom\n\n"
		"KEYBOARD AND MOUSE\n"
		"W S A D  -  pitch / roll          Q  /  E  -  yaw\n"
		"SHIFT  /  CTRL  -  throttle          MOUSE  -  look\n"
		"SPACE (hold)  -  panel          TAB  -  lock panel\n"
		"LEFT CLICK  -  press          Z  -  zoom          F  -  DSKY\n"
		"R  -  silence alarm / DSKY RSET          ENTER  -  DSKY PRO\n"
		"V  /  B  -  hull camera  /  cockpit          C  -  recentre")));
	Ctl->SetFont(Font(12, TEXT("Regular"), 100));
	Ctl->SetColorAndOpacity(FSlateColor(ColText));
	Ctl->SetAutoWrapText(true);
	if (UVerticalBoxSlot* S2 = CtlBody->AddChildToVerticalBox(Ctl)) { S2->SetPadding(FMargin(4.f, 4.f, 4.f, 18.f)); }
	ControlsRows.Add(MakeRow(CtlBody, TEXT("BACK"), 548.f, 46.f, 0.f));

	// ---- Sol alt sürüm ----
	UTextBlock* Ver = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Surum"));
	Ver->SetText(FText::FromString(TEXT("/  AETHER9   DEMO 11")));
	Ver->SetFont(Font(10, TEXT("Regular"), 180));
	Ver->SetColorAndOpacity(FSlateColor(ColDim));
	UCanvasPanelSlot* VS = Root->AddChildToCanvas(Ver);
	VS->SetAnchors(FAnchors(0.f, 1.f, 0.f, 1.f));
	VS->SetAlignment(FVector2D(0.f, 1.f));
	VS->SetPosition(FVector2D(66.f, -68.f));
	VS->SetAutoSize(true);

	RefreshSettingsLabels();
	Refresh();
}

FA9MenuRow UA9MainMenuWidget::MakeRow(UVerticalBox* Parent, const FString& Text, float Width, float Height, float Gap)
{
	FA9MenuRow Row;
	Row.Box = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Row.Box->SetWidthOverride(Width);
	Row.Box->SetHeightOverride(Height);
	if (UVerticalBoxSlot* S = Parent->AddChildToVerticalBox(Row.Box)) { S->SetPadding(FMargin(0.f, 0.f, 0.f, Gap)); }

	UOverlay* Ov = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass());
	Row.Box->AddChild(Ov);

	Row.Bar = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
	if (UTexture2D* T = Tex(TEXT("T_A9_UI_SeciliBar"))) { Row.Bar->SetBrushFromTexture(T, false); }
	if (UOverlaySlot* S = Ov->AddChildToOverlay(Row.Bar))
	{
		S->SetHorizontalAlignment(HAlign_Fill);
		S->SetVerticalAlignment(VAlign_Fill);
	}

	Row.Divider = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
	if (UTexture2D* T = Tex(TEXT("T_A9_UI_Ayrac")))
	{
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = FVector2D(Width - 46.f - 20.f, 1.f);
		Row.Divider->SetBrush(B);
	}
	if (UOverlaySlot* S = Ov->AddChildToOverlay(Row.Divider))
	{
		S->SetHorizontalAlignment(HAlign_Left);
		S->SetVerticalAlignment(VAlign_Bottom);
		S->SetPadding(FMargin(40.f, 0.f, 0.f, -Gap * 0.5f));
	}

	UHorizontalBox* HB = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	if (UOverlaySlot* S = Ov->AddChildToOverlay(HB))
	{
		S->SetHorizontalAlignment(HAlign_Fill);
		S->SetVerticalAlignment(VAlign_Center);
	}

	Row.Arrow = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
	if (UTexture2D* T = Tex(TEXT("T_A9_UI_Ucgen")))
	{
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = FVector2D(11.f, 13.f);
		Row.Arrow->SetBrush(B);
	}
	if (UHorizontalBoxSlot* S = HB->AddChildToHorizontalBox(Row.Arrow))
	{
		S->SetPadding(FMargin(17.f, 0.f, 17.f, 0.f));
		S->SetVerticalAlignment(VAlign_Center);
	}

	Row.Label = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
	Row.Label->SetText(FText::FromString(Text));
	Row.Label->SetFont(Font(18, TEXT("Regular"), 220));
	if (UHorizontalBoxSlot* S = HB->AddChildToHorizontalBox(Row.Label))
	{
		S->SetVerticalAlignment(VAlign_Center);
	}
	return Row;
}

UBorder* UA9MainMenuWidget::MakePanel(const FString& Title, UVerticalBox*& OutBody)
{
	UBorder* P = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
	P->SetBrushColor(FLinearColor(0.012f, 0.011f, 0.010f, 0.80f));
	P->SetPadding(FMargin(36.f, 28.f, 36.f, 28.f));
	P->SetVisibility(ESlateVisibility::Collapsed);

	UVerticalBox* VB = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	P->SetContent(VB);

	UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
	T->SetText(FText::FromString(Title));
	T->SetFont(Font(22, TEXT("Light"), 520));
	T->SetColorAndOpacity(FSlateColor(FLinearColor(0.93f, 0.90f, 0.83f, 1.f)));
	VB->AddChildToVerticalBox(T);

	UImage* Line = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
	if (UTexture2D* Tx = Tex(TEXT("T_A9_UI_Cizgi")))
	{
		FSlateBrush B;
		B.SetResourceObject(Tx);
		B.ImageSize = FVector2D(548.f, 2.f);
		Line->SetBrush(B);
	}
	if (UVerticalBoxSlot* S = VB->AddChildToVerticalBox(Line)) { S->SetPadding(FMargin(0.f, 10.f, 0.f, 22.f)); }

	OutBody = VB;
	return P;
}

// ---------------------------------------------------------------------------
// Durum
// ---------------------------------------------------------------------------

TArray<FA9MenuRow>& UA9MainMenuWidget::ActiveRows()
{
	return Panel == EA9MenuPanel::Settings ? SettingsRows : (Panel == EA9MenuPanel::Credits ? CreditsRows : (Panel == EA9MenuPanel::Controls ? ControlsRows : MainRows));
}

const TArray<FA9MenuRow>& UA9MainMenuWidget::ActiveRows() const
{
	return Panel == EA9MenuPanel::Settings ? SettingsRows : (Panel == EA9MenuPanel::Credits ? CreditsRows : (Panel == EA9MenuPanel::Controls ? ControlsRows : MainRows));
}

int32& UA9MainMenuWidget::ActiveIndexRef()
{
	return Panel == EA9MenuPanel::Settings ? SettingsIndex : (Panel == EA9MenuPanel::Credits ? CreditsIndex : (Panel == EA9MenuPanel::Controls ? ControlsIndex : MainIndex));
}

int32 UA9MainMenuWidget::GetSelectedIndex() const
{
	return Panel == EA9MenuPanel::Settings ? SettingsIndex : (Panel == EA9MenuPanel::Credits ? CreditsIndex : (Panel == EA9MenuPanel::Controls ? ControlsIndex : MainIndex));
}

void UA9MainMenuWidget::ResetState(bool bContinueEnabled)
{
	if (MainRows.Num() == 6)
	{
		MainRows[0].bEnabled = bContinueEnabled;
	}
	Panel = EA9MenuPanel::Main;
	MainIndex = bContinueEnabled ? 0 : 1;
	SettingsIndex = 0;
	CreditsIndex = 0;
	ControlsIndex = 0;
	RefreshSettingsLabels();
	Refresh();
}

void UA9MainMenuWidget::Refresh()
{
	auto Style = [](FA9MenuRow& R, bool bSelected, float Strength, bool bDarkOnBar = true)
	{
		if (!R.Box) { return; }
		R.Bar->SetVisibility(bSelected ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
		R.Bar->SetRenderOpacity(bDarkOnBar ? Strength : 0.38f);
		R.Arrow->SetVisibility(bSelected ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
		R.Arrow->SetColorAndOpacity(bDarkOnBar ? FLinearColor::White : FLinearColor(8.f, 7.f, 5.5f, 1.f));
		R.Divider->SetVisibility(bSelected ? ESlateVisibility::Hidden : ESlateVisibility::HitTestInvisible);
		FLinearColor C = (bSelected && Strength > 0.9f && bDarkOnBar) ? ColTextSel : ColText;
		C.A = R.bEnabled ? 1.f : 0.32f;
		R.Label->SetColorAndOpacity(FSlateColor(C));
	};

	const bool bMain = Panel == EA9MenuPanel::Main;
	for (int32 i = 0; i < MainRows.Num(); ++i)
	{
		Style(MainRows[i], i == MainIndex, bMain ? 1.f : 0.35f);
	}
	for (int32 i = 0; i < SettingsRows.Num(); ++i)
	{
		Style(SettingsRows[i], i == SettingsIndex, 1.f, false);
	}
	for (int32 i = 0; i < CreditsRows.Num(); ++i)
	{
		Style(CreditsRows[i], i == CreditsIndex, 1.f, false);
	}
	if (SettingsPanel) { SettingsPanel->SetVisibility(Panel == EA9MenuPanel::Settings ? ESlateVisibility::Visible : ESlateVisibility::Collapsed); }
	if (CreditsPanel) { CreditsPanel->SetVisibility(Panel == EA9MenuPanel::Credits ? ESlateVisibility::Visible : ESlateVisibility::Collapsed); }
	for (int32 i = 0; i < ControlsRows.Num(); ++i)
	{
		Style(ControlsRows[i], i == ControlsIndex, 1.f, false);
	}
	if (ControlsPanel) { ControlsPanel->SetVisibility(Panel == EA9MenuPanel::Controls ? ESlateVisibility::Visible : ESlateVisibility::Collapsed); }
}

void UA9MainMenuWidget::RefreshSettingsLabels()
{
	if (SettingsRows.Num() < 6)
	{
		return;
	}
	UA9MenuSubsystem* O = Owner.Get();
	auto Line = [](const TCHAR* Name, const FString& Value)
	{
		return FText::FromString(FString::Printf(TEXT("%-18s<  %s  >"), Name, *Value));
	};
	SettingsRows[0].Label->SetText(Line(TEXT("GRAPHICS"), O ? O->GetQualityLabel() : TEXT("-")));
	SettingsRows[1].Label->SetText(Line(TEXT("FRAME LIMIT"), O ? O->GetFrameLimitLabel() : TEXT("-")));
	SettingsRows[2].Label->SetText(Line(TEXT("MASTER VOLUME"), O ? O->GetVolumeLabel() : TEXT("-")));
	SettingsRows[3].Label->SetText(Line(TEXT("FLIGHT MODEL"), O ? O->GetAssistLabel() : TEXT("-")));
	SettingsRows[4].Label->SetText(Line(TEXT("MISSION GUIDE"), O ? O->GetGuideLabel() : TEXT("-")));
	SettingsRows[5].Label->SetText(FText::FromString(TEXT("BACK")));
}

void UA9MainMenuWidget::OpenPanel(EA9MenuPanel NewPanel)
{
	Panel = NewPanel;
	if (Panel == EA9MenuPanel::Settings) { SettingsIndex = 0; RefreshSettingsLabels(); }
	if (Panel == EA9MenuPanel::Credits) { CreditsIndex = 0; }
	if (Panel == EA9MenuPanel::Controls) { ControlsIndex = 0; }
	Refresh();
}

FString UA9MainMenuWidget::GetDebugState() const
{
	const TArray<FA9MenuRow>& Rows = ActiveRows();
	const int32 Idx = GetSelectedIndex();
	const FString RowText = Rows.IsValidIndex(Idx) && Rows[Idx].Label ? Rows[Idx].Label->GetText().ToString() : TEXT("?");
	const TCHAR* PanelName = Panel == EA9MenuPanel::Settings ? TEXT("Settings") : (Panel == EA9MenuPanel::Credits ? TEXT("Credits") : (Panel == EA9MenuPanel::Controls ? TEXT("Controls") : TEXT("Main")));
	return FString::Printf(TEXT("panel=%s sec=%d satir=%s devam=%d"), PanelName, Idx, *RowText, MainRows.Num() ? (MainRows[0].bEnabled ? 1 : 0) : -1);
}

// ---------------------------------------------------------------------------
// Gezinme ve eylemler
// ---------------------------------------------------------------------------

void UA9MainMenuWidget::MoveSelection(int32 Direction)
{
	TArray<FA9MenuRow>& Rows = ActiveRows();
	int32& Idx = ActiveIndexRef();
	if (Rows.Num() == 0) { return; }
	int32 Next = Idx;
	for (int32 Step = 0; Step < Rows.Num(); ++Step)
	{
		Next = (Next + (Direction >= 0 ? 1 : -1) + Rows.Num()) % Rows.Num();
		if (Rows[Next].bEnabled) { break; }
	}
	Idx = Next;
	Refresh();
}

void UA9MainMenuWidget::SelectIndex(int32 Index)
{
	TArray<FA9MenuRow>& Rows = ActiveRows();
	if (Rows.IsValidIndex(Index) && Rows[Index].bEnabled)
	{
		ActiveIndexRef() = Index;
		Refresh();
	}
}

void UA9MainMenuWidget::ActivateSelected()
{
	UA9MenuSubsystem* O = Owner.Get();
	if (Panel == EA9MenuPanel::Main)
	{
		if (!MainRows.IsValidIndex(MainIndex) || !MainRows[MainIndex].bEnabled) { return; }
		switch (MainIndex)
		{
		case 0: if (O) { O->ActionContinue(); } break;
		case 1: if (O) { O->ActionNewGame(); } break;
		case 2: OpenPanel(EA9MenuPanel::Settings); break;
		case 3: OpenPanel(EA9MenuPanel::Controls); break;
		case 4: OpenPanel(EA9MenuPanel::Credits); break;
		case 5: if (O) { O->ActionQuit(); } break;
		default: break;
		}
		if (O) { O->NotifyUISound(true); }
		return;
	}
	if (Panel == EA9MenuPanel::Settings)
	{
		if (SettingsIndex == 5) { Back(); return; }
		AdjustSetting(+1);
		return;
	}
	Back();
}

void UA9MainMenuWidget::AdjustSetting(int32 Direction)
{
	UA9MenuSubsystem* O = Owner.Get();
	if (Panel != EA9MenuPanel::Settings || !O) { return; }
	switch (SettingsIndex)
	{
	case 0: O->CycleQuality(Direction); break;
	case 1: O->CycleFrameLimit(Direction); break;
	case 2: O->CycleVolume(Direction); break;
	case 3: O->ToggleAssist(); break;
	case 4: O->ToggleGuide(); break;
	default: return;
	}
	O->NotifyUISound(true);
	RefreshSettingsLabels();
}

void UA9MainMenuWidget::Back()
{
	if (Panel != EA9MenuPanel::Main)
	{
		const int32 Return = Panel == EA9MenuPanel::Settings ? 2 : (Panel == EA9MenuPanel::Controls ? 3 : 4);
		Panel = EA9MenuPanel::Main;
		MainIndex = Return;
		if (UA9MenuSubsystem* O = Owner.Get()) { O->NotifyUISound(false); }
		Refresh();
	}
}

FReply UA9MainMenuWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey K = InKeyEvent.GetKey();
	if (IsKey(K, { EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up }))
	{
		MoveSelection(-1);
		if (UA9MenuSubsystem* O = Owner.Get()) { O->NotifyUISound(false); }
		return FReply::Handled();
	}
	if (IsKey(K, { EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down }))
	{
		MoveSelection(+1);
		if (UA9MenuSubsystem* O = Owner.Get()) { O->NotifyUISound(false); }
		return FReply::Handled();
	}
	if (IsKey(K, { EKeys::Left, EKeys::A, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftStick_Left }))
	{
		AdjustSetting(-1);
		return FReply::Handled();
	}
	if (IsKey(K, { EKeys::Right, EKeys::D, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_LeftStick_Right }))
	{
		AdjustSetting(+1);
		return FReply::Handled();
	}
	if (IsKey(K, { EKeys::Enter, EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Bottom }))
	{
		ActivateSelected();
		return FReply::Handled();
	}
	if (IsKey(K, { EKeys::Escape, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right }))
	{
		if (Panel != EA9MenuPanel::Main) { Back(); }
		else if (UA9MenuSubsystem* O = Owner.Get(); O && O->IsSessionActive()) { O->ActionContinue(); }
		return FReply::Handled();
	}
	if (K == EKeys::Gamepad_Special_Right)
	{
		if (UA9MenuSubsystem* O = Owner.Get(); O && O->IsSessionActive() && Panel == EA9MenuPanel::Main) { O->ActionContinue(); }
		return FReply::Handled();
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

int32 UA9MainMenuWidget::HitRow(const FPointerEvent& InMouseEvent) const
{
	const TArray<FA9MenuRow>& Rows = ActiveRows();
	for (int32 i = 0; i < Rows.Num(); ++i)
	{
		if (Rows[i].Box && Rows[i].bEnabled && Rows[i].Box->GetCachedGeometry().IsUnderLocation(InMouseEvent.GetScreenSpacePosition()))
		{
			return i;
		}
	}
	return INDEX_NONE;
}

FReply UA9MainMenuWidget::NativeOnMouseMove(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	// Slate yerleşim değişince sahte fare hareketi üretir: yalnızca gerçek hareket seçimi değiştirsin.
	const FVector2D Pos = InMouseEvent.GetScreenSpacePosition();
	const bool bMoved = !LastMousePos.Equals(Pos, 0.5f);
	LastMousePos = Pos;
	const int32 Hit = bMoved ? HitRow(InMouseEvent) : INDEX_NONE;
	if (Hit != INDEX_NONE && Hit != GetSelectedIndex())
	{
		ActiveIndexRef() = Hit;
		Refresh();
		if (UA9MenuSubsystem* O = Owner.Get()) { O->NotifyUISound(false); }
	}
	return Super::NativeOnMouseMove(InGeometry, InMouseEvent);
}

FReply UA9MainMenuWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	if (InMouseEvent.GetEffectingButton() == EKeys::LeftMouseButton)
	{
		const int32 Hit = HitRow(InMouseEvent);
		if (Hit != INDEX_NONE)
		{
			ActiveIndexRef() = Hit;
			Refresh();
			ActivateSelected();
			return FReply::Handled();
		}
	}
	else if (InMouseEvent.GetEffectingButton() == EKeys::RightMouseButton)
	{
		Back();
		return FReply::Handled();
	}
	return Super::NativeOnMouseButtonDown(InGeometry, InMouseEvent);
}

void UA9MainMenuWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	Time += InDeltaTime;
	// Çok hafif CRT titremesi ve yıldız parlaması nefesi (post-process yok, yalnızca opaklık).
	if (Scanlines)
	{
		Scanlines->SetRenderOpacity(0.055f + 0.012f * FMath::Sin(Time * 31.f) * FMath::Sin(Time * 7.3f));
	}
	if (StarFlare)
	{
		StarFlare->SetRenderOpacity(0.82f + 0.18f * FMath::Sin(Time * 1.6f));
	}
}
