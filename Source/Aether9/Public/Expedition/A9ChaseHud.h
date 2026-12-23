// A9ChaseHud.h
// Dış kameranın işaretleri: hedef köşeleri ve uzaklığı, ekran dışındaysa kenar oku, burun halkası, solda hız ölçeği, sağda uzaklık ölçeği, acele ederken mavi hız çizgileri.
// Yalnız çizer; bütün sayılar sefer denetleyicisinden gelir. Kokpitte görünmez.
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "A9ChaseHud.generated.h"

struct FA9ChaseInfo
{
	bool bOn = false, bTarget = false, bLocked = false, bDocking = false, bHurry = false;
	FVector Target = FVector::ZeroVector, Nose = FVector::ZeroVector;      // dünyada
	double TargetRadius = 0.0;       // cm, çerçevenin boyu için
	double Range = 0.0, RangeFull = 1.0, Speed = 0.0, SpeedFull = 1.0, Want = -1.0;      // Want: istenen hız; <0 yok
	FString Name, RangeText, SpeedText, Hint, Title, Note;
};

UCLASS()
class AETHER9_API UA9ChaseHud : public UUserWidget
{
	GENERATED_BODY()

public:
	FA9ChaseInfo Info;
	void Redraw() { Invalidate(EInvalidateWidgetReason::Paint); }

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
	virtual void NativeTick(const FGeometry& G, float Dt) override;

private:
	float Fade = 0.f, Rush = 0.f, Lock = 0.f, Clock = 0.f;
};
