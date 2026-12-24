// A9LandingGuideSubsystem.cpp — bkz. A9LandingGuideSubsystem.h

#include "Mission/A9LandingGuideSubsystem.h"
#include "Language/A9Language.h"
#include "Gamepad/A9Gamepad.h"
#include "Radio/A9RadioSubsystem.h"

#include "Camera/CameraComponent.h"
#include "Cockpit/BaseCockpitSwitch.h"
#include "Cockpit/CockpitBacklightDial.h"
#include "Cockpit/CockpitDSKYDisplay.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Core/Aether9CVars.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Expedition/A9ExpeditionController.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMisc.h"
#include "InputCoreTypes.h"
#include "Interaction/InteractableInterface.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Math/RotationMatrix.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Mission/A9MissionProgram.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Player/AstronautPawn.h"
#include "Blueprint/UserWidget.h"
#include "UI/A9CaptionWidget.h"
#include "UI/A9Tablet.h"
#include "UI/A9Type.h"
#include "Sound/SoundBase.h"
#include "Navigation/A9NavigationSubsystem.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Spacecraft/SpacecraftWarnings.h"
#include "Semiotic/A9Semiotic.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Guide, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarGuide(TEXT("a9.Rehber"), 1,
		TEXT("Görev rehberi: 0 = kapalı, 1 = Minimal (mesaj ünitesi + telsiz + kontrol vurgusu), 2 = Full (+ yön okları)."));
	TAutoConsoleVariable<FString> CVarUnit(TEXT("a9.RehberEkran"), TEXT("46 -27 0 23"),
		TEXT("Mesaj ünitesi (pilot gözüne göre): mesafe_cm pitch yaw genislik_cm"));

	TAutoConsoleVariable<int32> CVarCaptions(TEXT("a9.Altyazi"), 0,
		TEXT("Telsiz altyazısı: 0 = kapalı (varsayılan), 1 = açık. Menü: Options > Audio."));
	TAutoConsoleVariable<int32> CVarPilot(TEXT("a9.TestPilot"), 0,
		TEXT("Test: rehberin yazdığı talimatı kendisi uygular (1). Oynanış doğrulaması içindir; gerçek kumanda testi değildir."));

	const FColor ColGreen = A9Semiotic::Color(EA9State::Normal);
	const FColor ColAmber = A9Semiotic::Color(EA9State::Caution);
	const FColor ColRed = A9Semiotic::Color(EA9State::Critical);

	enum EAdvice : int32 { Adv_Hold = 0, Adv_Up, Adv_Down, Adv_Right, Adv_Left, Adv_Fwd, Adv_Back };

	
}

bool UA9LandingGuideSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9LandingGuideSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UA9LandingGuideSubsystem, STATGROUP_Tickables);
}

void UA9LandingGuideSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	int32 CmdValue = 1;
	if (FParse::Value(FCommandLine::Get(), TEXT("A9Rehber="), CmdValue))
	{
		CVarGuide->Set(CmdValue, ECVF_SetByCommandline);
	}
	GlowMaterial = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/_Project/Menu/M_A9_Rehber_Parlama.M_A9_Rehber_Parlama"), nullptr, LOAD_NoWarn | LOAD_Quiet);
}

ASpacecraftActor* UA9LandingGuideSubsystem::ResolveCraft()
{
	if (!Craft.IsValid())
	{
		bProceedBound = false;
		for (TActorIterator<ASpacecraftActor> It(GetWorld()); It; ++It)
		{
			Craft = *It;
			break;
		}
	}
	ASpacecraftActor* C = Craft.Get();
	if (C && !bProceedBound && C->GetGuidanceComputer())
	{
		C->GetGuidanceComputer()->OnProceedPressed.AddUniqueDynamic(this, &UA9LandingGuideSubsystem::HandleProceed);
		bProceedBound = true;
	}
	return C;
}

void UA9LandingGuideSubsystem::HandleProceed()
{
	if (AA9ExpeditionController* Expedition = AA9ExpeditionController::Find(GetWorld())) { Expedition->Proceed(); return; }
	if (UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>(); Program && Program->IsPowerUpActive())
	{
		if (Program->ConfirmPowerUp()) { Say(TEXT("OrbitGo")); }
		return;
	}
	if (Step == EA9GuideStep::Result)
	{
		if (UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>())
		{
			Story->RequestRetry();
		}
	}
}

float UA9LandingGuideSubsystem::GetProfileSinkRate(float AltitudeM)
{
	// 2500 m: -25, 500 m: -12, 150 m: -5 m/s
	return -FMath::Clamp(AltitudeM * 0.02f + 2.f, 2.f, 25.f);
}

// ---------------------------------------------------------------------------
// Mesaj ünitesi
// ---------------------------------------------------------------------------

void UA9LandingGuideSubsystem::EnsureUnit(const AAstronautPawn* Pilot)
{
	ASpacecraftActor* C = Craft.Get();
	UWorld* World = GetWorld();
	const FString Setting = CVarUnit.GetValueOnGameThread();
	if (Unit.IsValid() && Setting == UnitSetting)
	{
		return;
	}
	if (!C || !World || !Pilot || Pilot->GetAttachParentActor() != C || Pilot->IsMenuLookActive())
	{
		return;
	}

	// Pilotun göz ekseni (baş dönse de sabit kalan nokta).
	const USceneComponent* Eye = nullptr;
	const UCameraComponent* Cam = nullptr;
	TInlineComponentArray<USceneComponent*> Comps;
	Pilot->GetComponents(Comps);
	for (const USceneComponent* S : Comps)
	{
		if (S && S->GetName() == TEXT("HeadPivot")) { Eye = S; }
		else if (!Cam) { Cam = Cast<UCameraComponent>(S); }
	}
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (!Eye || !Cube)
	{
		return;
	}

	TArray<FString> P;
	Setting.ParseIntoArrayWS(P);
	auto Val = [&P](int32 i, float Def) { return P.IsValidIndex(i) ? FCString::Atof(*P[i]) : Def; };
	const float Dist = FMath::Clamp(Val(0, 46.f), 20.f, 150.f);
	const float Width = FMath::Clamp(Val(3, 23.f), 8.f, 60.f);
	const FQuat Base = Eye->GetAttachParent() ? Eye->GetAttachParent()->GetComponentQuat() : C->GetActorQuat();
	const FVector Dir = Base.RotateVector(FRotator(Val(1, -27.f), Val(2, 0.f), 0.f).Vector());
	// Kamera baş ekseninin önündedir: dinlenme bakışındaki (-14 derece) gerçek göz noktasından ölç.
	const FVector CamOffset = Cam ? Cam->GetRelativeLocation() : FVector::ZeroVector;
	const FVector EyePoint = Eye->GetComponentLocation() + Base.RotateVector(FRotator(-14.f, 0.f, 0.f).RotateVector(CamOffset));
	const FVector Loc = EyePoint + Dir * Dist;
	const FQuat Rot = FRotationMatrix::MakeFromXZ(-Dir, Base.GetUpVector()).ToQuat();   // +X pilota bakar

	if (AStaticMeshActor* Old = Unit.Get())
	{
		Old->Destroy();
	}
	Lines.Reset();
	for (FString& S : ShownText) { S.Reset(); }
	ShownColor = FColor::Black;

	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AStaticMeshActor* A = World->SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), FTransform(Rot, Loc), SP);
	if (!A)
	{
		return;
	}
	A->SetMobility(EComponentMobility::Movable);
	UStaticMeshComponent* Plate = A->GetStaticMeshComponent();
	Plate->SetStaticMesh(Cube);
	const float Height = Width * 0.27f;
	Plate->SetWorldScale3D(FVector(0.006, Width * 0.01, Height * 0.01));
	Plate->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Plate->SetCastShadow(false);
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/_Project/Cockpit/v3/Malzeme/MI_A9_Ic_Koyu_Metal.MI_A9_Ic_Koyu_Metal"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		Plate->SetMaterial(0, M);
	}
	A->AttachToActor(C, FAttachmentTransformRules::KeepWorldTransform);
	A->Tags.Add(TEXT("A9_Mesaj_Unitesi"));

	// DSKY'nin yazı malzemesi: aynı parlaklık, ek varlık yok.
	UMaterialInterface* TextMat = nullptr;
	for (TActorIterator<ACockpitDSKYDisplay> It(World); It && !TextMat; ++It)
	{
		if (const UTextRenderComponent* T = It->FindComponentByClass<UTextRenderComponent>())
		{
			TextMat = T->TextMaterial;
		}
	}

	const float Size[4] = { Width * 0.040f, Width * 0.062f, Width * 0.046f, Width * 0.13f };
	const float Z[4] = { Height * 0.30f, Height * 0.01f, -Height * 0.31f, Height * 0.5f + Width * 0.085f };
	for (int32 i = 0; i < 4; ++i)
	{
		UTextRenderComponent* T = NewObject<UTextRenderComponent>(A);
		T->SetMobility(EComponentMobility::Movable);
		T->SetupAttachment(Plate);
		T->SetUsingAbsoluteScale(true);
		T->RegisterComponent();
		T->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		T->SetCastShadow(false);
		T->SetHorizontalAlignment(EHTA_Center);
		T->SetVerticalAlignment(EVRTA_TextCenter);
		if (TextMat) { T->SetTextMaterial(TextMat); }
		T->SetWorldSize(Size[i]);
		T->SetText(FText::GetEmpty());
		T->SetWorldLocationAndRotation(Loc + Rot.RotateVector(FVector(0.45, 0.0, Z[i])), Rot);
		A->AddInstanceComponent(T);
		Lines.Add(T);
	}
	Unit = A;
	UnitSetting = Setting;
	bUnitVisible = true;
	UE_LOG(LogA9Guide, Display, TEXT("[A9] Rehber: mesaj ünitesi takıldı (%s), parlama malzemesi %d"), *Setting, GlowMaterial ? 1 : 0);
}

