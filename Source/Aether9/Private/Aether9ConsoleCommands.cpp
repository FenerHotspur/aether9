// Aether9ConsoleCommands.cpp
// Oyun içi test komutları (~ konsolu). Paketlenmiş Development sürümünde de çalışır.
//   a9.Zorluk 0|1|2          Training / Standard / Apollo
//   a9.Inis [irtifa_m] [dikey_hiz]   aracı havaya alır, P63'ü başlatır (varsayılan 900 m, -20 m/s)
//   a9.Ariza <ad>            radar_kesinti | radar_kayma | radar_gurultu | radar_kayip | busa | busb | itki | 1202
//   a9.ArizaTemizle          radar ve itki arızalarını temizler (bara sigortası: şalteri kapat/aç)
//   a9.Durum                 program, irtifalar, uyarılar, arıza günlüğü
//   a9.Bench [sure_sn] [quit] 6 sn ısınma + ölçüm (varsayılan 25 sn): FPS ort/%1 düşük/min, GPU ms, video belleği.
//                            Sonuç: Saved/A9Bench.txt (+ log'a rhi.DumpMemory). "quit" -> bitince oyundan çıkar.

#include "CoreMinimal.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif
#include "Engine/Engine.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/World.h"
#include "RenderUtils.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Containers/Ticker.h"
#include "DynamicRHI.h"
#include "RHI.h"
#include "RenderTimer.h"
#include "HAL/PlatformMemory.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UnrealEngine.h"
#include "Misc/CoreDelegates.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/SWindow.h"
#include "Components/PrimitiveComponent.h"
#include "GameFramework/PlayerController.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Player/AstronautPawn.h"
#include "Rendering/A9Upscale.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/FailureDirectorComponent.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"

namespace
{
	ASpacecraftActor* FindCraft(UWorld* World)
	{
		if (!World)
		{
			return nullptr;
		}
		for (TActorIterator<ASpacecraftActor> It(World); It; ++It)
		{
			return *It;
		}
		return nullptr;
	}

	void Say(const FString& Text, const FColor& Color = FColor::Cyan)
	{
		UE_LOG(LogTemp, Display, TEXT("[A9] %s"), *Text);
		if (GEngine)
		{
			GEngine->AddOnScreenDebugMessage(-1, 6.f, Color, Text);
		}
	}

	const TCHAR* DifficultyName(EA9Difficulty D)
	{
		switch (D)
		{
		case EA9Difficulty::Training: return TEXT("Training (arıza yok, kusursuz seyir)");
		case EA9Difficulty::Standard: return TEXT("Standard (1 rastgele arıza)");
		default:                      return TEXT("Apollo (2-3 arıza, bara arızaları dahil)");
		}
	}

