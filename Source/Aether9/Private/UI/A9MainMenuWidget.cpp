// A9MainMenuWidget.cpp

#include "UI/A9MainMenuWidget.h"

#include "Gamepad/A9PadGuide.h"
#include "Language/A9Language.h"
#include "Audio/A9SoundscapeSubsystem.h"
#include "Talk/A9TalkSubsystem.h"
#include "Engine/GameInstance.h"
#include "Gamepad/A9Gamepad.h"
#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Cinematics/A9FilmSubsystem.h"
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
#include "ImageUtils.h"
#include "Living/A9LunarMemory.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9MissionProgram.h"
#include "MediaTexture.h"
#include "Radio/A9RadioSubsystem.h"
#include "Save/A9CampaignMeta.h"
#include "Save/A9SaveSubsystem.h"
#include "UI/A9Subtitle.h"
#include "UI/A9ArchiveWidget.h"
#include "UI/A9LetterWidget.h"
#include "UI/A9CareerWidget.h"
#include "Crew/A9CrewCenter.h"
#include "UI/A9CrewWidget.h"
#include "Career/A9Career.h"
#include "Codex/A9Codex.h"
#include "UI/A9CodexWidget.h"
#include "Letters/A9Letters.h"
#include "UI/A9MenuSubsystem.h"

void UA9MainMenuWidget::SetOwnerSubsystem(UA9MenuSubsystem* InOwner) { Owner = InOwner; }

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
		case EA9MenuPanel::Helmet:
		case EA9MenuPanel::Cameras:
		case EA9MenuPanel::Credits: return EA9MenuPanel::Settings;
		case EA9MenuPanel::Gamepad: return EA9MenuPanel::Controls;
		case EA9MenuPanel::Subtitles:
		case EA9MenuPanel::Talk: return EA9MenuPanel::Audio;
		case EA9MenuPanel::Display: return EA9MenuPanel::Video;
		case EA9MenuPanel::Challenges: return EA9MenuPanel::Missions;
		case EA9MenuPanel::Signals: return EA9MenuPanel::LunarLog;
		case EA9MenuPanel::LunarLog:
		case EA9MenuPanel::Statistics:
		case EA9MenuPanel::Qualifications: return EA9MenuPanel::Records;
		case EA9MenuPanel::Missions: return EA9MenuPanel::Choose;
		case EA9MenuPanel::Join: return EA9MenuPanel::Main;
		case EA9MenuPanel::Campaigns:
		case EA9MenuPanel::Crew:
		case EA9MenuPanel::Career: return EA9MenuPanel::Choose;
		case EA9MenuPanel::Choose: return EA9MenuPanel::Play;
		case EA9MenuPanel::Codex:
		case EA9MenuPanel::Personnel:
		case EA9MenuPanel::Records:
		case EA9MenuPanel::Letters:
		case EA9MenuPanel::Films:
		case EA9MenuPanel::Archive: return EA9MenuPanel::Library;
		case EA9MenuPanel::Campaign: return EA9MenuPanel::Campaigns;
		case EA9MenuPanel::CampaignName:
		case EA9MenuPanel::CampaignDelete: return EA9MenuPanel::Campaign;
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
		case EA9MenuPanel::Gamepad: return TEXT("Controller");
		case EA9MenuPanel::Talk: return TEXT("Talk to Houston");
		case EA9MenuPanel::Subtitles: return TEXT("Subtitles");
		case EA9MenuPanel::Play: return TEXT("Play Game");
		case EA9MenuPanel::Choose: return TEXT("Choose a Mission");
		case EA9MenuPanel::Missions: return TEXT("Mission Select");
		case EA9MenuPanel::Records: return TEXT("Flight Records");
		case EA9MenuPanel::Video: return TEXT("Video");
		case EA9MenuPanel::Audio: return TEXT("Audio");
		case EA9MenuPanel::Flight: return TEXT("Flight");
		case EA9MenuPanel::Helmet: return TEXT("Helmet");
		case EA9MenuPanel::Cameras: return TEXT("Cameras");
		case EA9MenuPanel::Display: return TEXT("Advanced Video");
		case EA9MenuPanel::Challenges: return TEXT("Challenges");
		case EA9MenuPanel::Briefing: return TEXT("Mission Briefing");
		case EA9MenuPanel::Debrief: return TEXT("Mission Evaluation");
		case EA9MenuPanel::Qualifications: return TEXT("Qualifications");
		case EA9MenuPanel::Films: return TEXT("Film Archive");
		case EA9MenuPanel::Letters: return TEXT("Letters From Home");
		case EA9MenuPanel::Join: return TEXT("Application");
		case EA9MenuPanel::Personnel: return TEXT("Personnel File");
		case EA9MenuPanel::Crew: return TEXT("Crew Selection Center");
		case EA9MenuPanel::Archive: return TEXT("Historical Missions");
		case EA9MenuPanel::Codex: return TEXT("Codex");
		case EA9MenuPanel::Library: return TEXT("Archive");
		case EA9MenuPanel::Career: return TEXT("Career, 1957 to 1969");
		case EA9MenuPanel::Statistics: return TEXT("Statistics");
		case EA9MenuPanel::LunarLog: return TEXT("Lunar Log");
		case EA9MenuPanel::Signals: return TEXT("Old Signals");
		case EA9MenuPanel::Campaigns: return TEXT("Campaign Records");
		case EA9MenuPanel::Campaign: return TEXT("Campaign");
		case EA9MenuPanel::CampaignName: return TEXT("Name This Campaign");
		case EA9MenuPanel::CampaignDelete: return TEXT("Delete This Campaign?");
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

UTextBlock* UA9MainMenuWidget::Fix(UTextBlock* T, const TCHAR* English) { Standing.Emplace(T, English); return T; }

