// A9ExpeditionWeld.cpp : oksi-asetilen kaynak arabası (sahibin 26 Aralık paftası 23; Tools/a9_mk_kit.py Kay) ve jeneratörün çatlak çeki oku.
// Tek tuş: şaloma alınır, asetilen açılır ve yanar (sarı, isli); oksijen açılır (mavi); kapatılır. Sapından tutunca araba itilir.
// Mavi alev çatlağa tutulursa çelik ısınır, kızarır, 1450 °C'de erir ve dikiş yürür. Sarı alevin ısısı yetmez.

#include "Expedition/A9ExpeditionCargo.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Expedition/A9ExpeditionController.h"
#include "Gamepad/A9Gamepad.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Weld, Log, All);

namespace
{
	const FVector SeamIn(1.700, 0.0, 0.540);                                    // jeneratörün çeki okundaki bağlantı kutusunun üstü
	constexpr double SeamLong = 0.16, HoseLong = 4.2, MeltC = 1450.0, FillTime = 7.0;
	struct FWeld
	{
		FVector At = FVector(116.55, 129.55, 0.16); double Yaw = 165.0, Roll = 0.0;
		int32 Gas = 0; bool bPush = false;                                        // 0 kapalı, 1 asetilen, 2 asetilen ve oksijen
		float Oxy = 0.f, Flame = 0.f, Valve[2] = { 0.f, 0.f }, Dial[2] = { 0.f, 0.f };
		double Heat = 25.0, Spot = 0.0, Fill = 0.0;
	} We;
	FVector WeldUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	FVector WeldOut(const FVector& Local) { return We.At + FRotator(0.0, We.Yaw, 0.0).RotateVector(Local); }
	FVector WeldIn(const FVector& P) { return FRotator(0.0, We.Yaw, 0.0).UnrotateVector(P - We.At); }
	enum EWeldPart { WeCart, WeWheel, WeKnobO, WeKnobA, WeNeedle0, WeNeedle1, WeTorch, WeFlame, WeCone, WeSeam, WePartN };
	// Model ölçüleri (metre, ön yüz -Y): vana başları, manometre göbekleri, askıdaki şaloma.
	const FVector KnobAt[2] = { FVector(-0.141, -0.165, 1.460), FVector(0.153, -0.165, 1.111) };
	const FVector DialMid[2] = { FVector(-0.251, -0.180, 1.515), FVector(-0.364, -0.180, 1.515) };
	const FVector TorchRest(0.405, -0.03, 1.02);
}

bool A9Weld::Hits(double X, double Y, double Grow)
{
	if (We.bPush) { return false; }
	const FVector V = WeldIn(FVector(X, Y, We.At.Z));
	return FMath::Abs(V.X) < 0.44 + Grow && V.Y > -0.42 - Grow && V.Y < 0.26 + Grow;
}
bool A9Weld::Mended() { return We.Fill >= 1.0; }

void AA9ExpeditionController::BuildWeld(USceneComponent* Base)
{
	const double Kept = We.Fill;                                                // onarılan ok onarılmış kalır
	WeldPart.Reset(); We = FWeld(); We.Fill = Kept;
	auto Set = [this, Base](const TCHAR* Name, bool bShadow)
	{
		UStaticMeshComponent* C = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_Mk")) + Name, Base, FTransform(FRotator::ZeroRotator, WeldUe(We.At)), bShadow);
		if (!C) { UE_LOG(LogA9Weld, Error, TEXT("[A9] EKSIK MODEL: SM_HV_Mk%s"), Name); }
		else { C->SetCullDistance(9000.f); C->SetCustomPrimitiveDataFloat(0, 0.8f); C->SetCustomPrimitiveDataFloat(1, 0.f); }
		WeldPart.Add(C);
	};
	Set(TEXT("Kaynak"), true); Set(TEXT("KayTeker"), true);
	Set(TEXT("VanaBas"), false); Set(TEXT("VanaBas"), false);
	Set(TEXT("KayIbre"), false); Set(TEXT("KayIbre"), false);
	Set(TEXT("Saloma"), false); Set(TEXT("Alev"), false); Set(TEXT("Alev"), false); Set(TEXT("Dikis"), false);
	if (UStaticMeshComponent* C = WeldPart[WeSeam])
	{
		C->SetRelativeScale3D(FVector(SeamLong, 0.024, 0.030));
		C->SetCullDistance(2500.f);
	}
	for (const int32 i : { WeFlame, WeCone }) { if (WeldPart[i]) { WeldPart[i]->SetVisibility(false); WeldPart[i]->SetCustomPrimitiveDataFloat(1, i == WeCone ? 1.f : 0.f); } }
}

