// A9CrewMember.cpp

#include "Moonbase/A9CrewMember.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Living/A9LivingMoon.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
	// Tools/a9_mr_mesh.py ile aynı ölçüler (cm).
	constexpr double ThighLen = 43.0, ShinLen = 41.0, AnkleUp = 8.7, HipSide = 10.0, HipDrop = -3.0, WaistUp = 12.0, NeckUp = 49.0, ShoulderUp = 35.5, ShoulderSide = 26.2, ArmLen = 29.0, ForeLen = 26.0;
	constexpr double StandHip = 92.0, FootSide = 12.5;
	const TCHAR* const PartMesh[] = { TEXT("Pelvis"), TEXT("Govde"), TEXT("Kask"), TEXT("UstKol"), TEXT("UstKol"), TEXT("Onkol"), TEXT("Onkol"), TEXT("El"), TEXT("El"), TEXT("Uyluk"), TEXT("Uyluk"), TEXT("Baldir"), TEXT("Baldir"), TEXT("Bot"), TEXT("Bot") };
	const float PartDust[] = { 0.36f, 0.17f, 0.08f, 0.20f, 0.20f, 0.42f, 0.42f, 0.74f, 0.74f, 0.62f, 0.62f, 0.93f, 0.93f, 1.f, 1.f };
	/** Parça -Z yönünde uzar, önü +X. */
	FQuat Bone(const FVector& Down, const FVector& Front) { return FRotationMatrix::MakeFromZX(-Down, Front).ToQuat(); }
	double Smooth(double T) { T = FMath::Clamp(T, 0.0, 1.0); return T * T * (3.0 - 2.0 * T); }
}

const TCHAR* AA9CrewMember::NameOf(int32 I) { static const TCHAR* const N[] = { TEXT("Mira Solberg"), TEXT("Tomas Okafor"), TEXT("Ines Duarte") }; return N[FMath::Clamp(I, 0, 2)]; }
const TCHAR* AA9CrewMember::JobOf(int32 I) { static const TCHAR* const N[] = { TEXT("Engineer"), TEXT("Doctor"), TEXT("Geologist") }; return N[FMath::Clamp(I, 0, 2)]; }

AA9CrewMember::AA9CrewMember()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
}

bool AA9CrewMember::GroundAt(const FVector& At, FVector& Out, FVector& N) const
{
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if (bDeck)
	{
		// Ölçüler Tools/a9_us_mesh.py, kilit(): tünel 230 cm, önünde üç basamak.
		const FVector L = Deck.InverseTransformPosition(At);
		const double X = L.X - DeckDoor;
		if (FMath::Abs(L.Y) < 100.0 && X > -260.0 && X < 131.0)
		{
			const double Step = X < 3.0 ? 0.0 : X < 46.0 ? 6.0 : X < 88.0 ? 18.0 : 30.0;
			Out = Deck.TransformPosition(FVector(L.X, L.Y, DeckFloor - Step));
			FVector G, Gn;
			if (Step > 0.0 && Moon && Moon->GroundAt(At, G, Gn) && G.Z > Out.Z) { Out = G; }
			N = FVector::UpVector;
			return true;
		}
	}
	return Moon && Moon->GroundAt(At, Out, N);
}

FVector AA9CrewMember::Rest(int32 S, double AtYaw) const { return P + FRotator(0, AtYaw, 0).RotateVector(FVector(0.0, S ? FootSide : -FootSide, 0.0)); }

