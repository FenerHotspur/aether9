// A9MeteorSubsystem.cpp

#include "Living/A9MeteorSubsystem.h"

#include "Cinematics/A9FilmSubsystem.h"
#include "Cinematics/A9PrologueDirector.h"
#include "Components/DecalComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DecalActor.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Expedition/A9ExpeditionController.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LivingMoon.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Moonbase/A9Lounge.h"
#include "Sound/SoundBase.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Meteor, Log, All);

namespace
{
	constexpr double MeteorG = 162.0;             // cm/s²
	constexpr double MeteorNear = 1800.0;         // m, en yakın çarpma
	constexpr double GroundWave = 1000.0;         // m/s, üst kabukta kabaca
	constexpr double ShellDraw = 1500000.0;       // cm, yörünge çiziminin gözden uzaklığı
	const TCHAR* const PlanePath = TEXT("/Engine/BasicShapes/Plane.Plane");

	TAutoConsoleVariable<float> CVarMeteorMinutes(TEXT("a9.MeteorDk"), 30.f, TEXT("Ortalama kaç dakikada bir göktaşı (0 = kapalı)"));
	// Bölüm yeniden yüklenince sayaç sıfırlanmasın diye dünyanın dışında tutulur (oynanan süre, sn).
	float MeteorWait = -1.f;

	FAutoConsoleCommandWithWorldAndArgs CmdMeteor(TEXT("a9.Meteor"), TEXT("Göktaşı: durum | ay [metre] | yakin [metre] | yorunge | kalkis"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9MeteorSubsystem* M = World ? World->GetSubsystem<UA9MeteorSubsystem>() : nullptr;
			if (!M) { return; }
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			bool bOk = true;
			if (A == TEXT("ay")) { bOk = M->StrikeMoon(Args.Num() > 1 ? FCString::Atod(*Args[1]) : 0.0); }
			else if (A == TEXT("yakin")) { bOk = M->StrikeNear(Args.Num() > 1 ? FCString::Atod(*Args[1]) : 0.0); }
			else if (A == TEXT("yorunge")) { bOk = M->StreakBelow(); }
			else if (A == TEXT("kalkis")) { bOk = M->StreakAbove(); }
			UE_LOG(LogA9Meteor, Display, TEXT("[A9] GOKTASI %s: %s"), bOk ? TEXT("tamam") : TEXT("burada olmaz"), *M->DebugText());
		}));
}

bool UA9MeteorSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9MeteorSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9MeteorSubsystem, STATGROUP_Tickables); }

float UA9MeteorSubsystem::NextGap() { return FMath::Max(CVarMeteorMinutes.GetValueOnGameThread(), 0.1f) * 60.f * FMath::FRandRange(0.6f, 1.4f); }

FString UA9MeteorSubsystem::DebugText() const
{
	int32 Up = 0;
	for (const FClod& C : Clods) { Up += C.bDown ? 0 : 1; }
	return FString::Printf(TEXT("tür %d, yaş %.1f s, uzaklık %.0f m, havada %d parça, Ay %d, yörünge %d, sıradaki %.0f s"), static_cast<int32>(Kind), Age, Actor && GetWorld()->GetFirstPlayerController() && GetWorld()->GetFirstPlayerController()->PlayerCameraManager ? FVector::Dist(At, GetWorld()->GetFirstPlayerController()->PlayerCameraManager->GetCameraLocation()) * 0.01 : 0.0, Up, Moons, Earths, MeteorWait);
}

bool UA9MeteorSubsystem::Allowed() const
{
	const UWorld* W = GetWorld();
	const UA9MenuSubsystem* Menu = W->GetSubsystem<UA9MenuSubsystem>();
	const UA9FilmSubsystem* Film = W->GetSubsystem<UA9FilmSubsystem>();
	const UA9PrologueDirector* Prologue = W->GetSubsystem<UA9PrologueDirector>();
	return !(Menu && Menu->IsMenuOpen()) && !(Film && Film->IsPlaying()) && !(Prologue && Prologue->IsPlaying());
}

