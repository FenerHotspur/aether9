#include "Florida/A9IceCream.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Passer.h"
#include "Florida/A9Recovery.h"
#include "Florida/A9Sky.h"
#include "Florida/A9Walker.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Ice, Log, All);

namespace A9Ice
{
	const TCHAR* const Home = TEXT("/Game/Florida/Ismaend/");
	const TCHAR* const Kinds[6] = { TEXT("Vanilya"), TEXT("Iki"), TEXT("Yumusak"), TEXT("Cubuk"), TEXT("Buz"), TEXT("Kap") };
	constexpr int32 Bites[6] = { 5, 5, 5, 4, 4, 5 }, Price[6] = { 10, 15, 10, 15, 5, 10 };      // fiyatlar 1969 için KABUL (Tools/a9_is_levha.py)
	constexpr int32 Crisp[6] = { 2, 3, 3, 9, 1, 9 };      // hangi ısırıktan sonra külah kıtırdar; buz baştan
	constexpr double RowAt[6] = { 0.1205, 0.2718, 0.4247, 0.5753, 0.7285, 0.8795 };
	constexpr float MeltSun = 150.f, MeltShade = 420.f;      // gerçekte güneşte birkaç dakika; oyunun saati 12 kat hızlıdır, ikisinin arası seçildi (KABUL)
	const FVector BoardAt(-140.0, 95.5, 152.0); constexpr double BoardW = 58.0, BoardH = 43.9;      // satış penceresinin önünde, sağ yanda
	constexpr int32 Ride = 5;
}

