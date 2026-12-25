// A9BaseSite.cpp: kuruluş, yapılar, robotlar, kasalar, kilitler, astronotla etkileşim

#include "Moonbase/A9BaseSite.h"
#include "Moonbase/A9Lounge.h"
#include "Save/A9SaveStore.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Living/A9LunarRover.h"
#include "Moonbase/A9CrewMember.h"
#include "Research/A9Tech.h"
#include "UI/A9Tablet.h"
#include "Semiotic/A9Semiotic.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Industry/A9GeoField.h"
#include "Itv/A9ItvOrbit.h"
#include "Drone/A9DroneFlight.h"
#include "Mars/A9Grains.h"
#include "Mars/A9MarsLander.h"
#include "Health/A9GymRoom.h"
#include "Production/A9WorksRoom.h"
#include "Defense/A9ShadowRun.h"
#include "Living/A9Cave.h"
#include "Industry/A9Geology.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Misc/Paths.h"
#include "Sound/SoundBase.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Operations/A9Calendar.h"
#include "Operations/A9Operations.h"
#include "Operations/A9OpsRoom.h"
#include "UObject/UObjectIterator.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9BookWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9BaseSite, Log, All);

namespace
{
	const TCHAR* const MeshRoot = TEXT("/Game/Aether9/Moonbase/Meshes/");
	const TCHAR* const ShortName[A9Base::N] = { TEXT("HAB"), TEXT("SCI"), TEXT("POWER"), TEXT("ISRU"), TEXT("GARAGE"), TEXT("COMMS"), TEXT("MED"), TEXT("GREEN"), TEXT("STORAGE"), TEXT("LANDING") };
	constexpr double ArmLen = 520.0, FloorZ = 30.0, LockLen = 230.0;
	constexpr float WheelShare = 0.4f;
	constexpr float NormalRate = 1.f / 60.f, RestRate = 2.f, TiredHours = 10.f;       // üs saati / gerçek saniye
	constexpr float TestSeconds = 9.f, LockSeconds = 4.f;

	TAutoConsoleVariable<int32> CVarBasePilot(TEXT("a9.UsPilot"), 0, TEXT("Test: üssü baştan sona kuran pilot."));
	TAutoConsoleVariable<float> CVarEarthshine(TEXT("a9.DunyaIsigi"), 0.15f, TEXT("Ay gecesinde Dünya ışığı, güneşe oran. Gerçek oran yaklaşık on binde birdir; burada göz alışması yerine geçer."));
	TAutoConsoleVariable<float> CVarBaseLight(TEXT("a9.UsIsik"), 16000.f, TEXT("Üs iç ışıkları (lüks)."));

	const FString IsruRoot(TEXT("/Game/Aether9/Mars/Meshes/SM_IS_"));
	bool FindOrLoad(const FString& Path) { return LoadObject<UStaticMesh>(nullptr, *(Path + TEXT(".") + FPaths::GetBaseFilename(Path)), nullptr, LOAD_NoWarn | LOAD_Quiet) != nullptr; }
	/** Mars tesisiyle ortak malzeme: Ay'da gök dolgusu ve pus kapanır, toz griye döner. */
	void OnMoon(UStaticMeshComponent* C) { for (int32 i = 0; C && i < C->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(i)) { D->SetScalarParameterValue(TEXT("Mars"), 0.f); } } }

	bool Is(const FA9BaseBuilding& B, EA9BuildState S) { return B.State == static_cast<uint8>(S); }
	bool AtLeast(const FA9BaseBuilding& B, EA9BuildState S) { return B.State >= static_cast<uint8>(S); }

	FAutoConsoleCommandWithWorldAndArgs CmdBase(TEXT("a9.Us"), TEXT("Ay üssü: durum | sil | saat <sa> | dinlen | pano | kamera <yapi>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			AA9BaseSite* S = AA9BaseSite::Find(World);
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			FA9BaseRecord& B = A9LunarMemory::Get().Base;
			if (A == TEXT("sil")) { B = FA9BaseRecord(); }
			else if (S && A == TEXT("saat") && Args.Num() > 1) { TArray<FString> E; A9Base::Tick(B, FCString::Atof(*Args[1]), E); }
			else if (S && A == TEXT("saglik") && A9Save::IsTest()) { S->HealthTest(Args); }
			else if (S && A == TEXT("dinlen")) { S->SetResting(true); }
			else if (S && A == TEXT("pano")) { S->ToggleBoard(); }
			else if (S && A == TEXT("seyir") && A9Save::IsTest()) { B.bLoungeHere = true; B.LoungeWork = Args.Num() > 1 ? FCString::Atof(*Args[1]) : 1.f; }
			else if (S && A == TEXT("otur") && S->GetLounge()) { S->GetLounge()->Sit(!S->GetLounge()->IsSeated()); }
			else if (S && A == TEXT("esya") && S->GetLounge()) { if (Args.Num() > 1) { if (Args[1] == TEXT("al")) { S->GetLounge()->Grab(); } else { S->GetLounge()->Release(Args[1] == TEXT("it") ? 130.f : 0.f); } } UE_LOG(LogA9BaseSite, Display, TEXT("[A9] ESYA %s"), *S->GetLounge()->PropState()); }
			else if (S && A == TEXT("lamba") && S->GetLounge()) { S->GetLounge()->SetBright(Args.Num() > 1 && Args[1] == TEXT("1")); }
			else if (S && A == TEXT("bak") && S->GetLounge() && Args.Num() > 2) { S->GetLounge()->Look(FCString::Atof(*Args[1]), FCString::Atof(*Args[2])); }
			else if (S && A == TEXT("seyirkamera") && S->GetLounge()) { S->GetLounge()->OutsideView(); }
			else if (S && A == TEXT("ops") && S->GetOps() && A9Save::IsTest()) { TArray<FString> Rest = Args; Rest.RemoveAt(0); UE_LOG(LogA9BaseSite, Display, TEXT("[A9] OPS %s"), *S->GetOps()->Debug(Rest)); }
			else if (S && A == TEXT("itv") && A9Save::IsTest())
			{
				// itv kur <parça> <yük> <deneme bitleri> [adım] | ac | birlestir | (sahne komutları)
				const FString K = Args.Num() > 1 ? Args[1] : TEXT("durum");
				auto Num = [&Args](int32 i) { return Args.IsValidIndex(i) ? FCString::Atoi(*Args[i]) : 0; };
				if (K == TEXT("kur")) { B.Itv.Joined = Num(2); B.Itv.Loads = Num(3); B.Itv.Tests = Num(4); B.Itv.Step = static_cast<uint8>(Num(5)); B.Itv.Hours = 0.f; }
				else if (K == TEXT("para")) { B.Budget = static_cast<float>(Num(2)); B.LoxKg = static_cast<float>(Num(3)); }
				else if (K == TEXT("ac") || K == TEXT("birlestir")) { S->OpenOrbit(K == TEXT("birlestir")); }
				else if (IsValid(S->GetOrbit())) { TArray<FString> Rest = Args; Rest.RemoveAt(0); UE_LOG(LogA9BaseSite, Display, TEXT("[A9] ITV %s"), *S->GetOrbit()->Debug(Rest)); }
			}
			else if (S && A == TEXT("drone") && A9Save::IsTest()) { S->OpenDrone(Args.Num() > 1 ? FCString::Atoi(*Args[1]) : 0); }
			else if (S && A == TEXT("jeoloji") && A9Save::IsTest()) { TArray<FString> Rest = Args; Rest.RemoveAt(0); S->GeoTest(Rest); }
			else if (S && A == TEXT("lab") && A9Save::IsTest()) { TArray<FString> Rest = Args; Rest.RemoveAt(0); UE_LOG(LogA9BaseSite, Display, TEXT("[A9] LAB %s"), *S->LabTest(Rest)); }
			else if (S && A == TEXT("ariza")) { S->DebugFault(Args.Num() > 1 ? FCString::Atoi(*Args[1]) : 0, Args.Num() > 2 ? FCString::Atoi(*Args[2]) : -1); }
			else if (S && A == TEXT("tamir")) { const int32 K = Args.Num() > 1 ? FCString::Atoi(*Args[1]) : 0; if (K >= 10) { S->BeginMend(K - 10); } else { S->MendKey(K); } }
			else if (S && A == TEXT("ev")) { S->HomeTest(Args); }
			else if (S && A == TEXT("agiz") && A9Save::IsTest()) { S->ToCave(Args.Num() > 1 ? FCString::Atof(*Args[1]) : 1100.f); }
			else if (S && A == TEXT("dinle") && A9Save::IsTest()) { S->EarTest(Args.Num() > 1 ? FCString::Atoi(*Args[1]) : 0, Args.Num() > 2 ? FCString::Atof(*Args[2]) : -1.f); }
			else if (S && A == TEXT("kamera")) { S->DebugCamera(Args.Num() > 1 ? FCString::Atoi(*Args[1]) : -1); }
			UE_LOG(LogA9BaseSite, Display, TEXT("[A9] US: %.0f sa, evre %d, %d/10 çalışıyor, bütçe %.0f, güç %.0f/%.0f kW, akü %.0f kWh, O2 %.0f, su %.0f, besin %.0f, parça %.0f, regolit %.0f t, kargo %s"),
				B.Hours, A9Base::Phase(B), A9Base::RunningCount(B), B.Budget, A9Base::PowerMade(B), A9Base::PowerUsed(B), B.BatteryKwh, B.Oxygen, B.Water, B.Food, B.Parts, B.FeedT, A9Base::CargoText(B.Flight.State));
			for (int32 i = 0; i < B.Buildings.Num(); ++i) { const FA9BaseBuilding& X = B.Buildings[i]; if (X.State) { UE_LOG(LogA9BaseSite, Display, TEXT("[A9] US %s: %s, basım %%%.0f, basınç %.1f kPa, %.0f C, arıza %s"), A9Base::Buildings()[i].Code, A9Base::StateText(X.State), X.Printed * 100.f, X.PressureKpa, X.TempC, A9Base::FaultText(X.Fault)); } }
		}));
}

AA9BaseSite::AA9BaseSite()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;
	Root->SetMobility(EComponentMobility::Movable);
}

AA9BaseSite* AA9BaseSite::Find(const UWorld* World)
{
	if (World) { for (TActorIterator<AA9BaseSite> It(World); It; ++It) { return *It; } }
	return nullptr;
}

FA9BaseRecord& AA9BaseSite::Rec() const { return A9LunarMemory::Get().Base; }

bool AA9BaseSite::Ground(const FVector& At, FVector& P, FVector& N) const
{
	const UA9LivingMoonSubsystem* M = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	return M && M->GroundAt(At, P, N);
}

double AA9BaseSite::GroundZ(const FVector& At) const { FVector P, N; return Ground(At, P, N) ? P.Z : Centre.Z; }

FTransform AA9BaseSite::FindGround(UWorld* World)
{
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	if (B.bFounded && !B.Lander.IsZero()) { return FTransform(FRotator(0, B.LanderYaw, 0), B.Lander); }
	const UA9LivingMoonSubsystem* M = World->GetSubsystem<UA9LivingMoonSubsystem>();
	FVector Home = FVector::ZeroVector;
	for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { Home = It->GetActorLocation(); break; }
	if (const UA9LivingMoonSubsystem* L = M) { Home = L->GetBaseHome(); }
	// 420-700 m uzaklıkta, 65 m yarıçapında en düz alan.
	FVector Best = Home + FVector(50000, 0, 0);
	double Score = 1.0e12;
	for (int32 a = 0; a < 24; ++a)
	{
		for (int32 r = 0; r < 4; ++r)
		{
			const FVector At = Home + FRotator(0, a * 15.0, 0).Vector() * (42000.0 + r * 9000.0);
			double Sum = 0.0, Z0 = 0.0;
			bool bOk = true;
			for (int32 k = 0; k < 25 && bOk; ++k)
			{
				FVector G = FVector::ZeroVector, N = FVector::UpVector;
				bOk = M && M->GroundAt(At + (k == 0 ? FVector::ZeroVector : FRotator(0, k * 45.0, 0).Vector() * (2200.0 * (1 + (k - 1) / 8))), G, N);
				if (k == 0) { Z0 = G.Z; }
				Sum += FMath::Abs(G.Z - Z0) + (1.0 - N.Z) * 9000.0;
			}
			if (bOk && Sum < Score) { Score = Sum; Best = FVector(At.X, At.Y, Z0); }
		}
	}
	// Araç, üssün 48 m kenarında.
	FVector G = Best, N = FVector::UpVector;
	double Flat = 1.0e12;
	for (int32 a = 0; a < 16; ++a)
	{
		const FVector At = Best + FRotator(0, a * 22.5, 0).Vector() * 4800.0;
		double Lo = 1.0e12, Hi = -1.0e12;
		for (int32 k = 0; k < 6; ++k) { FVector P; if (M && M->GroundAt(At + FRotator(0, k * 60.0, 0).Vector() * 500.0, P, N)) { Lo = FMath::Min(Lo, P.Z); Hi = FMath::Max(Hi, P.Z); } }
		if (Hi - Lo < Flat) { Flat = Hi - Lo; G = FVector(At.X, At.Y, (Hi + Lo) * 0.5 + 429.0); }
	}
	B.bFounded = true;
	B.Lander = G;
	B.LanderYaw = static_cast<float>((Best - G).Rotation().Yaw);
	A9Base::Init(B);
	if (!A9Save::IsTest() && !A9Tech::IsOn(B)) { A9Tech::Begin(B); }      // kurulmuş eski üsler buradan geçmez: onlarda her şey açık kalır
	UE_LOG(LogA9BaseSite, Display, TEXT("[A9] Üs yeri seçildi: %.0f m doğu, %.0f m kuzey, düzlük puanı %.0f"), (Best.X - Home.X) * 0.01, (Best.Y - Home.Y) * 0.01, Score);
	A9LunarMemory::Save();
	return FTransform(FRotator(0, B.LanderYaw, 0), G);
}

UStaticMeshComponent* AA9BaseSite::Part(const TCHAR* Mesh, USceneComponent* Parent, bool bSolid)
{
	const FString Path = Mesh[0] == TEXT('/') ? FString(Mesh) : FString(MeshRoot) + Mesh;
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(Path + TEXT(".") + FPaths::GetBaseFilename(Path)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9BaseSite, Error, TEXT("[A9] EKSIK VARLIK: %s"), *Path); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(Parent ? Parent : Root.Get());
	// Görünürlük kanalı zemini ölçer: üs parçaları o ışınlara görünmez, yürüyene katıdır.
	C->SetCollisionEnabled(bSolid ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
	C->SetCollisionObjectType(ECC_WorldDynamic);
	C->SetCollisionResponseToAllChannels(ECR_Ignore);
	if (bSolid) { C->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block); }
	C->SetLightingChannels(true, true, false);
	C->RegisterComponent();
	Keep.Add(C);
	return C;
}

