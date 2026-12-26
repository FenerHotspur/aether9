// A9OrbitalStation.cpp

#include "Station/A9OrbitalStation.h"
#include "Environment/A9Touch.h"
#include "Gamepad/A9PadGuide.h"
#include "Living/A9LivingMoon.h"
#include "Radio/A9RadioSubsystem.h"

#include "Audio/A9AcousticsSubsystem.h"
#include "Blueprint/UserWidget.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Defense/A9CascadeWatch.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "EngineUtils.h"
#include "Expedition/A9ExpeditionController.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9MissionProgram.h"
#include "Operations/A9Operations.h"
#include "Player/AstronautPawn.h"
#include "Sound/SoundWave.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9SurfaceWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Meridian, Log, All);

namespace
{
	const TCHAR* const StMesh = TEXT("/Game/Aether9/Station/Meshes/SM_IS_");
	TAutoConsoleVariable<int32> CVarStationPilot(TEXT("a9.IstasyonPilot"), 0, TEXT("Test: istasyondaki işleri oyuncunun yolundan yapan pilot."));

	TAutoConsoleVariable<float> CVarStationLight(TEXT("a9.IstasyonIsik"), 20000.f, TEXT("Istasyon iç lambaları, lüks (yumuşak sönüm)."));

	struct FAirBox { FVector Lo, Hi; };
	/** Kameranın bulunabileceği yerler (duvardan 30 cm pay düşülmüş). Komşular birkaç cm biner. */
	const FAirBox AirBoxes[] = {
		{ FVector(-138, -138, -128), FVector(138, 138, 128) },        // düğüm
		{ FVector(130, -17, -29), FVector(236, 17, 29) },             // düğüm - kilit
		{ FVector(230, -70, -62), FVector(520, 38, 74) },             // hava kilidi
		{ FVector(515, -15, -15), FVector(648, 15, 15) },             // yanaşma tüneli
		{ FVector(-236, -17, -29), FVector(-130, 17, 29) },
		{ FVector(-866, -66, -92), FVector(-230, 66, 92) },           // komuta
		{ FVector(-960, -17, -29), FVector(-860, 17, 29) },
		{ FVector(-1488, -84, -92), FVector(-954, 84, 92) },          // yaşam
		{ FVector(-17, 130, -29), FVector(17, 236, 29) },
		{ FVector(-86, -690, -92), FVector(86, -230, 92) },             // yakıt
		{ FVector(-17, -236, -29), FVector(17, -130, 29) },
		{ FVector(-82, 230, -92), FVector(82, 856, 88) },           // kargo
		{ FVector(-29, -17, 122), FVector(29, 17, 236) },
		{ FVector(-92, -80, 230), FVector(92, 80, 668) },             // atölye
		{ FVector(-29, -17, -236), FVector(29, 17, -122) },
		{ FVector(-88, -88, -286), FVector(88, 88, -230) },           // kubbe
		{ FVector(-40, -40, -338), FVector(40, 40, -280) } };
	// Kubbe (Tools/a9_pn_kubbe.py): altı dilim gerçek açılarıyla kapanır, ekseni Dünya'ya bakar. Göz, resmin çekildiği yerdedir.
	constexpr double DomeYaw = 25.0, PanePitch = -23.3;
	const FVector DomeAt(0, 0, -1500.0), DomeEye(5.6, -1.1, 0.0);
	/** Geçit eksenleri: eksen (0 x, 1 y, 2 z) ve geçidin ortası. */
	struct FThroat { int32 Axis; double Mid; };
	const FThroat Throats[] = { { 0, 183 }, { 0, 580 }, { 0, -183 }, { 0, -910 }, { 1, 183 }, { 1, -183 }, { 2, 183 }, { 2, -183 } };

	const FVector FuelAt(0, -596, 0), StatusAt(-300, 0, 0), ServiceAt(0, 0, 430), ShipAt(636, 0, 0), EarthAt(0, 0, -300);
	constexpr double SlotSide = 146.0;
	FString StAsset(const FString& P) { return P + TEXT(".") + FPaths::GetBaseFilename(P); }
	FString Tons(float Kg) { return FString::Printf(TEXT("%.1f t"), Kg * 0.001f); }

	FAutoConsoleCommandWithWorldAndArgs CmdStation(TEXT("a9.Istasyon"), TEXT("Meridian: git | durum | sil | nokta <ad> | bak <sapma> <yukselis>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			AA9OrbitalStation* S = AA9OrbitalStation::Find(World);
			if (A == TEXT("git")) { if (UA9MenuSubsystem* M = World ? World->GetSubsystem<UA9MenuSubsystem>() : nullptr) { M->StartExpeditionAt(EA9ExPhase::Station); } }
			else if (A == TEXT("sil")) { AA9OrbitalStation::Rec() = FA9StationRecord(); A9LunarMemory::Save(); }
			else if (A == TEXT("nokta") && S && Args.Num() > 1) { S->Spot(Args[1]); }
			else if (A == TEXT("seyir") && S) { auto F = [&Args](int32 i) { return Args.IsValidIndex(i) ? FCString::Atod(*Args[i]) : 0.0; }; S->GazeTest(F(1) > 0.5, FVector(F(2), F(3), F(4)), FVector2D(F(5), F(6))); if (Args.IsValidIndex(7)) { S->NextPane(FCString::Atoi(*Args[7])); } }
			else if (A == TEXT("bak") && S && Args.Num() > 2) { S->Look(FCString::Atof(*Args[1]), FCString::Atof(*Args[2])); }
			else { UE_LOG(LogA9Meridian, Display, TEXT("[A9] %s"), S ? *S->DebugText() : TEXT("Istasyon sahnede yok")); }
		}));
}

FA9StationRecord& AA9OrbitalStation::Rec()
{
	FA9StationRecord& R = A9LunarMemory::Get().Station;
	A9Station::Init(R);
	return R;
}

AA9OrbitalStation* AA9OrbitalStation::Find(const UWorld* World)
{
	if (!World) { return nullptr; }
	for (TActorIterator<AA9OrbitalStation> It(World); It; ++It) { if (IsValid(*It)) { return *It; } }
	return nullptr;
}

AA9OrbitalStation::AA9OrbitalStation()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Goz"));
	Eye->SetupAttachment(Root);
	Eye->SetFieldOfView(82.f);
	Watch = CreateDefaultSubobject<UA9CascadeWatch>(TEXT("Nobet"));
}

UStaticMeshComponent* AA9OrbitalStation::Part(const TCHAR* Name, USceneComponent* Parent, const FTransform& T)
{
	const FString Asset = StAsset(FString(StMesh) + Name);
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Asset, nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Meridian, Error, TEXT("[A9] EKSIK VARLIK: %s"), *Asset); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(Parent ? Parent : Root.Get());
	C->SetRelativeTransform(T);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	// İç mekân 2. kanalda: gövde gölgesi içeri düşmediği için 75 000 lux'lük güneş duvarları yakıyordu. İçeriyi yalnız kendi lambaları aydınlatır.
	const FString Kind(Name);
	const bool bRoom = Kind.StartsWith(TEXT("Ic_")) || Kind.StartsWith(TEXT("Esya_")) || Kind.StartsWith(TEXT("Kapak")) || Kind.StartsWith(TEXT("Kasa")) || Kind == TEXT("Ibre") || Kind == TEXT("Kol") || Kind.StartsWith(TEXT("Lamba"));
	C->SetLightingChannels(!bRoom, !bRoom, bRoom);
	C->bReceivesDecals = false;
	C->RegisterComponent();
	return C;
}

void AA9OrbitalStation::PanelClock()
{
	if (!PanelMID)
	{
		TArray<UStaticMeshComponent*> All;
		GetComponents(All);
		for (UStaticMeshComponent* C : All)
		{
			for (int32 i = 0; i < C->GetNumMaterials(); ++i)
			{
				UMaterialInterface* M = C->GetMaterial(i);
				if (!M || M->GetFName() != FName(TEXT("M_IS_Pano"))) { continue; }
				if (!PanelMID) { PanelMID = UMaterialInstanceDynamic::Create(M, this); }
				C->SetMaterial(i, PanelMID);
			}
		}
		if (!PanelMID) { return; }
	}
	// Oyunun tek takvimi (gün, J2000'den beri: öğlen başlar) + istasyonda geçen gerçek saniyeler
	const double Days = A9Ops::Today(A9LunarMemory::Get().Base) + 0.5;
	PanelMID->SetScalarParameterValue(TEXT("Saat"), static_cast<float>(FMath::Fmod((Days - FMath::FloorToDouble(Days)) * 86400.0 + Clock, 86400.0)));
}

