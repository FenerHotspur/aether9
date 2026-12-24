// A9WorksBots.cpp - üretim katının robotları: gövde, yol, eklemler. Ne iş yaptıkları A9Floor::Robots içindedir; burada o işin görünen yüzü vardır.
// Robot, kaydı çalışır durumdaysa yürür; bozuksa olduğu yerde başı öne düşer. Oyuncu yoluna çıkınca durur.

#include "Production/A9WorksRoom.h"

#include "Components/PoseableMeshComponent.h"
#include "Animation/Skeleton.h"
#include "Engine/SkeletalMesh.h"
#include "Living/A9LunarMemory.h"
#include "Moonbase/A9BaseSim.h"
#include "Production/A9Production.h"
#include "Research/A9Tech.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Bots, Log, All);

namespace
{
	struct FBotBone { const TCHAR* Name; int32 Up; FVector At; };
#include "A9WorksBots.inl"
	enum EBot : int32 { Agri, Leak, Cart, Arm };
	struct FBotKind { const TCHAR* Mesh; const TCHAR* Machine; const FBotBone* Bones; int32 Num; double Lane; TArray<double> Stops; double Face; double Pace; double Wheel; };
	const TArray<FBotKind>& Kinds()
	{
		static const TArray<FBotKind> K = {
			{ TEXT("SK_A9_BT_AgriMonitor"), TEXT("MCH_BT_AgriMonitor"), AgriMonitor, UE_ARRAY_COUNT(AgriMonitor), -152.0, { 1200.0, 1392.0, 1584.0 }, -90.0, 26.0, 10.0 },
			{ TEXT("SK_A9_BT_LeakInspector"), TEXT("MCH_BT_LeakInspector"), LeakInspector, UE_ARRAY_COUNT(LeakInspector), 134.0, { 470.0, 626.0, 752.0, 870.0 }, 90.0, 22.0, 8.0 },
			{ TEXT("SK_A9_BT_CargoHauler"), TEXT("MCH_BT_CargoHauler"), CargoHauler, UE_ARRAY_COUNT(CargoHauler), 156.0, { 1290.0, 1420.0 }, 0.0, 30.0, 11.0 },
			{ TEXT("SK_A9_BT_MaintArm"), TEXT("MCH_WS_RoboticsBay"), MaintArm, UE_ARRAY_COUNT(MaintArm), 168.0, { 318.0 }, 180.0, 0.0, 1.0 } };
		return K;
	}
	FQuat Turn(const FVector& Axis, double Degrees) { return FQuat(Axis, FMath::DegreesToRadians(Degrees)); }
	double Toward(double Now, double Want, double Step) { return Now + FMath::Clamp(Want - Now, -Step, Step); }
}

void AA9WorksRoom::BuildBots(UMaterialInterface* Skin)
{
	for (int32 k = 0; k < Kinds().Num(); ++k)
	{
		const FBotKind& K = Kinds()[k];
		USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Production/Bots/%s.%s"), K.Mesh, K.Mesh), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M || !M->GetSkeleton()) { UE_LOG(LogA9Bots, Error, TEXT("[A9] ATOLYE robot ya da iskeleti yok: %s"), K.Mesh); continue; }      // iskeletsiz ağ motoru çökertir
		UPoseableMeshComponent* C = NewObject<UPoseableMeshComponent>(this);
		C->SetSkinnedAssetAndUpdate(M);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetLightingChannels(false, true, false);
		C->SetupAttachment(Root);
		C->RegisterComponent();
		for (int32 q = 0; Skin && q < C->GetNumMaterials(); ++q) { if (GetNameSafe(C->GetMaterial(q)).Contains(TEXT("Trim_Metal"))) { C->SetMaterial(q, Skin); } }
		FBot B;
		B.Kind = k;
		B.P = FVector(K.Stops[0], K.Lane, 0.0);
		B.Yaw = K.Face;
		double Off = 0.0;
		for (int32 i = 0; i < K.Num; ++i)
		{
			const FTransform T = C->GetBoneTransformByName(K.Bones[i].Name, EBoneSpaces::ComponentSpace);
			B.Ref.Add(T);
			if (i) { Off = FMath::Max(Off, FVector::Dist(T.GetLocation(), K.Bones[i].At)); }
		}
		if (Off > 1.0) { UE_LOG(LogA9Bots, Error, TEXT("[A9] ATOLYE robot kemikleri kaymış: %s %.1f cm"), K.Mesh, Off); }
		B.Q.Init(FQuat::Identity, K.Num);
		B.D.Init(FVector::ZeroVector, K.Num);
		BotMesh.Add(C);
		Bots.Add(MoveTemp(B));
	}
	UE_LOG(LogA9Bots, Display, TEXT("[A9] ATOLYE robotları: %d"), Bots.Num());
}

