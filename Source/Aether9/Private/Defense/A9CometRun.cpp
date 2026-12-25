// A9CometRun.cpp

#include "Defense/A9CometRun.h"

#include "Player/AstronautPawn.h"
#include "Gamepad/A9PadGuide.h"
#include "Blueprint/UserWidget.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Defense/A9Defense.h"
#include "Defense/A9HeliosDesk.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInterface.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Save/A9SaveSubsystem.h"
#include "Sound/SoundBase.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Comet, Log, All);

namespace
{
	const FVector SunWay = FVector(-0.72, -0.25, 0.65).GetSafeNormal();
	constexpr double Thrust = 0.0045, FootDown = 0.03;                      // m/s2, m
	UStaticMesh* CometMesh(const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Cave/Meshes/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); }

	FAutoConsoleCommandWithWorldAndArgs CmdComet(TEXT("a9.Kuyruk"), TEXT("Kuyruklu yıldıza konuş: ac | git <x y z> | hiz <x y z> | it <x y z> | zipkin | yap <1-5> | bak <yaw> <pitch> | hizli <kat> | durum | cik"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (!World || !A9Save::IsTest()) { return; }
			AA9CometRun* R = nullptr;
			for (TActorIterator<AA9CometRun> It(World); It; ++It) { R = *It; }
			if (Args.Num() && Args[0] == TEXT("ac") && !R) { R = AA9CometRun::Open(World); }
			UE_LOG(LogA9Comet, Display, TEXT("[A9] KUYRUK %s"), R ? *R->Debug(Args) : TEXT("kapalı"));
		}));
}

// ---------------------------------------------------------------------------
// Kurallar
// ---------------------------------------------------------------------------

double A9Comet::Rebound(EGround G) { return G == EGround::Dust ? 0.18 : (G == EGround::Crust ? 0.50 : 0.62); }
bool A9Comet::Holds(EGround G) { return G != EGround::Dust; }

FVector A9Comet::Pull(const FVector& Where)
{
	const FVector D = Where - FVector(0.0, 0.0, -Radius);
	const double R = FMath::Max(D.Size(), 200.0);
	return -D / R * A9Defense::Gravity(Radius, Density) * FMath::Square(Radius / R);
}

double A9Comet::Cost(int32 Tool) { static const double Wh_[] = { 60.0, 120.0, 420.0, 300.0, 150.0 }; return Wh_[FMath::Clamp(Tool, 0, 4)]; }

bool A9Comet::SelfTest(FString& Out)
{
	// Serbest düşüş: 1500 m'den 0,3 m/s ile bırakılan araç kaçış hızının altında değer. Sert yüzeyden zıplayan bir saate yakın dönmez.
	FVector At(0.0, 0.0, 1500.0), Go(0.0, 0.0, -0.30);
	double T = 0.0;
	while (At.Z > 0.0 && T < 40000.0) { Go += Pull(At) * 1.0; At += Go * 1.0; T += 1.0; }
	const double Hit = -Go.Z, Escape = A9Defense::Escape(Radius, Density), Back = A9Defense::BounceSeconds(Radius, Density, Hit * Rebound(EGround::Crust));
	const double Soft = A9Defense::BounceSeconds(Radius, Density, Hit * Rebound(EGround::Dust));
	const double All = Cost(0) + Cost(1) + Cost(2) + Cost(3) + Cost(4);
	Out = FString::Printf(TEXT("düşüş %.0f dk, değme %.2f m/s, kaçış %.2f m/s; sert yüzeyden %.0f dk, tozdan %.0f dk sonra geri düşer; bütün aletler %.0f Wh, akü %.0f Wh"), T / 60.0, Hit, Escape, Back / 60.0, Soft / 60.0, All, Battery);
	return Hit < Escape && Hit > 0.3 && Back > 1800.0 && Soft < Back * 0.6 && All > Battery && All < Battery + 350.0;
}

// ---------------------------------------------------------------------------
// Sahne
// ---------------------------------------------------------------------------

