// A9TapeDeck.h
// Arşivin çalışan makaralı teybi (Tools/a9_md_teyp.py). Bantlar Content/Data/Media/bant.txt içindedir (Tools/a9_md_bant.py).
// Radyoyla aynı eller: E çalar ya da durdurur, sol sağ sarar, Q sıradaki bandı takar, yukarı aşağı ses. Bant kaldığı yerde durur.
// Makaraların dönüşü bandın hızından (19 cm/s) ve sargının yarıçapından, göstergeler kaydın gerçek zarfından gelir.
#pragma once

#include "CoreMinimal.h"
#include "Media/A9MediaSet.h"
#include "A9TapeDeck.generated.h"

namespace A9Media
{
	struct FTapeLine { double At = 0.0; FString Who, Said; };
	struct FTape { FString Id, Title; int32 Kind = 0; TArray<FTapeLine> Lines; TArray<uint8> Level; };      // Kind 1 arşiv kaydı, 0 canlandırma, 2 oyunun kendi kişisi
	AETHER9_API const TArray<FTape>& Tapes();
	/** Sınama: hata listesi, boşsa her bant yerinde. */
	AETHER9_API TArray<FString> CheckTapes();
}

UCLASS()
class AETHER9_API UA9TapeDeck : public UA9MediaSet
{
	GENERATED_BODY()

public:
	virtual void TickComponent(float Dt, ELevelTick Type, FActorComponentTickFunction* Tick) override;
	virtual void Build(bool bInTv, bool bBody, double InAt, int32 InBand, float InPower) override;
	virtual void Toggle() override { SetOn(!bOn); }
	virtual void SetOn(bool bNow) override;
	virtual void Turn(float Way, float Dt) override;
	virtual void NextBand() override;
	virtual void TuneTo(double InAt) override;
	virtual void Louder(int32 Way) override;
	virtual FString State() const override;
	virtual bool IsTape() const override { return true; }
	/** Takılı bandın kimliği ve yeri (sn). */
	FString Playing() const { return A9Media::Tapes().IsValidIndex(Tape) ? A9Media::Tapes()[Tape].Id : FString(); }
	double Where() const { return Pos; }

private:
	double Length() const;
	void Hear();
	void Hush();
	void Pose();

	int32 Tape = 0, Line = -1;
	double Pos = 0.0;
	float Spin[2] = { 0.f, 0.f }, Needle = 0.f, Wind = 0.f, WindWant = 0.f, Change = 0.f;
};
