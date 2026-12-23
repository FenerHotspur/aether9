// SpacecraftFlightComponent.cpp

#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Gamepad/A9Gamepad.h"
#include "Core/Aether9CVars.h"
#include "HAL/IConsoleManager.h"

#include "Components/PrimitiveComponent.h"
#include "GameFramework/Actor.h"
#include "PhysicsEngine/BodyInstance.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"

namespace
{
	int32 GStable = 1;
	FAutoConsoleVariableRef CVarStable(TEXT("a9.Denge"), GStable, TEXT("1 = kararlı temas, tutma ve RCS (varsayılan), 0 = eski davranış (karşılaştırma ölçümü için)."));
}

USpacecraftFlightComponent::USpacecraftFlightComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PrePhysics;

	// Async fizik tick'i yalnızca ETKİN bileşenlerde çalışır; etkin olmayan bir bileşen
	// kaydedilirse Chaos "Component->IsActive()" doğrulamasıyla çöker (UE 5.8'de görüldü).
	bAutoActivate = true;
}

void USpacecraftFlightComponent::BeginPlay()
{
	Super::BeginPlay();

	Body = GetOwner() ? Cast<UPrimitiveComponent>(GetOwner()->GetRootComponent()) : nullptr;

	if (!Body || !Body->IsSimulatingPhysics())
	{
		UE_LOG(LogTemp, Warning, TEXT("SpacecraftFlightComponent: '%s' kök bileşeni fizik simüle eden bir Primitive olmalı."),
			*GetNameSafe(GetOwner()));
		Body = nullptr;
		return;
	}

	// Yerçekimini ve sönümlemeyi biz yönetiyoruz: uzayda hava direnci yok.
	Body->SetEnableGravity(false);
	Body->SetLinearDamping(0.f);
	Body->SetAngularDamping(0.f);

	BodyMassKg = FMath::Max(Body->GetMass(), 1.f);
	BodyInertia = Body->GetInertiaTensor();

	if (CurrentMassKg.load(std::memory_order_relaxed) <= 0.f)
	{
		CurrentMassKg.store(BodyMassKg, std::memory_order_relaxed);
	}

	if (bUseAsyncPhysicsTick && !IsActive())
	{
		Activate();
	}
	SetAsyncPhysicsTickEnabled(bUseAsyncPhysicsTick && IsActive());
}

// ---------------------------------------------------------------------------
// Komutlar
// ---------------------------------------------------------------------------

void USpacecraftFlightComponent::SetMainThrottle(float Throttle01)
{
	FScopeLock Lock(&InputLock);
	SharedInput.MainThrottle = FMath::Clamp(Throttle01, 0.f, 1.f);
}

void USpacecraftFlightComponent::SetRotationInput(FVector RollPitchYaw)
{
	FScopeLock Lock(&InputLock);
	SharedInput.Rotation = RollPitchYaw.BoundToCube(1.0);
}

void USpacecraftFlightComponent::SetTranslationInput(FVector LocalTranslation)
{
	FScopeLock Lock(&InputLock);
	SharedInput.Translation = LocalTranslation.BoundToCube(1.0);
}

void USpacecraftFlightComponent::ClearInputs()
{
	FScopeLock Lock(&InputLock);
	SharedInput.MainThrottle = 0.f;
	SharedInput.Rotation = FVector::ZeroVector;
	SharedInput.Translation = FVector::ZeroVector;
}

void USpacecraftFlightComponent::SetMainEngineAvailable(bool bAvailable)
{
	FScopeLock Lock(&InputLock);
	SharedInput.bMainEngineAvailable = bAvailable;
}

void USpacecraftFlightComponent::SetRCSAvailable(bool bAvailable)
{
	FScopeLock Lock(&InputLock);
	SharedInput.bRCSAvailable = bAvailable;
}

void USpacecraftFlightComponent::SetRCSAuthority(float Authority01)
{
	RCSAuthority.store(FMath::Clamp(Authority01, 0.f, 1.f), std::memory_order_relaxed);
}

void USpacecraftFlightComponent::SetCurrentMass(float MassKg)
{
	MassKg = FMath::Max(MassKg, 1.f);
	CurrentMassKg.store(MassKg, std::memory_order_relaxed);
	// Atalet referansı: görülen en büyük (dolu) kütle.
	if (MassKg > ReferenceMassKg.load(std::memory_order_relaxed))
	{
		ReferenceMassKg.store(MassKg, std::memory_order_relaxed);
	}
}

