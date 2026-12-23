// A9SaveSubsystem.cpp

#include "Save/A9SaveSubsystem.h"

#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Expedition/A9ExpeditionSave.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMemory.h"
#include "ImageUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9MissionProgram.h"
#include "Save/A9CampaignMeta.h"
#include "Styling/CoreStyle.h"
#include "UI/A9MenuSubsystem.h"
#include "UnrealClient.h"
#include "UObject/UObjectArray.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Text/STextBlock.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Campaign, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarMark(TEXT("a9.KayitIsareti"), 1, TEXT("Otomatik kayit isareti: 0 kapali, 1 acik (hata her zaman gosterilir)"));

	FAutoConsoleCommandWithWorldAndArgs CmdSave(TEXT("a9.Kayit"), TEXT("durum | kaydet | yukle <n> | yeni <n> | kopya <a> <b> | sil <n> | geri <n> | ayir <n> | ad <metin> | doldur | imza"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9SaveSubsystem* S = UA9SaveSubsystem::Get(World);
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			const int32 N = Args.Num() > 1 ? FCString::Atoi(*Args[1]) : A9Save::Active();
			if (!S) { return; }
			bool bOk = true;
			if (A == TEXT("kaydet")) { bOk = S->SaveNow(); }
			else if (A == TEXT("yukle")) { bOk = S->Load(N); }
			else if (A == TEXT("yeni")) { bOk = S->NewCampaign(N); }
			else if (A == TEXT("kopya") && Args.Num() > 2) { bOk = A9Save::Copy(N, FCString::Atoi(*Args[2])); }
			else if (A == TEXT("sil")) { bOk = A9Save::Delete(N); }
			else if (A == TEXT("geri")) { bOk = A9Save::RestorePrevious(N); }
			else if (A == TEXT("ayir")) { bOk = A9Save::SetAside(N) > 0; }
			else if (A == TEXT("ad") && Args.Num() > 1) { S->Rename(Args[1]); }
			else if (A == TEXT("doldur") && A9Save::IsTest())
			{
				// Büyük kayıt: 12 iniş yeri, dolu izler, tam üs. Yalnız test yuvasında.
				FA9LunarMemoryRecord& M = A9LunarMemory::Get();
				A9Horizon::FillForTest(M);
				while (M.Sites.Num() < A9LunarMemory::MaxSites)
				{
					FA9MoonSite& Q = A9LunarMemory::AddSite(TEXT("Test"), FVector(M.Sites.Num() * 9000.0, 40000.0, 0.0), FRotator::ZeroRotator);
					for (int32 i = 0; i < A9LunarMemory::MaxSteps; ++i) { Q.Steps.Add(Q.Pack(Q.Location + FVector(i * 40.0, i * 7.0, 0.0))); Q.StepYaw.Add(static_cast<uint8>(i)); }
					for (int32 i = 0; i < A9LunarMemory::MaxTrack; ++i) { Q.Tracks.Add(Q.Pack(Q.Location + FVector(i * 20.0, -i * 9.0, 0.0))); }
				}
				A9LunarMemory::Save();
				bOk = A9Save::Flush();
			}
			else if (A == TEXT("bozdosya") && A9Save::IsTest())
			{
				// Diskteki bölümün kopyalarını gerçekten bozar: 1 = en yeni kopya, 3 = hepsi.
				const int32 HowMany = Args.Num() > 2 ? FCString::Atoi(*Args[2]) : 1;
				A9Save::Flush();
				TArray<TPair<int32, FString>> Order;
				for (int32 i = 0; i < A9Save::Copies; ++i)
				{
					const FString Name = FString::Printf(TEXT("Aether9_T%d_Moon_%c"), N, TEXT('A') + i);
					TArray<uint8> File;
					if (UGameplayStatics::DoesSaveGameExist(Name, 0) && UGameplayStatics::LoadDataFromSlot(File, Name, 0) && File.Num() > 20) { Order.Emplace(*reinterpret_cast<const int32*>(File.GetData() + 16), Name); }
				}
				Order.Sort([](const TPair<int32, FString>& X, const TPair<int32, FString>& Y) { return X.Key > Y.Key; });
				for (int32 i = 0; i < HowMany && i < Order.Num(); ++i)
				{
					TArray<uint8> File;
					UGameplayStatics::LoadDataFromSlot(File, Order[i].Value, 0);
					for (int32 k = File.Num() / 3; k < File.Num() / 3 + 64 && k < File.Num(); ++k) { File[k] ^= 0x5A; }
					UGameplayStatics::SaveDataToSlot(File, Order[i].Value, 0);
				}
				bOk = Order.Num() > 0;
				if (N == A9Save::Active()) { A9Save::Reread(); }
			}
			else if (A == TEXT("say"))
			{
				int32 Actors = 0, Base = 0, Comps = 0;
				for (TActorIterator<AActor> It(World); It; ++It) { ++Actors; Base += It->GetClass()->GetName().Contains(TEXT("A9BaseSite")) ? 1 : 0; Comps += It->GetComponents().Num(); }
				const FPlatformMemoryStats Mem = FPlatformMemory::GetStats();
				UE_LOG(LogA9Campaign, Display, TEXT("[A9] SAYIM: aktör %d, bileşen %d, üs aktörü %d, UObject %d, bellek %.0f MB"), Actors, Comps, Base, GUObjectArray.GetObjectArrayNumMinusAvailable(), Mem.UsedPhysical / 1048576.0);
				return;
			}
			static const TCHAR* StateName[] = { TEXT("bos"), TEXT("saglam"), TEXT("kurtarildi"), TEXT("bozuk"), TEXT("yeni surum") };
			UE_LOG(LogA9Campaign, Display, TEXT("[A9] KAYIT %s %d: %s, etkin %d"), *A, N, bOk ? TEXT("tamam") : TEXT("OLMADI"), A9Save::Active());
			for (int32 c = 1; c <= A9Save::Campaigns; ++c)
			{
				EA9SaveState St = EA9SaveState::Empty;
				const UA9CampaignMeta* M = Cast<UA9CampaignMeta>(A9Save::Peek(c, EA9SaveCat::Meta, St));
				const UA9LunarMemorySave* L = Cast<UA9LunarMemorySave>(A9Save::Peek(c, EA9SaveCat::Moon, St));
				const UA9FlightLogSave* F = Cast<UA9FlightLogSave>(A9Save::Peek(c, EA9SaveCat::Career, St));
				const EA9SaveState All = A9Save::StateOf(c);
				if (All == EA9SaveState::Empty) { UE_LOG(LogA9Campaign, Display, TEXT("[A9] YUVA %d: bos, geri_alinabilir %d"), c, A9Save::HasPrevious(c) ? 1 : 0); continue; }
				float Printed = 0.f; if (L) { for (const FA9BaseBuilding& B : L->Record.Base.Buildings) { Printed += B.Printed + B.Unpacked; } }
				UE_LOG(LogA9Campaign, Display, TEXT("[A9] YUVA %d: %s | %s | %s | sure %.0f sn | yer %d | buluntu %d | bina %d (%.3f) | kasa %d | butce %.1f | su %.1f | lox %.1f | ucus %d | derece %d | resim %d"), c, StateName[static_cast<int32>(All)],
					M ? *M->Name : TEXT("-"), M ? *M->Chapter : TEXT("-"), M ? M->PlaySeconds : 0.0, L ? L->Record.Sites.Num() : 0, L ? L->Record.Found : 0, L ? L->Record.Base.Buildings.Num() : 0, Printed,
					L ? L->Record.Base.Crates.Num() : 0, L ? L->Record.Base.Budget : 0.f, L ? L->Record.Base.Water : 0.f, L ? L->Record.Base.LoxKg : 0.f, F ? F->Entries.Num() : 0, F ? F->Best.Num() : 0, M ? M->Picture.Num() : 0);
			}
		}));
}

