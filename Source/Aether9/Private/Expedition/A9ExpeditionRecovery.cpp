// A9ExpeditionRecovery.cpp : RECOVERY ONE, "Elden Ele"nin ilk görevi (Documentation/ELDEN_ELE.md, RECOVERY_ONE.md). Kapsül denize indi; oyuncu önce Huey'nin pilotu, sonra vinççisi, sonra yine pilotudur.
// Geçiş, sorumluluğun el değiştirdiği anda, telsiz cümlesinin içinde olur. Birinin yaptığı öbürüne kalır: pilotun asılı kalışı vinççinin ağını sallar, vinççinin aldığı süre pilotun yakıtını bitirir. Kimse ölmez.
// Deniz: beş dalganın toplamı; malzeme (Tools/a9_hv_kur.py M_RC_Deniz) ile işlemci aynı toplamı kullanır, bu yüzden kapsül, sal ve gemi görünen dalganın üstünde yüzer. Eksen: tünel, metre, sağ elli.
// Modeller Tools/a9_rc_kurtarma.py, sesler Tools/a9_hy_ses.py.

#include "Expedition/A9ExpeditionController.h"

#include "UI/A9MenuSubsystem.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Crew/A9CrewBody.h"
#include "Gamepad/A9Gamepad.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Recovery, Log, All);

namespace
{
	constexpr double SeaZ = -1.5, DeckUp = 13.3, CapsuleDraft = 0.78, HookOut = 1.20;
	const FVector HingeAt(1.98, -1.30, 2.90), HoistEye(1.12, -1.46, 2.30);
	constexpr float NetTall = 2.85f;                       // halkadan tabana
	FVector Ur(const FVector& P) { return FVector(P.X, -P.Y, P.Z); }
	/** Dalganın yüksekliği (m) ve eğimi; dünya, cm. */
	double Wave(double X, double Y, double T, FVector2D* Slope = nullptr)
	{
		static const double W[5][3] = { { 3, 1, .38 }, { 4, -2, .26 }, { 7, 3, .14 }, { 2, 6, .12 }, { 11, -5, .06 } };
		double H = 0.0; FVector2D G(0.0, 0.0);
		for (int32 i = 0; i < 5; ++i)
		{
			const double Kx = W[i][0] * UE_DOUBLE_TWO_PI / 12800.0, Ky = W[i][1] * UE_DOUBLE_TWO_PI / 12800.0, O = FMath::Sqrt(981.0 * FMath::Sqrt(Kx * Kx + Ky * Ky)), A = Kx * X + Ky * Y - O * T + i * 1.7;
			H += W[i][2] * FMath::Sin(A); G += FVector2D(Kx, Ky) * (W[i][2] * 100.0 * FMath::Cos(A));
		}
		if (Slope) { *Slope = G; }
		return H;
	}
	enum EStep : int32 { RsIdle, RsFlyOut, RsJump, RsCollar, RsClose, RsHoist, RsFlyBack, RsDone };
	const TCHAR* const StepName[] = { TEXT("bekliyor"), TEXT("gidis"), TEXT("dalgiclar"), TEXT("yakalik"), TEXT("ustune gel"), TEXT("vinc"), TEXT("gemiye"), TEXT("bitti") };
	// Kim, ne diyor. Sesler SW_HY_<ad>.
	struct FCall { const TCHAR* Name; const TCHAR* Who; const TCHAR* Line; };
	const FCall Calls[] = {
		{ TEXT("Kap_0"), TEXT("HALCYON NINE"), TEXT("Recovery, Halcyon Nine. We're down. We're upright. Nobody has been sick yet.") },
		{ TEXT("Kule_1"), TEXT("CAPE TOWER"), TEXT("Recovery One, tower. You are cleared to go. Follow the needle, she'll take you right to them.") },
		{ TEXT("Vinc_0"), TEXT("HOIST OPERATOR"), TEXT("Smoke! Orange smoke, on the water.") },
		{ TEXT("Vinc_1"), TEXT("HOIST OPERATOR"), TEXT("Bring her down low and hold her still. The boys will do the jumping.") },
		{ TEXT("Vinc_2"), TEXT("HOIST OPERATOR"), TEXT("Swimmers away! Climb, climb. Don't blow their hats off.") },
		{ TEXT("Dalgic_0"), TEXT("SWIM LEADER"), TEXT("Collar's on. Raft's on. I knocked three times. They knocked back.") },
		{ TEXT("Vinc_3"), TEXT("HOIST OPERATOR"), TEXT("Now put me over that raft. Slow is smooth.") },
		{ TEXT("Vinc_4"), TEXT("HOIST OPERATOR"), TEXT("Hold it there. My turn. I have the net.") },
		{ TEXT("Vinc_5"), TEXT("HOIST OPERATOR"), TEXT("First man's in the net.") },
		{ TEXT("Kap_1"), TEXT("HALCYON NINE"), TEXT("Permission to drip on your floor?") },
		{ TEXT("Vinc_6"), TEXT("HOIST OPERATOR"), TEXT("Second man's in.") },
		{ TEXT("Kap_2"), TEXT("HALCYON NINE"), TEXT("Is there coffee on this thing?") },
		{ TEXT("Vinc_7"), TEXT("HOIST OPERATOR"), TEXT("Third man. That's the commander. He would not leave until the others did.") },
		{ TEXT("Kap_3"), TEXT("HALCYON NINE"), TEXT("That's everybody. The seat is still warm, if anyone wants it.") },
		{ TEXT("Vinc_8"), TEXT("HOIST OPERATOR"), TEXT("Net's stowed. She's all yours. Find me a ship to stand on.") },
		{ TEXT("Gemi_0"), TEXT("RECOVERY SHIP"), TEXT("Recovery One, the deck is clear. Aft circle. Wind down the deck, and there's a band. I'm sorry about the band.") },
		{ TEXT("Kap_4"), TEXT("HALCYON NINE"), TEXT("That was softer than our last one.") } };
	enum ECall : int32 { CDown, CGo, CSmoke, CLow, CAway, CKnock, COver, CMine, CNet0, CIn0, CNet1, CIn1, CNet2, CIn2, CYours, CShip, CSoft };
}