void UA9LandingGuideSubsystem::ShowUnit(bool bShow)
{
	// Sahibin kararı (2026-12-24): camın altındaki mesaj ekranı da yazıdır; sözler görev tabletindedir.
	bShow &= A9Type::Words();
	if (AStaticMeshActor* A = Unit.Get()) { A->SetActorHiddenInGame(!A9Type::Words()); }
	if (AStaticMeshActor* A = Unit.Get(); A && bUnitVisible != bShow)
	{
		bUnitVisible = bShow;
		for (const TWeakObjectPtr<UTextRenderComponent>& L : Lines)
		{
			if (L.IsValid()) { L->SetVisibility(bShow); }
		}
	}
}

void UA9LandingGuideSubsystem::SetScreen(const FScreen& S)
{
	const FString Arrow = CVarGuide.GetValueOnGameThread() >= 2 ? S.Arrow : FString();
	const FString Line2 = A9Gamepad::Names(S.Line2).ToUpper(), Line3 = (S.Line3.StartsWith(TEXT("E: ")) ? A9Gamepad::Prompt(S.Line3) : A9Gamepad::Names(S.Line3)).ToUpper();   // PlayStation kumandasında düğme adları
	const FString* New[4] = { &S.Line1, &Line2, &Line3, &Arrow };
	if (ShownText[1] != Line2 || ShownText[0] != S.Line1)
	{
		// Tablet: sayı içeren satır iş değildir. Kolay Sürüş'te işi kart söyler, yalnız başka görevin satırı buradan gider.
		bool bNumber = S.Line2.IsEmpty();
		for (const TCHAR Q : S.Line2) { bNumber |= FChar::IsDigit(Q); }
		if (!bNumber && (bExternal || !Aether9CVars::IsSimpleMode())) { UA9TabletSubsystem::Goal(this, S.Line2, S.Line3); }
		UE_LOG(LogA9Guide, Verbose, TEXT("[A9] Ekran: %s | %s | %s"), *S.Line1, *S.Line2, *S.Line3);
		if (CVarPilot.GetValueOnGameThread() != 0) { UE_LOG(LogA9Guide, Display, TEXT("[A9] Ekran: %s | %s | %s"), *S.Line1, *S.Line2, *S.Line3); }
	}
	for (int32 i = 0; i < 4 && i < Lines.Num(); ++i)
	{
		UTextRenderComponent* T = Lines[i].Get();
		if (!T) { continue; }
		if (ShownText[i] != *New[i] || (i == 1 && ShownMark != S.Mark))
		{
			ShownText[i] = *New[i];
			const FString Words = A9Language::Plain(A9Language::T(ShownText[i]));
			if (i == 1) { ShownMark = S.Mark; }
			T->SetText(FText::FromString(i == 1 && !S.Mark.IsEmpty() && !Words.IsEmpty() ? S.Mark + TEXT(" ") + Words : Words));
		}
		if (ShownColor != S.Color)
		{
			const FColor Dim(static_cast<uint8>(S.Color.R * 6 / 10), static_cast<uint8>(S.Color.G * 6 / 10), static_cast<uint8>(S.Color.B * 6 / 10));
			T->SetTextRenderColor(i == 1 || i == 3 ? S.Color : Dim);
		}
	}
	ShownColor = S.Color;
}

// ---------------------------------------------------------------------------
// Kontrol vurgusu
// ---------------------------------------------------------------------------

void UA9LandingGuideSubsystem::CollectMeshes(EA9GuideTarget Which, TArray<UMeshComponent*>& Out)
{
	ASpacecraftActor* C = Craft.Get();
	if (!C) { return; }

	if (Which == EA9GuideTarget::DskyReset || Which == EA9GuideTarget::DskyProceed || Which == EA9GuideTarget::Switch)
	{
		if (const ABaseCockpitSwitch* Sw = UA9MissionProgram::FindSwitch(C, Which == EA9GuideTarget::Switch ? TargetSwitch : Which == EA9GuideTarget::DskyReset ? TEXT("DSKY_RSET") : TEXT("DSKY_PRO")))
		{
			TInlineComponentArray<UStaticMeshComponent*> Parts;
			Sw->GetComponents(Parts);
			for (UStaticMeshComponent* M : Parts)
			{
				if (M && M->GetStaticMesh() && M->IsVisible()) { Out.Add(M); }
			}
		}
		return;
	}

	const TCHAR* Name = Which == EA9GuideTarget::Throttle ? TEXT("SM_A9_KE_TTCA_CDR_T_Kol") : TEXT("SM_A9_KE_ACA_CDR_Tutamak");
	for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
	{
		UStaticMeshComponent* M = It->GetStaticMeshComponent();
		if (M && M->GetStaticMesh() && M->GetStaticMesh()->GetName() == Name)
		{
			Out.Add(M);
			break;
		}
	}
}

