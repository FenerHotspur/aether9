// A9RockStrike.cpp

#include "Defense/A9RockStrike.h"

#include "Blueprint/UserWidget.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Defense/A9Rock.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundBase.h"
#include "UI/A9BaseBoardWidget.h"
#include "UObject/UObjectIterator.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Strike, Log, All);

namespace
{
	constexpr float Fov = 0.5f;                        // derece; DART'ın kamerası 0,29 dereceydi
	constexpr double Film = 24.0, NearM = 3000.0;      // s; m: daha uzaktaki kaya aynı açı boyunda küçültülüp yakına konur
	// Resimlerin çarpmaya kalan süresi: saniyede bir, sonda daha sık. Son resmin alt yarısı gelmez.
	const TArray<double>& Times()
	{
		static const TArray<double> L = [] { TArray<double> T; for (int32 i = 24; i >= 4; --i) { T.Add(i); } T.Append({ 3.0, 2.4, 1.9, 1.4, 1.0, 0.65, 0.35 }); return T; }();
		return L;
	}
	template <class T> T* Find(const TCHAR* Kind, const TCHAR* Name) { return LoadObject<T>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Cave/%s/%s.%s"), Kind, Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet); }
}

AA9RockStrike::AA9RockStrike()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
}

AA9RockStrike* AA9RockStrike::Open(UWorld* World, const FA9RockRecord& R)
{
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	const A9Rock::FTruth& T = A9Rock::Truth(R);
	UStaticMesh* Mesh = Find<UStaticMesh>(TEXT("Meshes"), T.bLoose ? TEXT("SM_RK_Gevsek") : TEXT("SM_RK_Sert"));
	UMaterialInterface* Black = Find<UMaterialInterface>(TEXT("Materials"), TEXT("M_RK_Kara"));
	UMaterialInterface* Line = Find<UMaterialInterface>(TEXT("Materials"), TEXT("M_RK_Cizgi"));
	if (!PC || !Mesh || !Black || !Line) { UE_LOG(LogA9Strike, Warning, TEXT("[A9] KAYA görüntüsünün varlıkları yok")); return nullptr; }
	AA9RockStrike* G = World->SpawnActor<AA9RockStrike>(FVector(0.0, -700000.0, -1400000.0), FRotator::ZeroRotator);
	if (!G) { return nullptr; }
	auto Put = [G](UStaticMesh* M, UMaterialInterface* Mat) -> UStaticMeshComponent*
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(G);
		C->SetStaticMesh(M);
		if (Mat) { C->SetMaterial(0, Mat); }
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetLightingChannels(false, false, false);
		C->SetCastShadow(false);
		C->SetupAttachment(G->Root);
		C->RegisterComponent();
		return C;
	};
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	G->Rock = Put(Mesh, nullptr);
	G->Dark = Put(Find<UStaticMesh>(TEXT("Meshes"), TEXT("SM_CK_Gok")), Black);
	G->Dark->SetRelativeScale3D(FVector(8000.0));
	G->Cover = Put(Cube, Black);
	G->Cover->SetVisibility(false);
	for (int32 i = 0; i < 4; ++i) { G->Cross.Add(Put(Cube, Line)); }
	G->Size = T.DiameterM / 180.0;
	// Tools/a9_rk_mesh.py'nin ölçülen noktaları: ışığın ortası ve kayanın ortası, geliş yönünden (+Y) görünen yüzde.
	const FVector Light = T.bLoose ? FVector(-33.7, -79.5, 26.6) : FVector(-13.7, -58.6, 31.8), Middle = T.bLoose ? FVector(-0.7, -93.2, -0.1) : FVector(2.7, -79.4, 1.2);
	G->Aim = R.Aim == 1 && R.bMapped ? Middle : Light;
	// Araç yolu boyunca kendini düzeltir: ilk resimlerde hedefin biraz yanındadır.
	G->Start = FVector(R.Next % 2 ? 260.0 : -210.0, 0.0, R.Next % 2 ? -90.0 : 130.0);
	G->Craft = R.Next + 1;

	for (TObjectIterator<USkyLightComponent> It; It; ++It) { if (It->GetWorld() == World && It->IsVisible()) { It->SetVisibility(false); G->Skies.Add(*It); } }
	G->Eye = World->SpawnActor<ACameraActor>();
	UCameraComponent* C = G->Eye->GetCameraComponent();
	C->bConstrainAspectRatio = false;
	C->SetFieldOfView(Fov);
	G->Before = PC->GetViewTarget();
	if (G->Before.IsValid()) { if (const UCameraComponent* Old = G->Before->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Old->PostProcessSettings; } }
	FPostProcessSettings& PP = C->PostProcessSettings;
	PP.bOverride_AutoExposureMethod = PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = true;
	PP.AutoExposureMethod = AEM_Histogram;
	PP.AutoExposureMinBrightness = 10.f; PP.AutoExposureMaxBrightness = 10.f;      // EV100: sabit poz, karanlık gök kayayı yakmaz
	PP.AutoExposureBias = 0.f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	PP.bOverride_ColorSaturation = true; PP.ColorSaturation = FVector4(0.0, 0.0, 0.0, 1.0);      // ölçüm kamerası renk görmez
	PP.bOverride_FilmGrainIntensity = true; PP.FilmGrainIntensity = 0.5f;
	PP.bOverride_VignetteIntensity = true; PP.VignetteIntensity = 0.f;
	PC->SetViewTargetWithBlend(G->Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.8f, FLinearColor::Black); }
	G->Note = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
	if (G->Note) { G->Note->SetVisibility(ESlateVisibility::HitTestInvisible); G->Note->AddToViewport(12); G->Note->bPlate = true; G->Note->Place = TEXT("A9-NEO-442"); }
	G->Picture(Film);
	UE_LOG(LogA9Strike, Display, TEXT("[A9] KAYA görüntüsü açıldı: araç %d, nişan %.0f %.0f %.0f m"), G->Craft, G->Aim.X, G->Aim.Y, G->Aim.Z);
	return G;
}

