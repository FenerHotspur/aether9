// A9LunarRover.cpp

#include "Living/A9LunarRover.h"

#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"
#include "Living/A9LivingMoon.h"
#include "Sound/SoundBase.h"

namespace
{
	constexpr double WheelX = 114.0, WheelY = 92.0, WheelR = 41.0, TopSpeed = 361.0;   // cm, cm/s (13 km/sa)
	constexpr double StepLimit = 48.0;   // 70 cm içinde çıkılabilen en yüksek basamak
	constexpr int32 PuffCount = 56;
	UStaticMesh* RoverMesh(const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Meshes/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); }
}

AA9LunarRover::AA9LunarRover()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	Body->SetupAttachment(Root);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	for (int32 i = 0; i < 4; ++i)
	{
		Wheel[i] = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Wheel%d"), i));
		Wheel[i]->SetupAttachment(Root);
		Wheel[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}
	Lamp = CreateDefaultSubobject<USpotLightComponent>(TEXT("Lamp"));
	Lamp->SetupAttachment(Root);
	Lamp->SetRelativeLocationAndRotation(FVector(158.0, 0.0, 78.0), FRotator(-7.0, 0.0, 0.0));
	Lamp->SetIntensityUnits(ELightUnits::Candelas);
	Lamp->SetIntensity(0.f);
	Lamp->SetLightColor(FLinearColor(1.f, 0.93f, 0.82f));
	Lamp->SetInnerConeAngle(16.f);
	Lamp->SetOuterConeAngle(38.f);
	Lamp->SetAttenuationRadius(5200.f);
	Lamp->SetCastShadows(false);
	Lamp->SetVisibility(false);
}

void AA9LunarRover::Place(const FVector& Where, double InYaw, bool bUnfold)
{
	Body->SetStaticMesh(RoverMesh(TEXT("SM_EX_Arac_Govde")));
	for (UStaticMeshComponent* W : Wheel) { W->SetStaticMesh(RoverMesh(TEXT("SM_EX_Arac_Teker"))); }
	Yaw = InYaw;
	Speed = Rise = 0.0;
	Unfold = bUnfold ? 0.f : 1.f;
	SetActorLocation(Where);
	if (!Tracks) { Tracks = UA9LivingMoonSubsystem::MakePrints(this, true); }
	if (!Puffs)
	{
		Puffs = UA9LivingMoonSubsystem::MakePrints(this, false);
		Puffs->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")));
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_AracTozu.M_EX_AracTozu"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Puffs->SetMaterial(0, M); }
		Puffs->SetNumCustomDataFloats(1);
		Pool.SetNum(PuffCount);
		TArray<FTransform> T;
		T.Init(FTransform(FQuat::Identity, Where, FVector(0.001)), PuffCount);
		Puffs->AddInstances(T, false, true);
	}
	if (!Motor)
	{
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_EX_AracMotor.SW_EX_AracMotor"), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			if (USoundWave* W = Cast<USoundWave>(S)) { W->bLooping = true; }
			Motor = UGameplayStatics::CreateSound2D(this, S, 0.001f, 1.f, 0.f, nullptr, false, false);
			if (Motor) { Motor->Play(); }
		}
	}
	bPlaced = true;
	Pose(0.f, true);
}

FVector AA9LunarRover::SeatEye() const { return GetActorLocation() + GetActorQuat().RotateVector(FVector(-34.0, -34.0, 158.0)); }
FVector AA9LunarRover::ExitPoint() const { return GetActorLocation() + FRotator(0, Yaw, 0).RotateVector(FVector(-20.0, -190.0, 0.0)); }

