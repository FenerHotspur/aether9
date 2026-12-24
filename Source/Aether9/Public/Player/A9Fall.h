// A9Fall.h
// Ay yüzeyinde tökezleme ve düşme. Senaryo değildir: hız, eğim, adımın yeri, taşınan yük ve ışık belirler; önce bakış sallanır (işaret), yavaşlayan kurtulur.
// Oyuncunun gövdesi yoktur (sahibin kararı): düşüş gözün gerçek düşüşü (1,62 m/s2), elin vizöre gidişi ve soluk ile anlatılır. Kalkmak oyuncunun elindedir.
// Ölçek: a9.Sarsinti (0-100) yatış ve salınımı küçültür. Sınama: a9.Dusme durum | dusur <m/s> <0|1 kaya> | hasar <0-1>
#pragma once

#include "Components/ActorComponent.h"
#include "CoreMinimal.h"
#include "Health/A9SuitHull.h"
#include "A9Fall.generated.h"

class UA9VisorDust;

UCLASS()
class AETHER9_API UA9Fall : public UActorComponent
{
	GENERATED_BODY()

public:
	enum class EState : uint8 { Walk, Stumble, Falling, Down, Kneel, Rise };

	FA9SuitHull Hull;

	/** Her adımda: hız (cm/s), gidilen yön, eğim (derece, + iniş), önündeki basamak (cm), kaya mı, zorlaştıran kat (yük, karanlık, yorgunluk). */
	void OnStep(double Speed, const FVector& Way, double DownSlope, double Edge, bool bRock, double Harder);
	/** Oyuncunun isteğini süzer. Kalkma tuşu: E ya da ileri. */
	void Filter(FVector2D& Move, bool& bRun, bool& bJump, bool& bUse);
	void Step(float Dt, bool bOnGround, double SafeHoleMm);
	/** Düşmeyi başlatır. */
	void Drop(double Speed, bool bRock);

	bool IsDown() const { return State >= EState::Falling; }
	/** Yürüme hızının çarpanı: kalktıktan sonra aksar. */
	float Pace() const;
	FVector EyeOffset() const { return FVector(0.0, 0.0, Drop0); }
	FRotator EyeTurn() const;
	/** 0..1: soluk ve kalp için. */
	float Stress() const { return Fear; }
	/** Yama: basılı tutulan süre, 0..1; tutulmuyorsa 0. */
	float Patching() const { return PatchT / FA9SuitHull::PatchSeconds; }
	void HoldPatch(float Dt, bool bHeld);
	FString Prompt() const;
	FString Debug() const;
	int32 Falls = 0, Saves = 0;

	TWeakObjectPtr<UA9VisorDust> Visor;
	/** Kask içi ses ve telsiz için: olayın adı ve gücü. */
	TFunction<void(const TCHAR*, float)> OnSound;
	TFunction<void(const TCHAR*)> OnNote;

	static bool SelfTest(FString& Out);

private:
	void Go(EState S);
	EState State = EState::Walk;
	float T = 0.f, Clock = 0.f, Unsteady = 0.f, Limp = 0.f, Fear = 0.f, PatchT = 0.f, WarnIn = 0.f, Hiss = 0.f;
	double Drop0 = 0.0, DropV = 0.0, FallSpeed = 0.0, HitMax = 9.0;
	float PitchNow = 0.f, RollNow = 0.f, Side = 1.f;
	bool bRockHit = false, bUp = false, bSlow = false, bReached = false;
};
