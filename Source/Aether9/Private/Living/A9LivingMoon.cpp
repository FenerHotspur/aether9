// A9LivingMoon.cpp

#include "Living/A9LivingMoon.h"

#include "Camera/CameraActor.h"
#include "Containers/Ticker.h"
#include "Camera/CameraComponent.h"
#include "Camera/HullCameraDirectorComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Cinematics/A9CinematicDirector.h"
#include "Components/DecalComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Environment/A9EarthSubsystem.h"
#include "Expedition/A9ExpeditionController.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Horizon/A9FarTerrain.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9MissionProgram.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Player/AstronautPawn.h"
#include "Spacecraft/A9LandingGear.h"
#include "Spacecraft/SpacecraftActor.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9QuietWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Moon, Log, All);

namespace
{
	const FVector MoonHullOffset(-46.0, 40.0, -429.0);   // dış gövde ağlarının araç yerelindeki yeri (Tools/a9_demo_kur.py OFS)
	const TCHAR* ExMesh = TEXT("/Game/Aether9/Expedition/Meshes/");

	FAutoConsoleCommandWithWorldAndArgs CmdMoon(TEXT("a9.Ay"), TEXT("Yaşayan Ay: durum | kur | sil | sessiz | dunya | git <yer> | us"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9LivingMoonSubsystem* M = World ? World->GetSubsystem<UA9LivingMoonSubsystem>() : nullptr;
			if (!M) { return; }
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			if (A == TEXT("kur")) { M->Rebuild(); }
			else if (A == TEXT("sil")) { A9LunarMemory::ResetTest(); M->Rebuild(); }
			else if (A == TEXT("git") && Args.Num() > 1) { if (UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>()) { Menu->ActionVisitSite(FCString::Atoi(*Args[1])); } }
			else if (A == TEXT("us")) { if (UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>()) { Menu->ActionMoonbase(); } }
			else if (A == TEXT("dunya")) { M->SetWatchingEarth(!M->IsWatchingEarth()); }
			else if (A == TEXT("sessiz")) { for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { M->StartQuietMoment(*It, 0.1f); break; } }
			const FA9LunarMemoryRecord& R = A9LunarMemory::Get();
			UE_LOG(LogA9Moon, Display, TEXT("[A9] AY: %d yer, %d buluntu, %d sessiz an, %d Dünya bakışı"), R.Sites.Num(), A9LunarMemory::FoundCount(), R.QuietMoments, R.EarthLooks);
			for (const FA9MoonSite& S : R.Sites)
			{
				UE_LOG(LogA9Moon, Display, TEXT("[A9] AY yer %d: %s, %s, kademe %d, kalan %d, örnek %d, adım %d, iz %d, yürüyüş %.0f m, sürüş %.0f m, ziyaret %d"), S.Id, *S.Mission, *S.Coordinates(), S.bStageLeft ? 1 : 0, S.Left, S.Samples, S.Steps.Num(), S.Tracks.Num(), S.WalkedM, S.DroveM, S.Visits);
			}
		}));
}

bool UA9LivingMoonSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9LivingMoonSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9LivingMoonSubsystem, STATGROUP_Tickables); }

void A9MoonMaps::Hold(bool bFull, bool bWait)
{
	static const TCHAR* const Paths[5] = {
		TEXT("/Game/_Project/Orbit/T_A9_Ay_Albedo.T_A9_Ay_Albedo"), TEXT("/Game/_Project/Orbit/T_A9_Ay_Normal.T_A9_Ay_Normal"), TEXT("/Game/_Project/Orbit/T_A9_Ay_Egim.T_A9_Ay_Egim"),
		TEXT("/Game/_Project/Art/Textures/Ay/T_A9_Bolge_Normal.T_A9_Bolge_Normal"), TEXT("/Game/_Project/Art/Textures/Ay/T_A9_Bolge_Renk.T_A9_Bolge_Renk") };
	int32 Done = 0;
	for (const TCHAR* Path : Paths)
	{
		// Yalnız bellekte olanlar: bu sahnenin kullanmadığı dokuyu buradan yüklemeyiz.
		UTexture2D* T = FindObject<UTexture2D>(nullptr, Path);
		if (!T || T->NeverStream) { continue; }
		T->bForceMiplevelsToBeResident = bFull;
		if (bFull && bWait) { T->SetForceMipLevelsToBeResident(30.f); T->WaitForStreaming(); }
		++Done;
	}
	if (!bFull && Done)
	{
		// Havuzda yer varken motor eski dokuları önbellekte bırakır; varışta beş saniye boyunca bırakması istenir, sonra eski düzenine döner.
		if (IConsoleVariable* Drop = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Streaming.DropMips")))
		{
			Drop->Set(2, ECVF_SetByCode);                                                          // 2: önbellektekiler ve görünmeyenler (yörünge Dünyası, iniş aracı)
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float) { if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Streaming.DropMips"))) { V->Set(0, ECVF_SetByCode); } return false; }), 5.f);
		}
	}
	UE_LOG(LogA9Moon, Display, TEXT("[A9] Ay dokuları %s: %d"), bFull ? TEXT("tam tutuluyor") : TEXT("bırakıldı"), Done);
}

void UA9LivingMoonSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	A9MoonMaps::Hold(true, true);
	Super::OnWorldBeginPlay(InWorld);
	for (TActorIterator<ASpacecraftActor> It(&InWorld); It; ++It) { Craft = *It; BaseHome = It->GetActorLocation(); break; }
}