void USpacecraftFlightComponent::SetPropellantMass(float MassKg)
{
	MassKg = FMath::Max(MassKg, 0.f);
	PropellantKg.store(MassKg, std::memory_order_relaxed);
	if (MassKg > InitialPropellantKg.load(std::memory_order_relaxed))
	{
		InitialPropellantKg.store(MassKg, std::memory_order_relaxed);
	}
}

void USpacecraftFlightComponent::SetThrustScale(float Scale01)
{
	ThrustScale.store(FMath::Clamp(Scale01, 0.f, 1.f), std::memory_order_relaxed);
}

void USpacecraftFlightComponent::SetGravity(FVector Direction, float AccelCmPerSec2)
{
	// Not: fizik adımıyla yarışabilir; yalnızca sahne geçişlerinde çağırın.
	GravityDirection = Direction.GetSafeNormal(UE_SMALL_NUMBER, FVector::DownVector);
	GravityAccel = FMath::Max(AccelCmPerSec2, 0.f);
}

// ---------------------------------------------------------------------------
// Fizik adımı
// ---------------------------------------------------------------------------

void USpacecraftFlightComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	// Async yol açıkken kuvvetleri AsyncPhysicsTickComponent uygular.
	if (bUseAsyncPhysicsTick || !Body)
	{
		return;
	}

	FBodyInstance* BodyInstance = Body->GetBodyInstance();
	if (!BodyInstance || !BodyInstance->IsInstanceSimulatingPhysics())
	{
		return;
	}

	const FTransform BodyTransform = BodyInstance->GetUnrealWorldTransform();

	FVector Force, Torque;
	StepFlight(DeltaTime, BodyTransform.GetRotation(), BodyInstance->GetUnrealWorldAngularVelocityInRadians(), Force, Torque);

	BodyInstance->AddForce(Force, /*bAllowSubstepping*/ false);
	BodyInstance->AddTorqueInRadians(Torque, /*bAllowSubstepping*/ false);
}

void USpacecraftFlightComponent::AsyncPhysicsTickComponent(float DeltaTime, float SimTime)
{
	Super::AsyncPhysicsTickComponent(DeltaTime, SimTime);

	if (!Body)
	{
		return;
	}

	FBodyInstance* BodyInstance = Body->GetBodyInstance();
	if (!BodyInstance)
	{
		return;
	}

	FPhysicsActorHandle ActorHandle = BodyInstance->GetPhysicsActorHandle();
	if (!ActorHandle)
	{
		return;
	}

	// Fizik iş parçacığı görünümü: bu adımın güncel durumu.
	Chaos::FRigidBodyHandle_Internal* RigidHandle = ActorHandle->GetPhysicsThreadAPI();
	if (!RigidHandle || !RigidHandle->CanTreatAsRigid())
	{
		return;
	}

	const FQuat Rotation = RigidHandle->R();
	const FVector AngularVelocity = RigidHandle->W();

	FVector Force, Torque;
	StepFlight(DeltaTime, Rotation, AngularVelocity, Force, Torque);

	const EHold Held = GStable ? static_cast<EHold>(HoldMode.load(std::memory_order_relaxed)) : EHold::None;
	if (Held != EHold::None)
	{
		RigidHandle->SetV(FVector::ZeroVector);
		if (Held == EHold::Full) { RigidHandle->SetW(FVector::ZeroVector); } else { RigidHandle->AddTorque(Torque); }
		return;
	}
	if (GStable && bSurfaceContact.load(std::memory_order_relaxed) && SimThrottle <= 0.01f)
	{
		// Yerde: ezilen takım enerjiyi yutar (sekme ve yatay kayma söner, araç serbestçe dört ayağına oturur). Araç durulunca park eder; itki gelene kadar kuvvet uygulanmaz.
		const FVector V = RigidHandle->V();
		QuietTime = V.Size() < 2.0 && AngularVelocity.Size() < 0.0026 ? QuietTime + DeltaTime : 0.f;
		if (QuietTime > 0.8f) { bParked.store(true, std::memory_order_relaxed); }
		if (bParked.load(std::memory_order_relaxed))
		{
			RigidHandle->SetV(FVector::ZeroVector);
			RigidHandle->SetW(FVector::ZeroVector);
			return;
		}
		Force -= FVector(V.X, V.Y, FMath::Max(V.Z, 0.0)) * (1.2 * static_cast<double>(BodyMassKg));
		Torque -= Rotation.RotateVector(BodyInertia * Rotation.UnrotateVector(AngularVelocity)) * 0.6;
	}
	else
	{
		QuietTime = 0.f;
		bParked.store(false, std::memory_order_relaxed);
	}

	RigidHandle->AddForce(Force);
	RigidHandle->AddTorque(Torque);
}