void AA9WorksRoom::TickBots(float Dt, bool bPower)
{
	FA9BaseRecord& Base = A9LunarMemory::Get().Base;
	const int32 Era = A9Tech::Era(Base);
	const FVector X(1, 0, 0), Y(0, 1, 0), Z(0, 0, 1);
	for (int32 n = 0; n < Bots.Num(); ++n)
	{
		FBot& B = Bots[n];
		UPoseableMeshComponent* C = BotMesh[n];
		const FBotKind& K = Kinds()[B.Kind];
		const FA9MachineSave* M = A9Floor::Find(Base, K.Machine);
		const bool bHere = M && A9Floor::Unlocked(K.Machine, Era);
		if (C->IsVisible() != bHere) { C->SetVisibility(bHere); }
		if (!bHere) { continue; }
		const bool bBroken = M->State == static_cast<uint8>(EA9MachineState::Faulted), bUp = bPower && !bBroken;
		B.T += bUp ? Dt : 0.f;

		// ---- yol: durağa git, dön, işini yap. Oyuncu bir metreden yakındaysa ve yolun üstündeyse bekler.
		double Moved = 0.0;
		const double Goal = K.Stops[B.Stop % K.Stops.Num()], Left = Goal - B.P.X;
		const bool bGo = FMath::Abs(Left) > 0.5;
		const bool bBlocked = FMath::Abs(At.Y - B.P.Y) < 85.0 && FMath::Abs(At.X - B.P.X) < 125.0 && (At.X - B.P.X) * Left > -20.0;
		B.bWait = bUp && bGo && bBlocked;
		const double Along = Left > 0.0 ? 0.0 : 180.0, Want = B.Kind == Cart || B.Kind == Arm ? K.Face : (bGo ? Along : K.Face);
		const double Off = FMath::FindDeltaAngleDegrees(B.Yaw, Want);
		if (bUp && !B.bWait && FMath::Abs(Off) > 0.5) { B.Yaw += FMath::Clamp(Off, -40.0 * Dt, 40.0 * Dt); B.Spin = FMath::FInterpTo(B.Spin, 1.f, Dt, 6.f); }
		else
		{
			B.Spin = FMath::FInterpTo(B.Spin, 0.f, Dt, 6.f);
			const double Fast = bUp && bGo && !B.bWait ? FMath::Sign(Left) * FMath::Min(K.Pace, 6.0 + FMath::Abs(Left) * 1.4) : 0.0;
			B.Speed = Toward(B.Speed, Fast, 45.0 * Dt);
			Moved = FMath::Abs(B.Speed * Dt) > FMath::Abs(Left) && bGo ? Left : B.Speed * Dt;
			B.P.X += Moved;
			if (!bGo && bUp)
			{
				B.Speed = 0.0;
				B.Wait += Dt;
				if (B.Wait > (B.Kind == Agri ? 16.f : B.Kind == Leak ? 12.f : 9.f)) { B.Wait = 0.f; B.Stop = (B.Stop + 1) % K.Stops.Num(); }
			}
		}
		const bool bWork = bUp && !bGo && FMath::Abs(Off) < 1.0;
		const double Head = B.Kind == Cart ? 1.0 : FMath::Cos(FMath::DegreesToRadians(B.Yaw)) >= 0.0 ? 1.0 : -1.0;
		B.Roll = FMath::Fmod(B.Roll + FMath::RadiansToDegrees(Moved * Head / K.Wheel), 360.0);
		B.Work = FMath::FInterpTo(B.Work, bWork ? 1.f : 0.f, Dt, 2.2f);
		B.Droop = FMath::FInterpTo(B.Droop, bBroken ? 1.f : 0.f, Dt, 1.6f);

		// ---- eklemler (bileşen ekseninde; +Y çevresinde artı = öne)
		auto Set = [&](const TCHAR* Bone, const FQuat& Q, const FVector& D = FVector::ZeroVector) { for (int32 i = 0; i < K.Num; ++i) { if (FCString::Strcmp(K.Bones[i].Name, Bone) == 0) { B.Q[i] = Q; B.D[i] = D; return; } } };
		const double S = B.T, W = B.Work, Sag = B.Droop;
		if (B.Kind == Agri || B.Kind == Cart)
		{
			const TCHAR* const Corner[4] = { TEXT("fl"), TEXT("fr"), TEXT("rl"), TEXT("rr") };
			for (int32 q = 0; q < 4; ++q)
			{
				// Yerinde dönerken dört teker çembere teğet durur.
				const double A = (q == 0 || q == 3 ? 46.0 : -46.0) * B.Spin;
				Set(*FString::Printf(TEXT("steer_%s"), Corner[q]), Turn(Z, A));
				Set(*FString::Printf(TEXT("wheel_%s"), Corner[q]), Turn(Y, B.Roll));
			}
		}
		if (B.Kind == Agri)
		{
			// Dört rafın dördüne sırayla bakar: direk kısa kalır, kafa eğilir ya da kalkar.
			const int32 Tier = FMath::Min(3, FMath::FloorToInt32(B.Wait / 4.f));
			B.Lift = Toward(B.Lift, W > 0.3 ? -40.0 + 22.0 * Tier : -34.0, 16.0 * Dt);
			Set(TEXT("mast_2"), FQuat::Identity, FVector(0, 0, B.Lift * 0.5));
			Set(TEXT("mast_3"), FQuat::Identity, FVector(0, 0, B.Lift * 0.5));
			Set(TEXT("head_pan"), Turn(Z, W * 24.0 * FMath::Sin(S * 0.9)));
			Set(TEXT("head_tilt"), Turn(Y, W * 9.0 + 42.0 * Sag));
			Set(TEXT("arm_shoulder"), Turn(Z, W * 18.0 * FMath::Sin(S * 0.45)));
			Set(TEXT("arm_upper"), Turn(Y, -34.0 + W * (30.0 + 6.0 * FMath::Sin(S * 0.7)) + 20.0 * Sag));
			Set(TEXT("arm_fore"), Turn(Y, 62.0 - W * 58.0));
			Set(TEXT("arm_wrist"), Turn(Y, W * 10.0 * FMath::Sin(S * 1.1)));
			const double Pinch = 0.8 * (1.0 - W) + 0.5 * W * (1.0 + FMath::Sin(S * 1.3));
			Set(TEXT("finger_l"), FQuat::Identity, FVector(0, -Pinch * 0.5, 0));
			Set(TEXT("finger_r"), FQuat::Identity, FVector(0, Pinch * 0.5, 0));
			Set(TEXT("antenna"), Turn(Y, -B.Speed * 0.12 + 2.0 * FMath::Sin(S * 6.0) * FMath::Min(1.0, FMath::Abs(B.Speed) / 20.0)));
		}
		else if (B.Kind == Leak)
		{
			for (int32 q = 1; q <= 3; ++q)
			{
				// Üç tekerin ekseni gövdenin dışına bakar; yuvarlanma her tekerin kendi ekseninde.
				const double A = FMath::DegreesToRadians(-60.0 + 120.0 * q);
				Set(*FString::Printf(TEXT("foot_%d"), q), FQuat(FVector(-FMath::Sin(A), FMath::Cos(A), 0.0), FMath::DegreesToRadians(B.Roll * FMath::Cos(A))));
			}
			// Uç, makinenin önünde yukarı aşağı gezer: koklar.
			Set(TEXT("body"), FQuat::Identity, FVector(0, 0, W * 3.0 * FMath::Sin(S * 0.6) - 9.0 * Sag));
			Set(TEXT("neck_1"), Turn(Y, 6.0 + W * (16.0 + 12.0 * FMath::Sin(S * 0.55)) + 24.0 * Sag));
			Set(TEXT("neck_2"), Turn(Y, -W * (10.0 + 16.0 * FMath::Sin(S * 0.55 + 0.7)) + 26.0 * Sag));
			Set(TEXT("scan_pan"), Turn(Z, W * 30.0 * FMath::Sin(S * 0.8)));
			Set(TEXT("scan_tilt"), Turn(Y, W * 14.0 * FMath::Sin(S * 0.37)));
		}
		else if (B.Kind == Cart)
		{
			// Durakta tabla kalkar; makas kolları tablanın yüksekliğini izler.
			B.Lift = Toward(B.Lift, W > 0.3 ? 30.0 : 0.0, 9.0 * Dt);
			const double Rest = FMath::Asin(9.2 / 60.7), Now = FMath::Asin(FMath::Min(0.95, (9.2 + B.Lift * 0.5) / 60.7)), A = FMath::RadiansToDegrees(Now - Rest);
			for (const TCHAR* Q : { TEXT("l"), TEXT("r") }) { Set(*FString::Printf(TEXT("lift_lower_%s"), Q), Turn(Y, -A)); Set(*FString::Printf(TEXT("lift_upper_%s"), Q), Turn(Y, 2.0 * A)); }
			Set(TEXT("platform"), FQuat::Identity, FVector(0, 0, B.Lift));
			Set(TEXT("clamp_l"), Turn(X, 26.0 * W));
			Set(TEXT("clamp_r"), Turn(X, -26.0 * W));
			Set(TEXT("sensor_pan"), Turn(Z, FMath::Fmod(S * 140.0, 360.0)));
		}
		else
		{
			// Bakım kolu yalnız tezgâhında iş varken çalışır; yoksa katlı bekler.
			const bool bJob = bUp && !M->Recipe.IsNone();
			B.Busy = FMath::FInterpTo(B.Busy, bJob ? 1.f : 0.f, Dt, 1.5f);
			const double J = B.Busy;
			Set(TEXT("base_yaw"), Turn(Z, J * 26.0 * FMath::Sin(S * 0.42)));
			Set(TEXT("shoulder"), Turn(Y, -24.0 + J * (40.0 + 10.0 * FMath::Sin(S * 0.63))));
			Set(TEXT("elbow"), Turn(Y, 74.0 - J * (50.0 + 14.0 * FMath::Sin(S * 0.63 + 0.9))));
			Set(TEXT("wrist_1"), Turn(X, J * 40.0 * FMath::Sin(S * 0.9)));
			Set(TEXT("wrist_2"), Turn(Y, 20.0 + J * 24.0 * FMath::Sin(S * 0.8)));
			Set(TEXT("tool"), Turn(X, J * FMath::Fmod(S * 90.0, 360.0)));
			const double Open = 1.2 + 1.2 * FMath::Sin(S * 1.4) * J;
			Set(TEXT("grip_l"), FQuat::Identity, FVector(0, -Open, 0));
			Set(TEXT("grip_r"), FQuat::Identity, FVector(0, Open, 0));
		}

		// ---- ileri kinematik: her kemik ebeveyniyle taşınır, sonra dinlenme duruşuna uygulanır
		C->SetRelativeLocationAndRotation(B.P, FRotator(0.0, B.Yaw, 0.0));
		if (FVector::Dist2D(At, B.P) < 1100.0 || B.World.Num() == 0)
		{
			B.World.SetNum(K.Num);
			for (int32 i = 0; i < K.Num; ++i)
			{
				const FVector& P = K.Bones[i].At;
				const FTransform L(B.Q[i], P + B.D[i] - B.Q[i].RotateVector(P));
				B.World[i] = K.Bones[i].Up >= 0 ? L * B.World[K.Bones[i].Up] : L;
				C->SetBoneTransformByName(K.Bones[i].Name, B.Ref[i] * B.World[i], EBoneSpaces::ComponentSpace);
			}
		}

		// ---- ışık: en yakın makinenin pişmiş altı yönü; lamba durumu makinelerle aynı dil
		int32 Best = -1;
		double Far = 1.0e9;
		for (int32 i = 0; i < Things.Num(); ++i) { const double D = FVector::Dist2D(Things[i].Mesh->GetRelativeLocation(), B.P); if (D < Far) { Far = D; Best = i; } }
		if (Best >= 0 && Best != B.Lit) { B.Lit = Best; const auto& Data = Things[Best].Mesh->GetCustomPrimitiveData().Data; for (int32 q = 0; q < 6 && Data.Num() >= 18; ++q) { C->SetCustomPrimitiveDataVector3(q * 3, FVector(Data[q * 3], Data[q * 3 + 1], Data[q * 3 + 2])); } }
		C->SetCustomPrimitiveDataVector3(21, GetActorLocation());
		C->SetCustomPrimitiveDataFloat(24, 1.f);
		C->SetCustomPrimitiveDataFloat(18, bPower ? 1.f : 0.f);
		C->SetCustomPrimitiveDataFloat(19, !bPower ? 0.f : bBroken ? 3.f : B.bWait || M->Condition < 40.f ? 2.f : 1.f);
	}
}

FString AA9WorksRoom::BotState() const
{
	FString S;
	for (const FBot& B : Bots) { S += FString::Printf(TEXT(" %s x%.0f yaw%.0f durak%d iş%.1f%s"), Kinds()[B.Kind].Mesh + 9, B.P.X, B.Yaw, B.Stop, B.Work, B.bWait ? TEXT(" bekliyor") : TEXT("")); }
	return S;
}
