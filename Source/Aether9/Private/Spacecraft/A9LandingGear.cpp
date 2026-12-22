// A9LandingGear.cpp

#include "Spacecraft/A9LandingGear.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/PrimitiveComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Gear, Log, All);

namespace
{
	const FVector2D GearAxis(-46.0, 40.0);   // gövde ekseni, araç yerelinde (kokpit yerleşimi)
	constexpr double PadRadius = 47.0;       // cm

	bool GearGround(const ASpacecraftActor* Craft, const FVector& At, FVector& OutPoint, FVector* OutNormal = nullptr)
	{
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Gear), true, Craft);
		TArray<AActor*> Attached;
		Craft->GetAttachedActors(Attached, true, true);
		Q.AddIgnoredActors(Attached);
		for (FConstPlayerControllerIterator It = Craft->GetWorld()->GetPlayerControllerIterator(); It; ++It) { if (It->IsValid() && (*It)->GetPawn()) { Q.AddIgnoredActor((*It)->GetPawn()); } }
		FHitResult H;
		if (!Craft->GetWorld()->LineTraceSingleByChannel(H, FVector(At.X, At.Y, At.Z + 3000.0), FVector(At.X, At.Y, At.Z - 200000.0), ECC_Visibility, Q)) { return false; }
		OutPoint = H.ImpactPoint;
		if (OutNormal) { *OutNormal = H.ImpactNormal; }
		return true;
	}

	/** Taban diskinin altındaki en yüksek zemin noktası: taban onun üstüne oturur. */
	bool GearPadGround(const ASpacecraftActor* Craft, const FVector& Pad, double& OutZ)
	{
		OutZ = -1.0e12;
		static const FVector2D S[5] = { FVector2D(0, 0), FVector2D(0.7, 0), FVector2D(-0.7, 0), FVector2D(0, 0.7), FVector2D(0, -0.7) };
		for (const FVector2D& O : S)
		{
			FVector P;
			if (GearGround(Craft, Pad + FVector(O.X * PadRadius, O.Y * PadRadius, 0.0), P)) { OutZ = FMath::Max(OutZ, P.Z); }
		}
		return OutZ > -1.0e11;
	}

	ASpacecraftActor* GearCraft(UWorld* World)
	{
		if (World) { for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { return *It; } }
		return nullptr;
	}

	/**
	 * a9.Fizik <ad> <sn>: kare kare titreme ölçümü.
	 *   araç: komşu iki kare arasında hız değişiminin düzgün ivmeden sapması; dönme hızının işaret değiştirme sayısı;
	 *   ekran: aracın ve 100 m ilerideki zemin noktasının ekrandaki yerinin düzgün hareketten sapması (1080 satıra göre piksel).
	 */
	struct FJitterProbe
	{
		TWeakObjectPtr<UWorld> World;
		FString Name;
		double Left = 0.0, Time = 0.0;
		int32 N = 0, Flips = 0, Spikes = 0;
		FVector LastP[3], Fixed = FVector::ZeroVector, StartP = FVector::ZeroVector;
		FQuat StartQ = FQuat::Identity;
		FVector LastW = FVector::ZeroVector;
		FVector2D LastS[2][2];
		double LastDt = 0.0, SumA = 0.0, MaxA = 0.0, SumW = 0.0, MaxW = 0.0, SumS[2] = { 0, 0 }, MaxS[2] = { 0, 0 }, MinGap = 1.0e9, MaxGap = -1.0e9;
		FDelegateHandle Handle;

		static bool Project(const APlayerCameraManager* C, const FVector& P, FVector2D& Out)
		{
			const FVector L = C->GetCameraRotation().UnrotateVector(P - C->GetCameraLocation());
			if (L.X < 30.0) { return false; }
			const double F = 960.0 / FMath::Tan(FMath::DegreesToRadians(FMath::Max(C->GetFOVAngle(), 5.f) * 0.5));
			Out = FVector2D(L.Y / L.X * F, L.Z / L.X * F);
			return true;
		}

		void Tick(UWorld* W, float Dt)
		{
			if (W != World.Get() || Dt <= UE_KINDA_SMALL_NUMBER) { return; }
			ASpacecraftActor* C = GearCraft(W);
			const APlayerController* PC = W->GetFirstPlayerController();
			if (!C || !PC || !PC->PlayerCameraManager) { return; }
			const FVector P = C->GetActorLocation();
			if (N == 0) { StartP = P; StartQ = C->GetActorQuat(); Fixed = P + C->GetActorForwardVector() * 10000.0; }
			const FVector Omega = Cast<UPrimitiveComponent>(C->GetRootComponent())->GetPhysicsAngularVelocityInDegrees();
			FVector2D S[2];
			const bool bS[2] = { Project(PC->PlayerCameraManager, C->GetActorTransform().TransformPositionNoScale(FVector(GearAxis.X, GearAxis.Y, -70.0)), S[0]), Project(PC->PlayerCameraManager, Fixed, S[1]) };
			if (N >= 2)
			{
				const double A = ((P - LastP[0]) / Dt - (LastP[0] - LastP[1]) / LastDt).Size();
				SumA += A * A; MaxA = FMath::Max(MaxA, A);
				SumW += Omega.SizeSquared(); MaxW = FMath::Max(MaxW, Omega.Size());
				for (int32 i = 0; i < 3; ++i) { Flips += Omega[i] * LastW[i] < 0.0 && FMath::Abs(Omega[i] - LastW[i]) > 0.05 ? 1 : 0; }
				for (int32 k = 0; k < 2; ++k)
				{
					if (!bS[k]) { continue; }
					const double E = (S[k] - LastS[k][0] - (LastS[k][0] - LastS[k][1]) * (Dt / LastDt)).Size();
					if (E > 200.0) { continue; }   // kamera kesmesi
					SumS[k] += E * E; MaxS[k] = FMath::Max(MaxS[k], E);
					if (E > 2.0) { ++Spikes; }
				}
			}
			if (N % 15 == 0 && C->HasLanded())
			{
				double G[4];
				const int32 M = A9LandingGear::Gaps(C, G);
				for (int32 i = 0; i < M; ++i) { MinGap = FMath::Min(MinGap, G[i]); MaxGap = FMath::Max(MaxGap, G[i]); }
			}
			if (Name.StartsWith(TEXT("iz")) && N > 20 && N <= 60)
			{
				UE_LOG(LogA9Gear, Display, TEXT("[A9] IZ %s %d: dt %.3f ms, gorunen hiz %.1f, fizik hizi %.1f cm/s"), *Name, N, Dt * 1000.0, (P.Z - LastP[0].Z) / Dt, Cast<UPrimitiveComponent>(C->GetRootComponent())->GetPhysicsLinearVelocity().Z);
			}
			LastP[1] = LastP[0]; LastP[0] = P; LastW = Omega; LastDt = Dt;
			for (int32 k = 0; k < 2; ++k) { LastS[k][1] = LastS[k][0]; LastS[k][0] = S[k]; }
			++N; Time += Dt; Left -= Dt;
			if (Left > 0.0) { return; }
			const double M = FMath::Max(N - 2, 1);
			UE_LOG(LogA9Gear, Display, TEXT("[A9] FIZIK %s: %d kare %.1f sn | hiz sapmasi rms %.2f en cok %.2f cm/s | donme rms %.3f en cok %.3f derece/s, yon degisimi %.1f/sn | ekran arac rms %.2f en cok %.2f, zemin rms %.2f en cok %.2f px, 2px ustu %d | yer %.2f cm, aci %.3f derece kaydi | indi %d park %d | ayak boslugu %.1f .. %.1f cm"),
				*Name, N, Time, FMath::Sqrt(SumA / M), MaxA, FMath::Sqrt(SumW / M), MaxW, Flips / Time, FMath::Sqrt(SumS[0] / M), MaxS[0], FMath::Sqrt(SumS[1] / M), MaxS[1], Spikes,
				FVector::Dist(P, StartP), FMath::RadiansToDegrees(C->GetActorQuat().AngularDistance(StartQ)), C->HasLanded() ? 1 : 0, C->GetFlightComponent()->IsParked() ? 1 : 0, MinGap < 1.0e8 ? MinGap : 0.0, MaxGap > -1.0e8 ? MaxGap : 0.0);
			FWorldDelegates::OnWorldPostActorTick.Remove(Handle);
			World = nullptr;
		}
	};
	FJitterProbe GProbe;

	FAutoConsoleCommandWithWorldAndArgs CmdProbe(TEXT("a9.Fizik"), TEXT("Titreme ve temas ölçümü: a9.Fizik <ad> <sn>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (GProbe.World.IsValid()) { FWorldDelegates::OnWorldPostActorTick.Remove(GProbe.Handle); }
			GProbe = FJitterProbe();
			GProbe.World = World;
			GProbe.Name = Args.Num() > 0 ? Args[0] : TEXT("olcum");
			GProbe.Left = Args.Num() > 1 ? FMath::Clamp(FCString::Atod(*Args[1]), 0.5, 300.0) : 5.0;
			GProbe.Handle = FWorldDelegates::OnWorldPostActorTick.AddLambda([](UWorld* W, ELevelTick, float Dt) { GProbe.Tick(W, Dt); });
		}));

	FAutoConsoleCommandWithWorldAndArgs CmdDrop(TEXT("a9.Birak"), TEXT("İniş denemesi: a9.Birak <doğu m> <kuzey m> <alçalma m/s> <yatay m/s> <eğim derece>. Araç seçilen yerin 2,5 m üstünden bırakılır."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			ASpacecraftActor* C = GearCraft(World);
			if (!C) { return; }
			auto F = [&Args](int32 i, double D) { return Args.Num() > i ? FCString::Atod(*Args[i]) : D; };
			static FVector Home = FVector::ZeroVector;
			if (Home.IsZero()) { Home = C->GetActorLocation(); }
			const double Yaw = C->GetActorRotation().Yaw;
			const FVector At = Home + FVector(F(0, 0.0), F(1, 0.0), 0.0) * 100.0;
			FVector G, N;
			if (!GearGround(C, FVector(At.X, At.Y, 100000.0), G, &N)) { return; }
			const double Foot = C->GetTelemetryComponent()->GetFootpadOffsetCm();
			C->SetActorLocationAndRotation(G + FVector(0, 0, Foot + 250.0), FRotator(F(4, 0.0), Yaw, 0.0), false, nullptr, ETeleportType::TeleportPhysics);
			C->ResetLandingState();
			C->SetThrottleLever(0.f);
			if (UPrimitiveComponent* R = Cast<UPrimitiveComponent>(C->GetRootComponent()))
			{
				R->SetPhysicsLinearVelocity(FRotator(0, Yaw, 0).Vector() * F(3, 0.0) * 100.0 - FVector(0, 0, F(2, 1.5) * 100.0));
				R->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
			}
			UE_LOG(LogA9Gear, Display, TEXT("[A9] BIRAK: yer (%.0f, %.0f) m, zemin egimi %.1f derece, %.1f m/s dikey, %.1f m/s yatay, egim %.0f"), F(0, 0.0), F(1, 0.0), FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(N.Z, -1.0, 1.0))), F(2, 1.5), F(3, 0.0), F(4, 0.0));
		}));

	FAutoConsoleCommandWithWorldAndArgs CmdPads(TEXT("a9.Ayak"), TEXT("Ayak tabanı boşlukları: a9.Ayak [otur]"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			ASpacecraftActor* C = GearCraft(World);
			if (!C) { return; }
			const bool bMoved = Args.Num() > 0 && Args[0] == TEXT("otur") && A9LandingGear::Settle(C, true);
			FVector L[4];
			double G[4] = { 0, 0, 0, 0 };
			A9LandingGear::Pads(C, L);
			const int32 M = A9LandingGear::Gaps(C, G);
			UE_LOG(LogA9Gear, Display, TEXT("[A9] AYAK: %d taban, bosluk %.1f %.1f %.1f %.1f cm, egim %.1f derece, tasindi %d | yerel %s | %s | %s | %s"), M, G[0], G[1], G[2], G[3],
				FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(C->GetActorUpVector().Z, -1.0, 1.0))), bMoved ? 1 : 0, *L[0].ToCompactString(), *L[1].ToCompactString(), *L[2].ToCompactString(), *L[3].ToCompactString());
		}));
}