bool UA9LivingMoonSubsystem::GroundAt(const FVector& At, FVector& OutPoint, FVector& OutNormal) const
{
	const UWorld* World = GetWorld();
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Moon), true);
	if (Craft.IsValid()) { TArray<AActor*> A; Craft->GetAttachedActors(A, true, true); Q.AddIgnoredActors(A); Q.AddIgnoredActor(Craft.Get()); }
	for (TActorIterator<APawn> It(World); It; ++It) { Q.AddIgnoredActor(*It); }
	FHitResult H;
	if (!World->LineTraceSingleByChannel(H, FVector(At.X, At.Y, BaseHome.Z + 60000.0), FVector(At.X, At.Y, BaseHome.Z - 120000.0), ECC_Visibility, Q)) { return false; }
	OutPoint = H.ImpactPoint;
	OutNormal = H.ImpactNormal;
	return true;
}

FVector UA9LivingMoonSubsystem::SunDirection() const
{
	float Best = -1.f;
	FVector Sun(0.5, 0.5, 0.4);
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It) { const ULightComponent* C = It->GetLightComponent(); if (C && C->IsVisible() && C->Intensity > Best) { Best = C->Intensity; Sun = -C->GetForwardVector(); } }
	return Sun.GetSafeNormal();
}

FVector UA9LivingMoonSubsystem::EarthDirection() const
{
	const UA9EarthSubsystem* Earth = GetWorld()->GetSubsystem<UA9EarthSubsystem>();
	const FVector D = Earth ? Earth->GetDirection() : FVector::ZeroVector;
	return D.IsNearlyZero() ? FVector(0.6, 0.0, 0.8) : D.GetSafeNormal();
}

// ---------------------------------------------------------------------------
// İniş yerleri
// ---------------------------------------------------------------------------

FVector UA9LivingMoonSubsystem::PickHome(const FVector& Base)
{
	const UA9MissionProgram* P = GetWorld()->GetSubsystem<UA9MissionProgram>();
	Rebuild();
	if (!P || !P->GetActive() || !P->GetActive()->bReturnHome) { return Base; }
	static const FVector2D Off[10] = { { 0, 0 }, { 85, -55 }, { -80, 70 }, { 95, 70 }, { -95, -60 }, { 20, 130 }, { -30, -135 }, { 165, -10 }, { -170, 15 }, { 150, 140 } };
	auto Clear = [](const FVector& At)
	{
		for (const FA9MoonSite& S : A9LunarMemory::Get().Sites) { if ((S.bStageLeft || S.Left) && FVector::Dist2D(S.Location, At) < 4500.0) { return false; } }
		return true;
	};
	for (const FVector2D& O : Off)
	{
		const FVector At = Base + FVector(O.X, O.Y, 0.0) * 100.0;
		if (!Clear(At)) { continue; }
		// Taban genişliğinde dört nokta: eğim 6 dereceyi, tümsek 60 cm'yi aşmasın.
		double Lo = 1.0e12, Hi = -1.0e12;
		bool bOk = true;
		for (int32 i = 0; i < 8; ++i)
		{
			FVector G, N;
			bOk = bOk && GroundAt(At + FRotator(0, i * 45.0, 0).Vector() * 520.0, G, N);
			Lo = FMath::Min(Lo, G.Z); Hi = FMath::Max(Hi, G.Z);
		}
		if (!bOk || (Hi - Lo > 110.0 && !O.IsZero())) { continue; }
		UE_LOG(LogA9Moon, Display, TEXT("[A9] İniş bölgesi: %.0f m doğu, %.0f m kuzey (eski yer sayısı %d)"), O.X, O.Y, A9LunarMemory::Get().Sites.Num());
		return At;
	}
	return Base;
}