UTextBlock* UA9MainMenuWidget::MakeText(const FString& Text, const FSlateFontInfo& InFont, const FLinearColor& Color)
{
	UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
	T->SetText(FText::FromString(A9Language::T(Text)));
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
	// Karakter hangi dünyadaysa o görünür (sahibin isteği, 28 Aralık 2026 06:29). Üç levhanın kadrajı aynıdır.
	static const TCHAR* const Worlds[] = { TEXT("T_A9_Menu_Dunya"), TEXT("T_A9_Menu_Ay"), TEXT("T_A9_Menu_Mars") };
	const int32 Here = UA9MenuSubsystem::PlayerWorld(); Moon = MakeImage(Tex(Worlds[Here]) ? Worlds[Here] : Worlds[1], TEXT("Ay"));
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
		UCanvasPanelSlot* S = AddBottom(TB, 98.f, -505.f, FVector2D(0.f, 0.f));   // dört başlıklı ana liste için
		S->SetAutoSize(false);
		S->SetSize(FVector2D(700.f, 140.f));
		UCanvasPanelSlot* A = TB->AddChildToCanvas(MakeText(TEXT("AETHER9"), Font(51.f, true, 58), ColIvory));
		A->SetAutoSize(true);
		UCanvasPanelSlot* B = TB->AddChildToCanvas(Fix(MakeText(TEXT("LUNAR EXPLORATION PROGRAM"), Font(14.f, false, 134), ColMuted), TEXT("LUNAR EXPLORATION PROGRAM")));
		B->SetPosition(FVector2D(3.f, 71.f));
		B->SetAutoSize(true);
		UCanvasPanelSlot* C = TB->AddChildToCanvas(Fix(MakeText(TEXT("Space is not your destination. It\u2019s your responsibility."), Font(16.f), ColIvory), TEXT("Space is not your destination. It\u2019s your responsibility.")));
		C->SetPosition(FVector2D(3.f, 101.f));
		C->SetAutoSize(true);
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
		UTextBlock* T = Fix(MakeText(TEXT("Back"), Font(15.f), ColMuted), TEXT("Back"));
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

	// ---- Klip kutusu: sağ üst, 16:9, ince çerçeve ----
	InsetFrame = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("KlipCerceve"));
	InsetFrame->SetBrushColor(FLinearColor(0.30f, 0.28f, 0.24f, 1.f));
	InsetFrame->SetPadding(FMargin(1.f));
	InsetFrame->SetVisibility(ESlateVisibility::HitTestInvisible);
	InsetFrame->SetRenderOpacity(0.f);
	InsetImage = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Klip"));
	InsetImage->SetColorAndOpacity(FLinearColor::White);
	InsetFrame->SetContent(InsetImage);
	{
		UCanvasPanelSlot* S = Content->AddChildToCanvas(InsetFrame);
		S->SetAnchors(FAnchors(1.f, 0.f, 1.f, 0.f));
		S->SetAlignment(FVector2D(1.f, 0.f));
		S->SetPosition(FVector2D(-100.f, 120.f));
		S->SetSize(FVector2D(722.f, 407.f));
	}

	// ---- Kariyer künyesi: aynı yerde, küçük resim ve daktilo satırları ----
	CardFrame = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("KariyerKunyesi"));
	CardFrame->SetBrush(FSlateRoundedBoxBrush(FLinearColor(0.006f, 0.007f, 0.006f, 0.86f), 3.f, ColLine, 1.f));
	CardFrame->SetPadding(FMargin(26.f, 22.f));
	CardFrame->SetVisibility(ESlateVisibility::Collapsed);
	CardStack = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("KunyeSatirlari"));
	CardFrame->SetContent(CardStack);
	{
		UCanvasPanelSlot* S = Content->AddChildToCanvas(CardFrame);
		S->SetAnchors(FAnchors(1.f, 0.f, 1.f, 0.f));
		S->SetAlignment(FVector2D(1.f, 0.f));
		S->SetPosition(FVector2D(-100.f, 120.f));
		S->SetAutoSize(true);
	}

	// ---- Tarih arşivi: panel açılınca menünün üstünü kaplar ----
	Archive = CreateWidget<UA9ArchiveWidget>(this, UA9ArchiveWidget::StaticClass());
	if (Archive)
	{
		Archive->Setup(MenuFont, [this](int32 Which)
		{
			if (UA9MenuSubsystem* O = Owner.Get()) { O->PlayUISound(Which == 0 ? EA9UISound::Focus : (Which == 1 ? EA9UISound::Confirm : EA9UISound::Back)); }
		});
		AddFull(Archive);
	}
	Codex = CreateWidget<UA9CodexWidget>(this, UA9CodexWidget::StaticClass());
	if (Codex)
	{
		Codex->Setup(MenuFont, [this](int32 Which)
		{
			if (UA9MenuSubsystem* O = Owner.Get()) { O->PlayUISound(Which == 0 ? EA9UISound::Focus : (Which == 1 ? EA9UISound::Confirm : EA9UISound::Back)); }
		});
		AddFull(Codex);
	}
	Personnel = CreateWidget<UA9CareerWidget>(this, UA9CareerWidget::StaticClass());
	if (Personnel)
	{
		Personnel->Setup(MenuFont, [this](int32 Which)
		{
			if (UA9MenuSubsystem* O = Owner.Get()) { O->PlayUISound(Which == 0 ? EA9UISound::Focus : (Which == 1 ? EA9UISound::Confirm : EA9UISound::Back)); }
		});
		AddFull(Personnel);
	}
	CrewCenter = CreateWidget<UA9CrewWidget>(this, UA9CrewWidget::StaticClass());
	if (CrewCenter)
	{
		CrewCenter->Setup(MenuFont, [this](int32 Which)
		{
			if (UA9MenuSubsystem* O = Owner.Get()) { O->PlayUISound(Which == 0 ? EA9UISound::Focus : (Which == 1 ? EA9UISound::Confirm : EA9UISound::Back)); }
		});
		AddFull(CrewCenter);
	}
	Letter = CreateWidget<UA9LetterWidget>(this, UA9LetterWidget::StaticClass());
	if (Letter) { AddFull(Letter); Letter->Close(); }

	// ---- Geçiş karartması: her şeyin üstünde ----
	BlackOut = MakeBlock(FLinearColor::Black);
	AddFull(BlackOut);
	LoadText = MakeText(TEXT("READING CAMPAIGN RECORD"), Font(16.f, false, 160), ColAmber);
	LoadText->SetVisibility(ESlateVisibility::Collapsed);
	{
		UBorder* Mid = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
		Mid->SetBrushColor(FLinearColor(0.f, 0.f, 0.f, 0.f));
		Mid->SetHorizontalAlignment(HAlign_Center);
		Mid->SetVerticalAlignment(VAlign_Center);
		Mid->SetVisibility(ESlateVisibility::HitTestInvisible);
		Mid->SetContent(LoadText);
		AddFull(Mid);
	}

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
	Row.Key = Label;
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

	for (const TPair<TWeakObjectPtr<UTextBlock>, FString>& X : Standing) { if (X.Key.IsValid()) { X.Key->SetText(FText::FromString(A9Language::T(X.Value))); } }   // dil değişmiş olabilir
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
		// En çok dört başlık (sahibinin kararı, 23.12.2026). Yeni bölümler Oyna'nın ya da Arşiv'in içine girer.
		AddRow(I::Play, K::Action, TEXT("Play Game"), bInFlight ? TEXT("Resume, or Start Another Mission") : TEXT("Select Mission Mode"));
		{
			A9Career::Refresh();
			const int32 New = A9Career::Unsigned() + A9Letters::Unread() + A9Codex::NewCount(A9Codex::Gather(GetWorld()));
			AddRow(I::Library, K::Action, TEXT("Archive"), New ? FString::Printf(TEXT("%d New"), New) : FString(TEXT("Codex, Personnel File, Letters, Films and Past Flights")));
		}
		AddRow(I::Options, K::Action, TEXT("Options"), TEXT("Video, Audio, Controls and Flight Settings"));
		AddRow(I::Exit, K::Action, TEXT("Exit Program"), TEXT("Return to Desktop"));
		break;

	case EA9MenuPanel::Library:
		{
			const int32 New = A9Codex::NewCount(A9Codex::Gather(GetWorld()));
			AddRow(I::Codex, K::Action, TEXT("Codex"), New ? FString::Printf(TEXT("%d New"), New) : FString(TEXT("Space, Your Ship, and What the Program Has Learned")));
		}
		{
			A9Career::Refresh();
			const int32 Wait = A9Career::Unsigned();
			AddRow(I::Personnel, K::Action, TEXT("Personnel File"), Wait ? FString::Printf(TEXT("%d to Sign"), Wait) : FString(TEXT("Certificates, Patches, Medals and Your Flight Suit")));
		}
		AddRow(I::Records, K::Action, TEXT("Flight Records"), TEXT("Review Previous Landings"));
		if (const int32 Post = A9Letters::Count(); Post > 0)
		{
			const int32 New = A9Letters::Unread();
			AddRow(I::Letters, K::Action, TEXT("Letters From Home"), New ? FString::Printf(TEXT("%d New"), New) : FString::Printf(TEXT("%d Letters Kept"), Post));
		}
		AddRow(I::Films, K::Action, TEXT("Film Archive"), TEXT("The Intro and Nine Short Films From the Program"));
		AddRow(I::Archive, K::Action, TEXT("Historical Missions"), TEXT("Real Missions From 1957 to 2026. Coming Soon"));
		break;

	case EA9MenuPanel::Play:
		// Yalnız iki dal (sahibin kararı, 28 Aralık 2026 06:29): kaldığın yerden sür, ya da görev seç. Gerisi bir alt sayfada durur.
		{
			FA9ExpeditionRecord Saved;
			if (bInFlight) { AddRow(I::Continue, K::Action, TEXT("Continue"), TEXT("Go Back to Where You Are")); }
			else if (A9ExpeditionSave::Read(Saved)) { AddRow(I::ContinueExpedition, K::Action, TEXT("Continue"), FString::Printf(TEXT("From %s, %s Into the Mission"), FA9ExpeditionRecord::PhaseTitle(Saved.Phase), *Saved.TimeText())); }
			else { AddRow(I::Expedition, K::Action, TEXT("Begin"), TEXT("Wake Up at Home. Florida, July 1969")); }
			AddRow(I::Choose, K::Action, TEXT("Choose a Mission"), TEXT("Every Flight, the Moonbase, Career and Your Records"));
		}
		break;

	case EA9MenuPanel::Choose:
		// Oyun evde başlar: ilk satır odur. Önceden ilk satır uzaydaki kokpitti ve oyun boşlukta açılıyordu (sahibin bulduğu hata, 27 Aralık 2026 13:32).
		{ FA9ExpeditionRecord Kept; if (!bInFlight && A9ExpeditionSave::Read(Kept)) { AddRow(I::Expedition, K::Action, TEXT("New Expedition"), TEXT("Leave Earth, Land on the Moon, Walk on It, and Come Home")); } }
		if (!bInFlight && A9FlightLog::GetStat(TEXT("School")) < 1.f)
		{
			// Hiç uçmamış oyuncu: önce okul. Bitince satır Single Mission sayfasında kalır.
			AddRow(I::School, K::Action, TEXT("Learn to Fly"), TEXT("Start Here. Four Minutes, One Button at a Time. Nothing Can Go Wrong"));
			Rows.Last().Param = FMath::Max(UA9MissionProgram::Find(TEXT("School")), 0);
		}
		if (!bInFlight && A9FlightLog::GetStat(TEXT("Landings")) < 1.f)
		{
			// Yeni kariyerin sırası: karanlık kokpit, sonra kısa bir iniş. İlk inişten sonra yerini "Continue" alır.
			const bool bDay = A9FlightLog::GetBest(TEXT("PowerUp")) == 0 && !A9FlightLog::GetQualifications().Contains(TEXT("PowerUp"));
			AddRow(I::NextStep, K::Action, bDay ? TEXT("Your First Day") : TEXT("Your First Landing"), bDay ? TEXT("Wake a Dark Cockpit With Houston, Then Fly It") : TEXT("The Last 900 m to the Moon. About Three Minutes"));
			Rows.Last().Param = FMath::Max(UA9MissionProgram::Find(bDay ? TEXT("PowerUp") : TEXT("Approach")), 0);
		}
		if (!bInFlight && bContinue) { AddRow(I::Continue, K::Action, TEXT("Powered Descent"), TEXT("Begin at Powered Descent, 900 m")); }
		if (bInFlight) { AddRow(I::ShowHints, K::Action, TEXT("Show Controls"), TEXT("Return and See the Buttons for What You Are Doing")); }
		if (bInFlight) { AddRow(I::Photo, K::Action, TEXT("Photo Mode"), TEXT("Stop the Flight and Move the Camera Freely. Also F9")); }
		if (bInFlight) { AddRow(I::Expedition, K::Action, TEXT("New Expedition"), TEXT("Abandon This Flight and Start From the Launch Pad")); }
		AddRow(I::NewMission, K::Action, TEXT("Moon and Home"), bInFlight ? TEXT("Abandon This Flight and Start in Lunar Orbit") : TEXT("The Short Mission: Land on the Moon, Then Bring Your Crew Home"));
		{
			const FA9BaseRecord& Base = A9LunarMemory::Get().Base;
			AddRow(I::Moonbase, K::Action, TEXT("Moonbase"), Base.bFounded ? FString::Printf(TEXT("Day %d. %d of 10 Buildings Work"), 1 + FMath::FloorToInt32(Base.Hours / 24.f), A9Base::RunningCount(Base)) : FString(TEXT("Print a Settlement From Lunar Soil. Land the Rest From Earth")));
		}
		AddRow(I::Career, K::Action, TEXT("Career"), FString::Printf(TEXT("Ten Flights Through the Space Race, 1957 to 1969. %d Complete"), UA9MissionProgram::CareerProgress()));
		AddRow(I::Crew, K::Action, TEXT("Crew Selection Center"), A9Crew::Summary());
		AddRow(I::Missions, K::Action, TEXT("Single Mission"), TEXT("Fly One Part of the Journey, or a Challenge"));
		AddRow(I::Campaigns, K::Action, TEXT("Campaign Records"), TEXT("Save, Load, or Start Another Campaign"));
		break;

	case EA9MenuPanel::Campaigns:
	case EA9MenuPanel::Campaign:
	case EA9MenuPanel::CampaignName:
	case EA9MenuPanel::CampaignDelete:
		BuildCampaignRows();
		break;

	case EA9MenuPanel::Missions:
		for (int32 m = 0; m < UA9MissionProgram::All().Num(); ++m) { if (!UA9MissionProgram::All()[m].bChallenge && !UA9MissionProgram::All()[m].bCareer && !UA9MissionProgram::All()[m].bVisit) { AddMissionRow(m); } }
		AddRow(I::Challenges, K::Action, TEXT("Challenges"), TEXT("Six Flights Where Something Is Already Wrong"));
		break;

	case EA9MenuPanel::Letters:
		for (int32 i = 0; i < A9Letters::All().Num(); ++i)
		{
			const FA9Letter& L = A9Letters::All()[i];
			const bool bHere = A9Letters::Here(i);
			AddRow(I::Letter, K::Action, bHere ? FString(L.Title) : FString(TEXT("Not Yet Written")), bHere ? FString::Printf(TEXT("%s%s, %s"), A9Letters::IsRead(i) ? TEXT("") : TEXT("New. "), L.From, L.Date) : FString(L.Needs), bHere);
			Rows.Last().Param = i;
		}
		break;

	case EA9MenuPanel::Films:
		AddRow(I::WatchIntro, K::Action, TEXT("Watch Intro"), O && !O->CanWatchIntro() ? TEXT("Available When No Flight Is in Progress") : TEXT("The Human Frontier, 1957 to 1969"), !O || O->CanWatchIntro());
		for (const FA9Film& F : UA9FilmSubsystem::All()) { AddRow(I::Film, K::Action, F.Title, F.Summary); Rows.Last().Param = F.No; }
		break;

	case EA9MenuPanel::Challenges:
		for (int32 m = 0; m < UA9MissionProgram::All().Num(); ++m) { if (UA9MissionProgram::All()[m].bChallenge) { AddMissionRow(m); } }
		break;

	case EA9MenuPanel::Career:
	{
		const int32 Done = UA9MissionProgram::CareerProgress();
		for (int32 c = 0; c < UA9MissionProgram::Career().Num(); ++c)
		{
			const FA9CareerStep& Q = UA9MissionProgram::Career()[c];
			const FA9MissionSpec& S = UA9MissionProgram::All()[FMath::Max(UA9MissionProgram::Find(Q.MissionId), 0)];
			const int32 Best = A9FlightLog::GetBest(Q.MissionId);
			const bool bOpen = c <= Done || Best > 0;
			AddRow(I::CareerStep, K::Action, FString::Printf(TEXT("%d   %s"), Q.Year, S.Title), FString::Printf(TEXT("%s      %s"), S.Summary, Best > 0 ? UA9MissionProgram::GradeName(Best) : TEXT("Next Flight")), bOpen);
			Rows.Last().Param = c;
		}
		break;
	}

	case EA9MenuPanel::LunarLog:
	{
		const FA9LunarMemoryRecord& M = A9LunarMemory::Get();
		AddRow(I::Signals, K::Action, TEXT("Old Signals"), FString::Printf(TEXT("%d of %d Found"), A9LunarMemory::FoundCount(), A9LunarMemory::Finds().Num()));
		if (M.Sites.Num() == 0) { AddRow(I::Info, K::Info, TEXT("No landing sites yet"), TEXT(""), true, TEXT("Finish a landing in the Expedition or Moon and Home")); }
		for (int32 n = M.Sites.Num() - 1, Shown = 0; n >= 0 && Shown < 8; --n, ++Shown)
		{
			const FA9MoonSite& Q = M.Sites[n];
			AddRow(I::Site, K::Action, FString::Printf(TEXT("%s   %s"), *Q.Title(), *Q.When.ToString(TEXT("%d.%m.%Y"))), FString::Printf(TEXT("Go Back.   %s   %d Samples   %.0f m Walked   %.0f m Driven"), *Q.Coordinates(), Q.Samples, Q.WalkedM, Q.DroveM));
			Rows.Last().Param = Q.Id;
		}
		break;
	}

	case EA9MenuPanel::Signals:
		for (int32 f = 0; f < A9LunarMemory::Finds().Num(); ++f)
		{
			const FA9Find& F = A9LunarMemory::Finds()[f];
			const bool bHave = (A9LunarMemory::Get().Found & (1 << f)) != 0;
			AddRow(I::Info, K::Info, bHave ? FString(F.Name) : FString::Printf(TEXT("Signal %d"), f + 1), TEXT(""), true, bHave ? FString(F.Story) : FString(TEXT("Not found. Use the receiver on the surface")));
			if (bHave) { AddRow(I::Info, K::Info, TEXT("In real history"), TEXT(""), true, F.History); }
		}
		break;

	case EA9MenuPanel::Statistics:
	{
		auto Num = [](const TCHAR* Name, const TCHAR* Format)
		{
			const float V = A9FlightLog::GetStat(Name);
			const FString F(Format);
			return V < 0.f ? FString(TEXT("-")) : F.Replace(TEXT("#"), *((F.Contains(TEXT("m/s")) || F.Contains(TEXT(" g"))) ? FString::Printf(TEXT("%.2f"), V) : FString::Printf(TEXT("%.0f"), V)));
		};
		const float Tries = FMath::Max(A9FlightLog::GetStat(TEXT("LandingTries")), 0.f), Good = FMath::Max(A9FlightLog::GetStat(TEXT("Landings")), 0.f);
		AddRow(I::Info, K::Info, TEXT("Career"), TEXT(""), true, FString::Printf(TEXT("%d of %d flights"), UA9MissionProgram::CareerProgress(), UA9MissionProgram::Career().Num()));
		AddRow(I::Info, K::Info, TEXT("Moon landings"), TEXT(""), true, FString::Printf(TEXT("%.0f of %.0f tries"), Good, Tries));
		AddRow(I::Info, K::Info, TEXT("Softest landing"), TEXT(""), true, Num(TEXT("SoftestMs"), TEXT("# m/s")));
		AddRow(I::Info, K::Info, TEXT("Closest to the beacons"), TEXT(""), true, Num(TEXT("ClosestM"), TEXT("# m")));
		{
			const float Fuel = A9FlightLog::GetStat(TEXT("MostFuel"));
			AddRow(I::Info, K::Info, TEXT("Most fuel left"), TEXT(""), true, Fuel < 0.f ? FString(TEXT("-")) : FString::Printf(TEXT("%.0f%%"), Fuel * 100.f));
		}
		AddRow(I::Info, K::Info, TEXT("Launches to orbit"), TEXT(""), true, Num(TEXT("Launches"), TEXT("#")));
		AddRow(I::Info, K::Info, TEXT("Dockings"), TEXT(""), true, Num(TEXT("Dockings"), TEXT("#")));
		AddRow(I::Info, K::Info, TEXT("Softest docking"), TEXT(""), true, Num(TEXT("SoftestDock"), TEXT("# m/s")));
		AddRow(I::Info, K::Info, TEXT("Splashdowns"), TEXT(""), true, Num(TEXT("Splashdowns"), TEXT("#")));
		AddRow(I::Info, K::Info, TEXT("Gentlest re-entry"), TEXT(""), true, Num(TEXT("LowestPeakG"), TEXT("# g")));
		AddRow(I::Info, K::Info, TEXT("Lunar samples"), TEXT(""), true, Num(TEXT("Samples"), TEXT("#")));
		AddRow(I::Info, K::Info, TEXT("Walked on the Moon"), TEXT(""), true, Num(TEXT("Walked"), TEXT("# m")));
		AddRow(I::Info, K::Info, TEXT("Faults handled"), TEXT(""), true, Num(TEXT("Faults"), TEXT("#")));
		break;
	}

	case EA9MenuPanel::Briefing:
	{
		const FA9MissionSpec& S = UA9MissionProgram::All()[BriefIndex];
		if (Header) { Header->SetText(FText::FromString(A9Language::T(S.Title))); }
		if (S.bHorizon)
		{
			// Kilit ekranı: her satır kalıcı kayıttan okunan gerçek durum.
			const FA9LunarMemoryRecord& M = A9LunarMemory::Get();
			if (M.Horizon.bAuthorized)
			{
				if (Header) { Header->SetText(FText::FromString(A9Language::T(TEXT("Operation Dark Horizon: Authorized")))); }
				AddRow(I::Info, K::Info, TEXT("Classified"), TEXT(""), true, TEXT("Everything you built made this possible"));
				AddRow(I::Info, K::Info, TEXT("Where"), TEXT(""), true, S.Situation);
				AddRow(I::Info, K::Info, TEXT("Why"), TEXT(""), true, TEXT("A radio telescope that Earth's noise cannot reach, and ground nobody has seen up close"));
				AddRow(I::Info, K::Info, TEXT("Your task"), TEXT(""), true, S.Objective);
			}
			else
			{
				TArray<FA9Requirement> Need;
				A9Horizon::Requirements(M, Need);
				for (const FA9Requirement& X : Need) { AddRow(I::Info, K::Info, X.Name, TEXT(""), true, (X.bMet ? FString(TEXT("READY   ")) : FString::Printf(TEXT("%.0f%%   "), FMath::FloorToFloat(X.Progress * 100.f))) + X.Now); }
			}
			const FString Why = UA9MissionProgram::LockReason(BriefIndex);
			AddRow(I::Begin, K::Action, TEXT("Begin Mission"), Why.IsEmpty() ? FString(TEXT("You Are Go")) : Why, Why.IsEmpty());
			break;
		}
		if (UA9MissionProgram::Career().IsValidIndex(CareerIndex))
		{
			const FA9CareerStep& Q = UA9MissionProgram::Career()[CareerIndex];
			AddRow(I::Info, K::Info, TEXT("In real history"), TEXT(""), true, Q.RealDate);
			AddRow(I::Info, K::Info, TEXT(""), TEXT(""), true, Q.RealEvent);
			AddRow(I::Info, K::Info, TEXT("This flight"), TEXT(""), true, TEXT("Fiction, set in the alternate history of Aether9"));
		}
		AddRow(I::Info, K::Info, TEXT("Situation"), TEXT(""), true, S.Situation);
		AddRow(I::Info, K::Info, TEXT("Your task"), TEXT(""), true, S.Objective);
		AddRow(I::Info, K::Info, TEXT("Limits"), TEXT(""), true, S.Limits);
		AddRow(I::Info, K::Info, TEXT("Best result"), TEXT(""), true, UA9MissionProgram::GradeName(A9FlightLog::GetBest(S.Id)));
		AddRow(I::FlightModel, K::Stepper, TEXT("Flight Model"), TEXT(""));
		AddRow(I::Begin, K::Action, bInFlight ? TEXT("Abandon Flight and Begin") : TEXT("Begin Mission"), S.bReturnHome ? TEXT("Leave Earth. Explore the Unknown. Bring Your Crew Home.") : TEXT("You Are Go"));
		break;
	}

	case EA9MenuPanel::Debrief:
	{
		UA9MissionProgram* Program = GetWorld() ? GetWorld()->GetSubsystem<UA9MissionProgram>() : nullptr;
		if (Program) { for (const TPair<FString, FString>& Row : Program->GetDebrief()) { AddRow(I::Info, K::Info, Row.Key, TEXT(""), true, Row.Value); } }
		if (Program && Program->GetActive() && Program->GetActive()->bCareer) { AddRow(I::Career, K::Action, TEXT("Continue Career"), TEXT("See the Next Flight")); }
		AddRow(I::Missions, K::Action, TEXT("Next Mission"), TEXT("Choose Another Flight"));
		AddRow(I::Qualifications, K::Action, TEXT("Qualifications"), TEXT("What You Have Proved, and What Is Left"));
		break;
	}

	case EA9MenuPanel::Qualifications:
	{
		const TArray<FString> Have = A9FlightLog::GetQualifications();
		AddRow(I::Info, K::Info, TEXT("Rank"), TEXT(""), true, FString::Printf(TEXT("%s      %d of %d"), UA9MissionProgram::RankName(Have.Num()), Have.Num(), UA9MissionProgram::Qualifications().Num()));
		for (const UA9MissionProgram::FQualification& Q : UA9MissionProgram::Qualifications())
		{
			AddRow(I::Info, K::Info, Q.Name, TEXT(""), true, FString::Printf(TEXT("%s%s"), Have.Contains(Q.Id) ? TEXT("Earned      ") : TEXT("Open      "), Q.How));
		}
		break;
	}

	case EA9MenuPanel::Settings:
		AddRow(I::Language, K::Stepper, TEXT("Language"), TEXT("Menus, Screens and Instructions"));
		AddRow(I::SubtitleLanguage, K::Stepper, TEXT("Subtitles In"), TEXT("Turn Them On in Audio, Subtitles"));
		AddRow(I::Video, K::Action, TEXT("Video"), TEXT("Graphics Quality, Resolution and Window"));
		AddRow(I::Audio, K::Action, TEXT("Audio"), TEXT("Volume and Radio Captions"));
		AddRow(I::Controls, K::Action, TEXT("Controls"), TEXT("Controller and Keyboard"));
		AddRow(I::Flight, K::Action, TEXT("Flight"), TEXT("Flight Model and Mission Guide"));
		AddRow(I::Helmet, K::Action, TEXT("Helmet"), TEXT("Wear the Helmet, Visor Reflections and Effects"));
		AddRow(I::Cameras, K::Action, TEXT("Cameras"), TEXT("Camera Keys, Speed, Distance and the Window Sight"));
		AddRow(I::Credits, K::Action, TEXT("Credits"), TEXT("The People and Tools Behind AETHER9"));
		break;

	case EA9MenuPanel::Video:
		AddRow(I::Quality, K::Stepper, TEXT("Graphics Quality"), TEXT("Lower This First If the Picture Is Not Smooth"));
		AddRow(I::Resolution, K::Stepper, TEXT("Resolution"), TEXT("Confirm to Apply. Borderless Always Uses the Desktop Resolution"));
		AddRow(I::WindowMode, K::Stepper, TEXT("Window Mode"), TEXT("Confirm to Apply"));
		AddRow(I::FrameLimit, K::Stepper, TEXT("Frame Limit"), TEXT("Limit the Frame Rate to Reduce Heat and Noise"));
		AddRow(I::VSync, K::Stepper, TEXT("VSync"), TEXT("Removes Tearing. May Lower the Frame Rate"));
		AddRow(I::Display, K::Action, TEXT("Advanced"), TEXT("Anti-Aliasing, Textures, Shadows, Effects and Post-Processing"));
		break;

	case EA9MenuPanel::Display:
		AddRow(I::Upscaler, K::Stepper, TEXT("Upscaling"), TEXT("How the Picture Is Enlarged to Your Screen"));
		AddRow(I::AntiAliasing, K::Stepper, TEXT("Anti-Aliasing"), TEXT("Smoother Edges"));
		AddRow(I::Textures, K::Stepper, TEXT("Texture Quality"), TEXT("Higher Uses More Graphics Memory"));
		AddRow(I::Shadows, K::Stepper, TEXT("Shadow Quality"), TEXT("Sharper Sunlight Edges"));
		AddRow(I::Effects, K::Stepper, TEXT("Effects Quality"), TEXT("Dust, Plasma and Spray"));
		AddRow(I::MotionBlur, K::Stepper, TEXT("Motion Blur"), TEXT("Only in the Outside Flight Camera"));
		AddRow(I::PostProcess, K::Stepper, TEXT("Post-Processing"), TEXT("Bloom, Grain and Lens Effects"));
		break;

	case EA9MenuPanel::Helmet:
		AddRow(I::HelmetOn, K::Stepper, TEXT("Helmet"), TEXT("Also H on the Keyboard, or Press the Left Stick"));
		AddRow(I::Reflections, K::Stepper, TEXT("Visor Reflections"), TEXT("The Cabin, Faintly Mirrored in the Glass"));
		AddRow(I::HelmetEffects, K::Stepper, TEXT("Visor Effects"), TEXT("Scratches, Breath Fog and Glare"));
		break;

	case EA9MenuPanel::Cameras:
		AddRow(I::CameraKey, K::Stepper, TEXT("Camera Key"), TEXT("Next Camera. F1 to F5 and F7 Choose One Directly, B Returns to the Cockpit"));
		AddRow(I::CameraPad, K::Stepper, TEXT("Controller Button"), TEXT("Next Camera. The Opposite Direction Returns to the Cockpit"));
		AddRow(I::CameraSpeed, K::Stepper, TEXT("Camera Speed"), TEXT("Window and Outside Views. The Cockpit Has Its Own Look Speed"));
		AddRow(I::CameraDistance, K::Stepper, TEXT("Outside Distance"), TEXT("Zoom With the Wheel, or Hold RB and Use the Right Stick"));
		AddRow(I::CameraBlend, K::Stepper, TEXT("Transitions"), TEXT("Glide Between Views, or Cut"));
		AddRow(I::WindowSight, K::Stepper, TEXT("Window Sight"), TEXT("Guided Shows Everything, Standard the Essentials, Advanced Leaves the Glass Clear"));
		break;

	case EA9MenuPanel::Audio:
		AddRow(I::Volume, K::Slider, TEXT("Master Volume"), TEXT("Overall Loudness"));
		AddRow(I::SoundOut, K::Stepper, TEXT("Listening With"), TEXT("Headphones Place Every Machine Around You"));
		AddRow(I::SoundRange, K::Stepper, TEXT("Loud and Quiet"), TEXT("Evening Softens the Loud Moments and Lifts the Quiet Ones"));
		AddRow(I::AlarmLevel, K::Stepper, TEXT("Alarms"), TEXT("The Master Alarm. The Lamp Still Lights When This Is Off"));
		AddRow(I::CommLevel, K::Stepper, TEXT("Mission Radio"), TEXT("Calls From Mission Control"));
		AddRow(I::AmbientLevel, K::Stepper, TEXT("Ambient"), TEXT("Cabin, Suit and Station Air"));
		AddRow(I::BreathLevel, K::Stepper, TEXT("Helmet Breathing"), TEXT("Your Own Breath Inside the Helmet. 0 Turns It Off"));
		AddRow(I::TalkPage, K::Action, TEXT("Talk to Houston"), TEXT("Microphone, Languages and Voices"));
		AddRow(I::RadioLevel, K::Stepper, TEXT("World Radio"), TEXT("The Music Receiver. Open It in Flight With J"));
		AddRow(I::MissionMusic, K::Stepper, TEXT("Mission Music"), TEXT("One Piece for Each Part of the Journey. Silence Is the Standard"));
		AddRow(I::MusicLevel, K::Stepper, TEXT("Mission Music Level"), TEXT("Loudness of the Mission Music"));
		AddRow(I::RadioDuck, K::Stepper, TEXT("Lower Music for the Mission"), TEXT("Quieter During Launch and Landing. Off During an Alarm"));
		AddRow(I::RadioEra, K::Stepper, TEXT("Radio Era"), TEXT("Historical Leaves Out Every Modern Station"));
		AddRow(I::SubPage, K::Action, TEXT("Subtitles"), TEXT("On or Off, Size, Background, Color and Names"));
		break;

	case EA9MenuPanel::Flight:
		AddRow(I::FlightModel, K::Stepper, TEXT("Flight Model"), TEXT(""));
		AddRow(I::FlightControl, K::Stepper, TEXT("Flight Control"), TEXT("Assisted Levels Itself. Realistic Holds the Attitude. Precision Turns Slowly"));
		AddRow(I::Thruster, K::Stepper, TEXT("Thruster Response"), TEXT("How Fast the Ship Turns for the Same Stick"));
		AddRow(I::Guide, K::Stepper, TEXT("Mission Guide"), TEXT("Minimal: Cockpit Text and Radio. Full: Direction Arrows as Well"));
		AddRow(I::Cinematics, K::Stepper, TEXT("Cinematic Moments"), TEXT("Short Outside Views at Key Moments. Skip With Enter, Space or A"));
		break;

	case EA9MenuPanel::Subtitles:
		AddRow(I::Captions, K::Stepper, TEXT("Subtitles"), TEXT("Every Spoken Line: Radio, Crew, Tapes and Houston"));
		AddRow(I::SubSize, K::Stepper, TEXT("Text Size"), TEXT("Extra Large Is the Size Recommended for a Television"));
		AddRow(I::SubBack, K::Stepper, TEXT("Background"), TEXT("A Shadow Behind the Words"));
		AddRow(I::SubColor, K::Stepper, TEXT("Text Color"), TEXT("Color of the Words"));
		AddRow(I::SubContrast, K::Stepper, TEXT("Text Contrast"), TEXT("High Adds a Strong Outline and a Dark Background"));
		AddRow(I::SubNames, K::Stepper, TEXT("Speaker Names"), TEXT("Thin Lines Beside the Name Mean Radio, Two Dots Mean a Recording"));
		AddRow(I::SubHues, K::Stepper, TEXT("Name Colors"), TEXT("Each Speaker Has a Quiet Color"));
		AddRow(I::SubArrow, K::Stepper, TEXT("Speaker Direction"), TEXT("An Arrow When the Speaker Is Outside Your View"));
		break;

	case EA9MenuPanel::Talk:
		AddRow(I::TalkMic, K::Stepper, TEXT("Microphone"), TEXT("Hold Right Ctrl, or LB and RB Together, and Ask. Nothing Leaves This Computer"));
		AddRow(I::TalkDevice, K::Stepper, TEXT("Device"), TEXT("Which Microphone to Use"));
		AddRow(I::TalkAsk, K::Stepper, TEXT("You Speak"), TEXT("The Language of Your Questions. Windows Must Have It Installed"));
		AddRow(I::TalkAnswer, K::Stepper, TEXT("Houston Speaks"), TEXT("The Language of the Answers"));
		AddRow(I::TalkText, K::Stepper, TEXT("Show the Words"), TEXT("Your Question and the Answer as Text"));
		AddRow(I::TalkVoice, K::Stepper, TEXT("Spoken Answers"), TEXT("Uses the Voices That Windows Has"));
		AddRow(I::TalkSpeed, K::Stepper, TEXT("Speaking Speed"), TEXT("Five Is Normal"));
		break;

	case EA9MenuPanel::Gamepad:
		AddRow(I::PadNames, K::Stepper, TEXT("Button Names"), TEXT("Automatic Follows the Controller That Is Plugged In"));
		AddRow(I::PadRumble, K::Stepper, TEXT("Vibration"), TEXT("Engine, Touchdown, Docking and Alarms"));
		AddRow(I::PadMotor, K::Stepper, TEXT("Engine Vibration"), TEXT("How Much of the Engine Reaches Your Hands"));
		AddRow(I::PadRoad, K::Stepper, TEXT("Road Vibration"), TEXT("How Much of the Road Reaches Your Hands"));
		AddRow(I::PadTrigger, K::Stepper, TEXT("Trigger Resistance"), TEXT("Pedals Push Back. DualSense With a Cable Only"));
		AddRow(I::PadSwap, K::Stepper, TEXT("Sticks"), TEXT("Swapped: Look With the Left Stick, Fly and Walk With the Right"));
		AddRow(I::PadInner, K::Stepper, TEXT("Dead Zone"), TEXT("Raise This If the View Moves by Itself"));
		AddRow(I::PadOuter, K::Stepper, TEXT("Outer Dead Zone"), TEXT("Raise This If Full Stick Never Gives Full Speed"));
		AddRow(I::PadFlightCurve, K::Stepper, TEXT("Flight Stick"), TEXT("Soft Is Finer Near the Center"));
		AddRow(I::PadLookCurve, K::Stepper, TEXT("Look Stick"), TEXT("Soft Is Finer Near the Center"));
		AddRow(I::PadLookX, K::Stepper, TEXT("Turn Speed"), TEXT("Looking Left and Right With the Controller"));
		AddRow(I::PadLookY, K::Stepper, TEXT("Look Up Speed"), TEXT("Looking Up and Down With the Controller"));
		AddRow(I::PadInvertY, K::Stepper, TEXT("Invert Y-Axis"), TEXT("Camera: Up on the Stick Looks Down"));
		AddRow(I::PadInvertX, K::Stepper, TEXT("Invert X-Axis"), TEXT("Camera: Right on the Stick Looks Left"));
		AddRow(I::PadSmooth, K::Stepper, TEXT("Smoothing"), TEXT("Adds a Small Delay. Off Is the Most Direct"));
		AddRow(I::PadTrigLow, K::Stepper, TEXT("Trigger Start"), TEXT("How Far a Trigger Moves Before It Counts"));
		AddRow(I::PadTrigHigh, K::Stepper, TEXT("Trigger Full"), TEXT("Where a Trigger Counts as Fully Pressed"));
		AddRow(I::PadCalibrate, K::Action, TEXT("Center the Sticks"), TEXT("Let Go of Both Sticks, Then Confirm. Takes One Second"));
		break;

	case EA9MenuPanel::Controls:
	{
		static const TCHAR* Pad[11][2] = {
			{ TEXT("Left Stick"), TEXT("Pitch and roll") }, { TEXT("X  /  B"), TEXT("Yaw left / right") }, { TEXT("RT  /  LT"), TEXT("Throttle up / down") },
			{ TEXT("A"), TEXT("Silence master alarm") }, { TEXT("D-Pad Left  /  Right"), TEXT("Computer RSET / PRO") }, { TEXT("View"), TEXT("Next computer readout     hold: world radio") },
			{ TEXT("RB  (hold)"), TEXT("Look at the computer") }, { TEXT("LB  (hold)   Y  (lock)"), TEXT("Panel mode: stick to choose, A to use, X for guards") },
			{ TEXT("D-Pad Up  /  Down"), TEXT("Next camera / cockpit") }, { TEXT("L3  /  R3"), TEXT("Helmet on or off / recentre view") }, { TEXT("Menu"), TEXT("Pause") } };
		static const TCHAR* Key[11][2] = {
			{ TEXT("W  S  A  D"), TEXT("Pitch and roll") }, { TEXT("Q  /  E"), TEXT("Yaw left / right") }, { TEXT("Shift  /  Ctrl"), TEXT("Throttle up / down") },
			{ TEXT("R"), TEXT("Silence alarm and computer RSET") }, { TEXT("Enter"), TEXT("Computer PRO") }, { TEXT("Mouse"), TEXT("Look") },
			{ TEXT("Right Mouse  /  F"), TEXT("Look at the computer") }, { TEXT("Space  (hold)   Tab  (lock)"), TEXT("Panel mode: click a switch, wheel turns a knob") },
			{ TEXT("V  /  B     F1 - F5, F7"), TEXT("Next camera / cockpit     choose") }, { TEXT("H  /  C"), TEXT("Helmet on or off / recentre view") }, { TEXT("Esc  /  M"), TEXT("Pause") } };
		AddRow(I::Gamepad, K::Action, TEXT("Controller Settings"), TEXT("Sticks, Triggers, Vibration and Button Names"));
		AddRow(I::InvertPitch, K::Stepper, TEXT("Invert Pitch"), TEXT("Flight Stick Only. The Camera Has Its Own Invert Settings"));
		AddRow(I::PadInvertY, K::Stepper, TEXT("Invert Y-Axis"), TEXT("Camera: Up on the Stick Looks Down"));
		AddRow(I::PadInvertX, K::Stepper, TEXT("Invert X-Axis"), TEXT("Camera: Right on the Stick Looks Left"));
		AddRow(I::LookSpeed, K::Stepper, TEXT("Look Speed"), TEXT("How Fast the View Turns"));
		AddRow(I::Device, K::Stepper, TEXT("Layout"), TEXT("Show Controller or Keyboard"));
		for (int32 i = 0; i < 11; ++i)
		{
			const TCHAR* const* R = bControlsGamepad ? Pad[i] : Key[i];
			AddRow(I::Info, K::Info, bControlsGamepad ? A9Gamepad::Names(R[0]) : FString(R[0]), TEXT(""), true, bControlsGamepad ? A9Gamepad::Names(R[1]) : FString(R[1]));
		}
		break;
	}

	case EA9MenuPanel::Records:
	{
		const TArray<FA9FlightLogEntry> Log = A9FlightLog::Load();
		const int32 Earned = A9FlightLog::GetQualifications().Num();
		AddRow(I::Qualifications, K::Action, TEXT("Qualifications"), FString::Printf(TEXT("%s. %d of %d Earned"), UA9MissionProgram::RankName(Earned), Earned, UA9MissionProgram::Qualifications().Num()));
		AddRow(I::Statistics, K::Action, TEXT("Statistics"), TEXT("Totals and Personal Records"));
		AddRow(I::LunarLog, K::Action, TEXT("Lunar Log"), FString::Printf(TEXT("%d Landing Sites. The Moon Keeps What You Leave"), A9LunarMemory::Get().Sites.Num()));
		int32 Count[4] = { 0, 0, 0, 0 };
		float Best = -1.f;
		for (const FA9FlightLogEntry& E : Log)
		{
			++Count[FMath::Clamp<int32>(E.Verdict, 0, 3)];
			if (E.Mission == 0 && E.Verdict == 1 && (Best < 0.f || FMath::Abs(E.VerticalSpeed) < Best)) { Best = FMath::Abs(E.VerticalSpeed); }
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
			if (E.Mission == 1)
			{
				static const TCHAR* Fates[] = { TEXT(""), TEXT(""), TEXT(", skipped out"), TEXT(", g limit"), TEXT(", heat shield"), TEXT(", chutes torn") };
				AddRow(I::Info, K::Info, E.When.ToFormattedString(TEXT("%d %b %Y   %H:%M")), TEXT(""), true,
					FString::Printf(TEXT("Earth Return, %s%s      %.1f m/s      Peak %.1f g      %s"), E.Verdict == 1 ? TEXT("success") : (E.Verdict == 2 ? TEXT("hard splashdown") : TEXT("failed")),
						Fates[FMath::Clamp<int32>(E.Reason, 0, 5)], FMath::Abs(E.VerticalSpeed), E.HorizontalSpeed, E.bAssisted ? TEXT("Guided") : TEXT("Unassisted")));
				continue;
			}
			const FString Reason = Reasons[FMath::Clamp<int32>(E.Reason, 0, 5)];
			AddRow(I::Info, K::Info, E.When.ToFormattedString(TEXT("%d %b %Y   %H:%M")), TEXT(""), true,
				FString::Printf(TEXT("%s%s%s      %.1f m/s      Fuel %.0f %%      %s"), Verdicts[FMath::Clamp<int32>(E.Verdict, 0, 3)],
					Reason.IsEmpty() ? TEXT("") : TEXT(", "), *Reason, FMath::Abs(E.VerticalSpeed), E.FuelFraction * 100.f, E.bAssisted ? TEXT("Guided") : TEXT("Unassisted")));
		}
		break;
	}

	case EA9MenuPanel::Credits:
		AddRow(I::Info, K::Info, TEXT("Direction and design"), TEXT(""), true, TEXT("Alpis Bayram"));
		AddRow(I::Info, K::Info, TEXT("Systems, art and audio"), TEXT(""), true, TEXT("Built with Claude (Anthropic)"));
		AddRow(I::Info, K::Info, TEXT("Menu artwork"), TEXT(""), true, TEXT("AI-generated image, directed by Alpis Bayram"));
		AddRow(I::Info, K::Info, TEXT("Narrator and radio voices"), TEXT(""), true, TEXT("Synthetic speech, Kokoro (Apache 2.0)"));
		AddRow(I::Info, K::Info, TEXT("Music"), TEXT(""), true, TEXT("Written and recorded for Aether9 with VSCO 2 Community Edition samples (CC0). Bach and Debussy scores: Mutopia Project (CC0)"));
		AddRow(I::Info, K::Info, TEXT("Offline speech recognition"), TEXT(""), true, TEXT("whisper.cpp, The ggml authors (MIT)"));
		AddRow(I::Info, K::Info, TEXT("Motion capture"), TEXT(""), true, TEXT("Anderson Rohr"));
		AddRow(I::Info, K::Info, TEXT("Film pictures"), TEXT(""), true, TEXT("AI-generated with Google Gemini, directed by Alpis Bayram"));
		AddRow(I::Info, K::Info, TEXT("Moon and Earth data"), TEXT(""), true, TEXT("NASA, NASA/GSFC/Arizona State University (LROC), LOLA"));
		AddRow(I::Info, K::Info, TEXT("Archive models and pictures"), TEXT(""), true, TEXT("NASA 3D Resources, and drawings made for this game"));
		AddRow(I::Info, K::Info, TEXT("Typeface"), TEXT(""), true, TEXT("Archivo (SIL Open Font License)"));
		AddRow(I::Info, K::Info, TEXT("Upscaling"), TEXT(""), true, TEXT("AMD FSR 4.1.2 plugin, Advanced Micro Devices, Inc. (MIT)"));
		AddRow(I::Info, K::Info, TEXT("Engine"), TEXT(""), true, TEXT("Unreal Engine 5.8"));
		AddRow(I::Info, K::Info, TEXT("Notice"), TEXT(""), true, TEXT("The story is fictional. Historical Missions describes real flights"));
		break;
	}

	const bool bArchive = Panel == EA9MenuPanel::Archive;
	if (Archive && bArchive != Archive->IsVisible())
	{
		if (bArchive) { Archive->Open(); } else { Archive->Close(); }
	}
	const bool bFile = Panel == EA9MenuPanel::Personnel || Panel == EA9MenuPanel::Join;
	if (Personnel && bFile != Personnel->IsVisible()) { if (Panel == EA9MenuPanel::Join) { Personnel->OpenForm(); } else if (bFile) { Personnel->Open(); } else { Personnel->Close(); } }
	const bool bCodex = Panel == EA9MenuPanel::Codex;
	if (Codex && bCodex != Codex->IsVisible()) { if (bCodex) { Codex->Open(); } else { Codex->Close(); } }
	const bool bCrew = Panel == EA9MenuPanel::Crew;
	if (CrewCenter && bCrew != CrewCenter->IsVisible()) { if (bCrew) { CrewCenter->Open(); } else { CrewCenter->Close(); } }
	if (Content) { Content->SetVisibility(bArchive || bFile || bCodex || bCrew ? ESlateVisibility::Collapsed : ESlateVisibility::SelfHitTestInvisible); }
	if (TitleBlock) { TitleBlock->SetVisibility(bMain ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed); }
	if (UCanvasPanelSlot* S = Divider ? Cast<UCanvasPanelSlot>(Divider->Slot) : nullptr) { S->SetSize(FVector2D(bMain ? 358.f : 760.f, 1.f)); }

	// Panelde son seçilen satır; yoksa ilk seçilebilir satır
	const int32* Saved = LastIndex.Find(static_cast<uint8>(Panel));
	Index = Saved && Rows.IsValidIndex(*Saved) && Rows[*Saved].IsSelectable() ? *Saved : INDEX_NONE;
	if (Index == INDEX_NONE && Panel == EA9MenuPanel::Briefing) { Index = Rows.IndexOfByPredicate([](const FA9MenuRow& R) { return R.Item == EA9MenuItem::Begin; }); }
	if (Index == INDEX_NONE && Panel == EA9MenuPanel::Career) { Index = FMath::Min(UA9MissionProgram::CareerProgress(), Rows.Num() - 1); }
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
	SlotNote.Reset();
	LastIndex.Reset();
	PendingAction = nullptr;
	bDraggingVolume = false;
	BlackAlpha = 1.f;
	BlackTarget = 0.f;
	BlackSpeed = (Owner.IsValid() && Owner->IsSessionActive()) ? 4.f : 1.1f;
	PanelFade = 1.f;
	if (const UA9MissionProgram* Program = GetWorld() ? GetWorld()->GetSubsystem<UA9MissionProgram>() : nullptr; Program && Program->HasDebrief() && Owner.IsValid() && !Owner->IsSessionActive())
	{
		Panel = EA9MenuPanel::Debrief;   // görevden dönüldü: önce değerlendirme
	}
	else if (FA9LunarMemoryRecord& Memory = A9LunarMemory::Get(); Memory.Horizon.bAuthorized && !Memory.Horizon.bBriefed && Owner.IsValid() && !Owner->IsSessionActive())
	{
		// Yetki verildikten sonraki ilk menü: gizli görev brifingi bir kez kendiliğinden açılır.
		Memory.Horizon.bBriefed = true;
		A9LunarMemory::Save();
		BriefIndex = FMath::Max(UA9MissionProgram::Find(TEXT("DarkHorizon")), 0);
		CareerIndex = INDEX_NONE;
		Panel = EA9MenuPanel::Briefing;
	}
	BuildRows();
}