FVector AA9ExpeditionController::HeliWorld(const FVector& L) const { return Tunnel ? Tunnel->GetComponentTransform().TransformPosition(Ur(L) * 100.0) : FVector::ZeroVector; }

double AA9ExpeditionController::SeaUp(double X, double Y, FVector2D* Slope) const
{
	const FVector W = HeliWorld(FVector(X, Y, 0.0));
	FVector2D G;
	const double H = Wave(W.X, W.Y, SeaClock, &G);
	if (Slope && Tunnel) { const FVector L = Tunnel->GetComponentTransform().InverseTransformVectorNoScale(FVector(G.X, G.Y, 0.0)); *Slope = FVector2D(L.X, -L.Y); }
	return SeaZ + H;
}

/** Huey'nin altındaki deniz ya da güverte; yoksa çok aşağısı. Engel: Tall'a kuledeki ve vinçteki yükseklik yazılır. */
double AA9ExpeditionController::SeaFloor(double X, double Y) const
{
	if (Rescue.Step == RsIdle && !Rescue.Sea) { return -100.0; }
	if (Rescue.Ship)
	{
		const FVector D = FRotator(0.0, Rescue.ShipYaw, 0.0).UnrotateVector(FVector(X, Y, 0.0) - Rescue.ShipAt);
		if (D.X > -84.0 && D.X < 70.0 && FMath::Abs(D.Y) < 11.6)
		{
			double Up = DeckUp;
			if (D.Y < -5.8 && D.X > -6.8 && D.X < 20.0) { Up = D.X < 5.0 ? 28.0 : 25.0; if (FMath::Abs(D.X - 8.3) < 2.5) { Up = 39.0; } }
			else if (D.Y < -7.6 && D.X > -44.0 && D.X < -21.8) { Up = 25.0; }
			const FVector2D T = Rescue.ShipTilt;
			return Rescue.ShipAt.Z + Up + T.X * D.X + T.Y * D.Y;
		}
	}
	return Rescue.Sea ? SeaUp(X, Y) : -100.0;
}

void AA9ExpeditionController::SayCall(int32 i, float Wait)
{
	if (i < 0 || i >= static_cast<int32>(UE_ARRAY_COUNT(Calls)) || Rescue.Said.Contains(i)) { return; }
	Rescue.Said.Add(i); Rescue.Queue.Add(FVector2D(i, Wait));
}

void AA9ExpeditionController::StartRescue()
{
	if (Rescue.Step != RsIdle || !Tunnel) { return; }
	ClearRescue();
	const FVector2D Out = FVector2D(0.10, -0.995).GetSafeNormal(), Across(-Out.Y, Out.X);
	const FVector2D Mid = FVector2D(90.0, 40.0) + Out * 4550.0 + Across * FMath::FRandRange(-420.0, 420.0);
	Rescue.At = FVector(Mid, SeaZ); Rescue.Yaw = FMath::FRandRange(0.0, 360.0);
	const FVector2D Ship = Mid + Out * 520.0 + Across * (FMath::RandBool() ? 640.0 : -640.0);
	Rescue.ShipAt = FVector(Ship, SeaZ); Rescue.ShipYaw = FMath::RadiansToDegrees(FMath::Atan2(Across.Y, Across.X)) + FMath::FRandRange(-20.0, 20.0);
	auto Model = [&](const TCHAR* N, bool bShadow = true) { return AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_Rc")) + N, Tunnel, FTransform::Identity, bShadow); };
	Rescue.Sea = Model(TEXT("Deniz"), false);
	Rescue.Capsule = Model(TEXT("Kapsul")); Rescue.Ship = Model(TEXT("Gemi"));
	for (int32 i = 0; i < 3 && Rescue.Capsule; ++i)
	{
		const double A = FMath::DegreesToRadians(140.0 + 40.0 * i);
		Rescue.Bag[i] = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_RcBalon"), Rescue.Capsule, FTransform(FRotator(0.0, 60.0 * i, 0.0), FVector(FMath::Cos(A) * 98.0, FMath::Sin(A) * 98.0, 288.0), FVector(0.52)));
	}
	if (Rescue.Sea) { Rescue.Sea->SetBoundsScale(1.2f); }
	if (!Rescue.Sea || !Rescue.Capsule || !Rescue.Ship) { UE_LOG(LogA9Recovery, Error, TEXT("[A9] KURTARMA: model eksik (deniz %d kapsul %d gemi %d)"), Rescue.Sea ? 1 : 0, Rescue.Capsule ? 1 : 0, Rescue.Ship ? 1 : 0); }
	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/EarthSide/Meshes/SM_GK_Levha.SM_GK_Levha"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		UInstancedStaticMeshComponent* C = Rescue.Smoke = NewObject<UInstancedStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetNumCustomDataFloats(5); C->SetupAttachment(Root);
		C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->RegisterComponent();
		C->SetWorldTransform(FTransform(HeliWorld(Rescue.At)));
		for (int32 i = 0; i < 26; ++i) { C->AddInstance(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector)); }
	}
	Rescue.Step = RsFlyOut; Rescue.For = 0.f; Rescue.Total = 0.f; Rescue.Aboard = 0;
	SayCall(CDown, 5.f); SayCall(CGo, 1.2f);
	UE_LOG(LogA9Recovery, Display, TEXT("[A9] KURTARMA basladi: kapsul %.0f %.0f, gemi %.0f %.0f"), Rescue.At.X, Rescue.At.Y, Rescue.ShipAt.X, Rescue.ShipAt.Y);
}

