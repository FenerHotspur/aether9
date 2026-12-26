// A9FilmSubsystem.cpp

#include "Cinematics/A9FilmSubsystem.h"

#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "MediaPlayer.h"
#include "MediaSoundComponent.h"
#include "MediaTexture.h"
#include "Misc/App.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Film, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarFilms(TEXT("a9.Filmler"), 1, TEXT("Görevler arası geçiş filmleri: 0 = kapalı, 1 = açık."));

	FAutoConsoleCommandWithWorldAndArgs CmdFilm(TEXT("a9.Film"), TEXT("Film: oynat <no> | atla | durum"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* World)
		{
			UA9FilmSubsystem* F = World ? World->GetSubsystem<UA9FilmSubsystem>() : nullptr;
			if (!F) { return; }
			const FString Op = A.Num() > 0 ? A[0] : TEXT("durum");
			if (Op == TEXT("oynat") && A.Num() > 1) { F->PlayFilm(FCString::Atoi(*A[1]), nullptr); }
			else if (Op == TEXT("atla")) { F->SkipFilm(); }
			UE_LOG(LogA9Film, Display, TEXT("[A9] Film: %s"), *F->DebugState());
		}));
}

// ---------------------------------------------------------------------------
// Yuva
// ---------------------------------------------------------------------------

bool UA9MediaSlot::Open(const FString& File, float Offset, bool bLoop, AActor* SoundOwner)
{
	Close();
	const FString Path = FPaths::ConvertRelativePathToFull(FPaths::ProjectContentDir() / TEXT("Movies") / File);
	FileName = File;
	StartAt = Offset;
	bLooping = bLoop;
	OpenedAt = FPlatformTime::Seconds();
	if (!IFileManager::Get().FileExists(*Path))
	{
		UE_LOG(LogA9Film, Warning, TEXT("[A9] Video yok: %s"), *Path);
		return false;
	}
	Player = NewObject<UMediaPlayer>(this);
	Player->PlayOnOpen = false;
	Player->SetLooping(bLoop);
	Texture = NewObject<UMediaTexture>(this);
	Texture->AutoClear = true;
	Texture->ClearColor = FLinearColor::Black;
	Texture->NewStyleOutput = true;
	Texture->SetMediaPlayer(Player);
	Texture->UpdateResource();
	if (SoundOwner)
	{
		Sound = NewObject<UMediaSoundComponent>(SoundOwner);
		Sound->bIsUISound = true;          // duraklatılmış oyunda da duyulur
		Sound->bAllowSpatialization = false;
		Sound->Channels = EMediaSoundChannels::Stereo;
		Sound->SetMediaPlayer(Player);
		Sound->RegisterComponent();
		Sound->Start();
	}
	if (!Player->OpenFile(Path))
	{
		UE_LOG(LogA9Film, Warning, TEXT("[A9] Video açılamadı: %s"), *File);
		Close();
		return false;
	}
	return true;
}

void UA9MediaSlot::Play() { bWantPlay = true; Update(); }

void UA9MediaSlot::Close()
{
	if (Player) { Player->Close(); Player = nullptr; }
	if (Sound) { Sound->Stop(); Sound->DestroyComponent(); Sound = nullptr; }
	if (Texture) { Texture->SetMediaPlayer(nullptr); Texture = nullptr; }
	FileName.Reset();
	bWantPlay = bSeeked = bStarted = bPicture = false;
}

FString UA9MediaSlot::Describe() const
{
	return Player ? FString::Printf(TEXT("hazir=%d calan=%d hiz=%.2f arabellek=%d hazirlik=%d hata=%d basladi=%d ses_bileseni=%d ses_calan=%d"), Player->IsReady() ? 1 : 0, Player->IsPlaying() ? 1 : 0, Player->GetRate(),
		Player->IsBuffering() ? 1 : 0, Player->IsPreparing() ? 1 : 0, Player->HasError() ? 1 : 0, bStarted ? 1 : 0, Sound ? 1 : 0, Sound && Sound->IsPlaying() ? 1 : 0) : FString(TEXT("oynatici yok"));
}