FA9MoonSite* UA9LivingMoonSubsystem::SiteAt(const FVector& L, const FRotator& R, const TCHAR* Mission, float TouchdownMs)
{
	for (FA9MoonSite& S : A9LunarMemory::Get().Sites) { if (FVector::Dist2D(S.Location, L) < 60.0) { return &S; } }
	FA9MoonSite& S = A9LunarMemory::AddSite(Mission, L, R);
	S.TouchdownMs = FMath::Abs(TouchdownMs);
	A9LunarMemory::Save();
	UE_LOG(LogA9Moon, Display, TEXT("[A9] Yeni iniş yeri %d: %s, %s"), S.Id, Mission, *S.Coordinates());
	return &S;
}

void UA9LivingMoonSubsystem::StageLeftBehind(const FVector& L)
{
	for (FA9MoonSite& S : A9LunarMemory::Get().Sites) { if (FVector::Dist2D(S.Location, L) < 60.0) { S.bStageLeft = true; A9LunarMemory::Save(); return; } }
}

UStaticMeshComponent* UA9LivingMoonSubsystem::Add(const TCHAR* MeshPath, const FTransform& T, float CullM)
{
	const FString Path = MeshPath;
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(Path + TEXT(".") + FPaths::GetBaseFilename(Path)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Moon, Error, TEXT("[A9] EKSIK VARLIK: %s"), MeshPath); return nullptr; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Remains);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(Remains->GetRootComponent());
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCullDistance(CullM * 100.f);
	C->RegisterComponent();
	C->SetWorldTransform(T);
	return C;
}

FTransform UA9LivingMoonSubsystem::PrintTransform(const FVector& P, const FVector& N, double Yaw, bool bWheel)
{
	const FVector F = FRotator(0, Yaw, 0).Vector();
	return FTransform(FRotationMatrix::MakeFromZX(N, FVector::CrossProduct(F, N)).ToQuat(), P + N * (bWheel ? 0.9 : 0.7), bWheel ? FVector(0.27, 0.42, 1.0) : FVector(0.165, 0.33, 1.0));
}

UInstancedStaticMeshComponent* UA9LivingMoonSubsystem::MakePrints(AActor* Owner, bool bWheel)
{
	UInstancedStaticMeshComponent* I = NewObject<UInstancedStaticMeshComponent>(Owner);
	I->SetMobility(EComponentMobility::Movable);
	I->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")));
	I->SetUsingAbsoluteLocation(true); I->SetUsingAbsoluteRotation(true); I->SetUsingAbsoluteScale(true);
	I->SetupAttachment(Owner->GetRootComponent());
	I->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	I->SetCastShadow(false);
	I->SetCullDistances(bWheel ? 9000 : 5000, bWheel ? 14000 : 8000);
	const TCHAR* Path = bWheel ? TEXT("/Game/Aether9/Expedition/Materials/M_EX_Tekerizi.M_EX_Tekerizi") : TEXT("/Game/Aether9/Expedition/Materials/M_EX_Ayakizi.M_EX_Ayakizi");
	// Tel örgü tekerin perçinli çeliği zikzak iz bırakır (sahibin paketi, 25 Aralık 2026). Yoksa eski iz.
	UMaterialInterface* Chevron = bWheel ? LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_EX_TekeriziZ.M_EX_TekeriziZ"), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
	if (UMaterialInterface* M = Chevron ? Chevron : LoadObject<UMaterialInterface>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(M, Owner);
		float Best = -1.f;
		FVector Sun(0.5, 0.5, 0.4);
		for (TActorIterator<ADirectionalLight> It(Owner->GetWorld()); It; ++It) { const ULightComponent* L = It->GetLightComponent(); if (L && L->IsVisible() && L->Intensity > Best) { Best = L->Intensity; Sun = -L->GetForwardVector(); } }
		D->SetVectorParameterValue(TEXT("Gunes"), FLinearColor(Sun.X, Sun.Y, Sun.Z));
		I->SetMaterial(0, D);
	}
	I->RegisterComponent();
	I->SetWorldTransform(FTransform(Owner->GetActorLocation()));
	return I;
}