bool UA9MeteorSubsystem::InSpace(bool& bMoonBelow, FQuat& Frame, double& AltitudeM) const
{
	const AA9ExpeditionController* C = AA9ExpeditionController::Find(GetWorld());
	if (!C || !AA9ExpeditionController::IsSpaceStage(GetWorld())) { return false; }
	Frame = C->LocalFrame(bMoonBelow);
	AltitudeM = bMoonBelow ? 110000.0 : FMath::Max(C->GetSim().EarthAltitude(), 0.0);
	return true;
}

bool UA9MeteorSubsystem::Build()
{
	if (Actor) { return true; }
	UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, PlanePath);
	UMaterialInterface* GM = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_Goktasi.M_EX_Goktasi"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (UMaterialInterface* Fine = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_TZ_Goktasi.M_TZ_Goktasi"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { GM = Fine; }
	UMaterialInterface* DM = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_AracTozu.M_EX_AracTozu"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (UMaterialInterface* Grain = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_TZ_Tane.M_TZ_Tane"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { DM = Grain; }
	if (!Plane || !GM || !DM) { UE_LOG(LogA9Meteor, Error, TEXT("[A9] EKSIK VARLIK: göktaşı malzemesi")); return false; }
	Actor = GetWorld()->SpawnActor<AActor>();
	USceneComponent* Root = NewObject<USceneComponent>(Actor);
	Actor->SetRootComponent(Root);
	Root->RegisterComponent();
	Glow = NewObject<UStaticMeshComponent>(Actor);
	Glow->SetStaticMesh(Plane);
	GlowMID = UMaterialInstanceDynamic::Create(GM, Actor);
	Glow->SetMaterial(0, GlowMID);
	Dust = NewObject<UInstancedStaticMeshComponent>(Actor);
	Dust->SetStaticMesh(Plane);
	Dust->SetMaterial(0, DM);
	Dust->NumCustomDataFloats = 1;
	for (UStaticMeshComponent* C : TArray<UStaticMeshComponent*>{ Glow, Dust })
	{
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetupAttachment(Root);
		C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true);
		C->SetBoundsScale(40.f);
		C->RegisterComponent();
	}
	Light = NewObject<UPointLightComponent>(Actor);
	Light->SetMobility(EComponentMobility::Movable);
	Light->SetupAttachment(Root);
	Light->SetUsingAbsoluteLocation(true);
	Light->SetCastShadows(false);
	Light->SetIntensityUnits(ELightUnits::Candelas);
	Light->SetIntensity(0.f);
	Light->SetAttenuationRadius(90000.f);
	Light->SetLightColor(FLinearColor(1.f, 0.88f, 0.70f));
	Light->RegisterComponent();
	return true;
}

void UA9MeteorSubsystem::Clear()
{
	if (Actor) { Actor->Destroy(); }
	Actor = nullptr; Glow = nullptr; GlowMID = nullptr; Dust = nullptr; Light = nullptr;
	Clods.Reset();
	Kind = EKind::None;
	TremorAt = -1.f;
	Scale = 1.f;
	bShine = true;
}

