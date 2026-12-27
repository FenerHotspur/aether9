// A9ExpeditionMayDoors.cpp : MAY'ın kapıları ve kaputu (Tools/a9_may_acilir.py). Kapı binerken açılır, oturunca kapanır; inince de öyle. Kaputun yan kapağı E ile kalkar, altında motor vardır.
// Parçalar aracın ekseninde durur ve menteşe çizgisi çevresinde döner: yerel konum değişmediği için oyuncunun boyası kapı açıkken de yerindedir.
// Kaput açıkken sıcak motor daha çabuk soğur ve tıkırtısı daha açık duyulur.

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9MayDoors, Log, All);

namespace
{
	constexpr int32 MayRide = 8;
	const TCHAR* const PartName[4] = { TEXT("SM_DV_MayKapi_L"), TEXT("SM_DV_MayKapi_R"), TEXT("SM_DV_MayKaput_L"), TEXT("SM_DV_MayKaput_R") };
	/** 0 ve 1 kapı, 2 ve 3 kaput kapağı. Now: 0 kapalı, 1 açık. */
	struct FMayLeaf { float Now = 0.f, Want = 0.f, Speed = 0.f; };
	FMayLeaf Leaf[4];
	float EnterIn = -1.f, ShutIn = -1.f;
	FVector InMay(const FVector& T) { return FRotator(0.0, A9Base::MayFacing(), 0.0).UnrotateVector(T - A9Base::MayAt()); }
}

bool A9Base::MayHoodOpen() { return Leaf[2].Now > 0.5f || Leaf[3].Now > 0.5f; }
/** Kapı bu biniş için zaten açıldı mı: kabin sesi kolu ikinci kez çekmez. */
bool A9Base::MayDoorOpen() { return Leaf[0].Now > 0.5f; }

/** Oyuncunun baktığı kapak: 2 sol, 3 sağ, yoksa -1. */
int32 AA9ExpeditionController::MayHoodAim() const
{
	if (!bWalk || bDriving || bHeli || !Camera || !RideMesh[MayRide] || LiftSide >= -1 || WhichRoom() >= 0 || EnterIn >= 0.f) { return -1; }
	const FVector L = InMay(InTunnelFrame(WalkAt));
	if (L.X < -1.0 || L.X > 1.4 || FMath::Abs(L.Y) < 1.0 || FMath::Abs(L.Y) > 2.6) { return -1; }
	const double Side = L.Y > 0.0 ? 1.0 : -1.0;
	const FVector At = RideMesh[MayRide]->GetComponentTransform().TransformPosition(FVector(10.0, -Side * 92.0, MayHoodOpenOn(Side > 0.0) ? 180.0 : 163.0));
	const FVector To = (At - Camera->GetComponentLocation()).GetSafeNormal();
	return FVector::DotProduct(To, Camera->GetForwardVector()) > 0.86 ? (Side > 0.0 ? 2 : 3) : -1;
}

bool AA9ExpeditionController::MayHoodOpenOn(bool bLeft) const { return Leaf[bLeft ? 2 : 3].Want > 0.5f; }

FString AA9ExpeditionController::MayHoodUse() const
{
	const int32 i = MayHoodAim();
	return i < 0 ? FString() : FString(Leaf[i].Want > 0.5f ? TEXT("Close the hood") : TEXT("Open the hood"));
}

bool AA9ExpeditionController::UseMayHood()
{
	const int32 i = MayHoodAim();
	if (i < 0) { return false; }
	FMayLeaf& P = Leaf[i];
	P.Want = P.Want > 0.5f ? 0.f : 1.f; P.Speed = 0.f;
	if (P.Want > 0.5f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.40f, 1.15f); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_KapiAc"), 0.35f, 1.25f); }
	UE_LOG(LogA9MayDoors, Display, TEXT("[A9] MAY kaput %d -> %.0f"), i, P.Want);
	return true;
}

/** Kapının kolu: kapı açılır, sonra binilir. */
void AA9ExpeditionController::OpenMayDoor()
{
	if (EnterIn >= 0.f || bDriving) { return; }
	EnterIn = 0.62f; ShutIn = -1.f;
	Leaf[0].Want = 1.f; Leaf[0].Speed = 0.f;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_KapiAc"), 0.8f);
	UE_LOG(LogA9MayDoors, Display, TEXT("[A9] MAY kapi acildi"));
}