FString UA9CampaignMeta::GameVersion()
{
	FString V;
	if (GConfig) { GConfig->GetString(TEXT("/Script/EngineSettings.GeneralProjectSettings"), TEXT("ProjectVersion"), V, GGameIni); }
	return V.IsEmpty() ? FString(TEXT("0.19")) : V;
}

FString UA9CampaignMeta::PlayText() const
{
	const int32 M = FMath::FloorToInt32(PlaySeconds / 60.0);
	return FString::Printf(TEXT("%dh %02dm"), M / 60, M % 60);
}

UA9SaveSubsystem* UA9SaveSubsystem::Get(const UObject* Context)
{
	const UWorld* W = GEngine && Context ? GEngine->GetWorldFromContextObject(Context, EGetWorldErrorMode::ReturnNull) : nullptr;
	return W && W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UA9SaveSubsystem>() : nullptr;
}

const TArray<FString>& UA9SaveSubsystem::Names()
{
	static const TArray<FString> N = { TEXT("Pathfinder"), TEXT("Mare Imbrium"), TEXT("First Light"), TEXT("Long Shadow"), TEXT("Quiet Harbor"), TEXT("Far Side"), TEXT("Home Is Waiting"), TEXT("Regolith"), TEXT("Second Dawn"), TEXT("Meridian") };
	return N;
}