void AA9CrewMember::Begin(int32 InWho, const FVector& At, double InYaw)
{
	Index = InWho;
	Yaw = GoalYaw = InYaw;
	Clock = InWho * 3.7f;
	FVector N;
	if (!GroundAt(At, P, N)) { P = At; }
	Goal = P;
	SetActorLocation(P);
	static const FLinearColor Band[] = { FLinearColor(0.30f, 0.085f, 0.012f), FLinearColor(0.022f, 0.070f, 0.21f), FLinearColor(0.045f, 0.13f, 0.030f) };
	for (int32 i = 0; i < PartCount; ++i)
	{
		const FString Path = FString::Printf(TEXT("/Game/Aether9/Moonbase/Crew/Meshes/SM_MR_%s.SM_MR_%s"), PartMesh[i], PartMesh[i]);
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogTemp, Error, TEXT("[A9] EKSIK MODEL: %s"), *Path); }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->SetupAttachment(Root);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCullDistance(26000.f);
		C->bReceivesDecals = false;
		C->RegisterComponent();
		for (int32 k = 0; k < C->GetNumMaterials(); ++k)
		{
			if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(k))
			{
				D->SetScalarParameterValue(TEXT("Toz"), PartDust[i]);
				D->SetScalarParameterValue(TEXT("TozBoy"), 45.f);
				if (GetNameSafe(D->Parent.Get()).Contains(TEXT("MR_Seri"))) { D->SetVectorParameterValue(TEXT("Renk"), Band[FMath::Clamp(Index, 0, 2)]); }
			}
		}
		Parts.Add(C);
	}
	// Görev arması (sahibin tasarımı) göğsün ortasında, hortumların arasında.
	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Is_Yama.SM_AL_Is_Yama"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->SetupAttachment(Parts[Torso]);
		C->SetRelativeTransform(FTransform(FRotationMatrix::MakeFromXZ(FVector(-0.97, 0.0, -0.25), FVector::UpVector).ToQuat(), FVector(15.2, 1.0, 40.5), FVector(0.40)));
		if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(0)) { D->SetScalarParameterValue(TEXT("Dis"), 1.f); }
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetCullDistance(2600.f);
		C->RegisterComponent();
	}
	for (int32 s = 0; s < 2; ++s)
	{
		FVector G;
		FFoot& X = F[s];
		X.Plant = GroundAt(Rest(s, Yaw), G, X.N) ? G : Rest(s, Yaw);
		X.From = X.To = X.Now = X.Plant;
		X.Yaw = X.FromYaw = X.ToYaw = X.NowYaw = Yaw + (s ? 7.0 : -7.0);
	}
	HipZ = P.Z + StandHip;
	Prints = UA9LivingMoonSubsystem::MakePrints(this, false);
	Body(0.f);
}

void AA9CrewMember::Begin2(const FVector& At, double InYaw)
{
	P = Goal = At;
	Yaw = GoalYaw = InYaw;
	Speed = Turn = 0.0;
	bGoing = false;
	Slide = 0.0;
	for (int32 s = 0; s < 2; ++s)
	{
		FVector G;
		FFoot& X = F[s];
		X.Plant = GroundAt(Rest(s, Yaw), G, X.N) ? G : Rest(s, Yaw);
		X.From = X.To = X.Now = X.Plant;
		X.Yaw = X.FromYaw = X.ToYaw = X.NowYaw = Yaw + (s ? 7.0 : -7.0);
		X.bDown = true;
	}
	HipZ = P.Z + StandHip;
}

void AA9CrewMember::GoTo(const FVector& Where, double FaceYaw)
{
	Goal = Where;
	GoalYaw = FaceYaw;
	bGoing = FVector::Dist2D(P, Goal) > 45.0 || FMath::Abs(FMath::FindDeltaAngleDegrees(Yaw, FaceYaw)) > 12.0;
}

void AA9CrewMember::Steer(float Dt)
{
	const double Left = FVector::Dist2D(P, Goal);
	double Want = 0.0, Head = GoalYaw;
	if (bGoing && Left > 30.0)
	{
		// Yolu kesen çemberin teğetinden dolaşır.
		FVector Via = Goal;
		double Near = 1.0e12;
		const FVector Line = (Goal - P).GetSafeNormal2D(), Side = FVector::CrossProduct(FVector::UpVector, Line);
		for (const TPair<FVector, double>& K : KeepOut)
		{
			const double Along = FVector::DotProduct(K.Key - P, Line), Off = FVector::DotProduct(K.Key - P, Side);
			if (FVector::Dist2D(K.Key, Goal) < K.Value || Along < 0.0 || Along > Left || FMath::Abs(Off) > K.Value + 30.0 || Along > Near) { continue; }
			Near = Along;
			Via = K.Key - Side * (Off >= 0.0 ? 1.0 : -1.0) * (K.Value + 110.0);
		}
		Head = (Via - P).Rotation().Yaw;
		const double Err = FMath::Abs(FMath::FindDeltaAngleDegrees(Yaw, Head));
		// Uzun yolda sekerek gider, varmadan önce yürüyüşe iner.
		const double Fast = Left > 1500.0 ? 172.0 : (Left > 420.0 ? 104.0 : 82.0);
		Want = Err > 60.0 ? 12.0 : FMath::Min(Fast, 26.0 + Left * 0.55) * (Err > 25.0 ? 0.6 : 1.0);
	}
	const double Err = FMath::FindDeltaAngleDegrees(Yaw, Head);
	const double Rate = FMath::Clamp(Err * 2.2, -64.0, 64.0);
	Turn = FMath::FInterpTo(Turn, FMath::Abs(Err) < 1.5 ? 0.0 : Rate, Dt, 5.0);
	Yaw = FRotator::NormalizeAxis(Yaw + Turn * Dt);
	Speed = FMath::FInterpConstantTo(Speed, Want, Dt, Want > Speed ? 65.0 : 95.0);
	Lope = FMath::FInterpTo(Lope, Speed > 135.0 ? 1.0 : 0.0, Dt, 1.8);
	P += FRotator(0, Yaw, 0).Vector() * Speed * Dt;
	if (bGoing && Left <= 30.0 && FMath::Abs(Err) < 8.0 && Speed < 6.0) { bGoing = false; }
}

