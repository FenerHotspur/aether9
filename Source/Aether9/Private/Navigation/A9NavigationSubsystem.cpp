// A9NavigationSubsystem.cpp

#include "Navigation/A9NavigationSubsystem.h"

#include "Blueprint/UserWidget.h"
#include "Camera/A9CameraManager.h"
#include "Camera/PlayerCameraManager.h"
#include "Cinematics/A9CinematicDirector.h"
#include "CollisionQueryParams.h"
#include "Core/Aether9CVars.h"
#include "EarthReturn/A9EarthReturnController.h"
#include "Expedition/A9ExpeditionController.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9MissionProgram.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Navigation/A9NavigationWidget.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Nav, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarCorridor(TEXT("a9.Koridor"), 1, TEXT("Kolay düzeyde inişte camdaki koridor: 0 kapalı, 1 açık."));
	TAutoConsoleVariable<int32> CVarSight(TEXT("a9.Nisangah"), 1, TEXT("Cam nişangâhı: 0 = kapalı, 1 = uçuş modeline göre, 2 = tam."));

	FAutoConsoleCommandWithWorldAndArgs CmdTarget(TEXT("a9.Hedef"), TEXT("İniş hedefi: <dx> <dy> (m, dünya) kaydır | durum | olc"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9NavigationSubsystem* N = World ? World->GetSubsystem<UA9NavigationSubsystem>() : nullptr;
			if (!N) { return; }
			if (Args.Num() >= 2) { N->OffsetTarget(FVector2D(FCString::Atof(*Args[0]), FCString::Atof(*Args[1]))); }
			UE_LOG(LogA9Nav, Display, TEXT("[A9] Seyrüsefer: %s"), *N->DebugState());
		}));
}

bool UA9NavigationSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9NavigationSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9NavigationSubsystem, STATGROUP_Tickables); }

void UA9NavigationSubsystem::Deinitialize()
{
	if (Widget) { Widget->RemoveFromParent(); Widget = nullptr; }
	Super::Deinitialize();
}

float UA9NavigationSubsystem::NormalizeHeading(float Deg)
{
	const float H = FMath::Fmod(Deg, 360.f);
	return H < 0.f ? H + 360.f : H;
}

int32 UA9NavigationSubsystem::GetLevel() const
{
	const int32 Mode = CVarSight.GetValueOnGameThread();
	if (Mode <= 0) { return 0; }
	if (Mode == 1 && Aether9CVars::IsSimpleMode()) { return 0; }      // Easy Drive: bilgisayar uçurur; yön talimatı kafa karıştırır
	if (Mode >= 2 || Aether9CVars::IsEasyMode()) { return 3; }
	if (Aether9CVars::GetRealism() < 2) { return 2; }
	const UA9CameraManager* Cam = GetWorld()->GetSubsystem<UA9CameraManager>();
	return Cam && Cam->IsExterior() ? 1 : 0;   // Advanced: kabinde yalnız gerçek göstergeler
}

bool UA9NavigationSubsystem::IsDisplayAllowed() const
{
	const UWorld* World = GetWorld();
	const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	if (!PC || AA9ExpeditionController::IsExternalMission(World)) { return false; }
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	const UA9CinematicDirector* Cine = World->GetSubsystem<UA9CinematicDirector>();
	const UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>();
	const UA9CameraManager* Cam = World->GetSubsystem<UA9CameraManager>();
	if ((Menu && Menu->IsMenuOpen()) || (Cine && Cine->IsPlaying()) || !Story) { return false; }
	const EA9StoryPhase P = Story->GetPhase();
	if (P == EA9StoryPhase::Flashback || P == EA9StoryPhase::Boot || P == EA9StoryPhase::Restarting || P == EA9StoryPhase::Handoff) { return false; }
	// Gövde kamerası (belgesel) temiz kalır.
	return PC->GetViewTarget() == PC->GetPawn() || (Cam && Cam->OwnsView());
}