bool UA9MediaSlot::IsReady() const { return Player && Player->IsReady(); }
bool UA9MediaSlot::HasFailed() const { return !Player || Player->HasError() || (!Player->IsReady() && FPlatformTime::Seconds() - OpenedAt > 5.0); }
float UA9MediaSlot::GetTime() const { return Player ? static_cast<float>(Player->GetTime().GetTotalSeconds()) : 0.f; }
float UA9MediaSlot::GetDuration() const { return Player ? static_cast<float>(Player->GetDuration().GetTotalSeconds()) : 0.f; }
bool UA9MediaSlot::IsFinished() const { return bStarted && bPicture && !bLooping && Player && !Player->IsPlaying() && !Player->IsBuffering() && !Player->IsPreparing(); }

void UA9MediaSlot::Update()
{
	if (!IsReady()) { return; }
	if (!bSeeked)
	{
		bSeeked = true;
		if (StartAt > 0.01f) { Player->Seek(FTimespan::FromSeconds(StartAt)); }
	}
	if (bWantPlay && (!bStarted || (!bPicture && !Player->IsPlaying()))) { bStarted = Player->Play(); }
	if (bStarted && !bPicture && Player->IsPlaying() && GetTime() > StartAt + 0.02f) { bPicture = true; }
}

// ---------------------------------------------------------------------------
// Tam ekran
// ---------------------------------------------------------------------------

void UA9FilmWidget::PaintVideo(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geo, UMediaTexture* Texture, float Alpha)
{
	if (!Texture || Alpha <= 0.f) { return; }
	const FVector2D S = Geo.GetLocalSize();
	const float Aspect = Texture->GetWidth() > 8 && Texture->GetHeight() > 8 ? static_cast<float>(Texture->GetWidth()) / Texture->GetHeight() : 16.f / 9.f;
	FVector2D V(S.X, S.X / Aspect);
	if (V.Y > S.Y) { V = FVector2D(S.Y * Aspect, S.Y); }
	// Slate, fırçayı çizim bitene kadar tutar: her çağrıda aynı bellek kullanılır.
	static TMap<TWeakObjectPtr<UMediaTexture>, TSharedPtr<FSlateBrush>> Brushes;
	for (auto It = Brushes.CreateIterator(); It; ++It) { if (!It.Key().IsValid()) { It.RemoveCurrent(); } }
	TSharedPtr<FSlateBrush>& B = Brushes.FindOrAdd(Texture);
	if (!B.IsValid()) { B = MakeShared<FSlateBrush>(); B->SetResourceObject(Texture); B->DrawAs = ESlateBrushDrawType::Image; B->ImageSize = FVector2D(1280, 720); }
	FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(V, FSlateLayoutTransform((S - V) * 0.5)), B.Get(), ESlateDrawEffect::None, FLinearColor(1, 1, 1, Alpha));
}

TSharedRef<SWidget> UA9FilmWidget::RebuildWidget()
{
	SetIsFocusable(true);
	SetVisibility(ESlateVisibility::Visible);
	return Super::RebuildWidget();
}

int32 UA9FilmWidget::NativePaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bParentEnabled) const
{
	Layer = Super::NativePaint(Args, Geo, Cull, Out, Layer, Style, bParentEnabled);
	const UA9FilmSubsystem* F = GetWorld() ? GetWorld()->GetSubsystem<UA9FilmSubsystem>() : nullptr;
	if (!F) { return Layer; }
	const FVector2D S = Geo.GetLocalSize();
	FSlateDrawElement::MakeBox(Out, Layer + 1, Geo.ToPaintGeometry(), FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, FLinearColor::Black);
	PaintVideo(Out, Layer + 2, Geo, F->GetFilmTexture(), 1.f - F->GetFade());
	const float U = static_cast<float>(S.Y / 1080.0), T = F->GetElapsed();
	const float P = FMath::Clamp((T - 0.8f) / 0.6f, 0.f, 1.f) * FMath::Clamp((3.6f - T) / 0.8f, 0.f, 1.f);
	if (P > 0.f)
	{
		FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Regular", FMath::Max(FMath::RoundToInt(12.f * U), 7));
		Font.LetterSpacing = 160;
		FSlateDrawElement::MakeText(Out, Layer + 3, Geo.ToPaintGeometry(FVector2D(400, 40), FSlateLayoutTransform(FVector2D(S.X * 0.06, 44.0 * U))), FString(TEXT("ENTER  /  A     SKIP")), Font, ESlateDrawEffect::None, FLinearColor(0.60f, 0.58f, 0.52f, P));
	}
	return Layer + 3;
}

