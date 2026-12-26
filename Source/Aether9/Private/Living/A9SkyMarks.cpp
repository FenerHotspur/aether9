// A9SkyMarks.cpp

#include "Living/A9SkyMarks.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Moonbase/A9BaseSite.h"
#include "Operations/A9Operations.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Sky, Log, All);

namespace
{
	constexpr double SkyFar = 6.0e6;               // cm; arazinin ötesinde, derinlikle örtülür
	constexpr double CometEvery = 460.0, CometFirst = 9.0;

	FAutoConsoleCommandWithWorldAndArgs CmdSky(TEXT("a9.GokIz"), TEXT("Gök izleri: durum | kuyruklu <günberiden gün> | yildiz <n: sınama yıldızı>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9SkyMarks* S = World ? World->GetSubsystem<UA9SkyMarks>() : nullptr;
			if (!S) { return; }
			if (Args.Num() > 1 && Args[0] == TEXT("kuyruklu")) { S->TestDay = FCString::Atod(*Args[1]); }
			if (Args.Num() > 1 && Args[0] == TEXT("yildiz")) { S->TestStars = FCString::Atoi(*Args[1]); }
			UE_LOG(LogA9Sky, Display, TEXT("[A9] GOK %s"), *S->DebugText());
		}));
}

bool UA9SkyMarks::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && W && (W->WorldType == EWorldType::Game || W->WorldType == EWorldType::PIE);
}

void UA9SkyMarks::Comet(double Day, float& Bright, float& TailDeg, double& SunDeg)
{
	// Parabolik yörünge, günberi 0,54 gb (Bennett 1970 ile aynı düzen): r, Barker denkleminden; parlaklık 1/r^4 ile azalır.
	constexpr double Q = 0.54;
	const double W = 3.0 * 0.01720209895 * FMath::Abs(Day) / (2.0 * UE_DOUBLE_SQRT_2 * FMath::Pow(Q, 1.5)), S = FMath::Pow(W + FMath::Sqrt(W * W + 1.0), 1.0 / 3.0), T = S - 1.0 / S;
	const double R = Q * (1.0 + T * T);
	Bright = static_cast<float>(FMath::Clamp(FMath::Pow(Q / R, 4.0), 0.0, 1.0));
	TailDeg = static_cast<float>(4.0 + 16.0 * FMath::Sqrt(static_cast<double>(Bright)));
	// Güneşten ayrıklık: günberide en az; sonra hızla açılır.
	SunDeg = 32.0 + FMath::Min(75.0, FMath::Abs(Day) * 1.25);
}

double UA9SkyMarks::CometDay() const
{
	if (TestDay > -9000.0) { return TestDay; }
	if (!AA9BaseSite::Find(GetWorld())) { return CometFirst; }
	return FMath::Fmod(A9Ops::Today(A9LunarMemory::Get().Base) + 100000.0 * CometEvery, CometEvery) - 40.0;
}

bool UA9SkyMarks::Build()
{
	if (Actor) { return true; }
	if (bFailed) { return false; }
	UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	UMaterialInterface* C = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_TZ_Kuyruklu.M_TZ_Kuyruklu"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMaterialInterface* D = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_TZ_Yildiz.M_TZ_Yildiz"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Plane || !C || !D) { bFailed = true; UE_LOG(LogA9Sky, Error, TEXT("[A9] EKSIK VARLIK: gök izi malzemesi")); return false; }
	Actor = GetWorld()->SpawnActor<AActor>();
	USceneComponent* Root = NewObject<USceneComponent>(Actor);
	Actor->SetRootComponent(Root);
	Root->RegisterComponent();
	Tail = NewObject<UStaticMeshComponent>(Actor);
	TailMID = UMaterialInstanceDynamic::Create(C, Actor);
	Stars = NewObject<UInstancedStaticMeshComponent>(Actor);
	for (UStaticMeshComponent* M : TArray<UStaticMeshComponent*>{ Tail, Stars })
	{
		M->SetStaticMesh(Plane);
		M->SetMobility(EComponentMobility::Movable);
		M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		M->SetCastShadow(false);
		M->SetupAttachment(Root);
		M->SetBoundsScale(20.f);
	}
	Tail->SetMaterial(0, TailMID);
	Stars->SetMaterial(0, D);
	Tail->RegisterComponent();
	Stars->RegisterComponent();
	// Satır: Ad | sağ açıklık (saat) | dik açıklık (derece). Ad ekrana yazılmaz.
	Kept.Reset();
	TArray<FString> Lines;
	FFileHelper::LoadFileToStringArray(Lines, *(FPaths::ProjectContentDir() / TEXT("Data/Sky/dedication.txt")));
	for (const FString& L : Lines)
	{
		TArray<FString> P;
		if (L.StartsWith(TEXT("#")) || L.ParseIntoArray(P, TEXT("|")) < 3) { continue; }
		Kept.Add({ P[0].TrimStartAndEnd(), FRotator(FCString::Atod(*P[2]), FCString::Atod(*P[1]) * 15.0, 0.0).Vector() });
	}
	for (int32 i = 0; i < TestStars; ++i) { Kept.Add({ TEXT("test"), FRotator(24.0 + 7.0 * (i % 4), i * 47.0, 0.0).Vector() }); }
	for (const FStar& S : Kept)
	{
		// Yerden hep görünür olsun: ufkun altına düşen yıldız yukarı aynalanır.
		FVector V = S.Dir;
		V.Z = FMath::Max(FMath::Abs(V.Z), 0.22);
		V.Normalize();
		const double Size = SkyFar * 2.0 * FMath::Tan(FMath::DegreesToRadians(0.32)) * 0.01;
		Stars->AddInstance(FTransform(FRotationMatrix::MakeFromZX(-V, FVector::UpVector).ToQuat(), V * SkyFar, FVector(Size, Size, 1.0)));
	}
	Drawn = Kept.Num();
	TestBuilt = TestStars;
	return true;
}