AA9CometRun::AA9CometRun()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
}

bool AA9CometRun::Ready() { return CometMesh(TEXT("SM_CK_Arazi")) != nullptr; }

AA9CometRun* AA9CometRun::Open(UWorld* World)
{
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	if (!PC || !Ready()) { UE_LOG(LogA9Comet, Warning, TEXT("[A9] KUYRUK arazisi yok")); return nullptr; }
	AA9CometRun* G = World->SpawnActor<AA9CometRun>(FVector(0.0, 700000.0, -1400000.0), FRotator::ZeroRotator);
	if (!G) { return nullptr; }
	auto Put = [G](UStaticMesh* M, bool bShadow) -> UStaticMeshComponent*
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(G);
		if (M) { C->SetStaticMesh(M); }
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetLightingChannels(true, false, false);
		C->SetCastShadow(bShadow);
		C->SetupAttachment(G->Root);
		C->RegisterComponent();
		return C;
	};
	G->Land = Put(CometMesh(TEXT("SM_CK_Arazi")), false);
	G->Land->SetLightingChannels(false, false, false);                      // ışığı köşelerinde hesaplanmış durur
	G->Land->SetCollisionObjectType(ECC_WorldStatic);
	G->Land->SetCollisionResponseToAllChannels(ECR_Block);
	G->Land->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	G->Sky = Put(CometMesh(TEXT("SM_CK_Gok")), false);
	G->Sky->SetLightingChannels(false, false, false);
	G->Sky->SetRelativeScale3D(FVector(8000.0));
	G->Craft = Put(CometMesh(TEXT("SM_CK_Arac")), true);

	G->Rocks = NewObject<UInstancedStaticMeshComponent>(G);
	G->Rocks->SetMobility(EComponentMobility::Movable);
	G->Rocks->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/Moonbase/Meshes/SM_MB_Kaya_2.SM_MB_Kaya_2"), nullptr, LOAD_NoWarn | LOAD_Quiet));
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Cave/Materials/M_CK_Kaya.M_CK_Kaya"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { G->Rocks->SetMaterial(0, M); }
	G->Rocks->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	G->Rocks->SetCastShadow(false);
	G->Rocks->SetLightingChannels(false, false, false);
	G->Rocks->SetupAttachment(G->Root);
	G->Rocks->RegisterComponent();
	// Toz fıskiyeleri: çukurlardan çıkar, yalnız güneşte görünür.
	static const FVector Pits[] = { FVector(-330, 260, -132), FVector(-420, -330, -183), FVector(60, -470, -160) };
	UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	UMaterialInterface* Mist = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Cave/Materials/M_CK_Jet.M_CK_Jet"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	for (const FVector& Q : Pits)
	{
		UStaticMeshComponent* C = Put(Mist ? Plane : nullptr, false);
		if (Mist) { C->SetMaterial(0, Mist); }
		C->SetRelativeLocation(Q * 100.0);
		G->Jet.Add(C);
	}

	G->Eye = World->SpawnActor<ACameraActor>();
	UCameraComponent* C = G->Eye->GetCameraComponent();
	C->bConstrainAspectRatio = false;
	C->SetFieldOfView(84.f);
	G->Before = PC->GetViewTarget();
	if (G->Before.IsValid()) { if (const UCameraComponent* Old = G->Before->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Old->PostProcessSettings; } }
	FPostProcessSettings& PP = C->PostProcessSettings;
	PP.bOverride_AutoExposureMethod = PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = true;
	PP.AutoExposureMethod = AEM_Histogram;
	PP.AutoExposureMinBrightness = 10.0f; PP.AutoExposureMaxBrightness = 12.f;      // EV100 PP.AutoExposureBias = -0.4f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	G->Eye->Tags.AddUnique(AAstronautPawn::AwayTag);
	PC->SetViewTargetWithBlend(G->Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 2.f, FLinearColor::Black); }
	G->Note = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
	if (G->Note) { G->Note->SetVisibility(ESlateVisibility::HitTestInvisible); G->Note->AddToViewport(12); G->Note->bPlate = true; G->Note->Place = TEXT("NIVIS"); }
	G->bOpen = true;
	G->Show();
	G->Say(TEXT("CK_Go"));
	A9FlightLog::AddStat(TEXT("CometRuns"));
	UE_LOG(LogA9Comet, Display, TEXT("[A9] KUYRUK açıldı"));
	return G;
}

