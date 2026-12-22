// A9MainMenuWidget.cpp

#include "UI/A9MainMenuWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/SafeZone.h"
#include "Components/SizeBox.h"
#include "Components/SizeBoxSlot.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/Texture2D.h"
#include "Fonts/CompositeFont.h"
#include "HAL/FileManager.h"
#include "InputCoreTypes.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/Paths.h"
#include "Mission/A9FlightLog.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9MenuUI, Log, All);

namespace
{
	const TCHAR* UIRoot = TEXT("/Game/_Project/UI/Menu/");

	FLinearColor Hex(uint8 R, uint8 G, uint8 B, float A = 1.f)
	{
		FLinearColor C = FLinearColor::FromSRGBColor(FColor(R, G, B));
		C.A = A;
		return C;
	}

	const FLinearColor ColIvory = Hex(0xD8, 0xD4, 0xC5);     // başlık
	const FLinearColor ColFocus = Hex(0xF1, 0xEF, 0xE6);     // seçili satır
	const FLinearColor ColIdle = Hex(0x93, 0x92, 0x8A);      // diğer satırlar
	const FLinearColor ColMuted = Hex(0x86, 0x85, 0x7E);     // alt başlık, açıklama
	const FLinearColor ColLine = Hex(0x5A, 0x63, 0x59);      // ayırıcı çizgi
	const FLinearColor ColTrack = Hex(0x3F, 0x4D, 0x40);     // kaydırıcı rayı
	const FLinearColor ColAmber = Hex(0xC7, 0x8A, 0x3E);     // alt menü başlığı

	// Referans kare 1920x1080. Konumlar onaylı görselden ölçüldü.
	constexpr float TextX = 121.f;
	constexpr float RowH = 49.f;
	constexpr float RowHDense = 31.f;
	constexpr float LabelW = 330.f;
	constexpr float TrackW = 260.f;
	constexpr float WideW = 820.f;
	constexpr float PlateAspect = 16.f / 9.f;
	const FVector2D MoonCentre(217.75 / 2576.0, 1305.5 / 1449.0);   // plakadaki Ay merkezi: dönüş bunun etrafında, ufuk çizgisi yerinde kalır

	bool IsKey(const FKey& K, std::initializer_list<FKey> Keys)
	{
		for (const FKey& X : Keys) { if (K == X) { return true; } }
		return false;
	}

	EA9MenuPanel ParentOf(EA9MenuPanel P)
	{
		switch (P)
		{
		case EA9MenuPanel::Video:
		case EA9MenuPanel::Audio:
		case EA9MenuPanel::Controls:
		case EA9MenuPanel::Flight:
		case EA9MenuPanel::Credits: return EA9MenuPanel::Settings;
		default: return EA9MenuPanel::Main;
		}
	}

	const TCHAR* PanelTitle(EA9MenuPanel P)
	{
		switch (P)
		{
		case EA9MenuPanel::Settings: return TEXT("Options");
		case EA9MenuPanel::Credits: return TEXT("Credits");
		case EA9MenuPanel::Controls: return TEXT("Controls");
		case EA9MenuPanel::Play: return TEXT("Play Game");
		case EA9MenuPanel::Missions: return TEXT("Mission Select");
		case EA9MenuPanel::Records: return TEXT("Flight Records");
		case EA9MenuPanel::Video: return TEXT("Video");
		case EA9MenuPanel::Audio: return TEXT("Audio");
		case EA9MenuPanel::Flight: return TEXT("Flight");
		default: return TEXT("Main");
		}
	}
}

UTexture2D* UA9MainMenuWidget::Tex(const TCHAR* Name) const
{
	const FString Path = FString::Printf(TEXT("%s%s.%s"), UIRoot, Name, Name);
	UTexture2D* T = LoadObject<UTexture2D>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!T) { UE_LOG(LogA9MenuUI, Warning, TEXT("[A9] Menü dokusu yok: %s"), *Path); }
	return T;
}

FSlateFontInfo UA9MainMenuWidget::Font(float Size, bool bMedium, int32 Spacing) const
{
	FSlateFontInfo Info;
	if (MenuFont.IsValid())
	{
		Info = FSlateFontInfo(MenuFont, Size, bMedium ? FName(TEXT("Medium")) : FName(TEXT("Regular")));
	}
	else
	{
		Info = FSlateFontInfo(LoadObject<UObject>(nullptr, TEXT("/Engine/EngineFonts/Roboto.Roboto"), nullptr, LOAD_NoWarn | LOAD_Quiet), Size, FName(TEXT("Regular")));
	}
	Info.LetterSpacing = Spacing;
	return Info;
}

UTextBlock* UA9MainMenuWidget::MakeText(const FString& Text, const FSlateFontInfo& InFont, const FLinearColor& Color)
{
	UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
	T->SetText(FText::FromString(Text));
	T->SetFont(InFont);
	T->SetColorAndOpacity(FSlateColor(Color));
	T->SetVisibility(ESlateVisibility::HitTestInvisible);
	return T;
}