void AA9ExpeditionController::ClearRescue()
{
	auto Drop = [](auto& C) { if (C) { C->DestroyComponent(); C = nullptr; } };
	for (TObjectPtr<UStaticMeshComponent>& B : Rescue.Bag) { Drop(B); }
	Drop(Rescue.Raft); Drop(Rescue.Collar); Drop(Rescue.Capsule); Drop(Rescue.Ship); Drop(Rescue.Sea); Drop(Rescue.Net); Drop(Rescue.Rope); Drop(Rescue.Winch); Drop(Rescue.Smoke);
	for (AA9CrewBody* B : Rescue.People) { if (B) { B->Destroy(); } }
	Rescue = FA9Rescue();
}

void AA9ExpeditionController::StepRescue(int32 To)
{
	Rescue.Step = To; Rescue.For = 0.f; Rescue.Held = 0.f;
	UE_LOG(LogA9Recovery, Display, TEXT("[A9] KURTARMA adim: %s, %.0f sn, yakit %.0f kg"), StepName[To], Rescue.Total, HeliNow.Fuel);
}

/** Ağ halatın ucunda sarkaçtır: halat boyu vinççiden, askı noktası Huey'nin o anki yerinden gelir. */
void AA9ExpeditionController::TickNet(float Dt)
{
	const FRotator Turn(0.0, FMath::RadiansToDegrees(HeliNow.Yaw), 0.0);
	const FTransform T = Heli.Frame->GetComponentTransform();
	const FVector HookLocal = HingeAt + FVector(0.0, -HookOut, -0.02);
	const FVector HookW = Tunnel->GetComponentTransform().InverseTransformPosition(T.TransformPosition(Ur(HookLocal) * 100.0)) / 100.0, Hook(HookW.X, -HookW.Y, HookW.Z);
	if (Rescue.Net && !Rescue.Net->IsVisible()) { Rescue.NetAt = Hook - FVector(0.0, 0.0, Rescue.Cable); Rescue.NetV = FVector::ZeroVector; Rescue.Net->SetVisibility(true); }
	const int32 N = 6; const double H = Dt / N;
	const bool bHands = FVector2D::Distance(FVector2D(Rescue.NetAt), FVector2D(Rescue.RaftAt)) < 2.6 && Rescue.NetAt.Z - NetTall < Rescue.RaftAt.Z + 1.0;
	const double Mass = 48.0 + (Rescue.bLoaded ? 92.0 : 0.0), Sea = SeaUp(Rescue.NetAt.X, Rescue.NetAt.Y);
	for (int32 i = 0; i < N; ++i)
	{
		const double Down = 9.0 * FMath::Exp(-FMath::Max(Hook.Z - Rescue.NetAt.Z, 0.0) / 22.0);      // rotorun aşağı üfürdüğü hava
		const FVector Wind(0.6 * FMath::PerlinNoise1D(Clock * 0.9f) - 1.0, 0.6 * FMath::PerlinNoise1D(Clock * 0.7f + 40.f) + 1.6, -Down), Rel = Wind - Rescue.NetV;
		FVector A = FVector(0.0, 0.0, -9.81) + Rel * Rel.Size() * (0.55 / Mass);
		const double Soaked = FMath::Clamp((Sea + 0.25 - (Rescue.NetAt.Z - NetTall)) / 0.6, 0.0, 1.0);      // suya değince yüzer ve yavaşlar
		A += FVector(0.0, 0.0, 14.0 * Soaked) - Rescue.NetV * (4.0 * Soaked + 0.05);
		if (!Rescue.bLoaded && bHands) { A += FVector((Rescue.RaftAt - Rescue.NetAt).GetClampedToMaxSize2D(1.2) * FVector(1.0, 1.0, 0.0)) * 1.6 - FVector(Rescue.NetV.X, Rescue.NetV.Y, 0.0) * 1.5; }      // saldakiler ağı tutup kendilerine çeker
		Rescue.NetV += A * H; Rescue.NetAt += Rescue.NetV * H;
		FVector D = Rescue.NetAt - Hook; const double L = D.Size();
		if (L > Rescue.Cable && L > 0.01) { D /= L; Rescue.NetAt = Hook + D * Rescue.Cable; const double Vr = FVector::DotProduct(Rescue.NetV - FVector(HeliNow.U, HeliNow.V, HeliNow.W), D); if (Vr > 0.0) { Rescue.NetV -= D * Vr; } }
	}
	const FVector Along = (Rescue.NetAt - Hook).GetSafeNormal();
	if (Rescue.Net) { Rescue.Net->SetRelativeLocationAndRotation(Ur(Rescue.NetAt) * 100.0, FRotationMatrix::MakeFromZX(-Ur(Along), FVector(FMath::Cos(-HeliNow.Yaw - 1.57), FMath::Sin(-HeliNow.Yaw - 1.57), 0.0)).ToQuat()); }
	if (Rescue.Rope) { const double L = (Rescue.NetAt - Hook).Size(); Rescue.Rope->SetRelativeTransform(FTransform(FRotationMatrix::MakeFromZX(-Ur(Along), FVector::ForwardVector).ToQuat(), Ur(Hook) * 100.0, FVector(1.6, 1.6, FMath::Max(L, 0.05)))); }
}