void AA9CometRun::Strew()
{
	// İlk açılışta arazinin çarpışması birkaç kare sonra hazır olur; taşlar o zaman serpilir.
	double Test = 0.0; FVector Dir;
	if (bStrewn || !Rocks || !Below(FVector(0.0, 0.0, 400.0), Test, Dir)) { return; }
	bStrewn = true;
	const double Across = Rocks->GetStaticMesh() ? FMath::Max(Rocks->GetStaticMesh()->GetBounds().BoxExtent.X * 2.0, 1.0) : 100.0;
	FRandomStream Rng(67);
	for (int32 i = 0; i < 900; ++i)
	{
		const FVector S(Rng.FRandRange(-600.f, 420.f), Rng.FRandRange(-600.f, 600.f), 400.0);
		double Down = 0.0; FVector N;
		if (!Below(S, Down, N)) { continue; }
		const FVector On = S - FVector(0, 0, Down);
		const bool bDust = Kind(On, N) == A9Comet::EGround::Dust;
		const double Size = (bDust ? 25.0 : 60.0) + (bDust ? 90.0 : 900.0) * FMath::Pow(Rng.FRand(), 6.f);
		// Gölgede kalan taş aydınlık görünmesin: yalnız güneş gören yere konur.
		FHitResult H;
		const FVector O = GetActorLocation() + On * 100.0 + N * 60.0;
		if (Land->LineTraceComponent(H, O, O + SunWay * 90000.0, FCollisionQueryParams(SCENE_QUERY_STAT(A9CometSun), true))) { continue; }
		Rocks->AddInstance(FTransform(FRotator(Rng.FRandRange(-60.f, 60.f), Rng.FRandRange(0.f, 360.f), Rng.FRandRange(-60.f, 60.f)), On * 100.0 - N * Size * 0.15, FVector(Size / Across)));
	}
	UE_LOG(LogA9Comet, Display, TEXT("[A9] KUYRUK %d kaya"), Rocks->GetInstanceCount());
}

void AA9CometRun::Leave()
{
	if (!bOpen) { return; }
	bOpen = false;
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.4f, FLinearColor::Black); }
	}
	Destroy();
}

void AA9CometRun::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Note) { Note->RemoveFromParent(); Note = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	Super::EndPlay(Reason);
}

void AA9CometRun::Say(const TCHAR* Text) const { if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Text, true); } }