void UA9MainMenuWidget::ShowBriefing(int32 MissionIndex)
{
	BriefIndex = FMath::Clamp(MissionIndex, 0, UA9MissionProgram::All().Num() - 1);
	OpenPanel(EA9MenuPanel::Briefing);
}

void UA9MainMenuWidget::AddMissionRow(int32 MissionIndex)
{
	const FA9MissionSpec& S = UA9MissionProgram::All()[MissionIndex];
	const int32 Best = A9FlightLog::GetBest(S.Id);
	if (const FString Why = UA9MissionProgram::LockReason(MissionIndex); !Why.IsEmpty()) { AddRow(EA9MenuItem::Mission, EA9MenuRowKind::Action, S.Title, Why); Rows.Last().Param = MissionIndex; return; }
	AddRow(EA9MenuItem::Mission, EA9MenuRowKind::Action, S.Title, Best > 0 ? FString::Printf(TEXT("%s      Best: %s"), S.Summary, UA9MissionProgram::GradeName(Best)) : FString(S.Summary));
	Rows.Last().Param = MissionIndex;
}

EA9MenuPanel UA9MainMenuWidget::ParentPanel() const
{
	if (Panel == EA9MenuPanel::Briefing && CareerIndex >= 0) { return EA9MenuPanel::Career; }
	if (Panel == EA9MenuPanel::Briefing) { return UA9MissionProgram::All()[BriefIndex].bChallenge ? EA9MenuPanel::Challenges : EA9MenuPanel::Missions; }
	return ParentOf(Panel);
}

