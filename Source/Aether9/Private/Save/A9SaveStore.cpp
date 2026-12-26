// A9SaveStore.cpp

#include "Save/A9SaveStore.h"

#include "Containers/Ticker.h"
#include "Expedition/A9ExpeditionSave.h"
#include "GameFramework/SaveGame.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CoreDelegates.h"
#include "Misc/Crc.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Mission/A9FlightLog.h"
#include "Mission/LegacySaveGame.h"
#include "Save/A9CampaignMeta.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"
#include "Tasks/Pipe.h"
#include "UObject/StrongObjectPtr.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Save, Log, All);

// Unity derlemede başka dosyalarla ad çakışmasın diye adsız alan yerine A9Save içinde.
namespace A9Save { namespace Impl {
	constexpr uint32 SaveMagic = 0x56533941;   // "A9SV"
	constexpr int32 SaveLayout = 1;
	constexpr int32 CatN = static_cast<int32>(EA9SaveCat::Count);
	const TCHAR* CatName[CatN] = { TEXT("Career"), TEXT("Moon"), TEXT("Expedition"), TEXT("History"), TEXT("Campaign") };

	/** Sınama: 1 = sıradaki yazma yarıda kesilir, 2 = sıradaki yazma hiç yapılamaz. */
	TAutoConsoleVariable<int32> CVarBreak(TEXT("a9.KayitBoz"), 0, TEXT("Test: 1 siradaki kaydi yarida keser, 2 yazmayi basarisiz kilar"));

	UClass* CatClass(EA9SaveCat C)
	{
		switch (C)
		{
		case EA9SaveCat::Career: return UA9FlightLogSave::StaticClass();
		case EA9SaveCat::Moon: return UA9LunarMemorySave::StaticClass();
		case EA9SaveCat::Expedition: return UA9ExpeditionSave::StaticClass();
		case EA9SaveCat::History: return ULegacySaveGame::StaticClass();
		default: return UA9CampaignMeta::StaticClass();
		}
	}

	struct FHead
	{
		int32 Layout = SaveLayout, Schema = A9Save::Schema, Seq = 0;
		int64 Ticks = 0;
		uint8 Cleared = 0;
		FString Game;
	};

	enum class ECopy : uint8 { Missing, Good, Bad, Newer };

	void Pack(FHead H, const TArray<uint8>& Body, TArray<uint8>& Out)
	{
		TArray<uint8> Block;
		FMemoryWriter W(Block, true);
		TArray<uint8> B = Body;
		W << H.Layout << H.Schema << H.Seq << H.Ticks << H.Cleared << H.Game << B;
		uint32 Magic = SaveMagic, Crc = FCrc::MemCrc32(Block.GetData(), Block.Num());
		Out.Reset();
		FMemoryWriter F(Out, true);
		F << Magic << Crc;
		F.Serialize(Block.GetData(), Block.Num());
	}

	ECopy Unpack(const TArray<uint8>& File, FHead& H, TArray<uint8>& Body)
	{
		if (File.Num() < 32) { return ECopy::Bad; }
		FMemoryReader R(File, true);
		uint32 Magic = 0, Crc = 0;
		R << Magic << Crc;
		if (Magic != SaveMagic || Crc != FCrc::MemCrc32(File.GetData() + 8, File.Num() - 8)) { return ECopy::Bad; }
		R << H.Layout;
		if (H.Layout > SaveLayout) { return ECopy::Newer; }
		R << H.Schema << H.Seq << H.Ticks << H.Cleared << H.Game;
		if (H.Schema > A9Save::Schema) { return ECopy::Newer; }
		R << Body;
		return R.IsError() ? ECopy::Bad : ECopy::Good;
	}

	FString CopyName(const FString& Key, int32 I) { return Key + TEXT("_") + FString::Chr(TEXT('A') + I); }

	ECopy ReadCopy(const FString& Name, FHead& H, TArray<uint8>& Body)
	{
		if (!UGameplayStatics::DoesSaveGameExist(Name, 0)) { return ECopy::Missing; }
		TArray<uint8> File;
		if (!UGameplayStatics::LoadDataFromSlot(File, Name, 0)) { return ECopy::Bad; }
		return Unpack(File, H, Body);
	}

	/** Bir bölümün üç kopyasının özeti. Yazma sırası (Pipe) içinde de kullanılır. */
	struct FScan
	{
		ECopy Copy[A9Save::Copies];
		int32 Seq[A9Save::Copies] = {};
		int32 Best = INDEX_NONE;
		FHead Head;
		TArray<uint8> Body;
		EA9SaveState State = EA9SaveState::Empty;
	};