void AA9CometRun::Sound(const TCHAR* File, float Volume, float InPitch) const
{
	if (USoundBase* W = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%s.%s"), File, *FPaths::GetBaseFilename(File)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, W, Volume, InPitch); }
}

bool AA9CometRun::Below(const FVector& Where, double& Down, FVector& N) const
{
	// Aşağı: cismin merkezine doğru değil, düşey. Yama dikine örülüdür.
	FHitResult H;
	const FVector O = GetActorLocation() + Where * 100.0;
	if (!Land || !Land->LineTraceComponent(H, O + FVector(0, 0, 30000.0), O - FVector(0, 0, 400000.0), FCollisionQueryParams(SCENE_QUERY_STAT(A9CometFloor), true))) { return false; }
	Down = (O.Z - H.ImpactPoint.Z) * 0.01;
	N = H.ImpactNormal;
	return true;
}

A9Comet::EGround AA9CometRun::Kind(const FVector& Where, const FVector& N) const
{
	// Tools/a9_ck_mesh.py'deki tozlu düzlük; dik yüzler buzlu.
	const double Flat = FMath::Exp(-FMath::Pow((Where.X + 120.0) / 170.0, 4.0) - FMath::Pow((Where.Y - 20.0) / 190.0, 4.0));
	return Flat > 0.5 ? A9Comet::EGround::Dust : (N.Z < 0.80 ? A9Comet::EGround::Ice : A9Comet::EGround::Crust);
}

// ---------------------------------------------------------------------------
// Oyun
// ---------------------------------------------------------------------------

void AA9CometRun::Keys(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return 1.0; } } return 0.0; };
	auto Axis = [PC](const FKey& K) { const double A = PC->GetInputAnalogKeyState(K); return FMath::Abs(A) > 0.12 ? A : 0.0; };
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	LookYaw = FRotator::NormalizeAxis(LookYaw + MX * 1.3f + static_cast<float>(Axis(EKeys::Gamepad_RightX)) * 80.f * Dt);
	LookPitch = FMath::Clamp(LookPitch + MY * 1.3f + static_cast<float>(Axis(EKeys::Gamepad_RightY)) * 60.f * Dt, -89.f, 60.f);
	const bool bUse = Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom });
	if (bRest)
	{
		const int32 D = Hit({ EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down }) ? 1 : (Hit({ EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up }) ? 4 : 0);
		Pick = (Pick + D) % 5;
		if (bUse) { Do(Pick); }
		return;
	}
	if (bUse && !bFired && High < 60.0) { bFired = true; Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.6f, 1.4f); if (High > 7.0) { Said = TEXT("Too early. The harpoon did not reach"); SaidFor = 5.f; } }
	const FRotator Way(0.0, LookYaw, 0.0);
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, TEXT("Comet"), {
			{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Push") },
			{ { EKeys::Gamepad_RightTriggerAxis, EKeys::Gamepad_LeftTriggerAxis }, TEXT("SPACE / C"), TEXT("Up / down") },
			{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
			{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), TEXT("Use") } }, 2);
	}
	Push = Way.RotateVector(FVector(Held({ EKeys::W, EKeys::Up }) - Held({ EKeys::S, EKeys::Down }) + Axis(EKeys::Gamepad_LeftY), Held({ EKeys::D, EKeys::Right }) - Held({ EKeys::A, EKeys::Left }) + Axis(EKeys::Gamepad_LeftX), 0.0));
	Push.Z = Held({ EKeys::SpaceBar }) - Held({ EKeys::LeftControl, EKeys::C }) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis);
	if (TestFor > 0.f) { TestFor -= Dt; Push = TestPush; }
	Push = Push.GetClampedToMaxSize(1.0);
	if (GasLeft <= 0.0) { Push = FVector::ZeroVector; }
}

void AA9CometRun::Fly(double Dt)
{
	// Küçük adımlarla: yakında bir adım en çok birkaç santimdir.
	const int32 Steps = FMath::Clamp(FMath::CeilToInt32(Dt / 0.5), 1, 40);
	const double H = Dt / Steps;
	for (int32 i = 0; i < Steps && !bRest; ++i)
	{
		const FVector Pushed = Push * Thrust;
		const double Used = FMath::Min(Pushed.Size() * H, GasLeft);
		GasLeft -= Used;
		V += A9Comet::Pull(P) * H + Pushed.GetSafeNormal() * Used;
		P += V * H;
		Mission += H;
		FVector N;
		double Down = 0.0;
		if (!Below(P, Down, N)) { continue; }
		High = Down - FootDown;
		const bool bTied = bFired && High < 7.0 && High > 0.0 && A9Comet::Holds(Kind(P, N));
		if (bTied && Bounces == 0 && FVector::DotProduct(V, N) > 0.0) { Settle(true); return; }
		if (High <= 0.0 && FVector::DotProduct(V, N) < 0.0) { P.Z -= High; High = 0.0; Touchdown(N, Kind(P, N)); }
	}
}