FTransform AA9BaseSite::Place(int32 I) const { const FA9BaseBuilding& B = Rec().Buildings[I]; return FTransform(FRotator(0, B.Yaw, 0), B.At); }
FVector AA9BaseSite::Local(int32 I, const FVector& P) const { return Place(I).InverseTransformPosition(P); }

FVector AA9BaseSite::Service(int32 I) const
{
	static const FVector S[A9Base::N] = { { 0, 0, 0 }, { 0, 0, 0 }, { 345, 0, 0 }, { 360, 400, 0 }, { 255, 170, 0 }, { 320, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 }, { 450, -180, 0 }, { 1560, 0, 0 } };
	const double D = A9Base::Buildings()[I].DoorM * 100.0;
	return D > 0.0 ? FVector(D + 75.0, -175.0, 0.0) : S[I];   // model betiğindeki +Y, motorda -Y
}

void AA9BaseSite::Tell(const FString& T, float S) { NoticeText = T; NoticeLeft = S; }
void AA9BaseSite::Say(const TCHAR* L) const { if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(L, false); } }
void AA9BaseSite::Sound(const TCHAR* Name, float V) const
{
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, V, FMath::FRandRange(0.95f, 1.05f)); }
}
void AA9BaseSite::Save(bool bNow) { if (bNow) { SaveIn = 45.f; A9LunarMemory::Save(); } else { SaveIn = FMath::Min(SaveIn, 3.f); } }

void AA9BaseSite::Begin(AA9SurfaceAstronaut* InWho, const FVector& InLander)
{
	Who = InWho;
	Lander = InLander;
	FA9BaseRecord& B = Rec();
	A9Base::Init(B);
	Heading = FRotator(0, B.LanderYaw, 0).Vector();
	Centre = Lander + Heading * 4800.0;
	Centre.Z = GroundZ(Centre);
	SetActorLocation(Centre);
	if (A9Save::IsTest())
	{
		// Doldurulmuş test kaydında yapıların yeri yoktur: oyuncunun yapacağı gibi tek tek düz yerlere konur.
		TArray<int32> Loose;
		for (int32 i : { 9, 2, 5, 0, 8, 3, 4, 1, 6, 7 }) { if (B.Buildings[i].State && B.Buildings[i].At.IsZero()) { Loose.Add(i); } }
		TArray<uint8> Was;
		for (int32 i : Loose) { Was.Add(B.Buildings[i].State); B.Buildings[i].State = 0; }
		for (int32 k = 0; k < Loose.Num(); ++k) { FA9BaseBuilding& X = B.Buildings[Loose[k]]; FVector At; float Yaw = 0.f; if (Suggest(Loose[k], At, Yaw)) { X.At = At; X.Yaw = Yaw; } X.State = Was[k]; }
	}
	Shell.SetNum(A9Base::N); Fit.SetNum(A9Base::N); HatchOut.SetNum(A9Base::N); HatchIn.SetNum(A9Base::N); Wheel.SetNum(A9Base::N); ShellMat.SetNum(A9Base::N);
	for (int32 i = 0; i < A9Base::N; ++i) { Lock[i] = 1.f; BuildVisual(i); }
	Heap = Part(TEXT("SM_MB_Yigin"));
	Heap->SetVisibility(false);
	for (const FA9Crate& C : B.Crates) { SpawnCrate(C); }
	if (B.bRobots) { BuildBots(Centre); }
	BeginAuto(CVarBasePilot.GetValueOnGameThread() != 0);
	if (B.Flight.State == static_cast<uint8>(EA9CargoState::Landed) || B.Flight.State == static_cast<uint8>(EA9CargoState::Unloaded))
	{
		// Kayıtta yerde bekleyen kargo aracı.
		bShip = bShipDown = true;
		ShipP = B.Flight.Target;
		ShipYaw = B.LanderYaw;
		ShipQ = FQuat(FRotator(0, ShipYaw, 0));
		SinceDown = B.Flight.State == static_cast<uint8>(EA9CargoState::Unloaded) ? 1.0e6 : 0.0;
		PoseShip();
	}
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		Board = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
		if (Board) { Board->SetVisibility(ESlateVisibility::HitTestInvisible); Board->AddToViewport(9); }
	}
	// Sen başka görevdeyken üs çalıştı: basım ilerledi, kargo yola çıktı. İniş aşamasında durur, onu gözünle görürsün.
	if (B.AwayHours > 0.f)
	{
		TArray<FString> While;
		const float Gone = B.AwayHours;
		B.AwayHours = 0.f;
		B.Auto.bLive = false;
		if (B.bFounded) { A9Base::Tick(B, Gone, While); B.Awake = 5.f; for (const FString& E : While) { UA9TabletSubsystem::Heard(this, TEXT("NOTE"), E); Card(E); } }
		UE_LOG(LogA9BaseSite, Display, TEXT("[A9] Üs: sen uçarken %.0f saat geçti, %d olay"), Gone, While.Num());
		for (int32 i = 0; i < A9Base::N; ++i) { BuildVisual(i); }
		for (const FA9Crate& C : B.Crates) { SpawnCrate(C); }
		BeginAuto(false);
		Save(true);
	}
	Tell(B.Flights == 0 ? TEXT("This plain is yours. Press B for the base board") : TEXT("Welcome back to the base"), 8.f);
	UE_LOG(LogA9BaseSite, Display, TEXT("[A9] Üs açıldı: %.0f sa, %d yapı çalışıyor, %d kasa"), B.Hours, A9Base::RunningCount(B), B.Crates.Num());
}

void AA9BaseSite::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Board) { Board->RemoveFromParent(); Board = nullptr; }
	if (Reader) { Reader->RemoveFromParent(); Reader = nullptr; }
	if (Lounge) { Lounge->Destroy(); Lounge = nullptr; }
	if (Ops) { Ops->Destroy(); Ops = nullptr; }
	if (IsValid(Orbit)) { Orbit->Destroy(); Orbit = nullptr; }
	EndCrew();
	Rec().Auto.bLive = false;
	RestoreSun();
	A9LunarMemory::Save();   // çıkışta da: son 45 saniye kaybolmasın
	Super::EndPlay(Reason);
}

// ---------------------------------------------------------------------------
// Yapılar
// ---------------------------------------------------------------------------

void AA9BaseSite::BuildVisual(int32 I)
{
	const FA9BaseBuilding& B = Rec().Buildings[I];
	if (!B.State) { return; }
	const FTransform T = Place(I);
	const FA9BuildingSpec& S = A9Base::Buildings()[I];
	if (!Shell[I])
	{
		Shell[I] = Part(*FString::Printf(TEXT("SM_MB_%s_Kabuk"), ShortName[I]), nullptr, true);
		Shell[I]->SetWorldTransform(T);
		ShellMat[I] = Shell[I]->CreateDynamicMaterialInstance(0);
	}
	if (!Fit[I] && AtLeast(B, EA9BuildState::Unpacking))
	{
		Fit[I] = Part(*FString::Printf(TEXT("SM_MB_%s_Modul"), ShortName[I]), nullptr, true);
		Fit[I]->SetWorldTransform(T);
		const TArray<FName> Slots = Fit[I]->GetMaterialSlotNames();
		for (int32 k = 0; k < Slots.Num(); ++k)
		{
			if (Slots[k].ToString().Contains(TEXT("MB_Isik")) || Slots[k].ToString().Contains(TEXT("MB_Ekran"))) { Fit[I]->CreateDynamicMaterialInstance(k); }
		}
		if (S.bPressurised)
		{
			HatchOut[I] = Part(TEXT("SM_AL_UsKapi"), nullptr, true);      // sahibin vanalı kapısı
			Weather(HatchOut[I], Place(I).GetLocation().Z);
			HatchIn[I] = Part(TEXT("SM_HP_Kapi"), nullptr, true);         // sahibin çarklı basınç kapısı (yaşam alanı paketi 03)
			Wheel[I] = Part(TEXT("SM_HP_Cark"));
			const double Long = I == static_cast<int32>(EA9Building::Greenhouse) ? 380.0 : 0.0;
			for (int32 k = 0; k < 2; ++k)
			{
				UPointLightComponent* L = NewObject<UPointLightComponent>(this);
				L->SetupAttachment(Root);
				L->SetMobility(EComponentMobility::Movable);
				L->SetUseInverseSquaredFalloff(false);   // dışarıyla aynı pozlama: ters kare sönümde oda karanlık kalıyordu
				L->SetLightFalloffExponent(2.2f);
				L->SetIntensity(0.f);
				L->SetLightColor(I == static_cast<int32>(EA9Building::Greenhouse) ? FLinearColor(1.f, 0.86f, 0.90f) : FLinearColor(1.f, 0.90f, 0.76f));
				L->SetAttenuationRadius(Long > 0.0 ? 900.f : 760.f);
				L->SetCastShadows(false);
				L->SetLightingChannels(true, true, false);
				L->ComponentTags.Add(FName(ShortName[I]));
				L->RegisterComponent();
				L->SetWorldLocation(T.TransformPosition(FVector(k ? 170.0 + Long : -190.0 - Long, 0.0, 262.0)));
				Lights.Add(L);
			}
		}
		if (I == static_cast<int32>(EA9Building::Power))
		{
			// Dizi: güneşe dönük altı panel, yapının güneş alan yanında.
			FVector Sun(1, 0, 0.3);
			if (const UA9LivingMoonSubsystem* M = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>()) { Sun = M->SunDirection(); }
			const FVector Away = Sun.GetSafeNormal2D(), Side(-Away.Y, Away.X, 0);
			for (int32 k = 0; k < 6; ++k)
			{
				const FVector At = B.At + Away * 1150.0 + Side * ((k - 2.5) * 390.0);
				UStaticMeshComponent* A = Part(TEXT("SM_MB_Gunes"), nullptr, true);
				A->SetWorldLocationAndRotation(FVector(At.X, At.Y, GroundZ(At)), FRotator(0, Away.Rotation().Yaw, 0));
				Arrays.Add(A);
			}
		}
		if (I == static_cast<int32>(EA9Building::Comms)) { Dish = Part(TEXT("SM_MB_Canak")); }
	}
	RefreshVisual(I, 0.f);
	if (B.bCabled) { DrawCable(I); }
}