/** Dalgıçlar ve kurtarılanlar: salda, ağda ya da kabinde. Model yoksa görev onlarsız da yürür. */
void AA9ExpeditionController::PosePeople(float Dt)
{
	if (Rescue.Step < RsCollar || (Rescue.Step == RsCollar && Rescue.For < 17.f)) { return; }
	if (!Rescue.People.Num())
	{
		for (int32 i = 0; i < 5; ++i)
		{
			const int32 Who = i < 2 ? 62 : 61;
			AA9CrewBody* B = AA9CrewBody::Has(Who) ? GetWorld()->SpawnActor<AA9CrewBody>() : nullptr;
			if (B && !B->Init(Who)) { B->Destroy(); B = nullptr; }
			if (!B) { UE_LOG(LogA9Recovery, Error, TEXT("[A9] EKSIK MODEL: kurtarma %d"), Who); }
			Rescue.People.Add(B);
		}
	}
	const FVector Cam = Camera->GetComponentLocation();
	const bool bNear = Rescue.Raft && FVector::Dist(Cam, Rescue.Raft->GetComponentLocation()) < 40000.0;
	// saldaki yerler (UE yönleri, cm; sıfır salın ortası) ve bakış yönü
	static const FVector Spot[5] = { FVector(92.0, 0.0, 16.0), FVector(-92.0, 0.0, 16.0), FVector(38.0, 44.0, 14.0), FVector(-2.0, -46.0, 14.0), FVector(-42.0, 44.0, 14.0) };
	static const double Face[5] = { 180.0, 0.0, -90.0, 90.0, -90.0 };
	for (int32 i = 0; i < Rescue.People.Num(); ++i)
	{
		AA9CrewBody* B = Rescue.People[i];
		if (!B) { continue; }
		const int32 Turn = i - 2;
		FTransform Seat; FVector Hips; double Yaw = 0.0; bool bShow = true;
		FA9BodyAct Act; Act.Still = 1.f;
		if (Turn >= 0 && Turn < Rescue.Aboard)
		{
			Seat = Heli.Frame->GetComponentTransform(); Hips = FVector(-22.0, (Turn - 1) * 70.0, 171.0); Act.Sit = 1.f; Act.Bend = 8.f;      // kabinin arka sırası
		}
		else if (Turn == Rescue.Aboard && Rescue.bLoaded && Rescue.Net)
		{
			Seat = Rescue.Net->GetComponentTransform(); Hips = FVector(0.0, 0.0, -NetTall * 100.0 + 50.0); Act.Sit = 1.f; Act.Bend = 14.f;
			for (int32 h = 0; h < 2; ++h) { Act.Hand[h] = Hips + FVector(22.0, h ? 34.0 : -34.0, 62.0); Act.Use[h] = 1.f; Act.Curl[h] = 0.9f; }      // iki eli ağın ipinde
		}
		else
		{
			bShow = bNear && Rescue.Raft && Rescue.Raft->IsVisible();
			if (!bShow) { B->SetActorHiddenInGame(true); continue; }
			Seat = FTransform(Rescue.Raft->GetComponentQuat(), Rescue.Raft->GetComponentLocation()); Hips = Spot[i]; Yaw = Face[i];
			Act.Sit = 1.f; Act.Long = i < 2 ? 0.f : 0.8f; Act.Bend = i < 2 ? 16.f : 4.f;
			if (i < 2 && Rescue.Net && Rescue.Net->IsVisible() && !Rescue.bLoaded)      // ağ gelirken elleri ona uzanır
			{
				const FVector Net = Seat.InverseTransformPosition(Rescue.Net->GetComponentLocation() - FVector(0.0, 0.0, NetTall * 70.0));
				if ((Net - Hips).Size() < 190.0) { for (int32 h = 0; h < 2; ++h) { Act.Hand[h] = Net + FVector(0.0, h ? 18.0 : -18.0, 0.0); Act.Use[h] = 1.f; Act.Curl[h] = 0.7f; } }
			}
		}
		B->SetActorHiddenInGame(false);
		B->SetPower(1.42f);
		B->Place(Seat, Hips, static_cast<float>(Yaw));
		B->Step(Dt, Turn >= 0 && Turn < Rescue.Aboard ? Seat.TransformPosition(Hips + FVector(400.0, 0.0, 60.0)) : Cam, false      // yukarıdaki helikoptere bakar
			, FVector2D::ZeroVector, Act);
	}
}

