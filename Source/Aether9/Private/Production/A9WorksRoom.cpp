// A9WorksRoom.cpp

#include "Production/A9WorksRoom.h"

#include "Player/AstronautPawn.h"
#include "Gamepad/A9PadGuide.h"
#include "Audio/A9AcousticsSubsystem.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Environment/A9Touch.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Moonbase/A9BaseSim.h"
#include "Production/A9Production.h"
#include "Research/A9Tech.h"
#include "Sound/SoundWave.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Floor, Log, All);

namespace
{
	struct FWorksPlace { const TCHAR* Mesh; FVector At; float Yaw; const TCHAR* Machine; FVector3f Light[6]; };
	const FWorksPlace Places[] = {
#include "A9WorksPlaces.inl"
	};
	constexpr float Reach = 190.f, RepairSeconds = 4.f;
	const TCHAR* Klik = TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik");

	FA9BaseRecord& Rec() { return A9LunarMemory::Get().Base; }
	FString Plain(FName N) { return FName::NameToDisplayString(N.ToString(), false); }
	/** SM_A9_WS_MetalFab_Station -> okunur ad. */
	FString Title(FName Machine)
	{
		static const TMap<FName, FString> T = {
			{ TEXT("MCH_WS_Workbench"), TEXT("Workbench") }, { TEXT("MCH_WS_Electronics"), TEXT("Electronics bench") }, { TEXT("MCH_WS_MetalFab"), TEXT("Metal press") }, { TEXT("MCH_WS_3DPrinter"), TEXT("Printer") },
			{ TEXT("MCH_WS_RoboticsBay"), TEXT("Robot bench") }, { TEXT("MCH_HY_VerticalRack"), TEXT("Plant rack") }, { TEXT("MCH_HY_NutrientPump"), TEXT("Nutrient pump") }, { TEXT("MCH_WT_IceExtractor"), TEXT("Ice melter") },
			{ TEXT("MCH_WT_ROSkid"), TEXT("Water filter") }, { TEXT("MCH_WT_Condensation"), TEXT("Air dryer") }, { TEXT("MCH_LS_O2Electrolysis"), TEXT("Oxygen maker") }, { TEXT("MCH_LS_CO2Scrubber"), TEXT("CO2 filter") },
			{ TEXT("MCH_LS_PressureReg"), TEXT("Emergency oxygen") }, { TEXT("MCH_FD_ColdStorage"), TEXT("Freezer") }, { TEXT("MCH_FD_Dehydrator"), TEXT("Food dryer") } };
		const FString* F = T.Find(Machine);
		return F ? *F : Plain(Machine);
	}

	FAutoConsoleCommandWithWorldAndArgs CmdFloor(TEXT("a9.Atolye"), TEXT("Uretim kati: ac | git <x> <y> <yaw> <pitch> | bas | sec <n> | basla <makine> <tarif> | ek <kat 0-11> <bitki> | saat <n> | boz <makine> | durum | cik"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (!World) { return; }
			AA9WorksRoom* G = nullptr;
			for (TActorIterator<AA9WorksRoom> It(World); It; ++It) { G = *It; }
			if (Args.Num() > 1 && Args[0] == TEXT("ac")) { Rec().Floor.HoleMm = 0.f; Rec().Floor.AirKpa = A9Floor::RoomKpa; Rec().Floor.Patches.Reset(); }      // sınama: hava dolu, yamasız
			if (Args.Num() && Args[0] == TEXT("ac") && !G) { G = AA9WorksRoom::Open(World); }
			UE_LOG(LogA9Floor, Display, TEXT("[A9] ATOLYE %s"), G ? *G->Debug(Args) : TEXT("oda kapali"));
		}));
}

AA9WorksRoom::AA9WorksRoom()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
}