bool UA9NavigationSubsystem::FindFlatSite(const UWorld* World, const FCollisionQueryParams& Query, const FVector& Nominal, float YawDeg, int32 Rings, FVector& OutLocation, float& OutSlopeDeg)
{
	auto Ground = [&](const FVector& P, double& Z)
	{
		FHitResult H;
		if (!World->LineTraceSingleByChannel(H, P, P - FVector(0, 0, 5.0e5), ECC_Visibility, Query)) { return false; }
		Z = H.ImpactPoint.Z;
		return true;
	};
	constexpr double Radius = 450.0;   // iniş ayağı açıklığı
	double Best = TNumericLimits<double>::Max();
	bool bFound = false;
	for (int32 Ring = 0; Ring <= Rings; ++Ring)
	{
		const int32 Count = Ring == 0 ? 1 : 6 + 2 * Ring;
		for (int32 k = 0; k < Count; ++k)
		{
			const FVector Cand = Nominal + FRotator(0.f, YawDeg + 360.f * k / Count, 0.f).Vector() * (Ring * 1000.0);
			double Zc = 0.0;
			if (!Ground(Cand, Zc)) { continue; }
			double Lo = Zc, Hi = Zc, Gx = 0.0, Gy = 0.0;
			bool bAll = true;
			for (int32 j = 0; j < 8 && bAll; ++j)
			{
				const FVector D = FRotator(0.f, 45.f * j, 0.f).Vector();
				double Z = 0.0;
				bAll = Ground(Cand + D * Radius, Z);
				Lo = FMath::Min(Lo, Z); Hi = FMath::Max(Hi, Z);
				Gx += D.X * Z; Gy += D.Y * Z;
			}
			const double Score = Hi - Lo + Ring * 2.0;   // eşitlikte yakın olan
			if (!bAll || Score >= Best) { continue; }
			Best = Score;
			bFound = true;
			OutLocation = FVector(Cand.X, Cand.Y, Zc);
			// En küçük kareler düzlemi: eşit aralıklı 8 nokta için eğim = toplam / (4 R).
			OutSlopeDeg = static_cast<float>(FMath::RadiansToDegrees(FMath::Atan(FMath::Sqrt(Gx * Gx + Gy * Gy) / (4.0 * Radius))));
		}
	}
	return bFound;
}

FA9MarkerSolution UA9NavigationSubsystem::Solve(const FVector& World, const FVector& CameraLocation, const FQuat& CameraRotation, float HorizontalFovDeg, const FVector2D& Size, const TArray<FVector2D>& Region)
{
	FA9MarkerSolution Out;
	if (Region.Num() < 3 || Size.X < 1.0 || Size.Y < 1.0) { return Out; }
	const FVector V = CameraRotation.UnrotateVector(World - CameraLocation);
	const double F = Size.X * 0.5 / FMath::Tan(FMath::DegreesToRadians(HorizontalFovDeg * 0.5));   // piksel, yatay görüş sabit
	Out.bInFront = V.X > 1.0;
	FVector2D Centre = FVector2D::ZeroVector;
	for (const FVector2D& P : Region) { Centre += P; }
	Centre /= Region.Num();
	auto Contains = [&Region](const FVector2D& P)
	{
		int32 Sign = 0;
		for (int32 i = 0; i < Region.Num(); ++i)
		{
			const FVector2D& A = Region[i];
			const FVector2D& B = Region[(i + 1) % Region.Num()];
			const double C = FVector2D::CrossProduct(B - A, P - A);
			const int32 S = C > 0.0 ? 1 : (C < 0.0 ? -1 : 0);
			if (S != 0) { if (Sign == 0) { Sign = S; } else if (S != Sign) { return false; } }
		}
		return true;
	};
	const FVector2D Raw = Out.bInFront ? FVector2D(Size.X * 0.5 + V.Y / V.X * F, Size.Y * 0.5 - V.Z / V.X * F) : FVector2D::ZeroVector;
	if (Out.bInFront && Contains(Raw)) { Out.bInside = true; Out.Position = Raw; Out.Direction = (Raw - Centre).GetSafeNormal(); return Out; }
	// Kadraj dışı: öndeyse bölgenin ortasından izdüşüme, arkadaysa görüş uzayındaki yana / yukarı bileşene doğru.
	FVector2D Dir = Out.bInFront ? Raw - Centre : FVector2D(V.Y, -V.Z);
	if (!Dir.Normalize()) { Dir = FVector2D(0.0, 1.0); }   // tam arkada: aşağı
	Out.Direction = Dir;
	double T = TNumericLimits<double>::Max();
	for (int32 i = 0; i < Region.Num(); ++i)
	{
		const FVector2D A = Region[i];
		const FVector2D E = Region[(i + 1) % Region.Num()] - A;
		const double Den = FVector2D::CrossProduct(Dir, E);
		if (FMath::Abs(Den) < 1.e-9) { continue; }
		const double t = FVector2D::CrossProduct(A - Centre, E) / Den;
		const double u = FVector2D::CrossProduct(A - Centre, Dir) / Den;
		if (t > 0.0 && u >= -1.e-6 && u <= 1.0 + 1.e-6) { T = FMath::Min(T, t); }
	}
	Out.Position = T < 1.e8 ? Centre + Dir * T : Centre;
	return Out;
}