UImage* UA9MainMenuWidget::MakeBlock(const FLinearColor& Color)
{
	UImage* I = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
	FSlateBrush B;
	B.DrawAs = ESlateBrushDrawType::Image;
	B.ImageSize = FVector2D(1.f, 1.f);
	I->SetBrush(B);
	I->SetColorAndOpacity(Color);
	I->SetVisibility(ESlateVisibility::HitTestInvisible);
	return I;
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
// Ağaç kurulumu
// ---------------------------------------------------------------------------

void UA9MainMenuWidget::BuildTree()
{
	// Font: Content/Slate/Fonts paketle otomatik taşınır.
	const FString FontDir = FPaths::ProjectContentDir() / TEXT("Slate/Fonts");
	const FString RegularTtf = FontDir / TEXT("Archivo-Regular.ttf");
	const FString MediumTtf = FontDir / TEXT("Archivo-Medium.ttf");
	if (IFileManager::Get().FileExists(*RegularTtf) && IFileManager::Get().FileExists(*MediumTtf))
	{
		MenuFont = MakeShared<FStandaloneCompositeFont>();
		for (const TPair<FName, FString>& F : { TPair<FName, FString>(TEXT("Regular"), RegularTtf), TPair<FName, FString>(TEXT("Medium"), MediumTtf) })
		{
			FTypefaceEntry& Entry = MenuFont->DefaultTypeface.Fonts.AddDefaulted_GetRef();
			Entry.Name = F.Key;
			Entry.Font = FFontData(F.Value, EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
		}
	}
	UE_LOG(LogA9MenuUI, Display, TEXT("[A9] Menü fontu: %s"), MenuFont.IsValid() ? TEXT("Archivo") : TEXT("Roboto (yedek)"));

	UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Kok"));
	WidgetTree->RootWidget = Root;

	auto AddFull = [&](UWidget* W)
	{
		UCanvasPanelSlot* S = Root->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
		S->SetOffsets(FMargin(0.f));
	};
	auto MakeImage = [&](const TCHAR* TexName, const TCHAR* Name)
	{
		UImage* I = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), FName(Name));
		if (UTexture2D* T = Tex(TexName)) { I->SetBrushFromTexture(T, false); }
		I->SetVisibility(ESlateVisibility::HitTestInvisible);
		return I;
	};

	// ---- Arka plan: siyah > yıldız uzantısı > Ay > modül > karartma > CRT ----
	AddFull(MakeBlock(FLinearColor::Black));
	Stars = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Yildizlar"));
	if (UTexture2D* T = Tex(TEXT("T_A9_Menu_Yildiz")))
	{
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = FVector2D(1024.f, 1024.f);
		B.Tiling = ESlateBrushTileType::Both;
		Stars->SetBrush(B);
	}
	Stars->SetVisibility(ESlateVisibility::HitTestInvisible);
	Root->AddChildToCanvas(Stars);
	Moon = MakeImage(TEXT("T_A9_Menu_Ay"), TEXT("Ay"));
	Moon->SetRenderTransformPivot(MoonCentre);
	Root->AddChildToCanvas(Moon);
	Module = MakeImage(TEXT("T_A9_Menu_Modul"), TEXT("Modul"));
	Root->AddChildToCanvas(Module);
	Dim = MakeBlock(FLinearColor::Black);
	Dim->SetRenderOpacity(0.f);
	AddFull(Dim);
	Crt = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Crt"));
	Crt->SetVisibility(ESlateVisibility::Collapsed);
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/_Project/UI/Menu/M_A9_Menu_Crt.M_A9_Menu_Crt"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		CrtMID = UMaterialInstanceDynamic::Create(M, this);
		Crt->SetBrushFromMaterial(CrtMID);
		Crt->SetVisibility(ESlateVisibility::HitTestInvisible);
	}
	AddFull(Crt);

	// ---- İçerik: güvenli alan içinde, sol-alt köşeye bağlı ----
	USafeZone* Safe = WidgetTree->ConstructWidget<USafeZone>(USafeZone::StaticClass(), TEXT("GuvenliAlan"));
	Safe->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	AddFull(Safe);
	Content = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Icerik"));
	Content->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	Safe->AddChild(Content);

	auto AddBottom = [&](UWidget* W, float X, float Y, FVector2D Align, bool bRight = false)
	{
		UCanvasPanelSlot* S = Content->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(bRight ? 1.f : 0.f, 1.f, bRight ? 1.f : 0.f, 1.f));
		S->SetAlignment(Align);
		S->SetPosition(FVector2D(X, Y));
		S->SetAutoSize(true);
		return S;
	};

	UCanvasPanel* TB = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("BaslikBlogu"));
	TB->SetVisibility(ESlateVisibility::HitTestInvisible);
	{
		UCanvasPanelSlot* S = AddBottom(TB, 98.f, -524.f, FVector2D(0.f, 0.f));
		S->SetAutoSize(false);
		S->SetSize(FVector2D(520.f, 110.f));
		UCanvasPanelSlot* A = TB->AddChildToCanvas(MakeText(TEXT("AETHER9"), Font(51.f, true, 58), ColIvory));
		A->SetAutoSize(true);
		UCanvasPanelSlot* B = TB->AddChildToCanvas(MakeText(TEXT("LUNAR EXPLORATION PROGRAM"), Font(14.f, false, 134), ColMuted));
		B->SetPosition(FVector2D(3.f, 71.f));
		B->SetAutoSize(true);
	}
	TitleBlock = TB;

	RowStack = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Satirlar"));
	AddBottom(RowStack, 100.f, -149.f, FVector2D(0.f, 1.f));

	Divider = MakeBlock(ColLine);
	{
		UCanvasPanelSlot* S = AddBottom(Divider, TextX, -136.f, FVector2D(0.f, 0.f));
		S->SetAutoSize(false);
		S->SetSize(FVector2D(358.f, 1.f));
	}
	DescriptionText = MakeText(TEXT(""), Font(15.f), ColMuted);
	AddBottom(DescriptionText, TextX, -110.f, FVector2D(0.f, 0.5f));

	// ---- Sağ alt: Back + yuvarlak tuş işareti ----
	UHorizontalBox* Prompt = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(), TEXT("GeriIpucu"));
	{
		UTextBlock* T = MakeText(TEXT("Back"), Font(15.f), ColMuted);
		if (UHorizontalBoxSlot* S = Prompt->AddChildToHorizontalBox(T)) { S->SetVerticalAlignment(VAlign_Center); S->SetPadding(FMargin(0.f, 0.f, 13.f, 0.f)); }
		UBorder* Ring = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
		FLinearColor Outline = ColMuted;
		Ring->SetBrush(FSlateRoundedBoxBrush(FLinearColor(0.f, 0.f, 0.f, 0.f), 14.5f, Outline, 1.5f));
		Ring->SetPadding(FMargin(9.f, 0.f));
		Ring->SetHorizontalAlignment(HAlign_Center);
		Ring->SetVerticalAlignment(VAlign_Center);
		PromptGlyph = MakeText(TEXT("Esc"), Font(12.f, true), ColMuted);
		Ring->SetContent(PromptGlyph);
		USizeBox* RS = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		RS->SetHeightOverride(29.f);
		RS->SetMinDesiredWidth(29.f);
		RS->AddChild(Ring);
		if (UHorizontalBoxSlot* S = Prompt->AddChildToHorizontalBox(RS)) { S->SetVerticalAlignment(VAlign_Center); }
	}
	AddBottom(Prompt, -100.f, -110.f, FVector2D(1.f, 0.5f), true);
	PromptBox = Prompt;

	// ---- Geçiş karartması: her şeyin üstünde ----
	BlackOut = MakeBlock(FLinearColor::Black);
	AddFull(BlackOut);

	BuildRows();
	RefreshPrompt();
}

