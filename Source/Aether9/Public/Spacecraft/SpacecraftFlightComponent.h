// SpacecraftFlightComponent.h
// 6-DOF uçuş modeli: ana motor + RCS (dönme ve öteleme) + ayarlanabilir yerçekimi.
//
// Sub-stepping: Kuvvetler varsayılan olarak Chaos'un sabit adımlı "Async Physics Tick"
// geri çağrısında, yani HER fizik alt adımında yeniden hesaplanır (gövdeye sabit itki
// yönü her adımda güncel yönelimden alınır). Project Settings > Physics > Tick Physics
// Async kapalıysa bUseAsyncPhysicsTick = false yapın; aynı model oyun karesinde çalışır.
//
// Tasarım:
//  - Model ivme tabanlıdır. Yakıt azaldıkça kütle (CurrentMassKg) düşer ve aynı itki
//    daha büyük ivme üretir; fizik gövdesinin kütlesini çalışma anında değiştirmeyiz.
//  - Dönme kontrolü "rate command / attitude hold": çubuk açısal HIZ ister, çubuk
//    bırakılınca RCS dönüşü sıfırlar. Gamepad ile iniş için en okunaklı şema.
//  - Yerçekimi bileşenin kendisinden gelir (Ay: 162 cm/s², yörünge: 0). Gövdede
//    motorun kendi yerçekimi kapatılır.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include <atomic>
#include "SpacecraftFlightComponent.generated.h"

class UPrimitiveComponent;