void AA9CometRun::Touchdown(const FVector& N, A9Comet::EGround G)
{
	const double Into = -FVector::DotProduct(V, N), Out = Into * A9Comet::Rebound(G);
	const FVector Slide = V + N * Into;
	UE_LOG(LogA9Comet, Display, TEXT("[A9] KUYRUK değdi: %.3f m/s, zemin %d, zıpkın %d, geri %.3f m/s, yer %.0f %.0f"), Into, static_cast<int32>(G), bFired, Out, P.X, P.Y);
	// Ses yalnız aracın kendi gövdesinden gelir.
	Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), static_cast<float>(FMath::Clamp(Into * 1.3, 0.08, 0.7)), G == A9Comet::EGround::Dust ? 0.6f : 1.1f);
	if (bFired && A9Comet::Holds(G) && Bounces == 0) { Settle(true); return; }
	if (Out < 0.030) { Settle(false); return; }
	V = Slide * 0.6 + N * Out;
	++Bounces;
	if (Bounces == 1) { Say(TEXT("CK_Bounce")); A9FlightLog::AddStat(TEXT("CometBounces")); }
}

void AA9CometRun::Settle(bool bTight)
{
	bRest = true; bHeld = bTight;
	V = FVector::ZeroVector;
	FVector N; double Down = 0.0;
	if (Below(P, Down, N)) { P.Z -= Down - FootDown; High = 0.0; }
	FHitResult H;
	const FVector O = GetActorLocation() + P * 100.0 + FVector(0, 0, 130.0);
	bLit = !Land->LineTraceComponent(H, O, O + SunWay * 150000.0, FCollisionQueryParams(SCENE_QUERY_STAT(A9CometLit), true));
	LookPitch = -4.f;
	if (Done == 0) { Say(bLit ? TEXT("CK_DownSun") : TEXT("CK_DownDark")); }
	if (Done == 0) { A9FlightLog::AddStat(TEXT("CometLandings")); }
	UE_LOG(LogA9Comet, Display, TEXT("[A9] KUYRUK durdu: tutunmuş %d, güneş %d, zıplama %d, %.1f saat, akü %.0f Wh"), bHeld, bLit, Bounces, Mission / 3600.0, Wh);
}

void AA9CometRun::Do(int32 Tool)
{
	if (Working > 0.f || Closing >= 0.f || (Tool < 4 && (Done & (1 << Tool)))) { return; }
	const double Need = A9Comet::Cost(Tool);
	if (Wh < Need) { Said = TEXT("Not enough in the battery"); SaidFor = 4.f; return; }
	if (Tool < 4 && Wh - Need < A9Comet::Cost(4) && Closing < 0.f && Said != TEXT("Then nothing is left to send it with. Press again if you mean it")) { Said = TEXT("Then nothing is left to send it with. Press again if you mean it"); SaidFor = 6.f; return; }
	Wh -= Need;
	Mission += 3.0 * 3600.0;
	if (Tool == 2 && !bHeld)
	{
		// Tutunmayan araç kendini delmez, kendini kaldırır.
		bRest = false; bFired = true; ++Bounces;
		V = FVector(0.012, -0.008, 0.055);
		Say(TEXT("CK_Lift"));
		return;
	}
	Done |= 1 << Tool;
	Working = 3.5f;
	Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kayit"), 0.4f, Tool == 2 ? 0.6f : 1.f);
	static const TCHAR* const Found[] = { TEXT("Black as coal, with bright ice where the cliff broke off."), TEXT("Water, and carbon compounds in the gas. Some are the building blocks of life."),
		TEXT("Under a hand's width of dust the ground is as hard as frozen sand."), TEXT("The radar went right through. Inside it is mostly empty: dust, ice and holes.") };
	if (Tool < 4) { Told.Add(Found[Tool]); }
	// Güneş gören yerde paneller bir kez daha doldurur: bir kuyruklu yıldız günü.
	if (bLit && !bSunUsed) { bSunUsed = true; Wh = FMath::Min(A9Comet::Battery, Wh + 350.0); }
	if (Tool == 4)
	{
		FA9HeliosRecord& R = UA9HeliosDesk::Rec();
		R.Comet |= static_cast<uint8>(Done);
		A9LunarMemory::Save();
		A9FlightLog::AddStat(TEXT("CometSent"));
		Say(TEXT("CK_Home"));
		Closing = 0.f;
		UE_LOG(LogA9Comet, Display, TEXT("[A9] KUYRUK gönderildi: aletler %d, kalan %.0f Wh"), Done, Wh);
	}
}