void UA9LandingGuideSubsystem::ApplyHighlight(EA9GuideTarget Which, bool bOn)
{
	if (bOn)
	{
		TArray<UMeshComponent*> Found;
		if (Which != EA9GuideTarget::None && GlowMaterial) { CollectMeshes(Which, Found); }
		GlowMeshes.Reset();
		for (UMeshComponent* M : Found)
		{
			M->SetOverlayMaterial(GlowMaterial);
			GlowMeshes.Add(M);
		}
		return;
	}
	for (const TWeakObjectPtr<UMeshComponent>& M : GlowMeshes)
	{
		if (M.IsValid()) { M->SetOverlayMaterial(nullptr); }
	}
	GlowMeshes.Reset();
}

void UA9LandingGuideSubsystem::SetTarget(EA9GuideTarget NewTarget)
{
	if (NewTarget == Target)
	{
		return;
	}
	ApplyHighlight(Target, false);
	Target = NewTarget;
	ApplyHighlight(Target, true);
}

// ---------------------------------------------------------------------------
// Telsiz
// ---------------------------------------------------------------------------

void UA9LandingGuideSubsystem::Say(FName Line, float Cooldown, bool bUrgent)
{
	if (const float* Last = SaidAt.Find(Line))
	{
		if (Cooldown < 0.f || Clock - *Last < Cooldown) { return; }
	}
	SaidAt.Add(Line, Clock);
	if (bUrgent)
	{
		StopRadio();
	}
	else if (Queue.Num() >= 2)
	{
		return;   // telsiz dolu: gecikmiş çağrı yanıltır
	}
	Queue.Add(Line);
}

void UA9LandingGuideSubsystem::SetExternal(const FString& Line1, const FString& Line2, const FString& Line3, const FColor& Color, const FString& Arrow)
{
	bExternal = true;
	ExternalScreen.Line1 = A9Gamepad::Prompt(Line1).ToUpper();
	ExternalScreen.Line2 = Line2;
	ExternalScreen.Line3 = A9Gamepad::Prompt(Line3).ToUpper();
	ExternalScreen.Color = Color;
	ExternalScreen.Arrow = Arrow;
	if (CVarGuide.GetValueOnGameThread() == 0) { ExternalScreen.Line3.Reset(); }   // rehber kapalı: yalnız aygıt değerleri
}

void UA9LandingGuideSubsystem::ClearExternal()
{
	bExternal = false;
	StopRadio();
	SaidAt.Reset();
	ShowUnit(false);
}

void UA9LandingGuideSubsystem::ExternalSay(FName Line, bool bUrgent)
{
	Say(Line, -1.f, bUrgent);
}

bool UA9LandingGuideSubsystem::IsAlarmOn() const
{
	const ASpacecraftActor* C = Craft.Get();
	return C && C->GetCautionWarningComponent() && C->GetCautionWarningComponent()->IsMasterAlarmActive();
}

void UA9LandingGuideSubsystem::StopRadio()
{
	Queue.Reset();
	if (Voice) { Voice->Stop(); }
	if (Caption) { Caption->HideLine(); }
	RadioBusyUntil = Clock + 0.15f;
}

void UA9LandingGuideSubsystem::TickRadio()
{
	if (Queue.Num() == 0 || Clock < RadioBusyUntil)
	{
		return;
	}
	const FName Line = Queue[0];
	const FString Name = FString::Printf(TEXT("SW_A9_T_%s"), *Line.ToString());
	const FSoftObjectPath Path(FString::Printf(TEXT("/Game/_Project/Audio/A9/Telsiz/%s.%s"), *Name, *Name));
	USoundBase* S = Cast<USoundBase>(Path.ResolveObject());
	if (!S && LineLoading != Line)
	{
		// Ses arka planda yüklenir: alçalmanın ortasında diskten beklemek kareyi uzatıyordu.
		LineLoading = Line;
		LineLoad = UAssetManager::GetStreamableManager().RequestAsyncLoad(Path, FStreamableDelegate(), FStreamableManager::AsyncLoadHighPriority);
	}
	if (!S && LineLoad.IsValid() && LineLoad->IsLoadingInProgress()) { return; }
	if (!S) { S = Cast<USoundBase>(Path.ResolveObject()); }
	Queue.RemoveAt(0);
	SpokenLog.Add(Line);
	LineLoading = NAME_None;
	UE_LOG(LogA9Guide, Display, TEXT("[A9] Telsiz: %s (%s)"), *Line.ToString(), S ? TEXT("ses") : TEXT("ses yok"));
	if (!S)
	{
		return;
	}
	Voice = UGameplayStatics::SpawnSound2D(this, S, FMath::Max(UA9RadioSubsystem::Comm(this), 0.001f));
	RadioBusyUntil = Clock + S->GetDuration() + 0.5f;
	{
		// Tabletin telsiz kaydı: altyazı kapalı olsa da kaçırılan söz okunabilsin.
		FString Who, Said;
		if (UA9CaptionWidget::TextFor(Line).Split(TEXT(":  "), &Who, &Said)) { UA9TabletSubsystem::Heard(this, Who, Said); }
	}
	if (CVarCaptions.GetValueOnGameThread() != 0)
	{
		APlayerController* PC = GetWorld()->GetFirstPlayerController();
		if (!Caption && PC) { Caption = CreateWidget<UA9CaptionWidget>(PC, UA9CaptionWidget::StaticClass()); }
		if (Caption && !Caption->IsInViewport()) { Caption->AddToViewport(10); }
		const bool bShown = Caption && Caption->ShowLine(Line, S->GetDuration() + 0.4f);
		UE_LOG(LogA9Guide, Display, TEXT("[A9] Altyazı: %s"), bShown ? *UA9CaptionWidget::TextFor(Line) : TEXT("METIN YOK"));
	}
}

// ---------------------------------------------------------------------------
// Adımlar
// ---------------------------------------------------------------------------

void UA9LandingGuideSubsystem::ResetRun()
{
	SaidAt.Reset();
	StopRadio();
	Step = EA9GuideStep::None;
	StepTime = 0.f;
	Advice = PendingAdvice = Adv_Hold;
	PendingTime = AdviceTime = 0.f;
	FinalBand = -1;
	bLastInputPad = FSlateApplication::IsInitialized() && FSlateApplication::Get().IsGamepadAttached();
	SetTarget(EA9GuideTarget::None);
}