/** Oyun iş parçacığından fizik adımına taşınan girdi anlık görüntüsü. */
struct FSpacecraftFlightInput
{
	/** 0..1 komut edilen ana motor gazı. */
	float MainThrottle = 0.f;
	/** -1..1; X = roll, Y = pitch, Z = yaw (gövde eksenleri). */
	FVector Rotation = FVector::ZeroVector;
	/** -1..1; gövde eksenlerinde öteleme (X ileri, Y sağ, Z yukarı). */
	FVector Translation = FVector::ZeroVector;
	bool bMainEngineAvailable = false;
	bool bRCSAvailable = false;
};

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API USpacecraftFlightComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	USpacecraftFlightComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	virtual void AsyncPhysicsTickComponent(float DeltaTime, float SimTime) override;

	// ---- Komutlar (oyun iş parçacığı) ----

	UFUNCTION(BlueprintCallable, Category = "Flight|Input")
	void SetMainThrottle(float Throttle01);

	/** X = roll, Y = pitch, Z = yaw; her biri -1..1. */
	UFUNCTION(BlueprintCallable, Category = "Flight|Input")
	void SetRotationInput(FVector RollPitchYaw);

	/** Gövde eksenlerinde öteleme; her biri -1..1. */
	UFUNCTION(BlueprintCallable, Category = "Flight|Input")
	void SetTranslationInput(FVector LocalTranslation);

	UFUNCTION(BlueprintCallable, Category = "Flight|Input")
	void ClearInputs();

	/** Alt sistemler belirler: yakıt + güç + arm şalteri. */
	UFUNCTION(BlueprintCallable, Category = "Flight|Systems")
	void SetMainEngineAvailable(bool bAvailable);

	UFUNCTION(BlueprintCallable, Category = "Flight|Systems")
	void SetRCSAvailable(bool bAvailable);

	/** 0..1: açık RCS gruplarının ve basıncın izin verdiği tork/itki oranı. */
	UFUNCTION(BlueprintCallable, Category = "Flight|Systems")
	void SetRCSAuthority(float Authority01);

	/** Kuru kütle + kalan yakıt (kg). Alt sistemler her karede günceller. */
	UFUNCTION(BlueprintCallable, Category = "Flight|Systems")
	void SetCurrentMass(float MassKg);

	/** Ana tanktaki itici (kg): ağırlık merkezi kayması ve çalkantı kütlesi buradan gelir. */
	UFUNCTION(BlueprintCallable, Category = "Flight|Systems")
	void SetPropellantMass(float MassKg);

	/** 0..1: kısmi itki kaybı (yanma odası basıncı düştü). 1 = tam itki. */
	UFUNCTION(BlueprintCallable, Category = "Flight|Systems")
	void SetThrustScale(float Scale01);

	UFUNCTION(BlueprintPure, Category = "Flight")
	float GetThrustScale() const { return ThrustScale.load(std::memory_order_relaxed); }

	/** Derece: motor gimbal trim açısı (X: pitch ekseni, Y: roll ekseni). */
	UFUNCTION(BlueprintPure, Category = "Flight")
	FVector2D GetGimbalTrimDeg() const { return FVector2D(GimbalOutX.load(std::memory_order_relaxed), GimbalOutY.load(std::memory_order_relaxed)); }

	/** Derece/sn²: itki hizasızlığı + çalkantıdan gelen anlık bozucu açısal ivme. */
	UFUNCTION(BlueprintPure, Category = "Flight")
	float GetDisturbanceAccelDeg() const { return DisturbanceOut.load(std::memory_order_relaxed); }

	/** cm: yakıt çalkantısı genliği. */
	UFUNCTION(BlueprintPure, Category = "Flight")
	float GetSloshAmplitudeCm() const { return SloshOut.load(std::memory_order_relaxed); }

	/** Ay: 162, Dünya: 981, yörünge/kenetlenme: 0 (cm/s²). */
	UFUNCTION(BlueprintCallable, Category = "Flight|Environment")
	void SetGravity(FVector Direction, float AccelCmPerSec2);

	// ---- Okumalar ----

	/** Motorun GERÇEK gazı (0..1); komuttan gecikmeli gelir. */
	UFUNCTION(BlueprintPure, Category = "Flight")
	float GetActualThrottle() const { return ActualThrottle.load(std::memory_order_relaxed); }

	/** RCS kullanım yoğunluğu 0..1 (yakıt tüketimi ve ses için). */
	UFUNCTION(BlueprintPure, Category = "Flight")
	float GetRCSActivity() const { return RCSActivity.load(std::memory_order_relaxed); }

	UFUNCTION(BlueprintPure, Category = "Flight")
	float GetMaxMainThrustN() const { return MaxMainThrustN; }

	/** kg. Yakıtla birlikte azalan güncel kütle. */
	float GetCurrentMass() const { return CurrentMassKg.load(std::memory_order_relaxed); }

	UFUNCTION(BlueprintPure, Category = "Flight")
	FVector GetGravityDirection() const { return GravityDirection.GetSafeNormal(UE_SMALL_NUMBER, FVector::DownVector); }

	UFUNCTION(BlueprintPure, Category = "Flight")
	float GetGravityAccel() const { return GravityAccel; }

	UFUNCTION(BlueprintPure, Category = "Flight")
	bool HasGravity() const { return GravityAccel > KINDA_SMALL_NUMBER; }

	UPrimitiveComponent* GetBody() const { return Body; }