AA9Treat::AA9Treat()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostUpdateWork; Shape = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Dondurma")); RootComponent = Shape; Shape->SetMobility(EComponentMobility::Movable); Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision); Shape->SetCastShadow(false);
}
AA9Treat* AA9Treat::InHand(const UObject* C) { const UWorld* W = C ? C->GetWorld() : nullptr; if (W) { for (TActorIterator<AA9Treat> It(W); It; ++It) { if (!It->bLast) { return *It; } } } return nullptr; }
void AA9Treat::Hear(const TCHAR* N, float Volume, float Pitch) const
{
	USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%sSW_IS_%s_%d"), A9Ice::Home, N, FMath::RandRange(1, 3)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (UA9Ears* E = UA9Ears::Get(this); E && S) { E->Self(S, Volume, Pitch * FMath::FRandRange(0.95f, 1.05f)); } else if (!S) { UE_LOG(LogA9Ice, Error, TEXT("[A9] EKSIK SES: SW_IS_%s"), N); }
}
void AA9Treat::Show()
{
	const FString N = Kind == 0 && Melt >= 1.f && Stage >= 3 ? FString(TEXT("VanilyaErimis")) : FString::Printf(TEXT("%s%d"), A9Ice::Kinds[Kind], Stage);
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%sSM_IS_%s"), A9Ice::Home, *N), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9Ice, Error, TEXT("[A9] EKSIK MODEL: SM_IS_%s"), *N); return; } Shape->SetStaticMesh(M);
}
void AA9Treat::Give(int32 K)
{
	Kind = FMath::Clamp(K, 0, 5); Stage = 0; Melt = 0.f; Show();
	// Tutan el: çubuk için sıkı, külah ve kap için açık tutuş (Tools/blender/a9_tutan_el.py). Sıfırı çubuğun eksenindedir.
	const bool bThin = Kind == 3 || Kind == 4; const TCHAR* N = bThin ? TEXT("/Game/Florida/Bisiklet/SM_BK_Tut_Ince.SM_BK_Tut_Ince") : TEXT("/Game/Florida/Bisiklet/SM_BK_Tut_Kalin.SM_BK_Tut_Kalin");
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, N, nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9Ice, Error, TEXT("[A9] EKSIK MODEL: %s"), N); return; }
	if (!Hand) { Hand = NewObject<UStaticMeshComponent>(this); Hand->SetMobility(EComponentMobility::Movable); Hand->SetCollisionEnabled(ECollisionEnabled::NoCollision); Hand->SetCastShadow(false); Hand->SetupAttachment(Shape); Hand->RegisterComponent(); }
	Hand->SetStaticMesh(M); Hand->SetRelativeLocation(FVector(0.0, 0.0, bThin ? 3.0 : Kind == 5 ? 0.0 : 6.0)); Hand->SetRelativeScale3D(FVector(1.08));
}
void AA9Treat::Bite()
{
	if (Mouth >= 0.f || Up < 0.9f) { return; } Mouth = 0.f;
}
void AA9Treat::Tick(float Dt)
{
	Super::Tick(Dt); const AA9Walker* W = Cast<AA9Walker>(UGameplayStatics::GetPlayerPawn(this, 0)); const UCameraComponent* Eye = W ? W->FindComponentByClass<UCameraComponent>() : nullptr;
	if (!Eye) { SetActorHiddenInGame(true); return; } SetActorHiddenInGame(false); Sway += Dt; Up = FMath::FInterpConstantTo(Up, bLast ? 0.f : 1.f, Dt, 2.2f); if (bLast && Up <= 0.f) { Destroy(); return; }
	// Güneş: tepesine güneş vuruyorsa hızlı erir, gölgede ve evde yavaş.
	if ((SunIn -= Dt) <= 0.f) { SunIn = 1.5f; const AA9Sky* S = AA9Sky::Get(GetWorld()); FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Erime), false, W); bSun = S && S->Hour > 7.0 && S->Hour < 19.0 && !GetWorld()->LineTraceSingleByChannel(H, Eye->GetComponentLocation(), Eye->GetComponentLocation() + FVector(0, 0, 3000.0), ECC_Visibility, Q); }
	const float Was = Melt; Melt = FMath::Min(1.f, Melt + Dt / (bSun ? A9Ice::MeltSun : A9Ice::MeltShade));
	if (Was < 1.f && Melt >= 1.f && !bLast) { Stage = A9Ice::Bites[Kind] - 1; if (Kind == 0) { Show(); } else { Show(); } UE_LOG(LogA9Ice, Display, TEXT("[A9] ISMAEND %s eridi"), A9Ice::Kinds[Kind]); }
	double Near = 0.0;
	if (Mouth >= 0.f)
	{
		const float Old = Mouth; Mouth += Dt; Near = FMath::Sin(UE_DOUBLE_PI * FMath::Clamp(Mouth / 0.62f, 0.f, 1.f));
		if (Old < 0.31f && Mouth >= 0.31f)
		{
			const bool bCrisp = Kind == 4 || Stage >= A9Ice::Crisp[Kind]; Hear(bCrisp ? TEXT("Kitir") : TEXT("Isir"), bCrisp ? 0.55f : 0.45f, Kind == 4 ? 1.35f : 1.f); ++Stage; UE_LOG(LogA9Ice, Display, TEXT("[A9] ISMAEND isirik %d/%d %s"), Stage, A9Ice::Bites[Kind], A9Ice::Kinds[Kind]);
			if (Stage >= A9Ice::Bites[Kind]) { bLast = true; Up = 0.02f; } else { Show(); }
		}
		if (Mouth >= 0.62f) { Mouth = -1.f; }
	}
	// Sağ elde, göğüs hizasında; ısırırken ağza gelir. Yürürken gövdeyle hafif oynar.
	const double Speed = FMath::Min(W->GetVelocity().Size2D() / 300.0, 1.0), K = FMath::SmoothStep(0.0, 1.0, static_cast<double>(Up)); const FVector Rest(40.0, 13.5 + 0.5 * FMath::Sin(Sway * 4.4) * Speed, -21.5 + 0.7 * FMath::Abs(FMath::Sin(Sway * 4.4)) * Speed), Lips(27.0, 3.0, -16.5); const FVector L = FMath::Lerp(Rest, Lips, Near) + FVector(-6.0, 4.0, -26.0) * (1.0 - K);
	const FQuat Q = Eye->GetComponentQuat(); SetActorLocationAndRotation(Eye->GetComponentLocation() + Q.RotateVector(L), Q * FRotator(-14.0 - 12.0 * Near, -90.0, 6.0).Quaternion());
}

bool UA9IceCream::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer); if (!Super::ShouldCreateSubsystem(Outer) || !W || !W->IsGameWorld()) { return false; } const FString N = W->GetOutermost()->GetName(); return N.Contains(TEXT("Florida_3km"));
}
TStatId UA9IceCream::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9IceCream, STATGROUP_Tickables); }