void UA9LandingGuideSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (!World || !World->HasBegunPlay())
	{
		return;
	}
	const float Dt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);
	Clock += Dt;

	ASpacecraftActor* C = ResolveCraft();
	APlayerController* PC = World->GetFirstPlayerController();
	AAstronautPawn* Pilot = PC ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr;
	const UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>();
	if (!C || !Pilot || !Story)
	{
		return;
	}
	if (!bDialTried)
	{
		bDialTried = true;
		ACockpitBacklightDial::Install(C);
	}
	TickKeyboard(Pilot);

	if (bExternal)
	{
		SetTarget(EA9GuideTarget::None);
		if (!Pilot->IsMenuLookActive())
		{
			EnsureUnit(Pilot);
			ShowUnit(true);
			SetScreen(ExternalScreen);
		}
		TickRadio();
		return;
	}

	const EA9StoryPhase Phase = Story->GetPhase();
	const bool bActive = CVarGuide.GetValueOnGameThread() != 0 && Phase != EA9StoryPhase::Off && !Pilot->IsMenuLookActive();
	if (static_cast<uint8>(Phase) != LastPhase)
	{
		LastPhase = static_cast<uint8>(Phase);
		if (Phase == EA9StoryPhase::Boot || Phase == EA9StoryPhase::Off) { ResetRun(); }
	}
	if (!bActive)
	{
		SetTarget(EA9GuideTarget::None);
		ShowUnit(false);
		return;
	}

	EnsureUnit(Pilot);
	const UA9MissionProgram* Program = World->GetSubsystem<UA9MissionProgram>();
	if (Program && Program->IsPowerUpActive() && Phase == EA9StoryPhase::Orbit)
	{
		// Karanlık kabin: ünite kendi pilinden kısık beslenir; açılış listesini gösterir.
		FScreen P;
		BuildPowerUp(Pilot, P);
		ShowUnit(true);
		SetScreen(P);
		TickRadio();
		return;
	}
	const bool bPowered = C->GetSystemsComponent()->IsBusAPowered();
	ShowUnit(bPowered);
	if (!bPowered)
	{
		SetTarget(EA9GuideTarget::None);
		return;
	}

	FScreen S;
	TickSteps(Dt, Pilot, S);
	// Ünite de INSTRUMENT BACKLIGHT kadranını izler (0.6 = tam parlak; en kısıkta bile okunur).
	const float Lit = FMath::Clamp(0.3f + C->GetSystemsComponent()->GetState().BacklightLevel * 1.17f, 0.3f, 1.f);
	S.Mark = S.Color == ColRed ? A9Semiotic::Mark(EA9State::Critical) : (S.Color == ColAmber ? A9Semiotic::Mark(EA9State::Caution) : TEXT(""));
	// Göz ve kulak birlikte: yeni bir dikkat satırı tek tonla gelir (kritiğin sesi ana alarmdır). Aynı satır 8 saniyede bir kereden sık ötmez.
	const double Now = FPlatformTime::Seconds();
	if (S.Mark.Len() == 1 && ShownMark != S.Mark && Now - LastCautionTone > 8.0) { LastCautionTone = Now; A9Semiotic::Play(this, EA9Tone::Caution, 0.5f); }
	S.Color = FColor(static_cast<uint8>(S.Color.R * Lit), static_cast<uint8>(S.Color.G * Lit), static_cast<uint8>(S.Color.B * Lit));
	SetScreen(S);
	TickRadio();
	if (CVarPilot.GetValueOnGameThread() != 0) { TickTestPilot(Dt); }
	else if (Aether9CVars::IsSimpleMode()) { TickHelper(Dt); }
}

/** Easy Drive: yörünge freni, bilgisayar alarmı ve uyarı sesi oyuncudan beklenmez. */
void UA9LandingGuideSubsystem::TickHelper(float Dt)
{
	ASpacecraftActor* C = Craft.Get();
	if (Step == EA9GuideStep::OrbitBurn && StepTime > 6.f) { C->SetThrottleLever(C->GetThrottleLever() + 0.3f * Dt); }
	if (Step == EA9GuideStep::Alarm && StepTime > 5.f) { C->GetGuidanceComputer()->PressKey(EDSKYKey::Reset); C->GetCautionWarningComponent()->AcknowledgeMasterAlarm(); }
	if (Step != EA9GuideStep::Alarm && Step != EA9GuideStep::Result && StepTime > 3.f && C->GetCautionWarningComponent()->IsMasterAlarmActive()) { C->GetCautionWarningComponent()->AcknowledgeMasterAlarm(); }
}

void UA9LandingGuideSubsystem::BuildPowerUp(AAstronautPawn* Pilot, FScreen& Out)
{
	const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	const TArray<UA9MissionProgram::FPowerStep>& Steps = UA9MissionProgram::PowerSteps();
	const int32 I = FMath::Clamp(Program->GetPowerStep(), 0, Steps.Num() - 1);
	Out.Line1 = FString::Printf(TEXT("COLD COCKPIT   %d / %d   %s"), I + 1, Steps.Num(), Steps[I].Where);
	Out.Line2 = Steps[I].Title;
	const bool bLast = I == Steps.Num() - 1;
	const bool bPanel = Pilot->GetControlMode() == EAstronautControlMode::Panel;
	Out.Line3 = bLast ? (bLastInputPad ? TEXT("D-PAD RIGHT: PRO") : TEXT("ENTER: PRO"))
		: (bPanel ? (bLastInputPad ? TEXT("STICK: CHOOSE   A: USE") : TEXT("LOOK AT IT AND CLICK")) : (bLastInputPad ? TEXT("PRESS Y FOR PANEL MODE") : TEXT("PRESS TAB FOR PANEL MODE")));
	if (Aether9CVars::IsSimpleMode()) { Out.Line3 = bLast ? TEXT("E: READY TO FLY") : TEXT("E: SWITCH IT ON"); }
	Out.Color = ColAmber;
	// Yön: şalter bakış alanının neresinde?
	if (const ABaseCockpitSwitch* Sw = UA9MissionProgram::FindSwitch(Craft.Get(), Steps[I].SwitchId))
	{
		FVector O, E;
		Sw->GetActorBounds(false, O, E);
		float Y = 0.f, P = 0.f;
		if (Pilot->GetHeadAnglesTo(O, Y, P))
		{
			const FVector2D H = Pilot->GetHeadAngles();
			const double DY = Y - H.X, DP = P - H.Y;
			if (FMath::Abs(DY) > 14.0) { Out.Arrow = DY > 0.0 ? TEXT("> > >") : TEXT("< < <"); if (!bPanel && !bLast && !Aether9CVars::IsSimpleMode()) { Out.Line3 += DY > 0.0 ? TEXT("   LOOK RIGHT") : TEXT("   LOOK LEFT"); } }
			else if (FMath::Abs(DP) > 12.0) { Out.Arrow = DP > 0.0 ? TEXT("^") : TEXT("v"); if (!bPanel && !bLast && !Aether9CVars::IsSimpleMode()) { Out.Line3 += DP > 0.0 ? TEXT("   LOOK UP") : TEXT("   LOOK DOWN"); } }
		}
	}
	if (TargetSwitch != FName(Steps[I].SwitchId))
	{
		SetTarget(EA9GuideTarget::None);
		TargetSwitch = Steps[I].SwitchId;
		if (CVarPilot.GetValueOnGameThread() == 0) { StepTime = 0.f; }
	}
	SetTarget(EA9GuideTarget::Switch);
	// Test pilotu şalteri oyuncunun yaptığı gibi basarak çevirir.
	// Easy Drive: 30 sn dokunulmazsa Houston uzaktan çevirir.
	if ((CVarPilot.GetValueOnGameThread() != 0 && StepTime > 1.5f) || (Aether9CVars::IsSimpleMode() && StepTime > 30.f))
	{
		StepTime = 0.f;
		if (bLast) { Craft->GetGuidanceComputer()->PressKey(EDSKYKey::Proceed); }
		else if (ABaseCockpitSwitch* Sw = UA9MissionProgram::FindSwitch(Craft.Get(), Steps[I].SwitchId)) { Sw->SetPosition(I == 2 ? 6 : 1); }
	}
	StepTime += FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);
}