double AA9LunarRover::ClearAhead(double Heading, double Far) const
{
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if (!Moon) { return Far; }
	const FRotator Head(0, Heading, 0);
	double Good = Far;
	for (const double Y : { -WheelY - 25.0, 0.0, WheelY + 25.0 })
	{
		FVector Last, G, N;
		if (!Moon->GroundAt(GetActorLocation() + Head.RotateVector(FVector(0.0, Y, 0.0)), Last, N)) { return 0.0; }
		for (double X = 70.0; X < Good; X += 70.0)
		{
			if (!Moon->GroundAt(GetActorLocation() + Head.RotateVector(FVector(X, Y, 0.0)), G, N) || G.Z - Last.Z > StepLimit * 0.8 || Last.Z - G.Z > 90.0) { Good = X; break; }
			Last = G;
		}
	}
	for (const TPair<FVector, double>& K : KeepOut)
	{
		const FVector D = Head.UnrotateVector(K.Key - GetActorLocation());
		if (D.X > 0.0 && FMath::Abs(D.Y) < K.Value + 60.0) { Good = FMath::Min(Good, FMath::Max(0.0, D.X - K.Value)); }
	}
	return Good;
}

void AA9LunarRover::Pose(float Dt, bool bSnap)
{
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if (!Moon) { return; }
	const FQuat Q(FVector::UpVector, FMath::DegreesToRadians(Yaw));
	const FVector L = GetActorLocation();
	FVector G[4], N;
	for (int32 i = 0; i < 4; ++i)
	{
		const FVector At = L + Q.RotateVector(FVector(i & 1 ? WheelX : -WheelX, i & 2 ? WheelY : -WheelY, 0.0));
		if (!Moon->GroundAt(At, G[i], N)) { G[i] = At; }
	}
	const FVector Front = (G[1] + G[3]) * 0.5, Back = (G[0] + G[2]) * 0.5, Left = (G[0] + G[1]) * 0.5, Right = (G[2] + G[3]) * 0.5;
	FVector Up = FVector::CrossProduct(Front - Back, Right - Left).GetSafeNormal();
	if (Up.Z < 0.0) { Up = -Up; }
	const double Floor = (G[0].Z + G[1].Z + G[2].Z + G[3].Z) * 0.25;
	const FQuat Want = FQuat::FindBetweenNormals(FVector::UpVector, Up);
	if (bSnap) { Height = Floor; Rise = 0.0; Tilt = Want; }
	else
	{
		// Yaylar yalnız iter; tümsekten sonra araç Ay yerçekimiyle (1,62 m/s²) süzülür.
		const double Gap = Floor - Height;
		double A = -162.0;
		if (Gap > -9.0) { A = 78.0 * Gap - 10.5 * Rise; if (Gap < 0.0) { A = FMath::Max(A, -162.0); } }
		Rise = FMath::Clamp(Rise + A * Dt, -260.0, 260.0);
		Height = FMath::Max(Height + Rise * Dt, Floor - 7.0);
		Tilt = FQuat::Slerp(Tilt, Want, 1.0 - FMath::Exp(-Dt * (Height - Floor > 9.0 ? 1.0 : 9.0)));
	}
	const float Open = FMath::SmoothStep(0.f, 1.f, Unfold);
	const FQuat Full = Tilt * Q;
	SetActorLocationAndRotation(FVector(L.X, L.Y, Height), Full);
	Body->SetRelativeScale3D(FVector(FMath::Lerp(0.42f, 1.f, Open), FMath::Lerp(0.75f, 1.f, Open), FMath::Lerp(0.35f, 1.f, Open)));
	for (int32 i = 0; i < 4; ++i)
	{
		// Teker kendi zemininde kalır (yay yolu +-17 cm).
		const FVector Local((i & 1 ? WheelX : -WheelX) * FMath::Lerp(0.35f, 1.f, Open), (i & 2 ? WheelY : -WheelY) * FMath::Lerp(0.6f, 1.f, Open), 0.0);
		const double Own = GetActorTransform().InverseTransformPosition(G[i]).Z;
		WheelZ[i] = bSnap ? FMath::Clamp(Own, -17.0, 17.0) : FMath::FInterpTo(WheelZ[i], FMath::Clamp(Own, -17.0, 17.0), Dt, 16.0);
		Wheel[i]->SetRelativeLocation(Local + FVector(0, 0, WheelR + WheelZ[i] * Open));
		// Dört teker de döner: önler içe, arkalar ters yöne.
		Wheel[i]->SetRelativeRotation(FRotator(0.0, (i & 1 ? Steer : -Steer), 0.0).Quaternion() * FQuat(FVector::RightVector, FMath::DegreesToRadians(Roll)));
	}
}