protected:
	virtual void BeginPlay() override;

	/** true: kuvvetler her fizik alt adımında (önerilen). false: oyun karesinde. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Simulation")
	bool bUseAsyncPhysicsTick = true;

	// ---- Ortam ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Environment")
	FVector GravityDirection = FVector(0.0, 0.0, -1.0);

	/** cm/s². Ay = 162. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Environment", meta = (ClampMin = "0.0"))
	float GravityAccel = 162.f;

	// ---- Ana motor ----
	/** Newton. Apollo LM iniş motoru ~45 kN. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Main Engine", meta = (ClampMin = "0.0"))
	float MaxMainThrustN = 45000.f;

	/** Motor çalışırken en düşük gaz (LM: ~%10). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Main Engine", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float MinThrottle = 0.1f;

	/** Bu değerin altındaki komut "motor kapalı" sayılır. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Main Engine", meta = (ClampMin = "0.0", ClampMax = "0.5"))
	float ThrottleDeadzone = 0.03f;

	/** Gazın saniyedeki en yüksek değişimi (motor tepki gecikmesi). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Main Engine", meta = (ClampMin = "0.1"))
	float ThrottleResponseRate = 1.6f;

	/** Gövde uzayında itki yönü (aracı ittiği yön). İniş modülü için +Z. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Main Engine")
	FVector MainThrustAxis = FVector(0.0, 0.0, 1.0);

	// ---- RCS: dönme ----
	/** Çubuk tam itiliyken istenen açısal hız (derece/sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|RCS", meta = (ClampMin = "0.1"))
	float MaxRotationRateDeg = 14.f;

	/** RCS'in üretebildiği en yüksek açısal ivme (derece/sn²). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|RCS", meta = (ClampMin = "0.1"))
	float MaxAngularAccelDeg = 11.f;

	/** Hız hatası -> ivme kazancı (1/sn). Yüksek = daha sert tepki. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|RCS", meta = (ClampMin = "0.1"))
	float RateGain = 4.f;

	/** Bu hatanın altında RCS ateşlemez (derece/sn); yakıtı ve titreşimi korur. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|RCS", meta = (ClampMin = "0.0"))
	float RateDeadbandDeg = 0.15f;

	/**
	 * Yönelim tutma (LM DAP "ATT HOLD"): çubuk bırakılıp dönüş durunca yönelim kaydedilir ve
	 * hata ölü bandı aşınca RCS geri döndürür. Kapalıysa yalnızca hız tutulur (kalıntı kayma).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|RCS")
	bool bAttitudeHold = true;

	/** Derece: yönelim ölü bandı (DAP ince/kaba: 0.3 / 5). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|RCS", meta = (ClampMin = "0.0"))
	float AttitudeDeadbandDeg = 0.3f;

	/** Yönelim hatası -> hız komutu kazancı (1/sn) ve tutma için en büyük hız (derece/sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|RCS", meta = (ClampMin = "0.0"))
	float AttitudeHoldGain = 0.6f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|RCS", meta = (ClampMin = "0.1"))
	float AttitudeHoldMaxRateDeg = 2.5f;

	/** Eksen yönü ters hissedilirse ilgili bileşeni -1 yapın (X roll, Y pitch, Z yaw). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|RCS")
	FVector RotationInputSign = FVector(-1.0, 1.0, 1.0);   // UE: +X ekseninde artı dönüş sola yatırır; çubuk sağ = sağa yatış

	// ---- Gelişmiş dinamik (atalet, ağırlık merkezi, gimbal, çalkantı) ----
	/** Kapalıysa eski ivme tabanlı basit model. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics")
	bool bAdvancedDynamics = true;

	/** m. Atalet yarıçapı: I = m·k². Kütle düştükçe RCS aynı torkla daha sert döndürür. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics", meta = (ClampMin = "0.3"))
	float RadiusOfGyrationM = 1.6f;

	/** cm, gövde X/Y: ağırlık merkezinin itki ekseninden yanal kaçıklığı (tanklar dolu / boş). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics")
	FVector2D CGOffsetFullCm = FVector2D(1.5, -1.0);
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics")
	FVector2D CGOffsetEmptyCm = FVector2D(-3.5, 4.5);

	/** cm. Ağırlık merkezinden motor gimbal noktasına uzaklık. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics", meta = (ClampMin = "10.0"))
	float GimbalArmCm = 230.f;

	/** Gimbal trim hızı (derece/sn). Gerçek iniş motoru ~0.2: hızlı değişimlere yetişemez. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics", meta = (ClampMin = "0.01"))
	float GimbalTrimRateDeg = 0.2f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics", meta = (ClampMin = "0.0"))
	float GimbalMaxDeg = 6.f;

	/** Yakıt çalkantısı: doğal frekans (Hz), sönüm oranı ve çalkalanan itici oranı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics", meta = (ClampMin = "0.05"))
	float SloshFrequencyHz = 0.35f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics", meta = (ClampMin = "0.0"))
	float SloshDamping = 0.04f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float SloshMassFraction = 0.25f;

	/** Ani itki değişiminin çalkantıyı uyarma kazancı (cm / (m/s³)). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics", meta = (ClampMin = "0.0"))
	float SloshThrottleGain = 22.f;

	/** Gövde dönüş ivmesinin çalkantıyı uyarma kazancı (cm / (rad/s²)). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics", meta = (ClampMin = "0.0"))
	float SloshRotationGain = 120.f;

	/** cm: çalkantı genliği sınırı (tank duvarı). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|Dynamics", meta = (ClampMin = "1.0"))
	float SloshMaxCm = 30.f;

	// ---- RCS: öteleme ----
	/** cm/s². Kenetlenme için ince öteleme ivmesi. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Flight|RCS", meta = (ClampMin = "0.0"))
	float RCSTranslationAccel = 25.f;

public:
	/** Aracın tutulma biçimi. Sinematik / yörünge sahneleri aracı böyle sabitler; her kare hız sıfırlamak yerçekimi yüzünden kayma ve sıçrama yapıyordu. */
	enum class EHold : uint8 { None, Position, Full };
	/** Easy Drive: bilgisayar eğimi daha çabuk kurar (itici gücü değişmez, yalnız istenen dönüş hızı). */
	void SetQuickTilt(bool bOn) { bQuickTilt.store(bOn, std::memory_order_relaxed); }
	bool IsHeldFull() const { return HoldMode.load(std::memory_order_relaxed) == static_cast<uint8>(EHold::Full); }
	void SetHold(EHold InHold) { HoldMode.store(static_cast<uint8>(InHold), std::memory_order_relaxed); }

	/** İniş takımı yüzeyde: RCS yönelim tutmayı bırakır, takım sönümler, araç durulunca park eder. Gaz verilince çözülür. */
	void SetSurfaceContact(bool bContact) { bSurfaceContact.store(bContact, std::memory_order_relaxed); if (!bContact) { bParked.store(false, std::memory_order_relaxed); } }
	bool IsParked() const { return bParked.load(std::memory_order_relaxed); }

