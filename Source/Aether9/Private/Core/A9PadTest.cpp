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
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Engine/TextureRenderTarget2D.h"
#include "HAL/FileManager.h"
#include "ImageUtils.h"
#include "Misc/Paths.h"
#include "Slate/WidgetRenderer.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/IConsoleManager.h"
#include "Horizon/A9HorizonSim.h"
#include "InputCoreTypes.h"
#include "Living/A9LunarMemory.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Mission/A9MissionProgram.h"
#include "UI/A9MainMenuWidget.h"
#include "UI/A9Subtitle.h"
#include "Engine/UserInterfaceSettings.h"
#include "UI/A9MenuSubsystem.h"
#include "Widgets/SWindow.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Pad, Log, All);

namespace
{
	int32 GA9PadEvents = 0;

	// Test penceresi arkada kalinca klavye odagi bosalir ve basilan tus hicbir yere gitmez (is2 ve cv5, 29 Aralik 03:22). Yalniz bos odak doldurulur: acik menunun odagina dokunulmaz.
	void KeepFocus()
	{
		if (!FSlateApplication::Get().GetUserFocusedWidget(0).IsValid()) { FSlateApplication::Get().SetAllUserFocusToGameViewport(); UE_LOG(LogA9Pad, Display, TEXT("[A9] PAD: odak bostu, oyuna verildi")); }
	}

	void SendAnalog(const FKey& Key, float Value)
	{
		if (!FSlateApplication::IsInitialized()) { return; }
		KeepFocus();
		const FAnalogInputEvent E(Key, FModifierKeysState(), 0, false, 0, 0, Value);
		FSlateApplication::Get().ProcessAnalogInputEvent(E);
		++GA9PadEvents;
	}

	void SendKey(const FKey& Key, bool bDown)
	{
		if (!FSlateApplication::IsInitialized()) { return; }
		KeepFocus();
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

	// a9.Fare <x 0..1> <y 0..1> [sol|sag]  : fareyi pencere oranıyla taşır, istenirse tıklar (Slate'in gerçek fare yolu).
	FAutoConsoleCommand CmdMouse(
		TEXT("a9.Fare"),
		TEXT("Test: fare hareketi / tiklamasi. a9.Fare <x 0..1> <y 0..1> [sol|sag]"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			TSharedPtr<SWindow> Window = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWindow() : nullptr;
			if (Args.Num() < 2 || !Window.IsValid()) { return; }
			const FSlateRect R = Window->GetClientRectInScreen();
			const FVector2D Pos(R.Left + (R.Right - R.Left) * FCString::Atof(*Args[0]), R.Top + (R.Bottom - R.Top) * FCString::Atof(*Args[1]));
			FSlateApplication& App = FSlateApplication::Get();
			const FVector2D Last = App.GetCursorPos();
			App.SetCursorPos(Pos);
			const TSet<FKey> None;
			App.ProcessMouseMoveEvent(FPointerEvent(0, Pos - FVector2D(6.0, 0.0), Last, None, EKeys::Invalid, 0.f, FModifierKeysState()));
			App.ProcessMouseMoveEvent(FPointerEvent(0, Pos, Pos - FVector2D(6.0, 0.0), None, EKeys::Invalid, 0.f, FModifierKeysState()));
			if (Args.Num() > 2)
			{
				const FKey Button = Args[2] == TEXT("sag") ? EKeys::RightMouseButton : EKeys::LeftMouseButton;
				TSet<FKey> Down;
				Down.Add(Button);
				App.ProcessMouseButtonDownEvent(Window->GetNativeWindow(), FPointerEvent(0, Pos, Pos, Down, Button, 0.f, FModifierKeysState()));
				App.ProcessMouseButtonUpEvent(FPointerEvent(0, Pos, Pos, None, Button, 0.f, FModifierKeysState()));
			}
			UE_LOG(LogA9Pad, Display, TEXT("[A9] a9.Fare %.0f %.0f %s"), Pos.X, Pos.Y, Args.Num() > 2 ? *Args[2] : TEXT("-"));
		}));