/** Her karede, Huey'den önce: deniz, yüzenler, sözler, sıra. Haul: halat (artı yukarı). Nudge: pilota söylenen küçük kaydırma (ileri, sol). */
void AA9ExpeditionController::TickRescue(float Dt, float Haul, const FVector2D& Nudge)
{
	if (Rescue.Step == RsIdle || !Tunnel || !Heli.Frame) { return; }
	SeaClock += Dt; Rescue.For += Dt; if (Rescue.Step < RsDone) { Rescue.Total += Dt; }
	const FTransform Base = Tunnel->GetComponentTransform();
	const FVector Me(HeliNow.X, HeliNow.Y, HeliNow.Z);
	const double Far = FVector2D::Distance(FVector2D(Me), FVector2D(Rescue.At));
	const bool bOut = FVector2D::Distance(FVector2D(Me), FVector2D(90.0, 40.0)) > 900.0;
	// ---- deniz ve yüzenler
	if (Rescue.Sea)
	{
		const FVector W = HeliWorld(FVector(Me.X, Me.Y, SeaZ)), K = HeliWorld(Rescue.At);
		Rescue.Sea->SetVisibility(bOut); Rescue.Sea->SetWorldLocation(W); Rescue.Sea->SetWorldRotation(FRotator::ZeroRotator);
		const float Wash = static_cast<float>(FMath::Clamp(HeliNow.Rotor * FMath::Exp(-FMath::Max(Me.Z - SeaZ - 3.0, 0.0) / 14.0), 0.0, 1.0));
		const float D[6] = { static_cast<float>(W.X), static_cast<float>(W.Y), Wash, static_cast<float>(K.X), static_cast<float>(K.Y), 0.f };
		Rescue.Sea->SetCustomPrimitiveDataFloat(0, static_cast<float>(SeaClock)); for (int32 i = 0; i < 5; ++i) { Rescue.Sea->SetCustomPrimitiveDataFloat(4 + i, D[i]); }
	}
	const bool bCollar = Rescue.Step > RsCollar || (Rescue.Step == RsCollar && Rescue.For > 12.f);
	{
		FVector2D G; const double Up = SeaUp(Rescue.At.X, Rescue.At.Y, &G), Draft = bCollar ? 0.70 : CapsuleDraft, Kz = bCollar ? 16.0 : 9.0, Cz = bCollar ? 5.0 : 1.8;
		Rescue.Vz += ((Up - Draft - Rescue.At.Z) * Kz - Rescue.Vz * Cz) * Dt; Rescue.At.Z += Rescue.Vz * Dt;
		const FVector2D Want = G * (bCollar ? 0.8 : 1.5);      // yakalık takılınca daha az yatar
		Rescue.TiltV += ((Want - Rescue.Tilt) * (bCollar ? 9.0 : 5.0) - Rescue.TiltV * (bCollar ? 3.6 : 0.9)) * Dt; Rescue.Tilt += Rescue.TiltV * Dt;
		Rescue.Yaw += Dt * (bCollar ? 0.25 : 1.1);      // deniz çapası kapsülü rüzgâra karşı tutar
		auto Lean = [](const FVector2D& S, double Yaw) { return FRotationMatrix::MakeFromZX(Ur(FVector(-S.X, -S.Y, 1.0)), Ur(FVector(FMath::Cos(FMath::DegreesToRadians(Yaw)), FMath::Sin(FMath::DegreesToRadians(Yaw)), 0.0))).ToQuat(); };
		if (Rescue.Capsule) { Rescue.Capsule->SetRelativeLocationAndRotation(Ur(Rescue.At) * 100.0, Lean(Rescue.Tilt, Rescue.Yaw)); }
		const FVector Side(FMath::Cos(FMath::DegreesToRadians(Rescue.Yaw)), FMath::Sin(FMath::DegreesToRadians(Rescue.Yaw)), 0.0);
		FVector RaftAt = Rescue.At + Side * 3.45; FVector2D Gr; RaftAt.Z = SeaUp(RaftAt.X, RaftAt.Y, &Gr) + 0.06; Rescue.RaftAt = RaftAt;
		if (Rescue.Collar) { const double Grow = FMath::SmoothStep(3.0, 11.0, static_cast<double>(Rescue.Step == RsCollar ? Rescue.For : 99.f)); Rescue.Collar->SetVisibility(Grow > 0.02); Rescue.Collar->SetRelativeTransform(FTransform(Lean(Rescue.Tilt, Rescue.Yaw), Ur(Rescue.At + FVector(0.0, 0.0, 0.86)) * 100.0, FVector(0.86 + 0.14 * Grow, 0.86 + 0.14 * Grow, 0.12 + 0.88 * Grow))); }
		if (Rescue.Raft) { const double Grow = FMath::SmoothStep(12.0, 18.0, static_cast<double>(Rescue.Step == RsCollar ? Rescue.For : 99.f)); Rescue.Raft->SetVisibility(Grow > 0.02); Rescue.Raft->SetRelativeTransform(FTransform(Lean(Gr, Rescue.Yaw + 90.0), Ur(RaftAt) * 100.0, FVector(0.3 + 0.7 * Grow, 0.3 + 0.7 * Grow, 0.2 + 0.8 * Grow))); }
		if (Rescue.Ship)      // koca gövde yalnız uzun dalgayı duyar
		{
			const FVector F = FRotator(0.0, Rescue.ShipYaw, 0.0).Vector(), Lf(-F.Y, F.X, 0.0); auto At = [&](const FVector& O) { return SeaUp(Rescue.ShipAt.X + O.X, Rescue.ShipAt.Y + O.Y) - SeaZ; };
			const double Bow = 0.5 * (At(F * 60.0) + At(F * 38.0)), Aft = 0.5 * (At(F * -60.0) + At(F * -38.0)), Port = 0.5 * (At(Lf * 9.0 + F * 15.0) + At(Lf * 9.0 - F * 15.0)), Star = 0.5 * (At(Lf * -9.0 + F * 15.0) + At(Lf * -9.0 - F * 15.0));
			const FVector2D Aim((Bow - Aft) / 98.0 * 1.2, (Port - Star) / 18.0 * 0.55); const double Up1 = (Bow + Aft) * 0.35, S0 = 1.0 - FMath::Exp(-Dt / 1.6);
			Rescue.ShipTilt += (Aim - Rescue.ShipTilt) * S0; Rescue.ShipAt.Z += (SeaZ + Up1 - Rescue.ShipAt.Z) * S0;
			const FVector Up3 = FVector(0.0, 0.0, 1.0) - F * Rescue.ShipTilt.X - Lf * Rescue.ShipTilt.Y;
			Rescue.Ship->SetRelativeLocationAndRotation(Ur(Rescue.ShipAt) * 100.0, FRotationMatrix::MakeFromZX(Ur(Up3), Ur(F)).ToQuat());
		}
	}
	PosePeople(Dt);
	const FVector Cam = Camera->GetComponentLocation();
	for (UStaticMeshComponent* M : { Rescue.Ship.Get(), Rescue.Capsule.Get(), Rescue.Collar.Get(), Rescue.Raft.Get(), Rescue.Bag[0].Get(), Rescue.Bag[1].Get(), Rescue.Bag[2].Get() })      // uzaklık pusu
	{
		if (M) { M->SetCustomPrimitiveDataFloat(0, static_cast<float>(1.0 - FMath::Exp(-FVector::Dist(Cam, M->GetComponentLocation()) / 1300000.0))); }
	}
	if (Rescue.Smoke)      // turuncu işaret dumanı: rüzgârla yatar, rotorun havası dağıtır
	{
		const FVector From = HeliWorld(Rescue.At + FVector(4.5, -3.0, 0.8)), Zero = Rescue.Smoke->GetComponentLocation(); const FVector Drift = Base.TransformVectorNoScale(Ur(FVector(-1.2, 2.6, 0.0)));
		const double Blow = FMath::Clamp(1.0 - Far / 40.0, 0.0, 1.0) * FMath::Clamp(1.0 - (Me.Z - SeaZ) / 30.0, 0.0, 1.0) * HeliNow.Rotor;
		const float Burn = Rescue.Step >= RsClose ? FMath::Clamp(1.f - Rescue.For / 20.f, 0.f, 1.f) * (Rescue.Step == RsClose ? 1.f : 0.f) : 1.f;
		for (int32 i = 0; i < 26; ++i)
		{
			const double Age = FMath::Fmod(SeaClock * 0.55 + i, 26.0) / 0.55, Rise = 22.0 * (1.0 - FMath::Exp(-Age / 16.0)) * (1.0 - 0.8 * Blow), Size = 1.0 + 0.62 * Age;
			const FVector P = From + (Drift * Age * (1.0 + 1.5 * Blow) + FVector(0.0, 0.0, Rise)) * 100.0 + FVector(FMath::Sin(i * 2.4), FMath::Cos(i * 1.9), 0.0) * Age * 9.0;
			const FVector See = (Cam - P).GetSafeNormal(), X = FVector::CrossProduct(FVector::UpVector, See).GetSafeNormal(), Y = FVector::CrossProduct(See, X);
			Rescue.Smoke->UpdateInstanceTransform(i, FTransform(FMatrix(X, Y, See, FVector::ZeroVector).ToQuat(), P - Zero, FVector(Size, Size, 1.0)), false, false, true);
			const float C[5] = { Burn * static_cast<float>(0.62 * FMath::SmoothStep(0.0, 1.5, Age) * (1.0 - FMath::SmoothStep(18.0, 47.0, Age))), 0.16f, i * 0.13f, 0.f, static_cast<float>(1.0 - FMath::Exp(-FVector::Dist(Cam, P) / 1300000.0)) };
			Rescue.Smoke->SetCustomData(i, MakeArrayView(C, 5), false);
		}
		Rescue.Smoke->MarkRenderStateDirty();
	}
	// ---- sözler: sırayla, üst üste binmeden
	Rescue.Talk -= Dt;
	if (Rescue.Talk <= 0.f && Rescue.Queue.Num())
	{
		FVector2D& Q = Rescue.Queue[0]; Q.Y -= Dt;
		if (Q.Y <= 0.0) { const FCall& C = Calls[static_cast<int32>(Q.X)]; Rescue.Talk = IndoorSay(FString(TEXT("SW_HY_")) + C.Name, C.Who, C.Line, true) + 0.25f; UE_LOG(LogA9Recovery, Display, TEXT("[A9] KURTARMA soz: %s"), C.Name); Rescue.Queue.RemoveAt(0); }
	}
	// ---- sıra
	const double Low = Me.Z - SeaZ, V = A9Heli::Air(HeliNow);
	switch (Rescue.Step)
	{
	case RsFlyOut:
		if (Far < 1500.0) { SayCall(CSmoke); }
		if (Far < 170.0) { SayCall(CLow); StepRescue(RsJump); }
		break;
	case RsJump:
		Rescue.Held = Far > 5.0 && Far < 42.0 && Low < 8.5 && Low > 1.5 && V < 2.6 ? Rescue.Held + Dt : FMath::Max(Rescue.Held - Dt, 0.f);
		if (Rescue.Held > 3.f)
		{
			SayCall(CAway); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_GL_Sicrama_1"), 0.8f, 0.6f);
			Rescue.Collar = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_RcYakalik"), Tunnel); Rescue.Raft = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_RcSal"), Tunnel);
			if (Rescue.Collar) { Rescue.Collar->SetVisibility(false); } if (Rescue.Raft) { Rescue.Raft->SetVisibility(false); }
			StepRescue(RsCollar);
		}
		break;
	case RsCollar:
		if (Rescue.For > 19.f) { SayCall(CKnock); SayCall(COver, 0.8f); StepRescue(RsClose); }
		break;
	case RsClose:
	{
		const double Off = FVector2D::Distance(FVector2D(Me), FVector2D(Rescue.RaftAt));
		Rescue.Held = Off < 11.0 && Low > 7.0 && Low < 20.0 && V < 1.4 && Rescue.Queue.Num() == 0 ? Rescue.Held + Dt : FMath::Max(Rescue.Held - Dt, 0.f);
		if (Rescue.Held > 2.2f)
		{
			SayCall(CMine); StepRescue(RsHoist);
			if (Heli.Door) { Heli.Door->SetRelativeLocation(FVector(-205.0, 9.0, 0.0)); }
			Rescue.Winch = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_RcVinc"), Heli.Frame, FTransform(FRotator::ZeroRotator, Ur(HingeAt) * 100.0, FVector(1.0, 1.0, 1.0)));
			if (Rescue.Winch) { Rescue.Winch->SetRelativeRotation(FRotator(0.0, 180.0, 0.0)); }
			Rescue.Net = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_RcAg"), Tunnel); Rescue.Rope = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_RcHalat"), Tunnel, FTransform::Identity, false);
			if (Rescue.Net) { Rescue.Net->SetVisibility(false); }
			Rescue.Cable = 0.55; bHoist = true; WalkYaw = 62.f; WalkPitch = -72.f; HeliNow.bHoldXY = true; HeliNow.HoldX = HeliNow.X; HeliNow.HoldY = HeliNow.Y;
		}
		break;
	}
	case RsHoist:
	{
		// Pilot artık ötekidir: olduğu yerde asılı kalır, vinççinin söylediği kadar kayar.
		const double Cy = FMath::Cos(HeliNow.Yaw), Sy = FMath::Sin(HeliNow.Yaw);
		if (HeliNow.bHoldXY) { HeliNow.HoldX += (Cy * Nudge.X - Sy * Nudge.Y) * 1.3 * Dt; HeliNow.HoldY += (Sy * Nudge.X + Cy * Nudge.Y) * 1.3 * Dt; }
		const double Rate = Haul * (Haul > 0.f ? 1.0 : 1.35) * (Rescue.bLoaded ? 0.85 : 1.0);
		Rescue.CableV += (Rate - Rescue.CableV) * (1.0 - FMath::Exp(-Dt / 0.18)); Rescue.Cable = FMath::Clamp(Rescue.Cable - Rescue.CableV * Dt, 0.55, 42.0);
		TickNet(Dt);
		const FVector Foot = Rescue.NetAt - FVector(0.0, 0.0, NetTall); const double Off = FVector2D::Distance(FVector2D(Foot), FVector2D(Rescue.RaftAt)), Above = Foot.Z - Rescue.RaftAt.Z;
		if (!Rescue.bLoaded)
		{
			Rescue.Held = Off < 1.15 && Above < 0.45 && Rescue.NetV.Size2D() < 1.3 ? Rescue.Held + Dt : FMath::Max(Rescue.Held - 0.5f * Dt, 0.f);
			if (Rescue.Held > 2.6f) { Rescue.bLoaded = true; Rescue.Held = 0.f; Rescue.Said.Remove(CNet0 + 2 * Rescue.Aboard); SayCall(CNet0 + 2 * Rescue.Aboard); A9Gamepad::Kick(this, 0.3f, 0.15f, false); UE_LOG(LogA9Recovery, Display, TEXT("[A9] KURTARMA %d. kisi agda, %.0f sn"), Rescue.Aboard + 1, Rescue.Total); }
		}
		else if (Rescue.Cable < 0.62)
		{
			Rescue.bLoaded = false; SayCall(CIn0 + 2 * Rescue.Aboard, 0.4f); ++Rescue.Aboard; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Yay_2"), 0.6f, 0.8f);
			UE_LOG(LogA9Recovery, Display, TEXT("[A9] KURTARMA iceride %d kisi, %.0f sn"), Rescue.Aboard, Rescue.Total);
			if (Rescue.Aboard >= 3) { SayCall(CYours, 0.6f); SayCall(CShip, 1.2f); StepRescue(RsFlyBack); }
		}
		break;
	}
	case RsFlyBack:
		if (bHoist && Rescue.Queue.Num() < 2 && Rescue.For > 1.5f)      // sıra pilota döner, aynı sözün içinde
		{
			bHoist = false; WalkYaw = 0.f; WalkPitch = -8.f;
			if (Heli.Door) { Heli.Door->SetRelativeLocation(FVector::ZeroVector); }
			for (UStaticMeshComponent* C : { Rescue.Net.Get(), Rescue.Rope.Get(), Rescue.Winch.Get() }) { if (C) { C->SetVisibility(false); } }
		}
		if (bHoist) { TickNet(Dt); break; }
		if (Rescue.Ship)
		{
			const FVector D = FRotator(0.0, Rescue.ShipYaw, 0.0).UnrotateVector(Me - Rescue.ShipAt);
			const bool bDeck = HeliNow.Skids > 2 && D.X > -84.0 && D.X < 70.0 && FMath::Abs(D.Y) < 11.6;
			Rescue.Held = bDeck ? Rescue.Held + Dt : 0.f;
			if (Rescue.Held > 2.f)
			{
				if (HeliNow.Worst < 1.6) { SayCall(CSoft, 0.5f); }
				UE_LOG(LogA9Recovery, Display, TEXT("[A9] KURTARMA BITTI: %.0f sn, en sert %.2f m/s, daireden %.1f m, yakit %.0f kg"), Rescue.Total, HeliNow.Worst, FVector2D::Distance(FVector2D(D.X, D.Y), FVector2D(-59.0, 0.0)), HeliNow.Fuel);
				StepRescue(RsDone);
			}
		}
		break;
	default: break;
	}
}