void AA9OrbitalStation::FuelPanel(float Dt)
{
	// Pano dokusu 1024 x 512 piksel, 190 x 95 cm; Tools/a9_is_doku.py hücre 40 ile aynı ölçüler.
	constexpr double Cm = 190.0 / 1024.0;
	auto PxAt = [](double Px, double Py, double Out) { return FVector((Px - 512.0) * Cm, -755.4 + Out, 15.0 + (256.0 - Py) * Cm); };
	if (Dial.Num() == 0)
	{
		for (int32 i = 0; i < 5; ++i) { Dial.Add(Part(TEXT("Ibre"), nullptr, FTransform(FRotator::ZeroRotator, PxAt(i < 4 ? 125 + i * 200 : 915, 165, 0.5), FVector(i < 4 ? 1.0 : 0.93, 1.0, 1.0)))); }
		for (int32 i = 0; i < 6; ++i) { Lever.Add(Part(TEXT("Kol"), nullptr, FTransform(PxAt(90 + i * 130, 430, 0.1)))); }
		for (int32 i = 0; i < 3; ++i) { Lamp.Add(Part(*FString::Printf(TEXT("Lamba%d"), i + 1), nullptr, FTransform(PxAt(920, 308 + i * 50, 0.3)))); }
		for (TArray<TObjectPtr<UStaticMeshComponent>>* L : { &Dial, &Lever, &Lamp }) { for (UStaticMeshComponent* C : *L) { C->SetCastShadow(false); } }
	}
	const FA9StationRecord& R = Rec();
	const float Depot = R.TankKg / A9Station::TankMax(R), Ship = ShipKg ? *ShipKg / FMath::Max(ShipMax, 1.f) : 0.f;
	if (bPumping) { PurgeLeft = 5.f; } else { PurgeLeft = FMath::Max(0.f, PurgeLeft - Dt); }
	const bool bPurge = !bPumping && PurgeLeft > 0.f;
	// Hat basıncı: pompa çalışırken 11 bar çevresinde titrer, boşaltmada düşer, sonra depo basıncı 2 bar.
	const float Line = bPumping ? 11.f + 0.35f * FMath::PerlinNoise1D(Clock * 5.f) : (bPurge ? 4.f : 2.f);
	const float Want[5] = { Depot, Depot, Ship, Ship, Line / 20.f };
	for (int32 i = 0; i < 5; ++i)
	{
		DialAt[i] = FMath::FInterpTo(DialAt[i], FMath::Clamp(Want[i], 0.f, 1.f), Dt, 3.f);
		Dial[i]->SetRelativeRotation(FRotator(-(135.f + 270.f * DialAt[i]), 0, 0));
	}
	const bool On[6] = { bPumping, bPumping, bPumping, bPumping, bPurge, bPumping };
	for (int32 i = 0; i < 6; ++i)
	{
		LeverAt[i] = FMath::FInterpConstantTo(LeverAt[i], On[i] ? 30.f : -30.f, Dt, 420.f);
		Lever[i]->SetRelativeRotation(FRotator(LeverAt[i], 90.f, 0));
	}
	Lamp[0]->SetVisibility(true);
	Lamp[1]->SetVisibility(bPumping);
	Lamp[2]->SetVisibility(Ship >= 0.999f);
}

FTransform AA9OrbitalStation::SlotAt(int32 I)
{
	const int32 Side = I / 15, Col = (I % 15) / 3, Row = (I % 15) % 3;
	const double S = Side ? 1.0 : -1.0;
	// Kasanın etiketi (-Y) koridora bakar.
	return FTransform(FRotator(0, S > 0.0 ? -90.0 : 90.0, 0), FVector(S * SlotSide, (319.0 + Col * 118.0), -76.0 + Row * 77.5));
}

FVector AA9OrbitalStation::ArrivedAt(int32 I) { static const FVector P[] = { FVector(112, -118, -92), FVector(112, 118, -92), FVector(-112, -118, -92) }; return P[FMath::Clamp(I, 0, 2)]; }
FVector AA9OrbitalStation::LoadAt(int32 I) { return FVector(320.0 + I * 118.0, -66.0, -62.0); }