int32 A9LandingGear::Pads(const ASpacecraftActor* Craft, FVector (&Out)[4])
{
	for (FVector& P : Out) { P = FVector::ZeroVector; }
	if (!Craft) { return 0; }
	const double Foot = Craft->GetTelemetryComponent()->GetFootpadOffsetCm();
	const FTransform T(Craft->GetActorQuat(), Craft->GetActorLocation());
	TArray<AActor*> Attached;
	Craft->GetAttachedActors(Attached, true, true);
	int32 N = 0;
	for (const AActor* A : Attached)
	{
		if (!A || !A->ActorHasTag(TEXT("A9_Temas"))) { continue; }
		const UStaticMeshComponent* C = A->FindComponentByClass<UStaticMeshComponent>();
		if (!C || !C->GetStaticMesh() || N >= 4) { continue; }
		const FBox B = C->GetStaticMesh()->GetBoundingBox().TransformBy(C->GetComponentTransform().GetRelativeTransform(T));
		const FVector2D Mid(B.GetCenter().X - GearAxis.X, B.GetCenter().Y - GearAxis.Y);
		// Bacaklar dört ana yöndedir; taban dış uçtadır.
		FVector P(GearAxis.X, GearAxis.Y, -Foot);
		if (FMath::Abs(Mid.X) > FMath::Abs(Mid.Y)) { P.X = Mid.X > 0.0 ? B.Max.X - PadRadius : B.Min.X + PadRadius; }
		else { P.Y = Mid.Y > 0.0 ? B.Max.Y - PadRadius : B.Min.Y + PadRadius; }
		Out[N++] = P;
	}
	return N;
}