void UA9MainMenuWidget::AddRow(EA9MenuItem Item, EA9MenuRowKind Kind, const FString& Label, const FString& Description, bool bEnabled, const FString& Value)
{
	const bool bInfo = Kind == EA9MenuRowKind::Info;
	const float FontSize = bInfo ? 14.f : 21.f;

	FA9MenuRow Row;
	Row.Item = Item;
	Row.Kind = Kind;
	Row.Description = Description;
	Row.bEnabled = bEnabled;
	Row.Box = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Row.Box->SetHeightOverride(bInfo ? RowHDense : RowH);
	Row.Box->SetWidthOverride(Panel == EA9MenuPanel::Main ? 380.f : WideW);
	RowStack->AddChildToVerticalBox(Row.Box);

	UHorizontalBox* HB = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	Row.Box->AddChild(HB);

	auto Add = [&](UWidget* W, float PadL)
	{
		if (UHorizontalBoxSlot* S = HB->AddChildToHorizontalBox(W))
		{
			S->SetVerticalAlignment(VAlign_Center);
			S->SetPadding(FMargin(PadL, 0.f, 0.f, 0.f));
		}
	};
	auto Sized = [&](UWidget* W, float Width, EHorizontalAlignment Align)
	{
		USizeBox* B = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		B->SetWidthOverride(Width);
		if (USizeBoxSlot* S = Cast<USizeBoxSlot>(B->AddChild(W))) { S->SetHorizontalAlignment(Align); S->SetVerticalAlignment(VAlign_Center); }
		return B;
	};

	// Seçim çubuğu: fosfor yeşilinden fildişine çok ince dikey çizgi
	Row.Bar = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
	if (UTexture2D* T = Tex(TEXT("T_A9_Menu_Cubuk")))
	{
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = FVector2D(4.f, 34.f);
		Row.Bar->SetBrush(B);
	}
	Row.Bar->SetVisibility(ESlateVisibility::Hidden);
	Add(Row.Bar, 0.f);

	Row.Label = MakeText(Label, Font(FontSize, false, bInfo ? 10 : 8), ColIdle);
	if (Kind == EA9MenuRowKind::Action)
	{
		Add(Row.Label, 17.f);
	}
	else
	{
		Add(Sized(Row.Label, bInfo ? 290.f : LabelW, HAlign_Left), 17.f);
	}

	if (bInfo)
	{
		Row.Value = MakeText(Value, Font(FontSize, false, 10), ColIvory);
		Add(Row.Value, 0.f);
	}
	else if (Kind == EA9MenuRowKind::Stepper)
	{
		Row.ArrowL = MakeText(TEXT("<"), Font(18.f), ColIdle);
		Row.Value = MakeText(Value, Font(18.f, false, 8), ColIdle);
		Row.ArrowR = MakeText(TEXT(">"), Font(18.f), ColIdle);
		Add(Row.ArrowL, 0.f);
		Add(Sized(Row.Value, TrackW - 26.f, HAlign_Center), 0.f);
		Add(Row.ArrowR, 0.f);
	}
	else if (Kind == EA9MenuRowKind::Slider)
	{
		UOverlay* Ov = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass());
		auto Bar = [&](const FLinearColor& Color, float W, float H)
		{
			USizeBox* B = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
			B->SetWidthOverride(W);
			B->SetHeightOverride(H);
			B->AddChild(MakeBlock(Color));
			if (UOverlaySlot* S = Ov->AddChildToOverlay(B)) { S->SetHorizontalAlignment(HAlign_Left); S->SetVerticalAlignment(VAlign_Center); }
			return B;
		};
		Row.Track = Bar(ColTrack, TrackW, 2.f);
		// Dolu kısım + ince tutamak: tek kutu, sağ ucunda 3 px dikey çizgi
		USizeBox* F = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		F->SetHeightOverride(18.f);
		UOverlay* FO = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass());
		F->AddChild(FO);
		USizeBox* Line = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		Line->SetHeightOverride(2.f);
		Line->AddChild(MakeBlock(ColIvory));
		if (UOverlaySlot* S = FO->AddChildToOverlay(Line)) { S->SetHorizontalAlignment(HAlign_Fill); S->SetVerticalAlignment(VAlign_Center); }
		USizeBox* Knob = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		Knob->SetWidthOverride(3.f);
		Knob->AddChild(MakeBlock(ColFocus));
		if (UOverlaySlot* S = FO->AddChildToOverlay(Knob)) { S->SetHorizontalAlignment(HAlign_Right); S->SetVerticalAlignment(VAlign_Fill); }
		if (UOverlaySlot* S = Ov->AddChildToOverlay(F)) { S->SetHorizontalAlignment(HAlign_Left); S->SetVerticalAlignment(VAlign_Center); }
		Row.Fill = F;
		Add(Ov, 0.f);
		Row.Value = MakeText(Value, Font(18.f, false, 8), ColIdle);
		Add(Row.Value, 26.f);
	}
	Rows.Add(Row);
}