	FScan Scan(const FString& Key, bool bPrevious = false)
	{
		FScan S;
		bool bBad = false, bNewer = false;
		for (int32 i = 0; i < A9Save::Copies; ++i)
		{
			FHead H; TArray<uint8> B;
			S.Copy[i] = ReadCopy(CopyName(Key, i), H, B);
			bBad |= S.Copy[i] == ECopy::Bad;
			bNewer |= S.Copy[i] == ECopy::Newer;
			if (S.Copy[i] != ECopy::Good) { continue; }
			S.Seq[i] = H.Seq;
			if (bPrevious && H.Cleared) { continue; }
			if (S.Best == INDEX_NONE || H.Seq > S.Head.Seq) { S.Best = i; S.Head = H; S.Body = MoveTemp(B); }
		}
		if (bNewer) { S.State = EA9SaveState::Newer; }
		else if (S.Best == INDEX_NONE) { S.State = bBad ? EA9SaveState::Damaged : EA9SaveState::Empty; }
		else if (S.Head.Cleared) { S.State = EA9SaveState::Empty; }
		else { S.State = bBad ? EA9SaveState::Recovered : EA9SaveState::Ok; }
		return S;
	}

	/** En eski ya da bozuk kopyanın üstüne yazar, geri okur. Arka planda, sırayla çalışır. */
	bool Store(const FString& Key, const TArray<uint8>& Body, bool bCleared, const FString& Game, int32 Break)
	{
		const FScan S = Scan(Key);
		if (S.State == EA9SaveState::Newer || S.State == EA9SaveState::Damaged) { return false; }
		int32 Target = INDEX_NONE, Top = 0;
		for (int32 i = 0; i < A9Save::Copies; ++i)
		{
			Top = FMath::Max(Top, S.Seq[i]);
			const int32 Rank = S.Copy[i] == ECopy::Good ? S.Seq[i] : -1;
			const int32 Now = Target == INDEX_NONE ? MAX_int32 : (S.Copy[Target] == ECopy::Good ? S.Seq[Target] : -1);
			if (Rank < Now) { Target = i; }
		}
		FHead H;
		H.Seq = Top + 1;
		H.Ticks = FDateTime::Now().GetTicks();
		H.Cleared = bCleared ? 1 : 0;
		H.Game = Game;
		TArray<uint8> File;
		Pack(H, Body, File);
		TArray<uint8> Out = File;
		if (Break == 1) { Out.SetNum(Out.Num() / 2); }
		if (Break == 2 || !UGameplayStatics::SaveDataToSlot(Out, CopyName(Key, Target), 0)) { return false; }
		TArray<uint8> Back;
		return UGameplayStatics::LoadDataFromSlot(Back, CopyName(Key, Target), 0) && Back == File;
	}

	// ---- Şema geçişleri ----

	bool Finite(double V) { return FMath::IsFinite(V); }
	bool Finite(const FVector& V) { return !V.ContainsNaN() && V.GetAbsMax() < 1.0e9; }

	/** Eksik alanlar varsayılan değeriyle gelir (etiketli özellikler). Burada yalnız anlamı değişenler düzeltilir. */
	void Migrate(EA9SaveCat Cat, int32 From, USaveGame* Obj)
	{
		if (From < 2)
		{
			// 1 -> 2: komuta gemisinin deposu ve uzak yüz alanları yeni; ikisinin de varsayılanı doğru. Eski sağlama toplamı kullanılmıyor.
			if (UA9LunarMemorySave* M = Cast<UA9LunarMemorySave>(Obj)) { M->Version = 2; M->Check = 0; }
			if (UA9ExpeditionSave* E = Cast<UA9ExpeditionSave>(Obj)) { E->Version = 2; E->Check = 0; }
			if (UA9FlightLogSave* L = Cast<UA9FlightLogSave>(Obj)) { L->Version = 2; }
		}
	}

