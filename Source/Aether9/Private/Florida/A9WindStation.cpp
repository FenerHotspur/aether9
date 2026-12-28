// A9WindStation.cpp : bkz. A9WindStation.h
#include "Florida/A9WindStation.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Sky.h"
#include "Florida/A9Walker.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Meteo, Log, All);

namespace A9Meteo
{
	constexpr double Own = 30.0, Want = 125.0, Every = 20.0, Assumed = 180.0 / 60.0;      // gram, gram, sn, m/sn. Gerçek ölçümde okuma dakikada birdir; oyunda 20 sn'de bir (KISALTMA)
	const FVector Nozzle(-73.0, 53.0, 108.0), Pivot(0.0, 0.0, 153.5);
	/** Pilot balonun yükselme hızı (m/sn): V = 72 (L^3 / (L + W)^2)^0,208 m/dk; L serbest kaldırma, W balonun ağırlığı, gram. */
	double Climb(double L) { return L < 5.0 ? 0.0 : 72.0 * FMath::Pow(L * L * L / FMath::Square(L + Own), 0.208) / 60.0; }
	/** Kaldırmadan yarıçap: helyumun net kaldırması yaklaşık 1,03 kg/m3. */
	double Radius(double L) { return FMath::Pow(3.0 * FMath::Max(L + Own, 4.0) / (4.0 * UE_DOUBLE_PI * 1030.0), 1.0 / 3.0); }
}

AA9WindStation::AA9WindStation() { PrimaryActorTick.bCanEverTick = true; Root = CreateDefaultSubobject<USceneComponent>(TEXT("Kok")); RootComponent = Root; }

void AA9WindStation::BeginPlay()
{
	Super::BeginPlay();
	auto Put = [this](const TCHAR* N, USceneComponent* On, const FVector& At)
	{
		const FString Q = FString(TEXT("SM_MT_")) + N; UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(TEXT("/Game/Florida/AgirKurtarma/")) + Q + TEXT(".") + Q), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9Meteo, Error, TEXT("[A9] EKSIK MODEL: %s"), *Q); }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(On); C->SetRelativeLocation(At); C->SetCustomPrimitiveDataFloat(0, 150.f); C->RegisterComponent(); Part.Add(N, C); return C;
	};
	Put(TEXT("Ayak"), Root, FVector::ZeroVector); Put(TEXT("Tabla"), Root, FVector::ZeroVector); UStaticMeshComponent* G = Put(TEXT("Govde"), Root, FVector::ZeroVector); Put(TEXT("Durbun"), G, A9Meteo::Pivot);
	Put(TEXT("Tup"), Root, FVector(-115, -75, 0)); Put(TEXT("Cark"), Root, FVector(-115, -75, 167)); Put(TEXT("Ibre"), Root, FVector(-102.1, -75, 155)); Put(TEXT("Masa"), Root, FVector(-95, 75, 0)); Put(TEXT("Balon"), Root, FVector(-68, -53, 105)); Part[TEXT("Balon")]->SetUsingAbsoluteScale(true);
}

FVector AA9WindStation::Spot(int32 W) const { return GetActorTransform().TransformPosition(W == 0 ? FVector(-115, -75, 162) : W == 1 ? FVector(-68, -53, 118) : FVector(-6, 0, 150)); }
FVector AA9WindStation::Stand() const { return GetActorTransform().TransformPosition(FVector(-175.0, 10.0, 0.0)); }

void AA9WindStation::Say(const TCHAR* N, const FVector& At, float Level, float Pitch) const { const FString Q = FString::Printf(TEXT("SW_AK_%s_%d"), N, FMath::RandRange(1, 3)); if (USoundWave* S = LoadObject<USoundWave>(nullptr, *(FString(TEXT("/Game/Florida/AgirKurtarma/Ses/")) + Q + TEXT(".") + Q), nullptr, LOAD_NoWarn | LOAD_Quiet)) { if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, At, Level, Pitch); } } else { UE_LOG(LogA9Meteo, Warning, TEXT("[A9] EKSIK SES %s"), *Q); } }

/** Yükseklikle rüzgâr: yerdeki rüzgârın üs yasası (0,14) ve tırmandıkça sağa dönüşü (300 m'de 14 derece). Yer rüzgârı oyunun tek göğünden gelir. */
FVector AA9WindStation::Wind(double H) const
{
	const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const FVector2D A = Sky ? Sky->WindTo() : FVector2D(2.0, 0.0); const double K = FMath::Pow(FMath::Clamp(H, 2.0, 600.0) / 10.0, 0.14); return FVector(A * K, 0.0).RotateAngleAxis(FMath::Min(H / 300.0, 2.0) * 14.0, FVector::UpVector);
}

