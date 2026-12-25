// A9BaseEar.cpp
// Metalden dinlemek (IMMERSIVE_SYSTEMS, 3): boşlukta ses yoktur, ama kask duvara değince titreşim katıdan geçer.
// Duvara yaklaş, dur ve bak: kask hafifçe dayanır, içeridekiler duyulur. Elektrik yoksa pompa susar. Aşınma, panel haber vermeden önce vuruş olarak duyulur,
// kaçak tıslar; ses kaynağına (servis paneline) yaklaştıkça güçlenir. Duyulan yapı erken bakıma alınabilir. Duyulan her şey benzetimdeki gerçek durumdur.

#include "Moonbase/A9BaseSite.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "Gamepad/A9Gamepad.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Ear, Log, All);

float A9Ear::Knock(float Wear) { return Wear < EarlyWear ? 0.f : FMath::Clamp(0.22f + 0.78f * (Wear - EarlyWear) / (1.f - EarlyWear), 0.f, 1.f); }

float A9Ear::Carry(double Cm) { return static_cast<float>(FMath::Clamp(FMath::Pow(150.0 / FMath::Max(150.0, Cm), 0.7), 0.12, 1.0)); }

bool A9Ear::SelfTest(FString& Out)
{
	bool bOk = Knock(0.f) == 0.f && Knock(EarlyWear - 0.01f) == 0.f && Knock(EarlyWear + 0.001f) > 0.2f && FMath::IsNearlyEqual(Knock(1.f), 1.f, 1.e-3f);
	for (float W = EarlyWear; W < 0.99f; W += 0.05f) { bOk = bOk && Knock(W + 0.05f) > Knock(W); }
	bOk = bOk && FMath::IsNearlyEqual(Carry(50.0), 1.f, 1.e-3f) && Carry(400.0) < Carry(200.0) && Carry(1.0e6) > 0.11f;
	Out = FString::Printf(TEXT("%%20 aşınma %.2f, %%60 %.2f; 4 m ötede %.2f"), Knock(0.2f), Knock(0.6f), Carry(400.0));
	return bOk;
}

void AA9BaseSite::TickEar(float Dt)
{
	static const TCHAR* const Names[3] = { TEXT("SW_DL_Pompa"), TEXT("SW_DL_Sizinti"), TEXT("SW_DL_Vurus") };
	AA9SurfaceAstronaut* W = Who.Get();
	UCameraComponent* E = W ? W->GetEye() : nullptr;
	int32 At = -1;
	FVector Point = FVector::ZeroVector;
	if (E && W->IsActive() && !W->IsBreathing() && !W->IsDriving() && !IsAway() && W->GetVelocity().SizeSquared() < 400.0)
	{
		FHitResult H;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Ear), false, W);
		const FVector From = E->GetComponentLocation();
		if (GetWorld()->LineTraceSingleByChannel(H, From, From + E->GetForwardVector() * 72.0, ECC_Pawn, Q))
		{
			for (int32 i = 0; i < A9Base::N && At < 0; ++i)
			{
				const UPrimitiveComponent* C = H.GetComponent();
				if ((Shell.IsValidIndex(i) && Shell[i] == C) || (Fit.IsValidIndex(i) && Fit[i] == C) || (HatchOut.IsValidIndex(i) && HatchOut[i] == C)) { At = i; }
			}
			Point = H.ImpactPoint;
		}
	}
	if (EarAt >= 0 && EarAt != At) { EarAt = -1; EarHold = 0.f; }
	EarHold = At >= 0 ? EarHold + Dt : 0.f;
	const bool bTouch = EarHold > 0.45f;
	if (W) { W->Lean = FMath::FInterpTo(W->Lean, bTouch ? 1.f : 0.f, Dt, 5.f); }
	if (bTouch && EarAt != At)
	{
		EarAt = At;
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Moonbase/Audio/SW_DL_Temas.SW_DL_Temas"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, 0.7f); }
		A9Gamepad::Kick(this, 0.18f, 0.05f);
		UE_LOG(LogA9Ear, Display, TEXT("[A9] Kask duvarda: %s, aşınma %.2f, arıza %d"), A9Base::Buildings()[At].Code, A9Base::WearOf(Rec(), At), Rec().Buildings[At].Fault);
	}

	float Want[3] = { 0.f, 0.f, 0.f };
	if (bTouch && Rec().Buildings.IsValidIndex(At))
	{
		const FA9BaseRecord& B = Rec();
		const FA9BaseBuilding& X = B.Buildings[At];
		const EA9Fault F = static_cast<EA9Fault>(X.Fault);
		const EA9Fault Kind = A9Base::FaultKind(At);
		const float Near = A9Ear::Carry(FVector::Dist2D(Local(At, Point), Service(At)));
		if (A9Base::Powered(B, static_cast<EA9Building>(At))) { Want[0] = 0.55f; }
		// Kapı contası aşınırken önce ince bir sızıntı, sonra kaçak duyulur; diğerlerinde yatak vurur. Toz ses çıkarmaz.
		const float K = F != EA9Fault::None ? 1.f : A9Ear::Knock(A9Base::WearOf(B, At));
		if (Kind == EA9Fault::Leak && X.PressureKpa > 1.f) { Want[1] = K * Near; }
		else if (Kind == EA9Fault::Wear || Kind == EA9Fault::Drift) { Want[2] = Want[0] > 0.f ? K * Near : 0.f; }
		if (EarHold > 2.5f && K > 0.f && Kind != EA9Fault::Dust) { Heard |= 1u << At; }
	}
	Ear.SetNum(3);
	for (int32 k = 0; k < 3; ++k)
	{
		UAudioComponent* A = Ear[k];
		if (!A)
		{
			if (Want[k] <= 0.f) { continue; }
			USoundWave* S = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Moonbase/Audio/%s.%s"), Names[k], Names[k]), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!S) { continue; }
			S->bLooping = true;
			A = NewObject<UAudioComponent>(this);
			A->SetSound(S);
			A->bAutoActivate = false;
			A->bAllowSpatialization = false;
			A->SetupAttachment(Root);
			A->RegisterComponent();
			Ear[k] = A;
			EarVol[k] = 0.f;
		}
		// Kask çekilince ses hemen kesilir: aradaki yol koptu.
		EarVol[k] = bTouch ? FMath::FInterpTo(EarVol[k], Want[k], Dt, 7.f) : FMath::Max(0.f, EarVol[k] - Dt * 12.f);
		if (EarVol[k] > 0.004f) { if (!A->IsPlaying()) { A->Play(); } A->SetVolumeMultiplier(EarVol[k]); }
		else if (A->IsPlaying()) { A->Stop(); }
	}
}

