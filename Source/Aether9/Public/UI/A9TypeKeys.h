// A9TypeKeys.h
// Daktilo başındayken klavyeyi alan görünmez pencere: harfler işletim sisteminin klavye düzeninden gelir (ğ, ş, ı, æ, ø, å). Çizdiği bir şey yoktur.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "A9TypeKeys.generated.h"

UCLASS()
class AETHER9_API UA9TypeKeys : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Basılan harfler ve özel tuşlar; daktilo her karede alıp boşaltır. */
	TArray<TCHAR> Typed;
	TArray<FKey> Pressed;
	bool bShift = false;

protected:
	virtual void NativeOnInitialized() override;
	virtual FReply NativeOnKeyChar(const FGeometry& G, const FCharacterEvent& E) override;
	virtual FReply NativeOnKeyDown(const FGeometry& G, const FKeyEvent& E) override;
	virtual FReply NativeOnKeyUp(const FGeometry& G, const FKeyEvent& E) override;
};