void AA9WindStation::Valve()
{
	if (State > 2) { return; } bOpen = !bOpen; Say(TEXT("Vana"), Spot(0), 0.7f, bOpen ? 1.f : 0.9f); if (State == 0) { State = 1; } if (!bOpen && Lift > 40.0) { State = 2; UE_LOG(LogA9Meteo, Display, TEXT("[A9] BALON doldu: kaldirma %.0f g (dogru %.0f), yukselme %.2f m/sn"), Lift, A9Meteo::Want, A9Meteo::Climb(Lift)); }
}

bool AA9WindStation::Release()
{
	if (State != 2) { return false; } State = 3; Clock = 0.0; Rung = 0; Good = 0; Real.Reset(); Seen.Reset(); Up = Part[TEXT("Balon")]->GetComponentLocation() * 0.01; WasMark = Up; Part[TEXT("Balon")]->SetUsingAbsoluteLocation(true); Part[TEXT("Balon")]->SetUsingAbsoluteRotation(true); Say(TEXT("Birak"), Spot(1), 0.7f); UE_LOG(LogA9Meteo, Display, TEXT("[A9] BALON gitti")); return true;
}

void AA9WindStation::Look(bool bOn)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController(); ACharacter* W = PC ? Cast<ACharacter>(PC->GetPawn()) : nullptr; if (!PC || !W || bOn == bEye) { return; } bEye = bOn;
	PC->ResetIgnoreLookInput(); if (bOn) { PC->SetIgnoreLookInput(true); }      // mercekteyken baş dönmez: göz ayrılınca oyuncu yine açıölçere bakıyor olur, aynı düğme çalışır
	if (!bOn) { PC->SetViewTargetWithBlend(W, 0.18f); W->GetCharacterMovement()->SetMovementMode(MOVE_Walking); return; }
	if (!Glass)
	{
		Glass = GetWorld()->SpawnActor<ACameraActor>(); if (!Glass) { bEye = false; return; } UCameraComponent* C = Glass->GetCameraComponent(); C->SetConstraintAspectRatio(false); C->SetFieldOfView(7.f); if (const UCameraComponent* Own_ = W->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Own_->PostProcessSettings; } C->PostProcessSettings.bOverride_VignetteIntensity = true; C->PostProcessSettings.VignetteIntensity = 1.6f; C->PostProcessSettings.bOverride_DepthOfFieldFocalDistance = true; C->PostProcessSettings.DepthOfFieldFocalDistance = 0.f;
		UStaticMesh* Box = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")); UMaterialInterface* Ink = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Florida/AgirKurtarma/Malzeme/M_AK_VhKoyu.M_AK_VhKoyu"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		for (int32 i = 0; i < 6; ++i)      // mercekteki örümcek ağı teli: ortada açık haç ve iki aralık çizgisi
		{
			UStaticMeshComponent* L = NewObject<UStaticMeshComponent>(Glass); L->SetMobility(EComponentMobility::Movable); L->SetStaticMesh(Box); if (Ink) { L->SetMaterial(0, Ink); } L->SetCollisionEnabled(ECollisionEnabled::NoCollision); L->SetCastShadow(false); L->SetupAttachment(C);
			const double S = i % 2 ? 1.0 : -1.0; L->SetRelativeLocation(i < 2 ? FVector(100, S * 3.6, 0) : i < 4 ? FVector(100, 0, S * 3.6) : FVector(100, 0, S * 1.5)); L->SetRelativeScale3D(i < 2 ? FVector(0.0001, 0.064, 0.0002) : i < 4 ? FVector(0.0001, 0.0002, 0.064) : FVector(0.0001, 0.010, 0.00016)); L->RegisterComponent(); Cross.Add(L);
		}
	}
	W->GetCharacterMovement()->StopMovementImmediately(); W->GetCharacterMovement()->DisableMovement(); PC->SetViewTargetWithBlend(Glass, 0.22f);
}