FVector2D UA9NavigationSubsystem::WantedAccel(const FVector2D& D, const FVector2D& V, float AltitudeM, float SinkMps)
{
	// Kalan süreye göre yatay hız isteği; temasa yakın yalnız sürüklenme sıfırlanır.
	const double Time = FMath::Clamp(AltitudeM / FMath::Max(SinkMps, 1.0f) * 0.5, 6.0, 25.0);
	const double MaxSpeed = AltitudeM < 8.f ? 0.0 : FMath::Clamp(AltitudeM * 0.08, 0.6, 8.0);
	const FVector2D Wanted = (D / Time).GetClampedToMaxSize(MaxSpeed);
	return ((Wanted - V) / 4.0).GetClampedToMaxSize(1.62 * 0.21);      // en çok ~12 derece
}

FVector UA9NavigationSubsystem::PredictPath(const FVector& OffsetM, const FVector& VelocityMps, TArray<FVector>& Out)
{
	constexpr double Step = 0.5;
	FVector P = FVector::ZeroVector, V = VelocityMps;
	Out.Reset(); Out.Add(P);
	for (int32 i = 0; i < 600; ++i)
	{
		const FVector D = OffsetM - P;
		const float Height = static_cast<float>(-D.Z);
		if (Height <= 0.05f) { break; }
		const FVector2D A = WantedAccel(FVector2D(D.X, D.Y), FVector2D(V.X, V.Y), Height, static_cast<float>(FMath::Max(-V.Z, 0.0)));
		V.X += A.X * Step; V.Y += A.Y * Step;
		V.Z = FMath::FInterpConstantTo(static_cast<float>(V.Z), UA9LandingGuideSubsystem::GetProfileSinkRate(Height), static_cast<float>(Step), 1.4f);      // motorun rahat verdiği düşey değişim
		P += V * Step;
		Out.Add(P);
	}
	return V;
}

FVector2D UA9NavigationSubsystem::ComputeDirector(const FVector& OffsetM, const FVector& VelocityMps, const FQuat& CraftRotation, float AltitudeM, float SinkMps)
{
	constexpr double LunarG = 1.62;
	const FVector2D Accel = WantedAccel(FVector2D(OffsetM.X, OffsetM.Y), FVector2D(VelocityMps.X, VelocityMps.Y), AltitudeM, SinkMps);
	const FVector Thrust = FVector(Accel.X, Accel.Y, LunarG).GetSafeNormal();
	const FVector Body = CraftRotation.UnrotateVector(Thrust);
	const double Z = FMath::Max(Body.Z, 0.05);
	return FVector2D(FMath::RadiansToDegrees(FMath::Atan2(Body.Y, Z)), FMath::RadiansToDegrees(FMath::Atan2(Body.X, Z)));
}

void UA9NavigationSubsystem::Acquire(ASpacecraftActor* C)
{
	const UWorld* World = GetWorld();
	const UA9MissionProgram* Program = World->GetSubsystem<UA9MissionProgram>();
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Site), true, C);
	TArray<AActor*> Attached;
	C->GetAttachedActors(Attached, true, true);
	Q.AddIgnoredActors(Attached);
	const FVector Craft0 = C->GetActorLocation();
	const float Yaw = static_cast<float>(C->GetActorRotation().Yaw);
	bSiteIsPad = Program && Program->HasPad();
	if (bSiteIsPad)
	{
		FVector P;
		FVector Above = Program->GetPadLocation();
		Site = Above;
		Above.Z += 5000.0;
		FindFlatSite(World, Q, Above, Yaw, 0, P, SiteSlope);
		SiteName = TEXT("LZ-BEACON");
		bSite = true;
	}
	else
	{
		SiteName = TEXT("LZ-ALPHA");
		// Hedef burnun 70 m ilerisindeki bölgenin en düz yeridir: son yaklaşmada ön camdan görünür.
		bSite = FindFlatSite(World, Q, Craft0 + FRotator(0.f, Yaw, 0.f).Vector() * 7000.0, Yaw, 3, Site, SiteSlope);
	}
	UE_LOG(LogA9Nav, Display, TEXT("[A9] Hedef alındı: %s %d, %s, arazi eğimi %.1f derece, araca %.0f m yatay"), *SiteName, bSite ? 1 : 0, *Site.ToCompactString(), SiteSlope, FVector::Dist2D(Site, Craft0) * 0.01);
}

