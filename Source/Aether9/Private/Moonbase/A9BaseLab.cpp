// A9BaseLab.cpp
// SCI-02'nin içi: altı deney birimi duvar boyunca, teleskop cam kubbenin altında. Modeller Tools/a9_lab_mesh.py.

#include "Moonbase/A9BaseSite.h"

#include "Components/StaticMeshComponent.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "Living/A9LivingMoon.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Moonbase/A9Lab.h"
#include "Semiotic/A9Semiotic.h"

namespace
{
	constexpr int32 LabAt = static_cast<int32>(EA9Building::Science);
	constexpr double LabFloor = 30.0, Pivot = 120.0, TubeLowest = 36.0;      // cm; tüpün kubbeden geçebildiği en alçak açı
}

void AA9BaseSite::TickLab(float Dt)
{
	const FA9BaseRecord& B = Rec();
	if (B.Buildings[LabAt].Unpacked < 1.f || !Who.IsValid()) { return; }
	const FTransform T = Place(LabAt);
	if (LabParts.Num() == 0)
	{
		auto Put = [this](const FString& N, const FTransform& W, bool bSolid) -> UStaticMeshComponent*
		{
			UStaticMeshComponent* C = FaultPart(*FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/%s.%s"), *N, *N));
			C->SetWorldTransform(W);
			if (bSolid) { C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); } else { C->SetCastShadow(false); }
			LabParts.Add(C);
			return C;
		};
		for (int32 k = 0; k < A9Lab::Count; ++k)
		{
			const A9Lab::FBench& Q = A9Lab::Bench(k);
			const FTransform W = FTransform(FRotator(0.0, Q.Angle, 0.0), FRotator(0.0, Q.Angle, 0.0).Vector() * Q.Radius + FVector(0, 0, LabFloor)) * T;
			UStaticMeshComponent* C = Put(Q.Mesh, W, true);
			LabGlow.Add(C->CreateDynamicMaterialInstance(0));
			if (k == A9Lab::Physics || k == A9Lab::Botany) { Put(FString(Q.Mesh) + TEXT("Cam"), W, false); }
		}
		LabTube = Put(TEXT("SM_LB_Teleskop2"), FTransform(FVector(0, 0, LabFloor + Pivot)) * T, true);
	}
	const bool bLit = A9Base::Running(B, EA9Building::Science) && (A9Base::PowerMade(B) > 0.f || B.BatteryKwh > 1.f);
	LabHeat = FMath::FInterpTo(LabHeat, bLit ? 1.f : 0.f, Dt, 1.5f);
	for (UMaterialInstanceDynamic* D : LabGlow) { if (D) { D->SetScalarParameterValue(TEXT("Acik"), LabHeat); } }
	if (LabTube)
	{
		// Tüp Dünya'yı izler; Dünya kubbenin altında kalıyorsa tüp en alçak açısında durur ve ışığı damdaki aynadan (çölostat) alır.
		FRotator R = LabEarth().Rotation();
		R.Pitch = FMath::Clamp(R.Pitch, TubeLowest, 88.0);
		LabTube->SetWorldRotation(FMath::RInterpTo(LabTube->GetComponentRotation(), R, Dt, 0.8f));
	}
	if (bLabView && ViewHold <= 0.f && (LabNear(Who->GetActorLocation()) != A9Lab::Telescope || !bLit)) { bLabView = false; ShowView(false, FVector::ZeroVector, FVector::ZeroVector); }
}

FVector AA9BaseSite::LabEarth() const
{
	const UA9LivingMoonSubsystem* M = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	return M ? M->EarthDirection().GetSafeNormal() : FVector(0.6, 0.0, 0.8);
}

int32 AA9BaseSite::LabNear(const FVector& P) const
{
	if (LabParts.Num() == 0 || !A9Base::Running(Rec(), EA9Building::Science)) { return -1; }
	const FVector L = Local(LabAt, P);
	if (FVector2D(L).Size() > 480.0) { return -1; }
	int32 Best = -1;
	double Near = 135.0;
	for (int32 k = 0; k < A9Lab::Count; ++k)
	{
		const A9Lab::FBench& Q = A9Lab::Bench(k);
		// Durulan yer: birimin önü. Teleskopta göz merceği tüpün arkasındadır.
		const FVector Front = k == A9Lab::Telescope ? -FRotator(0.0, (Place(LabAt).InverseTransformVectorNoScale(LabEarth())).Rotation().Yaw, 0.0).Vector() * 105.0 : FRotator(0.0, Q.Angle, 0.0).Vector() * (Q.Radius - Q.Reach - 60.0);
		const double D = FVector::Dist2D(L, Front);
		if (D < Near) { Near = D; Best = k; }
	}
	return Best;
}