/** Zil: açılar yazılır. Yükseklik varsayılandır (3 m/sn x süre); yanlış doldurulan balon bu yüzden yanlış rüzgâr verir. */
void AA9WindStation::Mark()
{
	++Rung; Say(TEXT("Zil"), Spot(2), 0.5f); const FVector Eye = GetActorTransform().TransformPosition(A9Meteo::Pivot) * 0.01, D = Up - Eye; const FVector Way = GetActorTransform().TransformVectorNoScale(FRotator(El, Az, 0.0).Vector()); const double Off = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(D.GetSafeNormal(), Way), -1.0, 1.0)));
	const bool bIn = bEye && Off < 1.6; if (bIn) { ++Good; } const double H = FMath::Max(A9Meteo::Assumed * Clock, 1.0), Flat = FVector2D(Way.X, Way.Y).Size(), Slope = Way.Z / FMath::Max(Flat, 1e-3); const FVector Read = Eye + FVector(FVector2D(Way).GetSafeNormal() * (H / FMath::Max(Slope, 0.02)), H);
	const FVector RealW = (Up - WasMark) / A9Meteo::Every; Real.Add(FVector(RealW.X, RealW.Y, 0.0)); const FVector Last = Seen.Num() ? Seen.Last() : Eye; Seen.Add(bIn ? Read : FVector(Last.X, Last.Y, H)); const FVector Got = (Seen.Last() - Last) / A9Meteo::Every; const double Miss = FVector::Dist2D(Got, Real.Last()); Wrong += FMath::Min(Miss, 12.0) / 4.0; WasMark = Up;
	UE_LOG(LogA9Meteo, Display, TEXT("[A9] BALON okuma %d: balon %.0f m yukarida, mercekten %.2f derece, gercek ruzgar %.1f m/sn, okunan %.1f m/sn"), Rung, D.Z, Off, RealW.Size2D(), Got.Size2D());
	if (Rung >= 4) { State = 4; UE_LOG(LogA9Meteo, Display, TEXT("[A9] BALON bitti: %d/4 okuma, ortalama hata %.1f m/sn"), Good, Wrong); }
}