FReply UA9FilmWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey K = InKeyEvent.GetKey();
	if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Bottom || K == EKeys::Gamepad_FaceButton_Right || K == EKeys::Gamepad_Special_Right)
	{
		if (UA9FilmSubsystem* F = GetWorld() ? GetWorld()->GetSubsystem<UA9FilmSubsystem>() : nullptr; F && !InKeyEvent.IsRepeat()) { F->SkipFilm(); }
	}
	return FReply::Handled();
}

FReply UA9FilmWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) { return FReply::Handled(); }

// ---------------------------------------------------------------------------
// Alt sistem
// ---------------------------------------------------------------------------

const TArray<FA9Film>& UA9FilmSubsystem::All()
{
	static const TArray<FA9Film> F = {
		{ 1, TEXT("First Light"), TEXT("Dawn Over the Edge of the World") },
		{ 2, TEXT("The Pad"), TEXT("A Rocket Waits Beside the Sea") },
		{ 3, TEXT("The Room"), TEXT("The People Who Read Every Number") },
		{ 4, TEXT("The Seal"), TEXT("A Check, and Then Another") },
		{ 5, TEXT("Alone"), TEXT("A Small Machine Beside the Moon") },
		{ 6, TEXT("The Ground"), TEXT("Low Over the Lunar Surface") },
		{ 7, TEXT("Orbit"), TEXT("The Craters Pass Below") },
		{ 8, TEXT("Earthrise"), TEXT("Something Blue Begins to Rise") },
		{ 9, TEXT("Dust and Light"), TEXT("Before Everything, the Dark") },
		{ 10, TEXT("Project Ares Gate"), TEXT("Concept Film: Where Aether9 Is Heading") },
		{ 11, TEXT("Staging"), TEXT("One Engine Ends, the Next Begins") },
		{ 12, TEXT("First Light on the Moon"), TEXT("One Window, and Then Another") },
		{ 13, TEXT("Departure"), TEXT("The Cities Slide Away") },
		{ 14, TEXT("Touchdown"), TEXT("Dust Settles on Mars") },
		{ 15, TEXT("Home"), TEXT("Three Circles, and the Sea") },
		{ 16, TEXT("One Step"), TEXT("The Ground Keeps the Shape of a Boot") },
		{ 17, TEXT("Red Ground"), TEXT("Where the Sunset Is Blue") },
		{ 18, TEXT("First Fire"), TEXT("Wet Snow and a Few Warm Lamps") },
		{ 19, TEXT("First Water"), TEXT("Moon Ice, One Cup") },
		{ 20, TEXT("A Point of Light"), TEXT("Home, Seen From Far Away") },
		{ 21, TEXT("Mars Orbit"), TEXT("After Two Hundred Days") } };
	return F;
}