void UA9IceCream::Load()
{
	bLoaded = true; FString T; TSharedPtr<FJsonObject> O; const FString F = FPaths::ProjectContentDir() / TEXT("Data/Florida/ismaend.json");
	if (!FFileHelper::LoadFileToString(T, *F) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), O) || !O) { UE_LOG(LogA9Ice, Error, TEXT("[A9] ISMAEND turu okunamadi: %s"), *F); return; }
	for (const TSharedPtr<FJsonValue>& A : O->GetArrayField(TEXT("araba")))
	{
		const TSharedPtr<FJsonObject> B = A->AsObject(); FA9IceVan& V = Van.AddDefaulted_GetRef(); V.Name = B->GetStringField(TEXT("ad")); const TArray<TSharedPtr<FJsonValue>>& H = B->GetArrayField(TEXT("saat")); V.From = H[0]->AsNumber(); V.To = H[1]->AsNumber();
		for (const TSharedPtr<FJsonValue>& L : B->GetArrayField(TEXT("bacak"))) { V.Stop.Add(L->AsObject()->GetStringField(TEXT("durak"))); TArray<FVector2D>& P = V.Leg.AddDefaulted_GetRef(); for (const TSharedPtr<FJsonValue>& X : L->AsObject()->GetArrayField(TEXT("yol"))) { const TArray<TSharedPtr<FJsonValue>>& C = X->AsArray(); P.Add(FVector2D(C[0]->AsNumber(), C[1]->AsNumber())); } }
	}
	UE_LOG(LogA9Ice, Display, TEXT("[A9] ISMAEND %d araba"), Van.Num());
}

void UA9IceCream::Dress(FA9IceVan& V)
{
	USceneComponent* On = V.Car->GetRootComponent(); V.Board = NewObject<UStaticMeshComponent>(V.Car); V.Board->SetMobility(EComponentMobility::Movable); V.Board->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"))); V.Board->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Florida/Ismaend/M_IS_Levha.M_IS_Levha"), nullptr, LOAD_NoWarn | LOAD_Quiet));
	V.Board->SetupAttachment(On); V.Board->SetRelativeLocationAndRotation(A9Ice::BoardAt, FRotator(0.0, 90.0, 0.0)); V.Board->SetRelativeScale3D(FVector(0.012, A9Ice::BoardW * 0.01, A9Ice::BoardH * 0.01)); V.Board->SetCollisionEnabled(ECollisionEnabled::NoCollision); V.Board->RegisterComponent();
	for (int32 k = 0; k < 6; ++k)
	{
		AA9Handy* H = V.Car->GetWorld()->SpawnActor<AA9Handy>(); if (!H) { continue; } H->Box->SetBoxExtent(FVector(A9Ice::BoardW * 0.5, 9.0, 3.2)); H->AttachToComponent(On, FAttachmentTransformRules::KeepRelativeTransform); H->SetActorRelativeLocation(A9Ice::BoardAt + FVector(0.0, 6.0, A9Ice::BoardH * (0.5 - A9Ice::RowAt[k])));
		H->Do = [this, k](AA9Handy* A) { Sell(k, A->GetActorLocation()); }; V.Row.Add(H);
	}
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Korna_4"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		V.Chime = NewObject<UAudioComponent>(V.Car); V.Chime->SetSound(S); V.Chime->bAutoActivate = false; V.Chime->bAllowSpatialization = true; V.Chime->bOverrideAttenuation = true; FSoundAttenuationSettings& A = V.Chime->AttenuationOverrides; A.bAttenuate = true; A.bSpatialize = true; A.AttenuationShapeExtents = FVector(500.f); A.FalloffDistance = 24000.f; A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.bAttenuateWithLPF = true; A.LPFRadiusMin = 3000.f; A.LPFRadiusMax = 24000.f;
		V.Chime->SetupAttachment(On); V.Chime->SetRelativeLocation(FVector(-120.0, 0.0, 250.0)); V.Chime->RegisterComponent();
	}
	else { UE_LOG(LogA9Ice, Error, TEXT("[A9] EKSIK SES: SW_DV_Korna_4")); }
}

