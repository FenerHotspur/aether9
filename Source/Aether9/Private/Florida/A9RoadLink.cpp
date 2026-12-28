#include "Florida/A9RoadLink.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Core/A9Crossing.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Car.h"
#include "Florida/A9MotorPool08.h"
#include "Florida/A9PlantField.h"
#include "Florida/A9Sky.h"
#include "Florida/A9TwoWheel.h"
#include "Florida/A9Walker.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "UObject/Package.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Link, Log, All);

namespace A9Link
{
	const TCHAR* const NewMap = TEXT("/Game/Florida/Maps/L_A9_Florida");
	const TCHAR* const OldMap = TEXT("/Game/Florida/EskiSehir/Harita/L_A9_FL_EskiSehir");
	// Yolun haritadan çıktığı nokta ve dışarı bakan yönü, metre. Yeni: A1A'nın güney ucu (yollar.json, A1A_guneybati). Eski: ana caddenin kuzey ucu.
	struct FEnd { FVector2D Edge, Out; double Half; };
	const FEnd New = { FVector2D(-300.0, 516.0), FVector2D(0.5617, 0.8273), 4.2 }, Old = { FVector2D(47.25, -1306.0), FVector2D(0.0, -1.0), 4.6 };
	constexpr double Gate = 34.0, Preload = 420.0, Arrive = 62.0, Grove = 250.0;      // kapı, belleğe alma, varış yeri (kenardan içeri), meşelik boyu
	const FEnd& End(bool bOld) { return bOld ? Old : New; }
}

bool UA9RoadLink::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer); const FString N = W ? W->GetOutermost()->GetName() : FString();
	return W && W->IsGameWorld() && (N.Contains(TEXT("L_A9_Florida")) || N.Contains(TEXT("L_A9_FL_EskiSehir"))) && Super::ShouldCreateSubsystem(Outer);
}

TStatId UA9RoadLink::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9RoadLink, STATGROUP_Tickables); }

/** Yolun üstünde, haritanın kenarından Back metre içeride, yolun ortasından Side metre sağda (dışarı bakarken). */
FVector UA9RoadLink::OnRoad(double Back, double Side) const
{
	const A9Link::FEnd& E = A9Link::End(bOld); const FVector2D P = E.Edge - E.Out * Back + FVector2D(-E.Out.Y, E.Out.X) * Side;
	return FVector(P.X, P.Y, 0.0) * 100.0;
}

void UA9RoadLink::OnWorldBeginPlay(UWorld& W)
{
	Super::OnWorldBeginPlay(W);
	bOld = W.GetOutermost()->GetName().Contains(TEXT("EskiSehir")); Born = FPlatformTime::Seconds();
}

/** İki yanda canlı meşe: dallar yolun üstünde kavuşur, haritanın kenarı görünmez. Yerler rastgele değil: iki sıra, 9-12 m aralık, gövde yoldan 3-5 m uzakta. */
void UA9RoadLink::Trees()
{
	TArray<UStaticMesh*, TInlineAllocator<2>> Kind;
	for (TActorIterator<AA9PlantField> It(GetWorld()); It; ++It)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> Parts(*It);
		for (UInstancedStaticMeshComponent* C : Parts) { UStaticMesh* M = C->GetStaticMesh(); if (M && M->GetName().Contains(TEXT("Mese"))) { Kind.AddUnique(M); } }
	}
	if (!Kind.Num()) { UE_LOG(LogA9Link, Warning, TEXT("[A9] YOL BAGI: mese modeli yok")); Oaks = -1; return; }
	const A9Link::FEnd& E = A9Link::End(bOld); FRandomStream Seed(1969); TArray<FTransform> At[2];
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Mese), false);
	for (int32 s = 0; s < 2; ++s)
	{
		for (double B = 4.0 + 5.0 * s; B < A9Link::Grove; B += Seed.FRandRange(9.0, 12.0))
		{
			const FVector P = OnRoad(B, (s ? 1.0 : -1.0) * (E.Half + Seed.FRandRange(3.0, 5.0))); FHitResult H;
			if (!GetWorld()->LineTraceSingleByChannel(H, P + FVector(0, 0, 4000), P - FVector(0, 0, 4000), ECC_Visibility, Q) || H.GetComponent()->IsA<UStaticMeshComponent>()) { continue; }      // yalnız toprağa: direk, çit, yol üstüne ağaç dikilmez
			At[Seed.RandHelper(Kind.Num())].Add(FTransform(FRotator(0.0, Seed.FRandRange(0.0, 360.0), 0.0), H.ImpactPoint - FVector(0, 0, 14), FVector(Seed.FRandRange(0.86, 1.06))));
		}
	}
	AActor* Holder = GetWorld()->SpawnActor<AActor>();
	for (int32 k = 0; k < Kind.Num(); ++k)
	{
		UHierarchicalInstancedStaticMeshComponent* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(Holder);
		C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(Kind[k]); C->SetCollisionProfileName(TEXT("BlockAll")); C->bReceivesDecals = false; C->SetCullDistances(30000, 34000); C->RegisterComponent(); C->AddInstances(At[k], false, true); Oaks += At[k].Num();
	}
	UE_LOG(LogA9Link, Display, TEXT("[A9] YOL BAGI: %d mese, %s"), Oaks, bOld ? TEXT("eski sehrin kuzey yolu") : TEXT("A1A guney"));
}