AA9WorksRoom* AA9WorksRoom::Open(UWorld* World)
{
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	if (!PC) { return nullptr; }
	auto Mesh = [](const TCHAR* Path) { return LoadObject<UStaticMesh>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet); };
	if (Rec().Floor.bOpen && Rec().Floor.AirKpa < A9Floor::OutKpa) { UE_LOG(LogA9Floor, Display, TEXT("[A9] ATOLYE kapısı kapalı: %.1f kPa"), Rec().Floor.AirKpa); return nullptr; }
	if (!Mesh(TEXT("/Game/Aether9/Production/Room/SM_A9_WR_Kabuk.SM_A9_WR_Kabuk"))) { UE_LOG(LogA9Floor, Warning, TEXT("[A9] ATOLYE modelleri yok")); return nullptr; }
	AA9WorksRoom* G = World->SpawnActor<AA9WorksRoom>(FVector(0.0, 60000.0, -900000.0), FRotator::ZeroRotator);
	if (!G) { return nullptr; }
	auto Put = [G](UStaticMesh* M, const FVector& Where, float InYaw)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(G);
		C->SetStaticMesh(M);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetLightingChannels(false, true, false);
		C->SetupAttachment(G->Root);
		C->SetRelativeLocationAndRotation(Where, FRotator(0.0, InYaw, 0.0));
		C->SetCustomPrimitiveDataVector3(21, G->GetActorLocation());	// oda yansıması: başlangıç noktası ve gücü
		C->SetCustomPrimitiveDataFloat(24, 1.f);
		C->RegisterComponent();
		G->Parts.Add(C);
		return C;
	};
	for (const TCHAR* N : { TEXT("Kabuk"), TEXT("Lamba"), TEXT("Kagit"), TEXT("Kir") }) { if (UStaticMesh* M = Mesh(*FString::Printf(TEXT("/Game/Aether9/Production/Room/SM_A9_WR_%s.SM_A9_WR_%s"), N, N))) { Put(M, FVector::ZeroVector, 0.f); } }
	// Tavanın yan aralıkları açıktı ve dışarısı görünüyordu: arkalarında karanlık bir kablo boşluğu var.
	if (UStaticMesh* Box = Mesh(TEXT("/Engine/BasicShapes/Cube.Cube")))
	{
		UMaterialInterface* Dark = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Cave/Materials/M_MG_Karanlik.M_MG_Karanlik"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		auto Slab = [&](const FVector& At0, const FVector& Size) { UStaticMeshComponent* C = Put(Box, At0, 0.f); C->SetRelativeScale3D(Size / 100.0); if (Dark) { C->SetMaterial(0, Dark); } };
		Slab(FVector(720.0, 0.0, 345.0), FVector(2210.0, 640.0, 6.0));
		for (const double S : { -1.0, 1.0 }) { Slab(FVector(720.0, S * 308.0, 285.0), FVector(2210.0, 6.0, 126.0)); }
	}
	A9Floor::Open(Rec());
	const int32 Era = FMath::Clamp(A9Tech::Era(Rec()), 0, 4);
	UMaterialInterface* Skin[2] = {
		LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Production/Materials/MI_A9_Trim_Metal_T%d.MI_A9_Trim_Metal_T%d"), Era + 1, Era + 1), nullptr, LOAD_NoWarn | LOAD_Quiet),
		LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Production/Materials/MI_A9_Pipe_ColorCoded_T%d.MI_A9_Pipe_ColorCoded_T%d"), Era + 1, Era + 1), nullptr, LOAD_NoWarn | LOAD_Quiet) };
	for (int32 i = 0; i < UE_ARRAY_COUNT(Places); ++i)
	{
		const FWorksPlace& P = Places[i];
		const FString N(P.Mesh), Row(P.Machine);
		UStaticMesh* M = Mesh(*FString::Printf(TEXT("/Game/Aether9/Production/Meshes/%s.%s"), P.Mesh, P.Mesh));
		if (!M) { UE_LOG(LogA9Floor, Warning, TEXT("[A9] ATOLYE model yok: %s"), P.Mesh); continue; }
		UStaticMeshComponent* C = Put(M, P.At, P.Yaw);
		for (int32 k = 0; k < C->GetNumMaterials(); ++k)
		{
			const FString Was = GetNameSafe(C->GetMaterial(k));
			if (Was.Contains(TEXT("Trim_Metal")) && Skin[0]) { C->SetMaterial(k, Skin[0]); } else if (Was.Contains(TEXT("Pipe_ColorCoded")) && Skin[1]) { C->SetMaterial(k, Skin[1]); }
		}
		for (int32 k = 0; k < 6; ++k) { C->SetCustomPrimitiveDataVector3(k * 3, FVector(P.Light[k])); }
		C->SetCustomPrimitiveDataFloat(18, 1.f);
		C->SetCustomPrimitiveDataFloat(19, 1.f);
		FThing T;
		T.Place = i;
		T.Machine = Row.StartsWith(TEXT(">")) ? NAME_None : FName(*Row);
		T.Mesh = C;
		if (N.Contains(TEXT("VerticalRack"))) { G->Racks.Add(G->Things.Num()); }
		G->Things.Add(T);
	}
	// Elle alınan eşya: tezgâhların üstünde. Katılar tezgâhın ölçüsünden (Belge/uretilen.json) gelir.
	G->BuildBots(Skin[0]);
	G->Touch = NewObject<UA9Touch>(G);
	G->Touch->Gravity = 162.f;
	G->Touch->SetupAttachment(G->Root);
	G->Touch->RegisterComponent();
	G->Touch->Solid(FBox(FVector(-360, -290, -30), FVector(1800, 290, 0)));
	for (const double S : { -1.0, 1.0 }) { G->Touch->Solid(FBox(FVector(-360, S > 0 ? 286 : -326, 0), FVector(1800, S > 0 ? 326 : -286, 300))); }
	G->Touch->Solid(FBox(FVector(-325, -281, 82), FVector(-105, -201, 90)));            // tezgâh
	G->Touch->Solid(FBox(FVector(-90, -284, 80), FVector(90, -204, 88)));               // elektronik masası
	const FVector3f Bench[6] = { FVector3f(0.42f, 0.38f, 0.32f), FVector3f(0.23f, 0.21f, 0.17f), FVector3f(0.67f, 0.61f, 0.51f), FVector3f(0.11f, 0.10f, 0.08f), FVector3f(0.83f, 0.75f, 0.64f), FVector3f(0.15f, 0.14f, 0.11f) };
	struct FLay { const TCHAR* Path; FVector At; double Turn; };
	const FLay Lay[] = {
		{ TEXT("/Game/Aether9/Moonbase/Meshes/SM_LN_Fincan.SM_LN_Fincan"), FVector(-128, -222, 94), 40.0 },
		{ TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Dozimetre.SM_AL_Dozimetre"), FVector(-252, -232, 90.5), 78.0 },
		{ TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Telsiz.SM_AL_Telsiz"), FVector(58, -226, 88.5), 100.0 },
		{ TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Kartus.SM_AL_Kartus"), FVector(-62, -224, 88.5), 84.0 } };
	for (const FLay& L : Lay) { const int32 I = G->Touch->Put(L.Path, L.At, FRotator(0.0, L.Turn, 0.0)); G->Touch->Light(I, Bench); }
	G->BuildFuses(Bench);
	auto Loop = [G](const TCHAR* Path, bool bPlaced)
	{
		UAudioComponent* A = NewObject<UAudioComponent>(G);
		if (USoundWave* W = LoadObject<USoundWave>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) { W->bLooping = true; A->SetSound(W); }
		A->SetupAttachment(G->Root);
		A->bAutoActivate = false;
		A->bAllowSpatialization = bPlaced;
		if (bPlaced) { A->bOverrideAttenuation = true; A->AttenuationOverrides.FalloffDistance = 620.f; A->AttenuationOverrides.AttenuationShapeExtents = FVector(90.0); A9Acoustics::Send(A->AttenuationOverrides); }
		A->RegisterComponent();
		return A;
	};
	G->Air = Loop(TEXT("/Game/Aether9/Station/Audio/SW_IS_Hava.SW_IS_Hava"), false);
	G->Air->FadeIn(0.8f, 0.45f);
	G->Hum = Loop(TEXT("/Game/Aether9/Station/Audio/SW_IS_Hava.SW_IS_Hava"), true);
	G->Hum->SetPitchMultiplier(0.55f);
	G->BoardHum = Loop(TEXT("/Game/Aether9/Moonbase/Audio/SW_SG_Ugultu.SW_SG_Ugultu"), true);
	G->BoardHum->SetRelativeLocation(FVector(132.0, -276.0, 150.0));
	G->Hiss = Loop(TEXT("/Game/Aether9/Moonbase/Audio/SW_SG_Kacak.SW_SG_Kacak"), true);
	G->Hiss->AttenuationOverrides.FalloffDistance = 1300.f;

	G->Eye = World->SpawnActor<ACameraActor>();
	UCameraComponent* C = G->Eye->GetCameraComponent();
	C->bConstrainAspectRatio = false;
	C->SetFieldOfView(80.f);
	G->Before = PC->GetViewTarget();
	if (G->Before.IsValid()) { if (const UCameraComponent* Old = G->Before->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Old->PostProcessSettings; } }
	FPostProcessSettings& PP = C->PostProcessSettings;
	PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = true;
	PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = 14.2f;
	PP.AutoExposureBias = 0.f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	G->Eye->Tags.AddUnique(AAstronautPawn::AwayTag);
	PC->SetViewTargetWithBlend(G->Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.9f, FLinearColor::Black); }
	G->Note = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
	if (G->Note) { G->Note->SetVisibility(ESlateVisibility::HitTestInvisible); G->Note->AddToViewport(10); G->Note->bPlate = true; }
	G->bOpen = true;
	A9Floor::bInRoom = true;
	G->Show(0.f);
	UE_LOG(LogA9Floor, Display, TEXT("[A9] ATOLYE açıldı: %d eşya, çağ T%d"), G->Things.Num(), Era + 1);
	return G;
}

// Sigorta panosu: çekmece dolabının üstündeki duvar. Yuvadaki eşya devrenin kendisidir.
namespace
{
	const FVector BoardAt(132.0, -279.0, 150.0);
	const TCHAR* FuseMesh[4] = { nullptr, TEXT("/Game/Aether9/Production/Meshes/SM_A9_SG_Sigorta.SM_A9_SG_Sigorta"), TEXT("/Game/Aether9/Production/Meshes/SM_A9_SG_SigortaYanik.SM_A9_SG_SigortaYanik"), TEXT("/Game/Aether9/Production/Meshes/SM_A9_SG_Tel.SM_A9_SG_Tel") };
}

void AA9WorksRoom::BuildFuses(const FVector3f (&Six)[6])
{
	auto Put = [&](const TCHAR* N, const FVector& Where) -> UStaticMeshComponent*
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Production/Meshes/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { return nullptr; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetStaticMesh(M);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetLightingChannels(false, true, false);
		C->SetupAttachment(Root);
		C->SetRelativeLocationAndRotation(Where, FRotator(0.0, 90.0, 0.0));
		for (int32 k = 0; k < 6; ++k) { C->SetCustomPrimitiveDataVector3(k * 3, FVector(Six[k])); }
		C->SetCustomPrimitiveDataFloat(18, 1.f);
		C->RegisterComponent();
		return C;
	};
	Touch->Room = TEXT("Works");
	Board = Put(TEXT("SM_A9_SG_Pano"), BoardAt);
	if (!Board) { UE_LOG(LogA9Floor, Warning, TEXT("[A9] ATOLYE sigorta panosu yok")); Touch->Recall(); return; }
	Touch->Solid(FBox(FVector(104, -281, 74), FVector(160, -229, 86.5)));                // çekmece dolabının üstü
	FirstFuse = -1;
	for (int32 c = 0; c < A9Floor::Circuits; ++c)
	{
		// Panonun y'si odada -x'tir (90 derece dönük).
		const FVector Seat = BoardAt + FVector(24.0 - 16.0 * c, 7.6, -4.0);
		Lamps.Add(Put(TEXT("SM_A9_SG_Lamba"), BoardAt + FVector(24.0 - 16.0 * c, 5.0, -18.5)));
		Touch->Socket(Seat, FRotator(0.0, 90.0, 0.0), TEXT("SM_A9_SG_"));
		const int32 I = Touch->Put(FuseMesh[1], Seat, FRotator(0.0, 90.0, 0.0));
		if (FirstFuse < 0) { FirstFuse = I; }
		Touch->Light(I, Six);
		Touch->SetMark(I, static_cast<uint8>(EA9Fuse::Good), nullptr);
		if (I >= 0) { Touch->Seat(I, c); }
	}
	for (int32 k = 0; k < 2; ++k) { const int32 I = Touch->Put(FuseMesh[1], FVector(118.0 + k * 7.0, -243.0 - k * 3.0, 88.9), FRotator(90.0, 20.0 + k * 34.0, 0.0)); Touch->Light(I, Six); Touch->SetMark(I, static_cast<uint8>(EA9Fuse::Good), nullptr); }
	{ const int32 I = Touch->Put(FuseMesh[3], FVector(40.0, -222.0, 89.2), FRotator(90.0, 60.0, 0.0)); Touch->Light(I, Six); Touch->SetMark(I, static_cast<uint8>(EA9Fuse::Wire), nullptr); }
	BuildHole(Six);
	Touch->Recall();
	FA9BaseRecord& B = Rec();
	for (int32 i = FirstFuse; i < FirstFuse + A9Floor::Circuits + 3; ++i) { if (Touch->Mark(i) == static_cast<uint8>(EA9Fuse::Blown)) { Touch->SetMark(i, Touch->Mark(i), FuseMesh[2]); } }
	for (int32 c = 0; c < A9Floor::Circuits; ++c)
	{
		const int32 I = Touch->InSocket(c);
		if (I < 0) { A9Floor::SetFuse(B, c, EA9Fuse::Empty); }
		else if (A9Floor::Fuse(B, c) == EA9Fuse::Blown) { Touch->SetMark(I, static_cast<uint8>(EA9Fuse::Blown), FuseMesh[2]); }      // oyuncu yokken erimiş
		else { A9Floor::SetFuse(B, c, static_cast<EA9Fuse>(Touch->Mark(I))); }
	}
	Touch->OnSocket = [this](int32 S, int32 I)
	{
		FA9BaseRecord& R = Rec();
		if (S == HoleSocket) { PlugWith(I); return; }
		const bool bWas = A9Floor::Live(R, S);
		const float Load = bWas ? A9Floor::Load(R, S) : 0.f;
		A9Floor::SetFuse(R, S, I < 0 ? EA9Fuse::Empty : static_cast<EA9Fuse>(Touch->Mark(I)));
		// Yük altında çekilen sigorta kıvılcım atar.
		if (I < 0 && Load > 0.3f) { Sound(TEXT("/Game/Aether9/Moonbase/Audio/SW_SG_Ark"), FMath::Clamp(0.25f + Load * 0.12f, 0.25f, 0.8f), 1.f, BoardAt); Spark = 0.12f; }
	};
}

// ---------------------------------------------------------------- duvardaki delik
namespace
{
	// Makinelerin üstünde, gözün ilk bakmadığı yerler: kulak ve kağıt bulur.
	const FVector HoleAt[A9Floor::HoleSpots] = { FVector(-150, 284, 222), FVector(470, -284, 206), FVector(700, 284, 204), FVector(860, -284, 206), FVector(1290, -284, 206), FVector(1480, 284, 204) };
	/** Eşyanın 60 mm deliği kapatma payı ve dayandığı saat. */
	FVector2f Cover(const FString& N)
	{
		if (N.Contains(TEXT("Kagit"))) { return FVector2f(0.80f, 0.025f); }                          // bir buçuk dakikada yırtılır
		if (N.Contains(TEXT("Fincan"))) { return FVector2f(0.93f, 2.0f); }                            // düz ağız, basınç bastırır
		if (N.Contains(TEXT("Kartus")) || N.Contains(TEXT("Dozimetre"))) { return FVector2f(0.72f, 1.0f); }
		if (N.Contains(TEXT("Telsiz"))) { return FVector2f(0.60f, 1.0f); }
		if (N.Contains(TEXT("Sigorta"))) { return FVector2f(0.20f, 0.5f); }                           // yuvarlak gövde boşluk bırakır
		return FVector2f(0.1f, 0.2f);
	}
}

void AA9WorksRoom::BuildHole(const FVector3f (&Six)[6])
{
	for (int32 k = 0; k < 2; ++k)
	{
		const int32 I = Touch->Put(TEXT("/Game/Aether9/Production/Meshes/SM_A9_SG_Kagit.SM_A9_SG_Kagit"), k ? FVector(-178, -214, 90.4) : FVector(-24, -220, 88.4), FRotator(90.0, k ? 24.0 : -14.0, 0.0));
		Touch->Light(I, Six);
	}
	HoleSocket = Touch->Socket(HoleAt[0], FRotator::ZeroRotator, TEXT(""));
	Touch->Shut(HoleSocket, true);
	Touch->Wind = [this](int32 Item, const FVector& Where)
	{
		const FA9BaseRecord& B = Rec();
		if (B.Floor.HoleMm <= 0.f || !Touch->Name(Item).Contains(TEXT("Kagit"))) { return FVector::ZeroVector; }
		const FVector To = GetActorLocation() + HoleAt[B.Floor.HoleSpot % A9Floor::HoleSpots] - Where;
		return To.GetSafeNormal() * FMath::Min(A9Floor::LeakPull(B, static_cast<float>(To.Size())), 900.f);
	};
}

void AA9WorksRoom::PlugWith(int32 Item)
{
	FA9FloorRecord& F = Rec().Floor;
	const FVector2f C = Item >= 0 ? Cover(Touch->Name(Item)) : FVector2f(0.f, 0.f);
	F.Plug = C.X; F.PlugHours = C.Y;
	if (Item >= 0) { Sound(TEXT("/Game/Aether9/Moonbase/Audio/SW_SG_Emme"), 0.8f, 1.f, HoleAt[F.HoleSpot % A9Floor::HoleSpots]); }
}

bool AA9WorksRoom::AtHole() const
{
	const FA9FloorRecord& F = Rec().Floor;
	if (F.HoleMm <= 0.f || !Eye) { return false; }
	const FVector To = GetActorLocation() + HoleAt[F.HoleSpot % A9Floor::HoleSpots] - Eye->GetActorLocation();
	return To.Size() < 215.0 && FVector::DotProduct(To.GetSafeNormal(), Eye->GetActorForwardVector()) > 0.93;
}

void AA9WorksRoom::ShowHole(float Dt)
{
	if (HoleSocket < 0) { return; }
	FA9FloorRecord& F = Rec().Floor;
	auto Put = [&](const TCHAR* N, int32 Spot) -> UStaticMeshComponent*
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Production/Meshes/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { return nullptr; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetStaticMesh(M);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetLightingChannels(false, true, false);
		C->SetupAttachment(Root);
		C->SetRelativeLocationAndRotation(HoleAt[Spot], FRotator(0.0, HoleAt[Spot].Y < 0 ? 90.0 : -90.0, 0.0));
		for (int32 k = 0; k < 6; ++k) { C->SetCustomPrimitiveDataVector3(k * 3, FVector(0.16)); }
		C->SetCustomPrimitiveDataFloat(18, 1.f);
		C->RegisterComponent();
		return C;
	};
	for (; PatchShown < F.Patches.Num(); ++PatchShown) { Put(TEXT("SM_A9_SG_Yama"), F.Patches[PatchShown] % A9Floor::HoleSpots); }
	const bool bHole = F.HoleMm > 0.f;
	if (bHole && !Hole)
	{
		const FVector At0 = HoleAt[F.HoleSpot % A9Floor::HoleSpots];
		Hole = Put(TEXT("SM_A9_SG_Delik"), F.HoleSpot % A9Floor::HoleSpots);
		Touch->MoveSocket(HoleSocket, At0 + FVector(0, At0.Y < 0 ? 2.5 : -2.5, 0), FRotator(0.0, At0.Y < 0 ? 90.0 : -90.0, 0.0));
		Touch->Shut(HoleSocket, false);
		if (const int32 I = Touch->InSocket(HoleSocket); I >= 0) { Touch->Seat(I, HoleSocket); }
		if (Hiss) { Hiss->SetRelativeLocation(At0); }
	}
	else if (!bHole && Hole) { Hole->DestroyComponent(); Hole = nullptr; Touch->Shut(HoleSocket, true); Touch->Drop(HoleSocket); }
	if (bHole && F.Plug <= 0.f && Touch->InSocket(HoleSocket) >= 0 && F.HoleHours > 0.f && bPlugged) { Touch->Drop(HoleSocket); Sound(TEXT("/Game/Aether9/Moonbase/Audio/SW_DK_Kagit_1"), 0.9f, 0.8f, HoleAt[F.HoleSpot % A9Floor::HoleSpots]); }     // kapak dayanamadı
	bPlugged = F.Plug > 0.f;
	if (Hiss)
	{
		// Tıslama akışla orantılı; kapak onu boğar.
		const float Loud = bHole ? FMath::Clamp(A9Floor::LeakFlow(Rec()) / 0.43f, 0.f, 1.2f) * FMath::Clamp(F.AirKpa / A9Floor::RoomKpa, 0.2f, 1.f) : 0.f;
		if (Loud > 0.01f) { if (!Hiss->IsPlaying()) { Hiss->Play(); } Hiss->SetVolumeMultiplier(0.10f + 0.75f * Loud); Hiss->SetPitchMultiplier(1.f + 0.25f * F.Plug); }
		else if (Hiss->IsPlaying()) { Hiss->Stop(); }
	}
	if (F.HoleMm > 0.f || F.AirKpa < A9Floor::RoomKpa) { TArray<FString> News; A9Floor::Air(Rec(), Dt / 3600.f, News); if (News.Num()) { Said = News.Last(); SaidFor = 6.f; } }
	if (F.AirKpa < A9Floor::OutKpa && !bFixed) { Leave(); }
}

void AA9WorksRoom::ShowFuses(float Dt, bool bGrid)
{
	if (!Board || FirstFuse < 0) { return; }
	FA9BaseRecord& B = Rec();
	float Hot = 0.f;
	for (int32 c = 0; c < A9Floor::Circuits; ++c)
	{
		const int32 I = Touch->InSocket(c);
		const EA9Fuse F = A9Floor::Fuse(B, c);
		if (I >= 0 && F == EA9Fuse::Blown && Touch->Mark(I) == static_cast<uint8>(EA9Fuse::Good))
		{
			Touch->SetMark(I, static_cast<uint8>(EA9Fuse::Blown), FuseMesh[2]);
			Sound(TEXT("/Game/Aether9/Moonbase/Audio/SW_SG_Yan"), 0.9f, 1.f, BoardAt);
			Spark = 0.09f;
		}
		const bool bLive = bGrid && A9Floor::Live(B, c);
		const float Q = A9Floor::Heat(B, c);
		if (bLive) { Hot = FMath::Max(Hot, Q); }
		// Yeşil: akım var. Sarı: tel ısınıyor. Kırmızı: erimiş. Sönük: boş yuva ya da şebeke yok.
		if (Lamps.IsValidIndex(c) && Lamps[c]) { Lamps[c]->SetCustomPrimitiveDataFloat(19, F == EA9Fuse::Blown && bGrid ? 3.f : (!bLive ? 0.f : (Q > 0.35f ? 2.f : 1.f))); }
	}
	// Uğultu sıcaklıkla yükselir: göz başka yerdeyken kulak haber verir.
	const float Want = Hot > 0.05f ? FMath::Clamp(Hot, 0.f, 1.2f) : 0.f;
	Buzz = FMath::FInterpTo(Buzz, Want, Dt, 2.f);
	if (BoardHum)
	{
		if (Buzz > 0.03f) { if (!BoardHum->IsPlaying()) { BoardHum->Play(); } BoardHum->SetVolumeMultiplier(0.15f + 0.75f * Buzz); BoardHum->SetPitchMultiplier(0.96f + 0.10f * Buzz); }
		else if (BoardHum->IsPlaying()) { BoardHum->Stop(); }
	}
	Spark = FMath::Max(0.f, Spark - Dt);
}

void AA9WorksRoom::Leave()
{
	if (!bOpen) { return; }
	bOpen = false;
	A9Floor::bInRoom = false;
	if (Touch) { Touch->Remember(); }
	A9LunarMemory::Save();
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.7f, FLinearColor::Black); }
	}
	Destroy();
}