void AA9BaseSite::RefreshVisual(int32 I, float Dt)
{
	const FA9BaseBuilding& B = Rec().Buildings[I];
	if (!Shell[I]) { return; }
	if (AtLeast(B, EA9BuildState::Connected)) { BankSoil(I); }
	const FA9BuildingSpec& S = A9Base::Buildings()[I];
	const bool bShell = AtLeast(B, EA9BuildState::Shell), bRun = Is(B, EA9BuildState::Running);
	Shell[I]->SetVisibility(B.Printed > 0.0005f);
	if (ShellMat[I]) { ShellMat[I]->SetScalarParameterValue(TEXT("Kesim"), bShell ? 9999.f : B.Printed * A9Base::ShellLayers(I)); ShellMat[I]->SetScalarParameterValue(TEXT("Sicak"), bShell ? 0.f : 1.f); }
	Shell[I]->SetCollisionEnabled(bShell ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
	if (Fit[I])
	{
		// Kasadan açılır: önce yana, sonra yukarı şişer.
		const float U = B.Unpacked;
		const double Flat = FMath::SmoothStep(0.0, 0.55, static_cast<double>(U)), Tall = FMath::SmoothStep(0.35, 1.0, static_cast<double>(U));
		Fit[I]->SetWorldScale3D(FVector(FMath::Lerp(0.16, 1.0, Flat), FMath::Lerp(0.16, 1.0, Flat), FMath::Lerp(0.05, 1.0, Tall)));
		Fit[I]->SetCollisionEnabled(U >= 1.f ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
		const bool bLit = bRun && (A9Base::PowerMade(Rec()) > 0.f || Rec().BatteryKwh > 1.f);
		for (int32 k = 0; k < Fit[I]->GetNumMaterials(); ++k) { if (UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(Fit[I]->GetMaterial(k))) { D->SetScalarParameterValue(TEXT("Guc"), bLit ? 1.f : (TestJob == I ? FMath::Frac(TestT * 3.f) * 0.6f : 0.f)); } }
		// Güç giderse her odada pilli kırmızı acil lamba yanar: hiçbir oda kapkara kalmaz.
		const bool bEmergency = bRun && !bLit;
		const FLinearColor RoomTint = bEmergency ? FLinearColor(1.f, 0.10f, 0.05f) : (I == static_cast<int32>(EA9Building::Greenhouse) ? FLinearColor(1.f, 0.86f, 0.90f) : FLinearColor(1.f, 0.90f, 0.76f));
		const float RoomPower = CVarBaseLight.GetValueOnGameThread() * (bLit ? 1.f : (bEmergency ? 0.22f : 0.f));
		for (UPointLightComponent* L : Lights) { if (L->ComponentTags.Contains(FName(ShortName[I]))) { L->SetLightColor(RoomTint); L->SetIntensity(FMath::FInterpTo(L->Intensity, RoomPower, FMath::Max(Dt, 0.02f), 2.5f)); } }
	}
	if (HatchOut[I])
	{
		const FTransform T = Place(I);
		const double X = S.DoorM * 100.0;
		HatchOut[I]->SetWorldTransform(FTransform(FVector(X + 9.0, -196.0 * FMath::SmoothStep(0.f, 1.f, OutOpen[I]), FloorZ)) * T);
		// Önce çark döner ve pimler çekilir, kanat ancak ondan sonra kayar; kapanırken tersi.
		const FTransform Leaf(FVector(X - LockLen - 9.0, -196.0 * FMath::SmoothStep(0.f, 1.f, (InOpen[I] - WheelShare) / (1.f - WheelShare)), FloorZ));
		HatchIn[I]->SetWorldTransform(Leaf * T);
		if (Wheel[I])
		{
			const double Turn = 540.0 * FMath::SmoothStep(0.f, 1.f, InOpen[I] / WheelShare);
			Wheel[I]->SetWorldTransform(FTransform(FRotator(0.0, 0.0, Turn), FVector(0.0, 0.0, 121.0)) * Leaf * T);
			Wheel[I]->SetVisibility(B.Unpacked >= 1.f);
		}
		const bool bShow = B.Unpacked >= 1.f;
		HatchOut[I]->SetVisibility(bShow); HatchIn[I]->SetVisibility(bShow);
		for (UStaticMeshComponent* H : { HatchOut[I].Get(), HatchIn[I].Get() }) { H->SetCollisionEnabled(bShow ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision); }
	}
	if (Dish && I == static_cast<int32>(EA9Building::Comms))
	{
		// Çanak Dünya'ya bakar; arızada yana kaymıştır.
		FVector Earth(0.6, 0, 0.8);
		if (const UA9LivingMoonSubsystem* M = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>()) { Earth = M->EarthDirection(); }
		if (B.Fault) { Earth = FRotator(-38, 55, 0).RotateVector(Earth); }
		const FQuat Want = FRotationMatrix::MakeFromZ(Earth).ToQuat();
		Dish->SetWorldLocationAndRotation(Place(I).TransformPosition(FVector(-340, 0, 1290)), Dt > 0.f ? FMath::QInterpTo(Dish->GetComponentQuat(), Want, Dt, 0.8f) : Want);
		Dish->SetVisibility(B.Unpacked >= 1.f);
	}
}

void AA9BaseSite::DrawCable(int32 I)
{
	const FA9BaseBuilding& P = Rec().Buildings[static_cast<int32>(EA9Building::Power)];
	if (I == static_cast<int32>(EA9Building::Power) || !P.State) { return; }
	if (!Cable)
	{
		Cable = NewObject<UInstancedStaticMeshComponent>(this);
		Cable->SetMobility(EComponentMobility::Movable);
		Cable->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")));
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_Koyu.M_EX_Koyu"))) { Cable->SetMaterial(0, M); }
		Cable->SetupAttachment(Root);
		Cable->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Cable->SetCullDistances(9000, 12000);
		Cable->RegisterComponent();
	}
	const FVector A = Place(static_cast<int32>(EA9Building::Power)).TransformPosition(FVector(260, 0, 0)), B = Place(I).TransformPosition(Service(I) - FVector(40, 40, 0));
	const int32 N = FMath::Clamp(FMath::CeilToInt32(FVector::Dist2D(A, B) / 180.0), 2, 90);
	FVector Last = A;
	Last.Z = GroundZ(A) + 3.0;
	const FVector Side = FVector::CrossProduct((B - A).GetSafeNormal2D(), FVector::UpVector);
	for (int32 k = 1; k <= N; ++k)
	{
		const double U = static_cast<double>(k) / N;
		FVector Q = FMath::Lerp(A, B, U) + Side * FMath::Sin(U * 9.0 + I) * 38.0 * FMath::Sin(U * UE_DOUBLE_PI);
		Q.Z = GroundZ(Q) + 3.0;
		const FVector D = Q - Last;
		Cable->AddInstance(FTransform(FRotationMatrix::MakeFromZ(D).ToQuat(), (Q + Last) * 0.5, FVector(0.045, 0.045, D.Size() * 0.0103)), true);
		Last = Q;
	}
}

double AA9BaseSite::PlanRadius(int32 I) { return I < A9Base::N ? A9Base::Buildings()[I].RadiusM * 100.0 : 900.0; }

FString AA9BaseSite::CheckPlan(int32 I, const FVector& At, float Yaw, FVector& OutAt) const
{
	const double R = PlanRadius(I);
	const bool bDropPlan = I == A9Base::N;
	double Lo = 1.0e12, Hi = -1.0e12;
	const double Foot = FMath::Min(R, I == static_cast<int32>(EA9Building::Landing) ? 1100.0 : R - 60.0);
	for (int32 k = 0; k < 17; ++k)
	{
		FVector G, N;
		if (!Ground(At + (k == 0 ? FVector::ZeroVector : FRotator(0, k * 45.0, 0).Vector() * (k > 8 ? Foot : Foot * 0.55)), G, N)) { return TEXT("No ground data here"); }
		Lo = FMath::Min(Lo, G.Z); Hi = FMath::Max(Hi, G.Z);
	}
	OutAt = FVector(At.X, At.Y, Hi - FMath::Min(6.0, (Hi - Lo) * 0.2));
	if (FVector::Dist2D(At, Lander) < (bDropPlan ? 4200.0 : R + 1600.0)) { return TEXT("Too close to your lander"); }
	if (FVector::Dist2D(At, Centre) > 16000.0) { return TEXT("Too far from the base"); }
	for (int32 k = 0; k < A9Base::N; ++k)
	{
		const FA9BaseBuilding& B = Rec().Buildings[k];
		if (!B.State || k == I) { continue; }
		const bool bPad = bDropPlan || I == static_cast<int32>(EA9Building::Landing) || k == static_cast<int32>(EA9Building::Landing);
		const double Need = R + A9Base::Buildings()[k].RadiusM * 100.0 + (bPad ? 3200.0 : 800.0);
		if (FVector::Dist2D(At, B.At) < Need) { return FString::Printf(TEXT("Move %.0f m away from %s"), (Need - FVector::Dist2D(At, B.At)) * 0.01 + 1.0, A9Base::Buildings()[k].Code); }
		if (k == static_cast<int32>(EA9Building::Power) && B.State >= static_cast<uint8>(EA9BuildState::Staked))
		{
			FVector Sun(1, 0, 0);
			if (const UA9LivingMoonSubsystem* M = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>()) { Sun = M->SunDirection().GetSafeNormal2D(); }
			if (FVector::Dist2D(At, B.At + Sun * 1150.0) < R + 1150.0) { return TEXT("The solar arrays stand here"); }
		}
	}
	if (bShip && bShipDown && !bLeaving && FVector::Dist2D(At, ShipP) < R + 900.0) { return TEXT("A cargo lander stands here"); }
	if (Hi - Lo > 62.0) { return FString::Printf(TEXT("Too uneven: %.0f cm. The limit is 62"), Hi - Lo); }
	return FString();
}

bool AA9BaseSite::Suggest(int32 I, FVector& OutAt, float& OutYaw) const
{
	double Best = 1.0e12;
	const bool bPad = I == static_cast<int32>(EA9Building::Landing) || I == A9Base::N;
	for (int32 r = bPad ? 7 : 0; r < 15; ++r)
	{
		for (int32 a = 0; a < 20; ++a)
		{
			const FVector At = Centre + FRotator(0, a * 18.0 + r * 7.0, 0).Vector() * (r * 850.0);
			const float Yaw = static_cast<float>((Centre - At).IsNearlyZero(10.0) ? (-Heading).Rotation().Yaw : (Centre - At).Rotation().Yaw);
			FVector Q;
			if (!CheckPlan(I, At, Yaw, Q).IsEmpty()) { continue; }
			const double S = r * 850.0 + (Q.Z - GroundZ(At)) * 20.0;
			if (S < Best) { Best = S; OutAt = Q; OutYaw = Yaw; }
		}
		if (Best < 1.0e11) { return true; }
	}
	return false;
}

void AA9BaseSite::BeginPlan(int32 I)
{
	PlanFor = I;
	bHint = Suggest(I, HintAt, HintYaw);
	OpenPanel(EPanel::Closed);
	if (I == A9Base::N) { Tell(TEXT("Walk to the place where cargo landers should come down. The stakes show the safe circle"), 8.f); return; }
	Tell(FString::Printf(TEXT("%s: walk to the place you want. The stakes show its size, the door faces you"), A9Base::Buildings()[I].Code), 8.f);
}

void AA9BaseSite::DrawPlan()
{
	while (Stakes.Num() < 16) { UStaticMeshComponent* C = Part(TEXT("SM_MB_Kazik")); C->SetVisibility(false); Stakes.Add(C); }
	const bool bMark = bShip && !bShipDown && !bPadMark;
	const bool bPlan = PlanFor >= 0;
	int32 Staked = -1;
	for (int32 i = 0; i < A9Base::N; ++i) { if (Is(Rec().Buildings[i], EA9BuildState::Staked)) { Staked = i; } }
	for (int32 k = 0; k < Stakes.Num(); ++k)
	{
		const bool bOn = bPlan || bMark || Staked >= 0;
		Stakes[k]->SetVisibility(bOn);
		if (!bOn) { continue; }
		const FVector C = bPlan ? PlanAt : (Staked >= 0 ? Rec().Buildings[Staked].At : Mark);
		const double R = bPlan ? PlanRadius(PlanFor) : (Staked >= 0 ? A9Base::Buildings()[Staked].RadiusM * 100.0 : 900.0);
		const FVector P = C + FRotator(0, k * 22.5 + (bPlan ? PlanYaw : 0.f), 0).Vector() * R;
		Stakes[k]->SetWorldLocationAndRotation(FVector(P.X, P.Y, GroundZ(P)), FRotator(0, k * 22.5, 0));
	}
}

// ---------------------------------------------------------------------------
// Robotlar
// ---------------------------------------------------------------------------

void AA9BaseSite::BuildBots(const FVector& Near)
{
	if (bBots) { return; }
	bBots = true;
	const TCHAR* Names[] = { TEXT("SM_MB_Yazici"), TEXT("SM_MB_Kazici"), TEXT("SM_MB_Tasiyici") };
	FBot* L[] = { &Printer, &Digger, &Carrier };
	for (int32 i = 0; i < 3; ++i)
	{
		FBot& B = *L[i];
		B.Root = NewObject<USceneComponent>(this);
		B.Root->SetMobility(EComponentMobility::Movable);
		B.Root->SetupAttachment(Root);
		B.Root->RegisterComponent();
		Keep.Add(B.Root);
		// Kazıcı, sahibin ISRU-1 resmine göre (24.12.2026): kendi gövdesi ve metal tekerleri. Varlık yoksa eskisi kalır.
		const bool bNew = i == 1 && FindOrLoad(IsruRoot + FString(TEXT("Isru")));
		B.Body = Part(bNew ? *(IsruRoot + FString(TEXT("Isru"))) : Names[i], B.Root);
		for (int32 w = 0; w < 4; ++w) { B.Wheel[w] = Part(bNew ? *(IsruRoot + FString(TEXT("IsruTeker"))) : TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Arac_Teker"), B.Root); if (bNew) { OnMoon(B.Wheel[w]); } }
		if (bNew) { OnMoon(B.Body); bIsru = true; }
		B.P = Near + FRotator(0, B.Yaw + i * 120.0, 0).Vector() * 420.0;
		B.P.Z = GroundZ(B.P);
		PoseBot(B, 0.f);
	}
	Arm1 = Part(TEXT("SM_MB_Kol"));
	Arm2 = Part(TEXT("SM_MB_Kol"));
	Nozzle = Part(TEXT("SM_MB_Uc"));
	Drum = Part(bIsru ? *(IsruRoot + FString(TEXT("IsruTambur"))) : TEXT("SM_MB_Tambur"), Digger.Root);
	Drum->SetRelativeLocation(FVector(195, 0, 42));
	if (bIsru)
	{
		OnMoon(Drum);
		DrumArm = Part(*(IsruRoot + FString(TEXT("IsruKol"))), Digger.Root); OnMoon(DrumArm);
		DrumArm2 = Part(*(IsruRoot + FString(TEXT("IsruKol"))), Digger.Root); OnMoon(DrumArm2);
		Drum2 = Part(*(IsruRoot + FString(TEXT("IsruTambur"))), Digger.Root); OnMoon(Drum2);
		UMaterialInterface* Soil = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Mars/Materials/M_MR_Toprak.M_MR_Toprak"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (Soil) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Soil, this); D->SetScalarParameterValue(TEXT("Mars"), 0.f); Grain = UA9Grains::Make(this, Root, D, 1.62, 0.0); }
		PoseDrum(0.f, 0.f);
	}
	Glow = NewObject<UPointLightComponent>(this);
	Glow->SetupAttachment(Root);
	Glow->SetMobility(EComponentMobility::Movable);
	Glow->SetIntensityUnits(ELightUnits::Candelas);
	Glow->SetLightColor(FLinearColor(1.f, 0.42f, 0.10f));
	Glow->SetAttenuationRadius(320.f);
	Glow->SetCastShadows(false);
	Glow->SetIntensity(0.f);
	Glow->RegisterComponent();
}

/** Önü toprakta, arkası havada; giderken ikisi de kalkar. Toprak havasız yerde düz parabolle düşer. */
void AA9BaseSite::PoseDrum(float Dt, float Turn)
{
	if (!bIsru || !DrumArm || !DrumArm2 || !Drum2) { return; }
	const bool bLow = Turn != 0.f && Turn > 0.f;
	DrumDown = Dt > 0.f ? FMath::FInterpTo(DrumDown, bLow ? 1.0 : 0.0, static_cast<double>(Dt), 1.6) : 0.0;
	DrumTurn += Turn * Dt;
	const double A = FMath::Lerp(14.0, -28.5, DrumDown), C = FMath::Lerp(20.0, 26.0, DrumDown);      // kol açısı, derece
	const FVector S0(86, 0, 96), S1(-80, 0, 100);
	DrumArm->SetRelativeLocationAndRotation(S0, FRotator(A, 0.0, 0.0));
	DrumArm2->SetRelativeLocationAndRotation(S1, FRotator(C, 180.0, 0.0));
	Drum->SetRelativeLocationAndRotation(S0 + FRotator(A, 0.0, 0.0).Vector() * 124.0, FQuat(FVector::RightVector, DrumTurn));
	Drum2->SetRelativeLocationAndRotation(S1 + FRotator(C, 180.0, 0.0).Vector() * 124.0, FQuat(FVector::RightVector, Turn < 0.f ? DrumTurn : 0.0));
	if (!Grain || Dt <= 0.f) { return; }
	if (Turn != 0.f && !bResting && (Turn < 0.f || DrumDown > 0.9))
	{
		GrainIn += Dt * (Turn > 0.f ? 26.f : 60.f);
		const int32 N = FMath::FloorToInt32(GrainIn);
		GrainIn -= N;
		const FTransform T = Drum->GetComponentTransform();
		const double Side = FMath::RandBool() ? 1.0 : -1.0;
		const FVector At = T.GetLocation() + Digger.Root->GetComponentQuat().RotateVector(FVector(Turn > 0.f ? 24.0 : 8.0, Side * FMath::FRandRange(18.0, 64.0), Turn > 0.f ? 28.0 : -30.0));
		if (N > 0) { Grain->Emit(At, Digger.Root->GetComponentQuat().RotateVector(FVector(Turn > 0.f ? 55.0 : 12.0, 0, Turn > 0.f ? 60.0 : 0.0)), 26.0, N, GroundZ(At)); }
	}
	Grain->Advance(Dt);
}

void AA9BaseSite::PoseBot(FBot& B, float Dt)
{
	const FQuat Y(FVector::UpVector, FMath::DegreesToRadians(B.Yaw));
	double Z[4];
	for (int32 w = 0; w < 4; ++w) { Z[w] = GroundZ(B.P + Y.RotateVector(FVector(w & 1 ? 114.0 : -114.0, w & 2 ? 92.0 : -92.0, 0.0))); }
	const double Mean = (Z[0] + Z[1] + Z[2] + Z[3]) * 0.25;
	B.P.Z = Dt > 0.f ? FMath::FInterpTo(B.P.Z, Mean, static_cast<double>(Dt), 7.0) : Mean;
	const double Pitch = FMath::Atan2((Z[1] + Z[3] - Z[0] - Z[2]) * 0.5, 228.0), RollA = FMath::Atan2((Z[2] + Z[3] - Z[0] - Z[1]) * 0.5, 184.0);
	B.Root->SetWorldLocationAndRotation(B.P, FRotator(FMath::RadiansToDegrees(Pitch), B.Yaw, FMath::RadiansToDegrees(RollA)));
	B.Roll += B.Speed * Dt / 41.0;
	for (int32 w = 0; w < 4; ++w) { B.Wheel[w]->SetRelativeLocationAndRotation(FVector(w & 1 ? 114.0 : -114.0, w & 2 ? 92.0 : -92.0, 41.0), FQuat(FVector::RightVector, B.Roll)); }
}

bool AA9BaseSite::MoveBot(FBot& B, const FVector& To, float Dt, double Stop, double Max)
{
	FVector D(To.X - B.P.X, To.Y - B.P.Y, 0.0);
	const double Dist = D.Size();
	if (Dist < Stop) { B.Speed = FMath::FInterpTo(B.Speed, 0.0, static_cast<double>(Dt), 6.0); PoseBot(B, Dt); return true; }
	D /= Dist;
	// Yapılar, araçlar ve öteki robotlar: yanından dolaş.
	FVector Push = FVector::ZeroVector;
	auto Avoid = [&](const FVector& C, double R)
	{
		const FVector A(C.X - B.P.X, C.Y - B.P.Y, 0.0);
		const double Along = FVector::DotProduct(A, D), Full = A.Size();
		if (FVector::Dist2D(To, C) < R || Along < 0.0 || Along > Dist || Along > R + 900.0) { return; }
		const FVector Off = A - D * Along;
		if (Off.Size() > R) { return; }
		const FVector S = Off.IsNearlyZero(5.0) ? FVector(-D.Y, D.X, 0) : -Off.GetSafeNormal();
		Push += S * (Full < R ? 3.0 : 1.4) - (Full < R ? A.GetSafeNormal() * 1.5 : FVector::ZeroVector);
	};
	for (int32 i = 0; i < A9Base::N; ++i) { const FA9BaseBuilding& X = Rec().Buildings[i]; if (X.State && !(X.State < static_cast<uint8>(EA9BuildState::Shell) && &B == &Printer)) { Avoid(X.At, A9Base::Buildings()[i].RadiusM * 100.0 + 190.0); } }
	Avoid(Lander, 800.0);
	if (bShip && bShipDown && !bLeaving) { Avoid(ShipP, A9Base::Vehicles()[Rec().Flight.Vehicle].LegCm + 160.0); }
	D = (D + Push).GetSafeNormal2D();
	const double Off = FMath::FindDeltaAngleDegrees(B.Yaw, D.Rotation().Yaw);
	const double Fast = Max / 260.0;     // dinlenirken robotlar da hızlı akar
	B.Yaw += FMath::Clamp(Off, -70.0 * Dt * Fast, 70.0 * Dt * Fast);
	const double Want = FMath::Abs(Off) > 40.0 ? Max * 0.12 : FMath::Min(Max, Dist * 1.6 + 25.0);
	B.Speed = FMath::FInterpTo(B.Speed, Want, static_cast<double>(Dt), 3.0);
	B.P += FRotator(0, B.Yaw, 0).Vector() * FMath::Min(B.Speed * Dt, Dist);
	PoseBot(B, Dt);
	return false;
}

void AA9BaseSite::TickPrinter(float Dt)
{
	if (!bBots) { return; }
	const double Max = bResting ? 2600.0 : 260.0;
	const int32 Job = A9Base::PrintJob(Rec());
	FVector Tip;
	bool bLay = false;
	if (Job >= 0)
	{
		const FA9BaseBuilding& B = Rec().Buildings[Job];
		const FTransform T = Place(Job);
		const FVector N = A9Base::NozzleAt(Job, B.Printed);
		const double R = FVector2D(N).Size(), Stand = Job == static_cast<int32>(EA9Building::Landing) ? R + 430.0 : FMath::Max(A9Base::Buildings()[Job].RadiusM * 100.0 + 90.0, R + 330.0);
		const FVector Dir = R > 20.0 ? FVector(N.X, N.Y, 0) / R : FVector(1, 0, 0);
		const FVector To = T.TransformPosition(Dir * Stand);
		const bool bThere = MoveBot(Printer, To, Dt, 70.0, Max);
		Tip = T.TransformPosition(N);
		bLay = FVector::Dist2D(Printer.P, Tip) < ArmLen * 1.9 && (bThere || FVector::Dist2D(Printer.P, To) < 420.0);
	}
	else { MoveBot(Printer, Centre + FRotator(0, 200, 0).Vector() * 1500.0, Dt, 260.0, Max); }
	const FVector Base = Printer.Root->GetComponentTransform().TransformPosition(FVector(0, 0, 112));
	if (!bLay) { Tip = Printer.Root->GetComponentTransform().TransformPosition(FVector(330, 0, 235)); }
	// İki parçalı kol: dirsek yukarıda.
	FVector Wrist = Tip + FVector(0, 0, 100);
	FVector D = Wrist - Base;
	const double L = FMath::Clamp(D.Size(), 80.0, ArmLen * 1.985);
	D = D.GetSafeNormal() * L;
	Wrist = Base + D;
	const double A = FMath::Acos(FMath::Clamp(L * 0.5 / ArmLen, -1.0, 1.0));
	const FVector Axis = FVector::CrossProduct(D, FVector::UpVector).GetSafeNormal(1.0e-6, FVector::RightVector);
	const FVector Up = FQuat(Axis, A).RotateVector(D.GetSafeNormal());
	const FVector Elbow = Base + (Up.Z >= FQuat(Axis, -A).RotateVector(D.GetSafeNormal()).Z ? Up : FQuat(Axis, -A).RotateVector(D.GetSafeNormal())) * ArmLen;
	Arm1->SetWorldLocationAndRotation(Base, FRotationMatrix::MakeFromZX(Elbow - Base, Axis).ToQuat());
	Arm2->SetWorldLocationAndRotation(Elbow, FRotationMatrix::MakeFromZX(Wrist - Elbow, Axis).ToQuat());
	Nozzle->SetWorldLocationAndRotation(Wrist, FRotator(0, Printer.Yaw, 0));
	const bool bHot = bLay && Rec().Buildings[Job].Printed > 0.f;
	Glow->SetWorldLocation(Tip + FVector(0, 0, 14));
	Glow->SetIntensity(bHot ? 7.f + 2.f * FMath::Sin(Clock * 23.f) : 0.f);
}

void AA9BaseSite::TickDigger(float Dt)
{
	if (!bBots) { return; }
	const double Max = bResting ? 2600.0 : 260.0;
	FVector Pit = Centre + FRotator(0, 215, 0).Vector() * 6200.0 + FRotator(0, DigT * 9.0, 0).Vector() * 500.0;
	// Basım yokken kazıcı seçilen cevher yerine gider.
	const FA9IndustryRecord& Ind = Rec().Industry;
	if (Ind.Sites.IsValidIndex(Ind.Works.Dig) && !Ind.Sites[Ind.Works.Dig].At.IsZero() && A9Base::PrintJob(Rec()) < 0) { Pit = Ind.Sites[Ind.Works.Dig].At + FRotator(0, 70, 0).Vector() * 520.0; }
	const FVector Pile = Centre + FRotator(0, 215, 0).Vector() * 3300.0;
	const bool bWork = Rec().FeedT < 39.f || A9Base::PrintJob(Rec()) >= 0;
	const float Fast = bResting ? 9.f : 1.f;
	float Turn = 0.f;
	if (DigStep == 0) { if (MoveBot(Digger, Pit, Dt, 120.0, Max)) { DigStep = 1; DigT = 0.f; } }
	else if (DigStep == 1) { DigT += Dt * Fast; if (bWork) { Digger.Speed = 0.0; Digger.P += FRotator(0, Digger.Yaw, 0).Vector() * 9.0 * Dt; PoseBot(Digger, Dt); if (bIsru) { Turn = 3.2f; } else { Drum->SetRelativeRotation(FQuat(FVector::RightVector, DigT * 3.2)); } } if (DigT > 14.f && bWork) { DigStep = 2; } }
	else if (DigStep == 2) { if (MoveBot(Digger, Pile, Dt, 420.0, Max)) { DigStep = 3; DigT = 0.f; } }
	else { DigT += Dt * Fast; Digger.Speed = 0.0; PoseBot(Digger, Dt); if (bIsru) { Turn = -3.2f; } else { Drum->SetRelativeRotation(FQuat(FVector::RightVector, -DigT * 3.2)); } if (DigT > 6.f) { DigStep = 0; } }
	PoseDrum(Dt, Turn);
	const float T = Rec().FeedT;
	Heap->SetVisibility(T > 0.2f);
	const double S = FMath::Pow(FMath::Max(static_cast<double>(T), 0.2) / 1.7 / 0.9, 1.0 / 3.0);
	Heap->SetWorldLocationAndRotation(FVector(Pile.X, Pile.Y, GroundZ(Pile) - 4.0), FQuat::Identity);
	Heap->SetWorldScale3D(FVector(S));
}

void AA9BaseSite::SpawnCrate(const FA9Crate& C)
{
	if (C.State == static_cast<uint8>(EA9CrateState::Used) || CrateMesh.Contains(C.Id)) { return; }
	static const TCHAR* Size[] = { TEXT("SM_MB_Kasa_S"), TEXT("SM_MB_Kasa_M"), TEXT("SM_MB_Kasa_L") };
	UStaticMeshComponent* M = Part(Size[A9Base::Items()[C.Item].Crate], nullptr, true);
	M->SetWorldLocationAndRotation(C.At, FRotator(0, C.Yaw, 0));
	CrateMesh.Add(C.Id, M);
}

FVector AA9BaseSite::DropFor(const FA9Crate& C) const
{
	const int32 For = A9Base::Items()[C.Item].For;
	FVector At;
	if (For >= 0 && Rec().Buildings[For].State)
	{
		// Yapının kapı tarafı, servis panelinin karşı yanı.
		const double R = A9Base::Buildings()[For].RadiusM * 100.0;
		At = Place(For).TransformPosition(FVector(R * 0.80 + 260.0, -R * 0.55 - 160.0, 0.0));
	}
	else
	{
		const int32 k = C.Id % 12;
		At = Centre + FRotator(0, 150, 0).Vector() * 2100.0 + FVector((k % 4) * 340.0 - 500.0, (k / 4) * 300.0 - 300.0, 0.0);
	}
	At.Z = GroundZ(At);
	return At;
}

void AA9BaseSite::TickCarrier(float Dt)
{
	if (!bBots && Rec().bRobots) { BuildBots(Centre); }      // robotlar bu karede çalışmaya başlamış olabilir
	FA9BaseRecord& B = Rec();
	const double Max = bResting ? 2600.0 : 330.0;
	const float Fast = bResting ? 8.f : 1.f;
	const FA9VehicleSpec& V = A9Base::Vehicles()[B.Flight.Vehicle];
	const FTransform ShipT(FRotator(0, ShipYaw, 0), ShipP);
	const FVector Deck = ShipT.TransformPosition(FVector(V.DeckCm * 0.30, 0, V.DeckCm)), Foot = ShipT.TransformPosition(FVector(V.LegCm + V.DeckCm * 1.05, 0, 0));
	auto Find_ = [&B](int32 Id) { return B.Crates.FindByPredicate([Id](const FA9Crate& C) { return C.Id == Id; }); };
	FA9Crate* C = Carry.Crate >= 0 ? Find_(Carry.Crate) : nullptr;
	if (!C)
	{
		if (Carry.Crate >= 0) { Carry = FCarry(); }
		if (bShip && bShipDown && !bLeaving)
		{
			// Robotlar henüz kasadaysa önce onlar iner; taşıyıcı olmadan başka kasa inmez.
			for (FA9Crate& X : B.Crates) { if (X.State == static_cast<uint8>(EA9CrateState::Aboard) && (B.bRobots || X.Item == 0)) { Carry.Crate = X.Id; Carry.Step = 0; Carry.T = 0.f; SpawnCrate(X); return; } }
			if (!B.bRobots) { return; }
		}
		if (bBots) { MoveBot(Carrier, Centre + FRotator(0, 165, 0).Vector() * 1500.0, Dt, 260.0, Max); }
		if (B.Flight.State == static_cast<uint8>(EA9CargoState::Landed) && !B.Crates.ContainsByPredicate([](const FA9Crate& X) { return X.State == static_cast<uint8>(EA9CrateState::Aboard) || X.State == static_cast<uint8>(EA9CrateState::Moving); }))
		{
			B.Flight.State = static_cast<uint8>(EA9CargoState::Unloaded);
			SinceDown = 0.0;
			Tell(TEXT("The lander is empty. Check in every crate"), 6.f);
			Save(true);
		}
		return;
	}
	UStaticMeshComponent* M = CrateMesh.FindRef(C->Id);
	if (!M) { SpawnCrate(*C); M = CrateMesh.FindRef(C->Id); }
	const bool bAlone = !B.bRobots;
	const FVector Bed = bBots ? Carrier.Root->GetComponentTransform().TransformPosition(FVector(-20, 0, 100)) : Foot;
	const FQuat BedQ = bBots ? Carrier.Root->GetComponentQuat() : FQuat(FRotator(0, ShipYaw, 0));
	Carry.T += Dt * Fast;
	switch (Carry.Step)
	{
	case 0:   // taşıyıcı rampaya yanaşır
		M->SetWorldLocationAndRotation(Deck, FRotator(0, ShipYaw, 0));
		if (bAlone || MoveBot(Carrier, Foot + (Foot - ShipP).GetSafeNormal2D() * 230.0, Dt, 130.0, Max)) { Carry.Step = 1; Carry.T = 0.f; C->State = static_cast<uint8>(EA9CrateState::Moving); Sound(TEXT("SW_EX_Kenetlenme"), 0.35f); }
		break;
	case 1:   // rampadan kayar
	{
		const double U = FMath::SmoothStep(0.0, 1.0, static_cast<double>(FMath::Min(1.f, Carry.T / 7.f)));
		const FVector End = bAlone ? FVector(Foot.X, Foot.Y, GroundZ(Foot)) : Bed;
		const FVector Slide = FVector(Foot.X, Foot.Y, GroundZ(Foot) + 40.0);
		M->SetWorldLocationAndRotation(U < 0.7 ? FMath::Lerp(Deck, Slide, U / 0.7) : FMath::Lerp(Slide, End, (U - 0.7) / 0.3), FRotator(U < 0.7 ? -38.0 * FMath::Sin(U / 0.7 * UE_DOUBLE_PI) : 0.0, ShipYaw, 0));
		if (bBots) { Carrier.Speed = 0.0; PoseBot(Carrier, Dt); }
		if (Carry.T >= 7.f)
		{
			if (bAlone) { C->State = static_cast<uint8>(EA9CrateState::OnGround); C->At = End; C->Yaw = static_cast<float>(ShipYaw); Carry = FCarry(); Tell(TEXT("The robots are on the ground. Check in their crate"), 8.f); Save(true); break; }
			Carry.Step = 2;
			Carry.To = DropFor(*C);
		}
		break;
	}
	case 2:   // hedefe sürer
		M->SetWorldLocationAndRotation(Bed, BedQ);
		if (MoveBot(Carrier, Carry.To, Dt, 260.0, Max)) { Carry.Step = 3; Carry.T = 0.f; }
		break;
	default:  // indirir
	{
		const double U = FMath::SmoothStep(0.0, 1.0, static_cast<double>(FMath::Min(1.f, Carry.T / 4.f)));
		const FVector Out = Carrier.P - FRotator(0, Carrier.Yaw, 0).Vector() * 330.0;
		const FVector End(Out.X, Out.Y, GroundZ(Out));
		M->SetWorldLocationAndRotation(FMath::Lerp(Bed, End, U) + FVector(0, 0, 60.0 * FMath::Sin(U * UE_DOUBLE_PI)), BedQ);
		Carrier.Speed = 0.0;
		PoseBot(Carrier, Dt);
		if (Carry.T >= 4.f) { C->State = static_cast<uint8>(EA9CrateState::Delivered); C->At = End; C->Yaw = static_cast<float>(Carrier.Yaw); M->SetWorldLocationAndRotation(End, FRotator(0, C->Yaw, 0)); UE_LOG(LogA9BaseSite, Display, TEXT("[A9] Kasa %d indirildi: %s"), C->Id, A9Base::Items()[C->Item].Name); Carry = FCarry(); Save(false); }
		break;
	}
	}
}

// ---------------------------------------------------------------------------
// Hava kilidi
// ---------------------------------------------------------------------------

void AA9BaseSite::TickLocks(float Dt)
{
	for (int32 i = 0; i < A9Base::N; ++i)
	{
		if (!HatchOut[i]) { continue; }
		const bool bRun = Is(Rec().Buildings[i], EA9BuildState::Running);
		// İki kapak aynı anda açılamaz: önce diğeri kapanır, sonra basınç değişir.
		const float WantP = WantOut[i] ? 0.f : (WantIn[i] ? 1.f : Lock[i]);
		if (OutOpen[i] <= 0.f && InOpen[i] <= 0.f && Lock[i] != WantP) { const float Was = Lock[i]; Lock[i] = FMath::FInterpConstantTo(Lock[i], WantP, Dt, 1.f / LockSeconds); if (Was == 1.f || Was == 0.f) { Sound(TEXT("SW_EX_Kademe"), 0.12f); } }
		OutOpen[i] = FMath::FInterpConstantTo(OutOpen[i], bRun && WantOut[i] && Lock[i] <= 0.f ? 1.f : 0.f, Dt, 0.9f);
		InOpen[i] = FMath::FInterpConstantTo(InOpen[i], bRun && WantIn[i] && Lock[i] >= 1.f ? 1.f : 0.f, Dt, 0.5f);
	}
}

bool AA9BaseSite::IsOnFloor(const FVector& P) const
{
	for (int32 i = 0; i < A9Base::N; ++i)
	{
		const FA9BaseBuilding& B = Rec().Buildings[i];
		if (B.Unpacked < 1.f && !(i == static_cast<int32>(EA9Building::Landing) && AtLeast(B, EA9BuildState::Shell))) { continue; }
		if (FVector::Dist2D(P, B.At) < (A9Base::Buildings()[i].RadiusM + 0.9) * 100.0) { return true; }
	}
	return false;
}

bool AA9BaseSite::IsSeated() const { return (Lounge && Lounge->IsSeated()) || (Ops && Ops->IsInside()) || (IsValid(Orbit) && Orbit->IsOpen()) || Gym.IsValid() || Works.IsValid() || Cave.IsValid() || DarkRun.IsValid() || (Drone.IsValid() && Drone->IsOpen()) || (MarsShip.IsValid() && MarsShip->IsOpen()); }

void AA9BaseSite::OpenDrone(int32 Which)
{
	if (Drone.IsValid() && Drone->IsOpen()) { return; }
	if (bResting) { SetResting(false); }
	OpenPanel(EPanel::Closed);
	// Kalkış yeri: iniş aracından 14 m ötede, üssün ters yanında.
	const FVector Away = (Lander - Centre).GetSafeNormal2D();
	FVector At = Lander + (Away.IsNearlyZero() ? FVector::ForwardVector : Away) * 1400.0;
	At.Z = GroundZ(At);
	Drone = AA9DroneFlight::Open(GetWorld(), Which, At);
	if (!Drone.IsValid()) { Tell(TEXT("The drone is not ready"), 5.f); }
}

void AA9BaseSite::OpenMarsLanding()
{
	if (IsSeated()) { return; }
	if (bResting) { SetResting(false); }
	OpenPanel(EPanel::Closed);
	MarsShip = AA9MarsLander::Open(GetWorld());
	if (!MarsShip.IsValid()) { Tell(TEXT("The simulator is not ready"), 5.f); }
}

bool AA9BaseSite::AtGym(const FVector& P) const
{
	// Yaşam modülünün kapıdan uzak ucu: spor odasının kapağı.
	constexpr int32 H = static_cast<int32>(EA9Building::Habitat);
	if (!A9Base::Running(Rec(), EA9Building::Habitat)) { return false; }
	const FVector L = Local(H, P);
	const double D = A9Base::Buildings()[H].DoorM * 100.0;
	return L.X < -230.0 && L.X > -D && FMath::Abs(L.Y) < 110.0;      // iki yatak bölmesinin arasındaki geçit
}

// Çökmüş tünelin ağzı: üssün dışında, yapılardan uzak ve düz bir yer. Aynı arazi hep aynı yeri verir.
void AA9BaseSite::PlaceCave()
{
	bCaveSought = true;
	UStaticMesh* Rim = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/Cave/Meshes/SM_MG_Agiz.SM_MG_Agiz"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UStaticMesh* Tripod = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/Cave/Meshes/SM_MG_Ayak.SM_MG_Ayak"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Rim) { return; }
	double Best = 1.0e9;
	for (int32 k = 0; k < 24; ++k)
	{
		const FVector Try = Centre + FRotator(0.0, k * 15.0, 0.0).Vector() * (15500.0 + 900.0 * (k % 3));
		FVector P, N;
		if (!Ground(Try, P, N)) { continue; }
		double Rough = 0.0;
		for (int32 j = 0; j < 8; ++j) { FVector Q, M; if (Ground(P + FRotator(0.0, j * 45.0, 0.0).Vector() * 750.0, Q, M)) { Rough = FMath::Max(Rough, FMath::Abs(Q.Z - P.Z)); } else { Rough += 500.0; } }
		if (Rough < Best) { Best = Rough; CaveAt = P; }
	}
	if (Best > 900.0) { CaveAt = FVector::ZeroVector; return; }
	auto Put = [this](UStaticMesh* M)
	{
		if (!M) { return; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetStaticMesh(M);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
		C->SetCollisionResponseToAllChannels(ECR_Ignore);
		C->SetupAttachment(Root);
		C->RegisterComponent();
		C->SetWorldLocation(CaveAt);
	};
	Put(Rim); Put(Tripod);
	UE_LOG(LogA9BaseSite, Display, TEXT("[A9] US mağara ağzı: üsten %.0f m, pürüz %.1f m"), FVector::Dist2D(CaveAt, Centre) * 0.01, Best * 0.01);
}

void AA9BaseSite::ToCave(double Cm)
{
	if (CaveAt.IsZero() || !Who.IsValid()) { return; }
	const FVector Back = (Centre - CaveAt).GetSafeNormal2D();
	FVector P, N;
	if (Ground(CaveAt + Back * Cm, P, N)) { Who->SetActorLocation(P + FVector(0, 0, 120), false, nullptr, ETeleportType::TeleportPhysics); Who->FaceYaw(static_cast<float>((-Back).Rotation().Yaw)); }
}

bool AA9BaseSite::AtCave(const FVector& P) const { return !CaveAt.IsZero() && FVector::Dist2D(P, CaveAt) < 620.0; }

bool AA9BaseSite::AtWorks(const FVector& P) const
{
	constexpr int32 H = static_cast<int32>(EA9Building::Storage);
	if (!A9Base::Running(Rec(), EA9Building::Storage)) { return false; }
	const FVector L = Local(H, P);
	const double D = A9Base::Buildings()[H].DoorM * 100.0;
	return L.X < -D * 0.35 && L.X > -D && FMath::Abs(L.Y) < 160.0;
}

bool AA9BaseSite::AtDark(const FVector& P) const
{
	constexpr int32 H = static_cast<int32>(EA9Building::Garage);
	if (!A9Base::Running(Rec(), EA9Building::Garage) || !AA9ShadowRun::Ready()) { return false; }
	const FVector L = Local(H, P);
	const double D = A9Base::Buildings()[H].DoorM * 100.0;
	return L.X > D + 60.0 && L.X < D + 420.0 && L.Y > 170.0 && L.Y < 420.0;      // kapının sağ yanı; kapının önü onarım ve hizmetindir
}

void AA9BaseSite::OpenOrbit(bool bJoin)
{
	if (IsValid(Orbit) && Orbit->IsOpen()) { return; }
	if (bResting) { SetResting(false); }
	OpenPanel(EPanel::Closed);
	Orbit = GetWorld()->SpawnActor<AA9ItvOrbit>();
	if (Orbit && !Orbit->Begin(this, bJoin)) { Orbit->Destroy(); Orbit = nullptr; Tell(TEXT("Nothing is in orbit yet"), 5.f); }
}

bool AA9BaseSite::LoungePlace(FVector& OutAt) const
{
	const FA9BaseRecord& B = Rec();
	const FVector Hab = B.Buildings[static_cast<int32>(EA9Building::Habitat)].State ? B.Buildings[static_cast<int32>(EA9Building::Habitat)].At : Centre;
	double Best = 1.0e12;
	for (int32 k = 0; k < 48; ++k)
	{
		const FVector At = Hab + FRotator(0, k * 22.5, 0).Vector() * (1550.0 + 450.0 * (k / 16));
		bool bClear = FVector::Dist2D(At, Lander) > 1300.0 && (B.LoungeAt.IsZero() || FVector::Dist2D(At, B.LoungeAt) > 1150.0) && (B.Ops.At.IsZero() || FVector::Dist2D(At, B.Ops.At) > 1150.0) && (!B.bDrop || FVector::Dist2D(At, B.Drop) > 1700.0);
		for (int32 i = 0; i < A9Base::N && bClear; ++i) { bClear = !B.Buildings[i].State || FVector::Dist2D(At, B.Buildings[i].At) > PlanRadius(i) + 620.0; }
		if (!bClear) { continue; }
		double Lo = 1.0e12, Hi = -1.0e12;
		for (int32 q = 0; q < 9; ++q) { const double Z = GroundZ(At + (q ? FRotator(0, q * 45.0, 0).Vector() * 330.0 : FVector::ZeroVector)); Lo = FMath::Min(Lo, Z); Hi = FMath::Max(Hi, Z); }
		const double Score = (Hi - Lo) + (k / 16) * 12.0;
		if (Score < Best) { Best = Score; OutAt = FVector(At.X, At.Y, Hi); }
	}
	return Best < 1.0e11;
}

bool AA9BaseSite::IsBreathable(const FVector& P) const
{
	if (IsSeated()) { return true; }
	for (int32 i = 0; i < A9Base::N; ++i)
	{
		const FA9BuildingSpec& S = A9Base::Buildings()[i];
		const FA9BaseBuilding& B = Rec().Buildings[i];
		if (!S.bPressurised || !Is(B, EA9BuildState::Running) || B.PressureKpa < 20.f) { continue; }
		const FVector L = Local(i, P);
		const double X = S.DoorM * 100.0;
		if (FVector2D(L).Size() < S.RadiusM * 100.0 && L.X < X - LockLen) { return true; }
		if (L.X >= X - LockLen && L.X < X && FMath::Abs(L.Y) < 110.0) { return Lock[i] > 0.6f; }
	}
	return false;
}

void AA9BaseSite::AddKeepOut(TArray<TPair<FVector, double>>& Out) const
{
	for (int32 i = 0; i < A9Base::N; ++i) { if (AtLeast(Rec().Buildings[i], EA9BuildState::Printing) && i != static_cast<int32>(EA9Building::Landing)) { Out.Emplace(Rec().Buildings[i].At, A9Base::Buildings()[i].RadiusM * 100.0 + 150.0); } }
}

// ---------------------------------------------------------------------------
// Astronotla etkileşim
// ---------------------------------------------------------------------------

int32 AA9BaseSite::ServiceJob(const FVector& P) const
{
	// Bekleyen iş kapıdan önce gelir: bir yapının hizmet noktası komşunun hava kilidine yakınsa aynı tuş kapıyı açıp kapatıyordu.
	int32 Best = -1;
	double Near = 230.0;
	for (int32 i = 0; i < A9Base::N; ++i)
	{
		const FA9BaseBuilding& X = Rec().Buildings[i];
		const FVector L = Local(i, P);
		if (A9Base::Buildings()[i].bPressurised && Is(X, EA9BuildState::Running) && L.X < A9Base::Buildings()[i].DoorM * 100.0 + 8.0 && L.Size2D() < A9Base::Buildings()[i].RadiusM * 100.0) { return -1; }   // içeride ya da kilitte
		const bool bWaits = X.Fault || Is(X, EA9BuildState::Connected) || (Is(X, EA9BuildState::Fitted) && bReel) || (Is(X, EA9BuildState::Shell) && A9Base::CanUnpack(Rec(), i).IsEmpty());
		const double D = FVector::Dist2D(L, Service(i));
		if (bWaits && D < Near) { Near = D; Best = i; }
	}
	return Best;
}

bool AA9BaseSite::IsAway() const { return (Drone.IsValid() && Drone->IsOpen()) || (MarsShip.IsValid() && MarsShip->IsOpen()); }

FString AA9BaseSite::Prompt(const FVector& P) const
{
	if (IsAway()) { return FString(); }
	if (HasInput()) { return FString(); }
	const FA9BaseRecord& B = Rec();
	if (Lounge && PlanFor < 0) { if (const FString T = Lounge->Prompt(P); !T.IsEmpty()) { return T; } }
	if (Ops && PlanFor < 0) { if (const FString T = Ops->Prompt(P); !T.IsEmpty()) { return T; } }
	if (Geo && PlanFor < 0) { if (const FString T = Geo->Prompt(P); !T.IsEmpty()) { return T; } }
	if (PlanFor < 0) { if (const FString T = LabPrompt(P); !T.IsEmpty()) { return T; } }
	if (PlanFor < 0 && AtGarment(P)) { return TEXT("E: Straighten the pinched cooling tube"); }
	if (PlanFor < 0 && AtLocker(P)) { return LockerPrompt(); }
	if (PlanFor < 0 && AtBooks(P)) { return TEXT("E: Choose a book"); }
	if (PlanFor < 0 && AtGym(P)) { return TEXT("E: Exercise room"); }
	if (PlanFor < 0 && AtWorks(P)) { return TEXT("E: Workshop, water and garden"); }
	if (PlanFor < 0 && AtDark(P)) { return TEXT("E: Drive to the dark crater   SHADOWLINE-14"); }
	if (PlanFor < 0 && AtCave(P)) { return TEXT("E: Go down the rope into the cave"); }
	if (PlanFor < 0 && AtLab(P)) { return FString::Printf(TEXT("E: Hand over the cores   %d"), A9Geo::Carried(B)); }
	if (PlanFor == A9Base::N) { return PlanWhy.IsEmpty() ? FString(TEXT("SAFE TO LAND   E: Set the cargo landing place")) : FString::Printf(TEXT("NOT SAFE   %s"), *PlanWhy); }
	if (PlanFor >= 0) { return PlanWhy.IsEmpty() ? FString::Printf(TEXT("E: Mark out %s here"), A9Base::Buildings()[PlanFor].Code) : PlanWhy; }
	for (const FA9Crate& C : B.Crates)
	{
		if ((C.State == static_cast<uint8>(EA9CrateState::Delivered) || C.State == static_cast<uint8>(EA9CrateState::OnGround)) && FVector::Dist2D(P, C.At) < 300.0) { return FString::Printf(TEXT("E: Check in   %s, %.0f kg"), A9Base::Items()[C.Item].Name, A9Base::Items()[C.Item].Kg); }
	}
	const int32 Job = ServiceJob(P);
	for (int32 n = Job >= 0 ? -1 : 0; n < A9Base::N; ++n)
	{
		const int32 i = n < 0 ? Job : n;
		const FA9BaseBuilding& X = B.Buildings[i];
		if (!AtLeast(X, EA9BuildState::Shell)) { continue; }
		const FA9BuildingSpec& S = A9Base::Buildings()[i];
		const FVector L = Local(i, P);
		if (n >= 0 && S.bPressurised && Is(X, EA9BuildState::Running))
		{
			const double D = S.DoorM * 100.0;
			const bool bTunnel = L.X > D - LockLen && L.X < D + 8.0 && FMath::Abs(L.Y) < 110.0;
			if (bTunnel) { return FMath::IsNearlyEqual(Lock[i], WantOut[i] ? 0.f : 1.f, 0.01f) || OutOpen[i] > 0.f || InOpen[i] > 0.f ? (Lock[i] < 0.5f ? TEXT("E: Close the hatch and let the air in") : TEXT("E: Close the hatch and let the air out")) : FString::Printf(TEXT("AIRLOCK %.0f KPA"), Lock[i] * X.PressureKpa); }
			if (L.X < D - LockLen && L.X > D - LockLen - 230.0 && FMath::Abs(L.Y) < 160.0) { return InOpen[i] > 0.5f ? FString() : FString(TEXT("E: Open the inner hatch")); }
			if (L.X > D && L.X < D + 330.0 && FMath::Abs(L.Y) < 230.0 && !X.Fault) { return OutOpen[i] > 0.5f ? FString() : (Lock[i] > 0.f && WantOut[i] ? FString::Printf(TEXT("AIRLOCK %.0f KPA"), Lock[i] * X.PressureKpa) : FString(TEXT("E: Open the outer hatch"))); }
		}
		if (FVector::Dist2D(L, Service(i)) > 230.0) { continue; }
		if (TestJob == i) { return FString::Printf(TEXT("TEST RUNNING %.0f%%"), TestT / TestSeconds * 100.f); }
		if (X.Fault) { return FString::Printf(TEXT("E: Repair   %s"), A9Base::FaultText(X.Fault)); }
		if (Is(X, EA9BuildState::Running) && (A9Base::WearOf(B, i) >= 0.4f || (((Heard >> i) & 1) && A9Base::WearOf(B, i) >= A9Ear::EarlyWear))) { return FString::Printf(TEXT("E: Service   %s worn %.0f%%"), A9Base::PartName(i), A9Base::WearOf(B, i) * 100.f); }
		if (Is(X, EA9BuildState::Shell)) { const FString W = A9Base::CanUnpack(B, i); return W.IsEmpty() ? FString(TEXT("E: Bring the equipment in")) : W; }
		if (Is(X, EA9BuildState::Fitted)) { return bReel ? TEXT("E: Connect the cable") : TEXT("Bring a cable from POWER-03"); }
		if (Is(X, EA9BuildState::Connected)) { return S.bPressurised ? TEXT("E: Pressure test") : TEXT("E: System test"); }
		if (i == static_cast<int32>(EA9Building::Power) && Is(X, EA9BuildState::Running) && !bReel) { for (const FA9BaseBuilding& O : B.Buildings) { if (Is(O, EA9BuildState::Fitted)) { return TEXT("E: Take a cable reel"); } } }
	}
	return FString();
}

bool AA9BaseSite::Use(const FVector& P)
{
	FA9BaseRecord& B = Rec();
	if (Lounge && PlanFor < 0 && Lounge->Use(P)) { return true; }
	if (Ops && PlanFor < 0 && Ops->Use(P)) { return true; }
	if (Geo && PlanFor < 0 && Geo->Use(P)) { Sound(TEXT("SW_EX_Bip"), 0.35f); return true; }
	if (PlanFor < 0 && LabUse(P)) { return true; }
	if (PlanFor < 0 && AtGarment(P)) { UseGarment(); return true; }
	if (PlanFor < 0 && AtLocker(P)) { UseLocker(); return true; }
	if (PlanFor < 0 && AtBooks(P)) { OpenPanel(EPanel::Books); Sound(TEXT("SW_EX_Bip"), 0.3f); return true; }
	if (PlanFor < 0 && AtGym(P)) { Gym = AA9GymRoom::Open(GetWorld(), false); return true; }
	if (PlanFor < 0 && AtWorks(P)) { Works = AA9WorksRoom::Open(GetWorld()); return true; }
	if (PlanFor < 0 && AtDark(P)) { DarkRun = AA9ShadowRun::Open(GetWorld()); return DarkRun.IsValid(); }
	if (PlanFor < 0 && AtCave(P)) { Cave = AA9Cave::Open(GetWorld()); return Cave.IsValid(); }
	if (PlanFor < 0 && AtLab(P))
	{
		const int32 Cores = A9Geo::HandOver(B);
		Sound(TEXT("SW_EX_Ornek"), 0.6f);
		Tell(FString::Printf(TEXT("%d cores in the laboratory. Choose a test at the base board, page Geology"), Cores), 8.f);
		Save(true);
		return true;
	}
	if (PlanFor >= 0)
	{
		if (!PlanWhy.IsEmpty()) { Tell(PlanWhy, 3.f); return true; }
		if (PlanFor == A9Base::N)
		{
			B.bDrop = true;
			B.Drop = FVector(PlanAt.X, PlanAt.Y, GroundZ(PlanAt));
			Tell(TEXT("Cargo landing place set"), 5.f);
			Sound(TEXT("SW_EX_Ornek"), 0.6f);
			PlanFor = -1;
			Save(true);
			return true;
		}
		A9Base::Stake(B, PlanFor, PlanAt, PlanYaw);
		BuildVisual(PlanFor);
		Tell(FString::Printf(TEXT("%s marked out. The printer needs %.0f tonnes of soil"), A9Base::Buildings()[PlanFor].Code, A9Base::ShellTonnes(PlanFor)), 6.f);
		Sound(TEXT("SW_EX_Ornek"), 0.6f);
		Say(TEXT("MB_Staked"));
		PlanFor = -1;
		Save(true);
		return true;
	}
	for (FA9Crate& C : B.Crates)
	{
		if ((C.State != static_cast<uint8>(EA9CrateState::Delivered) && C.State != static_cast<uint8>(EA9CrateState::OnGround)) || FVector::Dist2D(P, C.At) >= 300.0) { continue; }
		const FA9ItemSpec& S = A9Base::Items()[C.Item];
		const FVector At = C.At;
		const int32 Id = C.Id, Item = C.Item;
		if (!A9Base::Register(B, Id)) { return true; }
		Sound(TEXT("SW_EX_Bip"), 0.5f);
		Tell(S.For >= 0 ? FString::Printf(TEXT("%s checked in. It belongs to %s"), S.Name, A9Base::Buildings()[S.For].Code) : FString::Printf(TEXT("%s checked in"), S.Name), 5.f);
		if (S.For < 0) { if (UStaticMeshComponent* M = CrateMesh.FindRef(Id)) { M->SetVisibility(false); M->SetCollisionEnabled(ECollisionEnabled::NoCollision); } }
		if (Item == 0) { BuildBots(At); Sound(TEXT("SW_EX_Kenetlenme"), 0.6f); Say(TEXT("MB_Robots")); }
		Save(true);
		return true;
	}
	const int32 Job = ServiceJob(P);
	for (int32 n = Job >= 0 ? -1 : 0; n < A9Base::N; ++n)
	{
		const int32 i = n < 0 ? Job : n;
		FA9BaseBuilding& X = B.Buildings[i];
		if (!AtLeast(X, EA9BuildState::Shell)) { continue; }
		const FA9BuildingSpec& S = A9Base::Buildings()[i];
		const FVector L = Local(i, P);
		if (n >= 0 && S.bPressurised && Is(X, EA9BuildState::Running))
		{
			const double D = S.DoorM * 100.0;
			if (L.X > D - LockLen && L.X < D + 8.0 && FMath::Abs(L.Y) < 110.0) { const bool bToAir = Lock[i] < 0.5f; WantIn[i] = bToAir; WantOut[i] = !bToAir; return true; }
			if (L.X <= D - LockLen && L.X > D - LockLen - 230.0 && FMath::Abs(L.Y) < 160.0) { WantIn[i] = true; WantOut[i] = false; return true; }
			if (L.X > D && L.X < D + 330.0 && FMath::Abs(L.Y) < 230.0 && !X.Fault) { WantOut[i] = true; WantIn[i] = false; return true; }
		}
		if (FVector::Dist2D(L, Service(i)) > 230.0 || TestJob == i) { continue; }
		if (X.Fault == static_cast<uint8>(EA9Fault::Wear) && !CVarBasePilot.GetValueOnGameThread() && BeginMend(i)) { return true; }
		if (X.Fault) { FString Why; if (A9Base::Repair(B, i, Why)) { Sound(TEXT("SW_EX_Kayit"), 0.4f); } Tell(Why, 5.f); Save(true); return true; }
		if (Is(X, EA9BuildState::Running) && (A9Base::WearOf(B, i) >= 0.4f || (((Heard >> i) & 1) && A9Base::WearOf(B, i) >= A9Ear::EarlyWear))) { FString Why; if (A9Base::Service(B, i, Why)) { Sound(TEXT("SW_EX_Kayit"), 0.4f); } Tell(Why, 5.f); Save(true); return true; }
		if (Is(X, EA9BuildState::Shell))
		{
			if (!A9Base::Unpack(B, i)) { Tell(A9Base::CanUnpack(B, i), 4.f); return true; }
			for (const FA9Crate& C : B.Crates) { if (C.State == static_cast<uint8>(EA9CrateState::Used)) { if (UStaticMeshComponent* M = CrateMesh.FindRef(C.Id)) { M->SetVisibility(false); M->SetCollisionEnabled(ECollisionEnabled::NoCollision); } } }
			BuildVisual(i);
			Sound(TEXT("SW_EX_Kenetlenme"), 0.5f);
			Tell(TEXT("The equipment unfolds inside the shell. Six hours"), 5.f);
			Save(true);
			return true;
		}
		if (Is(X, EA9BuildState::Fitted))
		{
			if (!bReel) { Tell(TEXT("Take a cable reel at POWER-03 first"), 4.f); return true; }
			bReel = false;
			X.bCabled = true;
			X.State = static_cast<uint8>(EA9BuildState::Connected);
			DrawCable(i);
			Sound(TEXT("SW_EX_Kenetlenme"), 0.4f);
			Tell(FString::Printf(TEXT("%s has power and data. Test it now"), S.Code), 5.f);
			Save(true);
			return true;
		}
		if (Is(X, EA9BuildState::Connected))
		{
			if (S.bPressurised && B.Oxygen < 18.f) { Tell(TEXT("Filling the room needs 18 kg of oxygen. Order more"), 5.f); return true; }
			TestJob = i;
			TestT = 0.f;
			Sound(TEXT("SW_EX_Bip"), 0.5f);
			return true;
		}
		if (i == static_cast<int32>(EA9Building::Power) && Is(X, EA9BuildState::Running)) { for (const FA9BaseBuilding& O : B.Buildings) { if (Is(O, EA9BuildState::Fitted)) { bReel = true; Tell(TEXT("Cable reel in hand. Walk to the building without power"), 5.f); Sound(TEXT("SW_EX_Ornek"), 0.5f); return true; } } }
	}
	return false;
}

FString AA9BaseSite::GoalText(FVector& Where, bool& bHere) const
{
	const FA9BaseRecord& B = Rec();
	bHere = false;
	Where = Centre;
	if (PlanFor >= 0) { if (bHint) { Where = HintAt + FRotator(0, HintYaw, 0).Vector() * (PlanRadius(PlanFor) + 350.0); return TEXT("Suggested place. You may choose another"); } bHere = true; return TEXT("Find a flat place"); }
	const FVector P = Who.IsValid() ? Who->GetActorLocation() : Centre;
	if (FString GeoText; Geo && Geo->Goal(GeoText, Where)) { return GeoText; }
	double Best = 1.0e12;
	for (const FA9Crate& C : B.Crates) { if (C.State == static_cast<uint8>(EA9CrateState::Delivered) || C.State == static_cast<uint8>(EA9CrateState::OnGround)) { const double D = FVector::Dist2D(P, C.At); if (D < Best) { Best = D; Where = C.At; } } }
	if (Best < 1.0e11) { return A9Base::NextStep(B); }
	const bool bPower = A9Base::Running(B, EA9Building::Power);
	for (int32 i = 0; i < A9Base::N; ++i)
	{
		const FA9BaseBuilding& X = B.Buildings[i];
		if (X.Fault || Is(X, EA9BuildState::Connected) || (Is(X, EA9BuildState::Shell) && A9Base::CanUnpack(B, i).IsEmpty())) { Where = Place(i).TransformPosition(Service(i)); return A9Base::NextStep(B); }
		if (Is(X, EA9BuildState::Fitted) && bPower) { Where = bReel ? Place(i).TransformPosition(Service(i)) : Place(static_cast<int32>(EA9Building::Power)).TransformPosition(Service(static_cast<int32>(EA9Building::Power))); return bReel ? FString::Printf(TEXT("Connect the cable at %s"), A9Base::Buildings()[i].Code) : FString(TEXT("Take a cable reel at POWER-03")); }
	}
	if (A9Geo::Carried(B) > 0 && A9Base::Running(B, EA9Building::Science)) { const int32 Lab = static_cast<int32>(EA9Building::Science); Where = Place(Lab).TransformPosition(Service(Lab)); return TEXT("Take the cores to SCI-02"); }
	bHere = true;
	return A9Base::NextStep(B) + TEXT("      B: Base board");
}

void AA9BaseSite::SetResting(bool bOn)
{
	if (bOn == bResting || (bOn && (bShip && !bShipDown))) { return; }
	// Uyku ileri sarma tuşu değildir: yalnız yorgunken, bir seferde bir gece. Bekleyen iş, uçulan görevlerle ilerler (A9Base::Away).
	const bool bFreeRest = A9Save::IsTest() || CVarBasePilot.GetValueOnGameThread() != 0;
	if (bOn && !bFreeRest && Rec().Awake < TiredHours)
	{
		OpenPanel(EPanel::Closed);
		A9Semiotic::Play(this, EA9Tone::Refused);
		Tell(TEXT("You are not tired yet. Work, drive or fly a mission: the base goes on building"), 7.f);
		return;
	}
	bResting = bOn;
	SleepLeft = bFreeRest ? 1.0e9f : FMath::Clamp(static_cast<float>(A9LunarMemory::Get().Health.SleepHours), 5.f, 10.f);
	RestAngle = 0.f;
	if (bOn) { OpenPanel(EPanel::Closed); PlanFor = -1; }
	else { ShowView(false, FVector::ZeroVector, FVector::ZeroVector); Save(true); }
}

void AA9BaseSite::ShowView(bool bOn, const FVector& E, const FVector& At, float Fov)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	if (!bOn)
	{
		if (Eye && PC->GetViewTarget() == Eye.Get()) { PC->SetViewTargetWithBlend(Who.IsValid() ? Who.Get() : ViewBefore.Get(), 0.f); if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); } }
		return;
	}
	if (!Eye)
	{
		Eye = GetWorld()->SpawnActor<ACameraActor>();
		if (!Eye) { return; }
		Eye->GetCameraComponent()->bConstrainAspectRatio = false;
		if (Who.IsValid()) { if (const UCameraComponent* C = Who->FindComponentByClass<UCameraComponent>()) { Eye->GetCameraComponent()->PostProcessSettings = C->PostProcessSettings; } }
	}
	FVector Q = E;
	Q.Z = FMath::Max(Q.Z, GroundZ(E) + 60.0);
	Eye->SetActorLocationAndRotation(Q, (At - Q).Rotation());
	Eye->GetCameraComponent()->SetFieldOfView(Fov);
	if (PC->GetViewTarget() != Eye.Get()) { ViewBefore = PC->GetViewTarget(); PC->SetViewTargetWithBlend(Eye, 0.f); if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); } }
}