int32 UA9FilmSubsystem::ForMission(const FString& Id)
{
	if (Id == TEXT("Expedition") || Id == TEXT("CFirstOrbit")) { return 2; }
	if (Id == TEXT("CReturn") || Id == TEXT("CSteep")) { return 1; }
	if (Id == TEXT("CEmergency")) { return 3; }
	if (Id == TEXT("CDocking") || Id == TEXT("CRehearsal") || Id == TEXT("Station")) { return 5; }
	if (Id == TEXT("CFarSide")) { return 8; }
	if (Id == TEXT("CLanding")) { return 7; }
	if (Id == TEXT("MoonHome")) { return 5; }
	if (Id == TEXT("PowerUp")) { return 4; }
	if (Id == TEXT("Descent")) { return 7; }
	if (Id == TEXT("RadarOut")) { return 3; }
	if (Id == TEXT("Return") || Id == TEXT("Steep") || Id == TEXT("Shallow") || Id == TEXT("TwoMains")) { return 1; }
	return 6;   // Approach, Pinpoint, ShortTanks: yüzeye yakın
}

bool UA9FilmSubsystem::TransitionsEnabled() { return CVarFilms.GetValueOnGameThread() != 0; }

bool UA9FilmSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return W && (W->WorldType == EWorldType::Game || W->WorldType == EWorldType::PIE);
}

TStatId UA9FilmSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9FilmSubsystem, STATGROUP_Tickables); }

void UA9FilmSubsystem::Deinitialize()
{
	OnDone = nullptr;
	if (Film) { Film->Close(); Film = nullptr; }
	HideInset();
	Super::Deinitialize();
}

UMediaTexture* UA9FilmSubsystem::GetFilmTexture() const { return Film && Film->HasPicture() ? Film->GetTexture() : nullptr; }

FString UA9FilmSubsystem::DebugState() const
{
	return FString::Printf(TEXT("film=%d t=%.2f/%.2f görüntü=%d gerçek=%.2f en_uzun_kare=%.0f ms kutu=%d(%d) sayaç=%d duraklatma=%d"), FilmNo, Film ? Film->GetTime() : 0.f, Film ? Film->GetDuration() : 0.f,
		Film && Film->HasPicture() ? 1 : 0, Elapsed, MaxGap * 1000.f, InsetNo, Inset && Inset->HasPicture() ? 1 : 0, Played, UGameplayStatics::IsGamePaused(GetWorld()) ? 1 : 0);
}

bool UA9FilmSubsystem::OpenFilm(bool bWithSound)
{
	if (SoundActor) { SoundActor->Destroy(); SoundActor = nullptr; }
	if (bWithSound)
	{
		FActorSpawnParameters SP;
		SP.ObjectFlags |= RF_Transient;
		SoundActor = GetWorld()->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, SP);
	}
	UA9MediaSlot* Slot = NewObject<UA9MediaSlot>(this);
	if (!Slot->Open(FilmFile(FilmNo), 0.f, false, SoundActor))
	{
		if (SoundActor) { SoundActor->Destroy(); SoundActor = nullptr; }
		return false;
	}
	Film = Slot;
	Film->Play();
	Stalled = 0.f;
	return true;
}

bool UA9FilmSubsystem::PlayFilm(int32 No, TFunction<void()> Done)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	if (Film || !PC) { return false; }
	HideInset();
	FilmNo = No;
	Attempt = 1;
	if (!OpenFilm(true)) { FilmNo = 0; return false; }
	OnDone = MoveTemp(Done);
	Elapsed = 0.f; Fade = 1.f; SkipAt = -1.f; MaxGap = 0.f;
	++Played;
	bWasPaused = UGameplayStatics::IsGamePaused(World);
	UGameplayStatics::SetGamePaused(World, true);
	Widget = CreateWidget<UA9FilmWidget>(PC, UA9FilmWidget::StaticClass());
	if (Widget)
	{
		Widget->AddToViewport(90);
		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(Widget->TakeWidget());
		PC->FlushPressedKeys();
		PC->SetInputMode(Mode);
		PC->SetShowMouseCursor(false);
	}
	UE_LOG(LogA9Film, Display, TEXT("[A9] Film %d açılıyor"), No);
	return true;
}

void UA9FilmSubsystem::PlayOnce(UWorld* World, int32 No)
{
	static TSet<int32> Shown;
	UA9FilmSubsystem* Films = World ? World->GetSubsystem<UA9FilmSubsystem>() : nullptr;
	if (!Films || Films->IsPlaying() || Shown.Contains(No) || !TransitionsEnabled()) { return; }
	if (Films->PlayFilm(No, []() {})) { Shown.Add(No); }
}