void AA9WorksRoom::EndPlay(const EEndPlayReason::Type Reason)
{
	A9Floor::bInRoom = false;
	if (Note) { Note->RemoveFromParent(); Note = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	Super::EndPlay(Reason);
}

void AA9WorksRoom::Sound(const TCHAR* Path, float Volume, float InPitch, const FVector& Where) const
{
	if (USoundBase* W = LoadObject<USoundBase>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySoundAtLocation(this, W, GetActorLocation() + Where, Volume, InPitch, 0.f, A9Acoustics::Near(this)); }
}

// ---------------------------------------------------------------- neye bakıyor
void AA9WorksRoom::Look()
{
	const int32 WasNear = Near, WasBed = Bed;
	Near = Bed = -1;
	const FVector Dir = FRotator(Pitch, Yaw, 0.f).Vector();
	float Best = 0.72f;
	for (int32 i = 0; i < Things.Num(); ++i)
	{
		if (Things[i].Machine.IsNone() && !Racks.Contains(i)) { continue; }
		FVector Aim = Places[Things[i].Place].At;
		Aim.Z = FMath::Clamp(At.Z + Dir.Z * 120.0, 40.0, 210.0);
		const FVector To = Aim - At;
		if (To.Size2D() > Reach + 60.f) { continue; }
		const float Dot = static_cast<float>(FVector::DotProduct(To.GetSafeNormal2D(), Dir.GetSafeNormal2D()));
		if (Dot > Best) { Best = Dot; Near = i; }
	}
	if (const int32 Rack = Racks.IndexOfByKey(Near); Rack != INDEX_NONE)
	{
		// Rafın katı bakış yüksekliğinden: ön yüz yaklaşık bir metre ötede.
		const double Face = FMath::Max(60.0, FMath::Abs(Places[Things[Near].Place].At.Y - At.Y) - 25.0);
		const double Z = At.Z + Face * FMath::Tan(FMath::DegreesToRadians(static_cast<double>(Pitch)));
		Bed = Rack * 4 + FMath::Clamp(FMath::FloorToInt32((Z - 32.0) / 48.0), 0, 3);
	}
	if (Near != WasNear || Bed != WasBed) { Choice = 0; Work = 0.f; }
}

void AA9WorksRoom::Use()
{
	FA9BaseRecord& B = Rec();
	if (Near < 0) { return; }
	const FVector Where = Places[Things[Near].Place].At + FVector(0, 0, 110);
	const int32 Era = A9Tech::Era(B);
	FString Why;
	if (Bed >= 0)
	{
		const FA9BedSave Was = B.Floor.Beds[Bed];
		if (Was.Crop.IsNone())
		{
			const TArray<FName> L = A9Floor::Crops(Era);
			if (L.Num() && A9Floor::Sow(B, Bed, L[Choice % L.Num()], Why)) { Why = TEXT("Sown"); Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Ornek"), 0.45f, 1.1f, Where); }
		}
		else if (A9Floor::Growth(Was) >= 1.f)
		{
			const FA9CropData* C = A9Floor::Crop(Was.Crop);
			const float Kg = A9Floor::Harvest(B, Bed);
			Why = FString::Printf(TEXT("%s: %.1f kg picked"), C ? *C->DisplayName.ToString() : TEXT(""), Kg);
			Rustle = 1.f;
			Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Ornek"), 0.5f, 0.85f, Where);
		}
	}
	else
	{
		const FName M = Things[Near].Machine;
		const TArray<FName> L = A9Floor::Recipes(M, Era);
		if (!L.Num()) { return; }
		if (A9Floor::Start(B, M, L[Choice % L.Num()], Why)) { Why = TEXT("Started"); Sound(Klik, 0.4f, 0.7f, Where); } else { Sound(Klik, 0.25f, 0.45f, Where); }
	}
	Said = Why;
	SaidFor = 3.f;
}

void AA9WorksRoom::Keys(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return true; } } return false; };
	auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.12f ? V : 0.f; };
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	Yaw = FRotator::NormalizeAxis(Yaw + MX * 1.4f + Axis(EKeys::Gamepad_RightX) * 95.f * Dt);
	Pitch = FMath::Clamp(Pitch + MY * 1.4f + Axis(EKeys::Gamepad_RightY) * 70.f * Dt, -80.f, 80.f);
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, TEXT("Works"), {
			{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Walk") },
			{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
			{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), TEXT("Use, or hold to work") },
			{ { EKeys::Gamepad_RightTrigger }, TEXT("LMB"), TEXT("Pick up") },
			{ { EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder }, TEXT("1 / 2"), TEXT("Previous / next choice") },
			{ { EKeys::Gamepad_FaceButton_Right }, TEXT("Q"), TEXT("Exit") } }, 2);
	}
	if (Hit({ EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { Leave(); return; }
	const float Ahead = FMath::Clamp((Held({ EKeys::W, EKeys::Up }) ? 1.f : 0.f) - (Held({ EKeys::S, EKeys::Down }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftY), -1.f, 1.f);
	const float Side = FMath::Clamp((Held({ EKeys::D, EKeys::Right }) ? 1.f : 0.f) - (Held({ EKeys::A, EKeys::Left }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftX), -1.f, 1.f);
	// Ay'da içeride yürüyüş: hızlanma ve duruş ağırdır, hız Dünya'dakinden düşük.
	const FVector Want = FRotator(0.f, Yaw, 0.f).RotateVector(FVector(Ahead, Side, 0.f)).GetClampedToMaxSize(1.0) * 135.0;
	Speed = FMath::Lerp(Speed, Want, 1.0 - FMath::Exp(-Dt * 4.5));
	FVector Next = At + Speed * Dt;
	Next.X = FMath::Clamp(Next.X, -305.0, 1750.0);
	const bool bDoor = FMath::Abs(Next.X - 360.0) < 34.0 || FMath::Abs(Next.X - 1080.0) < 34.0;
	if (bDoor && FMath::Abs(Next.Y) > 56.0)
	{
		// Bölme duvarı: kapının yanından girilmez; içindeyken kenara değilse geri itilir.
		if (FMath::Abs(At.X - 360.0) < 34.0 || FMath::Abs(At.X - 1080.0) < 34.0) { Next.Y = FMath::Clamp(Next.Y, -56.0, 56.0); } else { Next.X = At.X; Speed.X = 0.0; }
	}
	Next.Y = FMath::Clamp(Next.Y, -125.0, 125.0);
	Step += static_cast<float>(FVector::Dist2D(Next, At));
	if (Step > 78.f) { Step = 0.f; Sound(TEXT("/Game/Aether9/Immersion/Audio/SW_IM_Citirti_1"), 0.12f, FMath::FRandRange(0.6f, 0.72f), FVector(Next.X, Next.Y, 5.0)); }
	At = Next;

	Look();
	if (Touch && Hit({ EKeys::LeftMouseButton, EKeys::Gamepad_RightTrigger })) { Touch->Grab(Eye); }
	if (Hit({ EKeys::One, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftShoulder })) { Choice = Choice > 0 ? Choice - 1 : 11 * 10 * 9 - 1; Sound(Klik, 0.12f, 1.2f, At); }
	if (Hit({ EKeys::Two, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_RightShoulder })) { ++Choice; Sound(Klik, 0.12f, 1.3f, At); }
	const bool bHold = Held({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom });
	const FA9MachineSave* M = Near >= 0 && Bed < 0 ? A9Floor::Find(Rec(), Things[Near].Machine) : nullptr;
	const bool bBroken = M && M->State == static_cast<uint8>(EA9MachineState::Faulted);
	if (AtHole())
	{
		// Macun yalnız akım kesilince tutar: önce kapat, sonra yapıştır.
		if (bHold && Rec().Floor.Plug >= 0.5f)
		{
			const float Was = Work;
			Work += Dt;
			if (FMath::FloorToInt32(Was * 1.3f) != FMath::FloorToInt32(Work * 1.3f)) { Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Ornek"), 0.35f, FMath::FRandRange(0.7f, 0.9f), At); }
			if (Work >= RepairSeconds) { Work = 0.f; FString Why; Said = A9Floor::Patch(Rec(), Why) ? FString(TEXT("Sealed")) : Why; SaidFor = 3.f; }
		}
		else if (Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom })) { FString Why; A9Floor::Patch(Rec(), Why); Said = Why; SaidFor = 3.f; }
	}
	else if (bBroken)
	{
		// Tamir bir tuş değil bir iştir: basılı tutulur, sesi duyulur, bırakılırsa geri kalmaz.
		if (bHold)
		{
			const float Was = Work;
			Work += Dt;
			if (FMath::FloorToInt32(Was * 1.6f) != FMath::FloorToInt32(Work * 1.6f)) { Sound(Klik, 0.4f, FMath::FRandRange(0.5f, 0.75f), Places[Things[Near].Place].At + FVector(0, 0, 90)); }
			if (Work >= RepairSeconds) { Work = 0.f; FString Why; Said = A9Floor::Repair(Rec(), Things[Near].Machine, Why) ? FString(TEXT("Repaired")) : Why; SaidFor = 3.f; }
		}
	}
	else if (Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom })) { Use(); }
}

// ---------------------------------------------------------------- görünen durum
void AA9WorksRoom::Plants()
{
	const FA9FloorRecord& F = Rec().Floor;
	// Yalnız ekim, evre, sağlık ya da el sallaması değişince yeniden kurulur.
	uint32 Now = GetTypeHash(FMath::RoundToInt32(Rustle * 8.f));
	for (const FA9BedSave& X : F.Beds) { Now = HashCombine(Now, HashCombine(GetTypeHash(X.Crop), GetTypeHash(FMath::RoundToInt32(A9Floor::Growth(X) * 24.f) * 100 + FMath::RoundToInt32(X.Health * 10.f)))); }
	Now = HashCombine(Now, GetTypeHash(Rustle > 0.f ? Bed : -1));
	if (Now == Drawn) { return; }
	Drawn = Now;
	for (auto& G : Green) { if (G.Value) { G.Value->ClearInstances(); } }
	for (int32 b = 0; b < F.Beds.Num(); ++b)
	{
		const FA9BedSave& X = F.Beds[b];
		const FA9CropData* C = A9Floor::Crop(X.Crop);
		if (!C || !Racks.IsValidIndex(b / 4)) { continue; }
		const float Grown = A9Floor::Growth(X), Four = Grown * 4.f;
		const int32 Stage = FMath::Clamp(FMath::FloorToInt32(Four), 0, 3) + 1;
		const FName Key(*FString::Printf(TEXT("%s_S%d"), *C->StagesMeshPrefix.ToString(), Stage));
		TObjectPtr<UInstancedStaticMeshComponent>& I = Green.FindOrAdd(Key);
		if (!I)
		{
			UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Production/Crops/%s.%s"), *Key.ToString(), *Key.ToString()), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!M) { UE_LOG(LogA9Floor, Warning, TEXT("[A9] ATOLYE bitki yok: %s"), *Key.ToString()); continue; }
			I = NewObject<UInstancedStaticMeshComponent>(this);
			I->SetStaticMesh(M);
			I->SetMobility(EComponentMobility::Movable);
			I->SetNumCustomDataFloats(3);
			I->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			I->SetCastShadow(false);
			I->SetLightingChannels(false, true, false);
			I->SetupAttachment(Root);
			for (int32 k = 0; k < 6; ++k) { I->SetCustomPrimitiveDataVector3(k * 3, FVector(Places[Things[Racks[0]].Place].Light[k]) * 1.6); }
			I->SetCustomPrimitiveDataFloat(18, 1.f);
			I->RegisterComponent();
		}
		const FWorksPlace& P = Places[Things[Racks[b / 4]].Place];
		const FTransform Rack(FRotator(0.0, P.Yaw, 0.0), P.At);
		const double Tall = FMath::Max(1.0, I->GetStaticMesh()->GetBoundingBox().GetSize().Z), Fit = FMath::Min(1.0, 31.0 / Tall) * FMath::Lerp(0.72, 1.0, static_cast<double>(FMath::Frac(FMath::Min(Four, 3.999f))));
		for (int32 i = 0; i < 6; ++i)
		{
			for (int32 j = 0; j < 2; ++j)
			{
				const FVector Local(-13.0 + j * 26.0, -68.0 + i * 27.2, 32.0 + (b % 4) * 48.0 + 11.4);
				const FTransform T = FTransform(FRotator(0.0, (i * 77 + j * 40 + b * 13) % 360, 0.0), Local, FVector(Fit * (0.92 + 0.02 * ((i * 5 + j * 3 + b) % 5)))) * Rack;
				const int32 N = I->AddInstance(T, false);
				I->SetCustomDataValue(N, 0, X.Health);
				I->SetCustomDataValue(N, 1, b == Bed ? Rustle : 0.f);
				I->SetCustomDataValue(N, 2, FMath::Frac((i * 7 + j * 3 + b) * 0.37f), true);
			}
		}
	}
}

void AA9WorksRoom::Show(float Dt)
{
	if (Eye && !bFixed)
	{
		const double Bob = FMath::Sin(Step / 78.0 * PI) * 1.6 * FMath::Min(1.0, Speed.Size2D() / 120.0);
		Eye->SetActorLocationAndRotation(GetActorLocation() + At + FVector(0, 0, Bob), FRotator(Pitch, Yaw, 0.f));
	}
	FA9BaseRecord& B = Rec();
	const int32 Era = A9Tech::Era(B);
	const bool bPower = TestPower >= 0 ? TestPower > 0 : (A9Base::Powered(B, EA9Building::Storage) || bFixed);
	// Elektrik gidince lambalar bir an titrer ve söner; pilli kırmızı acil lamba kalır (malzemede).
	const bool bLight = bPower && A9Floor::Live(B, 0);
	Juice = FMath::FInterpConstantTo(Juice, bLight ? 1.f : 0.f, Dt, bLight ? 1.6f : 2.4f);
	const float Room = Spark > 0.f ? 1.35f : Juice > 0.01f && Juice < 0.99f ? Juice * (FMath::Sin(Clock * 47.f) > -0.35f ? 1.f : 0.25f) : Juice;
	for (UStaticMeshComponent* C : Parts) { if (C) { C->SetCustomPrimitiveDataFloat(18, Room); } }
	if (Room != RoomLit)
	{
		RoomLit = Room;
		if (Board) { Board->SetCustomPrimitiveDataFloat(18, Room); }
		if (Touch) { Touch->Power(Room); }
	}
	// Elinle geçerken yapraklar oynar.
	const bool bBrush = Bed >= 0 && Speed.Size2D() > 40.0 && FMath::Abs(At.Y) > 95.0;
	Rustle = bBrush ? FMath::Min(1.f, Rustle + Dt * 3.f) : FMath::Max(0.f, Rustle - Dt * 0.8f);
	int32 Loud = -1;
	double LoudAt = 1.0e9;
	for (int32 i = 0; i < Things.Num(); ++i)
	{
		const FWorksPlace& P = Places[Things[i].Place];
		const FString Row(P.Machine), N(P.Mesh);
		// Bağlı parça (kafa, pres, çekmece) sahibinin durumunu izler.
		const FThing* Own = &Things[i];
		if (Row.StartsWith(TEXT(">"))) { const FString Host = TEXT("SM_A9_") + Row.Mid(1); for (const FThing& T : Things) { if (Host == Places[T.Place].Mesh) { Own = &T; break; } } }
		const FA9MachineSave* M = Own->Machine.IsNone() ? nullptr : A9Floor::Find(B, Own->Machine);
		const bool bKnown = !M || A9Floor::Unlocked(Own->Machine, Era);
		const bool bRun = M && M->State == static_cast<uint8>(EA9MachineState::Running);
		float Lamp = 0.f;
		const bool bOn = bPower && (Own->Machine.IsNone() || A9Floor::Live(B, A9Floor::CircuitOf(Own->Machine)));
		if (bOn && bKnown) { Lamp = !M ? 1.f : (M->State == static_cast<uint8>(EA9MachineState::Faulted) ? 3.f : (M->State == static_cast<uint8>(EA9MachineState::Starved) || M->Condition < 40.f ? 2.f : 1.f)); }
		UStaticMeshComponent* C = Things[i].Mesh;
		C->SetCustomPrimitiveDataFloat(18, Room);
		C->SetCustomPrimitiveDataFloat(19, Lamp);
		if (N.EndsWith(TEXT("_Kafa")))      // yazıcının başı: iş sürerken tablanın üstünde satır satır gezer, iş ilerledikçe yükselir
		{
			const FA9RecipeData* R = bRun ? A9Floor::Recipe(M->Recipe) : nullptr;
			const float Done = R ? M->Minutes / FMath::Max(R->DurationMinutes, 1.f) : 0.f;
			const FVector Off = bRun && bOn ? FVector(8.0 * FMath::Sin(Clock * 0.7), 14.0 * FMath::Sin(Clock * 3.1), 10.0 * Done) : FVector::ZeroVector;
			C->SetRelativeLocation(P.At + FRotator(0.0, P.Yaw, 0.0).RotateVector(Off));
		}
		else if (N.EndsWith(TEXT("_Baski"))) { const float T = FMath::Frac(Clock * 0.35f); C->SetRelativeLocation(P.At - FVector(0, 0, bRun && bOn ? 9.0 * FMath::Square(FMath::Max(0.f, FMath::Sin(T * PI))) : 0.0)); }
		else if (N.EndsWith(TEXT("_Cekmece")))
		{
			Drawer = FMath::FInterpTo(Drawer, FVector::Dist2D(At, P.At) < 150.0 && FVector::DotProduct((P.At - At).GetSafeNormal2D(), FRotator(0.f, Yaw, 0.f).Vector()) > 0.9 ? 1.f : 0.f, Dt, 3.f);
			C->SetRelativeLocation(P.At + FRotator(0.0, P.Yaw, 0.0).RotateVector(FVector(26.0 * Drawer, 0, 0)));
		}
		if (bRun && bOn) { const double D = FVector::Dist2D(P.At, At); if (D < LoudAt) { LoudAt = D; Loud = i; } }
	}
	if (Hum)
	{
		if (Loud >= 0) { Hum->SetRelativeLocation(Places[Things[Loud].Place].At + FVector(0, 0, 90)); if (!Hum->IsPlaying()) { Hum->FadeIn(0.5f, 0.6f); } }
		else if (Hum->IsPlaying()) { Hum->FadeOut(0.5f, 0.f); }
	}
	Plants();
	ShowFuses(Dt, bPower);
	ShowHole(Dt);
	if (!bOpen) { return; }
	TickBots(Dt, bPower && A9Floor::Live(B, 3));
}

void AA9WorksRoom::Words()
{
	if (!Note) { return; }
	const FA9BaseRecord& B = Rec();
	const int32 Era = A9Tech::Era(B);
	Note->Strip.Reset();
	if (SaidFor > 0.f && !Said.IsEmpty()) { Note->Strip = { Said }; }
	else if (AtHole()) { Note->Strip = { FString::Printf(TEXT("%.0f kPa"), B.Floor.AirKpa), Work > 0.f ? FString::Printf(TEXT("%.0f %%"), Work / RepairSeconds * 100.f) : FString(B.Floor.Plug >= 0.5f ? TEXT("Hold E: Seal the hole") : TEXT("Air rushes out here. Cover the hole")) }; }
	else if (Bed >= 0 && B.Floor.Beds.IsValidIndex(Bed))
	{
		const FA9BedSave& X = B.Floor.Beds[Bed];
		if (const FA9CropData* C = A9Floor::Crop(X.Crop))
		{
			const float Grown = A9Floor::Growth(X);
			Note->Strip = { FString::Printf(TEXT("%s     %.0f %% grown%s"), *C->DisplayName.ToString(), Grown * 100.f, X.Health < 0.5f ? TEXT("     the leaves hang") : TEXT("")),
				Grown >= 1.f ? FString(TEXT("E: Pick")) : FString::Printf(TEXT("%.0f hours to go"), (1.f - Grown) * C->GrowthHours) };
		}
		else
		{
			const TArray<FName> L = A9Floor::Crops(Era);
			const FA9CropData* Pick = L.Num() ? A9Floor::Crop(L[Choice % L.Num()]) : nullptr;
			Note->Strip = { Pick ? FString::Printf(TEXT("%s     %.0f hours, %.1f kg"), *Pick->DisplayName.ToString(), Pick->GrowthHours, Pick->HarvestYieldKg) : FString(TEXT("No seeds")), TEXT("1 / 2: other seeds      E: Sow") };
		}
	}
	else if (Near >= 0)
	{
		const FName Id = Things[Near].Machine;
		const FA9MachineSave* M = B.Floor.Machines.FindByPredicate([Id](const FA9MachineSave& S) { return S.Machine == Id; });
		const FA9MachineData* D = A9Floor::Machine(Id);
		if (M && D)
		{
			const FString Name = Title(Id);
			if (!A9Floor::Unlocked(Id, Era)) { Note->Strip = { Name, TEXT("Not developed yet. See the research board") }; }
			else if (M->State == static_cast<uint8>(EA9MachineState::Faulted)) { Note->Strip = { FString::Printf(TEXT("%s     worn out"), *Name), Work > 0.f ? FString::Printf(TEXT("%.0f %%"), Work / RepairSeconds * 100.f) : FString(TEXT("Hold E: Repair")) }; }
			else if (!M->Recipe.IsNone())
			{
				const FA9RecipeData* R = A9Floor::Recipe(M->Recipe);
				Note->Strip = { FString::Printf(TEXT("%s     %s"), *Name, R ? *R->DisplayName.ToString() : TEXT("")),
					M->State == static_cast<uint8>(EA9MachineState::Starved) ? FString(TEXT("Waiting for power")) : FString::Printf(TEXT("%.0f minutes to go"), R ? FMath::Max(0.f, R->DurationMinutes - M->Minutes) : 0.f) };
			}
			else
			{
				const TArray<FName> L = A9Floor::Recipes(Id, Era);
				const FA9RecipeData* R = L.Num() ? A9Floor::Recipe(L[Choice % L.Num()]) : nullptr;
				Note->Strip = { FString::Printf(TEXT("%s     condition %.0f %%"), *Name, M->Condition), R ? FString::Printf(TEXT("%s%s"), L.Num() > 1 ? TEXT("1 / 2: other work      ") : TEXT(""), *FString::Printf(TEXT("E: %s"), *R->DisplayName.ToString())) : FString() };
				if (!R) { Note->Strip.SetNum(1); }
			}
		}
	}
	else if (Clock < 6.f) { Note->Strip = { TEXT("W A S D: walk      Q: Leave the room") }; }
	Note->Redraw();
}

void AA9WorksRoom::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bOpen || !Eye) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;
	SaidFor = FMath::Max(0.f, SaidFor - Dt);
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	if (!(Menu && Menu->IsMenuOpen())) { Keys(Dt); }
	if (!bOpen) { return; }
	Show(Dt);
	if (Touch) { Touch->Work(Dt, Eye); }
	Words();
}