bool AA9BaseSite::AtLab(const FVector& P) const
{
	const int32 Lab = static_cast<int32>(EA9Building::Science);
	return A9Geo::Carried(Rec()) > 0 && A9Base::Running(Rec(), EA9Building::Science) && !Rec().Buildings[Lab].Fault && FVector::Dist2D(Local(Lab, P), Service(Lab)) < 230.0;
}

void AA9BaseSite::GeoTest(const TArray<FString>& Args)
{
	FA9BaseRecord& B = Rec();
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	const int32 n = Args.Num() > 1 ? FCString::Atoi(*Args[1]) - 1 : -1;
	if (A == TEXT("tara")) { A9Geo::StartSurvey(B); TArray<FString> E; A9Geo::Tick(B, A9Geo::SurveyHours, true, E); }
	else if (A == TEXT("hedef")) { B.Industry.Track = n; }
	else if (A == TEXT("bitir")) { for (FA9GeoSite& S : B.Industry.Sites) { S.Steps = 127; } B.Industry.Missions = 15; }
	else if (A == TEXT("bak") && Who.IsValid())      // 1 yol, 2 depo külçeleri: ürünlerin resmi
	{
		const int32 K = static_cast<int32>(n == 1 ? EA9Building::Storage : EA9Building::Habitat);
		const double R = A9Base::Buildings()[K].RadiusM * 100.0;
		FVector N, At = Place(K).TransformPosition(n == 1 ? FVector(R + 330.0, 150.0, 0) : FVector(A9Base::Buildings()[K].DoorM * 100.0 + 1500.0, 160.0, 0)), Look = Place(K).TransformPosition(n == 1 ? FVector(R + 90.0, 0, 0) : FVector(0, 0, 0));
		Ground(At, At, N);
		Who->TeleportTo(At + FVector(0, 0, 110), (Look - At).GetSafeNormal2D().Rotation(), false, true);
		Who->FaceYaw((Look - At).Rotation().Yaw);
	}
	else if (Who.IsValid() && (A == TEXT("git") || A == TEXT("lab") || A == TEXT("spor")))
	{
		FVector At = Centre, Look = Centre, N;
		if (A == TEXT("lab")) { const int32 Lab = static_cast<int32>(EA9Building::Science); At = Place(Lab).TransformPosition(Service(Lab)); Look = B.Buildings[Lab].At; }
		else if (A == TEXT("spor"))
		{
			constexpr int32 Hab = static_cast<int32>(EA9Building::Habitat);
			const FVector In = Place(Hab).TransformPosition(FVector(-300, 0, FloorZ)), End = Place(Hab).TransformPosition(FVector(-460, 0, FloorZ));
			Who->TeleportTo(In + FVector(0, 0, 110), (End - In).GetSafeNormal2D().Rotation(), false, true);
			Who->FaceYaw((End - In).Rotation().Yaw);
			return;
		}
		else if (B.Industry.Sites.IsValidIndex(n)) { Look = B.Industry.Sites[n].At; At = Look + (Lander - Look).GetSafeNormal2D() * 330.0; }
		Ground(At, At, N);
		Who->TeleportTo(At + FVector(0, 0, 110), (Look - At).GetSafeNormal2D().Rotation(), false, true);
		Who->FaceYaw((Look - At).Rotation().Yaw);
	}
	const FA9WorksRecord& W = B.Industry.Works;
	UE_LOG(LogA9BaseSite, Display, TEXT("[A9] TESIS yer %d süreç %d | toprak %.0f oksijen %.1f demir %.1f alaşım %.1f nikel %.1f taş %d | kWh %.0f aşınma %.3f parça %d panel %d görev %d | LOX %.0f"), W.Dig, W.Process, W.FeedKg, W.OxygenKg, W.Iron, W.Alloy, W.Nickel, W.Slabs, W.Kwh, W.Wear, W.Cast, W.Frames, W.Missions, B.LoxKg);
	UE_LOG(LogA9BaseSite, Display, TEXT("[A9] JEOLOJI %s"), Geo ? *Geo->Debug() : TEXT("saha yok"));
}