void UA9RoadLink::Go(APawn* P)
{
	UA9Crossing* X = UA9Crossing::Get(GetWorld()); if (!X) { return; }
	const A9Link::FEnd& E = A9Link::End(bOld); FA9Ride R; R.bOn = true;
	const FVector2D Off = FVector2D(P->GetActorLocation()) * 0.01 - E.Edge;
	R.Side = FMath::Clamp(FVector2D::DotProduct(Off, FVector2D(-E.Out.Y, E.Out.X)), -E.Half + 1.2, E.Half - 1.2);
	R.Pace = P->GetVelocity().Size2D() * 0.01;
	if (const AA9Car* C = Cast<AA9Car>(P)) { R.Kind = 1; R.Which = C->Ride; R.Class = C->GetClass(); }
	else if (const AA9TwoWheel* T = Cast<AA9TwoWheel>(P)) { R.Kind = 2; R.Which = T->bMotor ? 1 : 0; R.Class = T->GetClass(); }
	if (const AA9Sky* S = AA9Sky::Get(GetWorld())) { R.Hour = S->Hour; R.Year = S->Year; R.Month = S->Month; R.Day = S->Day; }
	R.Left = FPlatformTime::Seconds();
	UE_LOG(LogA9Link, Display, TEXT("[A9] YOL BAGI: cikis, tur %d no %d hiz %.1f m/s yan %.1f saat %.2f, bellekte %d"), R.Kind, R.Which, R.Pace, R.Side, R.Hour, bLoaded ? 1 : 0);
	bGone = X->ByRoad(bOld ? A9Link::NewMap : A9Link::OldMap, R);
}

bool UA9RoadLink::Land(float Dt)
{
	UA9Crossing* X = UA9Crossing::Get(GetWorld()); if (!X || !X->Ride.bOn) { return false; }
	APlayerController* PC = GetWorld()->GetFirstPlayerController(); AA9Walker* W = PC ? Cast<AA9Walker>(PC->GetPawn()) : nullptr;
	const AA9FloridaMode* Mode = GetWorld()->GetAuthGameMode<AA9FloridaMode>(); if (!W || !Mode || !Mode->Settled()) { return true; }
	const FA9Ride R = X->Ride; const A9Link::FEnd& E = A9Link::End(bOld);
	FVector To = OnRoad(A9Link::Arrive, -R.Side); const FRotator Face(0.0, FMath::RadiansToDegrees(FMath::Atan2(-E.Out.Y, -E.Out.X)), 0.0);
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Varis2), false, W); FHitResult H;
	if (!GetWorld()->LineTraceSingleByChannel(H, To + FVector(0, 0, 3000), To - FVector(0, 0, 4000), ECC_Visibility, Q) && FPlatformTime::Seconds() - Born < 20.0)
	{
		W->GetCharacterMovement()->DisableMovement(); W->SetActorLocation(To + FVector(0, 0, 300), false, nullptr, ETeleportType::TeleportPhysics); PC->SetControlRotation(Face); return true;      // zemin yüklenene kadar beklenir
	}
	To.Z = H.ImpactPoint.Z; X->Ride = FA9Ride(); X->Coming = nullptr;
	if (AA9Sky* S = AA9Sky::Get(GetWorld())) { S->Year = R.Year; S->Month = R.Month; S->Day = R.Day; S->Hour = R.Hour; S->Pass(0.0); }
	W->SetActorLocation(To + FVector(0, 0, 100), false, nullptr, ETeleportType::TeleportPhysics); W->GetCharacterMovement()->SetMovementMode(MOVE_Walking); PC->SetControlRotation(Face);
	if (R.Kind == 1)
	{
		AA9Car* C = nullptr; for (TActorIterator<AA9Car> It(GetWorld()); It; ++It) { if (It->GetClass() == R.Class && It->Ride == R.Which) { C = *It; break; } }
		if (!C) { const FTransform T(Face, To + FVector(0, 0, 120)); C = GetWorld()->SpawnActorDeferred<AA9Car>(R.Class.Get(), T, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn); C->Ride = R.Which; UGameplayStatics::FinishSpawningActor(C, T); }
		C->Arrive(W, To, Face, R.Pace);
	}
	else if (R.Kind == 2)
	{
		AA9TwoWheel* T = nullptr; for (TActorIterator<AA9TwoWheel> It(GetWorld()); It; ++It) { if (It->bMotor == (R.Which == 1)) { T = *It; break; } }
		const FTransform At(Face, To);
		if (!T) { T = GetWorld()->SpawnActorDeferred<AA9TwoWheel>(R.Class.Get(), At, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn); T->bMotor = R.Which == 1; UGameplayStatics::FinishSpawningActor(T, At); }
		T->Arrive(W, At, R.Pace);
	}
	UE_LOG(LogA9Link, Display, TEXT("[A9] YOL BAGI: varis, gecis %.2f sn, haritanin acilisindan %.2f sn sonra"), FPlatformTime::Seconds() - R.Left, FPlatformTime::Seconds() - Born);
	return false;
}