bool UA9MeteorSubsystem::StrikeNear(double DistanceM, bool bFlash)
{
	bool bMoon = false;
	FQuat F;
	double Alt = 0.0;
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if ((Kind != EKind::None && (bFlash || Kind != EKind::Moon)) || !Allowed() || InSpace(bMoon, F, Alt) || AA9ExpeditionController::IsExternalMission(GetWorld()) && AA9ExpeditionController::IsSpaceStage(GetWorld()) || !PC || !PC->PlayerCameraManager || !Moon) { return false; }
	const FVector Eye = PC->PlayerCameraManager->GetCameraLocation();
	FVector Spot = FVector::ZeroVector, N = FVector::UpVector;
	bool bClear = false;
	for (int32 Try = 0; Try < 10 && !bClear; ++Try)
	{
		const double Dist = DistanceM > 0.0 ? DistanceM : FMath::FRandRange(18.0, 45.0);
		const double Way = PC->PlayerCameraManager->GetCameraRotation().Yaw + FMath::FRandRange(-26.0, 26.0);
		if (!Moon->GroundAt(Eye + FRotator(0, Way, 0).Vector() * Dist * 100.0, Spot, N) || FMath::Abs(Spot.Z - Eye.Z) > 1200.0) { continue; }
		// Göz ile arası açık ve üstü kapalı değil: yapının ya da aracın içine düşmez.
		FHitResult Hit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9MeteorNear), false);
		if (const APawn* P = PC->GetPawn()) { Q.AddIgnoredActor(P); }
		if (const AActor* V = PC->GetViewTarget()) { Q.AddIgnoredActor(V); }
		const FVector Over = Spot + FVector(0, 0, 60.0);
		bClear = true;
		// Üs yapıları yalnız Pawn kanalını keser; iki kanala da bakılır.
		for (const ECollisionChannel Ch : { ECC_Visibility, ECC_Pawn })
		{
			bClear = bClear && !GetWorld()->LineTraceSingleByChannel(Hit, Eye, Over, Ch, Q) && !GetWorld()->LineTraceSingleByChannel(Hit, Over, Over + FVector(0, 0, 6000.0), Ch, Q);
		}
	}
	if (!bClear) { return false; }
	Clear();
	if (!Build()) { return false; }
	At = Spot; Kind = EKind::Moon; Age = 0.f; Life = 24.f; bShine = bFlash; Scale = 0.006f;
	Power = FMath::FRandRange(0.8f, 1.2f);
	TremorAt = static_cast<float>(FVector::Dist(At, Eye) * 0.01 / 200.0);        // gevşek regolitte dalga yavaştır
	Clods.SetNum(420);
	for (FClod& X : Clods)
	{
		const double Fast = FMath::Pow(FMath::FRand(), 2.4f), Speed = (1.2 + 11.0 * Fast) * Power * 100.0;
		X.P = At;
		X.V = FRotator(FMath::FRandRange(43.0, 58.0), FMath::FRandRange(0.0, 360.0), 0).Vector() * Speed;
		X.Size = FMath::Lerp(FMath::FRandRange(0.13f, 0.30f), FMath::FRandRange(0.03f, 0.08f), static_cast<float>(FMath::Sqrt(Fast))) * Power;
		X.bDown = false;
	}
	Dust->ClearInstances();
	for (int32 i = 0; i < Clods.Num(); ++i) { Dust->AddInstance(FTransform(FQuat::Identity, At, FVector(0.001)), true); }
	if (UMaterialInterface* Splash = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_Supurme.M_EX_Supurme"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		if (UMaterialInterface* Fresh = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_TZ_TazeKrater.M_TZ_TazeKrater"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Splash = Fresh; }
		if (ADecalActor* D = GetWorld()->SpawnActor<ADecalActor>(At, FRotator(-90, FMath::FRandRange(0.0, 360.0), 0)))
		{
			D->SetDecalMaterial(Splash);
			D->GetDecal()->SetFadeScreenSize(0.f);
			D->GetDecal()->DecalSize = FVector(60.0, 170.0 * Power, 170.0 * Power);
			D->SetLifeSpan(1800.f);
		}
	}
	++Moons;
	UE_LOG(LogA9Meteor, Display, TEXT("[A9] Yakına %s: %.0f m"), bFlash ? TEXT("mikro göktaşı") : TEXT("savrulan tane"), FVector::Dist(At, Eye) * 0.01);
	return true;
}

