// A9CaptionWidget.cpp

#include "UI/A9CaptionWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/SafeZone.h"
#include "Components/TextBlock.h"

namespace
{
	struct FA9CaptionRow { const TCHAR* Line; const TCHAR* Text; bool bCrew; };

	// Kaynak: Tools/a9_telsiz_uret.py (seslerin metni). Biri değişirse öteki de değişmeli.
	const FA9CaptionRow Captions[] = {
		{ TEXT("OrbitGo"), TEXT("Aether 9, Houston. You are go for descent. Throttle up to full, and hold it."), false },
		{ TEXT("OrbitHalf"), TEXT("Nine, Houston. Halfway through the burn. Looking good from here."), false },
		{ TEXT("P63"), TEXT("Aether 9, you are go to continue powered descent. Use the throttle to hold your rate."), false },
		{ TEXT("Fast"), TEXT("Nine, you're coming down too fast. Give her more throttle."), false },
		{ TEXT("Slow"), TEXT("Nine, you're slowing down early. Ease the throttle back."), false },
		{ TEXT("Alarm"), TEXT("We see your 1202. We are go on that alarm. Press reset, and keep flying."), false },
		{ TEXT("P64"), TEXT("Nine, you're through high gate. Start slowing her down."), false },
		{ TEXT("P66"), TEXT("The computer has your throttle now. Keep her level, and kill the drift."), false },
		{ TEXT("Drift"), TEXT("Watch your drift, nine."), false },
		{ TEXT("Alt100"), TEXT("One hundred meters. Looking good."), false },
		{ TEXT("Alt50"), TEXT("Fifty meters. Nice and easy."), false },
		{ TEXT("Alt20"), TEXT("Twenty meters. You should be seeing some dust."), false },
		{ TEXT("Fuel60"), TEXT("Sixty seconds of fuel."), false },
		{ TEXT("Fuel30"), TEXT("Thirty seconds."), false },
		{ TEXT("FuelOut"), TEXT("Nine, your tanks are dry! Hold her level and brace!"), false },
		{ TEXT("Contact"), TEXT("Contact light. Engine stop."), true },
		{ TEXT("Soft"), TEXT("Copy, we have you down, Aether 9. That was a beautiful landing."), false },
		{ TEXT("Hard"), TEXT("Copy, we have you down, nine. That was a hard one. Check your landing gear."), false },
		{ TEXT("Crash"), TEXT("Aether 9, Houston. Aether 9, do you read? Nine, Houston, please respond."), false },
	};
}

FString UA9CaptionWidget::TextFor(FName Line)
{
	for (const FA9CaptionRow& R : Captions)
	{
		if (Line == R.Line) { return FString::Printf(TEXT("%s:  %s"), R.bCrew ? TEXT("CREW") : TEXT("HOUSTON"), R.Text); }
	}
	return FString();
}

TSharedRef<SWidget> UA9CaptionWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		USafeZone* Safe = WidgetTree->ConstructWidget<USafeZone>();
		WidgetTree->RootWidget = Safe;
		UCanvasPanel* Canvas = WidgetTree->ConstructWidget<UCanvasPanel>();
		Safe->AddChild(Canvas);
		Box = WidgetTree->ConstructWidget<UBorder>();
		Box->SetBrushColor(FLinearColor(0.f, 0.f, 0.f, 0.72f));
		Box->SetPadding(FMargin(22.f, 10.f));
		Text = WidgetTree->ConstructWidget<UTextBlock>();
		Text->SetFont(FSlateFontInfo(LoadObject<UObject>(nullptr, TEXT("/Engine/EngineFonts/Roboto.Roboto")), 20, FName(TEXT("Regular"))));
		Text->SetColorAndOpacity(FSlateColor(FLinearColor(0.86f, 0.84f, 0.76f)));
		Text->SetJustification(ETextJustify::Center);
		Text->SetWrapTextAt(1000.f);
		Box->SetContent(Text);
		UCanvasPanelSlot* S = Canvas->AddChildToCanvas(Box);
		S->SetAnchors(FAnchors(0.5f, 1.f));
		S->SetAlignment(FVector2D(0.5f, 1.f));
		S->SetPosition(FVector2D(0.f, -54.f));
		S->SetAutoSize(true);
		Box->SetVisibility(ESlateVisibility::Hidden);
	}
	SetVisibility(ESlateVisibility::HitTestInvisible);
	return Super::RebuildWidget();
}

bool UA9CaptionWidget::ShowLine(FName Line, float Seconds)
{
	const FString T = TextFor(Line);
	if (T.IsEmpty() || !Box) { return false; }
	Text->SetText(FText::FromString(T));
	Box->SetVisibility(ESlateVisibility::HitTestInvisible);
	Remaining = Seconds;
	return true;
}

void UA9CaptionWidget::HideLine()
{
	Remaining = 0.f;
	if (Box) { Box->SetVisibility(ESlateVisibility::Hidden); }
}

void UA9CaptionWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	if (Remaining > 0.f && (Remaining -= InDeltaTime) <= 0.f) { HideLine(); }
}