void UA9MainMenuWidget::OpenPanel(EA9MenuPanel NewPanel)
{
	if (Panel == EA9MenuPanel::Debrief)
	{
		if (UA9MissionProgram* Program = GetWorld() ? GetWorld()->GetSubsystem<UA9MissionProgram>() : nullptr) { Program->ClearDebrief(); }
	}
	LastIndex.Add(static_cast<uint8>(Panel), Index);
	if (NewPanel != EA9MenuPanel::Briefing) { CareerIndex = -1; }
	Panel = NewPanel;
	SlotNote.Reset();
	if (Panel == EA9MenuPanel::Campaigns) { ReadSlots(); }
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
	case EA9MenuItem::Language: return A9Language::Label(false);
	case EA9MenuItem::SubtitleLanguage: return A9Language::Label(true);
	case EA9MenuItem::SoundOut: return A9Sound::Label(0);
	case EA9MenuItem::AlarmLevel: return A9Sound::Label(1);
	case EA9MenuItem::SoundRange: return A9Sound::Label(2);
	case EA9MenuItem::FlightModel: return O->GetAssistLabel();
	case EA9MenuItem::Guide: return O->GetGuideLabel();
	case EA9MenuItem::RadioLevel:
	case EA9MenuItem::MusicLevel:
	case EA9MenuItem::AmbientLevel:
	case EA9MenuItem::CommLevel:
	case EA9MenuItem::BreathLevel:
	case EA9MenuItem::MissionMusic:
	case EA9MenuItem::RadioDuck:
	case EA9MenuItem::RadioEra:
	{
		const UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this);
		if (!R) { return TEXT("-"); }
		if (Item == EA9MenuItem::MissionMusic) { return R->bMissionMusic ? TEXT("On") : TEXT("Off"); }
		if (Item == EA9MenuItem::RadioDuck) { return R->bDuck ? TEXT("On") : TEXT("Off"); }
		if (Item == EA9MenuItem::RadioEra) { return R->bHistorical ? TEXT("Historical") : TEXT("Modern"); }
		return FString::Printf(TEXT("%d%%"), R->GetLevel(static_cast<int32>(Item) - static_cast<int32>(EA9MenuItem::RadioLevel)) * 10);
	}
	case EA9MenuItem::Captions: return O->GetCaptionsLabel();
	case EA9MenuItem::InvertPitch: return O->GetInvertPitchLabel();
	case EA9MenuItem::LookSpeed: return O->GetLookSpeedLabel();
	case EA9MenuItem::CameraKey: return O->GetCameraLabel(0);
	case EA9MenuItem::CameraPad: return O->GetCameraLabel(1);
	case EA9MenuItem::CameraSpeed: return O->GetCameraLabel(2);
	case EA9MenuItem::CameraDistance: return O->GetCameraLabel(3);
	case EA9MenuItem::CameraBlend: return O->GetCameraLabel(4);
	case EA9MenuItem::WindowSight: return O->GetCameraLabel(5);
	case EA9MenuItem::MotionBlur: return O->GetCameraLabel(6);
	case EA9MenuItem::HelmetOn: return O->GetHelmetLabel(0);
	case EA9MenuItem::Cinematics: return O->GetHelmetLabel(3);
	case EA9MenuItem::Reflections: return O->GetHelmetLabel(1);
	case EA9MenuItem::HelmetEffects: return O->GetHelmetLabel(2);
	case EA9MenuItem::AntiAliasing: return O->GetDetailLabel(0);
	case EA9MenuItem::Textures: return O->GetDetailLabel(1);
	case EA9MenuItem::Shadows: return O->GetDetailLabel(2);
	case EA9MenuItem::Effects: return O->GetDetailLabel(3);
	case EA9MenuItem::PostProcess: return O->GetDetailLabel(4);
	case EA9MenuItem::VSync: return O->GetDetailLabel(5);
	case EA9MenuItem::Upscaler: return O->GetDetailLabel(6);
	default: break;
	}
	if (Item >= EA9MenuItem::SubSize && Item <= EA9MenuItem::SubArrow) { return A9Subs::SettingLabel(static_cast<int32>(Item) - static_cast<int32>(EA9MenuItem::SubSize)); }
	if (Item >= EA9MenuItem::TalkMic && Item <= EA9MenuItem::TalkSpeed) { return A9Talk::SettingLabel(static_cast<int32>(Item) - static_cast<int32>(EA9MenuItem::TalkMic)); }
	if (Item >= EA9MenuItem::PadNames && Item <= EA9MenuItem::PadTrigger) { return A9Gamepad::Label(static_cast<int32>(Item) - static_cast<int32>(EA9MenuItem::PadNames)); }
	{
		return FString();
	}
}