	/** Okunan içeriği güvenli sınırlara çeker; düzeltilen alan sayısı döner. İlerleme silinmez. */
	int32 Repair(USaveGame* Obj)
	{
		int32 Fixed = 0;
		auto Fix = [&Fixed](float& V, float Lo, float Hi, float Def) { const float N = Finite(V) ? FMath::Clamp(V, Lo, Hi) : Def; if (N != V) { V = N; ++Fixed; } };
		if (UA9LunarMemorySave* M = Cast<UA9LunarMemorySave>(Obj))
		{
			FA9LunarMemoryRecord& R = M->Record;
			TSet<int32> Ids;
			for (int32 i = R.Sites.Num() - 1; i >= 0; --i)
			{
				FA9MoonSite& S = R.Sites[i];
				if (Ids.Contains(S.Id) || !Finite(S.Location) || S.Rotation.ContainsNaN()) { R.Sites.RemoveAt(i); ++Fixed; continue; }
				Ids.Add(S.Id);
				if (S.StepYaw.Num() != S.Steps.Num()) { S.StepYaw.SetNumZeroed(S.Steps.Num()); ++Fixed; }
				if (R.NextId <= S.Id) { R.NextId = S.Id + 1; ++Fixed; }
			}
			FA9BaseRecord& B = R.Base;
			if (B.Buildings.Num() > A9Base::N) { B.Buildings.SetNum(A9Base::N); ++Fixed; }
			for (FA9BaseBuilding& P : B.Buildings)
			{
				Fix(P.Printed, 0.f, 1.f, 0.f); Fix(P.Unpacked, 0.f, 1.f, 0.f); Fix(P.Integrity, 0.f, 1.f, 1.f); Fix(P.Condition, 0.f, 1.f, 1.f);
				if (!Finite(P.At)) { P.At = B.Lander; ++Fixed; }
			}
			TSet<int32> Crates;
			for (int32 i = B.Crates.Num() - 1; i >= 0; --i)
			{
				if (Crates.Contains(B.Crates[i].Id) || !Finite(B.Crates[i].At)) { B.Crates.RemoveAt(i); ++Fixed; continue; }
				Crates.Add(B.Crates[i].Id);
				if (B.NextCrate <= B.Crates[i].Id) { B.NextCrate = B.Crates[i].Id + 1; ++Fixed; }
			}
			if (!FMath::IsFinite(B.Hours) || B.Hours < 0.0) { B.Hours = 0.0; }
			for (float* V : { &B.Budget, &B.FeedT, &B.DugT, &B.ImportedKg, &B.Water, &B.Oxygen, &B.Food, &B.Parts, &B.BatteryKwh, &B.Science, &B.LoxKg }) { Fix(*V, 0.f, 1.0e7f, 0.f); }
			FA9ItvRecord& Ship = B.Itv;
			if (Ship.Joined < 0 || Ship.Joined > 8 || Ship.Loads < 0 || Ship.Loads > 3 || Ship.Step > 3 || Ship.Test < -1 || Ship.Test > 5) { Ship.Joined = FMath::Clamp(Ship.Joined, 0, 8); Ship.Loads = FMath::Clamp(Ship.Loads, 0, 3); Ship.Step = 0; Ship.Test = -1; ++Fixed; }
			for (float* V : { &Ship.Hours, &Ship.TestHours, &Ship.MoonMetalKg, &Ship.MoonLoxKg, &Ship.BestMs }) { Fix(*V, 0.f, 1.0e7f, 0.f); }
			FA9WorksRecord& W = B.Industry.Works;
			for (float* V : { &W.FeedKg, &W.SlagKg, &W.OxygenKg, &W.Kwh, &W.Iron, &W.Alloy, &W.Nickel, &W.Blocks, &W.Used }) { Fix(*V, 0.f, 1.0e7f, 0.f); }
			Fix(W.Wear, 0.f, 1.f, 0.f);
			if (W.Dig < -1 || W.Dig >= B.Industry.Sites.Num()) { W.Dig = -1; ++Fixed; }
			if (W.Process > 3) { W.Process = 0; ++Fixed; }
		}
		else if (UA9ExpeditionSave* E = Cast<UA9ExpeditionSave>(Obj))
		{
			FA9ExpeditionRecord& R = E->Record;
			Fix(R.Battery, 0.05f, 1.f, 1.f); Fix(R.Oxygen, 0.05f, 1.f, 1.f);
			if (!Finite(R.MissionTime)) { R.MissionTime = 0.0; ++Fixed; }
			const bool bAfterLanding = R.Phase == EA9ExPhase::Surface || R.Phase == EA9ExPhase::LunarAscent;
			if (bAfterLanding && R.bLanded && (!Finite(R.LandingLocation) || R.LandingRotation.ContainsNaN())) { R.bLanded = false; ++Fixed; }
			if (bAfterLanding && !R.bLanded) { R.Phase = EA9ExPhase::Landing; ++Fixed; }   // iniş yeri güvenilmez: bir önceki güvenli nokta
			if (static_cast<uint8>(R.Phase) > static_cast<uint8>(EA9ExPhase::Station)) { R.Phase = EA9ExPhase::Preflight; ++Fixed; }
		}
		else if (UA9FlightLogSave* L = Cast<UA9FlightLogSave>(Obj))
		{
			for (auto It = L->Stats.CreateIterator(); It; ++It) { if (!Finite(It.Value())) { It.RemoveCurrent(); ++Fixed; } }
			for (auto& P : L->Best) { if (P.Value > 3) { P.Value = 3; ++Fixed; } }
		}
		return Fixed;
	}

	USaveGame* Decode(EA9SaveCat Cat, const FScan& S)
	{
		USaveGame* Obj = S.Body.Num() ? UGameplayStatics::LoadGameFromMemory(S.Body) : nullptr;
		if (!Obj || !Obj->IsA(CatClass(Cat))) { return nullptr; }
		if (S.Head.Schema < A9Save::Schema)
		{
			Migrate(Cat, S.Head.Schema, Obj);
			UE_LOG(LogA9Save, Display, TEXT("[A9] Kayıt geçişi: %s şema %d -> %d"), CatName[static_cast<int32>(Cat)], S.Head.Schema, A9Save::Schema);
		}
		if (const int32 N = Repair(Obj)) { UE_LOG(LogA9Save, Warning, TEXT("[A9] Kayıt onarıldı: %s, %d alan"), CatName[static_cast<int32>(Cat)], N); }
		return Obj;
	}

