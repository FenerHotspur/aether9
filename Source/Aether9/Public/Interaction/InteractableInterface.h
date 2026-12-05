// InteractableInterface.h
// Kokpitteki tüm etkileşilebilir nesnelerin (şalter, buton, kadran, ileride kapak/kol vb.)
// ortak sözleşmesi. Pawn yalnızca bu arayüzü tanır; somut sınıfları bilmez.

#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "InteractableInterface.generated.h"

class APawn;

UINTERFACE(MinimalAPI, BlueprintType)
class UInteractableInterface : public UInterface
{
	GENERATED_BODY()
};

class AETHER9_API IInteractableInterface
{
	GENERATED_BODY()

public:
	/** Oyuncunun bakış odağı bu nesneye girdi (vurgu / ipucu göster). */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	void OnFocusBegin(APawn* Interactor);

	/** Bakış odağı nesneden çıktı. */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	void OnFocusEnd(APawn* Interactor);

	/** Etkileşim tuşuna basıldı (A / RT). */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	void OnInteractPressed(APawn* Interactor);

	/** Etkileşim tuşu bırakıldı (yaylı/momentary kontroller için). */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	void OnInteractReleased(APawn* Interactor);

	/** Analog ayar girdisi, -1..+1 (döner kadranlar için; her karede çağrılır). */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	void OnInteractAxis(APawn* Interactor, float AxisValue);

	/** Bu nesne şu an odaklanılabilir / kullanılabilir mi? */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	bool CanInteract(const APawn* Interactor) const;

	/** HUD'da gösterilecek kısa etiket (ör. "DESCENT ENGINE ARM"). */
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	FText GetInteractionPrompt() const;
};
