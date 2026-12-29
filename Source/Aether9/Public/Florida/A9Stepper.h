// A9Stepper.h : yeni haritadaki her insanın yürüyüşü. Adım gerçek insan kaydındandır (FA9Gait); basan ayak yerinden oynamaz, zemin gerçek çarpışmadan okunur.
// Hesap A9ExpeditionStaff.cpp'deki sınanmış yürüyüştür (o dosya eski üssündür, değiştirilmedi).
#pragma once

#include "CoreMinimal.h"
#include "Crew/A9CrewBody.h"

struct AETHER9_API FA9Stepper
{
	FVector P = FVector::ZeroVector;      // gövdenin yerdeki izi, cm
	double Yaw = 0.0, Speed = 0.0, Up = 0.0;
	/** Yerine koyar (görülmezken). */
	void Set(const FVector& At, double Face) { P = At; Up = At.Z; Yaw = Face; Speed = Phase = Gait = 0.0; bFirst = true; }
	/** To'ya yürür, varınca Face'e döner. Ayakları ve kalçayı yazar. Varıp döndüyse true. */
	bool Go(float Dt, const AA9CrewBody& Body, const FVector& To, double Face, double Top, TFunctionRef<double(const FVector&)> Floor, FA9BodyAct& Act, FVector& Hips);
	bool Moving() const { return Speed > 6.0; }

private:
	FVector Foot[2], Plant[2], From[2], Lock[2];
	double Phase = 0.0, Gait = 0.0; float Step[2] = { 1.f, 1.f }; bool bLock[2] = { false, false }, bFirst = true;
};