void UA9NavigationSubsystem::OffsetTarget(const FVector2D& Metres)
{
	if (bSite) { Site += FVector(Metres.X * 100.0, Metres.Y * 100.0, 0.0); }
}

void UA9NavigationSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World && World->HasBegunPlay() ? World->GetFirstPlayerController() : nullptr;
	const UA9StoryLoopSubsystem* Story = World ? World->GetSubsystem<UA9StoryLoopSubsystem>() : nullptr;
	if (!PC || !PC->IsLocalController() || !Story) { return; }
	if (!Craft.IsValid()) { for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { Craft = *It; break; } }
	ASpacecraftActor* C = Craft.Get();
	if (!C) { return; }

	const EA9StoryPhase Phase = Story->GetPhase();
	if (static_cast<uint8>(Phase) != LastPhase)
	{
		LastPhase = static_cast<uint8>(Phase);
		if (Phase == EA9StoryPhase::Descent) { Acquire(C); }
		else if (Phase == EA9StoryPhase::Boot || Phase == EA9StoryPhase::Off || Phase == EA9StoryPhase::Orbit) { bSite = false; }
	}

	FA9NavState S;
	const FSpacecraftTelemetry& T = C->GetTelemetryComponent()->GetTelemetry();
	const FVector L = C->GetActorLocation();
	S.Heading = NormalizeHeading(static_cast<float>(C->GetActorRotation().Yaw));
	S.VerticalSpeed = T.VerticalSpeed;
	S.HorizontalSpeed = T.HorizontalSpeed;
	S.LateralSpeed = T.LateralDrift;
	S.ForwardSpeed = T.ForwardDrift;
	S.bLanded = C->HasLanded();
	auto Aim = [&S, &L]()
	{
		const FVector D = S.World - L;
		S.Bearing = NormalizeHeading(static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))));
		S.Relative = FRotator::NormalizeAxis(S.Bearing - S.Heading);
		S.HeightDiffM = static_cast<float>(D.Z * 0.01);
		S.GroundRangeM = static_cast<float>(FVector2D(D.X, D.Y).Size() * 0.01);
		S.RangeM = static_cast<float>(D.Size() * 0.01);
	};
	if (Story->IsOrbitActive())
	{
		S.AltitudeM = T.TrueAltitude;
		S.bAltitudeValid = true;
		S.BurnProgress = Story->GetOrbitProgress();
		if (const AStaticMeshActor* Moon = Story->GetMoonActor())
		{
			// Küre ölçekli bir temsildir: yön gerçektir, uzaklık olarak yüzeye irtifa verilir.
			S.Target = EA9NavTarget::Moon;
			S.Name = TEXT("MOON");
			S.World = Moon->GetActorLocation();
			Aim();
			S.RangeM = T.TrueAltitude;
		}
		S.Status = Phase == EA9StoryPhase::Deorbit ? FString::Printf(TEXT("BRAKING %d%%"), FMath::RoundToInt(S.BurnProgress * 100.f)) : TEXT("IN ORBIT");
		S.bStatusGood = true;
	}
	else
	{
		// Ekrandaki irtifa radarındır; kilit yoksa sayı uydurulmaz.
		S.bAltitudeValid = T.bRadarLock;
		S.AltitudeM = T.RadarAltitude;
		if (bSite)
		{
			S.Target = EA9NavTarget::Site;
			S.Name = SiteName;
			S.World = Site;
			S.SiteSlopeDeg = SiteSlope;
			Aim();
			const float Height = FMath::Max(-S.HeightDiffM, 0.f);
			const float Sink = FMath::Max(-T.VerticalSpeed, 0.f);
			S.WantedSink = -UA9LandingGuideSubsystem::GetProfileSinkRate(Height);
			const bool bFlying = Phase == EA9StoryPhase::Descent || Phase == EA9StoryPhase::Crisis || Phase == EA9StoryPhase::Recovery;
			if (S.bLanded) { S.Status = S.GroundRangeM < 15.f ? TEXT("DOWN AT THE SITE") : FString::Printf(TEXT("DOWN %d M FROM SITE"), FMath::RoundToInt(S.GroundRangeM)); S.bStatusGood = Story->GetVerdict() != EA9LandingVerdict::Failed; if (!S.bStatusGood) { S.Status = TEXT("LANDING FAILED"); } }
			else if (bFlying)
			{
				S.bDirector = T.TiltDeg < 60.f;
				if (S.bDirector) { S.Director = ComputeDirector((S.World - L) * 0.01, C->GetVelocity() * 0.01, C->GetActorQuat(), Height, Sink); }
				// Durum: güvenli yörünge iddiası değildir, yalnız ölçülen sapmaların özetidir.
				if (Sink > S.WantedSink * 1.35f + 0.8f) { S.Status = TEXT("SINK RATE HIGH"); }
				else if (T.TrueAltitude < 60.f && T.HorizontalSpeed > 2.f) { S.Status = TEXT("DRIFT HIGH"); }
				else if (S.GroundRangeM < 10.f && T.HorizontalSpeed < 1.5f) { S.Status = TEXT("OVER THE SITE"); S.bStatusGood = true; }
				else if (S.Director.Size() < 3.0) { S.Status = TEXT("ON COURSE"); S.bStatusGood = true; }
				else { S.Status = TEXT("CORRECT COURSE"); }
			}
		}
	}
	State = S;

	// Koridor saniyede dört kez, gerçek konum ve hızdan yeniden hesaplanır; oyuncu saparsa yeni yol gösterilir.
	CorridorTimer -= DeltaTime;
	if (!S.bDirector || CVarCorridor.GetValueOnGameThread() == 0 || GetLevel() < 3) { Corridor.Reset(); Way.Reset(); CorridorTimer = 0.f; }
	else if (CorridorTimer <= 0.f)
	{
		CorridorTimer = 0.25f;
		TArray<FVector> Local;
		const FVector To = (S.World - L) * 0.01;
		PredictPath(To, C->GetVelocity() * 0.01, Local);
		Way.Reset(Local.Num()); Corridor.Reset();
		for (int32 i = 0; i < Local.Num(); i += 2) { Way.Add(L + Local[i] * 100.0); }
		static const double Heights[] = { 260.0, 190.0, 140.0, 100.0, 70.0, 46.0, 28.0, 14.0 };
		for (const double Up : Heights)
		{
			for (int32 i = 1; i < Local.Num(); ++i)
			{
				const double A0 = Local[i - 1].Z - To.Z, A1 = Local[i].Z - To.Z;
				if (A0 >= Up && A1 < Up && A0 < -To.Z - 6.0)      // aracın hemen altındaki kapı camda görünmez, çizilmez
				{
					FGate& G = Corridor.AddDefaulted_GetRef();
					G.At = L + FMath::Lerp(Local[i - 1], Local[i], (A0 - Up) / FMath::Max(A0 - A1, 1.e-6)) * 100.0;
					G.Half = FMath::Clamp(3.0 + Up * 0.055, 3.4, 15.0) * 100.0;
					break;
				}
			}
		}
	}

	if (!Widget)
	{
		Widget = CreateWidget<UA9NavigationWidget>(PC, UA9NavigationWidget::StaticClass());
		if (Widget) { Widget->SetSource(this); Widget->AddToViewport(-5); }
	}
}

FString UA9NavigationSubsystem::DebugState() const
{
	return FString::Printf(TEXT("hedef=%s uzaklik=%.0f yatay=%.1f yon=%.0f kerteriz=%.0f bagil=%.0f dH=%.0f egim=%.1f direktor=%d (%.1f sag, %.1f ileri) durum=%s duzey=%d gosterim=%d | %s"), *State.Name, State.RangeM, State.GroundRangeM, State.Heading, State.Bearing,
		State.Relative, State.HeightDiffM, State.SiteSlopeDeg, State.bDirector ? 1 : 0, State.Director.X, State.Director.Y, *State.Status, GetLevel(), IsDisplayAllowed() ? 1 : 0, Widget ? *Widget->DebugState() : TEXT("-"));
}