void AA9LunarRover::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bPlaced) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.05f);
	if (Unfold < 1.f) { Unfold = FMath::Min(1.f, Unfold + Dt / 3.2f); Pose(Dt, false); return; }
	const double Gas = bDriven && Cell > 0.f ? FMath::Clamp(InThrottle, -1.f, 1.f) * PowerLimit : 0.0;
	const double WantSteer = bDriven ? FMath::Clamp(InSteer, -1.f, 1.f) * FMath::Lerp(24.0, 11.0, FMath::Abs(Speed) / TopSpeed) : 0.0;
	Steer = FMath::FInterpTo(Steer, WantSteer, Dt, 3.2);
	const FVector Fwd = GetActorForwardVector();
	const double Grade = Fwd.Z;   // yokuş: + yukarı
	double Accel = Gas * (Gas * Speed < 0.0 ? 190.0 : 95.0) - Grade * 162.0;
	if (FMath::Abs(Gas) < 0.02) { Accel -= FMath::Sign(Speed) * (bDriven ? 45.0 : 140.0); }
	double Next = Speed + Accel * Dt;
	if (FMath::Abs(Gas) < 0.02 && Speed * Next <= 0.0) { Next = 0.0; }
	if (!bDriven && FMath::Abs(Next) < 12.0) { Next = 0.0; }   // el freni
	const double Most = Cell > 0.10f ? TopSpeed : TopSpeed * 0.45;                                    // az akü: motor sürücüsü akımı kısar
	Speed = FMath::Clamp(Next, -TopSpeed * 0.35, FMath::Max(Most, Speed - 60.0 * Dt));
	if (FMath::Abs(Gas) > 0.02) { Cell = FMath::Max(0.f, Cell - static_cast<float>(FMath::Abs(Speed) * 0.01 * Dt / 9000.0 * FMath::Clamp(1.0 + Grade * FMath::Sign(Speed) * 7.0, 0.25, 4.0))); }
	bBlocked = false;
	if (FMath::Abs(Speed) > 0.5)
	{
		const double Step = Speed * Dt;
		Yaw = FRotator::NormalizeAxis(Yaw + FMath::RadiansToDegrees(2.0 * FMath::Tan(FMath::DegreesToRadians(Steer)) * Step / (2.0 * WheelX)));
		const FVector Dir = FRotator(0, Yaw, 0).Vector();
		FVector To = GetActorLocation() + Dir * Step;
		const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
		FVector G, N;
		// Önde kaya ya da dik duvar: ön tekerin altı ile 70 cm önü karşılaştırılır. Düz yokuş ve aracın yaylanması engel sayılmaz.
		for (const double Y : { -WheelY, 0.0, WheelY })
		{
			const FRotator Head(0, Yaw, 0);
			const double Side = FMath::Sign(Speed);
			FVector G0;
			if (!Moon || !Moon->GroundAt(GetActorLocation() + Head.RotateVector(FVector(Side * WheelX, Y, 0.0)), G0, N) || !Moon->GroundAt(GetActorLocation() + Head.RotateVector(FVector(Side * (WheelX + 70.0), Y, 0.0)), G, N) || G.Z - G0.Z > StepLimit || (N.Z < 0.80 && G.Z > G0.Z)) { bBlocked = true; BlockText = FString::Printf(TEXT("zemin %.0f cm, eğim %.2f"), G.Z - G0.Z, N.Z); }
		}
		for (const TPair<FVector, double>& K : KeepOut)
		{
			const double D = FVector::Dist2D(To, K.Key);
			if (D < K.Value && D < FVector::Dist2D(GetActorLocation(), K.Key)) { bBlocked = true; BlockText = FString::Printf(TEXT("yasak çember %.0f cm, merkeze %.0f"), K.Value, D); }
		}
		if (bBlocked) { Speed = FMath::Abs(Speed) > 60.0 ? -Speed * 0.12 : 0.0; }
		else
		{
			SetActorLocation(FVector(To.X, To.Y, GetActorLocation().Z));
			DroveM += static_cast<float>(FMath::Abs(Step) * 0.01);
			Roll = FMath::Fmod(Roll + FMath::RadiansToDegrees(Step / WheelR), 360.0);
			TrackLeft -= FMath::Abs(Step);
			SaveLeft -= FMath::Abs(Step);
			if (TrackLeft <= 0.0 && Moon && Height - GetActorLocation().Z < 12.0)
			{
				TrackLeft = 40.0;
				for (const double Y : { -WheelY, WheelY })
				{
					if (Moon->GroundAt(GetActorLocation() + FRotator(0, Yaw, 0).RotateVector(FVector(-WheelX, Y, 0.0)), G, N) && Tracks->GetInstanceCount() < 5000) { Tracks->AddInstance(UA9LivingMoonSubsystem::PrintTransform(G, N, Yaw, true), true); }
				}
			}
			if (SaveLeft <= 0.0) { SaveLeft = 120.0; if (OnTrack) { OnTrack(GetActorLocation() - Dir * WheelX, false); } }
		}
	}
	Pose(Dt, false);
	Dust(Dt);
	if (Motor) { Motor->SetVolumeMultiplier(FMath::Max(0.001f, bDriven ? 0.10f + 0.35f * static_cast<float>(FMath::Abs(Speed) / TopSpeed) : 0.001f)); Motor->SetPitchMultiplier(0.7f + 0.7f * static_cast<float>(FMath::Abs(Speed) / TopSpeed)); }
	LampOn = FMath::FInterpConstantTo(LampOn, bDriven ? 1.f : 0.f, Dt, 1.6f);
	Lamp->SetVisibility(LampOn > 0.01f);
	Lamp->SetIntensity(LampOn * 110000.f);   // pozlama güneşe göredir; gölgede okunur kalması için gerçek fardan güçlüdür
	bDriven = false;
}