void AA9BaseSite::EarTest(int32 I, float Wear)
{
	AA9SurfaceAstronaut* W = Who.Get();
	if (!W || I < 0 || I >= A9Base::N || !Rec().Buildings.IsValidIndex(I)) { return; }
	if (Wear >= 0.f) { Rec().Buildings[I].Wear = Wear; }
	// Yapının çevresinde dolaşılır; servis paneline en yakın açık duvarın önüne durulur.
	const FTransform T = Place(I);
	const FVector Mid = T.GetLocation(), Desk = T.TransformPosition(Service(I));
	FHitResult H;
	double Best = 1.0e9;
	for (int32 k = 0; k < 48; ++k)
	{
		const FVector D = FRotator(0.0, k * 7.5, 0.0).Vector();
		for (const double High : { 165.0, 120.0 })
		{
			FHitResult X;
			FCollisionQueryParams Q(SCENE_QUERY_STAT(A9EarTest), false, W);
			const FVector Out = Mid + D * 2600.0, From(Out.X, Out.Y, GroundZ(Mid) + High), To(Mid.X, Mid.Y, GroundZ(Mid) + High);
			if (!GetWorld()->LineTraceSingleByChannel(X, From, To, ECC_Pawn, Q)) { continue; }
			const UPrimitiveComponent* C = X.GetComponent();
			const bool bMine = (Shell.IsValidIndex(I) && Shell[I] == C) || (Fit.IsValidIndex(I) && Fit[I] == C) || (HatchOut.IsValidIndex(I) && HatchOut[I] == C);
			const double Far = FVector::Dist2D(X.ImpactPoint, Desk);
			if (bMine && Far < Best) { Best = Far; H = X; }
		}
	}
	if (H.bBlockingHit)
	{
		const FVector D = (H.TraceEnd - H.TraceStart).GetSafeNormal2D(), P = H.ImpactPoint - D * 42.0;
		W->SetActorLocation(FVector(P.X, P.Y, GroundZ(P) + 98.0), false, nullptr, ETeleportType::TeleportPhysics);
		W->FaceYaw(static_cast<float>(D.Rotation().Yaw));
		W->FacePitch(0.f);
	}
	UE_LOG(LogA9Ear, Display, TEXT("[A9] Dinleme sınaması %s: %s, aşınma %.2f, ses %.2f / %.2f / %.2f, duyuldu %d"), A9Base::Buildings()[I].Code, H.bBlockingHit ? *GetNameSafe(H.GetComponent()) : TEXT("duvar yok"), A9Base::WearOf(Rec(), I), EarVol[0], EarVol[1], EarVol[2], (Heard >> I) & 1);
}