UA9CampaignMeta* UA9SaveSubsystem::Meta() const { return Cast<UA9CampaignMeta>(A9Save::Get(EA9SaveCat::Meta)); }

bool UA9SaveSubsystem::InFlight() const
{
	const UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	const UA9MenuSubsystem* M = W ? W->GetSubsystem<UA9MenuSubsystem>() : nullptr;
	return M && M->IsSessionActive();
}

void UA9SaveSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Written = A9Save::OnWritten().AddUObject(this, &UA9SaveSubsystem::OnWritten);
	Cleanup = FWorldDelegates::OnPostWorldCleanup.AddWeakLambda(this, [this](UWorld* W, bool, bool)
	{
		if (Pending <= 0 || !W || !W->IsGameWorld()) { return; }
		const double T0 = FPlatformTime::Seconds();
		A9Save::SetActive(Pending);
		Pending = 0;
		Clock = 0.f;
		for (int32 c = 0; c < static_cast<int32>(EA9SaveCat::Count); ++c) { A9Save::Get(static_cast<EA9SaveCat>(c)); }
		if (UA9CampaignMeta* M = Meta(); M && M->Created.GetTicks() == 0)
		{
			if (!A9Save::Has(EA9SaveCat::Career) && !A9Save::Has(EA9SaveCat::Moon)) { M->Chapter = TEXT("New campaign"); M->Place = TEXT("Mission control"); M->Craft = TEXT("Aether-9"); }
			Describe();
			A9Save::Touch(EA9SaveCat::Meta);
		}
		LastSignature = Signature();
		UE_LOG(LogA9Campaign, Display, TEXT("[A9] Kariyer %d yüklendi: %.1f ms"), A9Save::Active(), (FPlatformTime::Seconds() - T0) * 1000.0);
	});
	bReady = !IsTemplate();
}

void UA9SaveSubsystem::Deinitialize()
{
	bReady = false;
	if (InFlight()) { Describe(); }
	UGameViewportClient::OnScreenshotCaptured().Remove(Shot);
	FWorldDelegates::OnPostWorldCleanup.Remove(Cleanup);
	A9Save::Shutdown();
	A9Save::OnWritten().Remove(Written);
	Box.Reset();
	Line.Reset();
	Super::Deinitialize();
}

int32 UA9SaveSubsystem::Signature() const
{
	const FA9LunarMemoryRecord& M = A9LunarMemory::Get();
	uint32 H = GetTypeHash(M.Sites.Num()) + 31u * static_cast<uint32>(M.Found);
	H = HashCombine(H, GetTypeHash(M.Base.StagesDone * 100 + M.Base.Deliveries));
	H = HashCombine(H, GetTypeHash(A9Base::RunningCount(M.Base) * 2 + (M.Horizon.bAuthorized ? 1 : 0)));
	return static_cast<int32>(H);
}

