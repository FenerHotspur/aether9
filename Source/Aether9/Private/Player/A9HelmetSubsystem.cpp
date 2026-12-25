// A9HelmetSubsystem.cpp

#include "Player/A9HelmetSubsystem.h"

#include "Core/Aether9CVars.h"

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Environment/A9CabinSubsystem.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LivingMoon.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Player/AstronautPawn.h"
#include "Sound/SoundBase.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Helmet, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarHelmet(TEXT("a9.Kask"), 1, TEXT("Astronot kaskı: 0 = yok, 1 = takılı."));
	TAutoConsoleVariable<int32> CVarReflection(TEXT("a9.KaskYansima"), 1, TEXT("Vizör yansıması: 0 = yok, 1 = düşük, 2 = yüksek."));
	TAutoConsoleVariable<float> CVarEffects(TEXT("a9.KaskEtki"), 0.75f, TEXT("Vizör çizik / buğu / parlama yoğunluğu (0..1)."));

	const TCHAR* Root = TEXT("/Game/Aether9/VisualEvolution/");
	const TCHAR* RootNew = TEXT("/Game/Aether9/Immersion/");
	// Yansıma çekimi: önde ve arkada birer geniş açı kare (138 derece), pilotun başından.
	constexpr float CaptureFov = 138.f;
	constexpr int32 CaptureSize = 160;
	// Kask bu görüşe göre modellendi: yatay 85 derece, 16:9.
	constexpr float RefTanH = 0.9163f;
	constexpr float RefTanV = 0.5154f;
}

bool UA9HelmetSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9HelmetSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9HelmetSubsystem, STATGROUP_Tickables); }

bool UA9HelmetSubsystem::IsHelmetOn() { return CVarHelmet.GetValueOnGameThread() != 0; }
void UA9HelmetSubsystem::SetHelmetOn(bool bOn) { CVarHelmet->SetWithCurrentPriority(bOn ? 1 : 0); }

void UA9HelmetSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	double Best = -1.0;
	for (TActorIterator<ADirectionalLight> It(&InWorld); It; ++It)
	{
		const ULightComponent* L = It->GetLightComponent();
		if (L && L->IsVisible() && L->Intensity > Best) { Best = L->Intensity; SunDir = -L->GetForwardVector(); }
	}
}

void UA9HelmetSubsystem::Build(AAstronautPawn* Pilot)
{
	auto Load = [](const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%sMeshes/%s.%s"), RootNew, N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); };
	UStaticMesh* ShellMesh = Load(TEXT("SM_IM_KaskIci"));
	UStaticMesh* GlassMesh = Load(TEXT("SM_IM_Vizor"));
	bNew = ShellMesh && GlassMesh;
	if (!bNew)   // yeni varlıklar yoksa eski kask
	{
		ShellMesh = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%sMeshes/SM_VE_KaskIci.SM_VE_KaskIci"), Root), nullptr, LOAD_NoWarn | LOAD_Quiet);
		GlassMesh = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%sMeshes/SM_VE_Vizor.SM_VE_Vizor"), Root), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
	if (!ShellMesh || !GlassMesh)
	{
		bFailed = true;
		UE_LOG(LogA9Helmet, Warning, TEXT("[A9] Kask varlıkları yok; kask gösterilmeyecek"));
		return;
	}
	auto Make = [Pilot](UStaticMesh* M, const TCHAR* Name)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Pilot, Name);
		C->SetupAttachment(Pilot->GetViewCamera());
		C->SetStaticMesh(M);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(false);
		C->bReceivesDecals = false;
		C->SetMobility(EComponentMobility::Movable);
		C->SetVisibility(false);
		C->RegisterComponent();
		return C;
	};
	Shell = Make(ShellMesh, TEXT("A9KaskIci"));
	Glass = Make(GlassMesh, TEXT("A9Vizor"));
	Glass->SetTranslucentSortPriority(50);
	GlassMID = Glass->CreateDynamicMaterialInstance(0);
	if (bNew && !Capture)
	{
		for (int32 i = 0; i < 2; ++i)
		{
			Targets[i] = NewObject<UTextureRenderTarget2D>(this);
			Targets[i]->RenderTargetFormat = RTF_RGBA16f;
			Targets[i]->ClearColor = FLinearColor::Black;
			Targets[i]->bAutoGenerateMips = true;
			Targets[i]->AddressX = Targets[i]->AddressY = TA_Clamp;
			Targets[i]->InitAutoFormat(CaptureSize, CaptureSize);
			Targets[i]->UpdateResourceImmediate(true);
		}
	}
	if (bNew)
	{
		Capture = NewObject<USceneCaptureComponent2D>(Pilot, TEXT("A9VizorCekim"));
		Capture->SetupAttachment(Pilot->GetViewCamera());
		Capture->SetUsingAbsoluteRotation(true);
		Capture->bCaptureEveryFrame = false;
		Capture->bCaptureOnMovement = false;
		Capture->bAlwaysPersistRenderingState = false;
		Capture->CaptureSource = SCS_SceneColorHDR;
		Capture->FOVAngle = CaptureFov;
		Capture->LODDistanceFactor = 3.f;
		Capture->ShowFlags.SetPostProcessing(false);
		Capture->ShowFlags.SetAmbientOcclusion(false);
		Capture->ShowFlags.SetScreenSpaceReflections(false);
		Capture->ShowFlags.SetFog(false);
		Capture->ShowFlags.SetBloom(false);
		Capture->ShowFlags.SetMotionBlur(false);
		Capture->ShowFlags.SetTemporalAA(false);
		Capture->ShowFlags.SetAntiAliasing(false);
		Capture->ShowFlags.SetDecals(false);
		Capture->RegisterComponent();
		Capture->HideComponent(Shell);
		Capture->HideComponent(Glass);
		NextCapture = 0;
		CaptureWait = 0.f;
		if (GlassMID)
		{
			GlassMID->SetTextureParameterValue(TEXT("CekimOn"), Targets[0]);
			GlassMID->SetTextureParameterValue(TEXT("CekimArka"), Targets[1]);
			GlassMID->SetScalarParameterValue(TEXT("CekimTan"), FMath::Tan(FMath::DegreesToRadians(CaptureFov * 0.5f)));
		}
	}
	Owner = Pilot;
	LastHead = Pilot->GetHeadAngles();
	UE_LOG(LogA9Helmet, Display, TEXT("[A9] Kask kuruldu: kabuk %d üçgen, cam %d üçgen, malzeme %d"), ShellMesh->GetNumTriangles(0), GlassMesh->GetNumTriangles(0), GlassMID ? 1 : 0);
}