void USpacecraftFlightComponent::StepFlight(float DeltaTime, const FQuat& Rotation, const FVector& AngularVelocityWorld,
	FVector& OutForce, FVector& OutTorque)
{
	FSpacecraftFlightInput Input;
	{
		FScopeLock Lock(&InputLock);
		Input = SharedInput;
	}

	// ---- Ana motor: komut -> gecikmeli gerçek gaz ----
	const bool bEngineCommanded = Input.bMainEngineAvailable && Input.MainThrottle > ThrottleDeadzone;
	const float TargetThrottle = bEngineCommanded ? FMath::Lerp(MinThrottle, 1.f, Input.MainThrottle) : 0.f;

	SimThrottle = FMath::FInterpConstantTo(SimThrottle, TargetThrottle, DeltaTime, ThrottleResponseRate);
	ActualThrottle.store(SimThrottle, std::memory_order_relaxed);

	const double MassKg = FMath::Max(static_cast<double>(CurrentMassKg.load(std::memory_order_relaxed)), 1.0);

	// Etkin itki: kısmi itki kaybı ölçeği.
	const double ThrustN = static_cast<double>(SimThrottle) * MaxMainThrustN * static_cast<double>(ThrustScale.load(std::memory_order_relaxed));

	// N / kg = m/s²  ->  x100 = cm/s²
	const double ThrustAccel = ThrustN / MassKg * 100.0;

	// ---- Doğrusal ivme (dünya uzayı, cm/s²) ----
	const bool bKolay = Aether9CVars::IsEasyMode();
	const bool bTilt = A9Gamepad::IsTiltCommand();   // uçuş kumandası kipi: yardımlı
	FVector LinearAccel = GravityDirection.GetSafeNormal(UE_SMALL_NUMBER, FVector::DownVector) * static_cast<double>(GravityAccel);     // çekim her zorlukta gerçektir; Easy yalnız yardım verir
	LinearAccel += Rotation.RotateVector(MainThrustAxis.GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector)) * ThrustAccel;

	// Kapalı RCS grupları ve düşük basınç tepkiyi ağırlaştırır.
	const double Authority = static_cast<double>(RCSAuthority.load(std::memory_order_relaxed));
	// Ayaklar yerde ve motor kapalıyken RCS eğimli zeminle savaşmaz (sürekli titremenin nedeniydi).
	const bool bGrounded = GStable && bSurfaceContact.load(std::memory_order_relaxed) && SimThrottle <= 0.01f;
	const bool bRCSUsable = Input.bRCSAvailable && Authority > UE_KINDA_SMALL_NUMBER && !bGrounded;
	if (bGrounded) { bHoldValid = false; }

	float TranslationUse = 0.f;
	if (bRCSUsable && !Input.Translation.IsNearlyZero())
	{
		LinearAccel += Rotation.RotateVector(Input.Translation) * static_cast<double>(RCSTranslationAccel) * Authority;
		TranslationUse = static_cast<float>(Input.Translation.GetAbs().GetMax());
	}

	// ---- Açısal ivme: rate command / attitude hold (gövde uzayı, rad/s²) ----
	FVector AngularAccelLocal = FVector::ZeroVector;
	float RotationUse = 0.f;

	if (bRCSUsable)
	{
		const double MaxRate = FMath::DegreesToRadians(static_cast<double>(MaxRotationRateDeg)) * static_cast<double>(A9Gamepad::RotationScale());
		// RCS torku sabit; atalet I = m·k² kütleyle düşer -> hafifleyen araç daha sert tepki verir.
		const double RefMass = FMath::Max(static_cast<double>(ReferenceMassKg.load(std::memory_order_relaxed)), MassKg);
		const double InertiaGain = bAdvancedDynamics ? FMath::Clamp(RefMass / MassKg, 0.5, 2.5) : 1.0;
		const double MaxAccel = FMath::DegreesToRadians(static_cast<double>(MaxAngularAccelDeg)) * Authority * InertiaGain;
		const double Deadband = FMath::DegreesToRadians(static_cast<double>(RateDeadbandDeg));

		FVector TargetRateLocal = Input.Rotation * RotationInputSign * MaxRate;
		const FVector CurrentRateLocal = Rotation.UnrotateVector(AngularVelocityWorld);

		// Yönelim tutma: çubuk serbest ve dönüş durmuşsa yönelimi kaydet; sapınca geri döndür.
		const bool bStickActive = !Input.Rotation.IsNearlyZero(0.02);
		if (bTilt)
		{
			// Guided: çubuk eğim açısı ister (tam basışta 20 derece), bırakınca araç doğrulur. Basılı tutmak aracı deviremez.
			const FVector Tilt = FVector(Input.Rotation.X, Input.Rotation.Y, 0.0) * RotationInputSign * FMath::DegreesToRadians(20.0);
			const FVector Up = Rotation.GetUpVector();
			const FVector FwdFlat = FVector::VectorPlaneProject(Rotation.GetForwardVector(), FVector::UpVector).GetSafeNormal(UE_SMALL_NUMBER, FVector::ForwardVector);
			const FQuat YawOnly = Up.Z > 0.1 ? FRotationMatrix::MakeFromZX(FVector::UpVector, FwdFlat).ToQuat() : FRotator(0.0, Rotation.Rotator().Yaw, 0.0).Quaternion();
			HoldAttitude = YawOnly * FQuat::MakeFromRotationVector(Tilt);
			bHoldValid = true;
		}
		else if (!bAttitudeHold || bStickActive)
		{
			bHoldValid = false;
		}
		else if (!bHoldValid && CurrentRateLocal.Size() < FMath::DegreesToRadians(0.5))
		{
			HoldAttitude = Rotation;
			bHoldValid = true;
		}
		if (bHoldValid)
		{
			FQuat Error = Rotation.Inverse() * HoldAttitude;   // gövde çerçevesinde: şimdiki -> tutulan
			if (Error.W < 0.0)
			{
				Error = FQuat(-Error.X, -Error.Y, -Error.Z, -Error.W); // kısa yol
			}
			FVector Axis;
			double Angle;
			Error.ToAxisAndAngle(Axis, Angle);
			const FVector ErrorVec = Axis * Angle;
			const double DeadbandRad = FMath::DegreesToRadians(static_cast<double>(AttitudeDeadbandDeg));
			const bool bQuick = bTilt && bQuickTilt.load(std::memory_order_relaxed);
			const double MaxHoldRate = FMath::DegreesToRadians(bQuick ? 7.0 : static_cast<double>(AttitudeHoldMaxRateDeg));
			const double Gain = bQuick ? 1.1 : static_cast<double>(AttitudeHoldGain);
			for (int32 Axis3 = 0; Axis3 < 3; ++Axis3)
			{
				const double E = ErrorVec[Axis3];
				TargetRateLocal[Axis3] = FMath::Abs(E) > DeadbandRad
					? FMath::Clamp((GStable ? E - FMath::Sign(E) * DeadbandRad : E) * Gain, -MaxHoldRate, MaxHoldRate)
					: 0.0;
			}
			if (bTilt && FMath::Abs(Input.Rotation.Z) > 0.02) { TargetRateLocal.Z = Input.Rotation.Z * RotationInputSign.Z * MaxRate; }   // sapma hız komutu olarak kalır
		}
		const FVector RateError = TargetRateLocal - CurrentRateLocal;

		for (int32 Axis = 0; Axis < 3; ++Axis)
		{
			const double Error = RateError[Axis];
			if (FMath::Abs(Error) > Deadband)
			{
				AngularAccelLocal[Axis] = FMath::Clamp((GStable ? Error - FMath::Sign(Error) * Deadband : Error) * static_cast<double>(RateGain), -MaxAccel, MaxAccel);
			}
		}

		RotationUse = static_cast<float>(
			(FMath::Abs(AngularAccelLocal.X) + FMath::Abs(AngularAccelLocal.Y) + FMath::Abs(AngularAccelLocal.Z)) / (3.0 * MaxAccel));
	}

	RCSActivity.store(FMath::Clamp(RotationUse + TranslationUse, 0.f, 1.f), std::memory_order_relaxed);

	// ---- Gelişmiş dinamik: itki hizasızlığı, gimbal trim gecikmesi, yakıt çalkantısı ----
	if (bAdvancedDynamics && DeltaTime > 0.f)
	{
		const double Dt = static_cast<double>(DeltaTime);
		const double ThrustMps2 = ThrustN / MassKg;
		const double Prop = static_cast<double>(PropellantKg.load(std::memory_order_relaxed));
		const double Prop0 = FMath::Max(static_cast<double>(InitialPropellantKg.load(std::memory_order_relaxed)), 1.0);
		const double FuelFrac = Prop >= 0.0 ? FMath::Clamp(Prop / Prop0, 0.0, 1.0) : 1.0;

		// Ağırlık merkezi yakıtla kayar (cm).
		const FVector2D CG = FMath::Lerp(CGOffsetEmptyCm, CGOffsetFullCm, static_cast<float>(FuelFrac));

		// Çalkantı: sönümlü sarkaç; ani itki değişimi (ağırlık merkezi yönünde) ve gövde dönüş ivmesi uyarır.
		const double Omega = 2.0 * UE_DOUBLE_PI * static_cast<double>(SloshFrequencyHz);
		const double Jerk = (ThrustMps2 - static_cast<double>(PrevThrustAccel)) / Dt; // m/s³
		PrevThrustAccel = static_cast<float>(ThrustMps2);
		const FVector2D CGDir = CG.IsNearlyZero() ? FVector2D(1.0, 0.0) : CG.GetSafeNormal();
		// Sıvı ivme yokken (motor kapalı, vakum) serbestçe yüzer: geri getirici kuvvet itkiyle ölçeklenir.
		const double Restore = Omega * Omega * FMath::Clamp(ThrustMps2 / 1.62, 0.15, 2.0);
		for (int32 Axis = 0; Axis < 2; ++Axis)
		{
			const double Rot = Axis == 0 ? -PrevAngularAccel.Y : PrevAngularAccel.X; // X kayması pitch'ten, Y roll'dan
			const double Force = -static_cast<double>(SloshThrottleGain) * FMath::Clamp(Jerk, -20.0, 20.0) * CGDir[Axis]
				- static_cast<double>(SloshRotationGain) * Rot;
			const double Acc = -Restore * Slosh[Axis] - 2.0 * static_cast<double>(SloshDamping) * Omega * SloshRate[Axis] + Force;
			SloshRate[Axis] += Acc * Dt;
			Slosh[Axis] = FMath::Clamp(Slosh[Axis] + SloshRate[Axis] * Dt, -static_cast<double>(SloshMaxCm), static_cast<double>(SloshMaxCm));
		}
		const double SloshShare = static_cast<double>(SloshMassFraction) * FMath::Max(Prop, 0.0) / MassKg;
		const FVector2D EffectiveCG = CG + Slosh * SloshShare;

		// Gimbal trim: yalnızca motor yanarken, ağırlık merkezini yavaşça izler.
		if (SimThrottle > 0.01f)
		{
			const double MaxRad = FMath::DegreesToRadians(static_cast<double>(GimbalMaxDeg));
			for (int32 Axis = 0; Axis < 2; ++Axis)
			{
				const double Target = FMath::RadiansToDegrees(FMath::Clamp(FMath::Atan(EffectiveCG[Axis] / static_cast<double>(GimbalArmCm)), -MaxRad, MaxRad));
				GimbalDeg[Axis] = FMath::FInterpConstantTo(GimbalDeg[Axis], Target, DeltaTime, GimbalTrimRateDeg);
			}
		}

		// Artık kol (m) -> itki torku -> açısal ivme α = T·r / (m·k²)
		const FVector2D Residual = (EffectiveCG - FVector2D(
			static_cast<double>(GimbalArmCm) * FMath::Tan(FMath::DegreesToRadians(GimbalDeg.X)),
			static_cast<double>(GimbalArmCm) * FMath::Tan(FMath::DegreesToRadians(GimbalDeg.Y)))) * 0.01;
		const double K2 = FMath::Square(static_cast<double>(RadiusOfGyrationM));
		const FVector Disturbance(
			ThrustN * Residual.Y / (MassKg * K2),
			-ThrustN * Residual.X / (MassKg * K2),
			0.0);
		AngularAccelLocal += Disturbance;
		PrevAngularAccel = AngularAccelLocal;

		GimbalOutX.store(static_cast<float>(GimbalDeg.X), std::memory_order_relaxed);
		GimbalOutY.store(static_cast<float>(GimbalDeg.Y), std::memory_order_relaxed);
		DisturbanceOut.store(static_cast<float>(FMath::RadiansToDegrees(Disturbance.Size())), std::memory_order_relaxed);
		SloshOut.store(static_cast<float>(Slosh.Size()), std::memory_order_relaxed);
	}

	// ---- İvme -> kuvvet / tork (fizik gövdesinin sabit kütlesi ve eylemsizliğiyle) ----
	OutForce = LinearAccel * static_cast<double>(BodyMassKg);
	OutTorque = Rotation.RotateVector(BodyInertia * AngularAccelLocal);
}