void AA9WindStation::Tick(float Dt)
{
	Super::Tick(Dt); if (!Part.Num()) { return; } Dt = FMath::Min(Dt, 0.1f); auto C = [this](const TCHAR* N) { return Part.FindRef(N).Get(); };
	Wheel = FMath::FInterpTo(Wheel, bOpen ? 1.0 : 0.0, static_cast<double>(Dt), 4.0); if (UStaticMeshComponent* K = C(TEXT("Cark"))) { K->SetRelativeRotation(FRotator(0.0, 300.0 * Wheel, 0.0)); } if (UStaticMeshComponent* K = C(TEXT("Ibre"))) { K->SetRelativeRotation(FQuat(FVector::XAxisVector, FMath::DegreesToRadians(-120.0 + 210.0 * Wheel - 0.2 * Lift))); }
	if (State < 3 && Wheel > 0.05) { Lift = FMath::Min(Lift + 13.0 * Wheel * Dt, 320.0); }
	if (!Gas && bOpen) { if (USoundWave* S = LoadObject<USoundWave>(nullptr, TEXT("/Game/Florida/AgirKurtarma/Ses/SW_AK_Buhar.SW_AK_Buhar"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { S->bLooping = true; Gas = NewObject<UAudioComponent>(this); Gas->SetSound(S); Gas->SetupAttachment(Root); Gas->SetRelativeLocation(FVector(-100, -60, 130)); Gas->bAutoDestroy = false; Gas->bOverrideAttenuation = true; Gas->AttenuationOverrides.FalloffDistance = 1800.f; Gas->RegisterComponent(); Gas->SetPitchMultiplier(1.5f); Gas->Play(); } } if (Gas) { Gas->SetVolumeMultiplier(FMath::Max(0.001f, 0.20f * static_cast<float>(State < 3 ? Wheel : 0.0))); }
	UStaticMeshComponent* B = C(TEXT("Balon")); const double Rd = A9Meteo::Radius(Lift), Full = FMath::Clamp(Lift / 40.0, 0.0, 1.0); Bob += Dt;
	if (B)
	{
		// Dolarken boğazından tutulur, rüzgârda yatar; ağırlığı kaldırınca 12 cm yükselir.
		B->SetWorldScale3D(FVector(FMath::Max(Rd / 0.485 * FMath::Lerp(0.35, 1.0, Full), 0.05), FMath::Max(Rd / 0.485 * FMath::Lerp(0.35, 1.0, Full), 0.05), FMath::Max(Rd / 0.485 * FMath::Lerp(0.8, 1.0, Full), 0.05)));
		if (State < 3) { const FVector W = GetActorTransform().InverseTransformVectorNoScale(Wind(2.0)); const double Lean = FMath::Clamp(W.Size2D() * 6.0 * (1.0 - Full * 0.35), 0.0, 48.0) * (1.0 + 0.18 * FMath::Sin(Bob * 1.7) + 0.09 * FMath::Sin(Bob * 4.1)); const FQuat Q(FVector::CrossProduct(FVector::UpVector, W.GetSafeNormal2D()).GetSafeNormal(), FMath::DegreesToRadians(Lean)); const double Rise = 12.0 * FMath::Clamp((Lift - A9Meteo::Want + 6.0) / 12.0, 0.0, 1.0); B->SetRelativeLocationAndRotation(FVector(-68, -53, 105 + Rise) + Q.RotateVector(FVector(0, 0, 62.0 * Rd / 0.485)), Q); }
		else if (State == 3 || (State == 4 && Clock < 200.0)) { Clock += Dt; const double H = Up.Z - GetActorLocation().Z * 0.01; const FVector W = Wind(H); Up += (W + FVector(FMath::Sin(Bob * 2.3) * 0.35, FMath::Cos(Bob * 1.9) * 0.35, A9Meteo::Climb(Lift) * FMath::Min(1.0, Clock * 1.5))) * Dt; B->SetWorldLocationAndRotation(Up * 100.0, FRotator(4.0 * FMath::Sin(Bob * 2.0), Bob * 14.0, 4.0 * FMath::Cos(Bob * 1.6))); if (State == 3 && Clock >= A9Meteo::Every * (Rung + 1)) { Mark(); } }
	}
	if (bEye && Glass)
	{
		APlayerController* PC = GetWorld()->GetFirstPlayerController(); double X = 0.0, Y = 0.0;
		if (PC) { float Mx = 0.f, My = 0.f; PC->GetInputMouseDelta(Mx, My); auto A = [PC](const FKey& K) { const double Z = PC->GetInputAnalogKeyState(K); return FMath::Abs(Z) < 0.12 ? 0.0 : Z * FMath::Abs(Z); }; X = Mx * 5.0 + (A(EKeys::Gamepad_RightX) + A(EKeys::Gamepad_LeftX)) * 14.0 + (PC->IsInputKeyDown(EKeys::D) ? 5.0 : 0.0) - (PC->IsInputKeyDown(EKeys::A) ? 5.0 : 0.0); Y = My * 5.0 + (A(EKeys::Gamepad_RightY) + A(EKeys::Gamepad_LeftY)) * 14.0 + (PC->IsInputKeyDown(EKeys::W) ? 5.0 : 0.0) - (PC->IsInputKeyDown(EKeys::S) ? 5.0 : 0.0); }
		const FVector Eye = GetActorTransform().TransformPosition(A9Meteo::Pivot); const FRotator To = GetActorTransform().InverseTransformVectorNoScale(Up * 100.0 - Eye).Rotation(); const double Dy = FMath::FindDeltaAngleDegrees(Az, To.Yaw), Dp = To.Pitch - El;
		// Kolay kullanım: balon merceğin içindeyken el, onun gidişini kendiliğinden sürdürür; dışına çıkarsa bulmak oyuncuya kalır.
		const bool bNear = State >= 3 && FMath::Abs(Dy) < 3.2 && FMath::Abs(Dp) < 3.2; if (bTrack) { X = Dy * 3.0; Y = Dp * 3.0; } else if (bNear) { X += Dy * 0.55; Y += Dp * 0.55; }
		AzV = FMath::FInterpTo(AzV, X, static_cast<double>(Dt), 9.0); ElV = FMath::FInterpTo(ElV, Y, static_cast<double>(Dt), 9.0); Az = FMath::UnwindDegrees(Az + AzV * Dt); El = FMath::Clamp(El + ElV * Dt, -5.0, 88.0); const FRotator Q(El, Az, 0.0); Glass->SetActorLocationAndRotation(Eye + GetActorTransform().TransformVectorNoScale(Q.Vector()) * 17.0, GetActorTransform().TransformRotation(Q.Quaternion()));
	}
	if (UStaticMeshComponent* G = C(TEXT("Govde"))) { G->SetRelativeRotation(FRotator(0.0, Az, 0.0)); } if (UStaticMeshComponent* D = C(TEXT("Durbun"))) { D->SetRelativeRotation(FRotator(El, 0.0, 0.0)); }
}

FString AA9WindStation::Report() const { return FString::Printf(TEXT("BALON hal %d kaldirma %.0f g saat %.0f sn yukseklik %.0f m okuma %d/%d hata %.1f goz %d"), State, Lift, Clock, State > 2 ? Up.Z - GetActorLocation().Z * 0.01 : 0.0, Good, Rung, Wrong, bEye ? 1 : 0); }
