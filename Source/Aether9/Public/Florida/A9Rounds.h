// A9Rounds.h : her gün kapıya gelenler (sahip, 29 Aralık 2026 00:12: "postacı, gazeteci çocuk, bunlar da eksik"). Şimdilik gazete: sabah 05.45'ten sonra sundurmaya atılır, E ile alınıp okunur.
// Gazeteci çocuğun bedeni ilk kadın ve erkek onaylanınca gelir; o güne kadar gazete yalnız oyuncu bakmazken gelir, düşüşü duyulur. Sayfası yazılmamış günde gazete gelmez.
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9FloridaSystem.h"
#include "A9Rounds.generated.h"

class AA9House;
class AA9Paper;

UCLASS()
class AETHER9_API UA9Rounds : public UA9FloridaSystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	FString Report() const;

private:
	/** Evin ön kapısının dışında, eşikten bir adım ötede boş döşeme (dünya, cm). Ölçülür, ezberlenmez. */
	bool Porch(const AA9House* H, FTransform& Out) const;
	bool Seen(const FVector& At) const;
	void Box();
	bool bBox = false;
	TWeakObjectPtr<AA9Paper> Now, Old;
	int32 Last = 0, Lost = 0; float LookIn = 2.f; bool bFresh = true;
};