void AA9RockStrike::Picture(double Left)
{
	const double Far = FMath::Max(Left * A9Rock::CraftMs, 1.0), K = FMath::Min(1.0, NearM / Far);
	// Nişan son yirmi saniyede oturur; son dört saniyede araç artık yönünü değiştirmez.
	const double Off = FMath::Square(FMath::Clamp((Left - 4.0) / 20.0, 0.0, 1.0));
	const FVector At = (Aim + Start * Off * 0.6) * Size;                                  // bakılan nokta, m
	const FVector O = GetActorLocation();
	Eye->SetActorLocationAndRotation(O, FRotator(0.0, 90.0, 0.0));
	Rock->SetWorldLocation(O + (FVector(0.0, Far, 0.0) - At) * K * 100.0);
	Rock->SetWorldScale3D(FVector(Size * K));
	Dark->SetWorldLocation(O);
	// Artı işareti: 10 m önde, ortası boş dört çizgi.
	const double Half = 1000.0 * FMath::Tan(FMath::DegreesToRadians(Fov * 0.5));
	for (int32 i = 0; i < 4; ++i)
	{
		const bool bFlat = i < 2;
		const double S = i % 2 ? 1.0 : -1.0, Gap = Half * 0.10, Long = Half * 0.10, Thin = Half * 0.0040;
		Cross[i]->SetWorldLocation(O + FVector(bFlat ? S * (Gap + Long * 0.5) : 0.0, 1000.0, bFlat ? 0.0 : S * (Gap + Long * 0.5)));
		Cross[i]->SetWorldScale3D(FVector(bFlat ? Long : Thin, Thin, bFlat ? Thin : Long) * 0.01);
	}
	Cover->SetWorldLocation(O + FVector(0.0, 990.0, -Half * 0.62));
	Cover->SetWorldScale3D(FVector(Half * 2.4, 0.2, Half) * 0.01);
}

void AA9RockStrike::Leave()
{
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.6f, FLinearColor::Black); }
	}
	Destroy();
}

void AA9RockStrike::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Note) { Note->RemoveFromParent(); Note = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	for (const TWeakObjectPtr<USkyLightComponent>& L : Skies) { if (L.IsValid()) { L->SetVisibility(true); } }
	Skies.Reset();
	Super::EndPlay(Reason);
}

void AA9RockStrike::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!Eye) { return; }
	Clock += FMath::Min(DeltaSeconds, 0.1f);
	// Masa yoksa (gemiden çıkıldı) görüntü kendini kapatır; oyuncu burada kalmaz.
	if (bOver) { if (Clock > static_cast<float>(Film) + 8.f) { Leave(); } return; }
	const TArray<double>& L = Times();
	int32 Now = -1;
	for (int32 i = 0; i < L.Num(); ++i) { if (Clock >= Film - L[i]) { Now = i; } }
	const bool bGone = Clock > Film + 1.6;
	if (Now != Shown && Now >= 0)
	{
		Shown = Now;
		Picture(L[Now]);
		Cover->SetVisibility(Now == L.Num() - 1);       // son resim yarım kaldı
		if (USoundBase* W = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Bip.SW_EX_Bip"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, W, 0.07f, 0.9f); }
	}
	if (bGone && Rock->IsVisible()) { Rock->SetVisibility(false); for (UStaticMeshComponent* C : Cross) { C->SetVisibility(false); } }
	if (Note)
	{
		Note->Strip.Reset();
		if (bGone) { Note->Strip.Add(TEXT("No more pictures")); }
		else
		{
			const double Left = Shown >= 0 ? L[Shown] : Film;
			Note->Strip.Add(FString::Printf(TEXT("Craft %d   %.0f km   6.3 km/s"), Craft, Left * A9Rock::CraftMs * 0.001));
			if (Clock < 9.f) { Note->Strip.Add(TEXT("One picture a second. This happened four minutes ago")); }
		}
		Note->Redraw();
	}
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const bool bSkip = PC && Clock > 0.5f && (PC->WasInputKeyJustPressed(EKeys::Q) || PC->WasInputKeyJustPressed(EKeys::BackSpace) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Right));
	bOver = bSkip || Clock > Film + 4.2;
	if (bOver) { Clock = static_cast<float>(Film) + 5.f; }
}