FString AA9BaseSite::LabPrompt(const FVector& P) const
{
	const int32 K = LabNear(P);
	if (K < 0) { return FString(); }
	const FA9BaseRecord& B = Rec();
	if (K == A9Lab::Telescope) { return bLabView ? TEXT("E: Leave the telescope") : TEXT("E: Look at the Earth"); }
	if (A9Lab::IsReady(B, K)) { return TEXT("E: Read the result"); }
	if (B.Lab.Run[K] >= 0.f) { return FString::Printf(TEXT("EXPERIMENT RUNNING   %.0f h left"), A9Lab::Bench(K).Hours - B.Lab.Run[K]); }
	const FString Why = A9Lab::CanStart(B, K);
	return Why.IsEmpty() ? FString(TEXT("E: ")) + A9Lab::Bench(K).Start : Why;
}

bool AA9BaseSite::LabUse(const FVector& P)
{
	const int32 K = LabNear(P);
	if (K < 0) { return false; }
	FA9BaseRecord& B = Rec();
	if (K == A9Lab::Telescope)
	{
		bLabView = !bLabView;
		const FVector E = Place(LabAt).TransformPosition(FVector(0, 0, 720.0));
		ShowView(bLabView, E, E + LabEarth() * 100000.0, 3.2f);       // Dünya Ay'dan yaklaşık iki derece genişliktedir
		Sound(TEXT("SW_EX_Bip"), 0.35f);
		if (bLabView && B.Lab.Done[K]++ == 0) { B.Science += 2.f; Save(true); }
		return true;
	}
	if (!A9Lab::IsReady(B, K))
	{
		if (!A9Lab::Start(B, K)) { A9Semiotic::Play(this, EA9Tone::Refused); Tell(B.Lab.Run[K] >= 0.f ? FString(TEXT("The experiment is running")) : A9Lab::CanStart(B, K), 5.f); return true; }
		Sound(TEXT("SW_EX_Kayit"), 0.4f);
		if (!A9Lab::IsReady(B, K)) { Tell(TEXT("The experiment has started. The result waits here"), 6.f); Save(true); return true; }
	}
	Tell(A9Lab::Collect(B, K), 12.f);
	Sound(TEXT("SW_EX_Ornek"), 0.6f);
	Save(true);
	return true;
}

FString AA9BaseSite::LabTest(const TArray<FString>& Args)
{
	const int32 K = Args.Num() > 1 ? FCString::Atoi(*Args[1]) : 0;
	const A9Lab::FBench& Q = A9Lab::Bench(K);
	const FTransform T = Place(LabAt);
	if (Args.Num() > 0 && Args[0] == TEXT("bak"))
	{
		// Girenin gözünden birime bakış.
		const FVector D = FRotator(0.0, Q.Angle, 0.0).Vector();
		const FVector E = K == A9Lab::Telescope ? FVector(230.0, -190.0, 195.0) : D * (Q.Radius - 235.0) + FVector(-D.Y, D.X, 0.0) * 60.0 + FVector(0, 0, 192.0);
		ShowView(true, T.TransformPosition(E), T.TransformPosition(D * Q.Radius + FVector(0, 0, K == A9Lab::Telescope ? 170.0 : 128.0)), 78.f);
		ViewHold = 9.f;
	}
	else if (Args.Num() > 0 && Args[0] == TEXT("oda")) { ShowView(true, T.TransformPosition(FVector(440.0, 0.0, 205.0)), T.TransformPosition(FVector(-300.0, 0.0, 130.0)), 95.f); ViewHold = 9.f; }
	else if (Args.Num() > 0 && Args[0] == TEXT("kullan") && Who.IsValid())
	{
		const FVector At = T.TransformPosition(K == A9Lab::Telescope ? -FRotator(0.0, T.InverseTransformVectorNoScale(LabEarth()).Rotation().Yaw, 0.0).Vector() * 105.0 : FRotator(0.0, Q.Angle, 0.0).Vector() * (Q.Radius - Q.Reach - 60.0));
		const FString Before = LabPrompt(At);
		const bool bDid = LabUse(At);
		if (K == A9Lab::Telescope && bLabView) { ViewHold = 9.f; }
		return FString::Printf(TEXT("birim %d '%s' -> %d, '%s', sonra '%s'"), K, *Before, bDid ? 1 : 0, *NoticeText, *LabPrompt(At));
	}
	return FString::Printf(TEXT("birim %d, parça %d, Dünya yüksekliği %.0f derece"), K, LabParts.Num(), LabEarth().Rotation().Pitch);
}