private:
	/** Tek bir fizik adımı için kuvvet ve tork üretir (dünya uzayı). */
	void StepFlight(float DeltaTime, const FQuat& Rotation, const FVector& AngularVelocityWorld,
		FVector& OutForce, FVector& OutTorque);

	UPROPERTY(Transient)
	TObjectPtr<UPrimitiveComponent> Body;

	/** Fizik gövdesinin sabit kütlesi (kg) ve yerel eylemsizlik tensörü (kg·cm²). */
	float BodyMassKg = 1.f;
	FVector BodyInertia = FVector::OneVector;

	// Oyun iş parçacığı yazar, fizik adımı okur.
	mutable FCriticalSection InputLock;
	FSpacecraftFlightInput SharedInput;
	std::atomic<float> CurrentMassKg{ 0.f };
	std::atomic<float> ReferenceMassKg{ 0.f };
	std::atomic<float> PropellantKg{ -1.f };
	std::atomic<float> InitialPropellantKg{ 0.f };
	std::atomic<float> ThrustScale{ 1.f };
	std::atomic<float> GimbalOutX{ 0.f };
	std::atomic<float> GimbalOutY{ 0.f };
	std::atomic<float> DisturbanceOut{ 0.f };
	std::atomic<float> SloshOut{ 0.f };
	std::atomic<float> RCSAuthority{ 1.f };

	// Yalnızca fizik adımında değişir.
	float SimThrottle = 0.f;
	float PrevThrustAccel = 0.f;          // m/s²
	FVector2D GimbalDeg = FVector2D::ZeroVector;
	FVector2D Slosh = FVector2D::ZeroVector;      // cm
	FVector2D SloshRate = FVector2D::ZeroVector;  // cm/s
	FVector PrevAngularAccel = FVector::ZeroVector;
	FQuat HoldAttitude = FQuat::Identity;
	bool bHoldValid = false;
	float QuietTime = 0.f;

	// Fizik adımı yazar, oyun iş parçacığı okur.
	std::atomic<float> ActualThrottle{ 0.f };
	std::atomic<float> RCSActivity{ 0.f };
	std::atomic<uint8> HoldMode{ 0 };
	std::atomic<bool> bQuickTilt{ false };
	std::atomic<bool> bSurfaceContact{ false };
	std::atomic<bool> bParked{ false };
};
