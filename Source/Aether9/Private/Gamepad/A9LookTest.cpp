// A9LookTest.cpp
// Kamera eksenlerinin oyundaki sınaması: ayarı menünün kullandığı yoldan çevirir, sağ çubuğu gerçek girdi yolundan oynatır, kameranın kaç derece döndüğünü ölçer.
//   a9.BakisTest            Xbox (Slate) ve PlayStation (DualSense raporu) yolları x dört ayar x iki eksen; sonra ayarları eski haline döndürür
//   a9.BakisTest yaz <X> <Y> ayarları menü yolundan kurar ve kaydeder (yeniden açınca kalıyor mu sınaması için)
//   a9.BakisTest durum      etkin değer, menüde görünen yazı ve dosyadaki değer

#include "CoreMinimal.h"
#include "Camera/PlayerCameraManager.h"
#include "Containers/Ticker.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Gamepad/A9Gamepad.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Misc/ConfigCacheIni.h"
#include "Player/AstronautPawn.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Look, Log, All);

namespace
{
	int32 LookRow(const TCHAR* CVar)
	{
		const TConstArrayView<A9Gamepad::FSetting> L = A9Gamepad::Settings();
		for (int32 i = 0; i < L.Num(); ++i) { if (FCString::Stricmp(L[i].CVar, CVar) == 0) { return i; } }
		return INDEX_NONE;
	}
	int32 LookGet(const TCHAR* CVar) { const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(CVar); return V ? V->GetInt() : -1; }
	/** Menüdeki ok tuşu ne yapıyorsa onu yapar. */
	void LookSet(const TCHAR* CVar, int32 Want) { const int32 R = LookRow(CVar); if (R != INDEX_NONE && LookGet(CVar) != Want) { A9Gamepad::Cycle(R, 1); } }

	FString LookState()
	{
		FString Out;
		for (const TCHAR* C : { TEXT("a9.PadBakisTersX"), TEXT("a9.PadBakisTers") })
		{
			const int32 R = LookRow(C);
			int32 File = -1;
			if (R != INDEX_NONE) { GConfig->GetInt(TEXT("Aether9.Gamepad"), A9Gamepad::Settings()[R].Key, File, GGameUserSettingsIni); }
			Out += FString::Printf(TEXT("%s etkin %d menü %s dosya %d   "), C, LookGet(C), R != INDEX_NONE ? *A9Gamepad::Label(R) : TEXT("YOK"), File);
		}
		return Out;
	}

	struct FLookRun
	{
		TWeakObjectPtr<UWorld> World;
		int32 Step = 0, OldX = 0, OldY = 0, Bad = 0;
		double T = 0.0;
		FVector2D From = FVector2D::ZeroVector;
		bool bPushed = false;
	};

	/** Kameranın yatay ve dikey açısı. Kabinde koltuğa göre, dışarıda dünyaya göre. */
	FVector2D LookAngles(const APlayerController* PC)
	{
		if (const AAstronautPawn* P = Cast<AAstronautPawn>(PC->GetViewTarget())) { return P->GetHeadAngles(); }
		const FRotator R = PC->PlayerCameraManager->GetCameraRotation();
		return FVector2D(R.Yaw, R.Pitch);
	}

	void LookPush(UWorld* W, bool bSony, float X, float Y)
	{
		if (bSony)
		{
			uint8 R[78] = {};
			R[0] = 1; R[1] = R[2] = 128; R[8] = 8;
			R[3] = static_cast<uint8>(FMath::Clamp(FMath::RoundToInt(127.5f + X * 127.5f), 0, 255));
			R[4] = static_cast<uint8>(FMath::Clamp(FMath::RoundToInt(127.5f - Y * 127.5f), 0, 255));      // Sony'de yukarı 0'dır
			if (X == 0.f) { R[3] = 128; }
			if (Y == 0.f) { R[4] = 128; }
			if (UA9GamepadSubsystem* G = W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UA9GamepadSubsystem>() : nullptr) { G->TestSony(R, 64, 0x0CE6); }
			return;
		}
		FSlateApplication& App = FSlateApplication::Get();
		App.ProcessAnalogInputEvent(FAnalogInputEvent(EKeys::Gamepad_RightX, FModifierKeysState(), 0, false, 0, 0, X));
		App.ProcessAnalogInputEvent(FAnalogInputEvent(EKeys::Gamepad_RightY, FModifierKeysState(), 0, false, 0, 0, Y));
	}