	// a9.MenuCiz <en> <boy> <ad> : menüyü ekrandan bağımsız boyutta (1440p, 4K, 21:9) dokuya çizer ve PNG kaydeder.
	FAutoConsoleCommandWithWorldAndArgs CmdMenuDraw(
		TEXT("a9.MenuCiz"),
		TEXT("Test: menuyu istenen boyutta PNG olarak cizer. a9.MenuCiz <en> <boy> <ad>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const UA9MenuSubsystem* S = World ? World->GetSubsystem<UA9MenuSubsystem>() : nullptr;
			UA9MainMenuWidget* W = S && S->IsMenuOpen() ? S->GetMenuWidget() : nullptr;
			if (Args.Num() < 3 || !W) { return; }
			const FIntPoint Size(FCString::Atoi(*Args[0]), FCString::Atoi(*Args[1]));
			const float Scale = GetDefault<UUserInterfaceSettings>()->GetDPIScaleBasedOnSize(Size);
			UTextureRenderTarget2D* RT = NewObject<UTextureRenderTarget2D>();
			RT->RenderTargetFormat = RTF_RGBA8;
			RT->ClearColor = FLinearColor::Black;
			RT->InitAutoFormat(Size.X, Size.Y);
			RT->UpdateResourceImmediate(true);
			FWidgetRenderer Renderer(true, true);
			for (int32 i = 0; i < 3; ++i) { Renderer.DrawWidget(RT, W->TakeWidget(), Scale, FVector2D(Size), 0.016f); }
			FlushRenderingCommands();
			const FString Path = FPaths::ScreenShotDir() / (Args[2] + TEXT(".png"));
			if (TUniquePtr<FArchive> Ar{ IFileManager::Get().CreateFileWriter(*Path) }) { FImageUtils::ExportRenderTarget2DAsPNG(RT, *Ar); }
			UE_LOG(LogA9Pad, Display, TEXT("[A9] MENU cizim %dx%d olcek %.3f -> %s"), Size.X, Size.Y, Scale, *Path);
		}));

	// a9.AltyaziCiz <en> <boy> <ad> : ekrandaki altyazıyı istenen boyutta (4K, 21:9, 32:9, 4:3) gri zemine çizer.
	FAutoConsoleCommandWithWorldAndArgs CmdSubDraw(
		TEXT("a9.AltyaziCiz"),
		TEXT("Test: altyaziyi istenen boyutta PNG olarak cizer. a9.AltyaziCiz <en> <boy> <ad>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const UA9SubtitleSubsystem* S = World ? World->GetSubsystem<UA9SubtitleSubsystem>() : nullptr;
			UA9SubtitleWidget* W = S ? S->GetPanel() : nullptr;
			if (Args.Num() < 3 || !W) { return; }
			const FIntPoint Size(FCString::Atoi(*Args[0]), FCString::Atoi(*Args[1]));
			const float Scale = GetDefault<UUserInterfaceSettings>()->GetDPIScaleBasedOnSize(Size);
			UTextureRenderTarget2D* RT = NewObject<UTextureRenderTarget2D>();
			RT->RenderTargetFormat = RTF_RGBA8;
			RT->ClearColor = FLinearColor(0.22f, 0.23f, 0.25f, 1.f);
			RT->InitAutoFormat(Size.X, Size.Y);
			RT->UpdateResourceImmediate(true);
			FWidgetRenderer Renderer(true, false);
			for (int32 i = 0; i < 3; ++i) { Renderer.DrawWidget(RT, W->TakeWidget(), Scale, FVector2D(Size), 0.016f); }
			FlushRenderingCommands();
			const FString Path = FPaths::ScreenShotDir() / (Args[2] + TEXT(".png"));
			if (TUniquePtr<FArchive> Ar{ IFileManager::Get().CreateFileWriter(*Path) }) { FImageUtils::ExportRenderTarget2DAsPNG(RT, *Ar); }
			UE_LOG(LogA9Pad, Display, TEXT("[A9] ALTYAZI cizim %dx%d olcek %.3f -> %s"), Size.X, Size.Y, Scale, *Path);
		}));

	FAutoConsoleCommandWithWorldAndArgs CmdHorizon(
		TEXT("a9.Ufuk"),
		TEXT("Dark Horizon: durum | brif | gorevler; yalnız -A9TestKayit ile: doldur | eksik | sil"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			FA9LunarMemoryRecord& M = A9LunarMemory::Get();
			const UA9MenuSubsystem* S = World ? World->GetSubsystem<UA9MenuSubsystem>() : nullptr;
			UA9MainMenuWidget* W = S && S->IsMenuOpen() ? S->GetMenuWidget() : nullptr;
			if (A == TEXT("brif") && W) { W->ShowBriefing(UA9MissionProgram::Find(TEXT("DarkHorizon"))); }
			if (FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit")))
			{
				if (A == TEXT("sil")) { A9LunarMemory::ResetTest(); }
				if (A == TEXT("doldur") || A == TEXT("eksik")) { M = FA9LunarMemoryRecord(); A9Horizon::FillForTest(M); if (A == TEXT("eksik")) { M.Base.RelayTest = 3.f; M.Station.PumpedKg = 2200.f; M.Base.BatteryKwh = 1.f; } A9Horizon::Authorize(M); A9LunarMemory::Save(); }
			}
			TArray<FA9Requirement> R;
			A9Horizon::Requirements(M, R);
			for (const FA9Requirement& X : R) { UE_LOG(LogA9Pad, Display, TEXT("[A9] UFUK %s | %s | %.0f%%"), *X.Name, *X.Now, X.Progress * 100.f); }
			UE_LOG(LogA9Pad, Display, TEXT("[A9] UFUK %d / 10, yetki %d, baslatma: %s"), A9Horizon::Met(M), M.Horizon.bAuthorized ? 1 : 0, *UA9MissionProgram::LockReason(UA9MissionProgram::Find(TEXT("DarkHorizon"))));
		}));

	FAutoConsoleCommandWithWorldAndArgs CmdMenuOpen(
		TEXT("a9.MenuAc"),
		TEXT("Test: adi verilen metinle baslayan menu satirini acar (alt cizgi = bosluk)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const UA9MenuSubsystem* S = World ? World->GetSubsystem<UA9MenuSubsystem>() : nullptr;
			UA9MainMenuWidget* W = S && S->IsMenuOpen() ? S->GetMenuWidget() : nullptr;
			UE_LOG(LogA9Pad, Display, TEXT("[A9] MENU AC %s: %d"), Args.Num() ? *Args[0] : TEXT("-"), W && Args.Num() ? (W->OpenByName(Args[0].Replace(TEXT("_"), TEXT(" "))) ? 1 : 0) : -1);
		}));

	FAutoConsoleCommandWithWorldAndArgs CmdMenuState(
		TEXT("a9.MenuDurum"),
		TEXT("Menu durumunu gunluge yazar: panel, secim, deger."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const UA9MenuSubsystem* S = World ? World->GetSubsystem<UA9MenuSubsystem>() : nullptr;
			const UA9MainMenuWidget* W = S && S->IsMenuOpen() ? S->GetMenuWidget() : nullptr;
			UE_LOG(LogA9Pad, Display, TEXT("[A9] MENU %s | %s"), Args.Num() ? *FString::Join(Args, TEXT(" ")) : TEXT("-"), W ? *W->GetDebugState() : TEXT("kapali"));
		}));
}