/** İğnenin gösterdiği yer: önce kapsülün vericisi, sonra gemi. */
bool AA9ExpeditionController::RescueBearing(double& Out) const
{
	if (Rescue.Step == RsIdle || Rescue.Step == RsDone) { return false; }
	const FVector D = (Rescue.Step == RsFlyBack ? Rescue.ShipAt : Rescue.At) - FVector(HeliNow.X, HeliNow.Y, 0.0);
	Out = FMath::UnwindRadians(FMath::Atan2(D.Y, D.X) - HeliNow.Yaw);
	return true;
}

FVector AA9ExpeditionController::HoistEyeAt() const { return HoistEye; }

/** Sınama: 1 kapsülün yanına (alçakta), 2 salın üstüne, 3 geminin üstüne, 4 vinç (B: halat -1..1, 12 sn), 5 deniz ve adım bilgisi. */
FString AA9ExpeditionController::RescueTest(int32 A, float B, float C)
{
	auto Put = [&](const FVector& P, double Yaw) { HeliNow.X = P.X; HeliNow.Y = P.Y; HeliNow.Z = P.Z; HeliNow.Yaw = Yaw; HeliNow.U = HeliNow.V = HeliNow.W = 0.0; HeliNow.Pitch = HeliNow.Roll = 0.0; HeliNow.Coll = 0.37; HeliNow.Inflow = 9.0; HeliNow.bHoldXY = HeliNow.bHoldZ = HeliNow.bHoldYaw = false; };
	if (A == 1) { Put(Rescue.At + FVector(-B, 0.0, C - Rescue.At.Z + SeaZ), 0.0); }
	else if (A == 2) { Put(Rescue.RaftAt + FVector(-1.98, 2.50, 12.0), 0.0); }
	else if (A == 3) { const FVector F = FRotator(0.0, Rescue.ShipYaw, 0.0).Vector(); Put(Rescue.ShipAt + F * (-59.0 + B) + FVector(0.0, 0.0, C), FMath::DegreesToRadians(Rescue.ShipYaw)); }
	else if (A == 4) { RescueHaul = B; RescueHaulFor = C > 0.f ? C : 12.f; }
	const FVector Foot = Rescue.NetAt - FVector(0.0, 0.0, NetTall);
	return FString::Printf(TEXT("KURTARMA %s %.0f sn, kapsul %.0f %.0f %.2f, uzak %.0f m, kisi %d%s, halat %.1f, ag salin %.1f m yaninda %.1f m ustunde, hiz %.2f"), StepName[Rescue.Step], Rescue.For, Rescue.At.X, Rescue.At.Y, Rescue.At.Z, FVector2D::Distance(FVector2D(HeliNow.X, HeliNow.Y), FVector2D(Rescue.At)), Rescue.Aboard, Rescue.bLoaded ? TEXT("+1") : TEXT(""), Rescue.Cable, FVector2D::Distance(FVector2D(Foot), FVector2D(Rescue.RaftAt)), Foot.Z - Rescue.RaftAt.Z, Rescue.NetV.Size());
}

