#include "Florida/A9Rounds.h"

#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Ears.h"
#include "Florida/A9House.h"
#include "Florida/A9Mailbox.h"
#include "Florida/A9Paper.h"
#include "Florida/A9Sky.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Rounds, Log, All);

namespace A9RoundsAt { constexpr double Hour = 5.75; }

bool UA9Rounds::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer); return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld() && W->GetOutermost()->GetName().Contains(TEXT("Florida"));
}
TStatId UA9Rounds::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9Rounds, STATGROUP_Tickables); }

bool UA9Rounds::Porch(const AA9House* H, FTransform& Out) const
{
	const int32 i = H->Find(TEXT("KapiOn")); if (i == INDEX_NONE) { return false; }
	const FTransform T = H->GetActorTransform(); const FVector Hinge = H->Parts[i].At; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Gazete), true); if (const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0)) { Q.AddIgnoredActor(P); }
	// Kapının çevresinde halka halka aranır: odaların dışında kalan, eşikle aynı yükseklikte, üstü boş ilk döşeme.
	for (double R = 90.0; R <= 200.0; R += 15.0) { for (int32 k = 0; k < 24; ++k)
	{
		const double A = UE_DOUBLE_TWO_PI * k / 24.0; const FVector L(Hinge.X + R * FMath::Cos(A), Hinge.Y + R * FMath::Sin(A), 60.0), P = T.TransformPosition(L); if (H->RoomAt(P) >= 0) { continue; }
		FHitResult D; if (!GetWorld()->LineTraceSingleByChannel(D, P, P - FVector(0, 0, 140.0), ECC_Visibility, Q) || D.ImpactNormal.Z < 0.98) { continue; }
		const double Z = T.InverseTransformPosition(D.ImpactPoint).Z; if (Z < -32.0 || Z > 6.0) { continue; }
		if (GetWorld()->OverlapBlockingTestByChannel(D.ImpactPoint + FVector(0, 0, 32.0), FQuat::Identity, ECC_Visibility, FCollisionShape::MakeBox(FVector(24.0, 24.0, 26.0)), Q)) { continue; }
		const FVector In = T.TransformPosition(FVector(Hinge.X, Hinge.Y, 0.0)) - D.ImpactPoint;      // kâğıdın başı kapıya bakmaz: evden çıkan onu düz okur
		Out = FTransform(FRotator(90.0, FMath::RadiansToDegrees(FMath::Atan2(In.Y, In.X)) + 11.0, 0.0), D.ImpactPoint + FVector(0, 0, 0.5)); return true;
	} }
	return false;
}

bool UA9Rounds::Seen(const FVector& At) const
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager) { return false; }
	const FVector E = PC->PlayerCameraManager->GetCameraLocation(), D = At - E; if (D.Size() < 350.0) { return true; } if (D.Size() > 9000.0 || FVector::DotProduct(D.GetSafeNormal(), PC->PlayerCameraManager->GetCameraRotation().Vector()) < 0.35) { return false; }
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9GazeteGor), true, PC->GetPawn()); return !GetWorld()->LineTraceSingleByChannel(H, E, At + FVector(0, 0, 12.0), ECC_Visibility, Q);
}

/** Oyuncunun evinin posta kutusu: bordürün arkasında, ağzı sokağa bakar. Yalnız 3 km'lik haritada: eski kutu orada sokak parçasından çıkarıldı (Tools/a9_pk_sokak.py). Yer ölçülür. */
void UA9Rounds::Box()
{
	UWorld* W = GetWorld(); if (!W->GetOutermost()->GetName().Contains(TEXT("3km"))) { bBox = true; return; }
	const AA9House* H = nullptr; for (TActorIterator<AA9House> It(W); It; ++It) { if (It->Place == TEXT("Ev") && It->Find(TEXT("Uyku")) != INDEX_NONE) { H = *It; break; } } if (!H) { return; }
	const FTransform T = H->GetActorTransform(); const FVector P = T.TransformPosition(FVector(335.0, 878.0, 160.0)); FHitResult D; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9KutuYer), true); if (const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0)) { Q.AddIgnoredActor(Me); }
	if (!W->LineTraceSingleByChannel(D, P, P - FVector(0, 0, 320.0), ECC_Visibility, Q) || D.ImpactNormal.Z < 0.95) { return; }      // sokak henüz yüklenmedi
	const FTransform At(FRotator(0.0, T.Rotator().Yaw + 90.0, 0.0), D.ImpactPoint + T.TransformVectorNoScale(FVector(0.0, 24.0, 0.0)) + FVector(0, 0, 104.0));
	if (AA9Mailbox* B = W->SpawnActorDeferred<AA9Mailbox>(AA9Mailbox::StaticClass(), At)) { B->Whose = TEXT("Ev"); B->bStake = true; B->FinishSpawning(At); bBox = true; UE_LOG(LogA9Rounds, Display, TEXT("[A9] POSTA kutusu evin onunde: %.2f %.2f, yer %.2f"), At.GetLocation().X * 0.01, At.GetLocation().Y * 0.01, D.ImpactPoint.Z * 0.01); }
}