int32 A9LandingGear::Gaps(const ASpacecraftActor* Craft, double (&Out)[4])
{
	FVector L[4];
	const int32 N = Pads(Craft, L);
	int32 M = 0;
	const FTransform T(Craft->GetActorQuat(), Craft->GetActorLocation());
	for (int32 i = 0; i < N; ++i)
	{
		const FVector P = T.TransformPositionNoScale(L[i]);
		double Z;
		if (GearPadGround(Craft, P, Z)) { Out[M++] = P.Z - Z; }
	}
	return M;
}

bool A9LandingGear::Settle(ASpacecraftActor* Craft, bool bForce)
{
	FVector L[4];
	if (!Craft || Pads(Craft, L) != 4) { return false; }
	double G[4];
	if (!bForce && Gaps(Craft, G) == 4)
	{
		const double Lo = FMath::Min(FMath::Min(G[0], G[1]), FMath::Min(G[2], G[3])), Hi = FMath::Max(FMath::Max(G[0], G[1]), FMath::Max(G[2], G[3]));
		if (Lo > -15.0 && Lo < 25.0 && Hi < 70.0) { return false; }   // zaten ayaklarının üstünde
	}
	const FQuat Yaw(FVector::UpVector, FMath::DegreesToRadians(Craft->GetActorRotation().Yaw));
	const FVector Home = Craft->GetActorLocation();
	FQuat Q = Yaw;
	FVector At = Home;
	for (int32 Pass = 0; Pass < 4; ++Pass)
	{
		FVector P[4];
		double Lift = -1.0e12;
		for (int32 i = 0; i < 4; ++i)
		{
			P[i] = At + Q.RotateVector(L[i]);
			double Z;
			if (!GearPadGround(Craft, P[i], Z)) { return false; }
			P[i].Z = Z;
		}
		// En uzak çiftler köşegendir: düzlemin normali.
		int32 Opp = 1;
		for (int32 i = 2; i < 4; ++i) { if (FVector::DistSquared2D(P[0], P[i]) > FVector::DistSquared2D(P[0], P[Opp])) { Opp = i; } }
		const int32 A = Opp == 1 ? 2 : 1, B = 6 - Opp - A;
		FVector N = FVector::CrossProduct(P[0] - P[Opp], P[A] - P[B]).GetSafeNormal();
		if (N.Z < 0.0) { N = -N; }
		if (N.Z < 0.94) { N = FMath::Lerp(FVector::UpVector, N, 0.6).GetSafeNormal(); }   // 20 dereceden dik zemine yaslanmaz
		Q = FQuat::FindBetweenNormals(FVector::UpVector, N) * Yaw;
		for (int32 i = 0; i < 4; ++i) { Lift = FMath::Max(Lift, P[i].Z - Q.RotateVector(L[i]).Z); }
		At = FVector(Home.X, Home.Y, Lift - 2.0);   // tabanlar toza 2 cm oturur
	}
	Craft->SetActorLocationAndRotation(At, Q, false, nullptr, ETeleportType::TeleportPhysics);
	if (UPrimitiveComponent* R = Cast<UPrimitiveComponent>(Craft->GetRootComponent()))
	{
		R->SetPhysicsLinearVelocity(FVector::ZeroVector);
		R->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}
	UE_LOG(LogA9Gear, Display, TEXT("[A9] Araç ayaklarının üstüne oturtuldu: %.1f cm yükseldi, eğim %.1f derece"), At.Z - Home.Z, FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Q.GetUpVector().Z, -1.0, 1.0))));
	return true;
}