void AA9OrbitalStation::Refresh()
{
	const FA9StationRecord& R = Rec();
	if (Wing.Num() == 0)
	{
		Part(TEXT("Dis"));
		Part(TEXT("KubbeDis"));
		Part(TEXT("Tunel"));
		for (const TCHAR* N : { TEXT("Dugum"), TEXT("Kilit"), TEXT("Komuta"), TEXT("Yasam"), TEXT("Yakit"), TEXT("Kargo"), TEXT("Atolye"), TEXT("Kubbe") }) { Inside.Add(Part(*(FString(TEXT("Ic_")) + N))); }
		for (const TCHAR* N : { TEXT("Komuta"), TEXT("Yasam"), TEXT("Yakit"), TEXT("Kargo"), TEXT("Atolye"), TEXT("Kubbe") }) { Inside.Add(Part(*(FString(TEXT("Esya_")) + N))); }
		for (UStaticMeshComponent* C : Inside) { C->SetCastShadow(false); }
		for (int32 i = 0; i < 4; ++i) { Wing.Add(Part(TEXT("Panel"), nullptr, FTransform(FRotator(0, i & 1 ? 0.0 : 180.0, 0), FVector(i < 2 ? -1240.0 : -780.0, (i & 1 ? -1.0 : 1.0) * (i < 2 ? 330.0 : 232.0), 0)))); }
		for (int32 i = 0; i < 2; ++i) { ExtraTank.Add(Part(TEXT("Depo"), nullptr, FTransform(FVector(i ? -330.0 : 330.0, -500.0, 0)))); }
		HatchIn = Part(TEXT("KapakIc"), nullptr, FTransform(FVector(170, -50, 0)));
		HatchOut = Part(TEXT("KapakDis"), nullptr, FTransform(FVector(545, -50, 0)));
	}
	for (int32 i = 2; i < 4; ++i) { Wing[i]->SetVisibility(R.Level >= 1); }
	for (UStaticMeshComponent* C : ExtraTank) { C->SetVisibility(R.Level >= 2); }
	auto Sync = [this](TArray<TObjectPtr<UStaticMeshComponent>>& L, int32 I, uint8 Kind, const FTransform& T)
	{
		while (L.Num() <= I) { UStaticMeshComponent* C = Part(TEXT("Kasa1")); C->SetCastShadow(false); L.Add(C); }
		L[I]->SetVisibility(Kind != 0);
		if (!Kind) { return; }
		if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *StAsset(FString::Printf(TEXT("%sKasa%d"), StMesh, Kind)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { L[I]->SetStaticMesh(M); }
		L[I]->SetRelativeTransform(T);
	};
	for (int32 i = 0; i < R.Rack.Num(); ++i) { Sync(RackMesh, i, R.Rack[i], SlotAt(i)); }
	for (int32 i = 0; i < 3; ++i) { Sync(WaitMesh, i, R.Arrived.IsValidIndex(i) ? R.Arrived[i] : 0, FTransform(FRotator(0, i == 1 ? 0.0 : 180.0, 0), ArrivedAt(i))); }
	for (int32 i = 0; i < A9Station::ShipRoom; ++i) { Sync(LoadMesh, i, i < R.ShipLoad ? static_cast<uint8>(i ? EA9Crate::Drill : EA9Crate::MoonBase) : 0, FTransform(FRotator(0, 180.0, 0), LoadAt(i))); }
}

// ---------------------------------------------------------------------------
// Giriş, çıkış
// ---------------------------------------------------------------------------

void AA9OrbitalStation::Enter(float* InShipKg, float InShipMax, const FVector& InSun)
{
	ShipKg = InShipKg;
	ShipMax = InShipMax;
	ShipStart = ShipKg ? *ShipKg : 0.f;
	Sun = InSun;
	bInside = true;
	bWantsShip = bPumping = bFree = false;
	At = FVector(606, 0, 0);
	Vel = FVector(-26, 0, 0);
	ViewYaw = 180.f; ViewPitch = 0.f;
	bOpenOut = true; OpenOut = 0.6f;
	bOpenIn = false; OpenIn = 0.f;
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	// Kabinle aynı pozlama: iç ışık ile penceredeki Dünya aynı ölçekte kalır.
	if (const AAstronautPawn* P = Cast<AAstronautPawn>(PC->GetPawn())) { if (const UCameraComponent* C = P->GetViewCamera()) { Eye->PostProcessSettings = C->PostProcessSettings; Eye->PostProcessBlendWeight = C->PostProcessBlendWeight; } }
	Eye->PostProcessSettings.bOverride_MotionBlurAmount = true; Eye->PostProcessSettings.MotionBlurAmount = 0.f;
	if (Lights.Num() == 0)
	{
		struct FLamp { FVector P; float Cd, R; };
		static const FLamp L[] = { { FVector(0, 0, 60), 1.f, 420 }, { FVector(390, 0, 70), .7f, 380 }, { FVector(-370, 0, 84), 1.f, 460 }, { FVector(-700, 0, 84), 1.f, 460 }, { FVector(-1080, 0, 84), .9f, 440 }, { FVector(-1360, 0, 84), .9f, 440 },
			{ FVector(0, -370, 84), .9f, 460 }, { FVector(0, -620, 84), .9f, 420 }, { FVector(0, 390, 84), .9f, 460 }, { FVector(0, 720, 84), .9f, 460 }, { FVector(-60, 0, 330), .8f, 420 }, { FVector(-60, 0, 560), .8f, 420 }, { FVector(0, 0, -215), .22f, 300 } };
		for (const FLamp& X : L)
		{
			UPointLightComponent* C = NewObject<UPointLightComponent>(this);
			C->SetMobility(EComponentMobility::Movable);
			C->SetupAttachment(Root);
			C->SetRelativeLocation(X.P);
			// Pencereler güneşli Dünya'ya göre pozlanır (EV 14): ters kare sönümde lamba dibi yanıp oda karanlık kalıyordu.
			C->SetUseInverseSquaredFalloff(false);
			C->SetLightFalloffExponent(2.2f);
			C->SetIntensity(X.Cd * CVarStationLight.GetValueOnGameThread());
			LampCd.Add(X.Cd);
			C->SetAttenuationRadius(X.R);
			C->SetLightColor(FLinearColor(1.f, 0.90f, 0.76f));
			C->SetCastShadows(false);
			C->SetSourceRadius(18.f);
			C->SetSpecularScale(0.55f);
			C->SetLightingChannels(false, false, true);
			C->RegisterComponent();
			Lights.Add(C);
		}
		auto Loop = [this](const TCHAR* Path) { UAudioComponent* C = NewObject<UAudioComponent>(this); USoundWave* W = LoadObject<USoundWave>(nullptr, *StAsset(Path), nullptr, LOAD_NoWarn | LOAD_Quiet); if (W) { W->bLooping = true; C->SetSound(W); } C->bAllowSpatialization = false; C->bAutoDestroy = false; C->SetupAttachment(Root); C->RegisterComponent(); C->SetVolumeMultiplier(0.001f); C->Play(); return C; };
		Air = Loop(TEXT("/Game/Aether9/Station/Audio/SW_IS_Hava"));
		PumpSound = Loop(TEXT("/Game/Aether9/Station/Audio/SW_IS_Pompa"));
		// Pompanın yeri var: aktarım panosunun arkası. Uzaklığı ve yönü motor hesaplar.
		PumpSound->Stop();
		PumpSound->bAllowSpatialization = true;
		PumpSound->AttenuationSettings = A9Acoustics::Near(this);
		PumpSound->SetRelativeLocation(FuelAt);
		PumpSound->Play();
	}
	for (UPointLightComponent* C : Lights) { C->SetVisibility(true); }
	BuildTouch();
	Strip = CreateWidget<UA9SurfaceWidget>(PC, UA9SurfaceWidget::StaticClass());
	if (Strip) { Strip->AddToViewport(8); }
	Board = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
	if (Board) { Board->Place = TEXT("MERIDIAN"); Board->AddToViewport(9); }
	Tags.AddUnique(AAstronautPawn::AwayTag);
	PC->SetViewTargetWithBlend(this, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
	if (APawn* P = PC->GetPawn()) { P->DisableInput(PC); }
	Refresh();
	PilotStep = 0; PilotT = 0.f; Path.Reset();
	Stayed = 0.f;
	Say(TEXT("IS_Welcome"));
	UE_LOG(LogA9Meridian, Display, TEXT("[A9] Istasyona girildi: gemi %.0f / %.0f kg, depo %.0f kg, teslimat %d, düzey %d"), ShipStart, ShipMax, Rec().TankKg, Rec().Deliveries, Rec().Level);
}

void AA9OrbitalStation::Leave()
{
	if (!bInside) { return; }
	if (bGaze) { Gaze(false); }
	Watch->Abandon();
	bInside = false;
	bPumping = false;
	Panel = EPanel::Closed;
	if (Strip) { Strip->RemoveFromParent(); Strip = nullptr; }
	if (Board) { Board->RemoveFromParent(); Board = nullptr; }
	for (UPointLightComponent* C : Lights) { C->SetVisibility(false); }
	if (Air) { Air->SetVolumeMultiplier(0.001f); }
	if (PumpSound) { PumpSound->SetVolumeMultiplier(0.001f); }
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { if (APawn* P = PC->GetPawn()) { P->EnableInput(PC); } }
	bOpenOut = false;
	Save();
	UE_LOG(LogA9Meridian, Display, TEXT("[A9] Istasyondan çıkıldı: alınan yakıt %.0f kg, rafa konan %d, gemiye yüklenen %d"), VisitKg, StowCount, Rec().ShipLoad);
}

void AA9OrbitalStation::EndPlay(const EEndPlayReason::Type Reason)
{
	if (TouchEye) { TouchEye->Destroy(); TouchEye = nullptr; }
	if (Reason == EEndPlayReason::Destroyed) { Leave(); }
	ShipKg = nullptr;
	A9MoonMaps::Hold(true);
	Super::EndPlay(Reason);
}

void AA9OrbitalStation::Save() const { A9LunarMemory::Save(); }
void AA9OrbitalStation::Sound(const TCHAR* P, float V, float Pitch) const { if (USoundBase* S = LoadObject<USoundBase>(nullptr, *StAsset(P), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, V, Pitch); } else { UE_LOG(LogA9Meridian, Error, TEXT("[A9] EKSIK SES: %s"), P); } }
void AA9OrbitalStation::Say(const TCHAR* Line) const { if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Line, false); } }

// ---------------------------------------------------------------------------
// Hareket
// ---------------------------------------------------------------------------

