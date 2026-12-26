// A9TypeKeys.cpp

#include "UI/A9TypeKeys.h"

#include "InputCoreTypes.h"

void UA9TypeKeys::NativeOnInitialized()
{
	Super::NativeOnInitialized();
	SetIsFocusable(true);
}

FReply UA9TypeKeys::NativeOnKeyChar(const FGeometry& G, const FCharacterEvent& E)
{
	const TCHAR C = E.GetCharacter();
	if (C >= 32 && C != 127 && Typed.Num() < 16) { Typed.Add(C); }
	return FReply::Handled();
}

FReply UA9TypeKeys::NativeOnKeyDown(const FGeometry& G, const FKeyEvent& E)
{
	const FKey K = E.GetKey();
	bShift = E.IsShiftDown();
	if (K.IsGamepadKey() || K == EKeys::Tilde || (K.IsMouseButton())) { return FReply::Unhandled(); }
	if (K == EKeys::Enter || K == EKeys::BackSpace || K == EKeys::Escape || K == EKeys::Tab || K == EKeys::Delete || K == EKeys::Left || K == EKeys::Right)
	{
		if (Pressed.Num() < 8) { Pressed.Add(K == EKeys::Enter && E.IsControlDown() ? EKeys::Tab : K); }
	}
	return FReply::Handled();
}

FReply UA9TypeKeys::NativeOnKeyUp(const FGeometry& G, const FKeyEvent& E)
{
	bShift = E.IsShiftDown();
	return E.GetKey().IsGamepadKey() ? FReply::Unhandled() : FReply::Handled();
}