void UA9SaveSubsystem::Describe()
{
	UA9CampaignMeta* M = Meta();
	if (!M) { return; }
	if (M->Name.IsEmpty()) { M->Name = Names()[(A9Save::Active() - 1) % Names().Num()]; }
	if (M->Created.GetTicks() == 0) { M->Created = FDateTime::Now(); }
	M->Saved = FDateTime::Now();
	M->Game = UA9CampaignMeta::GameVersion();
	M->Done = UA9MissionProgram::CareerProgress();
	M->Total = UA9MissionProgram::Career().Num();
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	M->Base = B.bFounded ? FString::Printf(TEXT("Day %d, %d of %d buildings work"), 1 + FMath::FloorToInt(B.Hours / 24.f), A9Base::RunningCount(B), A9Base::N) : FString(TEXT("Not founded"));
	const UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	const UA9MissionProgram* P = W ? W->GetSubsystem<UA9MissionProgram>() : nullptr;
	const FA9MissionSpec* S = P ? P->GetActive() : nullptr;
	if (InFlight() && S)
	{
		M->Chapter = S->Title;
		if (P->IsExpedition() || P->IsSegment()) { M->Place = FA9ExpeditionRecord::PhaseTitle(P->Expedition().Phase); }
		else { M->Place = S->Start == EA9MissionStart::EarthReturn ? TEXT("Earth Return") : TEXT("Lunar Descent"); }
		M->Craft = S->bBase ? TEXT("Moonbase, on foot") : (P->Expedition().bStation && P->Expedition().Phase == EA9ExPhase::Station ? TEXT("Meridian Station") : TEXT("Aether-9"));
	}
}

void UA9SaveSubsystem::OnWritten(const FA9SaveResult& R)
{
	if (R.Campaign != A9Save::Active()) { return; }
	if (!R.bOk) { Notice(TEXT("SAVE FAILED.  YOUR LAST GOOD SAVE IS SAFE"), true); return; }
	if (R.Cat == EA9SaveCat::Meta) { return; }
	// Üs her 45 saniyede bir yazılır: işaret yalnız anlamlı bir değişiklikte görünür.
	const int32 Sig = R.Cat == EA9SaveCat::Moon ? Signature() : LastSignature;
	const bool bMoment = R.Cat != EA9SaveCat::Moon || Sig != LastSignature;
	LastSignature = Sig;
	if (!bMoment) { return; }
	Describe();
	A9Save::Touch(EA9SaveCat::Meta);
	if (Quiet <= 0.f && CVarMark.GetValueOnGameThread() != 0 && InFlight()) { Notice(TEXT("LOG RECORDED"), false); Quiet = 20.f; }
}

void UA9SaveSubsystem::Notice(const FString& Text, bool bError)
{
	UGameViewportClient* V = GetGameInstance() ? GetGameInstance()->GetGameViewportClient() : nullptr;
	if (!V) { return; }
	if (!Box)
	{
		Box = SNew(SBox).HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(FMargin(0.f, 0.f, 46.f, 38.f)).Visibility(EVisibility::HitTestInvisible)
			[ SAssignNew(Line, STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Mono", 10)).ShadowOffset(FVector2D(1.f, 1.f)) ];
		V->AddViewportWidgetContent(Box.ToSharedRef(), 60);
	}
	Line->SetText(FText::FromString(FString::Printf(TEXT("\u25CF  %s"), *Text)));
	Line->SetColorAndOpacity(bError ? FLinearColor(0.85f, 0.16f, 0.06f) : FLinearColor(0.57f, 0.25f, 0.05f));
	NoticeLeft = bError ? 9.f : 2.8f;
	UE_LOG(LogA9Campaign, Display, TEXT("[A9] Kayıt işareti: %s"), *Text);
}

void UA9SaveSubsystem::Tick(float)
{
	const float Dt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.25f);
	Quiet = FMath::Max(Quiet - Dt, 0.f);
	if (Box && NoticeLeft > 0.f)
	{
		NoticeLeft -= Dt;
		Box->SetRenderOpacity(FMath::Clamp(NoticeLeft / 0.7f, 0.f, 0.85f));
		if (NoticeLeft <= 0.f)
		{
			if (UGameViewportClient* V = GetGameInstance()->GetGameViewportClient()) { V->RemoveViewportWidgetContent(Box.ToSharedRef()); }
			Box.Reset();
			Line.Reset();
		}
	}
	const UWorld* W = GetGameInstance()->GetWorld();
	if (!W || W->IsPaused() || !InFlight()) { return; }
	Clock += Dt;
	if (Clock >= 60.f)
	{
		// Süre dakikada bir belleğe işlenir; diske bir sonraki kayıtla birlikte gider.
		if (UA9CampaignMeta* M = Meta()) { M->PlaySeconds += Clock; }
		Clock = 0.f;
	}
}

bool UA9SaveSubsystem::SaveNow()
{
	if (UA9CampaignMeta* M = Meta()) { M->PlaySeconds += Clock; Clock = 0.f; }
	Describe();
	A9LunarMemory::Save();
	A9Save::Touch(EA9SaveCat::Career);
	A9Save::Touch(EA9SaveCat::Meta);
	return A9Save::Flush();
}

void UA9SaveSubsystem::Reopen(int32 Campaign)
{
	// Eski kariyerin aktörleri kapanırken son kayıtlarını kendi dosyalarına yazar; kariyer ancak ondan sonra değişir.
	UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!W) { return; }
	Pending = Campaign;
	bPicture = false;
	UGameplayStatics::OpenLevel(W, FName(*UGameplayStatics::GetCurrentLevelName(W, true)), true, TEXT("A9Yukle"));
}