// Ağırlıksız eşya: aynı el, aynı kütle, aynı malzeme sesi (UA9Touch, yerçekimi 0). Atılan eşya düz gider, duvardan seker.
void AA9OrbitalStation::BuildTouch()
{
	if (Touch) { return; }
	Touch = NewObject<UA9Touch>(this);
	Touch->Gravity = 0.f;
	Touch->SetupAttachment(Root);
	Touch->RegisterComponent();
	// Elin baktığı yön: göze bağlı boş kamera.
	TouchEye = GetWorld()->SpawnActor<ACameraActor>();
	if (TouchEye) { TouchEye->AttachToComponent(Eye, FAttachmentTransformRules::SnapToTargetNotIncludingScale); }
	// Her odanın duvarları; geçit olan yüzde ortadaki açıklık boş kalır.
	constexpr double Thick = 14.0, HoleA = 34.0, HoleB = 34.0;
	for (const FAirBox& B : AirBoxes)
	{
		const FVector Size = B.Hi - B.Lo;
		if (Size.GetMin() < 100.0) { continue; }
		for (int32 a = 0; a < 3; ++a)
		{
			const int32 b = (a + 1) % 3, c = (a + 2) % 3;
			for (const bool bHi : { false, true })
			{
				const double Face = bHi ? B.Hi[a] : B.Lo[a];
				bool bGate = false;
				for (const FThroat& T : Throats) { bGate |= T.Axis == a && FMath::Abs(T.Mid - Face) < 70.0 && B.Lo[b] < 0.0 && B.Hi[b] > 0.0 && B.Lo[c] < 0.0 && B.Hi[c] > 0.0; }
				auto Wall = [&](double B0, double B1, double C0, double C1)
				{
					if (B1 - B0 < 1.0 || C1 - C0 < 1.0) { return; }
					FVector Lo, Hi;
					Lo[a] = bHi ? Face : Face - Thick; Hi[a] = bHi ? Face + Thick : Face;
					Lo[b] = B0; Hi[b] = B1; Lo[c] = C0; Hi[c] = C1;
					Touch->Solid(FBox(Lo, Hi));
				};
				if (!bGate) { Wall(B.Lo[b], B.Hi[b], B.Lo[c], B.Hi[c]); continue; }
				Wall(B.Lo[b], -HoleA, B.Lo[c], B.Hi[c]); Wall(HoleA, B.Hi[b], B.Lo[c], B.Hi[c]);
				Wall(-HoleA, HoleA, B.Lo[c], -HoleB); Wall(-HoleA, HoleA, HoleB, B.Hi[c]);
			}
		}
	}
	struct FLay { const TCHAR* Mesh; FVector P; FRotator Turn; };
	const FLay Lay[] = {
		{ TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Telsiz"), FVector(-372, 34, 6), FRotator(18, 40, 8) },
		{ TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Dozimetre"), FVector(-610, -38, 12), FRotator(-12, 110, 20) },
		{ TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Kartus"), FVector(-1120, 44, -6), FRotator(30, 200, -14) },
		{ TEXT("/Game/Aether9/EarthSide/Meshes/SM_SL_Fener"), FVector(-70, 66, 34), FRotator(20, 70, 0) },
		{ TEXT("/Game/Aether9/EarthSide/Meshes/SM_SL_Tornavida"), FVector(38, 30, 300), FRotator(50, 20, 10) },
		{ TEXT("/Game/Aether9/EarthSide/Meshes/SM_SL_Anahtar"), FVector(-44, 26, 396), FRotator(-30, 140, 24) } };
	const FVector3f Room[6] = { FVector3f(0.42f, 0.38f, 0.32f), FVector3f(0.30f, 0.27f, 0.22f), FVector3f(0.52f, 0.47f, 0.40f), FVector3f(0.20f, 0.18f, 0.15f), FVector3f(0.66f, 0.60f, 0.51f), FVector3f(0.18f, 0.16f, 0.13f) };
	for (const FLay& L : Lay)
	{
		const int32 I = Touch->Put(*StAsset(L.Mesh), L.P, L.Turn);
		if (I == INDEX_NONE) { continue; }
		UStaticMeshComponent* C = Touch->Body(I);
		if (Touch->Name(I).StartsWith(TEXT("SM_SL_"))) { C->SetCustomPrimitiveDataFloat(0, 0.7f); C->SetCustomPrimitiveDataFloat(1, 0.f); }      // 0: çevre ışığı, 1: fenerin camı
		else { Touch->Light(I, Room); }
		C->SetLightingChannels(false, false, true);
	}
}

bool AA9OrbitalStation::InVolume(const FVector& P)
{
	for (const FAirBox& B : AirBoxes) { if (P.X >= B.Lo.X && P.X <= B.Hi.X && P.Y >= B.Lo.Y && P.Y <= B.Hi.Y && P.Z >= B.Lo.Z && P.Z <= B.Hi.Z) { return true; } }
	return false;
}

void AA9OrbitalStation::Move(float Dt, const FVector& Wish)
{
	Vel += Wish.GetClampedToMaxSize(1.0) * 190.0 * Dt;
	Vel *= FMath::Exp(-Dt * (Wish.IsNearlyZero(0.05) ? 1.1 : 0.75));
	Vel = Vel.GetClampedToMaxSize(Hands ? 85.0 : 125.0);
	// Geçide yönelen oyuncu elleriyle kendini ortalar.
	for (const FThroat& T : Throats)
	{
		const double Ahead = (T.Mid - At[T.Axis]) * FMath::Sign(Vel[T.Axis]);
		if (FMath::Abs(Vel[T.Axis]) < 8.0 || Ahead < -60.0 || Ahead > 130.0) { continue; }
		const int32 B = (T.Axis + 1) % 3, C = (T.Axis + 2) % 3;
		if (FMath::Abs(At[B]) > 72.0 || FMath::Abs(At[C]) > 72.0) { continue; }
		const double K = 1.0 - FMath::Exp(-Dt * 3.2);
		const FVector Was = At;
		At[B] -= At[B] * K; At[C] -= At[C] * K;
		if (!InVolume(At)) { At = Was; }
	}
	// Kapalı kapaklar.
	auto Shut = [this](double X, float Open, double From, double To) { return Open < 0.8f && ((From > X && To <= X + 26.0) || (From < X && To >= X - 26.0)); };
	const FVector Step = Vel * Dt;
	for (int32 a = 0; a < 3; ++a)
	{
		FVector N = At;
		N[a] += Step[a];
		if (a == 0 && FMath::Abs(N.Y) < 60.0 && FMath::Abs(N.Z) < 70.0 && (Shut(170.0, OpenIn, At.X, N.X) || Shut(545.0, OpenOut, At.X, N.X))) { Vel.X = 0.0; continue; }
		if (InVolume(N)) { At = N; }
		else { if (FMath::Abs(Vel[a]) > 55.0 && Clock > CreakAt) { CreakAt = Clock + 1.6f; Sound(TEXT("/Game/Aether9/Immersion/Audio/SW_IM_Citirti_1"), 0.12f, 1.3f); } Vel[a] *= -0.12; }
	}
}

void AA9OrbitalStation::Input(float Dt, FVector& Wish, bool& bUse)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	if (Menu && Menu->IsMenuOpen()) { return; }
	auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.01f ? V : 0.f; };
	auto Key = [PC](const FKey& A, const FKey& B) { return PC->IsInputKeyDown(A) || PC->IsInputKeyDown(B) ? 1.f : 0.f; };
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	if (Panel != EPanel::Closed) { PanelInput(); return; }
	const float Turn = MX * 1.6f + Axis(EKeys::Gamepad_RightX) * 110.f * Dt, Nod = MY * 1.6f + Axis(EKeys::Gamepad_RightY) * 80.f * Dt;
	if (bGaze)
	{
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("Dome"), {
				{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
				{ { EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder }, TEXT("Q / R"), TEXT("Next window") },
				{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Lean") },
				{ { EKeys::Gamepad_FaceButton_Right }, TEXT("E"), TEXT("Leave the window") } }, 2);
		}
		// Kubbede baş serbesttir: altı pencere ve alttaki yuvarlak pencere.
		if (FMath::Abs(Turn) > 0.01f) { bGlide = false; }
		Glance.X += Turn * 0.7;
		Glance.Y = FMath::Clamp(Glance.Y + Nod * 0.7, -62.0, 34.0);
		LeanTo.Y = 13.0 * FMath::Clamp(Key(EKeys::D, EKeys::Right) - Key(EKeys::A, EKeys::Left) + Axis(EKeys::Gamepad_LeftX), -1.f, 1.f);
		LeanTo.Z = 7.0 * FMath::Clamp(Key(EKeys::SpaceBar, EKeys::Gamepad_RightTrigger) - Key(EKeys::LeftControl, EKeys::Gamepad_LeftTrigger), -1.f, 1.f);
		if (PC->WasInputKeyJustPressed(EKeys::R) || PC->WasInputKeyJustPressed(EKeys::Gamepad_RightShoulder)) { NextPane(1); }
		if (PC->WasInputKeyJustPressed(EKeys::Q) || PC->WasInputKeyJustPressed(EKeys::Gamepad_LeftShoulder)) { NextPane(-1); }
		LeanTo.X = 18.0 * FMath::Clamp(Key(EKeys::W, EKeys::Up) - Key(EKeys::S, EKeys::Down) + Axis(EKeys::Gamepad_LeftY), -0.35f, 1.f);
		bUse = PC->WasInputKeyJustPressed(EKeys::E) || PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Right);
		return;
	}
	if (FMath::Abs(Turn) + FMath::Abs(Nod) > 0.01f) { bFree = false; }
	ViewYaw = FMath::UnwindDegrees(ViewYaw + Turn);
	ViewPitch = FMath::Clamp(ViewPitch + Nod, -88.f, 88.f);
	const FRotator R(ViewPitch, ViewYaw, 0.f);
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, TEXT("Station"), {
			{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Float") },
			{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
			{ { EKeys::Gamepad_RightTriggerAxis, EKeys::Gamepad_LeftTriggerAxis }, TEXT("SPACE / CTRL"), TEXT("Up / down") },
			{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), TEXT("Use") },
			{ { EKeys::Gamepad_FaceButton_Left }, TEXT("V"), TEXT("Change view") } }, 2);
		if (Touch && !Hands && Touch->IsHolding()) { UA9PadGuide::Offer(this, TEXT("StationThing"), { { { EKeys::Gamepad_FaceButton_Left }, TEXT("LMB"), TEXT("Let go"), true } }, 3); }
		else if (Touch && !Hands && Touch->Aim(TouchEye) != INDEX_NONE) { UA9PadGuide::Offer(this, TEXT("StationThing"), { { { EKeys::Gamepad_FaceButton_Left }, TEXT("LMB"), TEXT("Pick up"), true } }, 3); }
	}
	const float Fwd = Key(EKeys::W, EKeys::Up) - Key(EKeys::S, EKeys::Down) + Axis(EKeys::Gamepad_LeftY);
	const float Side = Key(EKeys::D, EKeys::Right) - Key(EKeys::A, EKeys::Left) + Axis(EKeys::Gamepad_LeftX);
	const float Up = Key(EKeys::SpaceBar, EKeys::Gamepad_RightShoulder) - Key(EKeys::LeftControl, EKeys::Gamepad_LeftShoulder) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis);
	Wish = R.Vector() * Fwd + FRotationMatrix(R).GetUnitAxis(EAxis::Y) * Side + FVector::UpVector * Up;
	// X: bakılan küçük eşyayı al ya da bırak; eşya yoksa görünümü değiştirir.
	const bool bThing = Touch && !Hands && (Touch->IsHolding() || Touch->Aim(TouchEye) != INDEX_NONE);
	const bool bLeft = PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Left);
	if (bThing && (bLeft || PC->WasInputKeyJustPressed(EKeys::LeftMouseButton))) { Touch->Grab(TouchEye); }
	if (PC->WasInputKeyJustPressed(EKeys::V) || PC->WasInputKeyJustPressed(EKeys::C) || (bLeft && !bThing)) { if (AA9ExpeditionController* Boss = AA9ExpeditionController::Find(GetWorld())) { Boss->SetCinematicView(!Boss->IsCinematicView()); } }   // dış denetim kameraları
	bUse = PC->WasInputKeyJustPressed(EKeys::E) || PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom);
}