void AA9CometRun::Show()
{
	const FVector O = GetActorLocation() + P * 100.0;
	FVector N = FVector::UpVector; double Down = 0.0;
	const bool bGot = Below(P, Down, N);
	// Volan aracı yerin dikine çevirir; yerdeyken yüzeye oturur.
	const FVector Local = (P - FVector(0.0, 0.0, -A9Comet::Radius)).GetSafeNormal(), Want = bRest && bGot ? N : Local;
	Turned = FQuat::Slerp(Turned, FQuat::FindBetweenNormals(FVector::UpVector, Want), 0.06f);
	Craft->SetWorldLocationAndRotation(O, Turned);
	if (!Eye) { return; }
	// Kamera gövdenin yanındaki raydadır: baktığı yöne döner, altındaki ayakları görür.
	const FQuat View = Turned * FRotator(LookPitch, LookYaw, 0.0).Quaternion();
	Eye->SetActorLocationAndRotation(O + Turned.RotateVector(FRotator(0.0, LookYaw, 0.0).RotateVector(FVector(82.0, 0.0, 0.0)) + FVector(0.0, 0.0, 74.0)), View);
	Sky->SetWorldLocation(Eye->GetActorLocation());
	for (UStaticMeshComponent* C : Jet)
	{
		const FVector At = C->GetComponentLocation(), Up = (At - GetActorLocation() + FVector(0, 0, A9Comet::Radius * 100.0)).GetSafeNormal();
		const FVector To = FVector::VectorPlaneProject(Eye->GetActorLocation() - At, Up).GetSafeNormal();
		if (To.IsNearlyZero()) { continue; }
		// Düzlemin yüzü kameraya, boyu yukarı.
		C->SetWorldRotation(FRotationMatrix::MakeFromZY(To, Up).ToQuat());
		C->SetWorldScale3D(FVector(420.0, 900.0, 1.0));
	}
}

void AA9CometRun::Words(float Dt)
{
	if (!Note) { return; }
	Note->Strip.Reset(); Note->Rows.Reset(); Note->Side.Reset();
	Note->bOpen = false;
	SaidFor = FMath::Max(0.f, SaidFor - Dt);
	if (Closing >= 0.f) { Note->Redraw(); return; }
	if (bRest && Working <= 0.f)
	{
		static const TCHAR* const Names[] = { TEXT("Pictures all round"), TEXT("Smell the gas"), TEXT("Drill"), TEXT("Radar through the comet"), TEXT("Send everything home") };
		Note->bOpen = true;
		Note->Title = TEXT("On the ground");
		Note->Sub = FString::Printf(TEXT("BATTERY %.0f WH      %s"), Wh, bLit ? TEXT("SUN ON THE CELLS") : TEXT("IN SHADOW"));
		Note->Foot = TEXT("Up / Down: choose      E or Enter: confirm");
		for (int32 i = 0; i < 5; ++i) { FA9BoardRow& X = Note->Rows.AddDefaulted_GetRef(); X.Text = Names[i]; X.Value = i < 4 && (Done & (1 << i)) ? FString(TEXT("Done")) : FString::Printf(TEXT("%.0f Wh"), A9Comet::Cost(i)); X.bEnabled = !(i < 4 && (Done & (1 << i))) && Wh >= A9Comet::Cost(i); }
		Note->Selected = Pick;
		Note->Side.Add(bHeld ? TEXT("The harpoon holds.") : TEXT("Nothing holds us. A dog could push us over."));
		if (!bHeld && !(Done & 4)) { Note->Side.Add(TEXT("A drill pushes back.")); }
		if (SaidFor > 0.f) { Note->Side.Add(Said); }
		for (const FString& T : Told) { Note->Side.Add(TEXT("")); Note->Side.Add(T); }
	}
	else if (!bRest)
	{
		Note->Strip = { FString::Printf(TEXT("%.0f m   %.2f m/s   gas %.0f %%"), FMath::Max(High, 0.0), V.Size(), GasLeft / A9Comet::Gas * 100.0) };
		if (SaidFor > 0.f) { Note->Strip.Add(Said); }
		else if (!bFired && High < 40.0 && Bounces == 0) { Note->Strip.Add(TEXT("E: Harpoon, in the last metres")); }
	}
	Note->Redraw();
}