/** İnince: kapı açık bulunur ve arkadan kapanır. Ses DoorSound'dan gelir (kapanış 0,95 sn sonra). */
void AA9ExpeditionController::LeaveMayDoor() { Leaf[0].Now = Leaf[0].Want = 1.f; ShutIn = 0.52f; EnterIn = -1.f; }

void AA9ExpeditionController::TickMayDoors(float Dt)
{
	UStaticMeshComponent* Hull = RideMesh[MayRide];
	if (!Hull || Dt <= 0.f) { return; }
	if (MayPart.Num() != 4 || !MayPart[0] || MayPart[0]->GetAttachParent() != Hull)
	{
		for (TObjectPtr<UStaticMeshComponent>& C : MayPart) { if (C) { C->DestroyComponent(); } }
		MayPart.Reset();
		for (int32 i = 0; i < 4; ++i)
		{
			UStaticMeshComponent* C = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/")) + PartName[i], Hull, FTransform::Identity, true);
			if (!C || !C->GetStaticMesh()) { UE_LOG(LogA9MayDoors, Error, TEXT("[A9] EKSIK MODEL: %s"), PartName[i]); }
			else { C->LightingChannels = Hull->LightingChannels; C->MarkRenderStateDirty(); }
			MayPart.Add(C);
		}
	}
	if (bDriving && RideNow == MayRide) { for (FMayLeaf& P : Leaf) { P = FMayLeaf(); } EnterIn = -1.f; ShutIn = -1.f; }
	const bool bSeen = Hull->IsVisible();

	if (EnterIn >= 0.f)
	{
		const FVector L = InMay(InTunnelFrame(WalkAt));
		if (bDriving || L.Y < 0.9 || L.Y > 3.4 || L.X < -2.8 || L.X > 0.6) { EnterIn = -1.f; ShutIn = 0.f; }      // vazgeçti, yürüyüp gitti
		else
		{
			// Kapı dışa açılır: önünde duran bir adım geri çekilir.
			if (L.Y < 1.95)
			{
				const FVector Back = A9Base::MayAt() + FRotator(0.0, A9Base::MayFacing(), 0.0).RotateVector(FVector(L.X, L.Y + FMath::Min(1.95 - L.Y, 1.4 * Dt), 0.0));
				FVector To = FromTunnelFrame(FVector(Back.X, Back.Y, 0.0)); To.Z = WalkAt.Z;
				if (WalkFree(To)) { WalkAt = To; }
			}
			if ((EnterIn -= Dt) < 0.f) { EnterIn = -1.f; EnterVan(MayRide); return; }
		}
	}
	if (ShutIn >= 0.f && (ShutIn -= Dt) < 0.f) { ShutIn = -1.f; Leaf[0].Want = 0.f; Leaf[0].Speed = 0.f; }

	for (int32 i = 0; i < 4; ++i)
	{
		FMayLeaf& P = Leaf[i];
		const bool bHood = i >= 2;
		if (P.Want > P.Now)      // elle kaldırılır: hızlanır, sona doğru yavaşlar
		{
			P.Speed = FMath::Min(P.Speed + 9.f * Dt, FMath::Min(bHood ? 1.5f : 2.2f, 0.25f + 4.5f * (1.f - P.Now)));
			P.Now = FMath::Min(P.Now + P.Speed * Dt, 1.f);
		}
		else if (P.Want < P.Now)      // kapak kendi ağırlığıyla düşer, kapı itilir
		{
			P.Speed += (bHood ? 7.5f : 9.f) * Dt;
			P.Now -= P.Speed * Dt;
			if (P.Now <= 0.f)
			{
				P.Now = 0.f;
				if (bHood && bSeen) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_KapiKapa"), 0.62f, 1.18f); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_1"), 0.22f, 0.9f); }
			}
		}
		UStaticMeshComponent* C = MayPart[i];
		if (!C) { continue; }
		const double S = i % 2 == 0 ? 1.0 : -1.0;
		const FVector Hinge = bHood ? FVector(0.0, -S * 94.5, 179.2) : FVector(-57.5, -S * 95.0, 0.0);
		const FQuat Q(bHood ? FVector::XAxisVector : FVector::ZAxisVector, FMath::DegreesToRadians(P.Now * S * (bHood ? -138.0 : 62.0)));
		C->SetRelativeLocationAndRotation(Hinge - Q.RotateVector(Hinge), Q);
		if (C->IsVisible() != bSeen) { C->SetVisibility(bSeen); }
	}
}