void UA9MainMenuWidget::BuildRows()
{
	if (!RowStack) { return; }
	RowStack->ClearChildren();
	Rows.Reset();
	Header = nullptr;

	const bool bMain = Panel == EA9MenuPanel::Main;
	const UA9MenuSubsystem* O = Owner.Get();
	const bool bInFlight = O && O->IsSessionActive();

	if (!bMain)
	{
		Header = MakeText(PanelTitle(Panel), Font(25.f, false, 20), ColAmber);
		if (UVerticalBoxSlot* S = RowStack->AddChildToVerticalBox(Header)) { S->SetPadding(FMargin(21.f, 0.f, 0.f, 24.f)); }
	}

	using I = EA9MenuItem;
	using K = EA9MenuRowKind;
	switch (Panel)
	{
	case EA9MenuPanel::Main:
		AddRow(I::Play, K::Action, TEXT("Play Game"), TEXT("Select Mission Mode"));
		AddRow(I::Options, K::Action, TEXT("Options"), TEXT("Video, Audio, Controls and Flight Settings"));
		AddRow(I::Missions, K::Action, TEXT("Mission Select"), TEXT("Choose Where the Flight Begins"));
		AddRow(I::Records, K::Action, TEXT("Flight Records"), TEXT("Review Previous Landings"));
		AddRow(I::Exit, K::Action, TEXT("Exit Program"), TEXT("Return to Desktop"));
		break;

	case EA9MenuPanel::Play:
		AddRow(I::Continue, K::Action, bInFlight ? TEXT("Resume Flight") : TEXT("Continue"),
			bInFlight ? TEXT("Return to the Flight in Progress") : (bContinue ? TEXT("Begin at Powered Descent, 900 m") : TEXT("Available After Your First Landing")), bContinue);
		AddRow(I::NewMission, K::Action, TEXT("New Mission"), bInFlight ? TEXT("Abandon This Flight and Start in Lunar Orbit") : TEXT("Start in Lunar Orbit, 15,000 m"));
		break;

	case EA9MenuPanel::Missions:
		AddRow(I::MissionDescent, K::Action, TEXT("Lunar Descent"), TEXT("Orbit to Touchdown. About Six Minutes"));
		AddRow(I::MissionApproach, K::Action, TEXT("Final Approach"), TEXT("Start at 900 m, Already Descending. About Three Minutes"));
		break;

	case EA9MenuPanel::Settings:
		AddRow(I::Video, K::Action, TEXT("Video"), TEXT("Graphics Quality, Resolution and Window"));
		AddRow(I::Audio, K::Action, TEXT("Audio"), TEXT("Volume and Radio Captions"));
		AddRow(I::Controls, K::Action, TEXT("Controls"), TEXT("Controller and Keyboard"));
		AddRow(I::Flight, K::Action, TEXT("Flight"), TEXT("Flight Model and Mission Guide"));
		AddRow(I::Credits, K::Action, TEXT("Credits"), TEXT("The People and Tools Behind AETHER9"));
		break;

	case EA9MenuPanel::Video:
		AddRow(I::Quality, K::Stepper, TEXT("Graphics Quality"), TEXT("Lower This First If the Picture Is Not Smooth"));
		AddRow(I::Resolution, K::Stepper, TEXT("Resolution"), TEXT("Confirm to Apply. Borderless Always Uses the Desktop Resolution"));
		AddRow(I::WindowMode, K::Stepper, TEXT("Window Mode"), TEXT("Confirm to Apply"));
		AddRow(I::FrameLimit, K::Stepper, TEXT("Frame Limit"), TEXT("Limit the Frame Rate to Reduce Heat and Noise"));
		break;

	case EA9MenuPanel::Audio:
		AddRow(I::Volume, K::Slider, TEXT("Master Volume"), TEXT("Overall Loudness"));
		AddRow(I::Captions, K::Stepper, TEXT("Radio Captions"), TEXT("Show Radio Calls as Text at the Bottom of the Screen"));
		break;

	case EA9MenuPanel::Flight:
		AddRow(I::FlightModel, K::Stepper, TEXT("Flight Model"), TEXT(""));
		AddRow(I::Guide, K::Stepper, TEXT("Mission Guide"), TEXT("Step-by-Step Instructions in the Cockpit and on the Radio"));
		break;

	case EA9MenuPanel::Controls:
	{
		static const TCHAR* Pad[11][2] = {
			{ TEXT("Left Stick"), TEXT("Pitch and roll") }, { TEXT("X  /  B"), TEXT("Yaw left / right") }, { TEXT("RT  /  LT"), TEXT("Throttle up / down") },
			{ TEXT("A"), TEXT("Silence master alarm") }, { TEXT("D-Pad Left  /  Right"), TEXT("Computer RSET / PRO") }, { TEXT("View"), TEXT("Next computer readout") },
			{ TEXT("RB  (hold)"), TEXT("Look at the computer") }, { TEXT("LB  (hold)   Y  (lock)"), TEXT("Panel mode: stick to choose, A to use, X for guards") },
			{ TEXT("D-Pad Up  /  Down"), TEXT("Hull camera / cockpit") }, { TEXT("R3"), TEXT("Recentre view") }, { TEXT("Menu"), TEXT("Pause") } };
		static const TCHAR* Key[11][2] = {
			{ TEXT("W  S  A  D"), TEXT("Pitch and roll") }, { TEXT("Q  /  E"), TEXT("Yaw left / right") }, { TEXT("Shift  /  Ctrl"), TEXT("Throttle up / down") },
			{ TEXT("R"), TEXT("Silence alarm and computer RSET") }, { TEXT("Enter"), TEXT("Computer PRO") }, { TEXT("Mouse"), TEXT("Look") },
			{ TEXT("Right Mouse  /  F"), TEXT("Look at the computer") }, { TEXT("Space  (hold)   Tab  (lock)"), TEXT("Panel mode: click a switch, wheel turns a knob") },
			{ TEXT("V  /  B"), TEXT("Hull camera / cockpit") }, { TEXT("C"), TEXT("Recentre view") }, { TEXT("Esc  /  M"), TEXT("Pause") } };
		AddRow(I::InvertPitch, K::Stepper, TEXT("Invert Pitch"), TEXT("Reverse Forward and Back on the Flight Stick"));
		AddRow(I::LookSpeed, K::Stepper, TEXT("Look Speed"), TEXT("How Fast the View Turns"));
		AddRow(I::Device, K::Stepper, TEXT("Layout"), TEXT("Show Controller or Keyboard"));
		for (int32 i = 0; i < 11; ++i)
		{
			const TCHAR* const* R = bControlsGamepad ? Pad[i] : Key[i];
			AddRow(I::Info, K::Info, R[0], TEXT(""), true, R[1]);
		}
		break;
	}

	case EA9MenuPanel::Records:
	{
		const TArray<FA9FlightLogEntry> Log = A9FlightLog::Load();
		int32 Count[4] = { 0, 0, 0, 0 };
		float Best = -1.f;
		for (const FA9FlightLogEntry& E : Log)
		{
			++Count[FMath::Clamp<int32>(E.Verdict, 0, 3)];
			if (E.Verdict == 1 && (Best < 0.f || FMath::Abs(E.VerticalSpeed) < Best)) { Best = FMath::Abs(E.VerticalSpeed); }
		}
		if (Log.Num() == 0)
		{
			AddRow(I::Info, K::Info, TEXT("No flights recorded yet"), TEXT(""));
			break;
		}
		AddRow(I::Info, K::Info, TEXT("Flights"), TEXT(""), true, FString::Printf(TEXT("%d      Success %d      Hard %d      Failed %d"), Log.Num(), Count[1], Count[2], Count[3]));
		AddRow(I::Info, K::Info, TEXT("Softest landing"), TEXT(""), true, Best >= 0.f ? FString::Printf(TEXT("%.1f m/s"), Best) : FString(TEXT("-")));
		static const TCHAR* Verdicts[] = { TEXT("-"), TEXT("Success"), TEXT("Hard landing"), TEXT("Failed") };
		static const TCHAR* Reasons[] = { TEXT(""), TEXT("too fast"), TEXT("sideways drift"), TEXT("tilt"), TEXT("fuel exhausted"), TEXT("tipped over") };
		for (int32 n = 0; n < 7 && n < Log.Num(); ++n)
		{
			const FA9FlightLogEntry& E = Log[Log.Num() - 1 - n];
			const FString Reason = Reasons[FMath::Clamp<int32>(E.Reason, 0, 5)];
			AddRow(I::Info, K::Info, E.When.ToFormattedString(TEXT("%d %b %Y   %H:%M")), TEXT(""), true,
				FString::Printf(TEXT("%s%s%s      %.1f m/s      Fuel %.0f %%      %s"), Verdicts[FMath::Clamp<int32>(E.Verdict, 0, 3)],
					Reason.IsEmpty() ? TEXT("") : TEXT(", "), *Reason, FMath::Abs(E.VerticalSpeed), E.FuelFraction * 100.f, E.bAssisted ? TEXT("Assisted") : TEXT("Full simulation")));
		}
		break;
	}

	case EA9MenuPanel::Credits:
		AddRow(I::Info, K::Info, TEXT("Direction and design"), TEXT(""), true, TEXT("SefBlood"));
		AddRow(I::Info, K::Info, TEXT("Systems, art and audio"), TEXT(""), true, TEXT("Built with Claude (Anthropic)"));
		AddRow(I::Info, K::Info, TEXT("Menu artwork"), TEXT(""), true, TEXT("AI-generated image, directed by SefBlood"));
		AddRow(I::Info, K::Info, TEXT("Radio voices"), TEXT(""), true, TEXT("Synthetic speech, Kokoro (Apache 2.0)"));
		AddRow(I::Info, K::Info, TEXT("Typeface"), TEXT(""), true, TEXT("Archivo (SIL Open Font License)"));
		AddRow(I::Info, K::Info, TEXT("Engine"), TEXT(""), true, TEXT("Unreal Engine 5.8"));
		AddRow(I::Info, K::Info, TEXT("Notice"), TEXT(""), true, TEXT("All agencies, craft and people in this game are fictional"));
		break;
	}

	if (TitleBlock) { TitleBlock->SetVisibility(bMain ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed); }
	if (UCanvasPanelSlot* S = Divider ? Cast<UCanvasPanelSlot>(Divider->Slot) : nullptr) { S->SetSize(FVector2D(bMain ? 358.f : 760.f, 1.f)); }

	// Panelde son seçilen satır; yoksa ilk seçilebilir satır
	const int32* Saved = LastIndex.Find(static_cast<uint8>(Panel));
	Index = Saved && Rows.IsValidIndex(*Saved) && Rows[*Saved].IsSelectable() ? *Saved : INDEX_NONE;
	for (int32 i = 0; i < Rows.Num() && Index == INDEX_NONE; ++i) { if (Rows[i].IsSelectable()) { Index = i; } }
	RefreshValues();
	Refresh();
}

