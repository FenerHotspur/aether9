// A9RadioSubsystem.cpp

#include "Radio/A9RadioSubsystem.h"

#include "Events/AetherEventDirector.h"
#include "Presentation/A9PresentationSubsystem.h"

#include "Operations/A9Operations.h"
#include "Components/AudioComponent.h"
#include "EarthReturn/A9EarthReturnController.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Expedition/A9ExpeditionController.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9MissionProgram.h"
#include "Radio/A9RadioWidget.h"
#include "Radio/A9WebStream.h"
#include "Sound/SoundWave.h"
#include "Sound/SoundWaveProcedural.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Radio, Log, All);

namespace
{
	const TCHAR* RadioSection = TEXT("Aether9.Radio");
	const TCHAR* RadioRoot = TEXT("/Game/Aether9/Radio/");
	constexpr float RadioFade = 1.4f;

	USoundBase* RadioSound(const TCHAR* Name) { return LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%s%s.%s"), RadioRoot, Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	float Curve(int32 L) { const float X = L / 10.f; return X * X; }   // kulağa düzgün gelen basamaklar

	FAutoConsoleCommandWithWorldAndArgs CmdRadio(TEXT("a9.Radyo"), TEXT("durum | ac | kapa | panel | sec <n ya da kimlik> | ileri | geri | parca | seviye <0-3> <0-10> | kip <0|1> | muzik <0|1> | favori | sakla <1-5> | cagir <1-5> | sina"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9RadioSubsystem* R = UA9RadioSubsystem::Get(World);
			if (!R) { return; }
			const FString A = Args.Num() ? Args[0] : TEXT("durum"), B = Args.Num() > 1 ? Args[1] : FString();
			if (A == TEXT("ac")) { R->SetOn(true); }
			else if (A == TEXT("kapa")) { R->SetOn(false); }
			else if (A == TEXT("panel")) { R->TogglePanel(); }
			else if (A == TEXT("sec")) { const int32 I = A9Radio::Find(B); R->SetStation(I >= 0 ? I : FCString::Atoi(*B)); }
			else if (A == TEXT("ileri")) { R->Tune(1); }
			else if (A == TEXT("geri")) { R->Tune(-1); }
			else if (A == TEXT("parca")) { R->NextTrack(); }
			else if (A == TEXT("seviye") && Args.Num() > 2) { const int32 W = FMath::Clamp(FCString::Atoi(*B), 0, 4); R->StepLevel(W, FCString::Atoi(*Args[2]) - R->GetLevel(W)); }
			else if (A == TEXT("kip")) { R->bHistorical = B == TEXT("1"); R->SaveSettings(); }
			else if (A == TEXT("muzik")) { R->bMissionMusic = B == TEXT("1"); R->SaveSettings(); }
			else if (A == TEXT("favori")) { R->ToggleFavorite(); }
			else if (A == TEXT("sakla")) { R->StorePreset(FCString::Atoi(*B) - 1); }
			else if (A == TEXT("cagir")) { R->RecallPreset(FCString::Atoi(*B) - 1); }
			else if (A == TEXT("liste")) { UE_LOG(LogA9Radio, Display, TEXT("[A9] RADYO klasör %s"), *A9Radio::Folder()); for (int32 I : R->Visible()) { UE_LOG(LogA9Radio, Display, TEXT("[A9] RADYO %d %s | %s"), I, A9Radio::Stations()[I].Name, *A9Radio::Stations()[I].Stream); } }
			if (R->Current().Kind == EA9RadioKind::Live) { UE_LOG(LogA9Radio, Display, TEXT("[A9] RADYO canlı: %s"), *R->StreamNote()); }
			const FA9RadioTrack* T = R->NowPlaying();
			UE_LOG(LogA9Radio, Display, TEXT("[A9] RADYO %s: %s | %s | %s | parça %s | yol %s %.0f%% | duyulan %.2f | seviye %d %d %d %d | kip %s | görünen %d"), *A, R->IsOn() ? TEXT("açık") : TEXT("kapalı"), R->Current().Name, *R->Status(), T ? T->Title : TEXT("-"),
				*R->Link().Route, R->Link().Quality * 100.f, R->GetHeard(), R->GetLevel(0), R->GetLevel(1), R->GetLevel(2), R->GetLevel(3), R->IsHistoricalNow() ? TEXT("1957-1969") : TEXT("modern"), R->Visible().Num());
		}));
}