void UA9FilmSubsystem::SkipFilm() { if (Film && SkipAt < 0.f && Elapsed > 0.3f) { SkipAt = 0.f; } }

void UA9FilmSubsystem::Finish(const TCHAR* Why)
{
	UWorld* World = GetWorld();
	UE_LOG(LogA9Film, Display, TEXT("[A9] Film bitti (%s): %s"), Why, *DebugState());
	if (Film) { Film->Close(); Film = nullptr; }
	if (Widget) { Widget->RemoveFromParent(); Widget = nullptr; }
	if (SoundActor) { SoundActor->Destroy(); SoundActor = nullptr; }
	FilmNo = 0;
	UGameplayStatics::SetGamePaused(World, bWasPaused);
	if (APlayerController* PC = World->GetFirstPlayerController()) { PC->SetInputMode(FInputModeGameOnly()); PC->FlushPressedKeys(); }
	TFunction<void()> Done = MoveTemp(OnDone);
	OnDone = nullptr;
	if (Done) { Done(); }      // menü açıksa odağını kendisi geri alır
}

UMediaTexture* UA9FilmSubsystem::ShowInset(int32 No)
{
	if (Film) { return nullptr; }
	if (InsetNo != No)
	{
		HideInset();
		InsetNo = No;
		Inset = NewObject<UA9MediaSlot>(this);
		if (Inset->Open(ClipFile(No), 0.f, true)) { Inset->Play(); } else { Inset = nullptr; }
	}
	return Inset && Inset->HasPicture() ? Inset->GetTexture() : nullptr;
}

void UA9FilmSubsystem::HideInset()
{
	if (Inset) { Inset->Close(); Inset = nullptr; }
	InsetNo = 0;
}

void UA9FilmSubsystem::Tick(float DeltaTime)
{
	const float Dt = static_cast<float>(FApp::GetDeltaTime());
	if (Inset) { Inset->Update(); }
	if (!Film) { return; }
	Film->Update();
	Elapsed += Dt;
	if (Film->HasPicture()) { MaxGap = FMath::Max(MaxGap, Dt); }
	if (Widget && !Widget->HasAnyUserFocus()) { Widget->SetKeyboardFocus(); }
	if (Film->HasFailed()) { Finish(TEXT("açılamadı")); return; }
	if (SkipAt >= 0.f)
	{
		SkipAt += Dt;
		Fade = FMath::Max(Fade, FMath::Clamp(SkipAt / 0.4f, 0.f, 1.f));
		if (SkipAt > 0.45f) { Finish(TEXT("atlandı")); }
		return;
	}
	if (!Film->HasPicture())
	{
		// Oynatıcı açılıp hiç ilerlemeyebilir (v17'de iniş sonrası filmde görüldü): iki kez yeniden aç, sonuncusunu sessiz; yine olmazsa göreve devam et.
		Stalled += Dt;
		if (Stalled > (Attempt == 1 ? 4.f : 3.f))
		{
			UE_LOG(LogA9Film, Warning, TEXT("[A9] Film %d takildi, acilis %d: %s"), FilmNo, Attempt, *Film->Describe());
			Film->Close();
			Film = nullptr;
			if (++Attempt > 3 || !OpenFilm(Attempt < 3)) { Finish(TEXT("görüntü gelmedi")); }
		}
		return;
	}
	if (Film->HasPicture())
	{
		const float T = Film->GetTime(), D = FMath::Max(Film->GetDuration(), 1.f);
		Fade = FMath::Max(1.f - T / 0.5f, 1.f - (D - T) / 0.35f);
		Fade = FMath::Clamp(Fade, 0.f, 1.f);
		if (Film->IsFinished() || T >= D - 0.03f) { Finish(TEXT("tamamlandı")); }
	}
}