void UA9LandingGuideSubsystem::TickSteps(float Dt, AAstronautPawn* Pilot, FScreen& Out)
{
	ASpacecraftActor* C = Craft.Get();
	const UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>();
	const UGuidanceComputerComponent* GC = C->GetGuidanceComputer();
	const FSpacecraftTelemetry& T = C->GetTelemetryComponent()->GetTelemetry();
	const EA9StoryPhase Phase = Story->GetPhase();
	const int32 Prog = GC->GetProgram();

	EA9GuideStep New = EA9GuideStep::None;
	switch (Phase)
	{
	case EA9StoryPhase::Orbit:
	case EA9StoryPhase::Deorbit:
		New = EA9GuideStep::OrbitBurn;
		break;
	case EA9StoryPhase::Outcome:
		New = EA9GuideStep::Result;
		break;
	case EA9StoryPhase::Descent:
	case EA9StoryPhase::Crisis:
	case EA9StoryPhase::Recovery:
		if (Story->IsFuelExhausted())           { New = EA9GuideStep::FuelOut; }
		else if (GC->IsProgramAlarmActive())    { New = EA9GuideStep::Alarm; }
		else if (Prog == 66)                    { New = EA9GuideStep::Final; }
		else if (Prog == 64)                    { New = EA9GuideStep::Approach; }
		else                                    { New = EA9GuideStep::Braking; }
		break;
	default:
		break;   // uyanış, geri dönüş ve yeniden başlatmada ekran boş kalır
	}

	if (New != Step)
	{
		Step = New;
		StepTime = 0.f;
		Advice = PendingAdvice = Adv_Hold;
		PendingTime = 0.f;
		AdviceTime = 0.f;
		switch (Step)
		{
		case EA9GuideStep::OrbitBurn: Say(TEXT("OrbitGo")); break;
		case EA9GuideStep::Braking:   Say(TEXT("P63")); break;
		case EA9GuideStep::Approach:  Say(TEXT("P64")); break;
		case EA9GuideStep::Final:     Say(TEXT("P66")); break;
		case EA9GuideStep::FuelOut:   Say(TEXT("FuelOut"), -1.f, true); break;
		case EA9GuideStep::Result:
		{
			const EA9LandingVerdict V = Story->GetVerdict();
			StopRadio();
			if (V != EA9LandingVerdict::Failed) { Say(TEXT("Contact")); }
			Say(V == EA9LandingVerdict::Soft ? TEXT("Soft") : (V == EA9LandingVerdict::Hard ? TEXT("Hard") : TEXT("Crash")));
			RadioBusyUntil = Clock + (V == EA9LandingVerdict::Failed ? 3.f : 0.4f);
			break;
		}
		default: break;
		}
	}
	StepTime += Dt;

	const bool bPad = bLastInputPad;
	switch (Step)
	{
	case EA9GuideStep::OrbitBurn:
	{
		const float Prg = Story->GetOrbitProgress();
		Out.Line1 = TEXT("STEP 1/4   LEAVE ORBIT");
		if (C->GetThrottleLever() < 0.9f)
		{
			Out.Line2 = bPad ? TEXT("HOLD RT: FULL THROTTLE") : TEXT("HOLD SHIFT: FULL THROTTLE");
			SetTarget(EA9GuideTarget::Throttle);
		}
		else
		{
			Out.Line2 = TEXT("BURNING - KEEP IT THERE");
			SetTarget(EA9GuideTarget::None);
		}
		Out.Line3 = FString::Printf(TEXT("BURN %d %%   ALT %d M"), FMath::RoundToInt(Prg * 100.f), FMath::RoundToInt(T.TrueAltitude / 100.f) * 100);
		if (Prg > 0.5f) { Say(TEXT("OrbitHalf")); }
		break;
	}

	case EA9GuideStep::Alarm:
		Out.Line1 = TEXT("PROGRAM ALARM   1202");
		Out.Line2 = bPad ? TEXT("D-PAD LEFT: PRESS RSET") : TEXT("R KEY: PRESS RSET");
		Out.Line3 = TEXT("COMPUTER OVERLOAD - WE ARE STILL GO");
		Out.Color = ColAmber;
		SetTarget(EA9GuideTarget::DskyReset);
		if (Phase == EA9StoryPhase::Recovery) { Say(TEXT("Alarm")); }
		break;

	case EA9GuideStep::Braking:
	case EA9GuideStep::Approach:
		Out.Line1 = Step == EA9GuideStep::Braking ? TEXT("STEP 2/4   BRAKING   P63") : TEXT("STEP 3/4   APPROACH   P64");
		BuildFlightAdvice(Dt, T, GetProfileSinkRate(T.TrueAltitude), false, Out);
		TickCalls(T, C->GetSystemsComponent()->GetState().FuelSecondsRemaining);
		break;

	case EA9GuideStep::Final:
		Out.Line1 = TEXT("STEP 4/4   LANDING   P66");
		if (GC->IsEngineStopLatched())
		{
			Out.Line2 = TEXT("CONTACT LIGHT - ENGINE STOP");
			Out.Line3 = TEXT("HANDS OFF");
			SetTarget(EA9GuideTarget::None);
			break;
		}
		TickEasyFinal(T.TrueAltitude);
		BuildFlightAdvice(Dt, T, GC->GetTargetSinkRate(), GC->HasThrottleAuthority(), Out);
		if (!Aether9CVars::IsEasyMode() && T.TrueAltitude < 45.f && GC->HasThrottleAuthority() && GC->GetTargetSinkRate() < -1.6f)
		{
			Out.Line2 = bPad ? TEXT("RT: SLOW TO 1.5 M/S") : TEXT("SHIFT: SLOW TO 1.5 M/S");
			SetTarget(EA9GuideTarget::Throttle);
		}
		TickCalls(T, C->GetSystemsComponent()->GetState().FuelSecondsRemaining);
		break;

	case EA9GuideStep::FuelOut:
		Out.Line1 = TEXT("DESCENT FUEL   0 %");
		Out.Line2 = TEXT("TANKS DRY - KEEP HER LEVEL");
		Out.Line3 = FString::Printf(TEXT("ALT %d M   DOWN %.1f M/S"), FMath::RoundToInt(FMath::Max(T.TrueAltitude, 0.f)), FMath::Max(-T.VerticalSpeed, 0.f));
		Out.Color = ColRed;
		SetTarget(EA9GuideTarget::Stick);
		break;

	case EA9GuideStep::Result:
		BuildResult(Out);
		SetTarget(StepTime > 3.f ? EA9GuideTarget::DskyProceed : EA9GuideTarget::None);
		break;

	default:
		SetTarget(EA9GuideTarget::None);
		break;
	}

	if (Aether9CVars::IsSimpleMode() && CVarPilot.GetValueOnGameThread() == 0)
	{
		// Bilgisayar uçuruyor: gaz ve kayma talimatı verilmez.
		if (Step == EA9GuideStep::Braking || Step == EA9GuideStep::Approach || (Step == EA9GuideStep::Final && !GC->IsEngineStopLatched())) { Out.Line2 = TEXT("ADA IS FLYING"); Out.Color = ColGreen; }
		else if (Step == EA9GuideStep::OrbitBurn) { Out.Line2 = StepTime < 6.f ? TEXT("ADA WILL START THE ENGINE") : TEXT("ADA IS BRAKING"); }
		else if (Step == EA9GuideStep::Alarm) { Out.Line2 = TEXT("ADA WILL CLEAR IT"); }
		if (Step != EA9GuideStep::Result && Step != EA9GuideStep::FuelOut) { Out.Arrow.Reset(); SetTarget(EA9GuideTarget::None); return; }
	}

	// 1202 silindi ama MASTER ALARM hâlâ çalıyorsa nasıl susturulacağını söyle.
	const bool bFlying = Step == EA9GuideStep::Braking || Step == EA9GuideStep::Approach || Step == EA9GuideStep::Final;
	if (bFlying && C->GetCautionWarningComponent()->IsMasterAlarmActive())
	{
		Out.Line3 = bPad ? TEXT("A BUTTON: SILENCE MASTER ALARM") : TEXT("R KEY: SILENCE MASTER ALARM");
	}
}