void UA9MainMenuWidget::RefreshValues()
{
	for (FA9MenuRow& R : Rows)
	{
		if (R.Kind == EA9MenuRowKind::Stepper || R.Kind == EA9MenuRowKind::Slider)
		{
			if (R.Value) { R.Value->SetText(FText::FromString(A9Language::T(ValueFor(R.Item)))); }
		}
		if (R.Fill && Owner.IsValid())
		{
			R.Fill->SetWidthOverride(FMath::Max(TrackW * Owner->GetVolume01(), 3.f));
		}
		if (R.Item == EA9MenuItem::FlightModel && Owner.IsValid())
		{
			static const TCHAR* About[4] = { TEXT("The Computer Flies and Lands. You Only Choose Where to Go"), TEXT("Real Lunar Gravity, Craft Levels Itself, No Failures"), TEXT("Real Lunar Gravity, You Hold the Attitude, No Random Failures"), TEXT("Standard, Plus Random Failures and Navigation Error") };
			R.Description = About[FMath::Clamp(Owner->GetFlightLevel(), 0, 3)];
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
		if (!SlotNote.IsEmpty()) { D = SlotNote; }
		DescriptionText->SetText(FText::FromString(A9Language::T(D)));
	}
	RefreshCard();
}

void UA9MainMenuWidget::RefreshPrompt()
{
	if (PromptGlyph) { PromptGlyph->SetText(FText::FromString(bGamepad ? (A9Gamepad::IsPlayStation() ? TEXT("O") : TEXT("B")) : TEXT("Esc"))); }
}

void UA9MainMenuWidget::SetGamepad(bool bInGamepad)
{
	if (bGamepad != bInGamepad)
	{
		bGamepad = bInGamepad;
		RefreshPrompt();
	}
}

void UA9MainMenuWidget::AfterForm()
{
	if (Panel != EA9MenuPanel::Join || !Personnel) { return; }
	const int32 R = Personnel->TakeFormResult();
	if (R == 1) { BriefIndex = FMath::Max(UA9MissionProgram::Find(TEXT("PowerUp")), 0); OpenPanel(EA9MenuPanel::Briefing); }
	else if (R == 2) { OpenPanel(EA9MenuPanel::Play); }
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

bool UA9MainMenuWidget::OpenByName(const FString& Start)
{
	for (int32 i = 0; i < Rows.Num(); ++i) { if (Rows[i].Label && (Rows[i].Key.StartsWith(Start) || Rows[i].Label->GetText().ToString().StartsWith(Start))) { SelectIndex(i); ActivateSelected(); return true; } }
	if (Panel != EA9MenuPanel::Main) { return false; }
	// Sınama: ana başlıklarda yoksa Arşiv'e, sonra Oyna'ya bakılır.
	for (const EA9MenuPanel P : { EA9MenuPanel::Library, EA9MenuPanel::Play, EA9MenuPanel::Choose }) { OpenPanel(P); if (OpenByName(Start)) { return true; } }
	OpenPanel(EA9MenuPanel::Main);
	return false;
}

void UA9MainMenuWidget::ActivateSelected()
{
	UA9MenuSubsystem* O = Owner.Get();
	if (!O || PendingAction || !Rows.IsValidIndex(Index) || !Rows[Index].IsSelectable()) { return; }
	TWeakObjectPtr<UA9MenuSubsystem> W = Owner;
	using I = EA9MenuItem;
	if (ActivateCampaign(Rows[Index].Item)) { return; }
	switch (Rows[Index].Item)
	{
	case I::Play: O->PlayUISound(EA9UISound::Confirm); OpenPanel(!O->IsSessionActive() && A9Career::NeedsForm() && (A9FlightLog::GetStat(TEXT("School")) > 0.f || A9FlightLog::GetStat(TEXT("Landings")) > 0.f) ? EA9MenuPanel::Join : EA9MenuPanel::Play); break;
	case I::School:
	{
		O->PlayUISound(EA9UISound::Confirm);
		const int32 Which = Rows[Index].Param;
		RunAfterFade([W, Which]() { if (W.IsValid()) { W->ActionMission(Which); } });
		break;
	}
	case I::NextStep: O->PlayUISound(EA9UISound::Confirm); BriefIndex = FMath::Clamp(Rows[Index].Param, 0, UA9MissionProgram::All().Num() - 1); OpenPanel(EA9MenuPanel::Briefing); break;
	case I::Choose: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Choose); break;
	case I::Options: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Settings); break;
	case I::Missions: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Missions); break;
	case I::Records: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Records); break;
	case I::Video: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Video); break;
	case I::Audio: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Audio); break;
	case I::Controls: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Controls); break;
	case I::Flight: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Flight); break;
	case I::Credits: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Credits); break;
	case I::Gamepad: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Gamepad); break;
	case I::TalkPage: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Talk); break;
	case I::SubPage: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Subtitles); break;
	case I::PadCalibrate:
		if (UA9GamepadSubsystem* G = GetGameInstance() ? GetGameInstance()->GetSubsystem<UA9GamepadSubsystem>() : nullptr) { O->PlayUISound(EA9UISound::Confirm); G->Calibrate(); }
		break;
	case I::Exit:
		O->PlayUISound(EA9UISound::Confirm);
		RunAfterFade([W]() { if (W.IsValid()) { W->ActionQuit(); } });
		break;
	case I::Personnel: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Personnel); break;
	case I::Letters: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Letters); break;
	case I::Letter:
		if (Letter && A9Letters::Here(Rows[Index].Param)) { O->PlayUISound(EA9UISound::Confirm); Letter->Open(Rows[Index].Param); }
		break;
	case I::Films: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Films); break;
	case I::Career: O->PlayUISound(EA9UISound::Confirm); LastIndex.Remove(static_cast<uint8>(EA9MenuPanel::Career)); OpenPanel(EA9MenuPanel::Career); break;
	case I::LunarLog: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::LunarLog); break;
	case I::Signals: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Signals); break;
	case I::Site:
	{
		O->PlayUISound(EA9UISound::Confirm);
		const int32 Id = Rows[Index].Param;
		RunAfterFade([W, Id]() { if (W.IsValid()) { W->ActionVisitSite(Id); } });
		break;
	}
	case I::Statistics: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Statistics); break;
	case I::CareerStep:
		O->PlayUISound(EA9UISound::Confirm);
		CareerIndex = FMath::Clamp(Rows[Index].Param, 0, UA9MissionProgram::Career().Num() - 1);
		BriefIndex = FMath::Max(UA9MissionProgram::Find(UA9MissionProgram::Career()[CareerIndex].MissionId), 0);
		OpenPanel(EA9MenuPanel::Briefing);
		break;
	case I::Library: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Library); break;
	case I::Codex: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Codex); break;
	case I::Crew: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Crew); break;
	case I::Archive: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Archive); break;
	case I::Film:
		O->PlayUISound(EA9UISound::Confirm);
		O->ActionFilm(Rows[Index].Param);
		break;
	case I::Photo: O->PlayUISound(EA9UISound::Confirm); O->ActionPhoto(); break;
	case I::WatchIntro:
		O->PlayUISound(EA9UISound::Confirm);
		RunAfterFade([W]() { if (W.IsValid()) { W->ActionWatchIntro(); } });
		break;
	case I::Continue:
		O->PlayUISound(EA9UISound::Confirm);
		if (O->IsSessionActive()) { O->ActionContinue(); }
		else { RunAfterFade([W]() { if (W.IsValid()) { W->ActionContinue(); } }); }
		break;
	case I::ShowHints:
		O->PlayUISound(EA9UISound::Confirm);
		UA9PadGuide::AskHelp(O->GetWorld());
		O->ActionContinue();
		break;
	case I::ContinueExpedition:
		O->PlayUISound(EA9UISound::Confirm);
		RunAfterFade([W]() { if (W.IsValid()) { W->ActionContinueExpedition(); } });
		break;
	case I::Moonbase:
		O->PlayUISound(EA9UISound::Confirm);
		RunAfterFade([W]() { if (W.IsValid()) { W->ActionMoonbase(); } });
		break;
	case I::Expedition:
		O->PlayUISound(EA9UISound::Confirm);
		BriefIndex = FMath::Max(UA9MissionProgram::Find(TEXT("Expedition")), 0);
		OpenPanel(EA9MenuPanel::Briefing);
		break;
	case I::NewMission:
		O->PlayUISound(EA9UISound::Confirm);
		BriefIndex = FMath::Max(UA9MissionProgram::Find(TEXT("MoonHome")), 0);
		OpenPanel(EA9MenuPanel::Briefing);
		break;
	case I::Mission:
		O->PlayUISound(EA9UISound::Confirm);
		BriefIndex = FMath::Clamp(Rows[Index].Param, 0, UA9MissionProgram::All().Num() - 1);
		OpenPanel(EA9MenuPanel::Briefing);
		break;
	case I::Begin:
	{
		O->PlayUISound(EA9UISound::Confirm);
		const int32 Which = BriefIndex;
		RunAfterFade([W, Which]() { if (W.IsValid()) { W->ActionMission(Which); } });
		break;
	}
	case I::Challenges: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Challenges); break;
	case I::Qualifications: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Qualifications); break;
	case I::Helmet: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Helmet); break;
	case I::Cameras: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Cameras); break;
	case I::Display: O->PlayUISound(EA9UISound::Confirm); OpenPanel(EA9MenuPanel::Display); break;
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
	case EA9MenuItem::Language: A9Language::Step(false, Direction); LastIndex.Add(static_cast<uint8>(Panel), Index); BuildRows(); break;
	case EA9MenuItem::SubtitleLanguage: A9Language::Step(true, Direction); break;
	case EA9MenuItem::SoundOut: A9Sound::Step(0, Direction); break;
	case EA9MenuItem::AlarmLevel: A9Sound::Step(1, Direction); break;
	case EA9MenuItem::SoundRange: A9Sound::Step(2, Direction); break;
	case EA9MenuItem::FlightModel: O->CycleRealism(Direction); break;
	case EA9MenuItem::Guide: O->CycleGuide(Direction); break;
	case EA9MenuItem::RadioLevel:
	case EA9MenuItem::MusicLevel:
	case EA9MenuItem::AmbientLevel:
	case EA9MenuItem::CommLevel:
	case EA9MenuItem::BreathLevel:
		if (UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this)) { R->StepLevel(static_cast<int32>(Rows[Index].Item) - static_cast<int32>(EA9MenuItem::RadioLevel), Direction); }
		break;
	case EA9MenuItem::MissionMusic: if (UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this)) { R->bMissionMusic = !R->bMissionMusic; R->SaveSettings(); } break;
	case EA9MenuItem::RadioDuck: if (UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this)) { R->bDuck = !R->bDuck; R->SaveSettings(); } break;
	case EA9MenuItem::RadioEra: if (UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this)) { R->bHistorical = !R->bHistorical; R->SaveSettings(); } break;
	case EA9MenuItem::Captions: O->ToggleCaptions(); break;
	case EA9MenuItem::InvertPitch: O->ToggleInvertPitch(); break;
	case EA9MenuItem::LookSpeed: O->CycleLookSpeed(Direction); break;
	case EA9MenuItem::CameraKey: O->CycleCamera(0, Direction); break;
	case EA9MenuItem::CameraPad: O->CycleCamera(1, Direction); break;
	case EA9MenuItem::CameraSpeed: O->CycleCamera(2, Direction); break;
	case EA9MenuItem::CameraDistance: O->CycleCamera(3, Direction); break;
	case EA9MenuItem::CameraBlend: O->CycleCamera(4, Direction); break;
	case EA9MenuItem::WindowSight: O->CycleCamera(5, Direction); break;
	case EA9MenuItem::MotionBlur: O->CycleCamera(6, Direction); break;
	case EA9MenuItem::HelmetOn: O->CycleHelmet(0, Direction); break;
	case EA9MenuItem::Cinematics: O->CycleHelmet(3, Direction); break;
	case EA9MenuItem::Reflections: O->CycleHelmet(1, Direction); break;
	case EA9MenuItem::HelmetEffects: O->CycleHelmet(2, Direction); break;
	case EA9MenuItem::AntiAliasing: O->CycleDetail(0, Direction); break;
	case EA9MenuItem::Textures: O->CycleDetail(1, Direction); break;
	case EA9MenuItem::Shadows: O->CycleDetail(2, Direction); break;
	case EA9MenuItem::Effects: O->CycleDetail(3, Direction); break;
	case EA9MenuItem::PostProcess: O->CycleDetail(4, Direction); break;
	case EA9MenuItem::VSync: O->CycleDetail(5, Direction); break;
	case EA9MenuItem::Upscaler: O->CycleDetail(6, Direction); break;
	case EA9MenuItem::Device: bControlsGamepad = !bControlsGamepad; LastIndex.Add(static_cast<uint8>(Panel), Index); BuildRows(); break;
	default:
		if (Rows[Index].Item >= EA9MenuItem::SubSize && Rows[Index].Item <= EA9MenuItem::SubArrow) { A9Subs::SettingStep(static_cast<int32>(Rows[Index].Item) - static_cast<int32>(EA9MenuItem::SubSize), Direction); break; }
		if (Rows[Index].Item >= EA9MenuItem::TalkMic && Rows[Index].Item <= EA9MenuItem::TalkSpeed) { A9Talk::SettingStep(static_cast<int32>(Rows[Index].Item) - static_cast<int32>(EA9MenuItem::TalkMic), Direction); break; }
		if (Rows[Index].Item < EA9MenuItem::PadNames || Rows[Index].Item > EA9MenuItem::PadTrigger) { return; }
		A9Gamepad::Cycle(static_cast<int32>(Rows[Index].Item) - static_cast<int32>(EA9MenuItem::PadNames), Direction);
		if (Rows[Index].Item == EA9MenuItem::PadRumble) { A9Gamepad::Kick(this, 0.7f, 0.35f, true); }      // seçilen gücü elde hisset
		break;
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
	OpenPanel(ParentPanel());
}

