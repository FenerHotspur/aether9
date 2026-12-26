// A9ExpeditionLake.cpp : üssün gölü. Oyuncu iskelenin ucundaki sandalyeye oturur, radyo dinler, kitap okur; kefal sıçrar, su kıyıya vurur.
// Arazi, su, iskele ve bitkiler sahnenin parçasıdır (A9ExpeditionScene.cpp, model: Tools/a9_dv_gol.py); burada yalnız canlı olan vardır.
// Radyo ve kitaplık gemideki ve üsteki sistemlerin aynısıdır; okunan yer aynı kayda yazılır. Eksen: tünel, metre, sağ elli (x çıkış, y sol).

#include "Expedition/A9ExpeditionController.h"

#include "Blueprint/UserWidget.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/PlayerController.h"
#include "Library/A9Books.h"
#include "Living/A9LunarMemory.h"
#include "Radio/A9RadioSubsystem.h"
#include "UI/A9BookWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Lake, Log, All);

namespace
{
	const FVector SeatAt(66.55, -105.05, 0.0), SeatEye(66.531, -105.107, 1.34), StandAt(65.55, -105.45, 0.0);
	constexpr float SeatYaw = -121.7f;                        // dünya yönü: sandalye rokete bakar
	constexpr double FishG = 9.81, RingLife = 3.4;
	constexpr int32 FryCount = 14;
	FVector LakeUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	/** Sincabın iskeledeki yolu: kıyıdan, sandalyenin sağından öne. */
	const FVector2D FriendRoad[] = { { 57.2, -105.2 }, { 60.5, -105.5 }, { 63.6, -105.80 }, { 66.2, -105.95 }, { 67.22, -105.66 } };
	FVector2D FriendAt(double& S, FVector2D& Way, bool& bEnd)
	{
		bEnd = false;
		double Left = FMath::Max(S, 0.0);
		for (int32 i = 0; i + 1 < UE_ARRAY_COUNT(FriendRoad); ++i)
		{
			const FVector2D D = FriendRoad[i + 1] - FriendRoad[i];
			Way = D.GetSafeNormal();
			if (Left < D.Size()) { return FriendRoad[i] + Way * Left; }
			Left -= D.Size();
		}
		S -= Left; bEnd = true;
		return FriendRoad[UE_ARRAY_COUNT(FriendRoad) - 1];
	}
	FString LakeMesh(const TCHAR* N) { return FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_")) + N; }
}

void AA9ExpeditionController::BuildLake()
{
	if (!Tunnel || Fish) { return; }
	Fish = AddMesh(LakeMesh(TEXT("Kefal")), Tunnel, FTransform::Identity, false);
	Fish->SetVisibility(false);
	for (TObjectPtr<UStaticMeshComponent>& R : RingMesh) { R = AddMesh(LakeMesh(TEXT("Halka")), Tunnel, FTransform::Identity, false); R->SetVisibility(false); }
	for (FVector4f& R : Rings) { R.W = -1.f; }
	const FString Path = LakeMesh(TEXT("Yavru"));
	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(Path + TEXT(".SM_DV_Yavru")), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		Fry = NewObject<UInstancedStaticMeshComponent>(this);
		Fry->SetMobility(EComponentMobility::Movable);
		Fry->SetStaticMesh(M);
		Fry->SetupAttachment(Tunnel);
		Fry->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Fry->SetCastShadow(false);
		Fry->RegisterComponent();
		for (int32 i = 0; i < FryCount; ++i) { Fry->AddInstance(FTransform::Identity); }
	}
	for (int32 i = 0; i < 5; ++i) { Friend[i] = AddMesh(FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/SM_OY_Sincap%d"), i), Tunnel, FTransform::Identity, false); if (Friend[i]) { Friend[i]->SetVisibility(false); } }
	FriendDo = 0; FriendStill = 0.f;
	LakeLoop[0] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_GL_Su"));
	LakeLoop[1] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_GL_Sazlik"));
	bSeated = false; FishAge = -1.f; FishIn = 6.f; FishCount = 0;
	BuildRod();
}

void AA9ExpeditionController::ClearLake()
{
	if (bSeated) { StandUp(); }
	ClearRod();
	if (LakeReader) { LakeReader->RemoveFromParent(); LakeReader = nullptr; }
	if (Fish) { Fish->DestroyComponent(); Fish = nullptr; }
	for (TObjectPtr<UStaticMeshComponent>& R : RingMesh) { if (R) { R->DestroyComponent(); R = nullptr; } }
	if (Fry) { Fry->DestroyComponent(); Fry = nullptr; }
	for (TObjectPtr<UStaticMeshComponent>& C : Friend) { if (C) { C->DestroyComponent(); C = nullptr; } }
	for (TObjectPtr<UAudioComponent>& L : LakeLoop) { if (L) { L->Stop(); L->DestroyComponent(); L = nullptr; } }
}

bool AA9ExpeditionController::NearSeat() const
{
	return bWalk && LiftSide < -1 && !bDriving && !bCrane && !bBike && !bSeated && FVector::Dist2D(InTunnelFrame(WalkAt), SeatAt) < 1.5;
}

void AA9ExpeditionController::SitDown()
{
	if (bSeated || !bWalk || LiftSide >= -1) { return; }
	bSeated = true; SeatFor = 0.f;
	WalkSpeed = FVector::ZeroVector;
	PutWalker(SeatAt);
	WalkYaw = SeatYaw; WalkPitch = 1.5f;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BK_Tikirti"), 0.10f, 0.7f);
	UE_LOG(LogA9Lake, Display, TEXT("[A9] GOL oturdu"));
}

void AA9ExpeditionController::StandUp()
{
	if (!bSeated) { return; }
	if (IsLakeReading()) { LakeRead(0); }
	TakeRod(false);
	bSeated = false;
	PutWalker(StandAt);
	UE_LOG(LogA9Lake, Display, TEXT("[A9] GOL kalktı, %.0f sn oturdu"), SeatFor);
}

void AA9ExpeditionController::TickSeat(float Dt)
{
	SeatFor += Dt;
	// Oturan başını çevirir, gövdesini değil. Nefesle çok hafif iner kalkar.
	WalkYaw = SeatYaw + FMath::Clamp(static_cast<float>(FRotator::NormalizeAxis(WalkYaw - SeatYaw)), -118.f, 118.f);
	WalkPitch = FMath::Clamp(WalkPitch, -62.f, 70.f);
	const float In = FMath::SmoothStep(0.f, 0.9f, SeatFor);
	FVector Eye = AtTunnel(SeatEye);
	Eye.Z = WalkAt.Z - 0.18 + FMath::Lerp(1.68f, static_cast<float>(SeatEye.Z), In) + 0.0035f * FMath::Sin(SeatFor * 1.5f);
	Camera->SetWorldLocationAndRotation(Site->GetComponentLocation() + FVector(Eye.X, -Eye.Y, Eye.Z) * 100.0, FRotator(WalkPitch, WalkYaw, 0.0));
	Camera->SetFieldOfView(78.f);
}

void AA9ExpeditionController::LakeRadio(int32 Way)
{
	UA9RadioSubsystem* Radio = UA9RadioSubsystem::Get(this);
	if (!Radio) { return; }
	if (Way == 0) { Radio->SetOn(!Radio->IsOn()); }
	else { if (!Radio->IsOn()) { Radio->SetOn(true); } Radio->Tune(Way); }
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.05f, 2.4f);
	UE_LOG(LogA9Lake, Display, TEXT("[A9] GOL radyo %s: %s, %s"), Radio->IsOn() ? TEXT("açık") : TEXT("kapalı"), Radio->Current().Name, *Radio->Status());
}

bool AA9ExpeditionController::IsLakeReading() const { return LakeReader && LakeReader->IsOpen(); }

void AA9ExpeditionController::LakeRead(int32 Way)
{
	TArray<int32>& At = A9LunarMemory::Get().Base.BookAt;
	At.SetNumZeroed(FMath::Max(At.Num(), A9Books::Count));
	if (IsLakeReading() && FMath::Abs(Way) < 2)
	{
		if (Way != 0) { if (LakeReader->Turn(Way)) { At[LakeReader->GetBook()] = LakeReader->GetAt(); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kayit"), 0.12f); } return; }
		LakeReader->Close();
		A9LunarMemory::Save();
		return;
	}
	if (!LakeReader)
	{
		if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { LakeReader = CreateWidget<UA9BookWidget>(PC, UA9BookWidget::StaticClass()); }
		if (!LakeReader) { return; }
		LakeReader->AddToViewport(12);
	}
	// Kapalıyken: en son okunan (yarım kalan) kitap; açıkken yukarı aşağı başka kitaba geçer. Metni olmayan kitap atlanır.
	if (Way == 0 && At[LakeBook] == 0) { for (int32 i = 0; i < A9Books::Count; ++i) { if (At[i] > 0) { LakeBook = i; break; } } }
	const int32 Hop = Way < 0 ? -1 : 1;
	if (Way != 0) { LakeBook = (LakeBook + Hop + A9Books::Count) % A9Books::Count; }
	for (int32 i = 0; i < A9Books::Count && !A9Books::Exists(LakeBook); ++i) { LakeBook = (LakeBook + Hop + A9Books::Count) % A9Books::Count; }
	if (!A9Books::Exists(LakeBook)) { return; }
	LakeReader->Open(LakeBook, At[LakeBook]);
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kayit"), 0.2f);
}

void AA9ExpeditionController::Splash(const FVector& At, float Size)
{
	int32 Old = 0;
	for (int32 i = 0; i < 4; ++i) { if (Rings[i].W < 0.f) { Old = i; break; } if (Rings[i].W > Rings[Old].W) { Old = i; } }
	Rings[Old] = FVector4f(static_cast<float>(At.X), static_cast<float>(At.Y), Size, 0.f);
	const double D = FVector::Dist2D(InTunnelFrame(WalkAt), At);
	const float Loud = static_cast<float>(FMath::Clamp(6.0 / FMath::Max(D, 6.0), 0.0, 1.0)) * 0.55f * Size;
	if (Loud > 0.03f) { PlayOne(Size > 0.9f ? TEXT("/Game/Aether9/Expedition/Audio/SW_GL_Sicrama_1") : TEXT("/Game/Aether9/Expedition/Audio/SW_GL_Sicrama_2"), Loud, FMath::FRandRange(0.92f, 1.10f)); }
}

void AA9ExpeditionController::TickLake(float Dt)
{
	if (!Fish) { return; }
	const FVector Me = InTunnelFrame(WalkAt);
	const double Far = FMath::Max(A9Base::Shore(Me.X, Me.Y), 0.0);
	const float Near01 = static_cast<float>(FMath::Clamp(1.0 - Far / 55.0, 0.0, 1.0));
	if (LakeLoop[0]) { LakeLoop[0]->SetVolumeMultiplier(FMath::Max(0.55f * Near01 * Near01, 0.001f)); }
	if (LakeLoop[1]) { LakeLoop[1]->SetVolumeMultiplier(FMath::Max(0.38f * Near01, 0.001f)); }
	for (int32 i = 0; i < 4; ++i)
	{
		FVector4f& R = Rings[i];
		if (R.W < 0.f) { continue; }
		R.W += Dt;
		const float Age = R.W / static_cast<float>(RingLife);
		if (Age >= 1.f) { R.W = -1.f; RingMesh[i]->SetVisibility(false); continue; }
		RingMesh[i]->SetVisibility(true);
		RingMesh[i]->SetRelativeLocation(LakeUe(FVector(R.X, R.Y, A9Base::LakeZ + 0.015 + 0.002 * i)));
		RingMesh[i]->SetRelativeScale3D(FVector(2.6 * R.Z, 2.6 * R.Z, 1.0));
		RingMesh[i]->SetCustomPrimitiveDataFloat(0, Age);
	}
	if (Near01 <= 0.f) { return; }
	if (!HoldsRod()) { TickRod(Dt, false, false, false); }      // bağlı tekne

	// Kefal: sudan kendi hızıyla çıkar, havada yalnız yerçekimi vardır, burnu gittiği yöne bakar. Çoğu kez peş peşe iki üç kez sıçrar.
	if (FishAge < 0.f)
	{
		FishIn -= Dt;
		if (FishIn <= 0.f)
		{
			const bool bAgain = FishCount % 3 != 0;
			for (int32 Try = 0; Try < 12; ++Try)
			{
				const double A = FMath::DegreesToRadians(21.7 + FMath::FRandRange(-38.0, 38.0)), D = FMath::FRandRange(7.0, 20.0);
				const FVector P = bAgain && Try == 0 ? FishFrom + FVector(FishV.X, FishV.Y, 0.0) * 1.1 : FVector(SeatAt.X + D * FMath::Cos(A), SeatAt.Y + D * FMath::Sin(A), 0.0);
				if (A9Base::Shore(P.X, P.Y) > -3.5) { continue; }
				const double Way = bAgain && Try == 0 ? FMath::Atan2(FishV.Y, FishV.X) + FMath::FRandRange(-0.3, 0.3) : FMath::FRandRange(0.0, UE_DOUBLE_TWO_PI), Run = FMath::FRandRange(1.5, 2.3);
				FishFrom = FVector(P.X, P.Y, A9Base::LakeZ);
				FishV = FVector(Run * FMath::Cos(Way), Run * FMath::Sin(Way), FMath::FRandRange(2.7, 3.5));
				FishAge = 0.f;
				Fish->SetVisibility(true);
				Splash(FishFrom, 0.6f);
				break;
			}
			if (FishAge < 0.f) { FishIn = 1.f; }
		}
	}
	else
	{
		FishAge += Dt;
		const double T = FishAge, Vz = FishV.Z - FishG * T;
		const FVector P = FishFrom + FVector(FishV.X * T, FishV.Y * T, FishV.Z * T - 0.5 * FishG * T * T);
		const double Run = FVector2D(FishV.X, FishV.Y).Size(), Yaw = FMath::RadiansToDegrees(FMath::Atan2(FishV.Y, FishV.X));
		Fish->SetRelativeLocationAndRotation(LakeUe(P), FRotator(FMath::RadiansToDegrees(FMath::Atan2(Vz, Run)), -Yaw + 9.0 * FMath::Sin(T * 34.0), 14.0 * FMath::Sin(T * 7.0)));
		if (P.Z < A9Base::LakeZ - 0.02 && Vz < 0.0)
		{
			Splash(P, 1.f);
			Fish->SetVisibility(false);
			FishAge = -1.f;
			++FishCount;
			FishIn = FishCount % 3 != 0 ? FMath::FRandRange(0.6f, 1.5f) : FMath::FRandRange(14.f, 34.f);
		}
	}

	// Yavru balık sürüsü iskelenin gölgesinde döner; yalnız yakındayken hesaplanır.
	if (Fry && FVector::Dist2D(Me, SeatAt) < 16.0)
	{
		const double T = WalkTime;
		for (int32 i = 0; i < FryCount; ++i)
		{
			const double H = i * 2.399963, W = 0.33 + 0.02 * (i % 4), Ph = W * T + 0.16 * i;
			auto At = [&](double S) { return FVector(65.2 + 1.7 * FMath::Cos(S) + 0.34 * FMath::Cos(H), -105.0 + 1.35 * FMath::Sin(S * 1.0) + 0.30 * FMath::Sin(H), A9Base::LakeZ - 0.13 - 0.05 * FMath::Sin(H * 3.0 + S)); };
			const FVector P = At(Ph), Q = At(Ph + 0.05) - P;
			Fry->UpdateInstanceTransform(i, FTransform(FRotator(0.0, -FMath::RadiansToDegrees(FMath::Atan2(Q.Y, Q.X)) + 7.0 * FMath::Sin(T * 15.0 + H), 0.0), LakeUe(P), FVector(0.8 + 0.05 * (i % 6))), false, i == FryCount - 1, true);
		}
	}
}

void AA9ExpeditionController::TickLakeFriend(float Dt)
{
	if (!Friend[0]) { return; }
	// Başın hızı 0,3 saniyelik ortalamadır: farenin tek bir tıkı onu kaçırmaz, gerçek bir dönüş kaçırır.
	FriendTurn += (FMath::Abs(FRotator::NormalizeAxis(WalkYaw - FriendYaw)) - FriendTurn * Dt) / 0.3f;
	const float Turn = FriendTurn;
	FriendYaw = WalkYaw;
	FriendFor += Dt;
	auto Next = [this](int32 To) { FriendDo = To; FriendFor = 0.f; };
	FriendStill = !bSeated ? 0.f : Turn > 70.f ? FMath::Max(FriendStill - 6.f * Dt * 10.f, 0.f) : FriendStill + Dt;
	const bool bScare = !bSeated || Turn > 210.f;
	if (bScare && FriendDo > 0 && FriendDo < 4) { UE_LOG(LogA9Lake, Display, TEXT("[A9] GOL sincap kacti: donus %.0f, oturuyor %d, yol %.1f"), Turn, bSeated ? 1 : 0, FriendWay); }
	double S = FriendWay;
	FVector2D Way(1.0, 0.0);
	bool bEnd = false;
	int32 Pose = -1;
	double Up = 0.0;
	switch (FriendDo)
	{
	case 0:
		if (FriendStill > 24.f) { FriendWay = 0.f; S = 0.0; FriendRest = 1.2f; Next(1); UE_LOG(LogA9Lake, Display, TEXT("[A9] GOL sincap iskelede")); }
		break;
	case 1:
		if (bScare) { Next(4); break; }
		// Birkaç sıçrayış, sonra durup dinler; yaklaştıkça daha çekingen.
		if (FriendRest > 0.f) { FriendRest -= Dt; Pose = FriendRest > 0.7f && FriendWay > 5.f ? 1 : 0; break; }
		S += (FriendWay > 7.f ? 0.9 : 1.9) * Dt;
		Pose = 2; Up = 0.05 * FMath::Abs(FMath::Sin(FriendFor * 9.5f));
		if (FMath::FRand() < Dt * (FriendWay > 6.f ? 1.6f : 0.8f)) { FriendRest = FMath::FRandRange(0.6f, FriendWay > 6.f ? 2.8f : 1.5f); }
		break;
	case 2:
		Pose = 4;
		if (bScare) { Next(4); }
		else if (Turn > 95.f || (FriendFor > 9.f && FMath::FRand() < Dt * 0.10f)) { Next(3); }
		else if (FriendFor > 90.f) { Next(4); }
		break;
	case 3:
		Pose = 1;
		if (bScare) { Next(4); } else if (FriendFor > 2.4f) { Next(2); }
		break;
	default:
		S -= 4.6 * Dt; Pose = 2; Up = 0.08 * FMath::Abs(FMath::Sin(FriendFor * 13.f));
		if (S <= 0.0) { S = 0.0; Pose = -1; FriendStill = -30.f; Next(0); }
		break;
	}
	const FVector2D At = FriendAt(S, Way, bEnd);
	FriendWay = static_cast<float>(S);
	if (FriendDo == 1 && bEnd) { Next(2); UE_LOG(LogA9Lake, Display, TEXT("[A9] GOL sincap yanina geldi")); }
	if (FriendDo == 4) { Way = -Way; }
	const FVector You = InTunnelFrame(WalkAt);
	const FVector2D To = (FVector2D(bSeated ? SeatEye.X : You.X, bSeated ? SeatEye.Y : You.Y) - At).GetSafeNormal();
	const double Face = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)), Right = Pose == 2 || Pose == 0 ? Way.X * -To.Y + Way.Y * To.X : 1.0;
	for (int32 i = 0; i < 5; ++i)
	{
		if (!Friend[i]) { continue; }
		Friend[i]->SetVisibility(i == Pose);
		if (i == Pose) { Friend[i]->SetRelativeTransform(FTransform(FRotator(0.0, -Face, 0.0), LakeUe(FVector(At.X, At.Y, FMath::Max(A9Base::GroundUp(At.X, At.Y), 0.18) + Up)), FVector(1.0, Right >= 0.0 ? 1.0 : -1.0, 1.0))); }
	}
}

FString AA9ExpeditionController::LakeText() const
{
	const UA9RadioSubsystem* Radio = UA9RadioSubsystem::Get(this);
	const FVector Me = InTunnelFrame(WalkAt);
	return FString::Printf(TEXT("GOL yer %.1f %.1f kıyı %.1f m, oturuyor %d, radyo %s, kitap %d yer %d, balık %d, sincap %d yol %.1f"), Me.X, Me.Y, A9Base::Shore(Me.X, Me.Y), bSeated ? 1 : 0,
		Radio && Radio->IsOn() ? *(FString(Radio->Current().Name) + TEXT(" ") + Radio->Status()) : TEXT("kapalı"), IsLakeReading() ? LakeReader->GetBook() : -1, IsLakeReading() ? LakeReader->GetAt() : 0, FishCount, FriendDo, FriendWay);
}