void UA9LandingGuideSubsystem::TickTestPilot(float Dt)
{
	ASpacecraftActor* C = Craft.Get();
	UGuidanceComputerComponent* GC = C->GetGuidanceComputer();
	const float Lever = C->GetThrottleLever();
	if (APlayerController* StickPC = GetWorld()->GetFirstPlayerController())
	{
		if (AAstronautPawn* P = Cast<AAstronautPawn>(StickPC->GetPawn()))
		{
			// İşaretli inişte rehberin yön önerisini çubukla uygular.
			FVector2D Stick = FVector2D::ZeroVector;
			const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
			const bool bSteer = Program && Program->HasPad() && (Step == EA9GuideStep::Braking || Step == EA9GuideStep::Approach || Step == EA9GuideStep::Final);
			if (bSteer && Advice >= Adv_Right) { Stick = Advice == Adv_Right ? FVector2D(0.6, 0) : (Advice == Adv_Left ? FVector2D(-0.6, 0) : (Advice == Adv_Fwd ? FVector2D(0, 0.6) : FVector2D(0, -0.6))); }
			if (CVarPilot.GetValueOnGameThread() == 3)
			{
				// Flight director'ı uçar: halkayı haça getirir (güdümün doğruluk testi).
				const UA9NavigationSubsystem* Nav = GetWorld()->GetSubsystem<UA9NavigationSubsystem>();
				Stick = Nav && Nav->GetState().bDirector ? (Nav->GetState().Director / 9.0).GetClampedToMaxSize(1.0) : FVector2D::ZeroVector;
			}
			P->SetTestAttitude(Stick);
		}
	}

	// Kanıt: her adımdan (3 sn sonra) bir ekran görüntüsü.
	if (StepTime > 3.f && StepTime - Dt <= 3.f)
	{
		static const TCHAR* Names[] = { TEXT("0_bos"), TEXT("1_yorunge"), TEXT("2_frenleme"), TEXT("3_alarm"), TEXT("4_yaklasma"), TEXT("5_son_inis"), TEXT("6_yakit"), TEXT("7_sonuc") };
		if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
		{
			PC->ConsoleCommand(FString::Printf(TEXT("HighResShot 1600x900 filename=A9R_%s"), Names[static_cast<int32>(Step)]));
		}
	}
	const FSpacecraftTelemetry& T = C->GetTelemetryComponent()->GetTelemetry();
	PilotLogTime += Dt;
	if (PilotLogTime > 5.f)
	{
		PilotLogTime = 0.f;
		UE_LOG(LogA9Guide, Display, TEXT("[A9] Ucus: adim %d | P%02d | irtifa %.0f | dusey %.2f | yatay %.2f | egim %.1f | kol %.2f | yakit %.0f"),
			static_cast<int32>(Step), GC->GetProgram(), T.TrueAltitude, T.VerticalSpeed, T.HorizontalSpeed, T.TiltDeg, Lever, C->GetSystemsComponent()->GetState().MainFuelKg);
	}
	if (Step == EA9GuideStep::Result) { bPilotSawResult = true; }
	else if (bPilotSawResult && Step == EA9GuideStep::Braking && StepTime > 4.f && CVarPilot.GetValueOnGameThread() == 2)
	{
		UE_LOG(LogA9Guide, Display, TEXT("[A9] TEST TAMAM: sonuctan sonra yeni tur basladi"));
		FPlatformMisc::RequestExit(false);
	}

	if (Step != EA9GuideStep::Alarm && Step != EA9GuideStep::Result && C->GetCautionWarningComponent()->IsMasterAlarmActive() && StepTime > 2.f)
	{
		UE_LOG(LogA9Guide, Display, TEXT("[A9] Test pilotu MASTER ALARM susturdu: yakıt %d, RCS %d, kalan %.0f sn"), C->GetCautionWarningComponent()->IsWarningActive(Aether9Warnings::LowFuel) ? 1 : 0,
			C->GetCautionWarningComponent()->IsWarningActive(Aether9Warnings::RCSPressLow) ? 1 : 0, C->GetSystemsComponent()->GetState().FuelSecondsRemaining);
		C->GetCautionWarningComponent()->AcknowledgeMasterAlarm();
	}

	switch (Step)
	{
	case EA9GuideStep::OrbitBurn:
		C->SetThrottleLever(Lever + 0.4f * Dt);
		break;
	case EA9GuideStep::Alarm:
		if (StepTime > 2.f)
		{
			GC->PressKey(EDSKYKey::Reset);
			C->GetCautionWarningComponent()->AcknowledgeMasterAlarm();
		}
		break;
	case EA9GuideStep::Braking:
	case EA9GuideStep::Approach:
		if (Advice == Adv_Up)        { C->SetThrottleLever(Lever + 0.4f * Dt); }
		else if (Advice == Adv_Down) { C->SetThrottleLever(Lever - 0.4f * Dt); }
		break;
	case EA9GuideStep::Final:
		if (!Aether9CVars::IsEasyMode() && T.TrueAltitude < 40.f && GC->GetTargetSinkRate() < -1.5f) { GC->NudgeTargetSinkRate(0.6f * Dt); }
		break;
	case EA9GuideStep::Result:
		if (StepTime > 12.f) { GC->PressKey(EDSKYKey::Proceed); }
		break;
	default:
		break;
	}
}