void UA9Rounds::Tick(float Dt)
{
	Super::Tick(Dt); if ((LookIn -= Dt) > 0.f) { return; } LookIn = 2.f;
	const UWorld* W = GetWorld(); if (!bBox) { Box(); } const AA9Sky* S = AA9Sky::Get(W); if (!S || S->Hour < A9RoundsAt::Hour) { return; }
	const int32 Day = S->Year * 372 + S->Month * 31 + S->Day; if (Day == Last) { return; }
	if (S->Year != 1969 || S->Month != 7) { Last = Day; return; }
	UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Florida/Gazete/M_GZ_%d.M_GZ_%d"), S->Day, S->Day), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { Last = Day; UE_LOG(LogA9Rounds, Display, TEXT("[A9] GAZETE: %d temmuz sayisi yazilmadi, bugun gazete yok"), S->Day); return; }
	const AA9House* H = nullptr; for (TActorIterator<AA9House> It(W); It; ++It) { if (It->Place == TEXT("Ev") && It->Find(TEXT("Uyku")) != INDEX_NONE) { H = *It; break; } } if (!H) { return; }
	FTransform At; if (!Porch(H, At)) { if (++Lost == 15) { UE_LOG(LogA9Rounds, Error, TEXT("[A9] GAZETE: kapinin onunde duz yer bulunamadi")); } return; }      // ev henüz yüklenmemiş olabilir
	if (Seen(At.GetLocation())) { return; }
	if (Old.IsValid()) { Old->Destroy(); } Old = Now; if (Old.IsValid()) { Old->AddActorWorldOffset(FVector(0, 0, -0.2)); At.AddToTranslation(At.GetRotation().RotateVector(FVector(0.35, 19.0, 6.0))); }      // alınmayan gazetenin üstüne yenisi biraz kaymış düşer
	const FVector2D Size(29.0, 41.4); At.SetScale3D(FVector(0.004, Size.X * 0.01, Size.Y * 0.01));
	AA9Paper* P = GetWorld()->SpawnActorDeferred<AA9Paper>(AA9Paper::StaticClass(), At); if (!P) { return; } P->Size = Size; P->Face = M; P->FinishSpawning(At); Now = P; Last = Day;
	// Harita açılırken gelen gazete zaten oradaydı; yalnız oyun sürerken düşen duyulur.
	if (!bFresh || W->GetTimeSeconds() > 60.f) { if (UA9Ears* E = UA9Ears::Get(this)) { if (USoundBase* K = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Florida/Gazete/SW_GZ_Dus_%d"), FMath::RandRange(1, 3)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { E->Strike(K, At.GetLocation(), 0.9f, FMath::FRandRange(0.96f, 1.04f), 0.1f); } else { UE_LOG(LogA9Rounds, Error, TEXT("[A9] EKSIK SES: SW_GZ_Dus")); } } }
	bFresh = false; UE_LOG(LogA9Rounds, Display, TEXT("[A9] GAZETE: %d temmuz sayisi sundurmada, %.2f %.2f z %.2f, saat %.2f"), S->Day, At.GetLocation().X * 0.01, At.GetLocation().Y * 0.01, At.GetLocation().Z * 0.01, S->Hour);
}

FString UA9Rounds::Report() const { return FString::Printf(TEXT("GAZETE bugunku %d, dunku %d%s"), Now.IsValid() ? 1 : 0, Old.IsValid() ? 1 : 0, Now.IsValid() ? *FString::Printf(TEXT(", yer %.2f %.2f %.2f"), Now->GetActorLocation().X * 0.01, Now->GetActorLocation().Y * 0.01, Now->GetActorLocation().Z * 0.01) : TEXT("")); }

static FAutoConsoleCommandWithWorldAndArgs GA9Rounds(TEXT("a9.Gazete"), TEXT("Gunun gazetesi: a9.Gazete durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	const UA9Rounds* R = W ? W->GetSubsystem<UA9Rounds>() : nullptr; UE_LOG(LogA9Rounds, Display, TEXT("[A9] %s"), R ? *R->Report() : TEXT("GAZETE bu haritada yok"));
}));