void UA9LivingMoonSubsystem::PlaceFinds()
{
	if (FindAt.Num() == A9LunarMemory::Finds().Num()) { return; }
	FindAt.Reset();
	// Yerler haritaya bağlıdır (uçuşa değil): bir kez bulunan, sonraki seferde aynı yerdedir. Çevrede en düz nokta seçilir.
	for (const FA9Find& F : A9LunarMemory::Finds())
	{
		FVector Best = BaseHome;
		double Score = 1.0e12;
		for (int32 k = 0; k < 25; ++k)
		{
			const FVector At = BaseHome + FRotator(0, F.BearingDeg + (k % 5 - 2) * 4.0, 0).Vector() * (F.DistanceM + (k / 5 - 2) * 9.0) * 100.0;
			FVector G, N;
			if (!GroundAt(At, G, N)) { continue; }
			const double S = (1.0 - N.Z) * 1000.0 + k * 0.02;
			if (S < Score) { Score = S; Best = G; }
		}
		FindAt.Add(Best);
	}
}

void UA9LivingMoonSubsystem::Rebuild(int32 SkipId, int32 LiveRoverId)
{
	LiveRover = LiveRoverId;
	UWorld* World = GetWorld();
	if (Remains) { Remains->Destroy(); Remains = nullptr; }
	Jobs.Reset();
	JobAt = 0;
	FActorSpawnParameters SP;
	SP.ObjectFlags |= RF_Transient;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Remains = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, SP);
	if (!Remains) { return; }
	USceneComponent* Root = NewObject<USceneComponent>(Remains);
	Root->SetMobility(EComponentMobility::Movable);
	Remains->SetRootComponent(Root);
	Root->RegisterComponent();
	Remains->SetActorLocation(BaseHome);
	Steps = MakePrints(Remains, false);
	Wheels = MakePrints(Remains, true);
	if (A9FarTerrain::IsFar(World)) { return; }   // uzak yüz: yakın yüzün eski yerleri ve cihazları burada değildir
	PlaceFinds();
	for (int32 i = 0; i < FindAt.Num(); ++i)
	{
		FVector G, N;
		if (!GroundAt(FindAt[i], G, N)) { continue; }
		const FQuat Q = FQuat::FindBetweenNormals(FVector::UpVector, FMath::Lerp(FVector::UpVector, N, 0.8).GetSafeNormal()) * FRotator(0, i * 67.0, 0).Quaternion();
		Add(*(FString(ExMesh) + A9LunarMemory::Finds()[i].Mesh), FTransform(Q, G - FVector(0, 0, 2.0)), 420.f);
	}
	for (const FA9MoonSite& S : A9LunarMemory::Get().Sites) { BuildSite(S, S.Id == SkipId); }
	UE_LOG(LogA9Moon, Display, TEXT("[A9] Ay kuruldu: %d iniş yeri, %d eski cihaz, %d iz sırada"), A9LunarMemory::Get().Sites.Num(), FindAt.Num(), Jobs.Num());
}

