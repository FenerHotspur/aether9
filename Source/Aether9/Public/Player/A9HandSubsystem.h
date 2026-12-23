// A9HandSubsystem.h
// Oyuncunun elleri: yalnız iki eldiven ve kısa bilek, gövde yok. Yeni bir etkileşim sistemi DEĞİLDİR: şalterlerin (ABaseCockpitSwitch) odağını,
// hareketli parçasını ve gerçek değerini okur, eli o parçaya götürür. Kamera, girdi, arayüz ve şalter mantığı değişmez.
// Poz, dokunulan parçaya göre seçilir (düğme, kollu şalter, kadran, kapak); parmaklar kemik kemik hesaplanır (UPoseableMeshComponent).
//
// CVar: a9.Eller 0|1     Sınama: a9.ElDene <SwitchId> [bas]

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9HandSubsystem.generated.h"

class AA9SurfaceAstronaut;
class AAstronautPawn;
class ABaseCockpitSwitch;
class UCameraComponent;
class UPoseableMeshComponent;
class UStaticMeshComponent;

/** Tutuş biçimi. */
enum class EA9Grip : uint8 { Rest, Ready, Press, Pinch, Knob, Lift, Carry, Count };

/** Parmak açıları, derece: işaret, orta, yüzük, serçe, başparmak x üç eklem; ve başparmağın avuca dönmesi. */
struct FA9HandPose
{
	float Bend[15] = {};
	float Oppose = 0.f;
	static FA9HandPose Of(EA9Grip G);
	void Blend(const FA9HandPose& To, float A);
};

/** Bir elin iskelet hesabı: sınanabilir, dünyadan bağımsız. Uzay: el bileşeni, cm; +X parmaklar, +Z el sırtı. */
struct AETHER9_API FA9HandRig
{
	static constexpr int32 Bones = 16;                 // 0 el, 1-3 işaret, 4-6 orta, 7-9 yüzük, 10-12 serçe, 13-15 başparmak
	static const TCHAR* BoneName(int32 I);
	/** Duruş pozunda eklem ve uç (sağ el). */
	static FVector Joint(int32 I, bool bLeft);
	static FVector Tip(int32 I, bool bLeft);
	/** Her kemiğin duruş pozuna göre dönüşümü (bileşen uzayında). */
	static void Solve(const FA9HandPose& P, bool bLeft, FTransform (&OutDelta)[Bones]);
};

UCLASS()
class AETHER9_API UA9HandSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Sınama: başı şaltere çevirir, istenirse basar. */
	void Try(const FString& SwitchId, bool bPress);
	static bool SelfTest(FString& Out);

private:
	struct FHand
	{
		FTransform At;                 // kamera uzayı
		FA9HandPose Pose;
		TWeakObjectPtr<ABaseCockpitSwitch> Target;
		EA9Grip Grip = EA9Grip::Rest;
		float Touch = 0.f;             // 0 parçanın önünde bekler, 1 dokunur
		float Hold = 0.f;              // hareketten sonra elin parçada kaldığı süre
		float LastValue = 0.f;
		float KnobFrom = 0.f;
		float Use = 0.f;               // > 0: el işte; bitince çekilir. Eller yalnız kullanırken görünür
		float Shown = 0.f;
		bool bPlaced = false;
	};
	/** bOuter: Ay yüzeyi eldiveni; değilse kabin içi basınç eldiveni. */
	bool Build(APawn* Body, UCameraComponent* View, bool bOuter);
	void Drive(int32 Side, AAstronautPawn* Pilot, ABaseCockpitSwitch* Want, float Dt);
	/** Ay yüzeyi: eller giysiyle birlikte önde durur, yük taşırken iki yanından tutar, kullanma anında sağ el uzanır. */
	void Walk(int32 Side, AA9SurfaceAstronaut* Walker, float Dt);
	void Settle(FHand& H, const FTransform& Goal, EA9Grip Grip, float Half, float Dt);
	void Apply(int32 Side);

	UPROPERTY(Transient) TObjectPtr<UPoseableMeshComponent> Meshes[2];     // 0 sağ, 1 sol
	FTransform RefPose[2][FA9HandRig::Bones];
	TWeakObjectPtr<APawn> Owner;
	FHand Hands[2];
	TWeakObjectPtr<ABaseCockpitSwitch> TryAt;
	float TryIn = -1.f, TryRelease = -1.f;
	bool bTryPress = false, bFailed = false;
	float Clock = 0.f;
};