void AA9BaseSite::DebugCamera(int32 I)
{
	ViewHold = I == -1 ? 0.f : 7.f;
	if (I == -1) { ShowView(false, FVector::ZeroVector, FVector::ZeroVector); return; }
	if (I >= 200 && I < 204)   // ay arabası, dört yandan (sahnede yoksa yalnız bu sınama bakışı için iner)
	{
		if (!TActorIterator<AA9LunarRover>(GetWorld()))
		{
			FVector G, GN;
			const UA9LivingMoonSubsystem* M = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
			AA9LunarRover* R = M && M->GroundAt(Centre + FRotator(0.0, 300.0, 0.0).Vector() * 9500.0, G, GN) ? GetWorld()->SpawnActor<AA9LunarRover>() : nullptr;
			if (R) { R->Place(G, 30.0, false); }
		}
		for (TActorIterator<AA9LunarRover> It(GetWorld()); It; ++It)
		{
			const FTransform T = It->GetActorTransform();
			const FVector From[4] = { FVector(330, -330, 190), FVector(-340, 260, 170), FVector(60, -300, 90), FVector(-120, 30, 175) };
			ShowView(true, T.TransformPosition(From[I - 200]), T.TransformPosition(I == 203 ? FVector(60, 0, 105) : FVector(0, 0, 80)), I == 203 ? 70.f : 48.f);
			return;
		}
	}
	if (I == 205 && Shelter)
	{
		const FTransform T = Shelter->GetComponentTransform();
		ShowView(true, T.TransformPosition(FVector(-1250.0, -620.0, 230.0)), T.TransformPosition(FVector(-60.0, 0.0, 150.0)), 52.f);
		return;
	}
	if (I >= 110 && I < 120)   // içeriden kapıya bakış
	{
		const FTransform T = Place(I - 110);
		const double D = A9Base::Buildings()[I - 110].DoorM * 100.0 - LockLen;
		ShowView(true, T.TransformPosition(FVector(D - 330.0, -40.0, FloorZ + 165.0)), T.TransformPosition(FVector(D - 60.0, 90.0, FloorZ + 170.0)), 84.f);
		return;
	}
	if (I >= 400)      // eski cihazlar
	{
		if (UA9LivingMoonSubsystem* L = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>(); L && L->FindPlaces().IsValidIndex(I - 400))
		{
			const FVector At = L->FindPlaces()[I - 400];
			ShowView(true, At + FVector(430.0, -420.0, 210.0), At + FVector(0.0, 0.0, 70.0), 52.f);
		}
		return;
	}
	if (I == 322 || I == 323)      // giysi dolabı, kapı yanındaki acil durum kartları
	{
		const FTransform T = Place(static_cast<int32>(EA9Building::Habitat));
		ShowView(true, T.TransformPosition(I == 322 ? FVector(150.0, -40.0, 175.0) : FVector(285.0, -70.0, 160.0)), T.TransformPosition(I == 322 ? FVector(340.0, -276.0, 135.0) : FVector(414.0, -170.0, 146.0)), I == 322 ? 62.f : 55.f);
		return;
	}
	if (I == 320 || I == 321)      // yaşam modülünün monitörleri: pano tarafı, kapı kamerası
	{
		const FTransform T = Place(static_cast<int32>(EA9Building::Habitat));
		ShowView(true, T.TransformPosition(I == 320 ? FVector(120.0, 60.0, 190.0) : FVector(60.0, -170.0, 185.0)), T.TransformPosition(I == 320 ? FVector(330.0, 190.0, 172.0) : FVector(44.0, -388.0, 148.0)), I == 320 ? 78.f : 52.f);
		return;
	}
	if (I >= 300 && I < 300 + A9Base::N && Posts.IsValidIndex(I - 300) && Posts[I - 300].Box)   // arıza direği
	{
		const FTransform T = Posts[I - 300].Base;
		ShowView(true, T.TransformPosition(FVector(-150.0, 26.0, 150.0)), T.TransformPosition(FVector(0.0, 0.0, 118.0)), 60.f);
		return;
	}
	if (I >= 210 && I < 213 && Crew[I - 210].Man)
	{
		const FTransform T = Crew[I - 210].Man->GetActorTransform();
		ShowView(true, T.TransformPosition(FVector(210, 90, 130)), T.TransformPosition(FVector(0, 0, 95)), 50.f);
		return;
	}
	if (I >= 100 && I < 200)   // iç mekân
	{
		const FTransform T = Place(I - 100);
		const double D = A9Base::Buildings()[I - 100].DoorM * 100.0 - LockLen;
		ShowView(true, T.TransformPosition(FVector(D - 60.0, 40.0, FloorZ + 165.0)), T.TransformPosition(FVector(-300.0, 0.0, FloorZ + 105.0)), 82.f);
	}
	else if (I >= 0 && I < A9Base::N) { const FTransform T = Place(I); const double R = A9Base::Buildings()[I].RadiusM * 100.0; ShowView(true, T.TransformPosition(FVector(R * 1.9 + 300.0, -R * 1.1, 330.0)), T.TransformPosition(FVector(0, 0, 190.0)), 55.f); }
	else { ShowView(true, Centre + FRotator(0, I * 35.0, 0).Vector() * 7200.0 + FVector(0, 0, 2300), Centre, 52.f); }
}