// ---------------------------------------------------------------------------
// İşler
// ---------------------------------------------------------------------------

int32 AA9OrbitalStation::SlotInView(bool bWantFree, bool bMoonOnly) const
{
	if (At.Y < 240.0) { return -1; }
	int32 Best = -1;
	double Score = 0.80;
	const FVector F = Facing();
	const FA9StationRecord& R = Rec();
	for (int32 i = 0; i < R.Rack.Num(); ++i)
	{
		const uint8 K = R.Rack[i];
		if (bWantFree ? K != 0 : (K == 0 || (bMoonOnly && !A9Station::IsMoonCrate(K)))) { continue; }
		const FVector D = SlotAt(i).GetLocation() - At;
		if (D.Size() > 240.0) { continue; }
		const double S = FVector::DotProduct(D.GetSafeNormal(), F);
		if (S > Score) { Score = S; Best = i; }
	}
	return Best;
}

FString AA9OrbitalStation::Prompt() const
{
	if (Panel != EPanel::Closed) { return FString(); }
	const FA9StationRecord& R = Rec();
	if (bGaze) { return TEXT("Q / R: Next window"); }
	if (Watch->IsLeaking() && FVector::Dist(At, FuelAt) < 170.0 && At.Y < -520.0) { return TEXT("E: Close the tank valves"); }
	if (Watch->IsOn() && !Hands && FVector::Dist(At, StatusAt) < 95.0) { return FString::Printf(TEXT("E: Debris watch   %.0f MIN"), FMath::Max(0.0, FMath::CeilToDouble(Watch->Minutes()))); }
	if (At.Z < -240.0 && !Hands) { return TEXT("E: Lean to the window"); }
	if (At.X > 560.0) { return TEXT("E: Return to your ship"); }
	if (At.X > 205.0 && At.X < 330.0 && !bOpenIn) { return TEXT("E: Open the inner hatch"); }
	if (Hands)
	{
		if (A9Station::IsMoonCrate(Hands) && At.X > 240.0) { return R.ShipLoad < A9Station::ShipRoom ? TEXT("E: Tie the crate down for the trip to the Moon") : TEXT("There is no room for more"); }
		if (SlotInView(true, false) >= 0) { return FString::Printf(TEXT("E: Stow   %s"), A9Station::CrateName(Hands)); }
		return FString();
	}
	for (int32 i = 0; i < R.Arrived.Num(); ++i) { if (R.Arrived[i] && FVector::Dist(At, ArrivedAt(i)) < 215.0 && FVector::DotProduct((ArrivedAt(i) - At).GetSafeNormal(), Facing()) > 0.6) { return FString::Printf(TEXT("E: Take   %s"), A9Station::CrateName(R.Arrived[i])); } }
	if (const int32 S = SlotInView(false, true); S >= 0 && R.ShipLoad < A9Station::ShipRoom) { return FString::Printf(TEXT("E: Take   %s"), A9Station::CrateName(R.Rack[S])); }
	if (FVector::Dist(At, FuelAt) < 170.0 && At.Y < -520.0) { return bPumping ? TEXT("E: Open the propellant panel   TRANSFER RUNNING") : TEXT("E: Open the propellant panel"); }
	if (FVector::Dist(At, StatusAt) < 95.0) { return TEXT("E: Read the station log"); }
	if (FVector::Dist(At, ServiceAt) < 130.0 && At.Z > 260.0) { return ServiceT >= 0.f ? FString::Printf(TEXT("SERVICE %.0f%%"), ServiceT * 100.f) : (bServiced ? FString(TEXT("The ship is serviced")) : (R.Parts > 0 ? FString::Printf(TEXT("E: Service the ship's batteries and air   Parts %d"), R.Parts) : FString(TEXT("No spare parts left")))); }
	return FString();
}

void AA9OrbitalStation::Use()
{
	FA9StationRecord& R = Rec();
	if (bGaze) { Gaze(false); return; }
	if (Watch->IsLeaking() && FVector::Dist(At, FuelAt) < 170.0 && At.Y < -520.0) { Watch->CloseValves(); Save(); return; }
	if (Watch->IsOn() && !Hands && FVector::Dist(At, StatusAt) < 95.0) { Panel = EPanel::Watch; Pick = 2; return; }
	if (At.Z < -240.0 && !Hands) { Gaze(true); return; }
	if (At.X > 560.0) { if (Hands) { Tell(TEXT("Put the crate down first")); return; } if (bPumping) { Tell(TEXT("Stop the propellant transfer first")); return; } bWantsShip = true; return; }
	if (At.X > 205.0 && At.X < 330.0 && !bOpenIn) { bOpenIn = true; Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.35f, 1.2f); return; }
	if (Hands)
	{
		if (A9Station::IsMoonCrate(Hands) && At.X > 240.0)
		{
			if (R.ShipLoad >= A9Station::ShipRoom) { return; }
			++R.ShipLoad;
			A9Station::Note(R, FString::Printf(TEXT("Loaded into the ship: %s"), A9Station::CrateName(Hands)));
			Hands = 0;
			Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Ornek"), 0.6f);
			Tell(TEXT("Loaded. The next cargo lander takes it down to the Moon base"), 7.f);
		}
		else if (const int32 S = SlotInView(true, false); S >= 0)
		{
			const bool bSupply = !A9Station::IsMoonCrate(Hands);
			const int32 Was = R.Deliveries;
			const bool bGrown = A9Station::Stow(R, S, Hands);
			Hands = 0;
			StowCount += bSupply ? 1 : 0;
			Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Ornek"), 0.6f);
			if (R.Deliveries > Was) { Say(bGrown ? TEXT("IS_Grown") : TEXT("IS_Stowed")); Tell(bGrown ? (R.Level == 1 ? TEXT("Delivery complete. The station has new solar wings") : TEXT("Delivery complete. The station has two more tanks")) : TEXT("Delivery complete"), 8.f); }
		}
		Refresh();
		Save();
		return;
	}
	for (int32 i = 0; i < R.Arrived.Num(); ++i)
	{
		if (R.Arrived[i] && FVector::Dist(At, ArrivedAt(i)) < 215.0 && FVector::DotProduct((ArrivedAt(i) - At).GetSafeNormal(), Facing()) > 0.6) { Hands = R.Arrived[i]; R.Arrived[i] = 0; Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Bip"), 0.3f); Refresh(); return; }
	}
	if (const int32 S = SlotInView(false, true); S >= 0 && R.ShipLoad < A9Station::ShipRoom) { Hands = A9Station::Take(R, S); Refresh(); Tell(TEXT("Take it to the airlock"), 5.f); return; }
	if (FVector::Dist(At, FuelAt) < 170.0 && At.Y < -520.0) { Panel = EPanel::Fuel; Pick = 0; return; }
	if (FVector::Dist(At, StatusAt) < 95.0) { Panel = EPanel::Status; Pick = 0; return; }
	if (FVector::Dist(At, ServiceAt) < 130.0 && At.Z > 260.0 && !bServiced && ServiceT < 0.f && R.Parts > 0) { ServiceT = 0.f; --R.Parts; }
}