void AA9CrewMember::Feet(float Dt)
{
	const FVector Fwd = FRotator(0, Yaw, 0).Vector();
	const double Stance = FMath::Lerp(0.60, 0.34, Lope);
	// Adım boyu hıza bağlıdır; dönerken yerinde küçük adım atar.
	const double StepLen = FMath::Max(FMath::Lerp(23.0 + Speed * 0.30, 118.0, Lope), 22.0);
	const double Pace = FMath::Max(Speed, FMath::Abs(Turn) * 0.9);
	const double StrideTime = FMath::Clamp(2.0 * StepLen / FMath::Max(Pace, 1.0), 1.15, 2.6);
	bool bMove = Pace > 7.0;
	if (!bMove)
	{
		// Durunca ayaklarını toplar, sonra adım atmayı bırakır.
		for (int32 s = 0; s < 2; ++s) { bMove |= FVector::Dist2D(F[s].Plant, Rest(s, Yaw)) > 11.0 || !F[s].bDown; }
	}
	bStepping = bMove;
	if (bMove) { Phase = FMath::Fmod(Phase + Dt / StrideTime, 1.0); }
	double Flight = 0.0;
	for (int32 s = 0; s < 2; ++s)
	{
		FFoot& X = F[s];
		const double T = FMath::Fmod(Phase + (s ? 0.5 : 0.0), 1.0);
		const bool bDown = T < Stance || !bMove;
		if (!bDown && X.bDown) { X.From = X.Plant; X.FromYaw = X.Yaw; }
		if (!bDown)
		{
			const double K = (T - Stance) / (1.0 - Stance), Remain = (1.0 - T) * StrideTime;
			// Basış yeri: ayak inince gövdenin olacağı yer ve basış süresinin yarısı kadar ilerisi.
			const FVector Land = Rest(s, Yaw) + Fwd * (Speed * (Remain + Stance * StrideTime * 0.5));
			FVector G, N;
			X.To = GroundAt(Land, G, N) ? G : FVector(Land.X, Land.Y, X.From.Z);
			X.N = N;
			X.ToYaw = Yaw + (s ? 7.0 : -7.0);
			const double E = Smooth(K);
			X.Now = FMath::Lerp(X.From, X.To, E);
			X.Now.Z = FMath::Lerp(X.From.Z, X.To.Z, E) + FMath::Sin(PI * FMath::Pow(K, 0.85)) * FMath::Lerp(9.0 + Speed * 0.05, 21.0, Lope);
			X.NowYaw = X.FromYaw + FMath::FindDeltaAngleDegrees(X.FromYaw, X.ToYaw) * E;
			const double Go = FMath::Clamp(Speed / 80.0, 0.15, 1.0);
			X.Pitch = static_cast<float>((K < 0.45 ? FMath::Lerp(-24.0, -10.0, K / 0.45) : FMath::Lerp(-10.0, 13.0, (K - 0.45) / 0.55)) * Go);
			X.bDown = false;
		}
		else
		{
			if (!X.bDown)
			{
				X.Plant = X.To; X.Yaw = X.ToYaw; X.bDown = true;
				if (Prints)
				{
					const FTransform Mark = UA9LivingMoonSubsystem::PrintTransform(X.Plant, X.N, X.Yaw, false);
					if (Prints->GetInstanceCount() < 500) { Prints->AddInstance(Mark, true); } else { Prints->UpdateInstanceTransform(PrintAt, Mark, true, true, true); PrintAt = (PrintAt + 1) % 500; }
				}
			}
			X.Now = X.Plant;
			X.NowYaw = X.Yaw;
			// Topuktan basar, parmaktan kalkar.
			const double K = bMove ? T / Stance : 0.5, Go = FMath::Clamp(Speed / 80.0, 0.0, 1.0);
			X.Pitch = static_cast<float>((K < 0.18 ? FMath::Lerp(13.0, 0.0, K / 0.18) : (K > 0.74 ? FMath::Lerp(0.0, -24.0, (K - 0.74) / 0.26) : 0.0)) * Go);
			if (K > 0.74) { X.Now.Z += (K - 0.74) / 0.26 * 5.5 * Go; }
		}
	}
	// Uçuş: iki ayak da havadaysa gövde Ay yerçekiminde küçük bir yay çizer.
	if (bMove && Stance < 0.5)
	{
		const double Air = (0.5 - Stance) * StrideTime, Half = FMath::Fmod(Phase, 0.5);
		if (Half > Stance) { const double T = (Half - Stance) * StrideTime; Flight = 0.5 * 162.0 * T * FMath::Max(Air - T, 0.0); }
	}
	Lift = Flight;
}