	/** v18 ve öncesi: başlıksız dosyalar. Asılları yerinde kalır. */
	USaveGame* ImportOld(EA9SaveCat Cat, bool bTest)
	{
		TArray<FString> Names;
		switch (Cat)
		{
		case EA9SaveCat::Career: Names = { bTest ? TEXT("Aether9_FlightLog_Test") : TEXT("Aether9_FlightLog") }; break;
		case EA9SaveCat::Moon: Names = bTest ? TArray<FString>{ TEXT("Aether9_Moon_Test_A"), TEXT("Aether9_Moon_Test_B") } : TArray<FString>{ TEXT("Aether9_Moon_A"), TEXT("Aether9_Moon_B") }; break;
		case EA9SaveCat::Expedition: Names = bTest ? TArray<FString>{ TEXT("Aether9_Expedition_Test_A"), TEXT("Aether9_Expedition_Test_B") } : TArray<FString>{ TEXT("Aether9_Expedition_A"), TEXT("Aether9_Expedition_B") }; break;
		case EA9SaveCat::History: Names = { TEXT("Aether9_Legacy") }; break;
		default: return nullptr;
		}
		USaveGame* Best = nullptr;
		int32 Seq = -1;
		for (const FString& N : Names)
		{
			USaveGame* S = UGameplayStatics::DoesSaveGameExist(N, 0) ? UGameplayStatics::LoadGameFromSlot(N, 0) : nullptr;
			if (!S || !S->IsA(CatClass(Cat))) { continue; }
			const UA9LunarMemorySave* M = Cast<UA9LunarMemorySave>(S);
			const UA9ExpeditionSave* E = Cast<UA9ExpeditionSave>(S);
			const int32 Q = M ? M->Sequence : (E ? E->Sequence : 0);
			if (Q > Seq) { Seq = Q; Best = S; }
		}
		if (Best)
		{
			Migrate(Cat, 1, Best);
			Repair(Best);
			UE_LOG(LogA9Save, Display, TEXT("[A9] Eski kayıt içeri alındı: %s (asıl dosya yerinde)"), CatName[static_cast<int32>(Cat)]);
		}
		return Best;
	}

	// ---- Bellek ----

	struct FLive
	{
		TStrongObjectPtr<USaveGame> Obj;
		EA9SaveState State = EA9SaveState::Empty;
		bool bDirty = false;
		bool bHas = false;
		uint32 Written = 0;      // son yazılan içeriğin CRC'si
	};

	struct FStoreState
	{
		FString Prefix;          // bellektekilerin öneki; değişirse yeniden okunur
		int32 Campaign = 0;
		bool bTest = false;
		FLive Live[CatN];
		UE::Tasks::FPipe Pipe{ TEXT("A9Kayit") };
		TQueue<FA9SaveResult, EQueueMode::Mpsc> Done;
		FTSTicker::FDelegateHandle Tick;
		FDelegateHandle Exit, Back;
		double DueAt = 0.0;
		int32 Retries = 0;       // yazılamayan kayıt kendiliğinden yeniden denenir
		bool bLastOk = true;
		A9Save::FOnWritten Written;
	};
	FStoreState& G() { static FStoreState S; return S; }

	FString PrefixFor(int32 Campaign) { return FString::Printf(TEXT("Aether9_%s%d_"), A9Save::IsTest() ? TEXT("T") : TEXT("C"), Campaign); }
	FString KeyFor(int32 Campaign, int32 Cat) { return PrefixFor(Campaign) + CatName[Cat]; }

	void Queue(const FString& Key, int32 Campaign, int32 Cat, TArray<uint8>&& Body, bool bCleared)
	{
		const int32 Break = CVarBreak.GetValueOnAnyThread();
		if (Break) { CVarBreak->Set(0, ECVF_SetByConsole); }
		G().Pipe.Launch(TEXT("A9KayitYaz"), [Key, Body = MoveTemp(Body), bCleared, Campaign, Cat, Break, Game = UA9CampaignMeta::GameVersion()]()
		{
			const double T0 = FPlatformTime::Seconds();
			FA9SaveResult R;
			R.Cat = static_cast<EA9SaveCat>(Cat);
			R.Campaign = Campaign;
			R.Bytes = Body.Num();
			R.bOk = Store(Key, Body, bCleared, Game, Break);
			R.Ms = (FPlatformTime::Seconds() - T0) * 1000.0;
			G().Done.Enqueue(R);
		}, UE::Tasks::ETaskPriority::BackgroundNormal);
	}