void AA9OrbitalStation::FillPanel()
{
	if (!Board) { return; }
	const FA9StationRecord& R = Rec();
	Board->bOpen = Panel != EPanel::Closed;
	Board->Rows.Reset(); Board->Side.Reset();
	if (Panel == EPanel::Closed) { Board->Redraw(); return; }
	auto Add = [this](const FString& T, const FString& V, bool bOn = true, bool bHead = false) { FA9BoardRow& X = Board->Rows.AddDefaulted_GetRef(); X.Text = T; X.Value = V; X.bEnabled = bOn; X.bHead = bHead; };
	const float Ship = ShipKg ? *ShipKg : 0.f;
	Board->Foot = TEXT("Up / Down: choose      E or Enter: confirm      Q or Backspace: close");
	if (Panel == EPanel::Fuel)
	{
		Board->Title = TEXT("Propellant");
		Board->Sub = FString::Printf(TEXT("SHIP TANK %.0f OF %.0f KG      STATION %.0f KG"), Ship, ShipMax, R.TankKg);
		const float Room = FMath::Max(0.f, ShipMax - Ship);
		Add(TEXT("STORABLE PROPELLANT, SHIP ENGINE"), TEXT(""), true, true);
		Add(TEXT("Fill the tank"), FString::Printf(TEXT("%.0f kg"), FMath::Min(Room, R.TankKg)), !bPumping && Room > 1.f && R.TankKg > 1.f);
		Add(TEXT("Transfer 1,000 kg"), TEXT("1,000 kg"), !bPumping && Room > 1.f && R.TankKg > 1.f);
		Add(TEXT("Transfer 3,000 kg"), TEXT("3,000 kg"), !bPumping && Room > 1.f && R.TankKg > 1.f);
		Add(TEXT("Stop the transfer"), bPumping ? FString::Printf(TEXT("%.0f kg to go"), FMath::Max(0.f, FMath::Min(GoalKg, ShipMax) - Ship)) : FString(TEXT("Not running")), bPumping);
		Add(TEXT("OTHER"), TEXT(""), true, true);
		Add(TEXT("Third stage: liquid hydrogen"), TEXT("Not stored here"), false);
		Board->Side.Add(TEXT("#Transfer"));
		Board->Side.Add(bPumping ? FString::Printf(TEXT("Running: %.0f kg/s"), A9Station::PumpRate(R)) : FString(TEXT("Lines sealed, pumps off")));
		Board->Side.Add(FString::Printf(TEXT("Ship tank %.0f%%"), Ship / FMath::Max(ShipMax, 1.f) * 100.f));
		Board->Side.Add(FString::Printf(TEXT("Taken this visit: %.0f kg"), VisitKg));
		Board->Side.Add(TEXT(""));
		Board->Side.Add(TEXT("#Why refuel"));
		Board->Side.Add(TEXT("The third stage can restart only once, and that burn is for the Moon. The ship's own engine climbed to the station. Without a full tank it cannot enter lunar orbit and come home."));
	}
	else if (Panel == EPanel::Watch)
	{
		if (!Watch->IsOn()) { Panel = EPanel::Closed; Board->bOpen = false; Board->Redraw(); return; }
		Board->Title = TEXT("Debris watch");
		Watch->Fill(Board->Rows, Board->Side, Board->Sub);
	}
	else
	{
		Board->Title = TEXT("Meridian Station");
		Board->Sub = FString::Printf(TEXT("ORBIT %.0f KM      VISIT %d      DELIVERIES %d"), A9Station::OrbitM / 1000.0, R.Visits, R.Deliveries);
		Add(TEXT("STATION"), TEXT(""), true, true);
		Add(TEXT("Propellant"), FString::Printf(TEXT("%s of %s"), *Tons(R.TankKg), *Tons(A9Station::TankMax(R))));
		Add(TEXT("Solar wings"), R.Level >= 1 ? TEXT("4") : TEXT("2"));
		Add(TEXT("Tanks"), R.Level >= 2 ? TEXT("6") : TEXT("4"));
		Add(TEXT("Spare parts"), FString::FromInt(R.Parts));
		Add(TEXT("CARGO MODULE"), TEXT(""), true, true);
		Add(TEXT("Supplies"), FString::Printf(TEXT("%d crates"), A9Station::Count(R, false)));
		Add(TEXT("Waiting for the Moon base"), FString::Printf(TEXT("%d crates"), A9Station::Count(R, true)));
		Board->Side.Add(TEXT("#Next step"));
		Board->Side.Add(A9Station::NextStep(R, Ship, ShipMax));
		Board->Side.Add(TEXT(""));
		Board->Side.Add(TEXT("#Growth"));
		Board->Side.Add(R.Level == 0 ? TEXT("1 delivery: two more solar wings") : (R.Level == 1 ? TEXT("3 deliveries: two more tanks") : TEXT("The station has its full size")));
		Board->Side.Add(TEXT(""));
		Board->Side.Add(TEXT("#Log"));
		for (int32 i = R.Log.Num() - 1; i >= FMath::Max(0, R.Log.Num() - 4); --i) { Board->Side.Add(R.Log[i]); }
	}
	Pick = FMath::Clamp(Pick, 0, Board->Rows.Num() - 1);
	if (Board->Rows[Pick].bHead) { ++Pick; }
	Board->Selected = Pick;
	Board->Redraw();
}

void AA9OrbitalStation::PanelInput()
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	if (Hit({ EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { Panel = EPanel::Closed; return; }
	const int32 D = Hit({ EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down }) ? 1 : (Hit({ EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up }) ? -1 : 0);
	if (D && Board && Board->Rows.Num()) { for (int32 i = 0; i < Board->Rows.Num(); ++i) { Pick = (Pick + D + Board->Rows.Num()) % Board->Rows.Num(); if (!Board->Rows[Pick].bHead) { break; } } }
	if (Panel == EPanel::Watch)
	{
		if (Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom }) && Board && Board->Rows.IsValidIndex(Pick) && Board->Rows[Pick].bEnabled)
		{
			if (bPumping && Pick >= 4 && Pick <= 6) { Tell(TEXT("Stop the propellant transfer first")); }
			else if (Watch->Choose(Pick, bPumping)) { Save(); }
		}
		return;
	}
	if (!Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom }) || Panel != EPanel::Fuel || !Board || !Board->Rows.IsValidIndex(Pick) || !Board->Rows[Pick].bEnabled || !ShipKg) { return; }
	Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Bip"), 0.3f);
	if (Pick >= 1 && Pick <= 3) { GoalKg = Pick == 1 ? ShipMax : *ShipKg + (Pick == 2 ? 1000.f : 3000.f); bPumping = true; Say(TEXT("IS_Pump")); }
	else if (Pick == 4) { bPumping = false; }
}

// ---------------------------------------------------------------------------
// Test pilotu: oyuncunun yolundan gider, aynı işlevleri çağırır
// ---------------------------------------------------------------------------