void AA9CrewMember::Leg(int32 S, const FTransform& Hips)
{
	const FFoot& X = F[S];
	const FVector Fwd = FRotator(0, Yaw, 0).Vector();
	const FVector Hip = Hips.TransformPositionNoScale(FVector(0, S ? HipSide : -HipSide, HipDrop));
	const FQuat Sole = FRotationMatrix::MakeFromZX(FMath::Lerp(FVector::UpVector, X.N, X.bDown ? 0.8 : 0.3).GetSafeNormal(), FRotator(0, X.NowYaw, 0).Vector()).ToQuat() * FRotator(X.Pitch, 0, 0).Quaternion();
	const FVector Ankle = X.Now + Sole.GetUpVector() * AnkleUp;
	FVector D = Ankle - Hip;
	const double L = FMath::Clamp(D.Size(), 24.0, ThighLen + ShinLen - 0.4);
	D = D.GetSafeNormal();
	const FVector Front = (Fwd + FRotator(0, X.NowYaw, 0).Vector()).GetSafeNormal();
	const FVector Pole = (Front - D * FVector::DotProduct(Front, D)).GetSafeNormal();
	const double A = FMath::Acos(FMath::Clamp((ThighLen * ThighLen + L * L - ShinLen * ShinLen) / (2.0 * ThighLen * L), -1.0, 1.0));
	const FVector Knee = Hip + D * FMath::Cos(A) * ThighLen + Pole * FMath::Sin(A) * ThighLen, Foot = Hip + D * L;
	// Bacak yetişmezse bot basış yerinden ayrılır: kaymanın tek yolu budur, ölçülür.
	if (X.bDown && X.Pitch == 0.f) { Slide = FMath::Max(Slide, FVector::Dist(Foot, Ankle)); }
	const FVector Out(1.0, S ? -1.0 : 1.0, 1.0);      // cep dışa baksın
	Parts[ThighL + S]->SetWorldTransform(FTransform(Bone((Knee - Hip).GetSafeNormal(), Pole), Hip, Out));
	Parts[ShinL + S]->SetWorldTransform(FTransform(Bone((Foot - Knee).GetSafeNormal(), Pole), Knee, Out));
	Parts[BootL + S]->SetWorldTransform(FTransform(Sole, Foot, Out));
}

