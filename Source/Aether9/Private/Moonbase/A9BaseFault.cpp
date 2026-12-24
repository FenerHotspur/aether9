// A9BaseFault.cpp
// Arızalar gözle görülür: her yapının hizmet noktasında bir direk durur. Lambası arızanın türünü söyler, kutusu yalnız elektrik arızasında açılır,
// sızan kapı contasından buz taneleri düz çizgide fışkırır (boşlukta sis kıvrılmaz). Eşya sahibin tasarımı (Tools/a9_alet6_mesh.py).
// Lamba benzetimdeki gerçek arızayı gösterir (A9BaseSim, FA9BaseBuilding::Fault); kendi başına yanmaz.

#include "Moonbase/A9BaseSite.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Fault, Log, All);

namespace
{
	/** Lamba yaprağındaki göz: MASTER ALARM, CABIN LEAK, O2 LOW, FUEL CRIT, POWER FAIL, THERMAL, COMMS LOST, FIRE. */
	int32 LampOf(EA9Fault F) { return F == EA9Fault::Leak ? 1 : (F == EA9Fault::Dust ? 4 : (F == EA9Fault::Drift ? 6 : 5)); }
	bool IsRed(EA9Fault F) { return F == EA9Fault::Leak || F == EA9Fault::Drift; }
}

UStaticMeshComponent* AA9BaseSite::FaultPart(const TCHAR* Path)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Fault, Error, TEXT("[A9] EKSIK VARLIK: %s"), Path); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(Root);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetLightingChannels(true, true, false);
	C->RegisterComponent();
	return C;
}

void AA9BaseSite::TickFaults(float Dt)
{
	if (Posts.Num() == 0) { Posts.SetNum(A9Base::N); }
	for (int32 i = 0; i < A9Base::N; ++i)
	{
		const FA9BaseBuilding& X = Rec().Buildings[i];
		FA9FaultPost& F = Posts[i];
		if (!F.Box)
		{
			FVector P;
			if (i == static_cast<int32>(EA9Building::Landing) || X.State < static_cast<uint8>(EA9BuildState::Running) || !(Banked & (1 << i))) { continue; }
			// Oyuncu hizmet noktasında durur; direk onun bir kol boyu önünde, duvar tarafında.
			const FTransform T = Place(i);
			const FVector Stand = T.TransformPosition(Service(i)), At = T.TransformPosition(Service(i) + FVector(-20.0, -88.0, 0.0));
			if (!BareGround(At, P)) { continue; }
			F.Base = FTransform(FRotator(0.0, (At - Stand).Rotation().Yaw, 0.0), P - FVector(0, 0, 1.5));
			F.Box = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_ArizaKutu.SM_AL_ArizaKutu"));
			F.Box->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
			F.Box->SetWorldTransform(F.Base);
			F.Door = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_ArizaKapak.SM_AL_ArizaKapak"));
			F.Lamp = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Uyari.SM_AL_Uyari"));
			F.Lamp->SetWorldTransform(FTransform(FVector(-1.0, 0.0, 151.0)) * F.Base);
			F.Glow = F.Lamp->CreateDynamicMaterialInstance(0);
		}
		const EA9Fault Kind = static_cast<EA9Fault>(X.Fault);
		const bool bOn = Kind != EA9Fault::None;
		if (bOn && F.Shown != X.Fault && F.Glow) { F.Glow->SetScalarParameterValue(TEXT("Hangi"), static_cast<float>(LampOf(Kind))); }
		if (bOn) { F.Shown = X.Fault; }
		else if (F.Shown == 0) { F.Shown = static_cast<uint8>(A9Base::FaultKind(i)); if (F.Glow) { F.Glow->SetScalarParameterValue(TEXT("Hangi"), static_cast<float>(LampOf(A9Base::FaultKind(i)))); } }
		// Kırmızı yanıp söner, kehribar sabit yanar: anlam yalnız renkte değildir. Akkor telin ısınma gecikmesi vardır.
		const float Want = bOn ? (IsRed(Kind) ? (FMath::Frac(Clock * 0.9f) < 0.55f ? 1.f : 0.06f) : 1.f) : 0.f;
		F.Heat = FMath::FInterpTo(F.Heat, Want, Dt, 11.f);
		if (F.Glow) { F.Glow->SetScalarParameterValue(TEXT("Yanik"), F.Heat); }
		F.Open = FMath::FInterpTo(F.Open, Kind == EA9Fault::Wear ? 1.f : 0.f, Dt, 3.f);
		F.Door->SetWorldTransform(FTransform(FRotator(0.0, 108.0 * F.Open, 0.0), FVector(-15.0, -20.0, 83.0)) * F.Base);

		const bool bLeak = Kind == EA9Fault::Leak && HatchOut[i] && X.PressureKpa > 3.f;
		if (bLeak && !F.Jet[0])
		{
			for (int32 k = 0; k < 2; ++k)
			{
				F.Jet[k] = FaultPart(TEXT("/Engine/BasicShapes/Plane.Plane"));
				F.Jet[k]->SetCastShadow(false);
				if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_TZ_Buz.M_TZ_Buz"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { F.Jet[k]->SetMaterial(0, M); F.JetMat[k] = F.Jet[k]->CreateDynamicMaterialInstance(0); }
				else { UE_LOG(LogA9Fault, Error, TEXT("[A9] EKSIK VARLIK: M_TZ_Buz")); }
			}
		}
		for (int32 k = 0; k < 2 && F.Jet[0]; ++k)
		{
			F.Jet[k]->SetVisibility(bLeak);
			if (!bLeak) { continue; }
			// Conta üst köşeden kaçırır; hız içerideki basınçla azalır.
			F.Jet[k]->SetWorldTransform(FTransform(FRotator(0.0, 0.0, k * 90.0), FVector(130.0, 0.0, 0.0), FVector(2.6, 1.5, 1.0)) * FTransform(FRotator(24.0, 14.0, 0.0), FVector(12.0, 70.0, 196.0)) * HatchOut[i]->GetComponentTransform());
			if (F.JetMat[k]) { F.JetMat[k]->SetScalarParameterValue(TEXT("Guc"), FMath::Clamp(X.PressureKpa / static_cast<float>(A9Base::WorkKpa), 0.15f, 1.f) * (0.10f + 0.90f * FMath::Clamp(GA9SunNow, 0.f, 1.f))); }
		}
	}
}

void AA9BaseSite::DebugFault(int32 I, int32 Kind)
{
	if (!Rec().Buildings.IsValidIndex(I)) { return; }
	Rec().Buildings[I].Fault = static_cast<uint8>(Kind < 0 ? static_cast<int32>(A9Base::FaultKind(I)) : FMath::Clamp(Kind, 0, 4));
	UE_LOG(LogA9Fault, Display, TEXT("[A9] Arıza sınaması %s: %s"), A9Base::Buildings()[I].Code, A9Base::FaultText(Rec().Buildings[I].Fault));
}
