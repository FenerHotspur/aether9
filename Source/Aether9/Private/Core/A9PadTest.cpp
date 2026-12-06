// A9PadTest.cpp
// Test aracı: Xbox kumandası girdisini Slate'in girdi yoluna enjekte eder (gerçek kumanda ile aynı yol:
// odaklı UMG menüsü -> oyun görüntü alanı -> PlayerController -> Enhanced Input).
//
//   a9.Pad <TuşAdı> [değer=1] [süre_sn=0.15]
//   ör.  a9.Pad Gamepad_DPad_Down          a9.Pad Gamepad_FaceButton_Bottom
//        a9.Pad Gamepad_RightTriggerAxis 1 1.5      a9.Pad Gamepad_RightX 0.8 1.0
//
// Analog eksenler süre boyunca her karede yeniden gönderilir, sonunda 0 gönderilir. Dijital tuşlar
// basılı tutulur ve süre sonunda bırakılır. Kumanda yokken yalnızca doğrulama içindir.

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Pad, Log, All);

namespace
{
	int32 GA9PadEvents = 0;

	void SendAnalog(const FKey& Key, float Value)
	{
		if (!FSlateApplication::IsInitialized()) { return; }
		const FAnalogInputEvent E(Key, FModifierKeysState(), 0, false, 0, 0, Value);
		FSlateApplication::Get().ProcessAnalogInputEvent(E);
		++GA9PadEvents;
	}

	void SendKey(const FKey& Key, bool bDown)
	{
		if (!FSlateApplication::IsInitialized()) { return; }
		const FKeyEvent E(Key, FModifierKeysState(), 0, false, 0, 0);
		if (bDown) { FSlateApplication::Get().ProcessKeyDownEvent(E); }
		else { FSlateApplication::Get().ProcessKeyUpEvent(E); }
		++GA9PadEvents;
	}

	FAutoConsoleCommand CmdPad(
		TEXT("a9.Pad"),
		TEXT("Test: kumanda tuşu/ekseni enjekte et. a9.Pad <TusAdi> [deger=1] [sure_sn=0.15]"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			if (Args.Num() < 1)
			{
				UE_LOG(LogA9Pad, Warning, TEXT("[A9] a9.Pad <TusAdi> [deger] [sure]"));
				return;
			}
			const FKey Key(*Args[0]);
			if (!Key.IsValid())
			{
				UE_LOG(LogA9Pad, Warning, TEXT("[A9] a9.Pad: bilinmeyen tuş %s"), *Args[0]);
				return;
			}
			const float Value = Args.Num() > 1 ? FCString::Atof(*Args[1]) : 1.f;
			const double Hold = Args.Num() > 2 ? FMath::Max(FCString::Atod(*Args[2]), 0.02) : 0.15;
			const double End = FPlatformTime::Seconds() + Hold;

			if (Key.IsAxis1D())
			{
				SendAnalog(Key, Value);
				FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Key, Value, End](float)
				{
					if (FPlatformTime::Seconds() < End)
					{
						SendAnalog(Key, Value);
						return true;
					}
					SendAnalog(Key, 0.f);
					return false;
				}));
			}
			else
			{
				SendKey(Key, true);
				FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Key](float)
				{
					SendKey(Key, false);
					return false;
				}), static_cast<float>(Hold));
			}
			UE_LOG(LogA9Pad, Display, TEXT("[A9] a9.Pad %s %.2f %.2fs"), *Key.ToString(), Value, Hold);
		}));
}