void UA9LandingGuideSubsystem::BuildFlightAdvice(float Dt, const FSpacecraftTelemetry& T, float TargetVS, bool bAuto, FScreen& Out)
{
	const float VS = T.VerticalSpeed;
	const float Want = FMath::Max(-TargetVS, 0.5f);
	const float Sink = -VS;
	const bool bPad = bLastInputPad;

	// Yatay hata: normalde kaymanın kendisi; iniş işaretleri varsa hedefe götüren hıza göre sapma.
	float PadF = 0.f, PadR = 0.f, PadD = 0.f;
	const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	const bool bPad2 = Program && Program->GetPadOffset(PadF, PadR, PadD);
	const float WantF = bPad2 ? FMath::Clamp(PadF / 9.f, -5.f, 5.f) : 0.f;
	const float WantL = bPad2 ? FMath::Clamp(PadR / 9.f, -5.f, 5.f) : 0.f;
	const float ErrF = T.ForwardDrift - WantF;
	const float ErrL = T.LateralDrift - WantL;

	// Öncelik: gaz artır (hız tehlikesi) > yatay kayma (alçakta) > gaz azalt
	int32 A = Adv_Hold;
	const float FastLimit = Want * 1.25f + 1.f;
	const bool bTooFast = !bAuto && Sink > FastLimit;

	// Gereken gaz kolu: askı itkisi + hız hatasının payı. "Artır/azalt" yerine hedef yüzde söylenir; salınım olmaz.
	const float Lever = Craft->GetThrottleLever();
	float WantLever = Lever;
	if (const USpacecraftFlightComponent* F = Craft->GetFlightComponent(); F && !bAuto)
	{
		const float Gravity = F->GetGravityAccel() * 0.01f;
		const float MaxAccel = F->GetMaxMainThrustN() * FMath::Max(F->GetThrustScale(), 0.1f) / FMath::Max(F->GetCurrentMass(), 1.f);
		const float Thrust = Gravity / FMath::Max(MaxAccel, 0.1f) + 0.07f * (TargetVS - VS);
		WantLever = FMath::Clamp((Thrust - 0.1f) / 0.9f, 0.f, 1.f);   // motorun en düşük gazı %10
	}
	const int32 WantPct = FMath::RoundToInt(WantLever * 20.f) * 5;   // %5 adım: yazı sürekli değişmesin
	const float LeverBand = (Advice == Adv_Up || Advice == Adv_Down) ? 0.04f : 0.10f;
	if (!bAuto && Lever < WantLever - LeverBand)
	{
		A = Adv_Up;
	}
	else if (!bAuto && Sink < Want * 0.35f && Lever > WantLever + 0.03f)
	{
		A = Adv_Down;   // neredeyse asılı ya da yükseliyor: önce gaz, sonra yatay düzeltme (yakıt boşa gitmesin)
	}
	else if (T.TrueAltitude < (bPad2 ? 700.f : 300.f) && FMath::Sqrt(ErrF * ErrF + ErrL * ErrL) > (Advice >= Adv_Right ? 0.7f : 1.3f))
	{
		if (FMath::Abs(ErrL) > FMath::Abs(ErrF)) { A = ErrL > 0.f ? Adv_Left : Adv_Right; }
		else                                     { A = ErrF > 0.f ? Adv_Back : Adv_Fwd; }
	}
	else if (!bAuto && Lever > WantLever + LeverBand)
	{
		A = Adv_Down;
	}

	// Titremesin: yeni öneri 0.5 sn sürmeli; "tamam" hemen görünür.
	if (A == Advice) { PendingAdvice = A; PendingTime = 0.f; }
	else if (A != PendingAdvice) { PendingAdvice = A; PendingTime = 0.f; }
	else
	{
		PendingTime += Dt;
		if (PendingTime > (A == Adv_Hold ? 0.15f : 0.5f)) { Advice = A; AdviceTime = 0.f; PendingTime = 0.f; }
	}
	AdviceTime += Dt;

	switch (Advice)
	{
	case Adv_Up:
		Out.Line2 = FString::Printf(TEXT("%s: THROTTLE UP TO %d %%"), bPad ? TEXT("RT") : TEXT("SHIFT"), FMath::Max(WantPct, 5));
		if (bTooFast) { Out.Color = ColAmber; }
		SetTarget(EA9GuideTarget::Throttle);
		if (bTooFast && AdviceTime > 2.f) { Say(TEXT("Fast"), 14.f); }
		break;
	case Adv_Down:
		Out.Line2 = WantPct > 0
			? FString::Printf(TEXT("%s: THROTTLE DOWN TO %d %%"), bPad ? TEXT("LT") : TEXT("CTRL"), WantPct)
			: FString(bPad ? TEXT("LT: THROTTLE DOWN TO IDLE") : TEXT("CTRL: THROTTLE DOWN TO IDLE"));
		SetTarget(EA9GuideTarget::Throttle);
		if (Sink < Want * 0.5f && AdviceTime > 3.f) { Say(TEXT("Slow"), 20.f); }
		break;
	case Adv_Left:
	case Adv_Right:
	case Adv_Fwd:
	case Adv_Back:
	{
		static const TCHAR* PadText[] = { TEXT("DRIFTING LEFT - STICK RIGHT"), TEXT("DRIFTING RIGHT - STICK LEFT"), TEXT("DRIFTING BACK - STICK FORWARD"), TEXT("DRIFTING FORWARD - STICK BACK") };
		static const TCHAR* KeyText[] = { TEXT("DRIFTING LEFT - HOLD D"), TEXT("DRIFTING RIGHT - HOLD A"), TEXT("DRIFTING BACK - HOLD W"), TEXT("DRIFTING FORWARD - HOLD S") };
		static const TCHAR* GoPad[] = { TEXT("BEACONS RIGHT - STICK RIGHT"), TEXT("BEACONS LEFT - STICK LEFT"), TEXT("BEACONS AHEAD - STICK FORWARD"), TEXT("EASE OFF - STICK BACK") };
		static const TCHAR* GoKey[] = { TEXT("BEACONS RIGHT - HOLD D"), TEXT("BEACONS LEFT - HOLD A"), TEXT("BEACONS AHEAD - HOLD W"), TEXT("EASE OFF - HOLD S") };
		static const TCHAR* Arrows[] = { TEXT("> > >"), TEXT("< < <"), TEXT("^"), TEXT("v") };
		Out.Line2 = (bPad2 ? (bPad ? GoPad : GoKey) : (bPad ? PadText : KeyText))[Advice - Adv_Right];
		Out.Arrow = Arrows[Advice - Adv_Right];
		Out.Color = ColAmber;
		SetTarget(EA9GuideTarget::Stick);
		if (AdviceTime > 2.f && !bPad2) { Say(TEXT("Drift"), 18.f); }
		break;
	}
	default:
		Out.Line2 = bAuto ? TEXT("COMPUTER HAS THROTTLE - STAY LEVEL") : TEXT("ON PROFILE - HOLD THIS RATE");
		SetTarget(EA9GuideTarget::None);
		break;
	}
	const UGuidanceComputerComponent* Agc = Craft->GetGuidanceComputer();
	// Radar kilidi yoksa ünite de bilgisayarın tahminini gösterir: gerçek irtifa sızdırılmaz.
	const bool bEst = !T.bRadarLock && T.TrueAltitude < 650.f && Agc;
	const int32 AltM = FMath::RoundToInt(FMath::Max(bEst ? Agc->GetAgcAltitude() : T.TrueAltitude, 0.f));
	if (bPad2) { Out.Line1 = FString::Printf(TEXT("BEACONS %.0f M   %s %.0f   %s %.0f"), PadD, PadF >= 0.f ? TEXT("AHEAD") : TEXT("BEHIND"), FMath::Abs(PadF), PadR >= 0.f ? TEXT("RIGHT") : TEXT("LEFT"), FMath::Abs(PadR)); }
	if (bEst) { Out.Line1 = TEXT("RADAR LOST - ALTITUDE ESTIMATED"); }
	Out.Line3 = T.TrueAltitude < 300.f
		? FString::Printf(TEXT("ALT %d M   DOWN %.1f   DRIFT %.1f M/S"), AltM, FMath::Max(Sink, 0.f), T.HorizontalSpeed)
		: FString::Printf(TEXT("ALT %d M   DOWN %.0f M/S   THROTTLE %d %%"), AltM, FMath::Max(Sink, 0.f), FMath::RoundToInt(Lever * 100.f));
}

void UA9LandingGuideSubsystem::TickEasyFinal(float AltitudeM)
{
	// Kolay mod: P66 hedef alçalma hızı irtifa bantlarında bir kez ayarlanır; pilot tetiklerle yine değiştirebilir.
	if (!Aether9CVars::IsEasyMode())
	{
		// Gerçek modda bilgisayar yüksekte 1 m/s'ye takılıp dakikalarca süzülmesin: devirde bir kez 3 m/s istenir, gerisi pilotun.
		if (FinalBand < 0)
		{
			FinalBand = 2;
			UGuidanceComputerComponent* Computer = Craft->GetGuidanceComputer();
			if (AltitudeM > 50.f && Computer->GetTargetSinkRate() > -3.f) { Computer->NudgeTargetSinkRate(-3.f - Computer->GetTargetSinkRate()); }
		}
		return;
	}
	const int32 Band = AltitudeM > 60.f ? 0 : (AltitudeM > 20.f ? 1 : 2);
	if (Band <= FinalBand)
	{
		return;
	}
	FinalBand = Band;
	static const float Rates[3] = { -4.f, -2.5f, -1.2f };
	UGuidanceComputerComponent* GC = Craft->GetGuidanceComputer();
	GC->NudgeTargetSinkRate(Rates[Band] - GC->GetTargetSinkRate() + (Rates[Band] > GC->GetTargetSinkRate() ? 0.01f : -0.01f));
}