// ---------------------------------------------------------------------------

void AA9BaseSite::TickSun(float Dt)
{
	if (!bSunFound)
	{
		bSunFound = true;
		for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
		{
			UDirectionalLightComponent* L = Cast<UDirectionalLightComponent>(It->GetLightComponent());
			if (L && L->IsVisible() && L->Intensity > SunPower0) { SunLight = L; SunPower0 = L->Intensity; }
		}
		for (TObjectIterator<USkyLightComponent> It; It; ++It) { if (It->GetWorld() == GetWorld() && It->IsVisible() && It->Intensity > SkyPower0) { SkyFill = *It; SkyPower0 = It->Intensity; } }
		if (SunLight) { SunRot0 = SunLight->GetComponentRotation(); SunColor0 = SunLight->GetLightColor(); SunLight->SetMobility(EComponentMobility::Movable); }
		if (SkyFill) { SkyFill->SetMobility(EComponentMobility::Movable); }
		UE_LOG(LogA9BaseSite, Display, TEXT("[A9] Üs ışığı: güneş %.0f lüks, yön %s, gök %.2f"), SunPower0, *SunRot0.ToCompactString(), SkyPower0);
	}
	if (!SunLight) { return; }
	// Yükseklik gerçektir; ufuktaki yön sahnenin kurulduğu yöndür (diziler ve pişmiş gölgeler ona göre durur). Öğlen de sahnenin yüksekliğini aşmaz.
	const double Up = A9Time::Moon(A9Ops::Today(Rec()), A9Calendar::BaseLon, A9Calendar::BaseLat).SunUp;
	const float Day = static_cast<float>(FMath::SmoothStep(-0.27, 0.9, Up));
	GA9SunNow = Day;
	if (Day > 0.f)
	{
		SunLight->SetWorldRotation(FRotator(-FMath::Min(FMath::Max(Up, 0.12), -SunRot0.Pitch), SunRot0.Yaw, 0.0));
		SunLight->SetIntensity(SunPower0 * Day);
		SunLight->SetLightColor(SunColor0);
	}
	else
	{
		const UA9LivingMoonSubsystem* M = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
		const FVector Earth = M ? M->EarthDirection() : FVector(0.6, 0.0, 0.8);
		// Sahnedeki Dünya kadraj için ufka yakın durur; ışığı üssün gerçek yerindeki yükseklikten gelir (26 K, 4 D: yaklaşık 64 derece).
		const double High = FMath::RadiansToDegrees(FMath::Asin(FMath::Cos(FMath::DegreesToRadians(A9Calendar::BaseLat)) * FMath::Cos(FMath::DegreesToRadians(A9Calendar::BaseLon))));
		SunLight->SetWorldRotation(FRotator(-High, (-Earth).Rotation().Yaw, 0.0));
		SunLight->SetIntensity(SunPower0 * CVarEarthshine.GetValueOnGameThread() * static_cast<float>(FMath::SmoothStep(0.0, 1.5, -0.27 - Up)));
		SunLight->SetLightColor(FLinearColor(0.66f, 0.80f, 1.f));
	}
	if (SkyFill) { SkyFill->SetIntensity(SkyPower0 * FMath::Lerp(0.03f, 1.f, Day)); }
}