// ---------------------------------------------------------------------------
// Durum
// ---------------------------------------------------------------------------

void UA9MainMenuWidget::ResetState(bool bContinueEnabled)
{
	bContinue = bContinueEnabled;
	Panel = EA9MenuPanel::Main;
	LastIndex.Reset();
	PendingAction = nullptr;
	bDraggingVolume = false;
	BlackAlpha = 1.f;
	BlackTarget = 0.f;
	BlackSpeed = (Owner.IsValid() && Owner->IsSessionActive()) ? 4.f : 1.1f;
	PanelFade = 1.f;
	BuildRows();
}

void UA9MainMenuWidget::OpenPanel(EA9MenuPanel NewPanel)
{
	LastIndex.Add(static_cast<uint8>(Panel), Index);
	Panel = NewPanel;
	PanelFade = 0.f;
	bDraggingVolume = false;
	if (Panel == EA9MenuPanel::Controls) { bControlsGamepad = bGamepad; }
	BuildRows();
}

FString UA9MainMenuWidget::ValueFor(EA9MenuItem Item) const
{
	const UA9MenuSubsystem* O = Owner.Get();
	if (Item == EA9MenuItem::Device) { return bControlsGamepad ? TEXT("Controller") : TEXT("Keyboard"); }
	if (!O) { return TEXT("-"); }
	switch (Item)
	{
	case EA9MenuItem::Quality: return O->GetQualityLabel();
	case EA9MenuItem::Resolution: return O->GetResolutionLabel();
	case EA9MenuItem::WindowMode: return O->GetWindowModeLabel();
	case EA9MenuItem::FrameLimit: return O->GetFrameLimitLabel();
	case EA9MenuItem::Volume: return O->GetVolumeLabel();
	case EA9MenuItem::FlightModel: return O->GetAssistLabel();
	case EA9MenuItem::Guide: return O->GetGuideLabel();
	case EA9MenuItem::Captions: return O->GetCaptionsLabel();
	case EA9MenuItem::InvertPitch: return O->GetInvertPitchLabel();
	case EA9MenuItem::LookSpeed: return O->GetLookSpeedLabel();
	default: return FString();
	}
}