bool UA9MeteorSubsystem::StrikeMoon(double DistanceM)
{
	bool bMoon = false;
	FQuat F;
	double Alt = 0.0;
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if (!Allowed() || InSpace(bMoon, F, Alt) || AA9ExpeditionController::IsExternalMission(GetWorld()) && AA9ExpeditionController::IsSpaceStage(GetWorld()) || !PC || !PC->PlayerCameraManager || !Moon) { return false; }
	const FVector Eye = PC->PlayerCameraManager->GetCameraLocation();
	const double Yaw = PC->PlayerCameraManager->GetCameraRotation().Yaw;
	Clear();
	if (!Build()) { return false; }
	// Üç çarpmadan ikisi bakılan yöne yakın olur; yoksa kimse görmez.
	// Tepenin arkasına düşen görülmez: aynı yönde birkaç yer denenir, göz ile arası açık olan seçilir.
	const bool bAhead = DistanceM > 0.0 || FMath::FRand() < 0.67f;
	FVector N = FVector::UpVector;
	bool bClear = false;
	for (int32 Try = 0; Try < 14 && !bClear; ++Try)
	{
		const double Dist = FMath::Max(DistanceM > 0.0 ? DistanceM * FMath::FRandRange(0.85, 1.15) : FMath::FRandRange(1900.0, 4200.0), MeteorNear);
		const double Way = Yaw + (DistanceM > 0.0 ? FMath::FRandRange(-16.0, 16.0) : (bAhead ? FMath::FRandRange(-50.0, 50.0) : FMath::FRandRange(-180.0, 180.0)));
		const FVector Want = Eye + FRotator(0, Way, 0).Vector() * Dist * 100.0;
		if (!Moon->GroundAt(Want, At, N)) { At = FVector(Want.X, Want.Y, Moon->GetBaseHome().Z - 400.0); }
		FHitResult Hit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Meteor), false);
		const FVector Over = At + FVector(0, 0, 1500.0);
		bClear = !GetWorld()->LineTraceSingleByChannel(Hit, Eye + (Over - Eye).GetSafeNormal() * 4000.0, Over, ECC_Visibility, Q);
	}
	Kind = EKind::Moon;
	Age = 0.f;
	Power = DistanceM > 0.0 ? 1.f : FMath::FRandRange(0.7f, 1.35f);
	Life = 75.f;
	TremorAt = static_cast<float>(FVector::Dist(At, Eye) * 0.01 / GroundWave);
	Clods.SetNum(420);
	for (FClod& C : Clods)
	{
		// Saçılan toprak koni biçiminde, 45 derece çevresinde çıkar; hava olmadığı için bulut olmaz, her parça kendi yayını çizer.
		// Çoğu yavaştır: yavaşlar dipte yoğun bir perde kurar, azı çok yükseğe çıkar.
		const double Fast = FMath::Pow(FMath::FRand(), 2.2f), Up = FMath::FRandRange(40.0, 54.0), Speed = (7.0 + 55.0 * Fast) * Power * 100.0;
		C.P = At;
		C.V = FRotator(Up, FMath::FRandRange(0.0, 360.0), 0).Vector() * Speed;
		C.Size = FMath::Lerp(FMath::FRandRange(20.f, 34.f), FMath::FRandRange(6.f, 13.f), static_cast<float>(FMath::Sqrt(Fast))) * Power;
	}
	Dust->ClearInstances();
	for (int32 i = 0; i < Clods.Num(); ++i) { Dust->AddInstance(FTransform(FQuat::Identity, At, FVector(0.01)), true); }
	// Taze krater: çevresine göre açık renkli saçıntı.
	if (UMaterialInterface* Splash = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_Supurme.M_EX_Supurme"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		if (ADecalActor* D = GetWorld()->SpawnActor<ADecalActor>(At, FRotator(-90, FMath::FRandRange(0.0, 360.0), 0)))
		{
			D->SetDecalMaterial(Splash);
			D->GetDecal()->DecalSize = FVector(3000.0, 4200.0 * Power, 4200.0 * Power);
			D->GetDecal()->SetFadeScreenSize(0.f);
		}
	}
	++Moons;
	UE_LOG(LogA9Meteor, Display, TEXT("[A9] Göktaşı Ay'a çarptı: %.0f m, güç %.2f, titreşim %.1f s sonra"), FVector::Dist(At, Eye) * 0.01, Power, TremorAt);
	return true;
}