void AA9OrbitalStation::Pilot(float Dt, FVector& Wish, bool& bUse)
{
	PilotT += Dt;
	const FA9StationRecord& R = Rec();
	auto GoTo = [&](std::initializer_list<FVector> P) { Path = P; ++PilotStep; PilotT = 0.f; };
	auto Aim = [&](const FVector& T) { const FRotator L = (T - At).Rotation(); ViewYaw = static_cast<float>(L.Yaw); ViewPitch = static_cast<float>(FMath::Clamp(L.Pitch, -88.0, 88.0)); };
	if (Path.Num())
	{
		const FVector D = Path[0] - At;
		if (D.Size() < 24.0) { Path.RemoveAt(0); PilotT = 0.f; return; }
		if (PilotT > 25.f) { UE_LOG(LogA9Meridian, Error, TEXT("[A9] Istasyon pilotu takıldı: %s -> %s"), *At.ToCompactString(), *Path[0].ToCompactString()); At = Path[0]; PilotT = 0.f; return; }
		const FRotator L = D.Rotation();
		ViewYaw = FMath::FixedTurn(ViewYaw, static_cast<float>(L.Yaw), 140.f * Dt);
		ViewPitch = FMath::FInterpConstantTo(ViewPitch, static_cast<float>(FMath::Clamp(L.Pitch, -80.0, 80.0)), Dt, 90.f);
		Wish = D.GetSafeNormal() * FMath::Clamp(D.Size() / 70.0, 0.25, 1.0) - Vel * 0.006;
		return;
	}
	const FVector Node(0, 0, 0), Cargo(0, 300, 0);
	const int32 WaitI = R.Arrived.IndexOfByPredicate([](uint8 K) { return K != 0; });
	switch (PilotStep)
	{
	case 0: GoTo({ FVector(400, 0, 0), FVector(280, 0, 0) }); break;
	case 1: if (!bOpenIn) { bUse = true; } if (OpenIn > 0.95f) { ++PilotStep; } break;
	case 2: GoTo({ Node, FVector(0, -300, 0), FuelAt }); break;
	case 3: if (PilotT > 1.5f) { Panel = EPanel::Fuel; Pick = 1; GoalKg = ShipMax; bPumping = true; Say(TEXT("IS_Pump")); ++PilotStep; PilotT = 0.f; } break;
	case 4: if (!bPumping) { if (PilotT > 4.f) { Panel = EPanel::Closed; ++PilotStep; } } else { PilotT = 0.f; } break;
	case 5: GoTo({ FVector(0, -300, 0), Node }); break;
	case 6:   // ikmal kasaları
		if (Hands)
		{
			const int32 S = A9Station::FreeSlot(R);
			if (S < 0) { PilotStep = 8; break; }
			const FVector T = SlotAt(S).GetLocation();
			Path = { Node, Cargo, FVector(0, T.Y, T.Z * 0.6) }; PilotStep = 7; PilotT = 0.f;
		}
		else if (WaitI < 0) { PilotStep = 8; }
		else if (FVector::Dist(At, ArrivedAt(WaitI) * 0.42) > 40.0) { Path = { Node, ArrivedAt(WaitI) * 0.42 }; PilotT = 0.f; }
		else { Aim(ArrivedAt(WaitI)); if (PilotT > 0.6f) { bUse = true; PilotT = 0.f; } }
		break;
	case 7: { const int32 S = A9Station::FreeSlot(R); if (Hands && S >= 0) { Aim(SlotAt(S).GetLocation()); if (PilotT > 0.6f) { bUse = true; PilotT = 0.f; } } else { Path = { Cargo, Node }; PilotStep = 6; PilotT = 0.f; } break; }
	case 8:   // Ay üssü kasası
	{
		const int32 M = R.Rack.IndexOfByPredicate([](uint8 K) { return A9Station::IsMoonCrate(K); });
		if (Hands) { Path = { Cargo, Node, FVector(300, 0, 0), FVector(400, 0, 0) }; PilotStep = 9; PilotT = 0.f; }
		else if (M < 0 || R.ShipLoad >= 1) { PilotStep = 10; }
		else { const FVector T = SlotAt(M).GetLocation(), Stand(0, T.Y, T.Z * 0.6); if (FVector::Dist(At, Stand) > 40.0) { Path = { Node, Cargo, Stand }; PilotT = 0.f; } else { Aim(T); if (PilotT > 0.6f) { bUse = true; PilotT = 0.f; } } }
		break;
	}
	case 9: if (Hands) { if (PilotT > 0.6f) { bUse = true; PilotT = 0.f; } } else { Path = { Node }; PilotStep = 10; PilotT = 0.f; } break;
	case 10: GoTo({ Node, FVector(0, 0, 250), ServiceAt }); break;
	case 11: if (!bServiced && ServiceT < 0.f && R.Parts > 0) { bUse = true; } else if (ServiceT < 0.f) { ++PilotStep; } break;
	case 12: GoTo({ FVector(0, 0, 250), Node, StatusAt, FVector(-800, 0, 0), FVector(-1100, 0, 0), FVector(-1420, 0, 0) }); break;
	case 13: if (PilotT > 2.f) { GoTo({ FVector(-1000, 0, 0), FVector(-700, 0, 0), Node, FVector(0, 0, -240), FVector(0, 0, -318) }); } break;
	case 14: ViewPitch = -62.f; ViewYaw = 20.f; if (PilotT > 7.f) { GoTo({ FVector(0, 0, -240), Node, FVector(300, 0, 0), ShipAt }); } break;
	case 15: if (PilotT > 1.f) { bUse = true; PilotT = 0.f; } break;
	default: break;
	}
}

// ---------------------------------------------------------------------------
// Kare
// ---------------------------------------------------------------------------

void AA9OrbitalStation::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;
	for (int32 i = 0; i < Lights.Num(); ++i) { Lights[i]->SetIntensity(LampCd[i] * CVarStationLight.GetValueOnGameThread() * Watch->Light()); }
	// Kanatlar güneşi izler: mil Y ekseni, yüzey +Z.
	const FVector S = GetActorTransform().InverseTransformVectorNoScale(Sun);
	WingEdge = FMath::FInterpConstantTo(WingEdge, Watch->IsEdge() ? 90.f : 0.f, Dt, 6.f);           // enkaz geçerken yan döner
	const double Tilt = FMath::RadiansToDegrees(FMath::Atan2(S.X, S.Z)) + WingEdge;
	for (int32 i = 0; i < Wing.Num(); ++i) { Wing[i]->SetRelativeRotation(FRotator(0, i & 1 ? 0.0 : 180.0, 0).Quaternion() * FRotator(i & 1 ? -Tilt : Tilt, 0, 0).Quaternion()); }
	OpenIn = FMath::FInterpConstantTo(OpenIn, bOpenIn ? 1.f : 0.f, Dt, 0.45f);
	OpenOut = FMath::FInterpConstantTo(OpenOut, bOpenOut ? 1.f : 0.f, Dt, 0.40f);
	if (HatchIn) { HatchIn->SetRelativeRotation(FRotator(0, FMath::SmoothStep(0.f, 1.f, OpenIn) * 100.f, 0)); }     // düğüme doğru açılır
	if (HatchOut) { HatchOut->SetRelativeRotation(FRotator(0, FMath::SmoothStep(0.f, 1.f, OpenOut) * 96.f, 0)); }
	if (!bInside) { return; }

	FA9StationRecord& R = Rec();
	FVector Wish = FVector::ZeroVector;
	bool bUse = false;
	Input(Dt, Wish, bUse);
	if (CVarStationPilot.GetValueOnGameThread() && !bFree) { Pilot(Dt, Wish, bUse); }
	if (bUse) { Use(); }
	if (!bInside) { return; }
	// CASCADE-09: istasyonu tanıyan oyuncuya, kariyerde bir kez, eli boşken.
	Stayed += Dt;
	if (Stayed > 100.f && !Watch->IsOn() && R.Cascade == 0 && R.Visits >= 3 && !Hands && !bGaze && Panel == EPanel::Closed && !CVarStationPilot.GetValueOnGameThread()) { Watch->Begin(); }
	Move(Dt, Wish);
	Watch->SetBehind(FMath::GetMappedRangeValueClamped(FVector2D(-300.0, -540.0), FVector2D(0.0, 1.0), At.Y));

	if (bPumping && ShipKg)
	{
		VisitKg += A9Station::Pump(R, *ShipKg, ShipMax, GoalKg, Dt);
		if (*ShipKg >= FMath::Min(GoalKg, ShipMax) - 0.5f || R.TankKg <= 0.f)
		{
			bPumping = false;
			A9Station::Note(R, FString::Printf(TEXT("Transferred %.0f kg of propellant"), VisitKg));
			Say(TEXT("IS_Full"));
			Tell(FString::Printf(TEXT("Transfer finished. Ship tank %.0f of %.0f kg"), *ShipKg, ShipMax), 7.f);
			Save();
		}
	}
	if (Touch) { Touch->Work(Dt, TouchEye); }
	FuelPanel(Dt);
	PanelClock();
	if (ServiceT >= 0.f)
	{
		ServiceT += Dt / 6.f;
		if (ServiceT >= 1.f)
		{
			ServiceT = -1.f;
			bServiced = true;
			if (UA9MissionProgram* P = GetWorld()->GetSubsystem<UA9MissionProgram>()) { P->Expedition().Battery = 1.f; P->Expedition().Oxygen = 1.f; }
			A9Station::Note(R, TEXT("Ship serviced: batteries charged, air tanks full"));
			Tell(TEXT("Service finished. Batteries and air tanks are full"), 6.f);
			Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kayit"), 0.5f);
		}
	}
	if (!bSawEarth && At.Z < -270.0) { bSawEarth = true; Say(TEXT("IS_EarthCrew")); }

	// Nefesle birlikte çok hafif süzülme.
	const FVector Drift(FMath::PerlinNoise1D(Clock * 0.23f) * 1.6, FMath::PerlinNoise1D(Clock * 0.19f + 20.f) * 1.6, FMath::PerlinNoise1D(Clock * 0.27f + 40.f) * 1.8);
	const FRotator View(ViewPitch + FMath::PerlinNoise1D(Clock * 0.21f + 9.f) * 0.5f, ViewYaw, FMath::PerlinNoise1D(Clock * 0.17f + 3.f) * 1.1f);
	if (bGaze) { TickGaze(Dt); }
	else { Eye->SetRelativeLocationAndRotation(At + Drift, View); }
	if (Hands)
	{
		if (!Carried) { Carried = Part(TEXT("Kasa1")); Carried->SetCastShadow(false); }
		if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *StAsset(FString::Printf(TEXT("%sKasa%d"), StMesh, Hands)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Carried->SetStaticMesh(M); }
		// Kasa önde, dar yüzü ileride taşınır; geçitlerden böyle geçer.
		Carried->SetRelativeLocationAndRotation(At + View.RotateVector(FVector(112, 0, -40)), View.Quaternion());
	}
	if (Carried) { Carried->SetVisibility(Hands != 0); }
	if (Air) { Air->SetVolumeMultiplier(FMath::Max(0.001f, FMath::FInterpTo(Air->VolumeMultiplier, 0.34f * UA9RadioSubsystem::Ambient(this), Dt, 1.5f))); }
	if (PumpSound) { PumpSound->SetVolumeMultiplier(FMath::Max(0.001f, FMath::FInterpTo(PumpSound->VolumeMultiplier, bPumping ? 0.70f * UA9RadioSubsystem::Ambient(this) : 0.f, Dt, 2.f))); }

	NoteLeft -= Dt;
	const float Ship = ShipKg ? *ShipKg : 0.f;
	if (Strip)
	{
		const FString Next = A9Station::NextStep(R, Ship, ShipMax);
		Strip->Set(FString::Printf(TEXT("MERIDIAN STATION   SHIP TANK %.0f%%%s"), Ship / FMath::Max(ShipMax, 1.f) * 100.f, bPumping ? TEXT("   TRANSFER RUNNING") : TEXT("")), Panel == EPanel::Closed ? Next : FString(), FString(), Prompt(), NoteLeft > 0.f ? Note : FString(), false);
	}
	FillPanel();
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { PC->UpdateCameraManager(0.f); }
}