void UA9RoadLink::Tick(float Dt)
{
	Super::Tick(Dt);
	if (bGone || Land(Dt)) { return; }
	if (Oaks == 0 && FPlatformTime::Seconds() - Born > 0.5) { Trees(); }
	APawn* P = UGameplayStatics::GetPlayerPawn(this, 0); if (!P) { return; }
	const A9Link::FEnd& E = A9Link::End(bOld); const FVector2D Off = E.Edge - FVector2D(P->GetActorLocation()) * 0.01;
	const double Left = FVector2D::DotProduct(Off, E.Out), Side = FMath::Abs(FVector2D::DotProduct(Off, FVector2D(-E.Out.Y, E.Out.X))), Toward = FVector2D::DotProduct(FVector2D(P->GetVelocity()) * 0.01, E.Out);
	if (!bAsked && Left < A9Link::Preload && Side < 160.0 && Toward > 0.5)
	{
		bAsked = true; Asked = FPlatformTime::Seconds();
		const TCHAR* const To = bOld ? A9Link::NewMap : A9Link::OldMap; UWorld::WorldTypePreLoadMap.FindOrAdd(FName(To)) = GetWorld()->WorldType;
		LoadPackageAsync(To, FLoadPackageAsyncDelegate::CreateWeakLambda(this, [this](const FName& N, UPackage* Pack, EAsyncLoadingResult::Type Result)
		{
			bLoaded = Result == EAsyncLoadingResult::Succeeded; if (UA9Crossing* X = UA9Crossing::Get(GetWorld())) { X->Coming = Pack ? UWorld::FindWorldInPackage(Pack) : nullptr; }
			UE_LOG(LogA9Link, Display, TEXT("[A9] YOL BAGI: %s bellege alindi %d, %.1f sn"), *N.ToString(), bLoaded ? 1 : 0, FPlatformTime::Seconds() - Asked);
		}));
	}
	if (Left < A9Link::Gate && Side < 14.0 && Toward > 0.5) { Go(P); }
}

FString UA9RoadLink::State() const { return FString::Printf(TEXT("YOL BAGI %s, %d mese, istendi %d, bellekte %d"), bOld ? TEXT("eski") : TEXT("yeni"), Oaks, bAsked ? 1 : 0, bLoaded ? 1 : 0); }

static FAutoConsoleCommandWithWorldAndArgs GA9Link(TEXT("a9.YolBagi"), TEXT("Iki sehri baglayan yolun durumu"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* W)
{
	if (const UA9RoadLink* L = W ? W->GetSubsystem<UA9RoadLink>() : nullptr) { UE_LOG(LogA9Link, Display, TEXT("[A9] %s"), *L->State()); }
}));