UA9RadioSubsystem* UA9RadioSubsystem::Get(const UObject* Context)
{
	const UWorld* W = GEngine && Context ? GEngine->GetWorldFromContextObject(Context, EGetWorldErrorMode::ReturnNull) : nullptr;
	return W && W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UA9RadioSubsystem>() : nullptr;
}

float UA9RadioSubsystem::Ambient(const UObject* C) { const UA9RadioSubsystem* R = Get(C); return R ? R->Level[2] / 10.f : 1.f; }
float UA9RadioSubsystem::Breath(const UObject* C) { const UA9RadioSubsystem* R = Get(C); return R ? Curve(R->Level[4]) * 1.4f : 0.35f; }
float UA9RadioSubsystem::Comm(const UObject* C) { const UA9RadioSubsystem* R = Get(C); return R ? R->Level[3] / 10.f : 1.f; }

void UA9RadioSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Presets = { TEXT("Score"), TEXT("Concert"), TEXT("Earth69"), TEXT(""), TEXT("") };
	LoadSettings();
	bReady = !IsTemplate();
}

void UA9RadioSubsystem::Deinitialize()
{
	bReady = false;
	StopAll(0.f);
	Super::Deinitialize();
}

void UA9RadioSubsystem::LoadSettings()
{
	if (!GConfig || FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { return; }
	const FString& F = GGameUserSettingsIni;
	const TCHAR* Keys[5] = { TEXT("RadioLevel"), TEXT("MusicLevel"), TEXT("AmbientLevel"), TEXT("CommLevel"), TEXT("BreathLevel") };
	for (int32 i = 0; i < 5; ++i) { GConfig->GetInt(RadioSection, Keys[i], Level[i], F); Level[i] = FMath::Clamp(Level[i], 0, 10); }
	GConfig->GetBool(RadioSection, TEXT("Historical"), bHistorical, F);
	GConfig->GetBool(RadioSection, TEXT("LowerForMission"), bDuck, F);
	GConfig->GetBool(RadioSection, TEXT("MissionMusic"), bMissionMusic, F);
	FString S;
	if (GConfig->GetString(RadioSection, TEXT("Station"), S, F)) { Station = FMath::Max(A9Radio::Find(S), 0); }
	if (GConfig->GetString(RadioSection, TEXT("Favorites"), S, F)) { S.ParseIntoArray(Favorites, TEXT("|")); }
	if (GConfig->GetString(RadioSection, TEXT("Presets"), S, F)) { S.ParseIntoArray(Presets, TEXT("|"), false); Presets.SetNum(5); }
}

void UA9RadioSubsystem::SaveSettings() const
{
	if (!GConfig || FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { return; }
	const FString& F = GGameUserSettingsIni;
	const TCHAR* Keys[5] = { TEXT("RadioLevel"), TEXT("MusicLevel"), TEXT("AmbientLevel"), TEXT("CommLevel"), TEXT("BreathLevel") };
	for (int32 i = 0; i < 5; ++i) { GConfig->SetInt(RadioSection, Keys[i], Level[i], F); }
	GConfig->SetBool(RadioSection, TEXT("Historical"), bHistorical, F);
	GConfig->SetBool(RadioSection, TEXT("LowerForMission"), bDuck, F);
	GConfig->SetBool(RadioSection, TEXT("MissionMusic"), bMissionMusic, F);
	GConfig->SetString(RadioSection, TEXT("Station"), Current().Id, F);
	GConfig->SetString(RadioSection, TEXT("Favorites"), *FString::Join(Favorites, TEXT("|")), F);
	GConfig->SetString(RadioSection, TEXT("Presets"), *FString::Join(Presets, TEXT("|")), F);
	GConfig->Flush(false, F);
}

bool UA9RadioSubsystem::InFlight() const
{
	const UWorld* W = GetGameInstance()->GetWorld();
	const UA9MenuSubsystem* M = W ? W->GetSubsystem<UA9MenuSubsystem>() : nullptr;
	return M && M->IsSessionActive() && !M->IsMenuOpen();
}

bool UA9RadioSubsystem::IsHistoricalNow() const
{
	const UWorld* W = GetGameInstance()->GetWorld();
	const UA9MissionProgram* P = W ? W->GetSubsystem<UA9MissionProgram>() : nullptr;
	return bHistorical || (InFlight() && P && P->GetActive() && P->GetActive()->bCareer);
}

TArray<int32> UA9RadioSubsystem::Visible() const
{
	TArray<int32> V;
	const bool bOld = IsHistoricalNow();
	for (int32 i = 0; i < A9Radio::Stations().Num(); ++i) 
	{
		// Oyuncunun kendi yayınları varsa çalmayan kartlar kadranda yer tutmaz. Kendi listesi kariyer uçuşunda da çalar; yalnız 1957-1969 kipi kapatır.
		const EA9RadioKind Kd = A9Radio::Stations()[i].Kind;
		if (Kd == EA9RadioKind::World ? !bOld && !A9Radio::HasLive() : (Kd != EA9RadioKind::Live || !bHistorical)) { V.Add(i); }
	}
	return V;
}

const FA9RadioTrack* UA9RadioSubsystem::NowPlaying() const
{
	return bOn && Current().Tracks.IsValidIndex(Track) && (Current().Kind != EA9RadioKind::Period || Uplink.Quality > 0.02f) ? &Current().Tracks[Track] : nullptr;
}

bool UA9RadioSubsystem::CanPlay(int32 Index) const { return A9Radio::Stations()[Index].Kind != EA9RadioKind::World; }

FString UA9RadioSubsystem::Status() const
{
	if (Current().Kind == EA9RadioKind::World) { return TEXT("NOT LICENSED FOR THIS GAME"); }
	if (!bOn) { return TEXT("OFF"); }
	if (Current().Kind == EA9RadioKind::Live) { return StreamNote().ToUpper(); }
	if (Current().Kind != EA9RadioKind::Period) { return TEXT("PLAYING FROM TAPE"); }
	return Uplink.Quality <= 0.02f ? TEXT("NO SIGNAL FROM EARTH") : (Uplink.Quality < 0.5f ? TEXT("WEAK SIGNAL") : TEXT("RECEIVING"));
}

// ---------------------------------------------------------------------------
// Bağlantı
// ---------------------------------------------------------------------------

void UA9RadioSubsystem::TickLink()
{
	UWorld* W = GetGameInstance()->GetWorld();
	Uplink = FA9Uplink();
	Uplink.Route = TEXT("Direct Earth uplink");
	if (!W || !InFlight()) { return; }
	const UA9MissionProgram* P = W->GetSubsystem<UA9MissionProgram>();
	const FA9MissionSpec* S = P ? P->GetActive() : nullptr;
	if (const AA9ExpeditionController* X = AA9ExpeditionController::Find(W))
	{
		const EA9ExPhase Ph = X->GetPhase();
		const FA9FarSideRecord& Far = const_cast<UA9MissionProgram*>(P)->Expedition().FarSide;
		if (S && S->bHorizon && (Ph == EA9ExPhase::Surface || Ph == EA9ExPhase::LunarAscent))
		{
			// Uzak yüzde Dünya hiç görünmez: yalnız röle, o da yüzey anteni ona bakıyorsa.
			Uplink.Route = Far.bRelay ? (Far.bAntenna ? TEXT("Lunar relay, surface antenna") : TEXT("Lunar relay, suit antenna")) : TEXT("No path to Earth");
			Uplink.Quality = !Far.bRelay ? 0.f : (Far.bAntenna ? 0.9f : 0.35f);
			return;
		}
		if (S && S->bBase)
		{
			const bool bComms = A9Base::Running(A9LunarMemory::Get().Base, EA9Building::Comms);
			Uplink.Quality = bComms ? 1.f : 0.55f;
			Uplink.Route = bComms ? TEXT("COMMS-06 dish, deep space network") : TEXT("Direct Earth uplink, small antenna");
			return;
		}
		const float Q = static_cast<float>(X->GetEarthSignal());
		if (Q < 1.f)
		{
			const bool bRelay = Far.bRelay || A9LunarMemory::Get().Horizon.Flown > 0;
			Uplink.Quality = FMath::Max(Q, bRelay ? 0.7f : 0.f);
			Uplink.Route = Q > 0.f ? TEXT("Earth at the edge of the Moon") : (bRelay ? TEXT("Lunar relay") : TEXT("Behind the Moon"));
			return;
		}
		if (Ph == EA9ExPhase::Ascent) { Uplink.Quality = 0.8f; Uplink.Route = TEXT("Launch range"); }
	}
	else if (const AA9EarthReturnController* E = AA9EarthReturnController::Find(W); E && E->GetState() == EA9EarthReturnState::ReEntry_Plasma) { Uplink.Quality = 0.f; Uplink.Route = TEXT("Re-entry blackout"); }
}

// ---------------------------------------------------------------------------
// Çalma
// ---------------------------------------------------------------------------

void UA9RadioSubsystem::StopAll(float Fade)
{
	for (TObjectPtr<UAudioComponent>* C : { &Now, &Before, &Noise })
	{
		if (IsValid(*C)) { if (Fade > 0.f && (*C)->IsPlaying()) { (*C)->FadeOut(Fade, 0.f); } else { (*C)->Stop(); } }
		*C = nullptr;
	}
	Left = 0.f;
	bMomentPlaying = false;
	Web.Reset(); WebWave = nullptr; bStreaming = false;
}

FString UA9RadioSubsystem::StreamNote() const
{
	if (bStreaming) { return Current().About; }
	return WebTries > 3 ? TEXT("no connection") : TEXT("connecting");
}

void UA9RadioSubsystem::StartStream(const FString& Source)
{
	WebSource = Source;
	WebWave = nullptr;
	bStreaming = false;
	WebWait = 0.f;
	Web = MakeShared<FA9WebStream>(Source);
}

void UA9RadioSubsystem::TickStream(float Dt)
{
	using E = FA9WebStream::EState;
	if (!Web)
	{
		// Kopan yayına üç kez daha bağlanılır, aralar uzar.
		if (WebWait > 0.f) { WebWait -= Dt; if (WebWait <= 0.f) { StartStream(WebSource); } }
		return;
	}
	const E St = Web->State();
	const bool bFile = Current().Kind == EA9RadioKind::Files;
	if (St == E::Failed)
	{
		UE_LOG(LogA9Radio, Warning, TEXT("[A9] Radyo yayını: %s (%s)"), *Web->Problem(), Current().Name);
		if (IsValid(Now)) { Now->FadeOut(0.5f, 0.f); Now = nullptr; }
		Web.Reset(); WebWave = nullptr; bStreaming = false;
		++WebTries;
		if (bFile) { Left = 1.f; } else if (WebTries <= 3) { WebWait = 3.f * WebTries; }
		return;
	}
	if (!WebWave)
	{
		if (Web->Buffered() < (bFile ? 0.4f : 1.5f) && St != E::Ended) { return; }
		if (Web->Received() == 0) { return; }
		UWorld* W = GetGameInstance()->GetWorld();
		WebWave = NewObject<USoundWaveProcedural>(this);
		WebWave->SetSampleRate(Web->Rate());
		WebWave->NumChannels = Web->Channels();
		WebWave->Duration = INDEFINITELY_LOOPING_DURATION;
		WebWave->SoundGroup = SOUNDGROUP_Music;
		WebWave->bLooping = false;
		Now = UGameplayStatics::CreateSound2D(W, WebWave, 1.f, 1.f, 0.f, nullptr, false, false);
		if (!Now) { WebWave = nullptr; return; }
		TArray<uint8> First;
		if (Web->Take(First)) { WebWave->QueueAudio(First.GetData(), First.Num()); }
		Now->SetVolumeMultiplier(0.001f);
		Now->FadeIn(0.8f, 1.f);
		bStreaming = true;
		WebTries = 0;
		UE_LOG(LogA9Radio, Display, TEXT("[A9] Radyo yayını çalıyor: %s, %d Hz, %d kanal"), Current().Name, Web->Rate(), Web->Channels());
	}
	const int32 PerSecond = FMath::Max(1, Web->Rate() * Web->Channels() * 2), Waiting = WebWave->GetAvailableAudioByteCount();
	TArray<uint8> More;
	if (Waiting < PerSecond * 3 && Web->Take(More)) { WebWave->QueueAudio(More.GetData(), More.Num()); }
	else if (St == E::Ended && Waiting < PerSecond / 20)
	{
		// Dosya bitti: sıradaki. Yayın bittiyse yeniden bağlan.
		Web.Reset(); WebWave = nullptr; bStreaming = false;
		if (IsValid(Now)) { Now->Stop(); Now = nullptr; }
		if (bFile) { Left = 0.f; } else { ++WebTries; WebWait = 3.f; }
	}
}

void UA9RadioSubsystem::Play(const FA9RadioTrack* T, float From)
{
	UWorld* W = GetGameInstance()->GetWorld();
	if (IsValid(Before)) { Before->Stop(); }
	Before = Now;
	Now = nullptr;
	if (IsValid(Before)) { Before->FadeOut(RadioFade, 0.f); }
	Web.Reset(); WebWave = nullptr; bStreaming = false; WebWait = 0.f; WebTries = 0;
	if (bOn && Current().Kind == EA9RadioKind::Live) { StartStream(Current().Stream); Left = 1e9f; return; }
	if (bOn && T && Current().Kind == EA9RadioKind::Files) { StartStream(T->Asset); Left = 1e9f; UE_LOG(LogA9Radio, Display, TEXT("[A9] Radyo dosyası: %s"), T->Title); return; }
	USoundBase* S = T && W ? RadioSound(T->Asset) : nullptr;
	if (T && !S) { UE_LOG(LogA9Radio, Warning, TEXT("[A9] Radyo sesi yok: %s"), T->Asset); Left = 4.f; return; }
	if (!S) { Left = 0.f; return; }
	Now = UGameplayStatics::CreateSound2D(W, S, 1.f, 1.f, 0.f, nullptr, false, false);
	if (!Now) { Left = 4.f; return; }
	Now->SetVolumeMultiplier(0.001f);
	const float D = S->GetDuration();
	From = D > 1.f ? FMath::Fmod(From, D) : 0.f;
	Now->FadeIn(RadioFade, 1.f, From);
	Left = FMath::Max(D - From - 0.4f, 1.f);
	UE_LOG(LogA9Radio, Display, TEXT("[A9] Radyo çalıyor: %s (%.0f sn, %.0f. sn'den)"), T->Title, D, From);
}

void UA9RadioSubsystem::SetOn(bool bNow)
{
	if (bNow == bOn) { return; }
	bOn = bNow;
	Burst = bNow ? 0.7f : 0.f;
	if (!bOn) { StopAll(0.25f); LastMoment.Reset(); return; }
	StopAll(0.6f);
	SetStation(Station);
}

void UA9RadioSubsystem::SetStation(int32 Index)
{
	const TArray<int32> V = Visible();
	if (!A9Radio::Stations().IsValidIndex(Index) || !V.Contains(Index)) { Index = 0; }
	const bool bNew = Index != Station;
	Station = Index;
	if (bNew) { Track = 0; }
	if (bOn)
	{
		Burst = 0.6f;
		Track = Current().Tracks.IsValidIndex(Track) ? Track : 0;
		// Dünya'dan gelen program kendi saatinde ilerler: sonradan açan ortasından yakalar.
		Play(Current().Tracks.Num() ? &Current().Tracks[Track] : nullptr, Current().Kind == EA9RadioKind::Period ? static_cast<float>(PeriodClock) : 0.f);
	}
	SaveSettings();
}

void UA9RadioSubsystem::Tune(int32 Direction)
{
	const TArray<int32> V = Visible();
	const int32 At = V.Find(Station);
	SetStation(V[(FMath::Max(At, 0) + Direction + V.Num()) % V.Num()]);
}

void UA9RadioSubsystem::NextTrack(int32 Direction)
{
	const int32 N = Current().Tracks.Num();
	if (!bOn || N == 0 || Current().Kind == EA9RadioKind::Period) { return; }
	Track = (Track + Direction + N) % N;
	Play(&Current().Tracks[Track]);
}

void UA9RadioSubsystem::StepLevel(int32 Which, int32 Direction) { Level[Which] = FMath::Clamp(Level[Which] + Direction, 0, 10); SaveSettings(); }
void UA9RadioSubsystem::ToggleFavorite() { const FString Id = Current().Id; if (Favorites.Remove(Id) == 0) { Favorites.Add(Id); } SaveSettings(); }
void UA9RadioSubsystem::StorePreset(int32 Slot) { if (Presets.IsValidIndex(Slot)) { Presets[Slot] = Current().Id; SaveSettings(); } }

void UA9RadioSubsystem::RecallPreset(int32 Slot)
{
	const int32 I = Presets.IsValidIndex(Slot) ? A9Radio::Find(Presets[Slot]) : INDEX_NONE;
	if (I == INDEX_NONE || !Visible().Contains(I)) { return; }
	SetStation(I);
	if (!bOn && CanPlay(I)) { SetOn(true); }
}

void UA9RadioSubsystem::OpenSite() const
{
	if (Current().Site[0]) { FPlatformProcess::LaunchURL(Current().Site, nullptr, nullptr); }
}

// ---------------------------------------------------------------------------
// Görev müziği
// ---------------------------------------------------------------------------

FString UA9RadioSubsystem::Moment() const
{
	UWorld* W = GetGameInstance()->GetWorld();
	if (!W || !InFlight()) { return FString(); }
	const UA9MissionProgram* P = W->GetSubsystem<UA9MissionProgram>();
	const FA9MissionSpec* S = P ? P->GetActive() : nullptr;
	if (AA9EarthReturnController::Find(W)) { return TEXT("EARTH RETURN"); }
	const AA9ExpeditionController* X = AA9ExpeditionController::Find(W);
	if (!X) { return TEXT("MOON LANDING"); }
	if (S && S->bBase) { return TEXT("MOONBASE"); }
	switch (X->GetPhase())
	{
	case EA9ExPhase::Preflight:
	case EA9ExPhase::EarthOrbit:
	case EA9ExPhase::Station: return TEXT("EARTH OPERATIONS");
	case EA9ExPhase::Ascent: return TEXT("LAUNCH");
	case EA9ExPhase::Outbound:
	case EA9ExPhase::Inbound: return TEXT("LUNAR TRANSIT");
	case EA9ExPhase::LunarOrbit:
	case EA9ExPhase::Docking: return TEXT("DEEP SPACE");
	case EA9ExPhase::HomeBurn: return TEXT("EARTH RETURN");
	default: return FString();   // yüzeyde ve yanmalarda sessizlik
	}
}

// ---------------------------------------------------------------------------
// Kare
// ---------------------------------------------------------------------------

void UA9RadioSubsystem::TogglePanel()
{
	UWorld* W = GetGameInstance()->GetWorld();
	APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr;
	if (!PC) { return; }
	if (IsPanelOpen())
	{
		Panel->RemoveFromParent();
		PC->SetInputMode(FInputModeGameOnly());
		PC->FlushPressedKeys();
		return;
	}
	if (!InFlight()) { return; }
	Panel = CreateWidget<UA9RadioWidget>(PC, UA9RadioWidget::StaticClass());
	Panel->SetIsFocusable(true);
	Panel->AddToViewport(30);
	FInputModeUIOnly Mode;
	Mode.SetWidgetToFocus(Panel->TakeWidget());
	PC->FlushPressedKeys();
	PC->SetInputMode(Mode);
}

bool UA9RadioSubsystem::IsPanelOpen() const { return Panel && Panel->IsInViewport(); }

void UA9RadioSubsystem::Tick(float)
{
	UWorld* W = GetGameInstance()->GetWorld();
	if (!W || !W->IsGameWorld()) { return; }
	const float Dt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);
	const bool bFlying = InFlight();
	APlayerController* PC = W->GetFirstPlayerController();
	if (bFlying && PC && !IsPanelOpen() && !A9Ops::bKeyboardBusy)
	{
		// Kumanda: View düğmesi yarım saniye basılı tutulur (kısa basış bilgisayarın sonraki sayfasıdır).
		ViewHeld = PC->IsInputKeyDown(EKeys::Gamepad_Special_Left) ? ViewHeld + Dt : 0.f;
		const bool bHeld = ViewHeld >= 0.5f && ViewHeld - Dt < 0.5f;
		if (PC->WasInputKeyJustPressed(EKeys::J) || bHeld) { TogglePanel(); }
		else if (PC->WasInputKeyJustPressed(EKeys::U)) { SetOn(!bOn); }   // anında kapat / aç
	}
	if (!bFlying && IsPanelOpen()) { Panel->RemoveFromParent(); }
	PeriodClock += Dt;
	LinkIn -= Dt;
	if (LinkIn <= 0.f) { LinkIn = 0.5f; TickLink(); Uplink.Quality *= UAetherEventDirectorSubsystem::Jam(GetGameInstance()->GetWorld()); }

	// Görev müziği: yalnız istenirse, radyo kapalıyken, her an için bir kez.
	if (!bOn && bMissionMusic && bFlying)
	{
		const FString M = Moment();
		if (M != LastMoment)
		{
			LastMoment = M;
			const FA9RadioTrack* T = M.IsEmpty() ? nullptr : A9Radio::Stations()[0].Tracks.FindByPredicate([&M](const FA9RadioTrack& Q) { return M == Q.Moment; });
			Play(T);
			bMomentPlaying = T != nullptr;
		}
	}
	else if (!bOn && (bMomentPlaying || IsValid(Now))) { StopAll(1.f); LastMoment.Reset(); }

	if (!bOn && !bMomentPlaying) { Heard = 0.f; return; }
	if (bOn && !Visible().Contains(Station)) { SetStation(0); }   // tarihsel göreve modern istasyonla girilemez

	// Kısma: telsiz konuşurken ve kritik uçuş anlarında.
	const UA9LandingGuideSubsystem* G = W->GetSubsystem<UA9LandingGuideSubsystem>();
	float Want = 1.f;
	if (G && G->IsRadioTalking()) { Want = 0.28f; }
	if (UA9PresentationSubsystem::IsSounding(this)) { Want = FMath::Min(Want, 0.12f); }      // önemli anın imzası duyulsun
	if (bDuck && bFlying)
	{
		const AA9ExpeditionController* X = AA9ExpeditionController::Find(W);
		const bool bLanding = !X && !AA9EarthReturnController::Find(W);
		if (bLanding || (X && (X->GetPhase() == EA9ExPhase::Ascent || X->GetPhase() == EA9ExPhase::LunarAscent || X->GetPhase() == EA9ExPhase::Countdown))) { Want = FMath::Min(Want, 0.4f); }
		if (G && G->IsAlarmOn()) { Want = 0.f; }
	}
	Duck = FMath::FInterpTo(Duck, Want, Dt, Want < Duck ? 9.f : 1.6f);

	// Parça bitti: sıradaki; bağlantılı program başa sarar.
	Left -= Dt;
	if (Left <= 0.f)
	{
		if (bMomentPlaying) { bMomentPlaying = false; }
		else if (bOn && Current().Tracks.Num())
		{
			if (Current().Kind != EA9RadioKind::Period) { Track = (Track + 1) % Current().Tracks.Num(); }
			Play(&Current().Tracks[Track]);
		}
	}

	TickStream(Dt);
	Burst = FMath::Max(Burst - Dt, 0.f);
	const bool bAir = bOn && Current().Kind == EA9RadioKind::Period;
	const float Q = bAir ? Uplink.Quality : 1.f;
	const float Vol = Curve(Level[bOn ? 0 : 1]);
	Heard = FMath::FInterpTo(Heard, Vol * Duck * FMath::Clamp(Q * 1.4f, 0.f, 1.f) * (Burst > 0.f ? 0.15f : 1.f), Dt, 7.f);
	if (IsValid(Now)) { Now->SetVolumeMultiplier(FMath::Max(Heard, 0.001f)); }
	if (IsValid(Before)) { Before->SetVolumeMultiplier(FMath::Max(Vol * Duck, 0.001f)); }

	// Parazit: kadran dönerken, zayıf sinyalde ve boş frekansta.
	const float Hiss = !bOn ? 0.f : Vol * Duck * (Burst > 0.f ? 0.5f : (Current().Kind == EA9RadioKind::World || (Current().Kind == EA9RadioKind::Live && !bStreaming) ? 0.16f : (bAir ? 0.04f + 0.32f * FMath::Square(1.f - Q) : 0.f)));
	if (Hiss > 0.002f && !IsValid(Noise))
	{
		if (USoundBase* S = RadioSound(TEXT("SW_RD_Parazit"))) { Noise = UGameplayStatics::CreateSound2D(W, S, 1.f, 1.f, 0.f, nullptr, false, false); if (Noise) { Noise->SetVolumeMultiplier(0.001f); Noise->Play(); } }
	}
	if (IsValid(Noise))
	{
		Noise->SetVolumeMultiplier(FMath::Max(FMath::FInterpTo(Noise->VolumeMultiplier, Hiss, Dt, 12.f), 0.0001f));
		if (Hiss <= 0.002f && Noise->VolumeMultiplier < 0.003f) { Noise->Stop(); Noise = nullptr; }   // boşta çözücü çalışmasın
	}
}