void AA9OrbitalStation::Gaze(bool bOn)
{
	static const TCHAR* const Names[4] = { TEXT("Cerceve"), TEXT("Tutamak"), TEXT("Cam"), TEXT("Sac") };
	if (bOn && Pane.Num() == 0)
	{
		for (const TCHAR* N : Names)
		{
			const FString Root0 = FString::Printf(TEXT("/Game/Aether9/Station/Pencere/SM_PN_%s.SM_PN_%s"), N, N);
			UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Root0, nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!M) { UE_LOG(LogA9Meridian, Error, TEXT("[A9] EKSIK VARLIK: %s"), *Root0); Pane.Reset(); return; }
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
			C->SetMobility(EComponentMobility::Movable);
			C->SetStaticMesh(M);
			C->SetupAttachment(Root);
			// İstasyonun altında, gövdeden uzakta.
			C->SetRelativeLocationAndRotation(DomeAt, FRotator(0.0, DomeYaw, 0.0));
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetCastShadow(false);
			C->RegisterComponent();
			PaneMID.Add(C->CreateDynamicMaterialInstance(0));
			Pane.Add(C);
		}
	}
	if (Pane.Num() == 0) { return; }
	bGaze = bOn;
	GazeFor = 0.f;
	for (UStaticMeshComponent* C : Pane) { C->SetVisibility(bOn); }
	Lean = LeanTo = FVector::ZeroVector;
	Glance = FVector2D::ZeroVector;
	bGlide = false;
	Vel = FVector::ZeroVector;
	if (bOn) { EyeFov = Eye->FieldOfView; }
	Eye->SetFieldOfView(bOn ? 74.f : EyeFov);
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.7f, FLinearColor::Black);
		PC->PlayerCameraManager->SetGameCameraCutThisFrame();
	}
	UE_LOG(LogA9Meridian, Display, TEXT("[A9] SEYIR penceresi %d"), bOn ? 1 : 0);
}

void AA9OrbitalStation::NextPane(int32 By)
{
	// Yandaki pencereye baş çevrilerek geçilir; görüntü kararmaz.
	const double From = bGlide ? GlideTo : Glance.X;
	GlideTo = (FMath::RoundToDouble(From / 60.0) + By) * 60.0;
	bGlide = true;
}

void AA9OrbitalStation::TickGaze(float Dt)
{
	Lean = FMath::VInterpTo(Lean, LeanTo, Dt, 2.2f);
	GazeFor += Dt;
	if (GazeFor > 5.f) { Watch->Sighted(); }                                // ufuk kendi gözüyle görüldü
	const FVector Breath(FMath::PerlinNoise1D(Clock * 0.23f) * 0.5, FMath::PerlinNoise1D(Clock * 0.19f + 20.f) * 0.8, FMath::PerlinNoise1D(Clock * 0.27f + 40.f) * 0.7);
	if (bGlide)
	{
		Glance.X = FMath::FInterpTo(Glance.X, GlideTo, Dt, 3.2f);
		Glance.Y = FMath::FInterpTo(Glance.Y, 0.0, Dt, 2.4f);
		if (FMath::Abs(Glance.X - GlideTo) < 0.05) { bGlide = false; }
	}
	// İlk bakış resimdeki gibi hafif yatıktır; baş çevrilince doğrulur.
	const double Level = FMath::Clamp(1.0 - Glance.Size() / 22.0, 0.0, 1.0), Way = DomeYaw + Glance.X;
	const FQuat Turned = FRotator(0.0, Way, 0.0).Quaternion();
	Eye->SetRelativeLocationAndRotation(DomeAt + Turned.RotateVector(DomeEye + Lean + Breath), FRotator(PanePitch + Glance.Y, Way, -6.0 * FMath::SmoothStep(0.0, 1.0, Level)).Quaternion());
	// İstasyon Dünya'nın gölgesine girince pencerenin güneşi de söner.
	const FVector S = GetActorTransform().InverseTransformVectorNoScale(Sun);
	double High = S.Z;
	if (const IConsoleVariable* Test = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.VistaGunes")); Test && Test->GetFloat() > -90.f) { High = FMath::Sin(FMath::DegreesToRadians(Test->GetFloat())); }
	const float Day = static_cast<float>(FMath::SmoothStep(-0.37, -0.27, High));
	for (UMaterialInstanceDynamic* M : PaneMID) { if (M) { M->SetScalarParameterValue(TEXT("Gun"), Day); } }
}

bool AA9OrbitalStation::Spot(const FString& Name)
{
	struct FSpot { const TCHAR* N; FVector P; float Y, T; };
	static const FSpot L[] = { { TEXT("dugum"), FVector(-95, -95, 30), 40, -6 }, { TEXT("kilit"), FVector(505, -20, 10), 180, 0 }, { TEXT("komuta"), FVector(-245, 0, 12), 180, -4 }, { TEXT("yasam"), FVector(-965, 0, 10), 180, -4 }, { TEXT("yakit"), FVector(0, -260, 10), -90, -3 },
		{ TEXT("kargo"), FVector(0, 250, 10), 90, -3 }, { TEXT("atolye"), FVector(-30, 0, 236), 0, 72 }, { TEXT("kubbe"), FVector(0, 0, -262), 25, -58 }, { TEXT("pencere"), FVector(-400, 40, 40), 90, 2 } };
	for (const FSpot& S : L) { if (Name == S.N) { At = S.P; Vel = FVector::ZeroVector; ViewYaw = S.Y; ViewPitch = S.T; bFree = true; bOpenIn = true; OpenIn = 1.f; return true; } }
	return false;
}

FString AA9OrbitalStation::DebugText() const
{
	const FA9StationRecord& R = Rec();
	return FString::Printf(TEXT("Istasyon: konum %s, elde %d, gemi %.0f kg, depo %.0f kg, alınan %.0f, rafta %d + %d, bekleyen %d, yüklenen %d, teslimat %d, düzey %d, pilot %d, %s"), *At.ToCompactString(), Hands, ShipKg ? *ShipKg : -1.f, R.TankKg, VisitKg,
		A9Station::Count(R, false), A9Station::Count(R, true), R.Arrived.Num(), R.ShipLoad, R.Deliveries, R.Level, PilotStep, Touch ? *Touch->State() : TEXT("dokunma yok"));
}