void UA9IceCream::Sell(int32 Kind, const FVector& At)
{
	if (AA9Treat::InHand(this)) { return; }      // eli dolu
	const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0); if (!P) { return; } AA9Treat* T = GetWorld()->SpawnActor<AA9Treat>(P->GetActorLocation(), FRotator::ZeroRotator); if (!T) { return; } T->Give(Kind); ++Sold; Cents += A9Ice::Price[Kind];
	if (UA9Ears* E = UA9Ears::Get(this)) { if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%sSW_IS_Para_%d"), A9Ice::Home, FMath::RandRange(1, 3)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { E->Strike(S, At, 0.8f, FMath::FRandRange(0.96f, 1.05f), 0.f); } }
	UE_LOG(LogA9Ice, Display, TEXT("[A9] ISMAEND satti: %s %d sent, bugune kadar %d tane"), A9Ice::Kinds[Kind], A9Ice::Price[Kind], Sold);
}

void UA9IceCream::Tick(float Dt)
{
	Super::Tick(Dt); if (!bLoaded) { if (GetWorld()->GetTimeSeconds() > 6.f) { Load(); } return; }
	const AA9Sky* S = AA9Sky::Get(GetWorld()); const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0); if (!S || !P) { return; } const bool bRain = S->Cover > 0.85 || S->Raining() > 0.05f;      // Florida haritasında yağmur yok; bulut kapalıysa satış da yok
	for (FA9IceVan& V : Van)
	{
		const bool bWork = S->Hour >= V.From && S->Hour < V.To && !bRain;
		if (!V.Car)
		{
			if (!bWork || !V.Leg.IsValidIndex(V.At) || V.Leg[V.At].Num() < 2) { continue; }
			if (FVector2D::Distance(FVector2D(P->GetActorLocation()) * 0.01, V.Leg[V.At][0]) < 120.0) { V.At = (V.At + 1) % V.Leg.Num(); continue; }      // kimsenin gözü önünde belirmez
			V.Car = GetWorld()->SpawnActor<AA9Passer>(); if (!V.Car) { continue; } V.Car->Go(A9Ice::Ride, V.Leg[V.At], 34.0); Dress(V); V.bRoll = true; UE_LOG(LogA9Ice, Display, TEXT("[A9] ISMAEND %s yola cikti: %s"), *V.Name, *V.Stop[V.At]); continue;
		}
		const double Far = FVector::Dist(V.Car->GetActorLocation(), P->GetActorLocation()) * 0.01;
		if (!bWork && Far > 150.0) { for (AA9Handy* H : V.Row) { if (H) { H->Destroy(); } } V.Row.Reset(); V.Car->Destroy(); V.Car = nullptr; V.Board = nullptr; V.Chime = nullptr; V.bRoll = false; UE_LOG(LogA9Ice, Display, TEXT("[A9] ISMAEND %s eve gitti"), *V.Name); continue; }
		if (V.Chime && (V.ChimeIn -= Dt) <= 0.f) { V.ChimeIn = V.bRoll ? 34.f : 26.f; if (Far < 260.0 && !V.Chime->IsPlaying()) { V.Chime->SetVolumeMultiplier(V.bRoll ? 0.55f : 0.42f); V.Chime->Play(); } }
		if (V.bRoll) { if (V.Car->Done()) { V.bRoll = false; V.At = (V.At + 1) % V.Leg.Num(); V.Wait = 80.f; V.ChimeIn = 2.f; UE_LOG(LogA9Ice, Display, TEXT("[A9] ISMAEND %s durakta: %s"), *V.Name, *V.Stop[V.At]); } continue; }
		V.Wait -= Dt; if (Far < 9.0) { V.Wait = FMath::Max(V.Wait, 14.f); }      // müşterisi varken gitmez
		if (V.Wait <= 0.f && (!V.Chime || !V.Chime->IsPlaying())) { V.Car->Go(A9Ice::Ride, V.Leg[V.At], 34.0); V.bRoll = true; V.ChimeIn = 8.f; }
	}
}

