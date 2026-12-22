// RegolithDustComponent.cpp

#include "Spacecraft/RegolithDustComponent.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "EngineUtils.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/PlayerCameraManager.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"

URegolithDustComponent::URegolithDustComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void URegolithDustComponent::BeginPlay()
{
	Super::BeginPlay();

	Rng.Initialize(FMath::Rand());
	AActor* Owner = GetOwner();
	if (!Owner || !StreakMesh)
	{
		SetComponentTickEnabled(false);
		return;
	}

	// Yeni toz görünümü (Immersion): ışınsal iplikli iki katman ve ince taneler. Varlıklar yoksa eski görünüm sürer.
	UMaterialInterface* NewSheet = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_IM_TozPerde.M_IM_TozPerde"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMaterialInterface* NewStreak = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_IM_TozIzi.M_IM_TozIzi"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	bFine = NewSheet && NewStreak;
	if (bFine)
	{
		SheetMaterial = NewSheet;
		StreakMaterial = NewStreak;
		SheetRadiusM = 170.f;
	}

	// Dünya uzayında kalan örnek bileşeni (araçla birlikte hareket etmez).
	Instances = NewObject<UInstancedStaticMeshComponent>(Owner, TEXT("RegolithDustInstances"));
	Instances->SetupAttachment(Owner->GetRootComponent());
	Instances->SetUsingAbsoluteLocation(true);
	Instances->SetUsingAbsoluteRotation(true);
	Instances->SetUsingAbsoluteScale(true);
	Instances->SetWorldTransform(FTransform::Identity);
	Instances->SetStaticMesh(StreakMesh);
	if (StreakMaterial)
	{
		Instances->SetMaterial(0, StreakMaterial);
	}
	Instances->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Instances->SetCastShadow(false);
	Instances->SetMobility(EComponentMobility::Movable);
	Instances->NumCustomDataFloats = 1;
	Instances->RegisterComponent();

	if (SheetMaterial)
	{
		Sheet = NewObject<UStaticMeshComponent>(Owner, TEXT("RegolithDustSheet"));
		Sheet->SetupAttachment(Owner->GetRootComponent());
		Sheet->SetUsingAbsoluteLocation(true);
		Sheet->SetUsingAbsoluteRotation(true);
		Sheet->SetUsingAbsoluteScale(true);
		Sheet->SetStaticMesh(StreakMesh); // 1 m düzlem
		Sheet->SetWorldScale3D(FVector(SheetRadiusM * 2.f, SheetRadiusM * 2.f, 1.f));
		SheetMID = UMaterialInstanceDynamic::Create(SheetMaterial, this);
		Sheet->SetMaterial(0, SheetMID);
		Sheet->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Sheet->SetCastShadow(false);
		Sheet->SetMobility(EComponentMobility::Movable);
		Sheet->SetVisibility(false);
		Sheet->RegisterComponent();
		if (bFine)
		{
			Sheet->SetTranslucentSortPriority(-2);
			SheetHigh = NewObject<UStaticMeshComponent>(Owner, TEXT("RegolithDustSheetHigh"));
			SheetHigh->SetupAttachment(Owner->GetRootComponent());
			SheetHigh->SetUsingAbsoluteLocation(true);
			SheetHigh->SetUsingAbsoluteRotation(true);
			SheetHigh->SetUsingAbsoluteScale(true);
			SheetHigh->SetStaticMesh(StreakMesh);
			SheetHigh->SetWorldScale3D(FVector(SheetRadiusM * 1.2f, SheetRadiusM * 1.2f, 1.f));
			SheetHighMID = UMaterialInstanceDynamic::Create(SheetMaterial, this);
			SheetHighMID->SetScalarParameterValue(TEXT("Katman"), 1.f);
			SheetHighMID->SetScalarParameterValue(TEXT("Yogunluk"), 0.55f);
			SheetHigh->SetMaterial(0, SheetHighMID);
			SheetHigh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			SheetHigh->SetCastShadow(false);
			SheetHigh->SetMobility(EComponentMobility::Movable);
			SheetHigh->SetTranslucentSortPriority(-1);
			SheetHigh->SetVisibility(false);
			SheetHigh->RegisterComponent();
		}
	}

	if (ASpacecraftActor* Craft = Cast<ASpacecraftActor>(Owner)) { Craft->OnTouchdown.AddDynamic(this, &URegolithDustComponent::HandleTouchdown); }

	Grains.SetNum(MaxParticles);
	Scratch.SetNum(MaxParticles);
	for (int32 Index = 0; Index < MaxParticles; ++Index)
	{
		Grains[Index].bAlive = false;
		Scratch[Index] = FTransform(FQuat::Identity, FVector(0, 0, -1.0e7), FVector::ZeroVector);
	}
	Instances->AddInstances(Scratch, false, true);
}