void UA9MainMenuWidget::CloseLetter()
{
	if (Letter) { Letter->Close(); }
	if (UA9MenuSubsystem* O = Owner.Get()) { O->PlayUISound(EA9UISound::Back); }
	BuildRows();
}

FReply UA9MainMenuWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey K = InKeyEvent.GetKey();
	SetGamepad(K.IsGamepadKey());
	if (Letter && Letter->IsOpen())
	{
		if (!InKeyEvent.IsRepeat() && IsKey(K, { EKeys::Escape, EKeys::BackSpace, EKeys::Enter, EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_FaceButton_Bottom })) { CloseLetter(); }
		return FReply::Handled();
	}
	if (Panel == EA9MenuPanel::CampaignName && !K.IsGamepadKey() && !IsKey(K, { EKeys::Up, EKeys::Down, EKeys::Enter, EKeys::Escape }))
	{
		if (K == EKeys::BackSpace && !Typed.IsEmpty()) { Typed.LeftChopInline(1); BuildRows(); }
		return FReply::Handled();   // harfler NativeOnKeyChar'a gelir; W A S D burada gezinme değildir
	}
	if ((Panel == EA9MenuPanel::Personnel || Panel == EA9MenuPanel::Join) && Personnel)
	{
		if (!Personnel->HandleKey(K, InKeyEvent.IsRepeat())) { OpenPanel(ParentPanel()); }
		else { AfterForm(); }
		return FReply::Handled();
	}
	if (Panel == EA9MenuPanel::Crew && CrewCenter)
	{
		if (!CrewCenter->HandleKey(K, InKeyEvent.IsRepeat())) { OpenPanel(ParentPanel()); }
		return FReply::Handled();
	}
	if (Panel == EA9MenuPanel::Codex && Codex)
	{
		if (!Codex->HandleKey(K, InKeyEvent.IsRepeat())) { OpenPanel(ParentPanel()); }
		return FReply::Handled();
	}
	if (Panel == EA9MenuPanel::Archive && Archive)
	{
		if (!Archive->HandleKey(K, InKeyEvent.IsRepeat())) { OpenPanel(ParentPanel()); }
		return FReply::Handled();
	}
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