/** Elden ele: helikopter kurulur kurulmaz oyuncu içindedir, 1400 m açıkta ve 120 m yukarıda, burnu dumana dönük. İş bitince görüş menüye, uçuşun sonuç sayfasına döner. */
void AA9ExpeditionController::TickRelief(float Dt)
{
	if (!bHeli && Rescue.Step == RsIdle)
	{
		if (!Heli.Frame) { if ((ReliefFor += Dt) > 12.f) { UE_LOG(LogA9Recovery, Error, TEXT("[A9] ELDEN ELE: helikopter kurulmadi")); ReliefFor = -1.f; bRelief = false; Fade(1.f, 0.f, 1.f); } return; }
		EnterHeli();
		if (!bHeli) { return; }
		HeliNow.Rotor = 1.0; HeliNow.bRun = true; HeliSince = 9.f;
		RescueTest(1, 1400.f, 120.f);
		HeliNow.U = 32.0;                                                      // yolda: 115 km/sa
		ReliefFor = 0.f;
		Fade(1.f, 0.f, 1.6f);
		UE_LOG(LogA9Recovery, Display, TEXT("[A9] ELDEN ELE: oyuncu helikopterde, %.1f sn yurumeden sonra"), WalkTime);
		return;
	}
	if (Rescue.Step != RsDone) { return; }
	const float Was = ReliefFor;
	ReliefFor += Dt;
	if (Was < 9.f && ReliefFor >= 9.f) { Fade(0.f, 1.f, 1.4f); }
	if (ReliefFor < 10.6f) { return; }
	UA9MenuSubsystem* M = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	UE_LOG(LogA9Recovery, Display, TEXT("[A9] ELDEN ELE: tamam"));
	Destroy();
	if (M) { M->ReturnFromEarthReturn(); }
}