bool UA9SaveSubsystem::Load(int32 Campaign)
{
	const EA9SaveState S = Campaign >= 1 && Campaign <= A9Save::Campaigns ? A9Save::StateOf(Campaign) : EA9SaveState::Empty;
	if (S != EA9SaveState::Ok && S != EA9SaveState::Recovered) { return false; }
	if (InFlight() && !SaveNow()) { return false; }
	Reopen(Campaign);
	return true;
}

bool UA9SaveSubsystem::NewCampaign(int32 Campaign)
{
	if (Campaign < 1 || Campaign > A9Save::Campaigns || A9Save::StateOf(Campaign) != EA9SaveState::Empty) { return false; }
	if (InFlight() && !SaveNow()) { return false; }
	Reopen(Campaign);
	return true;
}

void UA9SaveSubsystem::Rename(const FString& Name)
{
	UA9CampaignMeta* M = Meta();
	const FString N = Name.TrimStartAndEnd().Left(24);
	if (!M || N.IsEmpty()) { return; }
	M->Name = N;
	A9Save::Touch(EA9SaveCat::Meta);
}

void UA9SaveSubsystem::TakePicture()
{
	if (!InFlight() || FScreenshotRequest::IsScreenshotRequested() || bPicture) { return; }
	bPicture = true;
	Shot = UGameViewportClient::OnScreenshotCaptured().AddWeakLambda(this, [this](int32 W, int32 H, const TArray<FColor>& Pixels)
	{
		// Bağlı kaldığı sürece motor ekran görüntüsünü dosyaya yazmaz: hemen çözülür.
		const bool bMine = bPicture;
		bPicture = false;
		UGameViewportClient::OnScreenshotCaptured().Remove(FDelegateHandle(Shot));
		if (!bMine || W < 64 || H < 64 || Pixels.Num() < W * H) { return; }
		const int32 Tw = 320, Th = FMath::Clamp(H * Tw / W, 90, 240);
		TArray<FColor> Small;
		Small.SetNumUninitialized(Tw * Th);
		for (int32 y = 0; y < Th; ++y) { for (int32 x = 0; x < Tw; ++x) { FColor C = Pixels[(y * H / Th) * W + x * W / Tw]; C.A = 255; Small[y * Tw + x] = C; } }
		TArray64<uint8> Jpg;
		if (UA9CampaignMeta* M = Meta(); M && FImageUtils::CompressImage(Jpg, TEXT("jpg"), FImageView(Small.GetData(), Tw, Th), 78)) { M->Picture = TArray<uint8>(Jpg); A9Save::Touch(EA9SaveCat::Meta); }
	});
	FScreenshotRequest::RequestScreenshot(FString(), false, false);
}