FReply UA9MainMenuWidget::NativeOnKeyChar(const FGeometry& InGeometry, const FCharacterEvent& InCharEvent)
{
	if ((Panel == EA9MenuPanel::Personnel || Panel == EA9MenuPanel::Join) && Personnel) { Personnel->HandleChar(InCharEvent.GetCharacter()); return FReply::Handled(); }
	if (Panel == EA9MenuPanel::Archive && Archive) { Archive->HandleChar(InCharEvent.GetCharacter()); return FReply::Handled(); }
	if (Panel == EA9MenuPanel::CampaignName)
	{
		const TCHAR C = InCharEvent.GetCharacter();
		if (Typed.Len() < 24 && (FChar::IsAlnum(C) || C == TEXT(' ') || C == TEXT('-')) && !(C == TEXT(' ') && Typed.IsEmpty())) { Typed.AppendChar(C); LastIndex.Add(static_cast<uint8>(Panel), 0); BuildRows(); }
		return FReply::Handled();
	}
	return Super::NativeOnKeyChar(InGeometry, InCharEvent);
}

FReply UA9MainMenuWidget::NativeOnMouseWheel(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	if ((Panel == EA9MenuPanel::Personnel || Panel == EA9MenuPanel::Join) && Personnel) { Personnel->HandleWheel(InMouseEvent.GetWheelDelta()); return FReply::Handled(); }
	if (Panel == EA9MenuPanel::Codex && Codex) { Codex->HandleWheel(InMouseEvent.GetWheelDelta()); return FReply::Handled(); }
	if (Panel == EA9MenuPanel::Crew && CrewCenter) { CrewCenter->HandleWheel(InMouseEvent.GetWheelDelta()); return FReply::Handled(); }
	if (Panel == EA9MenuPanel::Archive && Archive) { Archive->HandleWheel(InMouseEvent.GetWheelDelta()); return FReply::Handled(); }
	return Super::NativeOnMouseWheel(InGeometry, InMouseEvent);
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
		if (Letter && Letter->IsOpen()) { return FReply::Handled(); }
		if ((Panel == EA9MenuPanel::Personnel || Panel == EA9MenuPanel::Join) && Personnel) { Personnel->HandleHover(Pos); return FReply::Handled(); }
		if (Panel == EA9MenuPanel::Codex && Codex) { Codex->HandleHover(Pos); return FReply::Handled(); }
		if (Panel == EA9MenuPanel::Crew && CrewCenter) { CrewCenter->HandleHover(Pos); return FReply::Handled(); }
		if (Panel == EA9MenuPanel::Archive && Archive) { Archive->HandleHover(Pos); return FReply::Handled(); }
		if (bDraggingVolume) { SetVolumeFromMouse(InMouseEvent); return FReply::Handled(); }
		SelectIndex(HitRow(InMouseEvent));
	}
	return Super::NativeOnMouseMove(InGeometry, InMouseEvent);
}

FReply UA9MainMenuWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	SetGamepad(false);
	if (Letter && Letter->IsOpen()) { CloseLetter(); return FReply::Handled(); }
	if ((Panel == EA9MenuPanel::Personnel || Panel == EA9MenuPanel::Join) && Personnel)
	{
		const bool bStay = InMouseEvent.GetEffectingButton() == EKeys::RightMouseButton ? Personnel->Back() : (InMouseEvent.GetEffectingButton() != EKeys::LeftMouseButton || Personnel->HandleClick(InMouseEvent.GetScreenSpacePosition()));
		if (!bStay) { OpenPanel(ParentPanel()); }
		else { AfterForm(); }
		return FReply::Handled();
	}
	if (Panel == EA9MenuPanel::Codex && Codex)
	{
		const bool bStay = InMouseEvent.GetEffectingButton() == EKeys::RightMouseButton ? Codex->Back() : (InMouseEvent.GetEffectingButton() != EKeys::LeftMouseButton || Codex->HandleClick(InMouseEvent.GetScreenSpacePosition()));
		if (!bStay) { OpenPanel(ParentPanel()); }
		return FReply::Handled();
	}
	if (Panel == EA9MenuPanel::Crew && CrewCenter)
	{
		const bool bStay = InMouseEvent.GetEffectingButton() == EKeys::RightMouseButton ? CrewCenter->Back() : (InMouseEvent.GetEffectingButton() != EKeys::LeftMouseButton || CrewCenter->HandleClick(InMouseEvent.GetScreenSpacePosition()));
		if (!bStay) { OpenPanel(ParentPanel()); }
		return FReply::Handled();
	}
	if (Panel == EA9MenuPanel::Archive && Archive)
	{
		const bool bStay = InMouseEvent.GetEffectingButton() == EKeys::RightMouseButton ? Archive->Back() : (InMouseEvent.GetEffectingButton() != EKeys::LeftMouseButton || Archive->HandleClick(InMouseEvent.GetScreenSpacePosition()));
		if (!bStay) { OpenPanel(ParentPanel()); }
		return FReply::Handled();
	}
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

void UA9MainMenuWidget::UpdateInset(float Dt)
{
	UA9FilmSubsystem* Films = GetWorld() ? GetWorld()->GetSubsystem<UA9FilmSubsystem>() : nullptr;
	if (!Films || !InsetFrame || !InsetImage) { return; }
	int32 Want = 0;
	if (Panel == EA9MenuPanel::Briefing) { Want = UA9FilmSubsystem::ForMission(UA9MissionProgram::All()[BriefIndex].Id); }
	else if (Panel == EA9MenuPanel::Films && Rows.IsValidIndex(Index)) { Want = Rows[Index].Param; }
	if (PendingAction) { Want = 0; }
	if (Want != InsetWant) { InsetWant = Want; InsetHold = 0.f; }
	InsetHold += Dt;
	// Listede hızla gezerken her satır için dosya açılmaz: seçim 0.3 sn durunca açılır.
	UMediaTexture* T = nullptr;
	if (Want <= 0) { Films->HideInset(); }
	else if (InsetHold > 0.3f) { T = Films->ShowInset(Want); }
	if (T && InsetImage->GetBrush().GetResourceObject() != T)
	{
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = FVector2D(720.f, 405.f);
		InsetImage->SetBrush(B);
		InsetAlpha = 0.f;
	}
	InsetAlpha = FMath::FInterpConstantTo(InsetAlpha, T ? 1.f : 0.f, Dt, T ? 2.5f : 20.f);
	if (!T && InsetAlpha <= 0.f && InsetImage->GetBrush().GetResourceObject()) { FSlateBrush Empty; Empty.TintColor = FSlateColor(FLinearColor::Black); InsetImage->SetBrush(Empty); }
	InsetFrame->SetRenderOpacity(InsetAlpha);
}

void UA9MainMenuWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	const float Dt = FMath::Min(InDeltaTime, 0.1f);
	Time += Dt;
	if (Panel == EA9MenuPanel::Subtitles) { if (UA9SubtitleSubsystem* Subs = GetWorld() ? GetWorld()->GetSubsystem<UA9SubtitleSubsystem>() : nullptr) { Subs->Preview(); } }      // örnek satır
	UpdateBackground(MyGeometry);
	UpdateInset(Dt);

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

// ---------------------------------------------------------------------------
// Kariyer kayıtları
// ---------------------------------------------------------------------------

void UA9MainMenuWidget::ReadSlots()
{
	Cards.SetNum(A9Save::Campaigns + 1);
	CardPictures.Init(nullptr, A9Save::Campaigns + 1);
	CardShown = -1;
	for (int32 c = 1; c <= A9Save::Campaigns; ++c)
	{
		FSlotCard& K = Cards[c];
		K = FSlotCard();
		const EA9SaveState All = A9Save::StateOf(c);
		K.State = static_cast<int32>(All);
		if (All == EA9SaveState::Empty) { K.Name = TEXT("Empty"); K.bPrevious = A9Save::HasPrevious(c); continue; }
		EA9SaveState S = EA9SaveState::Empty;
		const UA9CampaignMeta* M = Cast<UA9CampaignMeta>(A9Save::Peek(c, EA9SaveCat::Meta, S));
		const UA9LunarMemorySave* L = Cast<UA9LunarMemorySave>(A9Save::Peek(c, EA9SaveCat::Moon, S));
		const UA9FlightLogSave* F = Cast<UA9FlightLogSave>(A9Save::Peek(c, EA9SaveCat::Career, S));
		const UA9ExpeditionSave* X = Cast<UA9ExpeditionSave>(A9Save::Peek(c, EA9SaveCat::Expedition, S));
		K.Name = M && !M->Name.IsEmpty() ? M->Name : UA9SaveSubsystem::Names()[(c - 1) % UA9SaveSubsystem::Names().Num()];
		auto Line = [&K](const TCHAR* A, const FString& B) { if (!B.IsEmpty()) { K.Lines.Emplace(A, B); } };
		Line(TEXT("Mission"), M ? M->Chapter : FString());
		Line(TEXT("Location"), M ? M->Place : FString());
		Line(TEXT("Craft"), M ? M->Craft : FString());
		if (X) { Line(TEXT("Expedition"), FString::Printf(TEXT("Waiting at %s"), FA9ExpeditionRecord::PhaseTitle(X->Record.Phase))); }
		if (L) { const FA9BaseRecord& B = L->Record.Base; Line(TEXT("Moonbase"), B.bFounded ? FString::Printf(TEXT("Day %d, %d of %d buildings work"), 1 + FMath::FloorToInt32(B.Hours / 24.f), A9Base::RunningCount(B), A9Base::N) : FString(TEXT("Not founded"))); Line(TEXT("Landing sites"), FString::FromInt(L->Record.Sites.Num())); }
		int32 Done = 0;
		if (F) { while (Done < UA9MissionProgram::Career().Num() && F->Best.FindRef(UA9MissionProgram::Career()[Done].MissionId) > 0) { ++Done; } }
		Line(TEXT("Career"), FString::Printf(TEXT("%d of %d flights, %d %%"), Done, UA9MissionProgram::Career().Num(), Done * 100 / FMath::Max(UA9MissionProgram::Career().Num(), 1)));
		if (M && M->Saved.GetTicks() > 0) { Line(TEXT("Time flown"), M->PlayText()); Line(TEXT("Last recorded"), M->Saved.ToFormattedString(TEXT("%d %b %Y   %H:%M"))); }
		if (M && M->Picture.Num() > 200) { CardPictures[c] = FImageUtils::ImportBufferAsTexture2D(M->Picture); }
	}
}

