// A9Ground.h : toprağı yerinde tutar. Ekran belleği dolunca motor arazinin yükseklik dokusunu kabalaştırır, toprak yükselip binaların döşemesinden içeri çıkar (siren odası, 28 Aralık 2026).
// Oyuncunun çevresindeki yükseklik dokuları tam boyda tutulur; binaların içinde ot bitmez.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9FloridaSystem.h"
#include "A9Ground.generated.h"

UCLASS()
class AETHER9_API UA9Ground : public UA9FloridaSystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	/** Kutunun içinde arazi otu bitmez. */
	static void Bare(AActor* Owner, const FBox& Box);
	bool bHold = true;
	FString State() const;
private:
	float Wait = 0.f; int32 Maps = 0, Coarse = 0, Worst = 0, Ever = 0;
};