void UA9MainMenuWidget::RefreshValues()
{
	for (FA9MenuRow& R : Rows)
	{
		if (R.Kind == EA9MenuRowKind::Stepper || R.Kind == EA9MenuRowKind::Slider)
		{
			if (R.Value) { R.Value->SetText(FText::FromString(ValueFor(R.Item))); }
		}
		if (R.Fill && Owner.IsValid())
		{
			R.Fill->SetWidthOverride(FMath::Max(TrackW * Owner->GetVolume01(), 3.f));
		}
		if (R.Item == EA9MenuItem::FlightModel && Owner.IsValid())
		{
			R.Description = Owner->IsAssistOn() ? TEXT("Craft Levels Itself, Half Lunar Gravity, No Failures") : TEXT("Real Lunar Gravity, Manual Attitude, Random Failures");
		}
	}
}

void UA9MainMenuWidget::Refresh()
{
	for (int32 i = 0; i < Rows.Num(); ++i)
	{
		FA9MenuRow& R = Rows[i];
		if (R.Kind == EA9MenuRowKind::Info) { continue; }
		const bool bSel = i == Index;
		FLinearColor C = bSel ? ColFocus : ColIdle;
		if (!R.bEnabled) { C.A = 0.38f; }
		R.Bar->SetVisibility(bSel ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
		R.Label->SetColorAndOpacity(FSlateColor(C));
		for (UTextBlock* T : { R.Value.Get(), R.ArrowL.Get(), R.ArrowR.Get() })
		{
			if (T) { T->SetColorAndOpacity(FSlateColor(C)); }
		}
	}
	if (DescriptionText)
	{
		FString D = Rows.IsValidIndex(Index) ? Rows[Index].Description : FString();
		if (D.IsEmpty() && Panel == EA9MenuPanel::Records) { D = TEXT("Most Recent Flights"); }
		if (D.IsEmpty() && Panel == EA9MenuPanel::Credits) { D = TEXT("Alternate Space History"); }
		DescriptionText->SetText(FText::FromString(D));
	}
}

void UA9MainMenuWidget::RefreshPrompt()
{
	if (PromptGlyph) { PromptGlyph->SetText(FText::FromString(bGamepad ? TEXT("B") : TEXT("Esc"))); }
}

void UA9MainMenuWidget::SetGamepad(bool bInGamepad)
{
	if (bGamepad != bInGamepad)
	{
		bGamepad = bInGamepad;
		RefreshPrompt();
	}
}

FString UA9MainMenuWidget::GetDebugState() const
{
	const bool bOk = Rows.IsValidIndex(Index);
	return FString::Printf(TEXT("panel=%s sec=%d satir=%s deger=%s aygit=%s satir_sayisi=%d"), PanelTitle(Panel), Index,
		bOk ? *Rows[Index].Label->GetText().ToString() : TEXT("-"), bOk && Rows[Index].Value ? *Rows[Index].Value->GetText().ToString() : TEXT(""),
		bGamepad ? TEXT("kumanda") : TEXT("klavye"), Rows.Num());
}

// ---------------------------------------------------------------------------
// Gezinme ve eylemler
// ---------------------------------------------------------------------------

void UA9MainMenuWidget::MoveSelection(int32 Direction)
{
	if (Rows.Num() == 0 || Index == INDEX_NONE || PendingAction) { return; }
	int32 Next = Index;
	for (int32 Step = 0; Step < Rows.Num(); ++Step)
	{
		Next = (Next + (Direction >= 0 ? 1 : -1) + Rows.Num()) % Rows.Num();
		if (Rows[Next].IsSelectable()) { break; }
	}
	if (Next != Index)
	{
		Index = Next;
		if (UA9MenuSubsystem* O = Owner.Get()) { O->PlayUISound(EA9UISound::Focus); }
		Refresh();
	}
}

void UA9MainMenuWidget::SelectIndex(int32 NewIndex)
{
	if (Rows.IsValidIndex(NewIndex) && Rows[NewIndex].IsSelectable() && NewIndex != Index && !PendingAction)
	{
		Index = NewIndex;
		if (UA9MenuSubsystem* O = Owner.Get()) { O->PlayUISound(EA9UISound::Focus); }
		Refresh();
	}
}

void UA9MainMenuWidget::RunAfterFade(TFunction<void()> Action)
{
	PendingAction = MoveTemp(Action);
	BlackTarget = 1.f;
	BlackSpeed = 3.f;
}

void UA9MainMenuWidget::ActivateSelected()
{
	UA9MenuSubsystem* O = Owner.Get();
	if (!O || PendingAction || !Rows.IsValidIndex(Index) || !Rows[Index].IsSelectable()) { return; }
	TWeakObjectPtr<UA9MenuSubsystem> W = Owner;
	using I = EA9MenuItem;
	switch (Rows[Index].Item)
	{
	case I::Play: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Play); break;
	case I::Options: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Settings); break;
	case I::Missions: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Missions); break;
	case I::Records: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Records); break;
	case I::Video: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Video); break;
	case I::Audio: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Audio); break;
	case I::Controls: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Controls); break;
	case I::Flight: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Flight); break;
	case I::Credits: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Credits); break;
	case I::Exit:
		O->PlayUISound(EA9UISound::Confirm);
		RunAfterFade([W]() { if (W.IsValid()) { W->ActionQuit(); } });
		break;
	case I::Continue:
		O->PlayUISound(EA9UISound::Confirm);
		if (O->IsSessionActive()) { O->ActionContinue(); }
		else { RunAfterFade([W]() { if (W.IsValid()) { W->ActionContinue(); } }); }
		break;
	case I::NewMission:
	case I::MissionDescent:
		O->PlayUISound(EA9UISound::Confirm);
		RunAfterFade([W]() { if (W.IsValid()) { W->ActionNewGame(); } });
		break;
	case I::MissionApproach:
		O->PlayUISound(EA9UISound::Confirm);
		RunAfterFade([W]() { if (W.IsValid()) { W->ActionFinalApproach(); } });
		break;
	case I::Resolution:
	case I::WindowMode:
		if (O->ApplyDisplay()) { O->PlayUISound(EA9UISound::Confirm); RefreshValues(); Refresh(); }
		else { AdjustSetting(+1); }
		break;
	default:
		AdjustSetting(+1);
		break;
	}
}