void AA9CometRun::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bOpen || !Eye) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	if (Menu && Menu->IsMenuOpen()) { return; }
	Clock += Dt;
	Working = FMath::Max(0.f, Working - Dt);
	Strew();
	if (Closing >= 0.f)
	{
		const float Was = Closing;
		Closing += Dt;
		if (Was < 5.f && Closing >= 5.f) { if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 4.f, FLinearColor::Black, false, true); } }
		Show(); Words(Dt);
		if (Closing > 9.5f) { Leave(); }
		return;
	}
	Keys(Dt);
	if (!bRest)
	{
		// Zaman: uzakta altmış, geri zıplayınca iki yüz kat; yere yaklaşınca yavaşlar.
		const double Fast = Bounces > 0 && High > 25.0 ? 200.0 : 60.0;
		Rate = FMath::FInterpTo(Rate, TestRate > 0.0 ? TestRate : FMath::Lerp(7.0, Fast, FMath::SmoothStep(4.0, 90.0, High)), Dt, 4.0);
		Fly(Dt * Rate);
		// Yükseklik ölçerin sesi: yaklaştıkça sıklaşır.
		Beat -= Dt;
		if (Beat <= 0.f && High < 600.0) { Beat = static_cast<float>(FMath::Clamp(High / 160.0, 0.18, 2.4)); Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Bip"), 0.10f, 1.3f); }
		// Kaçan araç: kaybolmaz, çok geç döner. Yamadan çıkarsa yörüngedeki ana araç onu geri iter.
		if (P.Size2D() > 780.0) { V.X *= -0.6; V.Y *= -0.6; P.X *= 0.985; P.Y *= 0.985; }
		if (P.Z > 1700.0 && V.Z > 0.0) { V.Z *= 0.5; }
	}
	Show();
	Words(Dt);
}

FString AA9CometRun::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	auto F = [&Args](int32 i) { return Args.IsValidIndex(i) ? FCString::Atod(*Args[i]) : 0.0; };
	if (A == TEXT("git")) { P = FVector(F(1), F(2), F(3)); FVector N; double Down = 0.0; if (Below(P, Down, N)) { P.Z += F(3) - Down; High = F(3); } }
	else if (A == TEXT("hiz")) { V = FVector(F(1), F(2), F(3)); }
	else if (A == TEXT("it")) { TestPush = FVector(F(1), F(2), F(3)); TestFor = 4.f; }
	else if (A == TEXT("zipkin")) { bFired = true; }
	else if (A == TEXT("yap")) { Do(FMath::Clamp(static_cast<int32>(F(1)) - 1, 0, 4)); }
	else if (A == TEXT("bak")) { LookYaw = static_cast<float>(F(1)); LookPitch = static_cast<float>(F(2)); }
	else if (A == TEXT("hizli")) { TestRate = F(1); }
	else if (A == TEXT("cik")) { Leave(); return TEXT("çıkıldı"); }
	return FString::Printf(TEXT("yer %.0f %.0f %.0f m, yükseklik %.1f m, hız %.3f m/s, gaz %.2f, zıplama %d, durdu %d, tutundu %d, güneş %d, akü %.0f Wh, alet %d, geçen %.1f saat"),
		P.X, P.Y, P.Z, High, V.Size(), GasLeft, Bounces, bRest, bHeld, bLit, Wh, Done, Mission / 3600.0);
}