void URegolithDustComponent::HandleTouchdown(float VerticalSpeed, float HorizontalSpeed)
{
	ContactScale = FMath::Clamp(FMath::Abs(VerticalSpeed) / 3.f + FMath::Abs(HorizontalSpeed) / 4.f, 0.25f, 2.f);
	bContactPending = true;
}

void URegolithDustComponent::Emit(const FVector& Origin, float GroundZ, const FVector& Dir, float RadialMs, float UpMs, float Width)
{
	FGrain& G = Grains[NextSlot];
	NextSlot = (NextSlot + 1) % MaxParticles;
	G.Pos = Origin;
	G.GroundZ = GroundZ;
	G.Vel = (Dir * RadialMs + FVector(0, 0, UpMs)) * 100.f;
	G.Age = 0.f;
	G.Width = Width;
	G.bAlive = true;
}

void URegolithDustComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	AActor* Owner = GetOwner();
	if (!Instances || !Owner || DeltaTime <= 0.f)
	{
		return;
	}
	DeltaTime = FMath::Min(DeltaTime, 0.05f);

	const USpacecraftTelemetryComponent* Telemetry = Owner->FindComponentByClass<USpacecraftTelemetryComponent>();
	const USpacecraftFlightComponent* Flight = Owner->FindComponentByClass<USpacecraftFlightComponent>();

	// ---- Kaynak yoğunluğu: itki × yakınlık ----
	FVector Surface = FVector::ZeroVector;
	FVector Normal = FVector::UpVector;
	float DistanceM = 1.0e6f;
	const bool bSurface = Telemetry && Telemetry->GetSurfacePoint(Surface, Normal, DistanceM);
	const float Thrust = Flight ? Flight->GetActualThrottle() * Flight->GetThrustScale() : 0.f;
	// İtki/ağırlık oranı: askıda (TWR ≈ 1) toz neredeyse tam güçte; hafif gazda orantılı azalır.
	float TWR = 0.f;
	if (Flight && Flight->GetCurrentMass() > 1.f && Flight->GetGravityAccel() > 1.f)
	{
		TWR = Thrust * Flight->GetMaxMainThrustN() / (Flight->GetCurrentMass() * Flight->GetGravityAccel() * 0.01f); // GravityAccel cm/s²
	}
	float Target = 0.f;
	if (bSurface && Thrust > 0.02f && DistanceM < StartAltitudeM)
	{
		const float Near = 1.f - DistanceM / StartAltitudeM;
		Target = FMath::Clamp(TWR * 0.9f, 0.f, 1.f) * FMath::Pow(Near, 1.1f);
	}
	Intensity = FMath::FInterpTo(Intensity, Target, DeltaTime, 6.f);

	// ---- Arazi materyalindeki toz ----
	if (DustCollection)
	{
		const float Shown = bSurface ? Intensity * (bFine ? 0.30f : 1.f) : 0.f;   // zemindeki eski örtü yeni katmanların altında hafif kalır
		UKismetMaterialLibrary::SetScalarParameterValue(this, DustCollection, TEXT("DustIntensity"), Shown);
		if (bSurface)
		{
			UKismetMaterialLibrary::SetVectorParameterValue(this, DustCollection, TEXT("DustCenter"),
				FLinearColor(Surface.X, Surface.Y, Surface.Z, 0.f));
		}
	}

	// ---- Zemin örtüsü ----
	if (Sheet && SheetMID)
	{
		const bool bShow = bSurface && Intensity > 0.005f;
		if (bShow)
		{
			Sheet->SetWorldLocationAndRotation(Surface + FVector(0, 0, bFine ? 45.f : 35.f), FQuat::Identity);
			if (SheetHigh && SheetHighMID)
			{
				// Üst katman paralaks verir: iplikler zeminin üstünde akar gibi görünür.
				SheetHigh->SetWorldLocationAndRotation(Surface + FVector(0, 0, 130.f), FQuat::Identity);
				SheetHighMID->SetScalarParameterValue(TEXT("Intensity"), Intensity);
				SheetHighMID->SetVectorParameterValue(TEXT("Center"), FLinearColor(Surface.X, Surface.Y, Surface.Z, 0.f));
			}
			SheetMID->SetScalarParameterValue(TEXT("Intensity"), Intensity);
			SheetMID->SetVectorParameterValue(TEXT("Center"), FLinearColor(Surface.X, Surface.Y, Surface.Z, 0.f));
		}
		if (Sheet->IsVisible() != bShow)
		{
			Sheet->SetVisibility(bShow);
			if (SheetHigh) { SheetHigh->SetVisibility(bShow); }
			if (bShow && bFine)
			{
				FVector ToSun(-0.8, -0.55, 0.2);
				double Best = -1.0;
				for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
				{
					const ULightComponent* L = It->GetLightComponent();
					if (L && L->IsVisible() && L->Intensity > Best) { Best = L->Intensity; ToSun = -L->GetForwardVector(); }
				}
				const FLinearColor S(static_cast<float>(ToSun.X), static_cast<float>(ToSun.Y), static_cast<float>(ToSun.Z), 0.f);
				const float Lum = static_cast<float>(FMath::Max(Best, 1.0)) * 0.12f / UE_PI;
				for (UMaterialInstanceDynamic* M : { SheetMID.Get(), SheetHighMID.Get(), Instances->CreateDynamicMaterialInstance(0) })
				{
					if (M) { M->SetVectorParameterValue(TEXT("GunesYon"), S); M->SetScalarParameterValue(TEXT("Parlaklik"), Lum); }
				}
			}
		}
	}

	// ---- Doğum ----
	SpawnAccumulator += Intensity * SpawnRate * DeltaTime;
	int32 ToSpawn = FMath::Min(FMath::FloorToInt(SpawnAccumulator), MaxParticles / 4);
	SpawnAccumulator -= ToSpawn;
	const float Ring = (2.f + DistanceM * 0.18f) * 100.f; // cm: jet çarpma halkası
	while (ToSpawn-- > 0 && bSurface)
	{
		FGrain& G = Grains[NextSlot];
		NextSlot = (NextSlot + 1) % MaxParticles;
		const float Ang = Rng.FRandRange(0.f, UE_TWO_PI);
		const FVector Dir(FMath::Cos(Ang), FMath::Sin(Ang), 0.f);
		const float R = Ring * FMath::Sqrt(Rng.FRand());
		G.Pos = Surface + Dir * R + FVector(0, 0, 15.f);
		G.GroundZ = Surface.Z - 30.f;
		const float Speed = FMath::Lerp(RadialSpeed.X, RadialSpeed.Y, Rng.FRand()) * (0.45f + 0.55f * Intensity);
		G.Vel = (Dir * Speed + FVector(0, 0, bFine ? Speed * FMath::Tan(FMath::DegreesToRadians(Rng.FRandRange(1.f, 3.f))) : FMath::Lerp(UpSpeed.X, UpSpeed.Y, Rng.FRand()))) * 100.f;   // Apollo filmlerinden ölçülen fırlatma açısı: 1-3 derece
		G.Age = 0.f;
		// Tane boyu dağılımı: çoğu ince iplik, azı seyrek toz kümesi.
		G.Width = !bFine ? Rng.FRandRange(60.f, 260.f) : (Rng.FRand() < 0.86f ? FMath::Lerp(1.2f, 7.f, FMath::Square(Rng.FRand())) : Rng.FRandRange(25.f, 90.f));
		G.bAlive = true;
	}

	// ---- Bacak teması ----
	if (bContactPending && bSurface)
	{
		bContactPending = false;
		const float Yaw = Owner->GetActorRotation().Yaw;
		const int32 PerLeg = FMath::Min(FMath::RoundToInt(36.f * ContactScale), MaxParticles / 8);
		for (int32 Leg = 0; Leg < 4; ++Leg)
		{
			// Ayak tabanları gövde merkezinden 4.6 m ötede, 45 derece aralarda.
			const FVector Foot = Surface + FRotator(0.f, Yaw + 45.f + 90.f * Leg, 0.f).Vector() * 460.f;
			for (int32 i = 0; i < PerLeg; ++i)
			{
				const float A = Rng.FRandRange(0.f, UE_TWO_PI);
				const FVector D(FMath::Cos(A), FMath::Sin(A), 0.f);
				Emit(Foot + D * Rng.FRandRange(20.f, 60.f) + FVector(0, 0, 8.f), Surface.Z - 60.f, D,
					Rng.FRandRange(0.6f, 3.4f) * ContactScale, Rng.FRandRange(0.2f, 1.5f) * ContactScale, bFine ? (i % 4 ? Rng.FRandRange(2.f, 9.f) : Rng.FRandRange(18.f, 55.f)) : Rng.FRandRange(20.f, 90.f));
			}
		}
	}

	// ---- Balistik (vakum: sürtünme yok) ----
	const float GravityCm = Gravity * 100.f;
	int32 Alive = 0;
	// Şeritler kameraya döner (hız ekseni etrafında eksenel billboard): kokpitten bakınca
	// yatay düzlemler kenardan görünüp kaybolmasın.
	FVector CamLoc = Owner->GetActorLocation() + FVector(0, 0, 500.f);
	if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0))
	{
		CamLoc = Cam->GetCameraLocation();
	}
	for (int32 Index = 0; Index < Grains.Num(); ++Index)
	{
		FGrain& G = Grains[Index];
		if (G.bAlive)
		{
			G.Vel.Z -= GravityCm * DeltaTime;
			G.Pos += G.Vel * DeltaTime;
			G.Age += DeltaTime;
			if (G.Pos.Z < G.GroundZ || G.Age > 6.f)
			{
				G.bAlive = false;
			}
		}

		if (G.bAlive)
		{
			++Alive;
			const float Speed = G.Vel.Size();
			const float Length = FMath::Clamp(Speed * StreakTime, 40.f, 900.f);
			// Plane mesh 100x100 cm, normal +Z: X = hız yönü (uzunluk), Z = kameraya bakan normal
			const FVector Dir = G.Vel.GetSafeNormal(UE_SMALL_NUMBER, FVector::ForwardVector);
			FVector ToCam = CamLoc - G.Pos;
			ToCam -= Dir * FVector::DotProduct(ToCam, Dir);
			const FQuat Rot = ToCam.SizeSquared() > 1.f
				? FRotationMatrix::MakeFromXZ(Dir, ToCam).ToQuat()
				: G.Vel.Rotation().Quaternion();
			Scratch[Index] = FTransform(Rot, G.Pos, FVector(Length / 100.f, G.Width / 100.f, 1.f));
			const float Fade = FMath::Clamp(1.f - G.Age / 3.5f, 0.f, 1.f) * FMath::Clamp(G.Age * 8.f, 0.f, 1.f);
			Instances->SetCustomDataValue(Index, 0, Fade * (0.35f + 0.65f * Intensity) * (!bFine ? 1.f : (G.Width > 12.f ? 0.16f : 0.75f)), false);
		}
		else
		{
			Scratch[Index] = FTransform(FQuat::Identity, FVector(0, 0, -1.0e7), FVector::ZeroVector);
		}
	}

	if (Alive > 0 || Intensity > 0.001f || Instances->IsRenderStateDirty())
	{
		Instances->BatchUpdateInstancesTransforms(0, Scratch, true, true, true);
	}
}