FVector UA9IceCream::Test(int32 i)
{
	if (!bLoaded) { Load(); } if (!Van.IsValidIndex(i) || !Van[i].Leg.Num()) { return FVector::ZeroVector; } FA9IceVan& V = Van[i]; const TArray<FVector2D>& L = V.Leg[V.Leg.Num() - 1]; TArray<FVector2D> Short; const FVector2D E = L.Last(), D = (E - L[L.Num() - 2]).GetSafeNormal(); Short.Add(E - D * 45.0); Short.Add(E);
	if (!V.Car) { V.Car = GetWorld()->SpawnActor<AA9Passer>(); if (!V.Car) { return FVector::ZeroVector; } V.Car->Go(A9Ice::Ride, Short, 30.0); Dress(V); } else { V.Car->Go(A9Ice::Ride, Short, 30.0); } V.At = V.Leg.Num() - 1; V.bRoll = true; V.ChimeIn = 1.f; return FVector(E.X, E.Y, FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)));
}

FString UA9IceCream::Report() const
{
	FString T = FString::Printf(TEXT("ISMAEND satilan %d, %d sent"), Sold, Cents); for (const FA9IceVan& V : Van) { T += FString::Printf(TEXT(" | %s "), *V.Name); if (V.Car) { const FVector A = V.Car->GetActorLocation() * 0.01; T += FString::Printf(TEXT("%.1f %.1f z %.2f yon %.0f %s %s"), A.X, A.Y, A.Z, V.Car->GetActorRotation().Yaw, V.bRoll ? TEXT("yolda") : TEXT("durakta"), *V.Stop[V.At]); } else { T += TEXT("evde"); } }
	if (const AA9Treat* C = AA9Treat::InHand(this)) { T += FString::Printf(TEXT(" | elde %s, %d isirik, erime %.2f"), A9Ice::Kinds[C->Kind], C->Stage, C->Melt); } return T;
}

// a9.Ismaend durum | getir <araba 0-2>
static FAutoConsoleCommandWithWorldAndArgs GA9Ice(TEXT("a9.Ismaend"), TEXT("Dondurma arabalari: durum | getir <0-2>"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	UA9IceCream* I = W ? W->GetSubsystem<UA9IceCream>() : nullptr; if (!I) { UE_LOG(LogA9Ice, Warning, TEXT("[A9] ISMAEND bu haritada yok")); return; }
	if (A.Num() > 1 && A[0] == TEXT("getir")) { const FVector T = I->Test(FCString::Atoi(*A[1])); UE_LOG(LogA9Ice, Display, TEXT("[A9] ISMAEND durak %.1f %.1f yon %.0f"), T.X, T.Y, T.Z); }
	if (A.Num() > 1 && A[0] == TEXT("yanina"))      // sınama: levhanın önüne geçip k. satıra bakar
	{
		AA9Passer* Close = nullptr; const APawn* Me = UGameplayStatics::GetPlayerPawn(W, 0);      // duran ve en yakın araba
		for (TActorIterator<AA9Passer> It(W); It; ++It) { TArray<AActor*> C; It->GetAttachedActors(C); if (It->Done() && Me && C.IsValidIndex(FCString::Atoi(*A[1])) && (!Close || It->GetDistanceTo(Me) < Close->GetDistanceTo(Me))) { Close = *It; } }
		for (TActorIterator<AA9Passer> It(W); It; ++It) { if (*It != Close) { continue; } TArray<AActor*> C; It->GetAttachedActors(C); const int32 k = FCString::Atoi(*A[1]); if (!C.IsValidIndex(k)) { continue; } APawn* P = UGameplayStatics::GetPlayerPawn(W, 0); APlayerController* PC = W->GetFirstPlayerController(); if (!P || !PC) { return; } const FVector R = It->GetActorRightVector(); FVector To = C[k]->GetActorLocation() + R * 95.0; To.Z = It->GetActorLocation().Z + 100.0; P->SetActorLocation(To, false, nullptr, ETeleportType::TeleportPhysics); PC->SetControlRotation((C[k]->GetActorLocation() - (To + FVector(0, 0, 76.0))).Rotation()); break; }
	}
	UE_LOG(LogA9Ice, Display, TEXT("[A9] %s"), *I->Report());
}));