void UA9MainMenuWidget::AdjustSetting(int32 Direction)
{
	UA9MenuSubsystem* O = Owner.Get();
	if (!O || PendingAction || !Rows.IsValidIndex(Index)) { return; }
	switch (Rows[Index].Item)
	{
	case EA9MenuItem::Quality: O->CycleQuality(Direction); break;
	case EA9MenuItem::Resolution: O->CycleResolution(Direction); break;
	case EA9MenuItem::WindowMode: O->CycleWindowMode(Direction); break;
	case EA9MenuItem::FrameLimit: O->CycleFrameLimit(Direction); break;
	case EA9MenuItem::Volume: O->CycleVolume(Direction); break;
	case EA9MenuItem::FlightModel: O->ToggleAssist(); break;
	case EA9MenuItem::Guide: O->ToggleGuide(); break;
	case EA9MenuItem::Captions: O->ToggleCaptions(); break;
	case EA9MenuItem::InvertPitch: O->ToggleInvertPitch(); break;
	case EA9MenuItem::LookSpeed: O->CycleLookSpeed(Direction); break;
	case EA9MenuItem::Device: bControlsGamepad = !bControlsGamepad; LastIndex.Add(static_cast<uint8>(Panel), Index); BuildRows(); break;
	default: return;
	}
	O->PlayUISound(EA9UISound::Focus);
	RefreshValues();
	Refresh();
}

void UA9MainMenuWidget::Back()
{
	UA9MenuSubsystem* O = Owner.Get();
	if (PendingAction) { return; }
	if (Panel == EA9MenuPanel::Main)
	{
		if (O && O->IsSessionActive())
		{
			O->PlayUISound(EA9UISound::Back);
			O->ActionContinue();
		}
		else if (Rows.Num() > 0 && Index != Rows.Num() - 1)
		{
			SelectIndex(Rows.Num() - 1);   // açılışta geri: Exit Program'a git
		}
		return;
	}
	if (O)
	{
		O->DiscardDisplay();   // onaylanmamış çözünürlük seçimi geri alınır
		O->PlayUISound(EA9UISound::Back);
	}
	OpenPanel(ParentOf(Panel));
}

FReply UA9MainMenuWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey K = InKeyEvent.GetKey();
	SetGamepad(K.IsGamepadKey());
	if (IsKey(K, { EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up })) { MoveSelection(-1); return FReply::Handled(); }
	if (IsKey(K, { EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down })) { MoveSelection(+1); return FReply::Handled(); }
	if (IsKey(K, { EKeys::Left, EKeys::A, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftStick_Left })) { AdjustSetting(-1); return FReply::Handled(); }
	if (IsKey(K, { EKeys::Right, EKeys::D, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_LeftStick_Right })) { AdjustSetting(+1); return FReply::Handled(); }
	if (IsKey(K, { EKeys::Enter, EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Bottom }))
	{
		if (!InKeyEvent.IsRepeat()) { ActivateSelected(); }
		return FReply::Handled();
	}
	if (IsKey(K, { EKeys::Escape, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right }))
	{
		if (!InKeyEvent.IsRepeat()) { Back(); }
		return FReply::Handled();
	}
	if (K == EKeys::Gamepad_Special_Right)
	{
		if (UA9MenuSubsystem* O = Owner.Get(); O && O->IsSessionActive() && !InKeyEvent.IsRepeat()) { O->ActionContinue(); }
		return FReply::Handled();
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

int32 UA9MainMenuWidget::HitRow(const FPointerEvent& InMouseEvent) const
{
	for (int32 i = 0; i < Rows.Num(); ++i)
	{
		if (Rows[i].Box && Rows[i].IsSelectable() && Rows[i].Box->GetCachedGeometry().IsUnderLocation(InMouseEvent.GetScreenSpacePosition())) { return i; }
	}
	return INDEX_NONE;
}

void UA9MainMenuWidget::SetVolumeFromMouse(const FPointerEvent& InMouseEvent)
{
	if (!Rows.IsValidIndex(Index) || !Rows[Index].Track || !Owner.IsValid()) { return; }
	const FGeometry& G = Rows[Index].Track->GetCachedGeometry();
	const float X = static_cast<float>(G.AbsoluteToLocal(InMouseEvent.GetScreenSpacePosition()).X / FMath::Max(G.GetLocalSize().X, 1.0));
	Owner->SetVolume01(FMath::Clamp(X, 0.f, 1.f));
	RefreshValues();
}

FReply UA9MainMenuWidget::NativeOnMouseMove(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	// Slate yerleşim değişince sahte fare hareketi üretir: yalnızca gerçek hareket seçimi değiştirsin.
	const FVector2D Pos = InMouseEvent.GetScreenSpacePosition();
	const bool bFirst = LastMousePos.X < 0.f;
	const bool bMoved = !bFirst && !LastMousePos.Equals(Pos, 0.5f);
	LastMousePos = Pos;
	if (bMoved)
	{
		SetGamepad(false);
		if (bDraggingVolume) { SetVolumeFromMouse(InMouseEvent); return FReply::Handled(); }
		SelectIndex(HitRow(InMouseEvent));
	}
	return Super::NativeOnMouseMove(InGeometry, InMouseEvent);
}

FReply UA9MainMenuWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	SetGamepad(false);
	if (InMouseEvent.GetEffectingButton() == EKeys::RightMouseButton)
	{
		Back();
		return FReply::Handled();
	}
	if (InMouseEvent.GetEffectingButton() == EKeys::LeftMouseButton)
	{
		const FVector2D Pos = InMouseEvent.GetScreenSpacePosition();
		if (PromptBox && PromptBox->GetCachedGeometry().IsUnderLocation(Pos))
		{
			Back();
			return FReply::Handled();
		}
		const int32 Hit = HitRow(InMouseEvent);
		if (Hit != INDEX_NONE)
		{
			SelectIndex(Hit);
			const FA9MenuRow& R = Rows[Hit];
			if (R.Kind == EA9MenuRowKind::Slider)
			{
				bDraggingVolume = true;
				SetVolumeFromMouse(InMouseEvent);
				return FReply::Handled().CaptureMouse(TakeWidget());
			}
			if (R.Kind == EA9MenuRowKind::Stepper && R.Value)
			{
				// Değerin soluna tık: önceki, sağına: sonraki, satır adına: onayla
				const FVector2D L = R.Value->GetCachedGeometry().AbsoluteToLocal(Pos);
				const double HalfW = R.Value->GetCachedGeometry().GetLocalSize().X * 0.5;
				if (L.X > HalfW - TrackW * 0.6) { AdjustSetting(L.X < HalfW ? -1 : +1); return FReply::Handled(); }
			}
			ActivateSelected();
			return FReply::Handled();
		}
	}
	return Super::NativeOnMouseButtonDown(InGeometry, InMouseEvent);
}