void AA9CrewMember::Arm(int32 S, const FTransform& Chest, float Dt)
{
	// Basınçlı giysi kolu öne ve dışa doğru hafif bükük tutar.
	const double Swing = bStepping ? FMath::Sin(2.0 * PI * (Phase + (S ? 0.25 : 0.75))) * FMath::Clamp(Speed / 100.0, 0.0, 1.2) : 0.0;
	double Up = 7.0 + Swing * FMath::Lerp(17.0, 24.0, Lope), Side = FMath::Lerp(13.0, 24.0, Lope), Bend = FMath::Lerp(32.0, 58.0, Lope) + Swing * 8.0;
	Up += FMath::PerlinNoise1D(Clock * 0.31f + S * 9.f) * 3.0;
	Bend += FMath::PerlinNoise1D(Clock * 0.27f + S * 5.f) * 5.0;
	if (!bGoing)
	{
		if (Pose == EPose::Work) { Up = 27.0 + FMath::PerlinNoise1D(Clock * 0.8f + S * 31.f) * 12.0; Side = 8.0 + FMath::PerlinNoise1D(Clock * 0.6f + S * 17.f) * 7.0; Bend = 62.0 + FMath::PerlinNoise1D(Clock * 1.1f + S * 7.f) * 20.0; }
		else if (Pose == EPose::Tablet) { Up = S ? 40.0 + FMath::PerlinNoise1D(Clock * 1.3f) * 6.0 : 34.0; Side = 6.0; Bend = S ? 84.0 + FMath::PerlinNoise1D(Clock * 1.7f + 3.f) * 9.0 : 88.0; }
		else if (Pose == EPose::Point && S) { Up = 78.0; Side = 12.0; Bend = 12.0; }
	}
	if (S && WaveLeft > 0.f) { Up = 96.0; Side = 34.0; Bend = 74.0 + FMath::Sin(Clock * 7.2f) * 21.0; }
	const float Rate = S && WaveLeft > 0.f ? 6.5f : 5.f;
	ArmUp[S] = Dt > 0.f ? FMath::FInterpTo(ArmUp[S], static_cast<float>(Up), Dt, Rate) : static_cast<float>(Up);
	ArmOut[S] = Dt > 0.f ? FMath::FInterpTo(ArmOut[S], static_cast<float>(Side), Dt, Rate) : static_cast<float>(Side);
	Elbow[S] = Dt > 0.f ? FMath::FInterpTo(Elbow[S], static_cast<float>(Bend), Dt, Rate + 2.f) : static_cast<float>(Bend);
	const double Sg = S ? 1.0 : -1.0;
	const FVector Shoulder = Chest.TransformPositionNoScale(FVector(0, Sg * ShoulderSide, ShoulderUp));
	// Göğüs çerçevesinde: aşağı bakan kol önce öne kalkar, sonra dışa açılır.
	auto Dir = [&](double Ahead, double Open) { const double A = FMath::DegreesToRadians(Ahead), O = FMath::DegreesToRadians(Open); return Chest.TransformVectorNoScale(FVector(FMath::Sin(A) * FMath::Cos(O), Sg * FMath::Sin(O), -FMath::Cos(A) * FMath::Cos(O)).GetSafeNormal()); };
	const FVector U = Dir(ArmUp[S], ArmOut[S]), W = Dir(ArmUp[S] + Elbow[S], ArmOut[S] * (WaveLeft > 0.f && S ? 0.7 : -0.35));
	const FVector FrontU = Chest.TransformVectorNoScale(FVector(FMath::Cos(FMath::DegreesToRadians(ArmUp[S])), 0, FMath::Sin(FMath::DegreesToRadians(ArmUp[S])))), FrontW = Chest.TransformVectorNoScale(FVector(FMath::Cos(FMath::DegreesToRadians(ArmUp[S] + Elbow[S])), 0, FMath::Sin(FMath::DegreesToRadians(ArmUp[S] + Elbow[S]))));
	const FVector ElbowAt = Shoulder + U * ArmLen, Wrist = ElbowAt + W * ForeLen;
	const FVector Out(1.0, S ? -1.0 : 1.0, 1.0);
	Parts[ArmL + S]->SetWorldTransform(FTransform(Bone(U, FrontU), Shoulder, Out));
	const FQuat Fore = Bone(W, FrontW);
	Parts[ForeL + S]->SetWorldTransform(FTransform(Fore, ElbowAt, Out));
	// Avuç gövdeye döner, başparmak öne gelir; el sallarken avuç karşıya bakar.
	const double Palm = (S && WaveLeft > 0.f) ? 0.0 : -Sg * 62.0;
	Parts[HandL + S]->SetWorldTransform(FTransform(Fore * FRotator(0, Palm, 0).Quaternion(), Wrist, Out));
}