void UA9LivingMoonSubsystem::BuildSite(const FA9MoonSite& S, bool bPrintsOnly)
{
	auto Thing = [this](const TCHAR* Mesh, const FVector& V, double Drop, double ExtraYaw)
	{
		FVector G, N;
		if (GroundAt(V, G, N)) { Add(*(FString(ExMesh) + Mesh), FTransform(FRotator(0, V.Z + ExtraYaw, 0), G - FVector(0, 0, Drop)), 300.f); }
	};
	if (!bPrintsOnly)
	{
		const FTransform CraftT(S.Rotation, S.Location);
		if (S.bStageLeft)
		{
			const FTransform Hull = FTransform(FQuat::Identity, MoonHullOffset) * CraftT;
			Add(*(FString(ExMesh) + TEXT("SM_EX_LM_Alt")), Hull, 1500.f);
			for (const TCHAR* L : { TEXT("On"), TEXT("Arka"), TEXT("Sol"), TEXT("Sag") }) { Add(*(FString(TEXT("/Game/_Project/Exterior/LM/SM_A9_LM_Bacak_")) + L), Hull, 700.f); }
		}
		// Motorun süpürdüğü açık renkli toprak.
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_Supurme.M_EX_Supurme"), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			UDecalComponent* D = NewObject<UDecalComponent>(Remains);
			D->SetupAttachment(Remains->GetRootComponent());
			D->SetDecalMaterial(M);
			D->DecalSize = FVector(500.0, 1500.0, 1500.0);
			D->SetFadeScreenSize(0.01f);
			D->RegisterComponent();
			D->SetWorldLocationAndRotation(CraftT.TransformPosition(FVector(-46.0, 40.0, -429.0)), FRotator(-90.0, S.Rotation.Yaw, 0.0));
		}
		if (S.Left & 1) { Thing(TEXT("SM_EX_Istasyon"), S.Station, 0.0, 0.0); }
		if (S.Left & 2) { Thing(TEXT("SM_EX_Sismometre"), S.Seismo, 0.0, 0.0); }
		if (S.Left & 4) { Thing(TEXT("SM_EX_Flama"), S.Pennant, 18.0, 0.0); }
		if ((S.Left & 8) && S.Id != LiveRover)
		{
			FVector G, N;
			if (GroundAt(S.Rover, G, N))
			{
				const FTransform T(FQuat::FindBetweenNormals(FVector::UpVector, N) * FRotator(0, S.Rover.Z, 0).Quaternion(), G);
				Add(*(FString(ExMesh) + TEXT("SM_EX_Arac_Govde")), T, 500.f);
				for (int32 i = 0; i < 4; ++i) { Add(*(FString(ExMesh) + TEXT("SM_EX_Arac_Teker")), FTransform(FVector(i & 1 ? 114.0 : -114.0, i & 2 ? 92.0 : -92.0, 41.0)) * T, 300.f); }
			}
		}
	}
	for (int32 i = 0; i < S.Steps.Num(); ++i) { Jobs.Add({ S.Unpack(S.Steps[i]), S.StepYaw.IsValidIndex(i) ? S.StepYaw[i] * 360.0 / 256.0 : 0.0, false }); }
	for (int32 i = 1; i < S.Tracks.Num(); ++i)
	{
		if (S.Tracks[i] == MIN_int32 || S.Tracks[i - 1] == MIN_int32) { continue; }
		const FVector A = S.Unpack(S.Tracks[i - 1]), B = S.Unpack(S.Tracks[i]);
		const double Len = FVector::Dist2D(A, B), Yaw = (B - A).Rotation().Yaw;
		const FVector Side = FRotator(0, Yaw + 90.0, 0).Vector() * 92.0;
		for (double D = 0.0; D < Len; D += 40.0) { const FVector P = FMath::Lerp(A, B, D / FMath::Max(Len, 1.0)); Jobs.Add({ P + Side, Yaw, true }); Jobs.Add({ P - Side, Yaw, true }); }
	}
}

void UA9LivingMoonSubsystem::TickPrints()
{
	// Zemin izleri karelere yayılır: yükleme takılma yapmasın.
	if (JobAt >= Jobs.Num() || !Steps || !Wheels) { return; }
	TArray<FTransform> S, W;
	for (int32 k = 0; k < 120 && JobAt < Jobs.Num(); ++k, ++JobAt)
	{
		FVector G, N;
		if (GroundAt(Jobs[JobAt].P, G, N)) { (Jobs[JobAt].bWheel ? W : S).Add(PrintTransform(G, N, Jobs[JobAt].Yaw, Jobs[JobAt].bWheel)); }
	}
	if (S.Num()) { Steps->AddInstances(S, false, true); }
	if (W.Num()) { Wheels->AddInstances(W, false, true); }
	if (JobAt >= Jobs.Num()) { UE_LOG(LogA9Moon, Display, TEXT("[A9] İzler geri kuruldu: %d ayak, %d tekerlek"), Steps->GetInstanceCount(), Wheels->GetInstanceCount()); }
}

void UA9LivingMoonSubsystem::ClearAround(const FVector& L)
{
	if (!Remains) { return; }
	int32 N = 0;
	TInlineComponentArray<UStaticMeshComponent*> Cs(Remains);
	for (UStaticMeshComponent* C : Cs) { if (!C->IsA<UInstancedStaticMeshComponent>() && FVector::Dist2D(C->Bounds.Origin, L) < 1100.0) { C->SetVisibility(false); ++N; } }
	if (N) { UE_LOG(LogA9Moon, Display, TEXT("[A9] Araca çok yakın %d eski parça gizlendi"), N); }
}

// ---------------------------------------------------------------------------
// Ortak kamera ve satırlar
// ---------------------------------------------------------------------------

ACameraActor* UA9LivingMoonSubsystem::View()
{
	if (!Eye)
	{
		FActorSpawnParameters SP;
		SP.ObjectFlags |= RF_Transient;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		Eye = GetWorld()->SpawnActor<ACameraActor>(ACameraActor::StaticClass(), FTransform::Identity, SP);
		if (Eye)
		{
			Eye->GetCameraComponent()->bConstrainAspectRatio = false;
			Eye->GetCameraComponent()->PostProcessSettings.bOverride_MotionBlurAmount = true;
			Eye->GetCameraComponent()->PostProcessSettings.MotionBlurAmount = 0.f;
		}
	}
	return Eye;
}