FReply UA9MainMenuWidget::NativeOnMouseButtonUp(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	if (bDraggingVolume)
	{
		bDraggingVolume = false;
		if (UA9MenuSubsystem* O = Owner.Get()) { O->PlayUISound(EA9UISound::Focus); }
		return FReply::Handled().ReleaseMouseCapture();
	}
	return Super::NativeOnMouseButtonUp(InGeometry, InMouseEvent);
}

// ---------------------------------------------------------------------------
// Hareket
// ---------------------------------------------------------------------------

void UA9MainMenuWidget::UpdateBackground(const FGeometry& MyGeometry)
{
	const FVector2D View = MyGeometry.GetLocalSize();
	if (View.X < 1.0 || View.Y < 1.0) { return; }
	// Plaka yüksekliğe oturur ve sola yaslanır; 21:9'da sağda yıldızlı uzay uzar, hiçbir şey gerilmez.
	const double Cover = FMath::Max(View.Y, View.X < View.Y * PlateAspect ? View.X / PlateAspect : View.Y);
	const double Zoom = 1.035 + 0.006 * FMath::Sin(Time * 2.0 * UE_DOUBLE_PI / 97.0);
	const FVector2D Size(Cover * PlateAspect * Zoom, Cover * Zoom);
	const FVector2D Pos(-(Size.X - Cover * PlateAspect) * 0.35, (View.Y - Size.Y) * 0.5);
	auto Place = [](UImage* W, const FVector2D& P, const FVector2D& S)
	{
		if (UCanvasPanelSlot* CS = W ? Cast<UCanvasPanelSlot>(W->Slot) : nullptr)
		{
			CS->SetPosition(P);
			CS->SetSize(S);
		}
	};
	Place(Moon, Pos, Size);
	// Ay kendi merkezi etrafında çok yavaş döner: yüzey kayar, ufuk çizgisi yerinde kalır.
	if (Moon) { Moon->SetRenderTransformAngle(0.55f * FMath::Sin(Time * 2.f * UE_PI / 150.f)); }

	const double EdgeX = Pos.X + Size.X - 40.0;
	if (Stars)
	{
		const bool bWide = View.X > EdgeX + 2.0;
		Stars->SetVisibility(bWide ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		if (bWide) { Place(Stars, FVector2D(EdgeX, 0.0), FVector2D(View.X - EdgeX, View.Y)); }
	}
	if (Module)
	{
		// Onaylı görseldeki yeri; doku kaynağın 200x136 px'lik kesitidir.
		const double K = Cover / 1449.0;
		const FVector2D Drift(16.0 * FMath::Sin(Time * 2.0 * UE_DOUBLE_PI / 118.0), 9.0 * FMath::Sin(Time * 2.0 * UE_DOUBLE_PI / 83.0 + 0.8));
		Place(Module, FVector2D((1700.0 + Drift.X) * K, (480.0 + Drift.Y) * K), FVector2D(200.0 * K, 136.0 * K));
		Module->SetRenderTransformAngle(1.3f * FMath::Sin(Time * 2.f * UE_PI / 131.f));
	}
	if (CrtMID)
	{
		const float Scale = MyGeometry.Scale;
		CrtMID->SetScalarParameterValue(TEXT("Kare"), static_cast<float>(FMath::FloorToInt(Time * 24.f) % 997));
		CrtMID->SetScalarParameterValue(TEXT("En"), static_cast<float>(View.X) * Scale);
		CrtMID->SetScalarParameterValue(TEXT("Boy"), static_cast<float>(View.Y) * Scale);
	}
}

void UA9MainMenuWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	const float Dt = FMath::Min(InDeltaTime, 0.1f);
	Time += Dt;
	UpdateBackground(MyGeometry);

	PanelFade = FMath::Min(PanelFade + Dt * 5.5f, 1.f);
	if (Content) { Content->SetRenderOpacity(FMath::InterpEaseOut(0.f, 1.f, PanelFade, 2.f)); }
	DimAlpha = FMath::FInterpConstantTo(DimAlpha, Panel == EA9MenuPanel::Main ? 0.f : 0.5f, Dt, 2.2f);
	if (Dim) { Dim->SetRenderOpacity(DimAlpha); }

	// Fosfor çubuğunda seyrek, iki karelik kısılma
	if (Rows.IsValidIndex(Index) && Rows[Index].Bar)
	{
		const bool bDip = Time > FlickerAt && Time < FlickerAt + 0.07f;
		Rows[Index].Bar->SetRenderOpacity(bDip ? 0.5f : 1.f);
		if (Time > FlickerAt + 0.07f) { FlickerAt = Time + FMath::FRandRange(6.f, 15.f); }
	}

	BlackAlpha = FMath::FInterpConstantTo(BlackAlpha, BlackTarget, Dt, BlackSpeed);
	if (BlackOut) { BlackOut->SetRenderOpacity(BlackAlpha); }
	if (PendingAction && BlackAlpha >= 0.999f)
	{
		TFunction<void()> Run = MoveTemp(PendingAction);
		PendingAction = nullptr;
		Run();
	}
}