	void Report()
	{
		FA9SaveResult R;
		while (G().Done.Dequeue(R))
		{
			const int32 C = static_cast<int32>(R.Cat);
			if (R.bOk) { G().Retries = 0; UE_LOG(LogA9Save, Display, TEXT("[A9] Kayıt: kariyer %d %s, %d bayt, %.1f ms (arka plan), geri okundu"), R.Campaign, CatName[C], R.Bytes, R.Ms); }
			else
			{
				UE_LOG(LogA9Save, Error, TEXT("[A9] KAYIT YAZILAMADI: kariyer %d %s. Önceki sağlam kopya duruyor."), R.Campaign, CatName[C]);
				if (R.Campaign == G().Campaign)
				{
					G().Live[C].Written = 0;
					if (G().Live[C].Obj && G().Retries < 5)
					{
						++G().Retries;
						G().Live[C].bDirty = true;
						G().DueAt = FPlatformTime::Seconds() + 2.0 * G().Retries;                    // 2, 4, 6, 8, 10 sn sonra
						UE_LOG(LogA9Save, Display, TEXT("[A9] Kayıt yeniden denenecek (%d/5)"), G().Retries);
					}
				}
			}
			G().bLastOk &= R.bOk;
			G().Written.Broadcast(R);
		}
	}

	void WriteDirty()
	{
		for (int32 c = 0; c < CatN; ++c)
		{
			FLive& L = G().Live[c];
			if (!L.bDirty) { continue; }
			L.bDirty = false;
			if (!L.Obj || L.State == EA9SaveState::Damaged || L.State == EA9SaveState::Newer) { continue; }
			TArray<uint8> Body;
			const double T0 = FPlatformTime::Seconds();
			if (!UGameplayStatics::SaveGameToMemory(L.Obj.Get(), Body)) { UE_LOG(LogA9Save, Error, TEXT("[A9] Kayıt belleğe alınamadı: %s"), CatName[c]); continue; }
			const uint32 Crc = FCrc::MemCrc32(Body.GetData(), Body.Num());
			const double Ms = (FPlatformTime::Seconds() - T0) * 1000.0;
			if (Ms > 2.0) { UE_LOG(LogA9Save, Display, TEXT("[A9] Kayıt hazırlığı %s: %.2f ms (oyun iş parçacığı)"), CatName[c], Ms); }
			if (Crc == L.Written) { continue; }
			L.Written = Crc;
			Queue(G().Prefix + CatName[c], G().Campaign, c, MoveTemp(Body), false);
		}
	}

	void DropLive()
	{
		for (FLive& L : G().Live) { L = FLive(); }
	}

	void EnsureTicker()
	{
		if (G().Tick.IsValid()) { return; }
		G().Tick = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float)
		{
			if (G().DueAt > 0.0 && FPlatformTime::Seconds() >= G().DueAt) { G().DueAt = 0.0; WriteDirty(); }
			Report();
			return true;
		}), 0.1f);
		G().Exit = FCoreDelegates::OnEnginePreExit.AddLambda([]() { A9Save::Shutdown(); });
		G().Back = FCoreDelegates::ApplicationWillEnterBackgroundDelegate.AddLambda([]() { A9Save::Flush(); });   // konsol askıya alma
	}

	/** Yeni demo klasörü boşsa, yandaki önceki demonun kayıtlarını kopyalar (asılları kalır). Sürüm değişince ilerleme kaybolmaz. */
	void AdoptPrevious()
	{
#if PLATFORM_WINDOWS && !WITH_EDITOR
		IFileManager& F = IFileManager::Get();
		const FString Mine = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("SaveGames"));
		TArray<FString> Have;
		F.FindFiles(Have, *(Mine / TEXT("Aether9_*.sav")), true, false);
		Have.RemoveAll([](const FString& N) { return N.Contains(TEXT("Test")) || N.StartsWith(TEXT("Aether9_T")); });
		const int32 At = Mine.Find(TEXT("Aether9_Windows_Demo_v"));
		if (Have.Num() || At == INDEX_NONE || A9Save::IsTest()) { return; }
		const FString Root = Mine.Left(At);
		TArray<FString> Demos;
		F.FindFiles(Demos, *(Root / TEXT("Aether9_Windows_Demo_v*")), false, true);
		FString From;
		FDateTime Newest(0);
		TArray<FString> Files;
		for (const FString& D : Demos)
		{
			const FString Dir = Root / D / TEXT("Windows/Aether9/Saved/SaveGames");
			TArray<FString> L;
			F.FindFiles(L, *(Dir / TEXT("Aether9_*.sav")), true, false);
			L.RemoveAll([](const FString& N) { return N.Contains(TEXT("Test")) || N.StartsWith(TEXT("Aether9_T")) || N.StartsWith(TEXT("Aether9_Damaged")); });
			FDateTime T(0);
			for (const FString& N : L) { T = FMath::Max(T, F.GetTimeStamp(*(Dir / N))); }
			if (L.Num() && T > Newest) { Newest = T; From = Dir; Files = L; }
		}
		int32 N = 0;
		for (const FString& X : Files) { N += F.Copy(*(Mine / X), *(From / X), false) == COPY_OK ? 1 : 0; }
		if (Files.Num()) { UE_LOG(LogA9Save, Display, TEXT("[A9] Önceki sürümün kayıtları alındı: %d / %d dosya, %s"), N, Files.Num(), *From); }