bool UA9MeteorSubsystem::StreakBelow()
{
	bool bMoon = false;
	FQuat F;
	double Alt = 0.0;
	if (!Allowed() || !InSpace(bMoon, F, Alt) || Alt > 2.0e6) { return false; }
	if (!bMoon && Alt < 130000.0) { return false; }
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || !PC->PlayerCameraManager) { return false; }
	Clear();
	if (!Build()) { return false; }
	// Yerel çerçevede kilometre: göz (0,0,0), yüzey kabuğu aşağıda. Dünya'da kabuk 95 km yüksekte, Ay'da yüzeyin kendisi.
	const double R = bMoon ? 1737.4 : 6371.0 + 95.0, H = Alt * 0.001 - (bMoon ? 0.0 : 95.0);
	FVector Ray = F.UnrotateVector((PC->PlayerCameraManager->GetCameraRotation() + FRotator(FMath::FRandRange(-9.0, 9.0), FMath::FRandRange(-13.0, 13.0), 0)).Vector());
	// Bakılan yöne yakın bir nokta; ufka çok uzaksa görülecek yere iner.
	const FVector Core(0, 0, -(R + H));
	FVector A = FVector(0, 0, -H);
	for (int32 i = 0; i < 40; ++i)
	{
		const double B = FVector::DotProduct(Ray, Core), Q = B * B - (Core.SizeSquared() - R * R);
		if (B > 0.0 && Q > 0.0 && B - FMath::Sqrt(Q) < FMath::Max(H * 2.4, 700.0)) { A = Ray * (B - FMath::Sqrt(Q)); break; }
		Ray = (Ray - FVector(0, 0, 0.06)).GetSafeNormal();
	}
	Age = 0.f;
	Power = FMath::FRandRange(0.7f, 1.3f);
	SkyA = F.RotateVector(A);
	if (bMoon) { Kind = EKind::FarMoon; Life = 0.9f; SkyB = SkyA; }
	else
	{
		// 90-170 km yol, 25-45 km/s; hafifçe aşağı iner.
		const double Path = FMath::FRandRange(90.0, 170.0), Turn = FMath::FRandRange(0.0, 2.0 * PI);
		SkyB = F.RotateVector(A + FVector(FMath::Cos(Turn) * Path, FMath::Sin(Turn) * Path, -28.0));
		Life = static_cast<float>(Path / FMath::FRandRange(25.0, 45.0));
		Kind = EKind::Earth;
	}
	++Earths;
	UE_LOG(LogA9Meteor, Display, TEXT("[A9] %s: %.0f km uzakta, %.1f s"), bMoon ? TEXT("Ay yüzeyinde parlama") : TEXT("Atmosferde göktaşı"), SkyA.Size(), Life);
	return true;
}