	bool LookTick(FLookRun& R, float Dt)
	{
		UWorld* W = R.World.Get();
		const APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr;
		constexpr int32 Steps = 2 * 4 * 6;      // yol x ayar x (sağ, sol, yukarı, aşağı, ölü bölge, yana iterken kaçak)
		if (!PC || !PC->PlayerCameraManager || R.Step >= Steps)
		{
			LookSet(TEXT("a9.PadBakisTersX"), R.OldX); LookSet(TEXT("a9.PadBakisTers"), R.OldY);
			UE_LOG(LogA9Look, Display, TEXT("[A9] BAKIS TEST bitti: %d adım, %d hatalı; ayarlar geri: %s"), R.Step, R.Bad, *LookState());
			return false;
		}
		const bool bSony = R.Step >= Steps / 2;
		const int32 Set = (R.Step / 6) % 4, Move = R.Step % 6;
		const float X = Move == 0 ? 0.8f : Move == 1 ? -0.8f : Move == 4 ? 0.09f : Move == 5 ? 0.8f : 0.f, Y = Move == 2 ? 0.8f : Move == 3 ? -0.8f : Move == 5 ? 0.16f : 0.f;
		R.T += Dt;
		if (!R.bPushed)
		{
			if (R.T < 0.45) { LookPush(W, bSony, 0.f, 0.f); return true; }      // bakış dursun
			LookSet(TEXT("a9.PadBakisTersX"), Set & 1); LookSet(TEXT("a9.PadBakisTers"), Set >> 1);
			R.From = LookAngles(PC); R.bPushed = true; R.T = 0.0;
		}
		if (R.T < 0.30) { LookPush(W, bSony, X, Y); return true; }
		const FVector2D To = LookAngles(PC), D(FMath::FindDeltaAngleDegrees(R.From.X, To.X), FMath::FindDeltaAngleDegrees(R.From.Y, To.Y));
		LookPush(W, bSony, 0.f, 0.f);
		const double WantX = Move < 2 || Move == 5 ? (Move == 1 ? -1.0 : 1.0) * (Set & 1 ? -1.0 : 1.0) : 0.0, WantY = Move == 2 || Move == 3 ? (Move == 2 ? 1.0 : -1.0) * (Set & 2 ? -1.0 : 1.0) : 0.0;
		auto Fits = [](double Got, double Want) { return Want == 0.0 ? FMath::Abs(Got) < 0.6 : Got * Want > 1.0; };
		const bool bOk = Fits(D.X, WantX) && Fits(D.Y, WantY);
		R.Bad += bOk ? 0 : 1;
		static const TCHAR* const Sets[4] = { TEXT("normal"), TEXT("ters X"), TEXT("ters Y"), TEXT("ikisi ters") };
		static const TCHAR* const Moves[6] = { TEXT("sağ"), TEXT("sol"), TEXT("yukarı"), TEXT("aşağı"), TEXT("ölü bölge"), TEXT("sağa, hafif yukarı kaçak") };
		UE_LOG(LogA9Look, Display, TEXT("[A9] BAKIS %s | %s | çubuk %s | kamera yatay %+.1f dikey %+.1f | %s"), bSony ? TEXT("PlayStation") : TEXT("Xbox"), Sets[Set], Moves[Move], D.X, D.Y, bOk ? TEXT("GEÇTİ") : TEXT("KALDI"));
		++R.Step; R.T = 0.0; R.bPushed = false;
		return true;
	}

	FAutoConsoleCommandWithWorldAndArgs CmdLookTest(TEXT("a9.BakisTest"), TEXT("Kamera eksenlerini ölçer. a9.BakisTest | yaz <X> <Y> | durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || !FSlateApplication::IsInitialized()) { return; }
		if (Args.Num() && Args[0] == TEXT("yaz") && Args.Num() > 2) { LookSet(TEXT("a9.PadBakisTersX"), FCString::Atoi(*Args[1])); LookSet(TEXT("a9.PadBakisTers"), FCString::Atoi(*Args[2])); }
		UE_LOG(LogA9Look, Display, TEXT("[A9] BAKIS durum: %s"), *LookState());
		if (Args.Num()) { return; }
		TSharedRef<FLookRun> R = MakeShared<FLookRun>();
		R->World = World; R->OldX = LookGet(TEXT("a9.PadBakisTersX")); R->OldY = LookGet(TEXT("a9.PadBakisTers"));
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([R](float Dt) { return LookTick(*R, Dt); }));
	}));
}