void UA9SkyMarks::Clear()
{
	if (Actor) { Actor->Destroy(); }
	Actor = nullptr; Tail = nullptr; TailMID = nullptr; Stars = nullptr;
}

void UA9SkyMarks::Tick(float Dt)
{
	Super::Tick(Dt);
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	Look -= Dt;
	if (Look <= 0.f)
	{
		Look = 1.f;
		bOn = false;
		for (TActorIterator<AA9SurfaceAstronaut> It(GetWorld()); It; ++It) { bOn = It->IsActive(); break; }
		if (const UA9LivingMoonSubsystem* L = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>(); L && bOn) { Sun = L->SunDirection(); }
		if (!bOn) { Clear(); return; }
	}
	if (Actor && TestBuilt != TestStars) { Clear(); }
	if (!bOn || !PC || !PC->PlayerCameraManager || !Build()) { return; }
	const FVector Eye = PC->PlayerCameraManager->GetCameraLocation();
	Actor->SetActorLocation(Eye);
	float Bright = 0.f, TailDeg = 0.f;
	double SunDeg = 0.0;
	const double Day = CometDay();
	Comet(Day, Bright, TailDeg, SunDeg);
	// Güneşten ayrı, ufkun üstünde: güneşin azimutundan yana ve yukarı açılır. Kuyruk tam güneşin ters yönündedir.
	const FRotator S = Sun.Rotation();
	const double Way = FMath::DegreesToRadians(38.0 + 0.5 * FMath::Clamp(Day, -40.0, 80.0));
	const FVector Head = FRotator(FMath::Clamp(S.Pitch + SunDeg * FMath::Sin(Way), 14.0, 72.0), S.Yaw + SunDeg * FMath::Cos(Way), 0.0).Vector();
	const FVector Away = (Head * FVector::DotProduct(Head, Sun) - Sun).GetSafeNormal();
	const double Long = SkyFar * FMath::Tan(FMath::DegreesToRadians(static_cast<double>(TailDeg))), Wide = Long * 0.42;
	Tail->SetVisibility(Bright > 0.012f);
	// uv.x = 0 başta. Düzlem 100 cm; X ekseni kuyruk boyunca.
	Tail->SetWorldTransform(FTransform(FRotationMatrix::MakeFromXZ(Away, -Head).ToQuat(), Eye + Head * SkyFar + Away * Long * 0.42, FVector(Long * 0.01, Wide * 0.01, 1.0)));
	TailMID->SetScalarParameterValue(TEXT("Guc"), Bright);
}

FString UA9SkyMarks::DebugText() const
{
	float B = 0.f, T = 0.f;
	double S = 0.0;
	Comet(CometDay(), B, T, S);
	return FString::Printf(TEXT("durum: yüzey %d, kuyruklu gün %.0f parlaklık %.3f kuyruk %.0f derece güneşten %.0f derece, yıldız %d, çizim %d"), bOn, CometDay(), B, T, S, Drawn, Actor != nullptr);
}