#endif
	}

	int32& ActiveNo()
	{
		static int32 N = 0;
		if (N == 0)
		{
			N = 1;
			static bool bAdopted = false;
			if (!bAdopted) { bAdopted = true; AdoptPrevious(); }
			if (GConfig && !A9Save::IsTest()) { GConfig->GetInt(TEXT("Aether9.Save"), TEXT("Campaign"), N, GGameUserSettingsIni); }
			FParse::Value(FCommandLine::Get(), TEXT("A9Kariyer="), N);
			N = FMath::Clamp(N, 1, A9Save::Campaigns);
		}
		return N;
	}

	/** Bellektekiler etkin önekle aynı mı; değilse yazıp bırakır. */
	void Sync()
	{
		const int32 N = ActiveNo();
		const bool bTest = A9Save::IsTest();
		if (!G().Prefix.IsEmpty() && G().Campaign == N && G().bTest == bTest) { return; }   // her karede çağrılabilir: dize kurulmaz
		EnsureTicker();
		const FString P = PrefixFor(N);
		if (!G().Prefix.IsEmpty()) { WriteDirty(); G().Pipe.WaitUntilEmpty(); Report(); }
		DropLive();
		G().Prefix = P;
		G().Campaign = N;
		G().bTest = bTest;
	}

	FLive& LiveOf(EA9SaveCat Cat)
	{
		Sync();
		const int32 C = static_cast<int32>(Cat);
		FLive& L = G().Live[C];
		if (L.Obj) { return L; }
		G().Pipe.WaitUntilEmpty();
		const double T0 = FPlatformTime::Seconds();
		const FScan S = Scan(KeyFor(G().Campaign, C));
		L.State = S.State;
		USaveGame* Obj = S.State == EA9SaveState::Ok || S.State == EA9SaveState::Recovered ? Decode(Cat, S) : nullptr;
		if (!Obj && (S.State == EA9SaveState::Ok || S.State == EA9SaveState::Recovered)) { L.State = EA9SaveState::Damaged; }
		bool bImport = false;
		if (S.State == EA9SaveState::Empty && S.Best == INDEX_NONE && G().Campaign == 1) { Obj = ImportOld(Cat, A9Save::IsTest()); bImport = Obj != nullptr; if (bImport) { L.State = EA9SaveState::Ok; } }
		L.bHas = Obj != nullptr;
		if (!Obj) { Obj = UGameplayStatics::CreateSaveGameObject(CatClass(Cat)); }
		L.Obj.Reset(Obj);
		if (bImport) { A9Save::Touch(Cat); }
		static const TCHAR* StateName[] = { TEXT("boş"), TEXT("sağlam"), TEXT("ÖNCEKİ KOPYADAN KURTARILDI"), TEXT("OKUNAMIYOR, üstüne yazılmayacak"), TEXT("DAHA YENİ SÜRÜM, üstüne yazılmayacak") };
		UE_LOG(LogA9Save, Display, TEXT("[A9] Kayıt okundu: %s %s, %.1f ms"), *KeyFor(G().Campaign, C), StateName[static_cast<int32>(L.State)], (FPlatformTime::Seconds() - T0) * 1000.0);
		return L;
	}
} using namespace Impl; }