bool UA9MeteorSubsystem::StreakAbove()
{
	bool bMoon = false;
	FQuat F;
	double Alt = 0.0;
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (Kind != EKind::None || !Allowed() || !InSpace(bMoon, F, Alt) || bMoon || Alt < 2600.0 || Alt > 60000.0 || !PC || !PC->PlayerCameraManager) { return false; }
	Clear();
	if (!Build()) { return false; }
	// Yerel çerçevede kilometre; göz (0,0,0). Yanma yüksekliği 100 km'de başlar, 78 km'de biter: parlak göktaşlarında ölçülen aralık.
	const FRotator Look = F.UnrotateVector(PC->PlayerCameraManager->GetCameraRotation().Vector()).Rotation();
	const double Side = FMath::RandBool() ? 1.0 : -1.0;
	const double Pitch = FMath::Clamp(Look.Pitch + 11.0, 22.0, 62.0);      // ufkun altında ya da tam tepede başlamaz
	const FVector Ray = FRotator(Pitch, Look.Yaw + Side * 21.0, 0.0).Vector();
	const FVector A = Ray * ((100.0 - Alt * 0.001) / Ray.Z);
	// Görüşü boydan boya keser: baktığı yöne dik, hafifçe aşağı.
	FVector Across = FVector::CrossProduct(FVector::UpVector, FRotator(0.0, Look.Yaw, 0.0).Vector()) * -Side;
	Across = (Across + FRotator(0.0, Look.Yaw, 0.0).Vector() * FMath::FRandRange(-0.15, 0.35)).GetSafeNormal();
	const double Path = A.Size() * FMath::FRandRange(0.55, 0.75);
	SkyA = F.RotateVector(A);
	SkyB = F.RotateVector(A + Across * Path - FVector(0, 0, 22.0));
	Age = 0.f;
	Power = 1.25f;
	Life = FMath::Clamp(static_cast<float>(Path / FMath::FRandRange(38.0, 58.0)), 1.1f, 2.6f);
	Kind = EKind::Earth;
	++Earths;
	UE_LOG(LogA9Meteor, Display, TEXT("[A9] Kalkışta göktaşı: roket %.1f km, iz %.0f km uzakta, %.0f km uzun, %.1f s"), Alt * 0.001, SkyA.Size(), Path, Life);
	return true;
}

void UA9MeteorSubsystem::TickMoon(float Dt, const FVector& Eye)
{
	// Parlama: 0,05 sn'de tepe, sonra hızla söner. Büyük olaylarda gerçek parlamalar da bir saniye kadar sürer.
	const bool bNear = Scale < 1.f;
	const float Flash = bNear ? (bShine ? FMath::Clamp(1.f - Age / 0.07f, 0.f, 1.f) : 0.f) : (Age < 0.05f ? Age / 0.05f : FMath::Exp(-(Age - 0.05f) * 3.4f));
	const bool bLit = bNear ? bShine && Age < 0.09f : Age < 2.2f;
	const FVector To = (Eye - At).GetSafeNormal();
	Glow->SetVisibility(bLit);
	Light->SetVisibility(bLit);
	if (bLit)
	{
		const double Size = (110.0 + 420.0 * Flash) * Power * Scale;      // m; parlak çekirdek bunun beşte biri
		Glow->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZX(To, FVector::UpVector).ToQuat(), At + (FVector(0, 0, 2200.0) + To * 3000.0) * Scale, FVector(Size, Size, 1.0)));
		GlowMID->SetScalarParameterValue(TEXT("Guc"), Flash * 9.f * Power);
		GlowMID->SetScalarParameterValue(TEXT("Cizgi"), 0.f);
		Light->SetWorldLocation(At + FVector(0, 0, bNear ? 30.0 : 2500.0));
		Light->SetIntensity(Flash * (bNear ? 6.0e6f : 2.2e9f) * Power);
	}
	const FQuat Face = FRotationMatrix::MakeFromZX(To, FVector::UpVector).ToQuat();
	int32 Up = 0;
	for (int32 i = 0; i < Clods.Num(); ++i)
	{
		FClod& C = Clods[i];
		if (!C.bDown)
		{
			C.V.Z -= MeteorG * Dt;
			C.P += C.V * Dt;
			C.bDown = C.V.Z < 0.0 && C.P.Z < At.Z;
			++Up;
		}
		const float Alpha = C.bDown ? 0.f : FMath::Clamp(Age * 4.f, 0.f, 1.f) * FMath::Clamp(1.15f - Age / (bNear ? 22.f : 70.f), 0.f, 1.f) * (C.V.Size() > 2500.0 ? 1.f : 0.85f);
		// Parça uçarken biraz dağılır.
		const double S = C.Size * (0.35 + 0.65 * FMath::Min(Age * 0.5, 1.0) + Age * (bNear ? 0.f : 0.03f));
		Dust->UpdateInstanceTransform(i, FTransform(Face * FQuat(FVector::UpVector, i * 2.4), C.P, FVector(C.bDown ? 0.001 : S)), true, false, true);
		Dust->SetCustomDataValue(i, 0, Alpha, false);
	}
	Dust->MarkRenderStateDirty();
	if (TremorAt >= 0.f && Age >= TremorAt) { TremorAt = -1.f; Tremble(); }
	if (Age > 2.f && !Up && TremorAt < 0.f) { Clear(); }
}