void AA9LunarRover::Dust(float Dt)
{
	if (!Puffs || Pool.Num() == 0) { return; }
	// Hava yok: toz bulut olmaz, her tane parabol çizip düşer.
	const double V = FMath::Abs(Speed);
	PuffLeft -= V * Dt;
	if (V > 90.0 && PuffLeft <= 0.0)
	{
		PuffLeft = 26.0;
		FPuff& P = Pool[PuffAt];
		PuffAt = (PuffAt + 1) % PuffCount;
		const FQuat Q(FVector::UpVector, FMath::DegreesToRadians(Yaw));
		const double Side = FMath::RandBool() ? WheelY : -WheelY, S = FMath::Sign(Speed);
		P.P = GetActorLocation() + Q.RotateVector(FVector(-S * (WheelX + 30.0), Side, 6.0));
		P.V = Q.RotateVector(FVector(-S * FMath::FRandRange(0.10, 0.45) * V, FMath::FRandRange(-22.0, 22.0), FMath::FRandRange(0.18, 0.42) * V));
		P.Age = 0.f;
		P.Life = static_cast<float>(2.0 * P.V.Z / 162.0) + 0.05f;
		P.Size = FMath::FRandRange(0.35f, 0.75f);
	}
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const FVector Cam = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : GetActorLocation() + FVector(0, 0, 300);
	TArray<FTransform> T;
	T.Reserve(PuffCount);
	bool bAny = false;
	for (int32 i = 0; i < PuffCount; ++i)
	{
		FPuff& P = Pool[i];
		P.Age += Dt;
		const float K = P.Age / FMath::Max(P.Life, 0.05f);
		if (K >= 1.f) { T.Add(FTransform(FQuat::Identity, GetActorLocation(), FVector(0.001))); Puffs->SetCustomDataValue(i, 0, 0.f, false); continue; }
		bAny = true;
		P.V.Z -= 162.0 * Dt;
		P.P += P.V * Dt;
		const FVector To = (Cam - P.P).GetSafeNormal();
		T.Add(FTransform(FRotationMatrix::MakeFromZX(To, FVector::UpVector).ToQuat(), P.P, FVector(P.Size * (0.6 + K * 1.1))));
		Puffs->SetCustomDataValue(i, 0, FMath::Min(1.f, K * 8.f) * FMath::Square(1.f - K), false);
	}
	if (bAny || V > 1.0) { Puffs->BatchUpdateInstancesTransforms(0, T, true, true, true); }
}