	FAutoConsoleCommandWithWorldAndArgs CmdZorluk(
		TEXT("a9.Zorluk"),
		TEXT("Zorluk: 0 Training, 1 Standard, 2 Apollo"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			ASpacecraftActor* Craft = FindCraft(World);
			if (!Craft || Args.Num() < 1)
			{
				Say(TEXT("Kullanım: a9.Zorluk 0|1|2"), FColor::Yellow);
				return;
			}
			const EA9Difficulty D = static_cast<EA9Difficulty>(FMath::Clamp(FCString::Atoi(*Args[0]), 0, 2));
			Craft->GetFailureDirector()->SetDifficulty(D);
			Say(FString::Printf(TEXT("Zorluk: %s"), DifficultyName(D)));
		}));

	FAutoConsoleCommandWithWorldAndArgs CmdInis(
		TEXT("a9.Inis"),
		TEXT("Aracı havaya alır ve P63'ü başlatır: a9.Inis [irtifa_m=900] [dikey_hiz=-20]"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			ASpacecraftActor* Craft = FindCraft(World);
			if (!Craft)
			{
				return;
			}
			// O1: yörünge aktifse önce gerçek fiziğe dön (irtifa okuması yörünge modelinden gelmesin)
			if (UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>())
			{
				Story->AbortOrbit();
			}
			const float AltM = Args.Num() > 0 ? FMath::Clamp(FCString::Atof(*Args[0]), 3.f, 3000.f) : 900.f;
			const float VS = Args.Num() > 1 ? FMath::Clamp(FCString::Atof(*Args[1]), -60.f, 10.f) : -20.f;

			const float CurrentAlt = FMath::Max(Craft->GetTelemetryComponent()->GetTelemetry().TrueAltitude, 0.f);
			FVector Location = Craft->GetActorLocation();
			Location.Z += (AltM - CurrentAlt) * 100.f;
			const FRotator Level(0.f, Craft->GetActorRotation().Yaw, 0.f);
			Craft->SetActorLocationAndRotation(Location, Level, false, nullptr, ETeleportType::TeleportPhysics);
			if (UPrimitiveComponent* Root = Cast<UPrimitiveComponent>(Craft->GetRootComponent()))
			{
				Root->SetPhysicsLinearVelocity(FVector(0.f, 0.f, VS * 100.f));
				Root->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
			}
			Craft->ResetLandingState();
			Craft->GetFailureDirector()->ClearAllFailures();   // önceki denemenin arızaları ve planı silinir
			Craft->GetGuidanceComputer()->SetProgram(0);   // senaryo yeniden kurulsun
			Craft->GetGuidanceComputer()->SetProgram(63);
			Say(FString::Printf(TEXT("İniş başladı: %.0f m, %.1f m/s, P63. Zorluk: %s"), AltM, VS,
				DifficultyName(Craft->GetFailureDirector()->GetDifficulty())), FColor::Green);
		}));

	FAutoConsoleCommandWithWorldAndArgs CmdAriza(
		TEXT("a9.Ariza"),
		TEXT("Arıza tetikler: radar_kesinti | radar_kayma | radar_gurultu | radar_kayip | busa | busb | itki | 1202"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			ASpacecraftActor* Craft = FindCraft(World);
			if (!Craft || Args.Num() < 1)
			{
				Say(TEXT("Kullanım: a9.Ariza radar_kesinti|radar_kayma|radar_gurultu|radar_kayip|busa|busb|itki|1202"), FColor::Yellow);
				return;
			}
			static const TMap<FString, EA9Failure> Map = {
				{ TEXT("radar_kesinti"), EA9Failure::RadarDropout }, { TEXT("radar_kayma"), EA9Failure::RadarBias },
				{ TEXT("radar_gurultu"), EA9Failure::RadarNoise },  { TEXT("radar_kayip"), EA9Failure::RadarLoss },
				{ TEXT("busa"), EA9Failure::BusATrip },             { TEXT("busb"), EA9Failure::BusBTrip },
				{ TEXT("itki"), EA9Failure::PartialThrustLoss },    { TEXT("1202"), EA9Failure::ProgramAlarm1202 } };
			const EA9Failure* Found = Map.Find(Args[0].ToLower());
			if (!Found)
			{
				Say(TEXT("Bilinmeyen arıza adı."), FColor::Yellow);
				return;
			}
			Craft->GetFailureDirector()->TriggerFailure(*Found, -1.f, -1.f, TEXT("konsol"));
			Say(FString::Printf(TEXT("Arıza tetiklendi: %s"), *Args[0]), FColor::Orange);
		}));

	FAutoConsoleCommandWithWorldAndArgs CmdZayif(
		TEXT("a9.Zayif"),
		TEXT("Aracın zayıf parçaları (deneme): radar | itki | arayuz | pompa | yok; birden çok yazılabilir"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			ASpacecraftActor* Craft = FindCraft(World);
			if (!Craft) { return; }
			uint8 Bits = 0;
			for (const FString& A : Args) { Bits |= A == TEXT("radar") ? A9Wear::RadarSet : (A == TEXT("itki") ? A9Wear::Injector : (A == TEXT("arayuz") ? A9Wear::RadarLink : (A == TEXT("pompa") ? A9Wear::Pump : 0))); }
			Craft->GetFailureDirector()->SetWeakParts(Bits);
			Say(Craft->GetFailureDirector()->DescribePlan());
		}));

	FAutoConsoleCommandWithWorld CmdTemizle(
		TEXT("a9.ArizaTemizle"),
		TEXT("Radar ve itki arızalarını temizler"),
		FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
		{
			if (ASpacecraftActor* Craft = FindCraft(World))
			{
				Craft->GetFailureDirector()->ClearAllFailures();
				Say(TEXT("Arızalar temizlendi (bara sigortası: şalteri kapat/aç)."));
			}
		}));

	FAutoConsoleCommandWithWorld CmdDurum(
		TEXT("a9.Durum"),
		TEXT("Program, irtifalar, uyarılar ve arıza günlüğü"),
		FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
		{
			ASpacecraftActor* Craft = FindCraft(World);
			if (!Craft)
			{
				return;
			}
			const UGuidanceComputerComponent* GC = Craft->GetGuidanceComputer();
			const FSpacecraftTelemetry& T = Craft->GetTelemetryComponent()->GetTelemetry();
			FString Warnings;
			for (const FName& W : Craft->GetCautionWarningComponent()->GetActiveWarnings())
			{
				Warnings += W.ToString() + TEXT(" ");
			}
			FString Events;
			for (const FA9FailureEvent& E : Craft->GetFailureDirector()->GetEventLog())
			{
				Events += FString::Printf(TEXT("%s(%s, P%d, %.0fm) "),
					*StaticEnum<EA9Failure>()->GetNameStringByValue(static_cast<int64>(E.Type)), *E.Cause, E.Program, E.Altitude);
			}
			Say(FString::Printf(TEXT("P%02d | AGC %.0f m | radar %.0f m%s | VS %.1f m/s | uyarılar: %s"),
				GC->GetProgram(), GC->GetAgcAltitude(), T.RadarAltitude, T.bRadarLock ? TEXT("") : TEXT(" (kilit yok)"),
				T.VerticalSpeed, Warnings.IsEmpty() ? TEXT("-") : *Warnings));
			Say(FString::Printf(TEXT("Plan: %s | Olan: %s"), *Craft->GetFailureDirector()->DescribePlan(), Events.IsEmpty() ? TEXT("-") : *Events));
		}));

	struct FA9Bench
	{
		float Warmup = 6.f, Duration = 25.f, T = 0.f;
		bool bQuit = false;
		TArray<float> FrameMs, GpuMs;
		double GameMs = 0.0, DrawMs = 0.0, RhiMs = 0.0;
		int32 Unfocused = 0;
		FIntPoint Size = FIntPoint::ZeroValue;
		int32 Resized = 0;
		/** Uzun kareler: ne zaman, kimin yüzünden. */
		struct FLong { float At, Ms, Game, Draw, Gpu; bool bGc; };
		TArray<FLong> Longs;
		int32 GcSeen = 0;
		FTSTicker::FDelegateHandle Handle;
	};
	TSharedPtr<FA9Bench> GBench;

	/** Çöp toplama sayacı: takılmanın bilinen bir nedeni. */
	int32 GcCount()
	{
		static int32 N = 0;
		static bool bOn = false;
		if (!bOn) { bOn = true; FCoreUObjectDelegates::GetPostGarbageCollect().AddLambda([]() { ++N; }); }
		return N;
	}

	bool BenchTick(float Dt)
	{
		FA9Bench& B = *GBench;
		const int32 Gc = GcCount();
		B.T += Dt;
		if (B.T < B.Warmup)
		{
			return true;
		}
		if (B.T < B.Warmup + B.Duration)
		{
			B.FrameMs.Add(FApp::GetDeltaTime() * 1000.f);
			if (!FApp::HasFocus()) { ++B.Unfocused; }
			const FIntPoint Now(GSystemResolution.ResX, GSystemResolution.ResY);
			if (B.Size != FIntPoint::ZeroValue && B.Size != Now) { ++B.Resized; }
			B.Size = Now;
			B.GpuMs.Add(FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles(0)));
			B.GameMs += FPlatformTime::ToMilliseconds(GGameThreadTime);
			B.DrawMs += FPlatformTime::ToMilliseconds(GRenderThreadTime);
			B.RhiMs += FPlatformTime::ToMilliseconds(GRHIThreadTime);
			if (B.FrameMs.Last() > 28.f) { B.Longs.Add({ B.T - B.Warmup, B.FrameMs.Last(), static_cast<float>(FPlatformTime::ToMilliseconds(GGameThreadTime)), static_cast<float>(FPlatformTime::ToMilliseconds(GRenderThreadTime)), B.GpuMs.Last(), Gc != B.GcSeen }); }
			B.GcSeen = Gc;
			return true;
		}
		TArray<float> S = B.FrameMs; S.Sort();
		if (S.Num() == 0)
		{
			GBench.Reset();
			return false;
		}
		double Sum = 0; for (float M : S) { Sum += M; }
		const int32 N = FMath::Max(S.Num(), 1);
		const double AvgMs = Sum / N;
		const int32 P99 = FMath::Clamp(FMath::FloorToInt(N * 0.99f), 0, N - 1);
		double GSum = 0; for (float M : B.GpuMs) { GSum += M; }
		FTextureMemoryStats TM; RHIGetTextureMemoryStats(TM);
		const FPlatformMemoryStats PM = FPlatformMemory::GetStats();
		const double MB = 1024.0 * 1024.0;
		FString Out;
		Out += FString::Printf(TEXT("A9 BENCH | GPU: %s | RHI: %s | çözünürlük %dx%d\n"), *GRHIAdapterName, GDynamicRHI ? GDynamicRHI->GetName() : TEXT("?"),
			GSystemResolution.ResX, GSystemResolution.ResY);
		{
			IConsoleVariable* SPct = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"));
			Out += FString::Printf(TEXT("iç çözünürlük yüzdesi (r.ScreenPercentage): %.0f\n"), SPct ? SPct->GetFloat() : -1.f);
		}
		Out += A9Upscale::Describe() + TEXT("\n");
		Out += FString::Printf(TEXT("kare: %d | ölçüm %.0f sn\n"), S.Num(), B.Duration);
		Out += FString::Printf(TEXT("FPS ortalama %.1f | %%1 düşük %.1f | en düşük %.1f | en yüksek %.1f\n"),
			1000.0 / AvgMs, 1000.0 / S[P99], 1000.0 / S.Last(), 1000.0 / S[0]);
		Out += FString::Printf(TEXT("kare süresi ort %.2f ms | GPU ort %.2f ms\n"), AvgMs, GSum / FMath::Max(B.GpuMs.Num(), 1));
		{
			// Kare düzeni: komşu iki karenin süre farkı ve uzun kareler
			double Jitter = 0.0; int32 Long = 0;
			for (int32 i = 0; i < B.FrameMs.Num(); ++i)
			{
				if (i > 0) { Jitter += FMath::Abs(B.FrameMs[i] - B.FrameMs[i - 1]); }
				if (B.FrameMs[i] > 50.f) { ++Long; }
			}
			Out += FString::Printf(TEXT("kare düzeni: %%95 %.1f ms | %%99 %.1f ms | en uzun %.1f ms | 50 ms üstü %d kare | komşu fark %.2f ms\n"),
				S[FMath::Clamp(FMath::FloorToInt(N * 0.95f), 0, N - 1)], S[P99], S.Last(), Long, Jitter / FMath::Max(N - 1, 1));
		}
		if (B.Longs.Num())
		{
			B.Longs.Sort([](const FA9Bench::FLong& X, const FA9Bench::FLong& Y) { return X.Ms > Y.Ms; });
			Out += FString::Printf(TEXT("28 ms üstü %d kare; en uzunlar (sn: ms = oyun/çizim/GPU):"), B.Longs.Num());
			for (int32 i = 0; i < FMath::Min(6, B.Longs.Num()); ++i) { const FA9Bench::FLong& L = B.Longs[i]; Out += FString::Printf(TEXT("  %.1f: %.0f = %.0f/%.0f/%.0f%s"), L.At, L.Ms, L.Game, L.Draw, L.Gpu, L.bGc ? TEXT(" çöp") : TEXT("")); }
			Out += TEXT("\n");
		}
		if (B.Unfocused > 0 || B.Resized > 0) { Out += FString::Printf(TEXT("GEÇERSİZ OLABİLİR: %d kare odaksız, %d kez pencere boyutu değişti\n"), B.Unfocused, B.Resized); }
		Out += FString::Printf(TEXT("oyun iş parçacığı %.2f ms | çizim iş parçacığı %.2f ms | RHI %.2f ms\n"), B.GameMs / N, B.DrawMs / N, B.RhiMs / N);
		Out += FString::Printf(TEXT("VRAM (adanmış) %.0f MB | doku+RT akışsız %.0f MB | akış havuzu %.0f MB | toplam grafik %.0f MB\n"),
			TM.DedicatedVideoMemory / MB, TM.NonStreamingMemorySize / MB, TM.StreamingMemorySize / MB, TM.TotalGraphicsMemory / MB);
		Out += FString::Printf(TEXT("RAM işlem %.0f MB (tepe %.0f MB)\n"), PM.UsedPhysical / MB, PM.PeakUsedPhysical / MB);
		FFileHelper::SaveStringToFile(Out, *FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("A9Bench.txt")), FFileHelper::EEncodingOptions::ForceUTF8);
		UE_LOG(LogTemp, Display, TEXT("[A9] %s"), *Out);
		if (GEngine)
		{
			GEngine->Exec(nullptr, TEXT("rhi.DumpMemory"));
		}
		const bool bQuit = B.bQuit;
		GBench.Reset();
		if (bQuit)
		{
			FPlatformMisc::RequestExit(false);
		}
		return false;
	}

	FAutoConsoleCommandWithWorldAndArgs CmdBench(
		TEXT("a9.Bench"),
		TEXT("FPS/VRAM ölçümü: a9.Bench [sure_sn] [quit] -> Saved/A9Bench.txt"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld*)
		{
			if (GBench.IsValid())
			{
				return;
			}
			GBench = MakeShared<FA9Bench>();
			for (const FString& A : Args)
			{
				if (A.Equals(TEXT("quit"), ESearchCase::IgnoreCase)) { GBench->bQuit = true; }
				else if (A.IsNumeric()) { GBench->Duration = FMath::Max(5.f, FCString::Atof(*A)); }
			}
			GBench->Handle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&BenchTick));
			Say(FString::Printf(TEXT("a9.Bench: 6 sn ısınma + %.0f sn ölçüm"), GBench->Duration));
		}));

	// ---- a9.Lumen: yalnız deneme. Oyunun ayarlarını değiştirmez; açık dünyaya öncelikli bir hacim koyar ve desteği rapor eder ----
	FAutoConsoleCommandWithWorldAndArgs CmdLumen(
		TEXT("a9.Lumen"), TEXT("Deneme: a9.Lumen 0|1  (kart ve motor desteğini de günlüğe yazar)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const bool bOn = Args.Num() > 0 && FCString::Atoi(*Args[0]) > 0;
			UE_LOG(LogTemp, Display, TEXT("[A9] Lumen: platform %s, GI desteği %d, proje denetimsiz %d, mesafe alanı %d, SM6 %d"), *LegacyShaderPlatformToShaderFormat(GMaxRHIShaderPlatform).ToString(), DoesPlatformSupportLumenGI(GMaxRHIShaderPlatform) ? 1 : 0,
				DoesPlatformSupportLumenGI(GMaxRHIShaderPlatform, true) ? 1 : 0, DoesProjectSupportDistanceFields() ? 1 : 0, GMaxRHIFeatureLevel >= ERHIFeatureLevel::SM6 ? 1 : 0);
			static TWeakObjectPtr<APostProcessVolume> Trial;
			if (!Trial.IsValid() && World) { Trial = World->SpawnActor<APostProcessVolume>(); }
			if (!Trial.IsValid()) { return; }
			Trial->bUnbound = true;
			Trial->Priority = 1000.f;
			Trial->bEnabled = bOn;
			Trial->Settings.bOverride_DynamicGlobalIlluminationMethod = Trial->Settings.bOverride_ReflectionMethod = true;
			Trial->Settings.DynamicGlobalIlluminationMethod = EDynamicGlobalIlluminationMethod::Lumen;
			Trial->Settings.ReflectionMethod = EReflectionMethod::Lumen;
		}));

	// ---- a9.Sira: zamanlı komut listesi (paketli EXE'nin elle dokunmadan denenmesi için) ----
	// Dosya satırı: "<saniye> <konsol komutu>"  (saniye komutun verildiği andan sayılır; # yorum)
	struct FA9Script
	{
		TArray<TPair<float, FString>> Steps;
		float T = 0.f;
		float Held = 0.f;
		int32 Next = 0;
	};
	TSharedPtr<FA9Script> GScript;

	bool ScriptTick(float)
	{
		if (!GScript.IsValid()) { return false; }
		FA9Script& S = *GScript;
#if WITH_EDITOR
		// Editör çalıştırıcısı gölgelendiricileri ilk görüldüğünde derler; o sırada yüzey düz beyaz-gri çizilir. Resim, derleme bitince çekilir.
		if (S.Next < S.Steps.Num() && S.T + FApp::GetDeltaTime() >= S.Steps[S.Next].Key && (S.Steps[S.Next].Value.StartsWith(TEXT("HighResShot")) || S.Steps[S.Next].Value.StartsWith(TEXT("Shot")))
			&& GShaderCompilingManager && GShaderCompilingManager->GetNumRemainingJobs() > 0 && S.Held < 1200.f)
		{
			S.Held += FApp::GetDeltaTime();
			return true;
		}
#endif
		S.T += FApp::GetDeltaTime();
		while (S.Next < S.Steps.Num() && S.T >= S.Steps[S.Next].Key)
		{
			const FString Command = S.Steps[S.Next++].Value;
			UE_LOG(LogTemp, Display, TEXT("[A9] Sira %.1f sn: %s"), S.T, *Command);
			UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
			// HighResShot gibi görüntü komutları oyuncu denetleyicisi üzerinden gider.
			APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
			if (PC) { PC->ConsoleCommand(Command); }
			else if (GEngine) { GEngine->Exec(World, *Command); }
		}
		if (S.Next >= S.Steps.Num())
		{
			GScript.Reset();
			return false;
		}
		return true;
	}

	FAutoConsoleCommandWithWorldAndArgs CmdSira(
		TEXT("a9.Sira"),
		TEXT("Zamanlı komut listesi: a9.Sira <Saved altındaki dosya>  (satır: saniye komut)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld*)
		{
			TArray<FString> FileLines;
			const FString Path = FPaths::Combine(FPaths::ProjectSavedDir(), FPaths::GetCleanFilename(Args.Num() ? Args[0] : FString(TEXT("a9_sira.txt"))));
			if (!FFileHelper::LoadFileToStringArray(FileLines, *Path))
			{
				UE_LOG(LogTemp, Warning, TEXT("[A9] Sira dosyası yok: %s"), *Path);
				return;
			}
			GScript = MakeShared<FA9Script>();
			for (const FString& L : FileLines)
			{
				FString When, What;
				const FString Clean = L.TrimStartAndEnd();
				if (Clean.IsEmpty() || Clean.StartsWith(TEXT("#")) || !Clean.Split(TEXT(" "), &When, &What)) { continue; }
				GScript->Steps.Emplace(FCString::Atof(*When), What);
			}
			UE_LOG(LogTemp, Display, TEXT("[A9] Sira başladı: %d adım"), GScript->Steps.Num());
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&ScriptTick));
		}));

	// a9.Bakis <yaw> <pitch>: pilotun başını sabit bir açıya çevirir (tekrarlanabilir ekran görüntüsü pozları).
	FAutoConsoleCommandWithWorldAndArgs CmdBakis(
		TEXT("a9.Bakis"),
		TEXT("Pilotun başını çevirir: a9.Bakis <yaw> <pitch>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
			if (AAstronautPawn* Pilot = PC ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr; Pilot && Args.Num() >= 2)
			{
				Pilot->SnapHeadTo(FCString::Atof(*Args[0]), FCString::Atof(*Args[1]));
			}
		}));

	// Paketli oyun bazen başka bir pencerenin arkasında açılıyor (kısayoldan başlatınca görünmüyor).
	// Motor açıldıktan sonra ilk saniyelerde oyun penceresini bir kez öne getirip odağı oyuna verir.
	struct FA9ForegroundOnStart
	{
		FA9ForegroundOnStart()
		{
			FCoreDelegates::OnFEngineLoopInitComplete.AddLambda([]()
			{
				if (GIsEditor)
				{
					return;
				}
				TSharedRef<float> Elapsed = MakeShared<float>(0.f);
				FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Elapsed](float Dt)
				{
					*Elapsed += Dt;
					if (*Elapsed < 0.75f)
					{
						return true;
					}
					if (GEngine && GEngine->GameViewport && FSlateApplication::IsInitialized())
					{
						if (TSharedPtr<SWindow> W = GEngine->GameViewport->GetWindow())
						{
							W->HACK_ForceToFront();
							W->BringToFront(true);
							FSlateApplication::Get().SetAllUserFocusToGameViewport();
						}
					}
					return *Elapsed < 2.0f;   // ~1.25 sn boyunca tekrarla, sonra bırak
				}));
			});
		}
	};
	FA9ForegroundOnStart GA9ForegroundOnStart;
}