void AA9BaseSite::TickHealth(float Hours)
{
	FA9BaseRecord& B = Rec();
	FA9HealthRecord& H = A9LunarMemory::Get().Health;
	A9Health::Init(H);
	const float Ex = H.ExerciseHalfHours * 0.5f, Sleep = H.SleepHours;
	const int32 Day = FMath::FloorToInt32(A9Ops::Today(B));
	if (H.DoneDay != Day) { H.DoneDay = Day; H.DoneToday = 0.f; }
	const bool bHome = A9Base::Running(B, EA9Building::Habitat);
	const bool bInside = bHome && (bResting || (Who.IsValid() && IsBreathable(Who->GetActorLocation())));
	const EA9Place Mine = bInside ? EA9Place::MoonBase : (bResting ? EA9Place::MoonLander : EA9Place::MoonOutside);
	A9Health::Live(H.Crew[0], Mine, Hours, FMath::Max(Ex, H.DoneToday), Sleep);
	for (int32 i = 0; i < 3; ++i) { if (CrewBelongs(i)) { A9Health::Live(H.Crew[i + 1], EA9Place::MoonBase, Hours, Ex, Sleep); } }

	// Güneş fırtınası. Küçükleri yalnız dozimetrede görünür; giyside 20 mGy-Eq'i aşacak olan haber verilir.
	const double Now = A9Ops::Today(B);
	const A9Health::FStorm S = A9Health::StormAt(Now);
	const float T = static_cast<float>((Now - S.Start) * 24.0);
	if (S.Id < 0 || T < 0.f) { return; }
	if (H.StormId != S.Id) { H.StormId = S.Id; H.StormTold = 0; for (FA9Body& X : H.Crew) { X.LastStormMGyEq = 0.f; } }
	const float From = FMath::Max(0.f, T - Hours);
	A9Health::Storm(H.Crew[0], S, From, T, A9Health::Place(Mine).Shield);
	for (int32 i = 0; i < 3; ++i) { if (CrewBelongs(i)) { A9Health::Storm(H.Crew[i + 1], S, From, T, A9Health::Place(EA9Place::MoonBase).Shield); } }
	const float Suit = A9Health::StormTotal(S, A9Health::Place(EA9Place::MoonOutside).Shield);
	if (Suit < 20.f) { return; }
	if (H.StormTold == 0)
	{
		H.StormTold = 1;
		if (bResting && !bInside) { SetResting(false); }
		Tell(bHome ? TEXT("SOLAR FLARE   Protons in half an hour. Go inside HAB-01 and stay there") : TEXT("SOLAR FLARE   Protons in half an hour. The lander walls are thin. Leave the surface if you can"), 14.f);
		Sound(TEXT("SW_EX_Bip"), 0.8f);
		B.Log.Add(FString::Printf(TEXT("DAY %d  %s"), 1 + FMath::FloorToInt32(B.Hours / 24.0), TEXT("Solar flare. The crew goes into the shelter")));
		Save(true);
		UE_LOG(LogA9BaseSite, Display, TEXT("[A9] FIRTINA %d: boy %.3f, giyside toplam %.0f mGy-Eq"), S.Id, S.Size, Suit);
	}
	else if (H.StormTold == 1 && T > 2.f && !bInside)
	{
		H.StormTold = 2;
		Tell(FString::Printf(TEXT("RADIATION STORM   Your badge: %.0f mGy-Eq so far. Shelter behind thick walls"), H.Crew[0].LastStormMGyEq), 10.f);
		Sound(TEXT("SW_EX_Bip"), 0.8f);
	}
	else if (H.StormTold < 3 && T > 30.f)
	{
		H.StormTold = 3;
		Tell(FString::Printf(TEXT("The storm is over. Your badge: %.0f mGy-Eq. In a suit outside: %.0f"), H.Crew[0].LastStormMGyEq, Suit), 12.f);
		Save(true);
		UE_LOG(LogA9BaseSite, Display, TEXT("[A9] FIRTINA bitti: oyuncu %.1f mGy-Eq"), H.Crew[0].LastStormMGyEq);
	}
}