void AA9ExpeditionController::CloseGas(bool bPop)
{
	if (We.Gas == 0) { return; }
	We.Gas = 0;
	if (bPop) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_KY_Son"), 0.55f); A9Gamepad::Kick(this, 0.3f, 0.05f, false); }
	UE_LOG(LogA9Weld, Display, TEXT("[A9] KAYNAK kapandi, dikis %.2f"), We.Fill);
}

void AA9ExpeditionController::TickWeld(float Dt)
{
	if (WeldPart.Num() != WePartN || Dt <= 0.f || !Camera) { return; }
	const FVector Me = InTunnelFrame(WalkAt);
	const double Far = FVector::Dist2D(Me, We.At);
	const bool bWalker = bWalk && !bDriving && !bHeli && LiftSide < -1;
	if (!bWalker) { CloseGas(false); We.bPush = false; }
	if (Far > 120.0 && We.Gas == 0) { return; }
	if (We.Gas && Far > HoseLong) { CloseGas(true); }                            // hortum bitti

	// ---- itme: araba itenin önünde durur, engele değince elden kalır
	const FTransform Frame = WeldPart[WeCart] && WeldPart[WeCart]->GetAttachParent() ? WeldPart[WeCart]->GetAttachParent()->GetComponentTransform() : FTransform::Identity;
	auto ToFrame = [&Frame](const FVector& World) { const FVector P = Frame.InverseTransformPosition(World) * 0.01; return FVector(P.X, -P.Y, P.Z); };
	const FVector Eye = ToFrame(Camera->GetComponentLocation());
	const FVector Look = (ToFrame(Camera->GetComponentLocation() + Camera->GetForwardVector() * 100.0) - Eye).GetSafeNormal();
	if (We.bPush)
	{
		const double Want = FMath::RadiansToDegrees(FMath::Atan2(Look.Y, Look.X)) + 90.0;      // modelin -Y yüzü gidilen yöne bakar
		const double Yaw = We.Yaw + FMath::Clamp(FMath::FindDeltaAngleDegrees(We.Yaw, Want), -95.0 * Dt, 95.0 * Dt);
		const FVector Fore = FRotator(0.0, Yaw, 0.0).RotateVector(FVector(0.0, -1.0, 0.0));
		const FVector To(Me.X + Fore.X * 0.62, Me.Y + Fore.Y * 0.62, We.At.Z);
		bool bBlock = false;
		for (const double S : { -0.40, 0.0, 0.40 }) { const FVector P = To + FRotator(0.0, Yaw, 0.0).RotateVector(FVector(S, -0.40, 0.0)); bBlock |= A9Yard::Hits(P.X, P.Y, 0.02) || A9Cargo::Hits(P.X, P.Y, 0.02) || A9Chain::Hits(P.X, P.Y, 0.02); }
		if (bBlock) { We.bPush = false; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.35f, 0.9f); A9Gamepad::Kick(this, 0.3f, 0.08f); }
		else
		{
			const double Step2 = FVector::DotProduct(To - We.At, Fore), Was = We.Roll;
			We.At = To; We.Yaw = Yaw; We.Roll += Step2 / 0.272;
			if (FMath::FloorToInt(Was / 0.9) != FMath::FloorToInt(We.Roll / 0.9)) { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_%d"), FMath::RandRange(1, 3)), 0.07f, FMath::FRandRange(1.5f, 2.0f)); A9Gamepad::Kick(this, 0.08f, 0.03f, false); }
		}
	}

	// ---- gaz: oksijen payı ve alev boyu yavaş izler; ibre yalnız vana açıkken kalkar
	We.Oxy = FMath::FInterpTo(We.Oxy, We.Gas == 2 ? 1.f : 0.f, Dt, 2.6f);
	We.Flame = FMath::FInterpTo(We.Flame, We.Gas ? 1.f : 0.f, Dt, We.Gas ? 7.f : 26.f);
	const float Open[2] = { We.Gas == 2 ? 1.f : 0.f, We.Gas ? 1.f : 0.f };
	for (int32 i = 0; i < 2; ++i) { We.Valve[i] = FMath::FInterpTo(We.Valve[i], Open[i], Dt, 3.f); }
	We.Dial[0] = FMath::FInterpTo(We.Dial[0], Open[0] * 0.55f, Dt, 4.f);         // çalışma basıncı
	We.Dial[1] = FMath::FInterpTo(We.Dial[1], Open[0] * 0.82f, Dt, 7.f);         // tüp basıncı

	// ---- ısı: alevin ucu dikişin üstünde mi?
	bool bOnSteel = false;
	double Reach = 0.62;
	const FVector SeamMid = A9Yard::OnGen(SeamIn);
	if (We.Gas && Look.Z < -0.05)
	{
		const double Along = (SeamMid.Z + 0.01 - Eye.Z) / Look.Z;
		const FVector Hit2 = Eye + Look * Along;
		const FVector Off = FRotator(0.0, A9Yard::GenHeading(), 0.0).UnrotateVector(Hit2 - SeamMid);
		if (Along > 0.25 && Along < 1.55 && FMath::Abs(Off.X) < 0.16 && FMath::Abs(Off.Y) < 0.20)
		{
			Reach = Along - 0.055;
			const double U = 0.5 - Off.Y / SeamLong;
			bOnSteel = FMath::Abs(Off.X) < 0.045 && U > -0.18 && U < 1.18;
			if (bOnSteel)
			{
				We.Spot = FMath::Clamp(U, We.Spot - Dt * 1.5, We.Spot + Dt * 1.5);
				// Erimiş havuz alevi izler: dolan yer ancak bir öncekinin ucundan yürür.
				if (We.Heat > MeltC && We.Fill < 1.0 && FMath::Abs(We.Spot - We.Fill) < 0.22)
				{
					const double Was = We.Fill;
					We.Fill = FMath::Min(1.0, We.Fill + Dt / FillTime);
					if (FMath::FloorToInt(Was * 26.0) != FMath::FloorToInt(We.Fill * 26.0)) { A9Gamepad::Kick(this, 0.10f, 0.03f, false); }
					if (We.Fill >= 1.0) { UE_LOG(LogA9Weld, Display, TEXT("[A9] KAYNAK dikis tamam, cekide ok saglam")); }
				}
			}
		}
	}
	// Alevin çelikte tutabildiği sıcaklık: isli asetilen 750 °C, nötr oksi-asetilen 1750 °C (parça ısıyı kaçırır). Soğuma yavaş.
	const double Hold = bOnSteel ? FMath::Lerp(750.0, 1750.0, static_cast<double>(We.Oxy)) : 25.0;
	We.Heat += (Hold - We.Heat) * (1.0 - FMath::Exp(-Dt / (bOnSteel ? 3.2 : 9.0)));

	// ---- ses
	if (!WeldSoft) { WeldSoft = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_KY_Sari")); }
	if (!WeldHard) { WeldHard = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_KY_Mavi")); }
	if (!WeldSpit) { WeldSpit = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_KY_Cizirti")); }
	if (WeldSoft) { WeldSoft->SetVolumeMultiplier(FMath::Max(0.001f, 0.55f * We.Flame * (1.f - 0.7f * We.Oxy))); }
	if (WeldHard) { WeldHard->SetVolumeMultiplier(FMath::Max(0.001f, 0.50f * We.Flame * We.Oxy)); WeldHard->SetPitchMultiplier(bOnSteel ? 0.93f : 1.f); }
	if (WeldSpit) { WeldSpit->SetVolumeMultiplier(FMath::Max(0.001f, bOnSteel ? 0.6f * static_cast<float>(FMath::Clamp((We.Heat - 1100.0) / 350.0, 0.0, 1.0)) : 0.f)); }
	if (We.Gas == 2) { A9Gamepad::SetHum(this, bOnSteel ? 0.07f : 0.03f); }

	// ---- görünen parçalar
	const FQuat Stand = FRotator(0.0, -We.Yaw, 0.0).Quaternion();
	const double Lean = We.bPush ? -16.0 : 0.0;                                  // itilirken sapa doğru yatar
	const FQuat Tip = Stand * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-Lean));
	auto Put = [&](int32 i, const FVector& Local, const FQuat& Q) { if (WeldPart[i]) { WeldPart[i]->SetRelativeLocationAndRotation(WeldUe(We.At) + Tip.RotateVector(WeldUe(Local)), Q); } };
	Put(WeCart, FVector::ZeroVector, Tip);
	if (WeldPart[WeWheel])
	{
		const FQuat Turn(FVector::ForwardVector, We.Roll);
		WeldPart[WeWheel]->SetRelativeLocationAndRotation(WeldUe(We.At) + FVector(0.0, 0.0, 27.2) - (Stand * Turn).RotateVector(FVector(0.0, 0.0, 27.2)), Stand * Turn);
	}
	for (int32 i = 0; i < 2; ++i) { Put(WeKnobO + i, KnobAt[i], Tip * FQuat(FVector::UpVector, We.Valve[i] * 4.4)); }
	// Ön yüze bakanın sağı modelin +X'idir; UE'de ön yüz +Y'ye bakar. Sıfır solda altta (-135), tam sağda altta (+135).
	for (int32 i = 0; i < 2; ++i) { Put(WeNeedle0 + i, DialMid[i], Tip * FQuat(FVector::RightVector, FMath::DegreesToRadians(-135.0 + 270.0 * We.Dial[i]))); }

	if (UStaticMeshComponent* T = WeldPart[WeTorch])
	{
		const bool bHand = We.Gas > 0 && bWalker;
		if (bHand)
		{
			// Uç bakılan yerde durur, kabza sağ alttan gelir; uç metale dönük, el hafif titrer.
			const FVector Fwd = Camera->GetForwardVector(), Right = Camera->GetRightVector(), Up = Camera->GetUpVector();
			const FVector Axis = (Fwd * 0.30 - Right * 0.62 + Up * 0.42).GetSafeNormal();
			const FQuat Q = FRotationMatrix::MakeFromXZ(Axis, -Fwd).ToQuat();
			const FVector Sway = Right * FMath::Sin(Clock * 1.3) * 0.25 + Up * FMath::Sin(Clock * 1.9 + 1.0) * 0.2;
			const FVector TipAt = Camera->GetComponentLocation() + Fwd * FMath::Clamp(Reach, 0.30, 0.95) * 100.0 + Sway;
			const FVector Grip = TipAt - Q.RotateVector(FVector(39.5, 0.0, -8.7));
			T->SetWorldLocationAndRotation(Grip, Q);
			const FVector Way = Q.RotateVector(FVector(0.19, 0.0, -0.98));
			const FQuat Fq = FRotationMatrix::MakeFromX(Way).ToQuat();
			const float Flick = 1.f + 0.05f * FMath::Sin(static_cast<float>(Clock) * 47.f) + 0.04f * FMath::Sin(static_cast<float>(Clock) * 31.f);
			const double Len = FMath::Lerp(0.34, 0.15, static_cast<double>(We.Oxy)) * We.Flame * Flick, Wide = FMath::Lerp(0.26, 0.10, static_cast<double>(We.Oxy)) * We.Flame;
			if (UStaticMeshComponent* F = WeldPart[WeFlame]) { F->SetWorldLocationAndRotation(TipAt, Fq); F->SetRelativeScale3D(FVector(FMath::Max(Len, 0.001), FMath::Max(Wide, 0.001), FMath::Max(Wide, 0.001))); }
			if (UStaticMeshComponent* F = WeldPart[WeCone]) { F->SetWorldLocationAndRotation(TipAt, Fq); F->SetRelativeScale3D(FVector(0.018, 0.022, 0.022) * FMath::Max(static_cast<double>(We.Oxy), 0.01)); }
		}
		else { Put(WeTorch, TorchRest, Tip * FRotator(-62.0, 90.0, 0.0).Quaternion()); }
		for (const int32 i : { WeFlame, WeCone })
		{
			if (UStaticMeshComponent* F = WeldPart[i]) { F->SetVisibility(bHand && (i == WeFlame || We.Oxy > 0.3f)); F->SetCustomPrimitiveDataFloat(0, We.Oxy); F->SetCustomPrimitiveDataFloat(2, static_cast<float>(FMath::Fmod(static_cast<double>(Clock), 100.0))); }
		}
	}
	if (UStaticMeshComponent* S = WeldPart[WeSeam])
	{
		S->SetRelativeLocationAndRotation(WeldUe(A9Yard::OnGen(SeamIn + FVector(0.0, SeamLong * 0.5, 0.0))), FRotator(0.0, 90.0 - A9Yard::GenHeading(), 0.0));      // UE +Y = tünel -Y
		S->SetCustomPrimitiveDataFloat(0, static_cast<float>(We.Fill)); S->SetCustomPrimitiveDataFloat(1, static_cast<float>((We.Heat + 273.0) * 0.001)); S->SetCustomPrimitiveDataFloat(2, static_cast<float>(We.Spot));
	}
}

int32 AA9ExpeditionController::NearWeld() const
{
	if (!bWalk || bDriving || WeldPart.Num() != WePartN) { return -1; }
	if (We.Gas || We.bPush) { return 0; }                                        // eldeyken tuş hep onundur
	const FVector V = WeldIn(InTunnelFrame(WalkAt));
	if (FMath::Abs(V.X) > 0.85) { return -1; }
	return V.Y < -0.35 && V.Y > -1.5 ? 0 : V.Y > 0.2 && V.Y < 1.2 ? 1 : -1;
}

void AA9ExpeditionController::UseWeld()
{
	const int32 Side = NearWeld();
	if (Side < 0) { return; }
	if (We.bPush) { We.bPush = false; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_1"), 0.3f, 0.8f); return; }
	if (Side == 1) { We.bPush = true; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_1"), 0.3f, 1.1f); A9Gamepad::Kick(this, 0.2f, 0.06f); return; }
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Gicirti"), 0.12f, 2.3f);
	A9Gamepad::Kick(this, 0.2f, 0.05f, false);
	if (We.Gas == 0) { We.Gas = 1; We.Oxy = 0.f; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_KY_Yak"), 0.6f); }
	else if (We.Gas == 1) { We.Gas = 2; }
	else { CloseGas(true); }
	UE_LOG(LogA9Weld, Display, TEXT("[A9] KAYNAK gaz %d"), We.Gas);
}

const TCHAR* AA9ExpeditionController::WeldHint() const
{
	if (We.bPush) { return TEXT("Let go of the cart"); }
	if (We.Gas == 1) { return TEXT("Open the oxygen"); }
	if (We.Gas == 2) { return TEXT("Shut the torch off"); }
	return NearWeld() == 1 ? TEXT("Push the cart") : TEXT("Light the torch");
}

FString AA9ExpeditionController::WeldText() const
{
	return FString::Printf(TEXT("KAYNAK gaz %d, oksijen %.2f, isi %.0f C, yer %.2f, dikis %.2f, itiyor %d, araba %.2f %.2f, yakin %d"), We.Gas, We.Oxy, We.Heat, We.Spot, We.Fill, We.bPush ? 1 : 0, We.At.X, We.At.Y, NearWeld());
}