void UA9MainMenuWidget::BuildCampaignRows()
{
	using I = EA9MenuItem;
	using K = EA9MenuRowKind;
	if (Cards.Num() <= A9Save::Campaigns) { ReadSlots(); }
	const bool bFlight = Owner.IsValid() && Owner->IsSessionActive();
	static const TCHAR* About[] = { TEXT("Nothing Recorded Here"), TEXT("Ready to Load"), TEXT("The Newest File Was Damaged. The Record Before It Is Used"),
		TEXT("Part of This Record Cannot Be Read. It Will Not Be Overwritten"), TEXT("Recorded by a Newer Version of Aether9. Update the Game to Open It") };
	if (Panel == EA9MenuPanel::Campaigns)
	{
		for (int32 c = 1; c <= A9Save::Campaigns; ++c)
		{
			const FSlotCard& Q = Cards[c];
			const bool bActive = c == A9Save::Active();
			AddRow(I::Slot, K::Action, FString::Printf(TEXT("%d    %s%s"), c, *Q.Name, Q.State >= 3 ? TEXT("    (Cannot Open)") : (bActive ? TEXT("    (Current)") : TEXT(""))),
				bActive && Q.State < 2 ? FString(TEXT("The Campaign You Are Playing")) : FString(About[FMath::Clamp(Q.State, 0, 4)]));
			Rows.Last().Param = c;
		}
		return;
	}
	const FSlotCard& Q = Cards[SlotNo];
	const bool bActive = SlotNo == A9Save::Active();
	const EA9SaveState S = static_cast<EA9SaveState>(Q.State);
	if (Panel == EA9MenuPanel::CampaignName)
	{
		AddRow(I::SlotPick, K::Action, Typed.IsEmpty() ? FString(TEXT("Type a Name")) : Typed + TEXT("_"), TEXT("Type on the Keyboard, or Choose a Name Below"), true);
		for (const FString& N : UA9SaveSubsystem::Names()) { AddRow(I::SlotPick, K::Action, N, TEXT("Use This Name")); Rows.Last().Param = 1; }
		return;
	}
	if (Panel == EA9MenuPanel::CampaignDelete)
	{
		AddRow(I::SlotBack, K::Action, TEXT("Keep It"), TEXT("Go Back Without Changing Anything"));
		AddRow(I::SlotDeleteYes, K::Action, FString::Printf(TEXT("Delete %s"), *Q.Name), TEXT("Career, Moonbase and Expedition. You Can Undo Until You Use This Slot Again"));
		return;
	}
	const FString Leave = bFlight ? TEXT("Leaves This Flight. It Resumes From the Start of Its Current Stage") : TEXT("");
	if (S == EA9SaveState::Empty)
	{
		AddRow(I::SlotNew, K::Action, TEXT("Start New Campaign"), bFlight ? Leave : FString(TEXT("Your Other Campaigns Stay as They Are")));
		if (Q.bPrevious) { AddRow(I::SlotUndo, K::Action, TEXT("Undo Delete"), TEXT("Bring Back the Campaign Deleted From This Slot")); }
		return;
	}
	if (S == EA9SaveState::Newer) { AddRow(I::SlotBack, K::Action, TEXT("Back"), About[4]); return; }
	if (S == EA9SaveState::Damaged) { AddRow(I::SlotAside, K::Action, TEXT("Set Damaged Files Aside"), TEXT("Keeps a Copy of Them, Then Opens What Can Still Be Read")); }
	else if (bActive)
	{
		AddRow(I::SlotSave, K::Action, TEXT("Save Now"), bFlight ? TEXT("This Flight Resumes From the Start of Its Current Stage") : TEXT("Everything Is Also Recorded Automatically"));
		AddRow(I::SlotName, K::Action, TEXT("Rename"), TEXT("Give This Campaign Its Own Name"));
	}
	else { AddRow(I::SlotLoad, K::Action, TEXT("Load This Campaign"), bFlight ? Leave : FString(TEXT("The Current Campaign Is Saved First"))); }
	if (S != EA9SaveState::Damaged)
	{
		int32 Free = 0;
		for (int32 c = A9Save::Campaigns; c >= 1; --c) { if (Cards[c].State == 0) { Free = c; } }
		AddRow(I::SlotCopy, K::Action, TEXT("Copy to an Empty Slot"), Free ? FString::Printf(TEXT("Writes a Second Copy to Slot %d"), Free) : FString(TEXT("No Empty Slot")), Free > 0);
		Rows.Last().Param = Free;
	}
	AddRow(I::SlotDelete, K::Action, TEXT("Delete"), bActive && bFlight ? TEXT("Not While You Are Flying in It") : TEXT("Asks Once More Before Deleting"), !(bActive && bFlight));
}

void UA9MainMenuWidget::RefreshCard()
{
	if (!CardFrame || !CardStack) { return; }
	const bool bShow = Panel == EA9MenuPanel::Campaigns || Panel == EA9MenuPanel::Campaign || Panel == EA9MenuPanel::CampaignName || Panel == EA9MenuPanel::CampaignDelete;
	const int32 Which = !bShow ? -1 : (Panel == EA9MenuPanel::Campaigns ? (Rows.IsValidIndex(Index) ? Rows[Index].Param : -1) : SlotNo);
	if (Which == CardShown) { return; }
	CardShown = Which;
	CardFrame->SetVisibility(Cards.IsValidIndex(Which) && Which > 0 ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	if (!Cards.IsValidIndex(Which) || Which < 1) { return; }
	const FSlotCard& Q = Cards[Which];
	const FLinearColor Green = Hex(0x8F, 0xB0, 0x86), Red = Hex(0xC4, 0x53, 0x3A);
	static const TCHAR* Mark[] = { TEXT("Empty"), TEXT("Record good"), TEXT("Recovered from backup"), TEXT("Damaged"), TEXT("Needs a newer version") };
	const FLinearColor Tint[] = { ColMuted, Green, ColAmber, Red, ColAmber };
	CardStack->ClearChildren();
	auto Add = [this](UWidget* W, float Below) { if (UVerticalBoxSlot* S = CardStack->AddChildToVerticalBox(W)) { S->SetPadding(FMargin(0.f, 0.f, 0.f, Below)); } };
	UHorizontalBox* Head = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	USizeBox* Wide = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Wide->SetWidthOverride(330.f);
	Wide->AddChild(MakeText(FString::Printf(TEXT("Record %d"), Which), Font(15.f, true, 40), ColIvory));
	Head->AddChildToHorizontalBox(Wide);
	Head->AddChildToHorizontalBox(MakeText(Mark[FMath::Clamp(Q.State, 0, 4)], Font(15.f, false, 20), Tint[FMath::Clamp(Q.State, 0, 4)]));
	Add(Head, 14.f);
	USizeBox* Pic = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Pic->SetWidthOverride(560.f);
	const UTexture2D* T = CardPictures.IsValidIndex(Which) ? CardPictures[Which].Get() : nullptr;
	if (T)
	{
		UImage* Im = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
		FSlateBrush B;
		B.SetResourceObject(CardPictures[Which]);
		B.ImageSize = FVector2D(560.f, 560.f * T->GetSizeY() / FMath::Max(T->GetSizeX(), 1));
		Im->SetBrush(B);
		Pic->SetHeightOverride(B.ImageSize.Y);
		Pic->AddChild(Im);
	}
	else { Pic->SetHeightOverride(2.f); Pic->AddChild(MakeBlock(ColTrack)); }
	Add(Pic, 16.f);
	for (const TPair<FString, FString>& L : Q.Lines)
	{
		UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		USizeBox* A = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		A->SetWidthOverride(170.f);
		A->AddChild(MakeText(L.Key, Font(14.f), ColMuted));
		Row->AddChildToHorizontalBox(A);
		Row->AddChildToHorizontalBox(MakeText(L.Value, Font(14.f), ColIvory));
		Add(Row, 7.f);
	}
	if (Q.Lines.Num() == 0) { Add(MakeText(Q.bPrevious ? TEXT("A deleted campaign can still be brought back.") : TEXT("No flights recorded."), Font(14.f), ColMuted), 0.f); }
}

bool UA9MainMenuWidget::ActivateCampaign(EA9MenuItem Item)
{
	using I = EA9MenuItem;
	if (Item < I::Campaigns || Item > I::SlotBack) { return false; }
	UA9MenuSubsystem* O = Owner.Get();
	UA9SaveSubsystem* Save = UA9SaveSubsystem::Get(this);
	if (!O || !Save) { return true; }
	O->PlayUISound(EA9UISound::Confirm);
	auto Again = [this](const TCHAR* Note)
	{
		ReadSlots();
		BuildRows();
		SlotNote = Note;
		Refresh();
	};
	TWeakObjectPtr<UA9SaveSubsystem> W = Save;
	TWeakObjectPtr<UA9MainMenuWidget> Me = this;
	const int32 N = SlotNo;
	switch (Item)
	{
	case I::Campaigns: OpenPanel(EA9MenuPanel::Campaigns); break;
	case I::Slot: SlotNo = FMath::Clamp(Rows[Index].Param, 1, A9Save::Campaigns); LastIndex.Remove(static_cast<uint8>(EA9MenuPanel::Campaign)); OpenPanel(EA9MenuPanel::Campaign); break;
	case I::SlotBack: OpenPanel(ParentPanel()); break;
	case I::SlotSave: { const bool bOk = Save->SaveNow(); Again(bOk ? TEXT("Recorded and Checked") : TEXT("Could Not Save. Your Last Good Record Is Safe. Check the Free Disk Space")); break; }
	case I::SlotName: Typed.Reset(); LastIndex.Remove(static_cast<uint8>(EA9MenuPanel::CampaignName)); OpenPanel(EA9MenuPanel::CampaignName); break;
	case I::SlotPick:
	{
		const FString Name = Rows[Index].Param == 1 ? Rows[Index].Label->GetText().ToString() : Typed;
		if (Name.TrimStartAndEnd().IsEmpty()) { break; }
		Save->Rename(Name);
		Typed.Reset();
		ReadSlots();
		OpenPanel(EA9MenuPanel::Campaign);
		break;
	}
	case I::SlotCopy: { const bool bOk = A9Save::Copy(N, Rows[Index].Param); Again(bOk ? TEXT("Copied") : TEXT("Could Not Copy. Nothing Was Changed")); break; }
	case I::SlotDelete: LastIndex.Remove(static_cast<uint8>(EA9MenuPanel::CampaignDelete)); OpenPanel(EA9MenuPanel::CampaignDelete); break;
	case I::SlotDeleteYes: { const bool bOk = A9Save::Delete(N); OpenPanel(EA9MenuPanel::Campaigns); if (!bOk) { SlotNote = TEXT("Could Not Delete"); Refresh(); } break; }
	case I::SlotUndo: { const bool bOk = A9Save::RestorePrevious(N); LastIndex.Remove(static_cast<uint8>(EA9MenuPanel::Campaign)); Again(bOk ? TEXT("The Campaign Is Back") : TEXT("Nothing Could Be Brought Back")); break; }
	case I::SlotAside: { const int32 Got = A9Save::SetAside(N); LastIndex.Remove(static_cast<uint8>(EA9MenuPanel::Campaign)); Again(Got > 0 ? TEXT("The Damaged Files Are Kept Separately") : TEXT("Nothing Was Changed")); break; }
	case I::SlotLoad:
	case I::SlotNew:
	{
		const bool bNew = Item == I::SlotNew;
		if (LoadText) { LoadText->SetText(FText::FromString(A9Language::T(bNew ? TEXT("OPENING A NEW RECORD") : TEXT("READING CAMPAIGN RECORD")))); LoadText->SetVisibility(ESlateVisibility::HitTestInvisible); }
		RunAfterFade([W, Me, N, bNew]()
		{
			const bool bOk = W.IsValid() && (bNew ? W->NewCampaign(N) : W->Load(N));
			if (bOk || !Me.IsValid()) { return; }
			Me->LoadText->SetVisibility(ESlateVisibility::Collapsed);
			Me->BlackTarget = 0.f;
			Me->ReadSlots();
			Me->BuildRows();
			Me->SlotNote = TEXT("Could Not Open This Record. Nothing Was Changed");
			Me->Refresh();
		});
		break;
	}
	default: break;
	}
	return true;
}