FString AA9WorksRoom::Debug(const TArray<FString>& Args)
{
	FA9BaseRecord& B = Rec();
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	FString Why;
	auto F = [&Args](int32 i) { return Args.IsValidIndex(i) ? FCString::Atof(*Args[i]) : 0.f; };
	if (A == TEXT("git") && Args.Num() > 4) { At = FVector(F(1), F(2), 168.0); Yaw = F(3); Pitch = F(4); Speed = FVector::ZeroVector; Look(); }
	else if (A == TEXT("bas")) { Use(); Why = Said; }
	else if (A == TEXT("sec")) { Choice = FMath::Max(0, FMath::RoundToInt32(F(1))); }
	else if (A == TEXT("basla") && Args.Num() > 2) { A9Floor::Start(B, FName(*Args[1]), FName(*Args[2]), Why); }
	else if (A == TEXT("ek") && Args.Num() > 2) { A9Floor::Sow(B, FCString::Atoi(*Args[1]), FName(*Args[2]), Why); }
	else if (A == TEXT("guc") && Args.Num() > 1) { TestPower = FCString::Atoi(*Args[1]); }	// yalnız sınama: 0 kesik, 1 var, -1 gerçek
	else if (A == TEXT("saat")) { TArray<FString> News; for (float t = 0.f; t < F(1); t += 0.25f) { A9Floor::Tick(B, 0.25f, true, News); } Why = FString::Join(News, TEXT(" | ")); }
	else if (A == TEXT("boz") && Args.Num() > 1) { if (FA9MachineSave* M = A9Floor::Find(B, FName(*Args[1]))) { M->Condition = 15.f; M->State = static_cast<uint8>(EA9MachineState::Faulted); } }
	else if (A == TEXT("tamir") && Args.Num() > 1) { A9Floor::Repair(B, FName(*Args[1]), Why); }
	else if (A == TEXT("al") && Touch) { Touch->Grab(Eye); }
	else if (A == TEXT("el") && Touch) { if (Eye) { Eye->SetActorLocationAndRotation(GetActorLocation() + At, FRotator(Pitch, Yaw, 0.f)); } Touch->Hand(FCString::Atoi(Args.IsValidIndex(1) ? *Args[1] : TEXT("0")), Eye); }
	else if (A == TEXT("robot")) { return BotState(); }
	else if (A == TEXT("delik")) { A9Floor::Puncture(B, F(1) > 1.f ? F(1) : 60.f); return FString::Printf(TEXT("delik %.0f mm nokta %d kapak %.2f (%.3f sa) hava %.2f kPa yama %d | %s"), B.Floor.HoleMm, B.Floor.HoleSpot, B.Floor.Plug, B.Floor.PlugHours, B.Floor.AirKpa, B.Floor.Patches.Num(), Touch ? *Touch->State() : TEXT("")); }
	else if (A == TEXT("yama")) { A9Floor::Patch(B, Why); }
	else if (A == TEXT("sigorta"))      // sigorta [tak <eşya> <göz> | cek <göz> | isit <göz> <saat>]
	{
		if (Args.Num() > 3 && Args[1] == TEXT("tak")) { const int32 I = FirstFuse + FCString::Atoi(*Args[2]), S = FCString::Atoi(*Args[3]); if (Touch->InSocket(S) < 0) { Touch->Seat(I, S); if (Touch->OnSocket) { Touch->OnSocket(S, I); } } }
		else if (Args.Num() > 3 && Args[1] == TEXT("isit")) { TArray<FString> News; for (float t = 0.f; t < F(3); t += 0.02f) { A9Floor::Fuses(B, 0.02f, true, News); } Why = FString::Join(News, TEXT(" | ")); }
		FString X = Why;
		for (int32 c = 0; c < A9Floor::Circuits; ++c) { X += FString::Printf(TEXT(" | %d: hal %d yük %.1f kW ısı %.2f eşya %d"), c, static_cast<int32>(A9Floor::Fuse(B, c)), A9Floor::Load(B, c), A9Floor::Heat(B, c), Touch->InSocket(c)); }
		return X + TEXT(" | ") + Touch->State();
	}
	else if (A == TEXT("isle")) { TArray<FString> News; A9Floor::Tick(B, F(1), true, News); Why = FString::Join(News, TEXT(" | ")); }
	else if (A == TEXT("cik")) { Leave(); return TEXT("cikildi"); }
	FString M, S, P;
	for (const FA9MachineSave& X : B.Floor.Machines) { if (X.State || X.Made || X.Condition < 100.f) { M += FString::Printf(TEXT(" %s:%d/%.0f%%/%d"), *X.Machine.ToString().Mid(4), X.State, X.Condition, X.Made); } }
	for (const FA9StockItem& X : B.Floor.Stock) { S += FString::Printf(TEXT(" %s=%.2f"), *X.Tag.ToString(), X.Amount); }
	for (const FA9BedSave& X : B.Floor.Beds) { P += X.Crop.IsNone() ? FString(TEXT(" -")) : FString::Printf(TEXT(" %s:%.0f%%"), *X.Crop.ToString(), A9Floor::Growth(X) * 100.f); }
	return FString::Printf(TEXT("yer %.0f,%.0f yakin %s kat %d cag T%d guc %.1f kW su %.1f O2 %.1f yemek %.1f |%s |%s |%s | %s | %s"), At.X, At.Y, Near >= 0 ? Places[Things[Near].Place].Mesh : TEXT("-"), Bed, A9Tech::Era(B) + 1, A9Floor::Draw(B), B.Water, B.Oxygen, B.Food, *M, *P, *S, *Why, Touch ? *Touch->State() : TEXT("-"));
}
