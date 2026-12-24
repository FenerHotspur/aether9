// A9SurfaceWidget.h
// Yürürken ve süzülürken görünen yazılar: görev bir kez görünüp söner (tablette kalır), yön ince bir çizgidir, düğme küçük bir tuştur.
// a9.EkranYazi 0 (varsayılan): söz ve sayı hiç yoktur, yalnız yön elması, tuş ve tehlike sekizgeni.
// Sayılar yalnız ilk saniyelerde, araç sürerken, yeni bir sınır belirince ve tehlikede görünür.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "A9SurfaceWidget.generated.h"

UCLASS()
class AETHER9_API UA9SurfaceWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void Set(const FString& InStatus, const FString& InGoal, const FString& InArrow, const FString& InPrompt, const FString& InNote, bool bWarn);

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;

private:
	TArray<FString> Status;
	FString Goal, GoalKey, Range, Prompt, Note, NoteKey;
	float GoalAge = 0.f, StatusAge = 0.f, PromptOn = 0.f, NoteOn = 0.f, Side = 0.f, SideWant = 0.f, RangeOn = 0.f;
	int32 StatusCount = -1;
	bool bWarning = false, bPromptNow = false, bNoteNow = false, bAhead = false;
	double Last = 0.0;
};