void UA9MeteorSubsystem::TickSky(float Dt, const FVector& Eye)
{
	const float K = FMath::Clamp(Age / FMath::Max(Life, 0.1f), 0.f, 1.f);
	if (K >= 1.f) { Clear(); return; }
	const FVector Head = FMath::Lerp(SkyA, SkyB, static_cast<double>(K)), Dir = Head.GetSafeNormal();
	const double Fit = ShellDraw / Head.Size();      // cm / km: açılar korunur
	const bool bStreak = Kind == EKind::Earth;
	// Sonlara doğru parlayıp kopar.
	const float Shine = bStreak ? FMath::Sin(PI * FMath::Pow(K, 1.7f)) * (0.8f + 0.2f * FMath::PerlinNoise1D(Age * 23.f)) : FMath::Exp(-Age * 5.f);
	double Long = 9.0, Wide = 9.0;                      // km
	FVector Along = FVector::CrossProduct(Dir, FVector(0.3, 0.8, 0.5)).GetSafeNormal();
	FVector Center = Head;
	if (bStreak)
	{
		const FVector Path = SkyB - SkyA;
		const double Done = Path.Size() * K;
		Along = Path.GetSafeNormal();
		Long = FMath::Clamp(Done, 4.0, 78.0);
		Wide = 6.5;
		Center = Head - Along * Long * 0.4;      // baş, düzlemin onda dokuzunda
	}
	Glow->SetVisibility(true);
	Glow->SetWorldTransform(FTransform(FRotationMatrix::MakeFromXZ(Along, -Dir).ToQuat(), Eye + Center * Fit, FVector(Long * Fit * 0.01, Wide * Fit * 0.01, 1.0)));
	GlowMID->SetScalarParameterValue(TEXT("Cizgi"), bStreak ? 1.f : 0.f);
	GlowMID->SetScalarParameterValue(TEXT("Oran"), static_cast<float>(Long / FMath::Max(Wide, 0.1)));
	GlowMID->SetScalarParameterValue(TEXT("Guc"), Shine * 5.f * Power);
}

void UA9MeteorSubsystem::Tremble()
{
	// Ses değil: bota ve koltuğa gelen titreşim. Çok kısık çalınır; seyir odasındaki fincanlar şıngırdar.
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_EX_YerTitresimi.SW_EX_YerTitresimi"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, (Scale < 1.f ? 0.10f : 0.55f) * Power); }
	if (Scale < 1.f) { return; }
	for (TActorIterator<AA9Lounge> It(GetWorld()); It; ++It) { It->Rattle(Power); }
	UE_LOG(LogA9Meteor, Display, TEXT("[A9] Zemin titredi"));
}

void UA9MeteorSubsystem::Tick(float Dt)
{
	Super::Tick(Dt);
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || !PC->PlayerCameraManager) { return; }
	if (Kind != EKind::None)
	{
		Age += Dt;
		const FVector Eye = PC->PlayerCameraManager->GetCameraLocation();
		if (!Allowed() || Age > 90.f) { Clear(); }
		else if (Kind == EKind::Moon) { TickMoon(Dt, Eye); }
		else { TickSky(Dt, Eye); }
		return;
	}
	if (CVarMeteorMinutes.GetValueOnGameThread() <= 0.f || !Allowed()) { return; }
	if (MeteorWait < 0.f) { MeteorWait = NextGap(); }
	MeteorWait -= Dt;
	if (MeteorWait > 0.f) { return; }
	// Uygun yerde değilsek (ara yol, dönüş) bir dakika sonra yeniden bakılır.
	MeteorWait = StreakBelow() || (FMath::FRand() < 0.3f && StrikeNear()) || StrikeMoon() ? NextGap() : 60.f;
}