void AA9CrewMember::Body(float Dt)
{
	const FVector Fwd = FRotator(0, Yaw, 0).Vector(), Right = FRotator(0, Yaw + 90.0, 0).Vector();
	const double Go = FMath::Clamp(Speed / 90.0, 0.0, 1.0);
	// Kalça: basan ayakların ortasına göre; bacak yetişemiyorsa alçalır.
	double Floor = 0.0, Reach = 1.0e12;
	int32 Down = 0;
	for (const FFoot& X : F)
	{
		if (X.bDown) { Floor += X.Plant.Z; ++Down; }
		const double Flat = FVector::Dist2D(X.Now, P), Max = ThighLen + ShinLen - 1.2;
		if (X.bDown) { Reach = FMath::Min(Reach, X.Now.Z + AnkleUp - HipDrop + FMath::Sqrt(FMath::Max(Max * Max - Flat * Flat, 900.0))); }
	}
	Floor = Down ? Floor / Down : FMath::Min(F[0].Now.Z, F[1].Now.Z);
	const double Bob = bStepping ? FMath::Cos(4.0 * PI * Phase + 0.6) * -1.7 * Go : FMath::Sin(Clock * 1.25f) * 0.35;
	const double Want = FMath::Min(Floor + StandHip - 1.5 * Go - 4.0 * Lope + Bob, Reach);
	HipZ = Dt > 0.f ? FMath::FInterpTo(HipZ, Want, Dt, 11.0) : Want;
	// Ağırlık basan ayağın üstüne geçer.
	const double Sway = bStepping ? FMath::Sin(2.0 * PI * (Phase - 0.05)) * -3.0 * (1.0 - Lope * 0.6) : FMath::PerlinNoise1D(Clock * 0.17f) * 2.4;
	Lean = FMath::FInterpTo(Lean, 5.0 + Go * 5.0 + Lope * 6.0 + (!bGoing && (Pose == EPose::Work || Pose == EPose::Tablet) ? 5.0 : 0.0), Dt, 3.0);
	const FVector At = FVector(P.X, P.Y, HipZ + Lift) + Right * Sway;
	const double Twist = bStepping ? FMath::Sin(2.0 * PI * Phase + 0.4) * 5.0 * Go : 0.0;
	const FTransform Hips(FRotator(-Go * 2.0, Yaw + Twist, Sway * 0.55), At);
	Parts[Pelvis]->SetWorldTransform(Hips);

	double LookYaw = 0.0, LookPitch = 0.0;
	if (!Look.IsZero())
	{
		const FRotator R = (Look - (At + FVector(0, 0, 75.0))).Rotation();
		LookYaw = FMath::Clamp(FMath::FindDeltaAngleDegrees(Yaw, R.Yaw), -78.0, 78.0);
		LookPitch = FMath::Clamp(FRotator::NormalizeAxis(R.Pitch), -22.0, 22.0);
	}
	else if (!bGoing && Pose == EPose::Work) { LookPitch = -14.0; LookYaw = FMath::PerlinNoise1D(Clock * 0.23f + 4.f) * 16.0; }
	else if (!bGoing) { LookYaw = FMath::PerlinNoise1D(Clock * 0.11f + 2.f) * 34.0; LookPitch = FMath::PerlinNoise1D(Clock * 0.13f + 8.f) * 8.0; }
	HeadYaw = FMath::FInterpTo(HeadYaw, LookYaw, Dt, 3.2);
	HeadPitch = FMath::FInterpTo(HeadPitch, LookPitch, Dt, 3.2);
	ChestYaw = FMath::FInterpTo(ChestYaw, LookYaw * 0.38, Dt, 2.0);
	// Kask gövdeye sabittir: baş dönüşünün çoğunu gövde yapar.
	const FTransform Chest(FRotator(-Lean + FMath::Sin(Clock * 1.25f) * 0.5, Yaw - Twist * 0.9 + ChestYaw, Sway * -0.3), Hips.TransformPositionNoScale(FVector(0, 0, WaistUp)));
	Parts[Torso]->SetWorldTransform(Chest);
	Parts[Helmet]->SetWorldTransform(FTransform(FRotator(-Lean * 0.35 + HeadPitch, Yaw + ChestYaw + FMath::Clamp(HeadYaw - ChestYaw, -42.0, 42.0), 0), Chest.TransformPositionNoScale(FVector(0, 0, NeckUp))));
	for (int32 s = 0; s < 2; ++s) { Leg(s, Hips); Arm(s, Chest, Dt); }
}

void AA9CrewMember::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (Parts.Num() < PartCount) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.05f);
	Clock += Dt;
	WaveLeft = FMath::Max(0.f, WaveLeft - Dt);
	Steer(Dt);
	Feet(Dt);
	SetActorLocation(P);
	Body(Dt);
}

FString AA9CrewMember::DebugText() const
{
	return FString::Printf(TEXT("%s: hız %.0f cm/s, sekme %.2f, hedefe %.0f cm, faz %.2f, duruş %d, en çok ayak kayması %.2f cm, iz %d"), NameOf(Index), Speed, Lope, FVector::Dist2D(P, Goal), Phase, static_cast<int32>(Pose), Slide, Prints ? Prints->GetInstanceCount() : 0);
}