void UA9HelmetSubsystem::TickReflection(AAstronautPawn* Pilot, float Dt, int32 Quality)
{
	UA9CabinSubsystem* Cabin = GetWorld()->GetSubsystem<UA9CabinSubsystem>();
	const FQuat Frame = Cabin ? Cabin->GetFrame().GetRotation() : FQuat::Identity;
	// Çekim araçla birlikte döner: kokpit yansıması yerinde kalır. Dışarısı birkaç saniyede bir yenilenir.
	CaptureWait -= Dt;
	SmoothDt = FMath::FInterpTo(SmoothDt, Dt, Dt, 1.f);
	if (Capture && CaptureWait <= 0.f)
	{
		const int32 i = NextCapture;
		LocalAxes[i] = FRotator(-8.f, i == 0 ? 0.f : 180.f, 0.f).Quaternion();
		Capture->SetWorldRotation(Frame * LocalAxes[i]);
		Capture->TextureTarget = Targets[i];
		Capture->CaptureSceneDeferred();
		NextCapture = 1 - i;
		++Captures;
		CaptureWait = Captures < 4 ? 0.25f : (Quality == 2 ? 0.7f : (SmoothDt > 0.0175f ? 6.f : 2.5f));   // kart zorlanırken daha seyrek
	}
	static const FName Names[2][3] = { { TEXT("OnF"), TEXT("OnR"), TEXT("OnU") }, { TEXT("ArkaF"), TEXT("ArkaR"), TEXT("ArkaU") } };
	for (int32 i = 0; i < 2; ++i)
	{
		const FQuat Q = Frame * LocalAxes[i];
		const FVector A[3] = { Q.GetForwardVector(), Q.GetRightVector(), Q.GetUpVector() };
		for (int32 k = 0; k < 3; ++k) { GlassMID->SetVectorParameterValue(Names[i][k], FLinearColor(static_cast<float>(A[k].X), static_cast<float>(A[k].Y), static_cast<float>(A[k].Z), 0.f)); }
	}
	// Güneş vizöre yalnız pencerelerden birinden geçerek ulaşır.
	const FVector ToSun = Cabin ? Cabin->GetSunDirection() : SunDir;
	const float Want = Cabin && Cabin->SunReaches(Pilot->GetViewCamera()->GetComponentLocation()) ? 1.f : 0.f;
	SunOnVisor = FMath::FInterpTo(SunOnVisor, Want, Dt, 6.f);
	GlassMID->SetVectorParameterValue(TEXT("GunesYon"), FLinearColor(static_cast<float>(ToSun.X), static_cast<float>(ToSun.Y), static_cast<float>(ToSun.Z), 0.f));
	GlassMID->SetScalarParameterValue(TEXT("GunesVar"), SunOnVisor);
	if (Cabin) { Cabin->SetReflection(GlassMID); }
}

