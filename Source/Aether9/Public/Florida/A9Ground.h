// A9Ground.h : binaların içinde arazi otu bitmez; arazinin yükseklik dokuları ölçülür (a9.Zemin durum) ve istenirse tam boyda tutulur.
// Siren odasının titreyen zemini araziden DEĞİLDİ (ölçüldü, 28 Aralık 2026): dış kabuğun betonu odanın zeminiyle aynı yükseklikteydi, bkz. Tools/blender/a9_doseme_indir.py.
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
	bool bHold = false;
	FString State() const;
private:
	float Wait = 0.f; int32 Maps = 0, Coarse = 0, Worst = 0, Ever = 0;
};
