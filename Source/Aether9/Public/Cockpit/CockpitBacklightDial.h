// CockpitBacklightDial.h
// INSTRUMENT BACKLIGHT: Panel 5'teki dekor reosta (SM_A9_KE_P5_Reosta_3) çalışır hâle gelir.
// Harita ve geometri değişmez: oyun başında dekor parça gizlenir, aynı mesh / malzeme / konumla döner kadran doğar.

#pragma once

#include "CoreMinimal.h"
#include "Cockpit/BaseCockpitSwitch.h"
#include "CockpitBacklightDial.generated.h"

class ASpacecraftActor;
class UBoxComponent;

UCLASS()
class AETHER9_API ACockpitBacklightDial : public ABaseCockpitSwitch
{
	GENERATED_BODY()

public:
	ACockpitBacklightDial();

	/** Dekor reostayı bulup yerine kadranı kurar. Zaten kuruluysa ya da parça yoksa nullptr. */
	static ACockpitBacklightDial* Install(ASpacecraftActor* Craft);

protected:
	/** KE mesh'lerinin basit çarpışması yok: bakış izi için küçük kutu. */
	UPROPERTY(VisibleAnywhere, Category = "Components")
	TObjectPtr<UBoxComponent> FocusBox;
};