void UA9LivingMoonSubsystem::ShowLines(const FString& A, const FString& B, float Alpha, float Bars)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!Lines && PC) { Lines = CreateWidget<UA9QuietWidget>(PC, UA9QuietWidget::StaticClass()); }
	if (!Lines) { return; }
	const bool bShow = Alpha > 0.01f || Bars > 0.01f;
	if (bShow && !Lines->IsInViewport()) { Lines->AddToViewport(7); }
	if (!bShow && Lines->IsInViewport()) { Lines->RemoveFromParent(); return; }
	Lines->Set(A, B, Alpha, Bars);
}

void UA9LivingMoonSubsystem::Say(const TCHAR* Line) const
{
	if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Line, false); }
}

// ---------------------------------------------------------------------------
// Sessiz an
// ---------------------------------------------------------------------------

bool UA9LivingMoonSubsystem::StartQuietMoment(ASpacecraftActor* InCraft, float Delay)
{
	const UA9MissionProgram* P = GetWorld()->GetSubsystem<UA9MissionProgram>();
	const bool bFirst = A9LunarMemory::Get().QuietMoments == 0;
	if (!InCraft || IsQuiet() || !UA9CinematicDirector::IsEnabled() || AA9ExpeditionController::IsExternalMission(GetWorld())) { return false; }
	// Her inişte değil: ilk yumuşak inişte ve eve dönüşü olan görevlerde.
	if (!bFirst && !(P && P->GetActive() && P->GetActive()->bReturnHome)) { return false; }
	Craft = InCraft;
	QuietDelay = Delay;
	QuietShot = -1;
	QuietSaid = 0;
	return true;
}

void UA9LivingMoonSubsystem::TickQuiet(float Dt)
{
	constexpr float First = 6.5f, Total = 20.f;
	UWorld* World = GetWorld();
	APlayerController* PC = World->GetFirstPlayerController();
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	ASpacecraftActor* C = Craft.Get();
	if (!C || !PC || (Menu && Menu->IsMenuOpen())) { EndQuiet(TEXT("menü")); return; }
	if (QuietDelay >= 0.f)
	{
		QuietDelay -= Dt;
		if (QuietDelay >= 0.f) { return; }
		if (AA9ExpeditionController::IsExternalMission(World) || !View()) { EndQuiet(TEXT("başlamadı")); return; }
		SetWatchingEarth(false);
		Quiet = 0.f;
		ViewBefore = PC->GetPawn();
		PC->SetViewTargetWithBlend(Eye, 0.f);
		if (UHullCameraDirectorComponent* D = C->FindComponentByClass<UHullCameraDirectorComponent>()) { D->SetPlayerControlLocked(true); }
		if (UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>()) { Story->SetExternalOverride(1); }
		UE_LOG(LogA9Moon, Display, TEXT("[A9] Sessiz an başladı"));
	}
	Quiet += Dt;
	if (Quiet > 1.f && (PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::SpaceBar) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom))) { EndQuiet(TEXT("oyuncu geçti")); return; }
	if (Quiet > Total) { EndQuiet(TEXT("tamamlandı")); return; }

	const UA9EarthSubsystem* Earth = World->GetSubsystem<UA9EarthSubsystem>();
	const FVector E = Earth && !Earth->GetDirection().IsNearlyZero() ? Earth->GetDirection() : C->GetActorForwardVector();
	const FTransform T(C->GetActorQuat(), C->GetActorLocation());
	const FVector Axis = T.TransformPositionNoScale(FVector(-46.0, 40.0, -429.0));
	FVector Pos, G, N;
	FRotator Rot;
	float Fov;
	const int32 Shot = Quiet < First ? 0 : 1;
	if (Shot == 0)
	{
		// Ayak tabanı: toz yatışır.
		FVector L[4];
		const int32 Num = A9LandingGear::Pads(C, L);
		FVector Sun(-0.8, -0.56, 0.2);
		float Lux = -1.f;
		for (TActorIterator<ADirectionalLight> It(World); It; ++It) { const ULightComponent* Li = It->GetLightComponent(); if (Li && Li->IsVisible() && Li->Intensity > Lux) { Lux = Li->Intensity; Sun = -Li->GetForwardVector(); } }
		FVector Pad = Axis;
		double Best = -2.0;
		for (int32 i = 0; i < Num; ++i) { const FVector W = T.TransformPositionNoScale(L[i]); const double D = FVector::DotProduct((W - Axis).GetSafeNormal2D(), Sun.GetSafeNormal2D()); if (D > Best) { Best = D; Pad = W; } }
		const FVector Out = (Pad - Axis).GetSafeNormal2D(), Side = FVector::CrossProduct(FVector::UpVector, Out);
		Pos = Pad + Out * (330.0 + Quiet * 9.0) + Side * (300.0 - Quiet * 14.0);
		if (GroundAt(Pos, G, N)) { Pos.Z = G.Z + 62.0; }
		Rot = (Pad + FVector(0, 0, 70.0 + Quiet * 26.0) - Out * Quiet * 30.0 - Pos).Rotation();
		Fov = 52.f;
	}
	else
	{
		// Araç ve Dünya aynı karede; ufuk alçak.
		const float t = Quiet - First;
		const FVector D = E.GetSafeNormal2D(), R = FVector::CrossProduct(FVector::UpVector, D);
		Pos = Axis - D * (1750.0 + t * 22.0) + R * (760.0 + t * 8.0);
		if (GroundAt(Pos, G, N)) { Pos.Z = G.Z + 150.0; }
		const FRotator Er = E.Rotation();
		Rot = FRotator(FMath::Clamp(Er.Pitch * 0.5 + 5.0, 4.0, 40.0) + FMath::SmoothStep(0.0f, 12.f, t) * 1.5, Er.Yaw - 9.0, 0.0);
		Fov = FMath::Lerp(50.f, 44.f, FMath::SmoothStep(0.f, 13.f, t));
	}
	Eye->SetActorLocationAndRotation(Pos, Rot);
	Eye->GetCameraComponent()->SetFieldOfView(Fov);
	if (Shot != QuietShot) { QuietShot = Shot; if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); } }
	const float Text = Quiet - (First + 2.4f);
	const float Alpha = Text < 0.f ? 0.f : (Text < 1.6f ? Text / 1.6f : (Text < 7.6f ? 1.f : FMath::Max(0.f, 1.f - (Text - 7.6f) / 1.6f)));
	ShowLines(TEXT("Somewhere, 384,400 kilometers away, home is waiting."), FString(), Alpha, FMath::Min(1.f, FMath::Min(Quiet, Total - Quiet) / 0.8f));
	if (QuietSaid == 0 && Quiet > 3.2f) { ++QuietSaid; Say(TEXT("EX_QuietGround")); }
	if (QuietSaid == 1 && Quiet > 14.5f) { ++QuietSaid; Say(TEXT("EX_QuietCrew")); }
}