bool A9Save::IsTest()
{
	static const bool bParam = FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"));
	static IConsoleVariable* Pilot = nullptr;
	if (!Pilot) { Pilot = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.TestPilot")); }
	return bParam || (Pilot && Pilot->GetInt() != 0);
}

int32 A9Save::Active() { return ActiveNo(); }
A9Save::FOnWritten& A9Save::OnWritten() { return G().Written; }

void A9Save::SetActive(int32 Campaign)
{
	Campaign = FMath::Clamp(Campaign, 1, Campaigns);
	Flush();
	DropLive();
	G().Prefix.Reset();
	ActiveNo() = Campaign;
	if (GConfig && !IsTest()) { GConfig->SetInt(TEXT("Aether9.Save"), TEXT("Campaign"), Campaign, GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni); }
	UE_LOG(LogA9Save, Display, TEXT("[A9] Etkin kariyer: %d"), Campaign);
}

USaveGame* A9Save::Get(EA9SaveCat Cat) { return LiveOf(Cat).Obj.Get(); }
bool A9Save::Has(EA9SaveCat Cat) { return LiveOf(Cat).bHas; }

void A9Save::Touch(EA9SaveCat Cat)
{
	FLive& L = LiveOf(Cat);
	L.bDirty = true;
	L.bHas = true;
	if (G().DueAt <= 0.0) { G().DueAt = FPlatformTime::Seconds() + 0.25; }
}

void A9Save::Clear(EA9SaveCat Cat)
{
	FLive& L = LiveOf(Cat);
	if (!L.bHas) { return; }
	const int32 C = static_cast<int32>(Cat);
	L.Obj.Reset(UGameplayStatics::CreateSaveGameObject(CatClass(Cat)));
	L.bDirty = false;
	L.bHas = false;
	L.Written = 0;
	Queue(G().Prefix + CatName[C], G().Campaign, C, TArray<uint8>(), true);
}

bool A9Save::Flush()
{
	G().bLastOk = true;
	G().DueAt = 0.0;
	WriteDirty();
	G().Pipe.WaitUntilEmpty();
	Report();
	return G().bLastOk;
}

void A9Save::Reread() { Flush(); DropLive(); G().Prefix.Reset(); }

void A9Save::Shutdown()
{
	if (G().Prefix.IsEmpty() && !G().Tick.IsValid()) { return; }
	Flush();
	DropLive();
	G().Prefix.Reset();
	if (G().Tick.IsValid()) { FTSTicker::GetCoreTicker().RemoveTicker(G().Tick); G().Tick.Reset(); }
	FCoreDelegates::OnEnginePreExit.Remove(G().Exit);
	FCoreDelegates::ApplicationWillEnterBackgroundDelegate.Remove(G().Back);
	if (!IsTest()) { ActiveNo() = 0; } // sonraki oyun örneği ayardan okur
}

USaveGame* A9Save::Peek(int32 Campaign, EA9SaveCat Cat, EA9SaveState& OutState)
{
	if (Campaign == Active()) { FLive& L = LiveOf(Cat); OutState = L.bHas || L.State == EA9SaveState::Damaged || L.State == EA9SaveState::Newer ? L.State : EA9SaveState::Empty; if (L.bHas && OutState == EA9SaveState::Empty) { OutState = EA9SaveState::Ok; } return L.bHas ? L.Obj.Get() : nullptr; }
	G().Pipe.WaitUntilEmpty();
	const FScan S = Scan(KeyFor(Campaign, static_cast<int32>(Cat)));
	OutState = S.State;
	USaveGame* Obj = S.State == EA9SaveState::Ok || S.State == EA9SaveState::Recovered ? Decode(Cat, S) : nullptr;
	if (!Obj && S.State != EA9SaveState::Empty && S.State != EA9SaveState::Newer) { OutState = EA9SaveState::Damaged; }
	if (!Obj && S.State == EA9SaveState::Empty && S.Best == INDEX_NONE && Campaign == 1) { Obj = ImportOld(Cat, IsTest()); if (Obj) { OutState = EA9SaveState::Ok; } }
	return Obj;
}

EA9SaveState A9Save::StateOf(int32 Campaign)
{
	EA9SaveState Worst = EA9SaveState::Empty;
	for (int32 c = 0; c < CatN; ++c)
	{
		EA9SaveState S = EA9SaveState::Empty;
		Peek(Campaign, static_cast<EA9SaveCat>(c), S);
		if (static_cast<uint8>(S) > static_cast<uint8>(Worst)) { Worst = S; }
	}
	return Worst;
}

bool A9Save::Delete(int32 Campaign)
{
	if (Campaign == Active()) { Flush(); DropLive(); G().Prefix.Reset(); }
	G().bLastOk = true;
	const int32 Was = G().Campaign;
	for (int32 c = 0; c < CatN; ++c) { Queue(KeyFor(Campaign, c), Campaign, c, TArray<uint8>(), true); }
	G().Pipe.WaitUntilEmpty();
	Report();
	G().Campaign = Was;
	UE_LOG(LogA9Save, Display, TEXT("[A9] Kariyer %d silindi (%s)"), Campaign, G().bLastOk ? TEXT("tamam") : TEXT("HATA"));
	return G().bLastOk;
}

bool A9Save::Copy(int32 From, int32 To)
{
	if (From == To || StateOf(To) != EA9SaveState::Empty) { return false; }
	Flush();
	G().bLastOk = true;
	for (int32 c = 0; c < CatN; ++c)
	{
		EA9SaveState S = EA9SaveState::Empty;
		USaveGame* Obj = Peek(From, static_cast<EA9SaveCat>(c), S);
		TArray<uint8> Body;
		if (!Obj || !UGameplayStatics::SaveGameToMemory(Obj, Body)) { continue; }
		Queue(KeyFor(To, c), To, c, MoveTemp(Body), false);
	}
	G().Pipe.WaitUntilEmpty();
	Report();
	return G().bLastOk;
}

bool A9Save::HasPrevious(int32 Campaign)
{
	for (int32 c = 0; c < CatN; ++c) { const FScan S = Scan(KeyFor(Campaign, c), true); if (S.Best != INDEX_NONE) { return true; } }
	return false;
}

bool A9Save::RestorePrevious(int32 Campaign)
{
	if (Campaign == Active()) { Flush(); DropLive(); G().Prefix.Reset(); }
	G().bLastOk = true;
	int32 N = 0;
	for (int32 c = 0; c < CatN; ++c)
	{
		if (Scan(KeyFor(Campaign, c)).State != EA9SaveState::Empty) { continue; }   // sağlam bölümü geri sarma: kalıcı ilerleme eskiyle ezilmez
		FScan S = Scan(KeyFor(Campaign, c), true);
		if (S.Best == INDEX_NONE) { continue; }
		Queue(KeyFor(Campaign, c), Campaign, c, MoveTemp(S.Body), false);
		++N;
	}
	G().Pipe.WaitUntilEmpty();
	Report();
	return N > 0 && G().bLastOk;
}

int32 A9Save::SetAside(int32 Campaign)
{
	if (Campaign == Active()) { Flush(); DropLive(); G().Prefix.Reset(); }
	int32 N = 0;
	for (int32 c = 0; c < CatN; ++c)
	{
		const FString Key = KeyFor(Campaign, c);
		const FScan S = Scan(Key);
		if (S.State != EA9SaveState::Damaged && !(S.Best != INDEX_NONE && S.Body.Num() && !Decode(static_cast<EA9SaveCat>(c), S))) { continue; }
		bool bKept = true;
		for (int32 i = 0; i < Copies; ++i)
		{
			TArray<uint8> File;
			const FString Name = CopyName(Key, i);
			if (!UGameplayStatics::DoesSaveGameExist(Name, 0)) { continue; }
			UGameplayStatics::LoadDataFromSlot(File, Name, 0);
			const bool bCopied = File.Num() == 0 || UGameplayStatics::SaveDataToSlot(File, FString::Printf(TEXT("Aether9_Damaged_%s_%s"), *FDateTime::Now().ToString(TEXT("%m%d%H%M%S")), *Name), 0);
			bKept &= bCopied;
			if (bCopied) { UGameplayStatics::DeleteGameInSlot(Name, 0); }
		}
		if (bKept) { Queue(KeyFor(Campaign, c), Campaign, c, TArray<uint8>(), true); ++N; }   // boş işareti: eski sürüm dosyası yeniden içeri alınmasın
	}
	G().Pipe.WaitUntilEmpty();
	Report();
	UE_LOG(LogA9Save, Display, TEXT("[A9] Kariyer %d: %d bozuk bölüm kenara alındı"), Campaign, N);
	return N;
}

bool A9Save::SelfTest(FString& Out)
{
	const FString Key(TEXT("Aether9_SelfTest"));
	auto Wipe = [&Key]() { for (int32 i = 0; i < Copies; ++i) { UGameplayStatics::DeleteGameInSlot(CopyName(Key, i), 0); } };
	auto Body = [](uint8 V) { TArray<uint8> B; B.Init(V, 5000); return B; };
	Wipe();
	bool bRotate = true;
	for (uint8 i = 1; i <= 5; ++i) { bRotate &= Store(Key, Body(i), false, TEXT("test"), 0); }
	FScan S = Scan(Key);
	bRotate &= S.State == EA9SaveState::Ok && S.Head.Seq == 5 && S.Body == Body(5);
	// Yarım kalan yazma: hata bildirilmeli, önceki kayıt okunmalı.
	const bool bTold = !Store(Key, Body(6), false, TEXT("test"), 1);
	S = Scan(Key);
	const bool bCut = bTold && S.State == EA9SaveState::Recovered && S.Body == Body(5);
	const bool bAgain = Store(Key, Body(7), false, TEXT("test"), 0) && Scan(Key).State == EA9SaveState::Ok && Scan(Key).Body == Body(7);
	// Tek bit bozulması.
	TArray<uint8> File;
	const FString Newest = CopyName(Key, Scan(Key).Best);
	UGameplayStatics::LoadDataFromSlot(File, Newest, 0);
	File[File.Num() / 2] ^= 1;
	UGameplayStatics::SaveDataToSlot(File, Newest, 0);
	S = Scan(Key);
	const bool bBit = S.State == EA9SaveState::Recovered && S.Body == Body(5);
	// Silme ve geri getirme.
	const bool bClear = Store(Key, TArray<uint8>(), true, TEXT("test"), 0) && Scan(Key).State == EA9SaveState::Empty && Scan(Key, true).Body == Body(5);
	// Hepsi bozuk: yazma reddedilmeli.
	for (int32 i = 0; i < Copies; ++i) { UGameplayStatics::SaveDataToSlot(TArray<uint8>{ 1, 2, 3 }, CopyName(Key, i), 0); }
	const bool bRefuse = Scan(Key).State == EA9SaveState::Damaged && !Store(Key, Body(8), false, TEXT("test"), 0);
	// Daha yeni sürüm: okunmaz, ezilmez.
	Wipe();
	FHead H; H.Schema = Schema + 1; H.Seq = 1;
	Pack(H, Body(9), File);
	UGameplayStatics::SaveDataToSlot(File, CopyName(Key, 0), 0);
	const bool bNewer = Scan(Key).State == EA9SaveState::Newer && !Store(Key, Body(10), false, TEXT("test"), 0);
	Wipe();
	Out = FString::Printf(TEXT("dönen kopya %d, yarım yazma %d, sonraki yazma %d, tek bit %d, silme/geri alma %d, bozukta ret %d, yeni sürümde ret %d"), bRotate, bCut, bAgain, bBit, bClear, bRefuse, bNewer);
	return bRotate && bCut && bAgain && bBit && bClear && bRefuse && bNewer;
}
