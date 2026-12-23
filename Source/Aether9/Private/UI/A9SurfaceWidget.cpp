// A9SurfaceWidget.cpp

#include "UI/A9SurfaceWidget.h"

#include "Language/A9Language.h"
#include "Gamepad/A9Gamepad.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/SafeZone.h"
#include "Components/TextBlock.h"

TSharedRef<SWidget> UA9SurfaceWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		USafeZone* Safe = WidgetTree->ConstructWidget<USafeZone>();
		WidgetTree->RootWidget = Safe;
		UCanvasPanel* Canvas = WidgetTree->ConstructWidget<UCanvasPanel>();
		Safe->AddChild(Canvas);
		auto Make = [&](int32 Size, const FLinearColor& Color, const FVector2D& Anchor, const FVector2D& Align, const FVector2D& Pos, ETextJustify::Type J)
		{
			UTextBlock* T = WidgetTree->ConstructWidget<UTextBlock>();
			T->SetFont(FSlateFontInfo(LoadObject<UObject>(nullptr, TEXT("/Engine/EngineFonts/Roboto.Roboto")), Size, FName(TEXT("Regular"))));
			T->SetColorAndOpacity(FSlateColor(Color));
			T->SetShadowOffset(FVector2D(1.5, 1.5));
			T->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.85f));
			T->SetJustification(J);
			T->SetWrapTextAt(1000.f);
			UCanvasPanelSlot* S = Canvas->AddChildToCanvas(T);
			S->SetAnchors(FAnchors(Anchor.X, Anchor.Y));
			S->SetAlignment(Align);
			S->SetPosition(Pos);
			S->SetAutoSize(true);
			return T;
		};
		const FLinearColor Ivory(0.86f, 0.84f, 0.76f), Dim(0.62f, 0.62f, 0.58f), Amber(1.f, 0.60f, 0.20f);
		Status = Make(18, Dim, FVector2D(0.5, 0.0), FVector2D(0.5, 0.0), FVector2D(0, 74), ETextJustify::Center);
		Arrow = Make(24, Amber, FVector2D(0.5, 1.0), FVector2D(0.5, 1.0), FVector2D(0, -236), ETextJustify::Center);
		Goal = Make(20, Ivory, FVector2D(0.5, 1.0), FVector2D(0.5, 1.0), FVector2D(0, -204), ETextJustify::Center);
		Prompt = Make(22, Amber, FVector2D(0.5, 0.5), FVector2D(0.5, 0.0), FVector2D(0, 70), ETextJustify::Center);
		Note = Make(20, Ivory, FVector2D(0.5, 0.0), FVector2D(0.5, 0.0), FVector2D(0, 128), ETextJustify::Center);
	}
	SetVisibility(ESlateVisibility::HitTestInvisible);
	return Super::RebuildWidget();
}

void UA9SurfaceWidget::Set(const FString& S, const FString& G, const FString& A, const FString& P, const FString& N, bool bWarn)
{
	if (!Status) { return; }
	Status->SetText(FText::FromString(A9Language::T(A9Gamepad::Prompt(S))));
	Status->SetColorAndOpacity(FSlateColor(bWarn ? FLinearColor(1.f, 0.30f, 0.16f) : FLinearColor(0.62f, 0.62f, 0.58f)));
	Goal->SetText(FText::FromString(A9Language::T(A9Gamepad::Prompt(G))));
	Arrow->SetText(FText::FromString(A));
	Prompt->SetText(FText::FromString(A9Language::T(A9Gamepad::Prompt(P))));
	Note->SetText(FText::FromString(A9Language::T(N)));
}