void UA9HelmetSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World && World->HasBegunPlay() ? World->GetFirstPlayerController() : nullptr;
	AAstronautPawn* Pilot = PC ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr;
	if (!Pilot || !Pilot->GetViewCamera() || bFailed) { return; }

	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	const bool bMenu = Pilot->IsMenuLookActive() || (Menu && Menu->IsMenuOpen());
	// Kask tuşu yalnız kabindedir: dışarıda H korna, sol çubuğa basmak koşmadır.
	if (!bMenu && PC->GetPawn() && PC->GetPawn()->InputEnabled() && (PC->WasInputKeyJustPressed(EKeys::H) || (!Aether9CVars::IsSimpleMode() && PC->WasInputKeyJustPressed(EKeys::Gamepad_LeftThumbstick))))
	{
		SetHelmetOn(!IsHelmetOn());
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_KapakKapa.SW_A9_KapakKapa"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, 0.45f, IsHelmetOn() ? 0.8f : 1.05f); }
		if (UA9MenuSubsystem* M = World->GetSubsystem<UA9MenuSubsystem>()) { M->SaveGameplaySettings(); }
	}

	const bool bWant = IsHelmetOn() && !bMenu && PC->GetViewTarget() == Pilot;
	if (bWant && (!Shell || Owner.Get() != Pilot)) { Build(Pilot); }
	if (!Shell || !Glass) { return; }
	if (bWant != bShown)
	{
		bShown = bWant;
		Shell->SetVisibility(bWant);
		Glass->SetVisibility(bWant);
	}
	if (!bWant) { return; }

	const float Dt = FMath::Min(DeltaTime, 0.05f);
	// Çerçeve temel görüş açısına ve ekran oranına oturur; yakınlaştırmada (dar FOV) kadrajdan çıkar.
	FVector2D View(1920.0, 1080.0);
	if (UGameViewportClient* V = World->GetGameViewport()) { V->GetViewportSize(View); }
	const float TanH = FMath::Tan(FMath::DegreesToRadians(Pilot->GetDefaultFOV() * 0.5f));
	const float TanV = TanH * static_cast<float>(View.Y / FMath::Max(View.X, 1.0));
	const FVector Scale(1.0, TanH / RefTanH, TanV / RefTanV);

	// Kask giysiye bağlıdır, baş içinde döner: yana ve aşağı bakınca çerçevenin o kenarı biraz görünür.
	// Baş döner, kask bir an geride kalır (yay).
	const FVector2D Head = Pilot->GetHeadAngles();
	const FVector2D Rate = (Head - LastHead) / FMath::Max(Dt, 0.001f);
	LastHead = Head;
	const FVector2D Rest = bNew ? FVector2D(FMath::Clamp(-Head.X * 0.035, -2.6, 2.6), FMath::Clamp(-Head.Y * 0.030, -1.2, 1.6)) : FVector2D::ZeroVector;
	const FVector2D Goal = Rest + FVector2D(FMath::Clamp(-Rate.X * 0.018, -1.6, 1.6), FMath::Clamp(-Rate.Y * 0.018, -1.2, 1.2));
	Lag.X = FMath::FInterpTo(Lag.X, Goal.X, Dt, 7.f);
	Lag.Y = FMath::FInterpTo(Lag.Y, Goal.Y, Dt, 7.f);
	const float Stress = Pilot->GetStressLevel();
	BreathPhase = FMath::Fmod(BreathPhase + Dt * FMath::Lerp(0.24f, 0.62f, Stress), 1.f);
	const float Pulse = 0.5f + 0.5f * FMath::Sin(BreathPhase * UE_TWO_PI);
	const FRotator Rot(Lag.Y + (Pulse - 0.5f) * 0.10f, Lag.X, 0.f);
	for (UStaticMeshComponent* C : { Shell.Get(), Glass.Get() })
	{
		C->SetRelativeRotation(Rot);
		C->SetRelativeScale3D(Scale);
	}

	if (GlassMID)
	{
		// Buğu yalnızca yüksek eforda; nefes verince artar, sonra çekilir.
		const float Want = FMath::Clamp((Stress - 0.45f) / 0.55f, 0.f, 1.f) * (0.35f + 0.65f * Pulse);
		Fog = FMath::FInterpTo(Fog, Want, Dt, Want > Fog ? 2.2f : 0.7f);
		const float Effects = FMath::Clamp(CVarEffects.GetValueOnGameThread(), 0.f, 1.f);
		const int32 Refl = FMath::Clamp(CVarReflection.GetValueOnGameThread(), 0, 2);
		const FVector Fwd = Pilot->GetViewCamera()->GetForwardVector();
		if (bNew && Refl > 0) { TickReflection(Pilot, Dt, Refl); }
		const float Sun = FMath::Clamp((static_cast<float>(FVector::DotProduct(Fwd, SunDir)) - 0.25f) / 0.75f, 0.f, 1.f);
		GlassMID->SetScalarParameterValue(TEXT("Yansima"), Refl == 0 ? 0.f : (bNew ? (Refl == 1 ? 1.f : 1.6f) : (Refl == 1 ? 0.55f : 1.f)));
		GlassMID->SetScalarParameterValue(TEXT("YansimaNetlik"), Refl == 2 ? 1.f : 0.f);
		GlassMID->SetScalarParameterValue(TEXT("Etki"), Effects);
		GlassMID->SetScalarParameterValue(TEXT("Bugu"), Fog * Effects);
		GlassMID->SetScalarParameterValue(TEXT("Gunes"), (bNew ? Sun * SunOnVisor : Sun) * GA9SunNow);
		GlassMID->SetVectorParameterValue(TEXT("Parilti"), OutsideGlow);
		GlassMID->SetVectorParameterValue(TEXT("Bas"), FLinearColor(static_cast<float>(Head.X) / 90.f, static_cast<float>(Head.Y) / 90.f, 0.f, 0.f));
	}
}