void UA9LivingMoonSubsystem::EndQuiet(const TCHAR* Why)
{
	const bool bWas = Quiet >= 0.f;
	Quiet = QuietDelay = -1.f;
	ShowLines(FString(), FString(), 0.f, 0.f);
	if (!bWas) { return; }
	UWorld* World = GetWorld();
	if (APlayerController* PC = World->GetFirstPlayerController(); PC && PC->GetViewTarget() == Eye)
	{
		PC->SetViewTargetWithBlend(ViewBefore.IsValid() ? ViewBefore.Get() : static_cast<AActor*>(PC->GetPawn()), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
	}
	if (Craft.IsValid()) { if (UHullCameraDirectorComponent* D = Craft->FindComponentByClass<UHullCameraDirectorComponent>()) { D->SetPlayerControlLocked(false); } }
	if (UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>()) { Story->SetExternalOverride(-1); }
	++A9LunarMemory::Get().QuietMoments;
	A9LunarMemory::Save();
	UE_LOG(LogA9Moon, Display, TEXT("[A9] Sessiz an bitti (%s)"), Why);
}

// ---------------------------------------------------------------------------
// Dünya'yı izleme
// ---------------------------------------------------------------------------

void UA9LivingMoonSubsystem::SetWatchingEarth(bool bOn)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World->GetFirstPlayerController();
	UA9EarthSubsystem* Earth = World->GetSubsystem<UA9EarthSubsystem>();
	if (bOn == bWatch || !PC || !PC->PlayerCameraManager) { return; }
	if (bOn)
	{
		if (IsQuiet() || !Earth || !Earth->IsReady() || Earth->GetDirection().IsNearlyZero() || AA9ExpeditionController::IsSpaceStage(World) || !View()) { return; }
		bWatch = true;
		WatchTime = 0.f;
		WatchLook = FVector2D::ZeroVector;
		WatchFrom = PC->PlayerCameraManager->GetCameraRotation();
		WatchFov = PC->PlayerCameraManager->GetFOVAngle();
		WantFov = 14.f;
		ViewBefore = PC->GetViewTarget();
		FVector At = PC->PlayerCameraManager->GetCameraLocation();
		// Kabindeyken göz aracın üstüne çıkar: panel ve pencere kenarı görüşü kapatmaz.
		if (Craft.IsValid() && ViewBefore == PC->GetPawn()) { At = Craft->GetActorTransform().TransformPositionNoScale(FVector(120.0, 0.0, 340.0)); }
		Eye->SetActorLocationAndRotation(At, WatchFrom);
		Eye->GetCameraComponent()->SetFieldOfView(WatchFov);
		PC->SetViewTargetWithBlend(Eye, 0.f);
		++A9LunarMemory::Get().EarthLooks;
	}
	else
	{
		bWatch = false;
		ShowLines(FString(), FString(), 0.f, 0.f);
		if (PC->GetViewTarget() == Eye) { PC->SetViewTargetWithBlend(ViewBefore.IsValid() ? ViewBefore.Get() : static_cast<AActor*>(PC->GetPawn()), 0.f); }
	}
	PC->PlayerCameraManager->SetGameCameraCutThisFrame();
	UE_LOG(LogA9Moon, Display, TEXT("[A9] Dünya'yı izleme %s"), bWatch ? TEXT("açıldı") : TEXT("kapandı"));
}