void AA9BaseSite::HealthTest(const TArray<FString>& Args)
{
	FA9HealthRecord& H = A9LunarMemory::Get().Health;
	A9Health::Init(H);
	if (Args.Num() > 2 && Args[1] == TEXT("firtina")) { A9Health::ForceStorm(A9Ops::Today(Rec()) + 0.01, FCString::Atof(*Args[2])); }
	else if (Args.Num() > 2 && Args[1] == TEXT("gun")) { const float D = FCString::Atof(*Args[2]); for (FA9Body& X : H.Crew) { for (int32 h = 0; h < D * 24.f; h += 6) { A9Health::Live(X, EA9Place::MoonBase, 6.f, H.ExerciseHalfHours * 0.5f, H.SleepHours); } } }
	else if (Args.Num() > 1 && Args[1] == TEXT("sayfa")) { OpenPanel(EPanel::Health); }
	const FA9Body& X = H.Crew[0];
	UE_LOG(LogA9BaseSite, Display, TEXT("[A9] SAGLIK: %.1f gün, kemik %.2f kas %.2f kondisyon %.2f plazma %.2f uyku %.1f | %.2f mGy %.2f mSv | fırtına %.1f (son %.1f) mGy-Eq | egzersiz %.1f uyku %d"),
		X.SpaceDays, X.Bone, X.Muscle, X.Fitness, X.Plasma, X.SleepDebt, X.AbsorbedMGy, X.EquivalentMSv, X.StormMGyEq, X.LastStormMGyEq, H.ExerciseHalfHours * 0.5f, H.SleepHours);
}

void AA9BaseSite::RestoreSun()
{
	GA9SunNow = 1.f;
	if (IsValid(SunLight)) { SunLight->SetWorldRotation(SunRot0); SunLight->SetIntensity(SunPower0); SunLight->SetLightColor(SunColor0); }
	if (IsValid(SkyFill)) { SkyFill->SetIntensity(SkyPower0); }
}

void AA9BaseSite::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!Who.IsValid() || Shell.Num() == 0) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;
	NoticeLeft -= Dt;
	FA9BaseRecord& B = Rec();
	PanelInput(Dt);
	if (!bCaveSought && Clock > 2.f) { PlaceCave(); }
	TArray<FString> Events;
	const bool bDescending = bShip && !bShipDown;
	if (!bDescending) { A9Base::Tick(B, Dt * (bResting ? RestRate : NormalRate), Events); }
	if (bResting) { SleepLeft -= Dt * RestRate; B.Awake = 0.f; if (SleepLeft <= 0.f) { SetResting(false); Tell(TEXT("Good morning. A new day at the base"), 6.f); } }
	else if (!bDescending) { B.Awake += Dt * NormalRate; }
	TickSun(Dt);
	if (!bDescending) { TickHealth(Dt * (bResting ? RestRate : NormalRate)); }
	if (A9Horizon::Authorize(A9LunarMemory::Get())) { Tell(TEXT("OPERATION DARK HORIZON   AUTHORIZED"), 14.f); Sound(TEXT("SW_EX_Bip"), 0.7f); Save(true); UE_LOG(LogTemp, Display, TEXT("[A9] Dark Horizon yetkisi verildi")); }
	if (B.bLoungeHere && !Lounge) { Lounge = GetWorld()->SpawnActor<AA9Lounge>(); if (Lounge) { Lounge->Begin(this); } }
	if (!Ops && Clock > 0.5f) { Ops = GetWorld()->SpawnActor<AA9OpsRoom>(); if (Ops) { Ops->Begin(this); } }
	if (!Geo && Clock > 0.7f) { Geo = GetWorld()->SpawnActor<AA9GeoField>(); if (Geo) { Geo->Begin(this); } }
	if (Geo) { if (const FString T = Geo->Work(Dt, Who->GetActorLocation()); !T.IsEmpty()) { Tell(T, 7.f); Sound(TEXT("SW_EX_Kayit"), 0.4f); Save(true); } }
	if (Lounge) { Lounge->Work(Dt * (bResting ? RestRate : NormalRate)); }
	for (const FString& E : Events)
	{
		Tell(E, 7.f);
		Card(E);
		if (E.Contains(TEXT("layers printed"))) { Say(TEXT("MB_Shell")); }
		if (E.Contains(TEXT("leaking"))) { Say(TEXT("MB_Leak")); }
	}
	if (B.Flight.State == static_cast<uint8>(EA9CargoState::Descent) && !bDescending) { SetResting(false); BeginDescent(); }
	else if (Events.Num() && bResting && !CVarBasePilot.GetValueOnGameThread() && !Events[0].Contains(TEXT("way to the Moon")) && !Events[0].Contains(TEXT("lunar orbit")) && !Events[0].Contains(TEXT("lift off"))) { SetResting(false); }
	TickAuto(Dt);
	TickDescent(Dt);
	Dust(Dt);
	TickPrinter(Dt);
	TickDigger(Dt);
	if (!bDescending) { TickCarrier(Dt); }
	TickLocks(Dt);
	TickFaults(Dt);
	TickEar(Dt);
	TickMend(Dt);
	TickGauges(Dt);
	TickWorkLamps(Dt);
	TickShelter(Dt);
	TickScreens(Dt);
	TickLab(Dt);
	TickBooks();
	TickLocker(Dt);
	TickHome(Dt);
	TickCrew(Dt);
	if (TestJob >= 0)
	{
		TestT += Dt;
		if (A9Base::Buildings()[TestJob].bPressurised) { B.Buildings[TestJob].PressureKpa = A9Base::WorkKpa * FMath::Clamp(TestT / TestSeconds, 0.f, 1.f); }
		if (TestT >= TestSeconds)
		{
			const int32 i = TestJob, Was = A9Base::Phase(B);
			TestJob = -1;
			if (A9Base::Commission(B, i))
			{
				Lock[i] = 1.f;
				Tell(FString::Printf(TEXT("%s works. %s"), A9Base::Buildings()[i].Code, A9Base::Buildings()[i].Purpose), 8.f);
				Say(A9Base::Phase(B) > Was ? (Was == 1 ? TEXT("MB_Phase1") : (Was == 2 ? TEXT("MB_Phase2") : TEXT("MB_Phase3"))) : TEXT("MB_Works"));
				Sound(TEXT("SW_EX_Kayit"), 0.5f);
			}
			Save(true);
		}
	}
	for (int32 i = 0; i < A9Base::N; ++i) { if (B.Buildings[i].State) { if (!Shell[i] || (!Fit[i] && AtLeast(B.Buildings[i], EA9BuildState::Unpacking))) { BuildVisual(i); } RefreshVisual(i, Dt); } }
	if (PlanFor >= 0)
	{
		const FVector P = Who->GetActorLocation(), F = FRotator(0, Who->LookYawDeg(), 0).Vector();
		PlanYaw = Who->LookYawDeg() + 180.f;
		PlanWhy = CheckPlan(PlanFor, P + F * (PlanRadius(PlanFor) + 350.0), PlanYaw, PlanAt);
	}
	DrawPlan();
	if (bResting)
	{
		RestAngle += Dt * 5.f;
		const int32 Job = A9Base::PrintJob(B);
		const FVector At = Job >= 0 ? B.Buildings[Job].At : Centre;
		const double R = Job >= 0 ? A9Base::Buildings()[Job].RadiusM * 100.0 : 2200.0;
		ShowView(true, At + FRotator(0, B.LanderYaw + 150.0 + RestAngle, 0).Vector() * (R * 1.7 + 900.0) + FVector(0, 0, R * 0.55 + 260.0), At + FVector(0, 0, 120.0), 58.f);
	}
	else if (ViewHold > 0.f) { ViewHold -= Dt; if (ViewHold <= 0.f) { ShowView(false, FVector::ZeroVector, FVector::ZeroVector); } }
	SaveIn -= Dt;
	if (SaveIn <= 0.f) { Save(true); }
	if (Board)
	{
		Board->Strip.Reset();
		if (bResting)
		{
			Board->Strip.Add(FString::Printf(TEXT("DAY %d   %02d:00      TIME X7200"), 1 + FMath::FloorToInt32(B.Hours / 24.f), FMath::FloorToInt32(FMath::Fmod(B.Hours, 24.0))));
			const int32 Job = A9Base::PrintJob(B);
			Board->Strip.Add(Job >= 0 ? FString::Printf(TEXT("%s   LAYER %d OF %d"), A9Base::Buildings()[Job].Code, FMath::Min(A9Base::ShellLayers(Job), 1 + FMath::FloorToInt(B.Buildings[Job].Printed * A9Base::ShellLayers(Job))), A9Base::ShellLayers(Job)) : FString(A9Base::CargoText(B.Flight.State)));
			Board->Strip.Add(TEXT("Any key: stop resting"));
		}
		else if (Mend >= 0)
		{
			if (MendStep == 0) { Board->Strip.Add(TEXT("W / S: choose      E: test the fuse      F: replace it      Q: step back")); }
		}
		else if (bFlying)
		{
			const FVector D = Aim - ShipP;
			Board->Strip.Add(FString::Printf(TEXT("HEIGHT %.0f M      DOWN %.1f M/S      SIDE %.1f M/S      TO THE MARK %.0f M"), FMath::Max(0.0, -D.Z * 0.01), -ShipV.Z * 0.01, ShipV.Size2D() * 0.01, D.Size2D() * 0.01));
			Board->Strip.Add(TEXT("W A S D: tilt      Up / Down: slower / faster      B: give it back to the computer"));
		}
		else if (bDescending)
		{
			Board->Strip.Add(FString::Printf(TEXT("%s ON FINAL APPROACH      %.0f M      %.0f M/S"), *FString(A9Base::Vehicles()[B.Flight.Vehicle].Name).ToUpper(), FMath::Max(0.0, (ShipP.Z - Aim.Z) * 0.01), ShipV.Size() * 0.01));
			Board->Strip.Add(TEXT("F: fly it yourself"));
		}
		Board->bOpen = Panel != EPanel::Closed;
		Board->AgeCards(Dt);
		Board->Redraw();
	}
}