void UA9LandingGuideSubsystem::TickCalls(const FSpacecraftTelemetry& T, float FuelSeconds)
{
	const float Alt = T.TrueAltitude;
	if (Alt > 0.f && T.VerticalSpeed < 0.f)
	{
		if (Alt < 100.f && Alt > 60.f) { Say(TEXT("Alt100")); }
		if (Alt < 50.f && Alt > 30.f)  { Say(TEXT("Alt50")); }
		if (Alt < 20.f && Alt > 8.f)   { Say(TEXT("Alt20")); }
	}
	if (FuelSeconds < 60.f && FuelSeconds > 40.f) { Say(TEXT("Fuel60")); }
	if (FuelSeconds < 30.f && FuelSeconds > 5.f)  { Say(TEXT("Fuel30")); }
}

void UA9LandingGuideSubsystem::BuildResult(FScreen& Out)
{
	const UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>();
	const TArray<float> R = Story->GetTouchdownReport();
	const EA9LandingVerdict V = Story->GetVerdict();
	const FString Retry = bLastInputPad ? TEXT("D-PAD RIGHT (PRO): FLY AGAIN") : TEXT("ENTER (PRO): FLY AGAIN");
	const float VS = FMath::Abs(R[0]);

	FString Why;
	switch (Story->GetVerdictReason())
	{
	case EA9LandingReason::SinkRate: Why = FString::Printf(TEXT("TOUCHED DOWN AT %.1f M/S - LIMIT %.0f"), VS, V == EA9LandingVerdict::Failed ? 5.f : 3.f); break;
	case EA9LandingReason::Drift:    Why = FString::Printf(TEXT("DRIFTING %.1f M/S - LIMIT %.1f"), R[1], V == EA9LandingVerdict::Failed ? 3.5f : 1.5f); break;
	case EA9LandingReason::Tilt:     Why = FString::Printf(TEXT("TILTED %.0f DEG - LIMIT %d"), R[2], V == EA9LandingVerdict::Failed ? 25 : 12); break;
	case EA9LandingReason::FuelOut:  Why = TEXT("DESCENT FUEL EXHAUSTED"); break;
	case EA9LandingReason::TipOver:  Why = TEXT("LANDER TIPPED OVER ON THE SLOPE"); break;
	default:                         Why = FString::Printf(TEXT("DOWN %.1f M/S   DRIFT %.1f   FUEL %d %%"), VS, R[1], FMath::RoundToInt(R[3] * 100.f)); break;
	}

	switch (V)
	{
	case EA9LandingVerdict::Soft: Out.Line2 = TEXT("MISSION SUCCESS"); Out.Color = ColGreen; break;
	case EA9LandingVerdict::Hard: Out.Line2 = TEXT("HARD LANDING - CREW SAFE"); Out.Color = ColAmber; break;
	default:                      Out.Line2 = TEXT("MISSION FAILED"); Out.Color = ColRed; break;
	}
	Out.Line1 = Why;
	const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	if (Program && V != EA9LandingVerdict::Failed && Program->GetActive())
	{
		const FString Grade = Program->GetResultText();
		if (Program->HasPad() && Grade.IsEmpty()) { Out.Line2 = TEXT("DOWN SAFE - TOO FAR FROM THE BEACONS"); Out.Color = ColAmber; }
		else if (V == EA9LandingVerdict::Soft && !Grade.IsEmpty()) { Out.Line2 += TEXT(" - ") + Grade; }
	}
	const bool bHome = Program && Program->WillContinueHome();
	Out.Line3 = StepTime <= 3.f ? FString() : (bHome ? FString(bLastInputPad ? TEXT("D-PAD RIGHT (PRO): TAKE THE CREW HOME") : TEXT("ENTER (PRO): TAKE THE CREW HOME")) : Retry);
}

// ---------------------------------------------------------------------------
// Klavye kısayolları: R = RSET, Enter = PRO (tuş kokpitte fiziksel basılır)
// ---------------------------------------------------------------------------

void UA9LandingGuideSubsystem::TickKeyboard(AAstronautPawn* Pilot)
{
	APlayerController* PC = Cast<APlayerController>(Pilot->GetController());
	if (!PC) { return; }

	if (PC->WasInputKeyJustPressed(EKeys::AnyKey))
	{
		static const FKey PadKeys[] = { EKeys::Gamepad_RightTrigger, EKeys::Gamepad_LeftTrigger, EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_DPad_Left,
			EKeys::Gamepad_DPad_Right, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder };
		static const FKey KbKeys[] = { EKeys::LeftShift, EKeys::LeftControl, EKeys::W, EKeys::A, EKeys::S, EKeys::D, EKeys::Q, EKeys::E, EKeys::R, EKeys::Enter, EKeys::SpaceBar, EKeys::Tab, EKeys::LeftMouseButton };
		for (const FKey& K : PadKeys) { if (PC->IsInputKeyDown(K)) { bLastInputPad = true; } }
		for (const FKey& K : KbKeys)  { if (PC->IsInputKeyDown(K)) { bLastInputPad = false; } }
	}

	if (ABaseCockpitSwitch* Held = HeldKey.Get())
	{
		HeldKeyTime -= FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);
		if (HeldKeyTime <= 0.f)
		{
			IInteractableInterface::Execute_OnInteractReleased(Held, Pilot);
			HeldKey.Reset();
		}
		return;
	}
	if (Pilot->IsMenuLookActive() || Step == EA9GuideStep::None)
	{
		return;
	}
	if (PC->WasInputKeyJustPressed(EKeys::R) && Craft.IsValid())
	{
		Craft->GetCautionWarningComponent()->AcknowledgeMasterAlarm();
	}
	const TCHAR* Id = PC->WasInputKeyJustPressed(EKeys::R) ? TEXT("DSKY_RSET") : (PC->WasInputKeyJustPressed(EKeys::Enter) ? TEXT("DSKY_PRO") : nullptr);
	if (ABaseCockpitSwitch* Sw = Id && Craft.IsValid() ? Craft->FindSwitchById(Id) : nullptr)
	{
		IInteractableInterface::Execute_OnInteractPressed(Sw, Pilot);
		HeldKey = Sw;
		HeldKeyTime = 0.12f;
	}
}

FString UA9LandingGuideSubsystem::GetDebugState() const
{
	FString Log;
	for (const FName& N : SpokenLog) { Log += (Log.IsEmpty() ? TEXT("\"") : TEXT(",\"")) + N.ToString() + TEXT("\""); }
	return FString::Printf(TEXT("{\"adim\":%d,\"hedef\":%d,\"parlayan\":%d,\"unite\":%d,\"gorunur\":%d,\"satir\":[\"%s\",\"%s\",\"%s\"],\"telsiz\":[%s]}"),
		static_cast<int32>(Step), static_cast<int32>(Target), GlowMeshes.Num(), Unit.IsValid() ? 1 : 0, bUnitVisible ? 1 : 0,
		*ShownText[0], *ShownText[1], *ShownText[2], *Log);
}