void UA9LivingMoonSubsystem::TickWatch(float Dt)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World->GetFirstPlayerController();
	const UA9EarthSubsystem* Earth = World->GetSubsystem<UA9EarthSubsystem>();
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	if (!PC || !Earth || (Menu && Menu->IsMenuOpen()) || PC->GetViewTarget() != Eye) { SetWatchingEarth(false); return; }
	WatchTime += Dt;
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.01f ? V : 0.f; };
	const float K = WatchFov / 40.f;
	WatchLook.X = FMath::Clamp(WatchLook.X + (MX * 1.2f + Axis(EKeys::Gamepad_RightX) * 40.f * Dt) * K, -28.0, 28.0);
	WatchLook.Y = FMath::Clamp(WatchLook.Y + (MY * 1.2f + Axis(EKeys::Gamepad_RightY) * 30.f * Dt) * K, -12.0, 28.0);
	float Zoom = (Axis(EKeys::Gamepad_LeftTriggerAxis) - Axis(EKeys::Gamepad_RightTriggerAxis)) * Dt * 1.2f;
	if (PC->WasInputKeyJustPressed(EKeys::MouseScrollUp)) { Zoom -= 0.14f; }
	if (PC->WasInputKeyJustPressed(EKeys::MouseScrollDown)) { Zoom += 0.14f; }
	WantFov = FMath::Clamp(WantFov * FMath::Exp(Zoom), 3.5f, 55.f);
	const float In = FMath::SmoothStep(0.f, 2.2f, WatchTime);
	WatchFov = FMath::FInterpTo(WatchFov, WantFov, Dt, 1.6f);
	const FRotator Want = Earth->GetDirection().Rotation() + FRotator(WatchLook.Y, WatchLook.X, 0.0);
	Eye->SetActorRotation(FQuat::Slerp(WatchFrom.Quaternion(), FRotator(Want.Pitch, Want.Yaw, 0.0).Quaternion(), In));
	Eye->GetCameraComponent()->SetFieldOfView(WatchFov);
	const float Lit = FMath::Clamp(Earth->GetPhase(), 0.f, 1.f);
	ShowLines(TEXT("Earth"), FString::Printf(TEXT("384,400 km away      %.0f%% lit      Light takes 1.3 seconds"), Lit * 100.f), FMath::Clamp((WatchTime - 1.8f) / 1.2f, 0.f, 0.9f), 0.f);
}

void UA9LivingMoonSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (!World || !World->HasBegunPlay()) { return; }
	const float Dt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);
	TickPrints();
	if (IsQuiet()) { TickQuiet(Dt); return; }
	const APlayerController* PC = World->GetFirstPlayerController();
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	if (PC && !(Menu && Menu->IsMenuOpen()))
	{
		const bool bWalk = PC->GetViewTarget() && PC->GetViewTarget()->IsA<AA9SurfaceAstronaut>();
		const bool bKey = PC->WasInputKeyJustPressed(EKeys::O) || ((bWalk || bWatch) && PC->WasInputKeyJustPressed(EKeys::Gamepad_DPad_Up));
		if (bWatch && (bKey || PC->WasInputKeyJustPressed(EKeys::B) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Right))) { SetWatchingEarth(false); return; }
		// Uçarken görüş kapanmasın: yalnız yerde ya da yörüngede.
		const UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>();
		if (!bWatch && bKey && (bWalk || (Craft.IsValid() && Craft->HasLanded()) || (Story && Story->IsOrbitActive()))) { SetWatchingEarth(true); }
	}
	if (bWatch) { TickWatch(Dt); }
}
