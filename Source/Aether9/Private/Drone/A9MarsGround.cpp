// A9MarsGround.cpp

#include "Drone/A9MarsGround.h"

#include "Autonomy/A9MarsSite.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#if WITH_EDITOR
#include "StaticMeshCompiler.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogA9Mars, Log, All);

namespace
{
	constexpr double SkyHigh = 6000000.0;      // cm
	UStaticMesh* MarsMesh(const TCHAR* Name)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Mars/Meshes/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
#if WITH_EDITOR
		// Yeni alınan model arka planda derlenirken çarpışması yoktur; zemin ölçümü yanlış çıkmasın diye bitmesi beklenir.
		if (M && M->IsCompiling()) { FStaticMeshCompilingManager::Get().FinishCompilation({ M }); }
#endif
		return M;
	}
}

// Yerel saat, güneşin doğuşundan batışına (6.2 - 18.5). Zar değildir: her uçuş sırayla başka bir saate düşer.
double AA9MarsGround::LocalHour(int32 Flight) { return 7.0 + FMath::Frac(0.655 + FMath::Max(Flight, 0) * 0.382) * 11.3; }
double AA9MarsGround::HeightAt(double Hour) { return 45.0 * FMath::Sin(UE_DOUBLE_PI * (Hour - 6.17) / 12.33); }
double AA9MarsGround::HeadingAt(double Hour) { return 60.0 + (Hour - 14.4) * 14.0; }
/** İnce su kırağısı gece oturur, güneş yükselince buharlaşır (Viking 2 ve Phoenix gördü). Kalınlığı seçilmiş değerdir. */
float AA9MarsGround::FrostAt(double Hour) { return static_cast<float>(1.0 - FMath::SmoothStep(7.4, 9.8, Hour)); }

AA9MarsGround::AA9MarsGround()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	Root->SetMobility(EComponentMobility::Movable);
}

UStaticMeshComponent* AA9MarsGround::Put(const TCHAR* Name, bool bSolid)
{
	UStaticMesh* M = FCString::Strchr(Name, TEXT('/')) ? LoadObject<UStaticMesh>(nullptr, Name) : MarsMesh(Name);
	if (!M) { UE_LOG(LogA9Mars, Warning, TEXT("[A9] MARS model yok: %s"), Name); return nullptr; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetStaticMesh(M);
	C->SetMobility(EComponentMobility::Movable);
	C->SetCollisionProfileName(bSolid ? TEXT("BlockAll") : TEXT("NoCollision"));
	C->SetupAttachment(Root);
	C->RegisterComponent();
	return C;
}

bool AA9MarsGround::Begin()
{
	SetActorLocation(FVector(0, 0, SkyHigh));
	Land = Put(TEXT("SM_MR_Arazi"), true);
	if (!Land) { return false; }
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		AActor* A = *It;
		if (!A || A == this) { continue; }
		TInlineComponentArray<ULightComponent*> Lights(A);
		for (ULightComponent* L : Lights) { if (L->IsVisible()) { L->SetVisibility(false); Dark.Add(L); } }
		if (!A->IsHidden() && A->FindComponentByClass<UMeshComponent>()) { A->SetActorHiddenInGame(true); Hidden.Add(A); }
	}
	Land->SetCastShadow(true);
	Dome = Put(TEXT("/Engine/BasicShapes/Sphere.Sphere"), false);
	Dome->SetCastShadow(false);
	Dome->SetWorldScale3D(FVector(60000.0));
	Dome->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Mars/Materials/M_MR_Gok.M_MR_Gok")));
	for (int32 k = 0; k < 2; ++k)
	{
		UStaticMeshComponent* D = Put(TEXT("SM_MR_Hortum"), false);
		if (!D) { continue; }
		D->SetCastShadow(false);
		D->SetRelativeScale3D(k ? FVector(9.0, 9.0, 16.0) : FVector(6.0, 6.0, 9.0));
		Devils.Add(D);
	}

	// Kayalar: büyük olanlar seyrek (sayı, boyun yaklaşık karesiyle azalır). Yerleri tohumdan gelir, her gelişte aynıdır.
	FRandomStream R(1976);
	const TCHAR* Kind[] = { TEXT("SM_MR_Kaya_1"), TEXT("SM_MR_Kaya_2"), TEXT("SM_MR_Kaya_3"), TEXT("SM_MR_Kaya_4"), TEXT("SM_MR_Kaya_5"), TEXT("SM_MR_Kaya_7"), TEXT("SM_MR_Tas_1"), TEXT("SM_MR_Tas_2"), TEXT("SM_MR_Tas_3"), TEXT("SM_MR_Tas_4") };
	for (int32 k = 0; k < 10; ++k)
	{
		UStaticMesh* M = MarsMesh(Kind[k]);
		if (!M) { continue; }
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this);
		C->SetStaticMesh(M);
		C->SetMobility(EComponentMobility::Movable);
		const bool bBig = k < 6;
		C->SetCollisionProfileName(bBig ? TEXT("BlockAll") : TEXT("NoCollision"));
		C->SetCastShadow(true);
		C->SetCullDistances(bBig ? 60000 : 7000, bBig ? 90000 : 11000);
		C->SetupAttachment(Root);
		C->RegisterComponent();
		TArray<FTransform> All;
		for (int32 i = 0; i < (bBig ? 110 : 420); ++i)
		{
			const double A = R.FRand() * UE_TWO_PI, D = bBig ? 900.0 + 42000.0 * FMath::Pow(R.FRand(), 1.6) : 250.0 + 9000.0 * FMath::Pow(R.FRand(), 0.9);
			const FVector P = OnGround(FMath::Cos(A) * D, FMath::Sin(A) * D);
			const double U = FMath::Max(0.02, R.FRand()), Size = bBig ? FMath::Min(2.6, 0.26 / FMath::Sqrt(U)) : FMath::Min(0.30, 0.055 / FMath::Sqrt(U));
			if (Size > 0.12 && (D < 700.0 || FVector2D(P.X - 2800.0, P.Y).SizeSquared() < 2600.0 * 2600.0 || FVector2D(P.X + 12800.0, P.Y - 7400.0).SizeSquared() < 1300.0 * 1300.0 || FVector2D(P.X - 14800.0, P.Y - 2800.0).SizeSquared() < 1100.0 * 1100.0 || FVector2D(P.X - 800.0, P.Y - 2400.0).SizeSquared() < 700.0 * 700.0)) { continue; }      // kalkış yeri ve yerleşim temiz
			All.Add(FTransform(FRotator(R.FRandRange(-12.f, 12.f), R.FRand() * 360.0, R.FRandRange(-12.f, 12.f)), P - GetActorLocation() + FVector(0, 0, Size * 14.0), FVector(Size, Size, Size * R.FRandRange(0.75f, 1.05f))));
		}
		C->AddInstances(All, false);
		Rocks.Add(C);
	}

	// Yerleşim taslağı (Tools/a9_mus_mesh.py): pist yaşam bölümünden 150 m, reaktör 80 m uzakta. Metre.
	struct FPlace { const TCHAR* Name; double X, Y, Yaw, R; };
	// Yaşam kümesi (Tools/a9_mu_kume.py, sahibin 25 Aralık resmi): modeli bu arazinin gerçek yüksekliğine göre kuruldu, o yüzden sahnenin sıfırına konur. Model yoksa eski yaşam bölümü durur.
	UStaticMeshComponent* Cluster = Put(TEXT("SM_MU_Kume"), true);
	if (Cluster)
	{
		Cluster->SetWorldLocationAndRotation(GetActorLocation(), FRotator::ZeroRotator);
		Cluster->SetCastShadow(true);
		Town.Add(Cluster);
		// Gezicinin dışarıya giden izi: araç geri geri yanaştı. Uzaktaki iz daha eski, rüzgâr onu daha çok örttü.
		if (UInstancedStaticMeshComponent* Marks = UA9LivingMoonSubsystem::MakePrints(this, true))
		{
			Marks->SetNumCustomDataFloats(1);
			Marks->SetCullDistances(12000, 18000);
			FVector2D At(2746.0, 636.0);
			double Head = 97.1;
			for (int32 i = 0; i < 90; ++i)
			{
				const FVector F = FRotator(0.0, Head, 0.0).Vector(), Side(-F.Y, F.X, 0.0);
				At += FVector2D(F.X, F.Y) * 60.0;
				Head += i < 12 ? 0.0 : -1.15 * FMath::Sin((i - 12) * 0.045);
				for (const double Y : { -152.0, 152.0 })
				{
					const FVector P = FVector(At.X, At.Y, 0.0) + Side * Y, G = OnGround(P.X, P.Y), Gf = OnGround(P.X + F.X * 30.0, P.Y + F.Y * 30.0), Gs = OnGround(P.X + Side.X * 20.0, P.Y + Side.Y * 20.0);
					FVector N = FVector::CrossProduct(Gf - G, Gs - G).GetSafeNormal();
					if (N.Z < 0.0) { N = -N; }
					FTransform T = UA9LivingMoonSubsystem::PrintTransform(G, N, Head, true);
					T.SetScale3D(FVector(0.50, 0.62, 1.0));
					const int32 Id = Marks->AddInstance(T, true);
					Marks->SetCustomDataValue(Id, 0, FMath::Clamp(0.12f + i * 0.0088f, 0.f, 0.94f), i == 89);
				}
			}
			TrackMat = Cast<UMaterialInstanceDynamic>(Marks->GetMaterial(0));
		}
	}
	const double Sx = Cluster ? 8.0 : 27.0, Sy = Cluster ? 24.0 : 15.0;
	for (const FPlace& Q : { FPlace{ TEXT("SM_MU_Kalkis"), 0, 0, 0, 0.8 }, FPlace{ TEXT("SM_MU_Ev"), 28, -13, 0, 4 }, FPlace{ TEXT("SM_MU_Tunel"), 35.75, -13, 0, 2 }, FPlace{ TEXT("SM_MU_Sera"), Sx, Sy, 200, 4 }, FPlace{ TEXT("SM_MU_SeraCam"), Sx, Sy, 200, 4 }, FPlace{ TEXT("SM_MU_Isru"), 58, -34, 160, 3 },
		FPlace{ TEXT("SM_MU_Reaktor"), -68, -44, 0, 1.5 }, FPlace{ TEXT("SM_MU_Kule"), 46, -40, 90, 1.2 }, FPlace{ TEXT("SM_MU_Gezici"), 13, -21, 24, 2 }, FPlace{ TEXT("SM_MU_Sondaj"), -24, 25, 110, 1.4 }, FPlace{ TEXT("SM_MU_Pist"), -128, 74, 0, 9 }, FPlace{ TEXT("SM_MU_Mhlv"), -128, 74, 30, 9 }, FPlace{ TEXT("SM_MU_MAV"), 148, 28, 300, 7 } })
	{
		if (Cluster && (FCString::Strcmp(Q.Name, TEXT("SM_MU_Ev")) == 0 || FCString::Strcmp(Q.Name, TEXT("SM_MU_Tunel")) == 0 || FCString::Strcmp(Q.Name, TEXT("SM_MU_Gezici")) == 0)) { continue; }
		// Kalkış aracı: saha çalışıyorsa yalnız gerçekten indiyse durur; saha yokken bu bir tatbikat yerleşimidir.
		if (const FA9MarsSiteRecord& Site = A9LunarMemory::Get().Base.Auto.Mars; FCString::Strcmp(Q.Name, TEXT("SM_MU_MAV")) == 0 && Site.bActive && Site.Ascent.State != 2 && Site.Ascent.State != 3) { continue; }
		UStaticMeshComponent* C = Put(Q.Name, !FString(Q.Name).EndsWith(TEXT("Cam")));
		if (!C) { continue; }
		// Ayaklar havada kalmasın: tabanın çevresindeki en yüksek noktaya oturur.
		double Z = OnGround(Q.X * 100.0, Q.Y * 100.0).Z;
		for (int32 q = 0; q < 8; ++q) { const double A = q * UE_PI / 4.0, G = OnGround((Q.X + FMath::Cos(A) * Q.R) * 100.0, (Q.Y + FMath::Sin(A) * Q.R) * 100.0).Z; Z = Q.R > 3.0 ? FMath::Max(Z, G) : FMath::Lerp(Z, G, 0.12); }
		C->SetWorldLocationAndRotation(FVector(GetActorLocation().X + Q.X * 100.0, GetActorLocation().Y + Q.Y * 100.0, Z + (FCString::Strcmp(Q.Name, TEXT("SM_MU_Mhlv")) == 0 ? 6.0 : 0.0)), FRotator(0.0, Q.Yaw, 0.0));
		C->SetCastShadow(!FString(Q.Name).EndsWith(TEXT("Cam")));
		Town.Add(C);
		if (FCString::Strcmp(Q.Name, TEXT("SM_MU_Mhlv")) == 0) { Parked = C; }
	}

	BuildWorks();
	Lamp = NewObject<UDirectionalLightComponent>(this);
	Lamp->SetMobility(EComponentMobility::Movable);
	Lamp->SetupAttachment(Root);
	Lamp->DynamicShadowDistanceMovableLight = 16000.f;
	Lamp->DynamicShadowCascades = 3;
	Lamp->CascadeDistributionExponent = 2.6f;
	Lamp->LightSourceAngle = 0.35f;
	Lamp->bAffectsWorld = true;
	Lamp->RegisterComponent();

	auto Mid = [this](UMeshComponent* C) { if (C) { for (int32 i = 0; i < C->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(i)) { Mats.Add(D); } } } };
	Mid(Land); Mid(Dome);
	for (UStaticMeshComponent* D : Devils) { Mid(D); }
	for (UStaticMeshComponent* D : Town) { Mid(D); }
	for (UStaticMeshComponent* D : Works) { Mid(D); }
	for (UInstancedStaticMeshComponent* C : Rocks) { Mid(C); }
	// Hava, sahanın kaydından gelir: toz miktarı ve ufuktaki cephe.
	const FA9MarsSiteRecord& Site = A9LunarMemory::Get().Base.Auto.Mars;
	double To = 0.0;
	const double Km = Site.bActive ? A9MarsSite::FrontKm(Site.Hours, &To) : -1.0;
	// Yerel saat uçuştan uçuşa ilerler: sabah kırağı, öğle, mavi gün batımı. İlk uçuşun ışığı eskisi gibidir (38 derece).
	const double Hour = LocalHour(A9LunarMemory::Get().Base.Drone.Flights);
	SetSun(HeightAt(Hour), HeadingAt(Hour), Site.bActive ? FMath::Clamp((static_cast<double>(Site.Tau) - 0.35) / 3.0, 0.03, 1.0) : 0.12);
	Frost = FrostAt(Hour); for (UMaterialInstanceDynamic* D : Mats) { Light(D); }
	UE_LOG(LogA9Mars, Display, TEXT("[A9] MARS yerel saat %.1f, güneş %.0f derece, kırağı %.2f"), Hour, HeightAt(Hour), Frost);
	SetFront(Km, To);
	Tick(0.f);
	UE_LOG(LogA9Mars, Display, TEXT("[A9] MARS kuruldu: %d kaya türü, gizlenen %d, kapanan ışık %d"), Rocks.Num(), Hidden.Num(), Dark.Num());
	return true;
}

FVector AA9MarsGround::OnGround(double X, double Y) const
{
	const FVector A = GetActorLocation() + FVector(X, Y, 90000.0);
	FHitResult H;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Mars), true);
	if (Land && Land->LineTraceComponent(H, A, A - FVector(0, 0, 200000.0), Q)) { return H.ImpactPoint; }
	return GetActorLocation() + FVector(X, Y, 0.0);
}

void AA9MarsGround::Light(UMaterialInstanceDynamic* D) const
{
	if (!D) { return; }
	D->SetVectorParameterValue(TEXT("Gun"), FLinearColor(Sun.X, Sun.Y, Sun.Z, 0.f));
	D->SetScalarParameterValue(TEXT("Toz"), static_cast<float>(Haze));
	D->SetScalarParameterValue(TEXT("Kir"), Frost);
}

void AA9MarsGround::ShowLander(bool bShow) { if (Parked) { Parked->SetVisibility(bShow); Parked->SetCollisionEnabled(bShow ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); } }

void AA9MarsGround::SetSun(double Height, double Heading, double InDust)
{
	Sun = FRotator(Height, Heading, 0.0).Vector();
	Haze = FMath::Clamp(InDust, 0.0, 1.0);
	if (Lamp)
	{
		Lamp->SetWorldRotation((-Sun).Rotation());
		// Mars'ta 590 W/m2, yaklaşık 55.000 lüks; toz eğik yolda daha çok keser.
		const double Tau = 0.35 + 3.0 * Haze, Air = FMath::Exp(-Tau / FMath::Max(0.08, Sun.Z));
		Lamp->SetIntensity(static_cast<float>(Sun.Z > -0.01 ? 55000.0 * Air : 0.0));
		Lamp->SetLightColor(FLinearColor(1.f, FMath::Lerp(0.70f, 0.88f, static_cast<float>(FMath::Clamp(Sun.Z * 2.0, 0.0, 1.0))), FMath::Lerp(0.56f, 0.72f, static_cast<float>(FMath::Clamp(Sun.Z * 2.0, 0.0, 1.0)))));
	}
	for (UMaterialInstanceDynamic* D : Mats) { Light(D); }
	if (TrackMat) { TrackMat->SetVectorParameterValue(TEXT("Gunes"), FLinearColor(Sun.X, Sun.Y, Sun.Z)); }
}

void AA9MarsGround::SetFront(double Km, double Heading)
{
	UMaterialInstanceDynamic* D = Dome ? Cast<UMaterialInstanceDynamic>(Dome->GetMaterial(0)) : nullptr;
	if (!D) { return; }
	const FVector To = FRotator(0.0, Heading, 0.0).Vector();
	D->SetVectorParameterValue(TEXT("Duvar"), FLinearColor(To.X, To.Y, Km > 0.0 ? FMath::Clamp(A9MarsSite::FrontHeight(Km), 0.0, 0.5) : 0.0, 0.f));
}

void AA9MarsGround::Tick(float Dt)
{
	Super::Tick(Dt);
	Clock += Dt;
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (Dome && PC && PC->PlayerCameraManager) { Dome->SetWorldLocation(PC->PlayerCameraManager->GetCameraLocation()); }
	TickWorks(FMath::Min(Dt, 0.1f));
	// Toz hortumları düzlükte yavaşça gezer (saniyede 4-6 m), kendi çevresinde döner.
	for (int32 k = 0; k < Devils.Num(); ++k)
	{
		const double A = Clock * (k ? 0.006 : 0.011) + k * 2.4 + 0.7, D = k ? 92000.0 : 41000.0;
		Devils[k]->SetWorldLocationAndRotation(OnGround(FMath::Cos(A) * D, FMath::Sin(A) * D), FRotator(0.0, Clock * 70.0, 0.0));
		// Hortumu ısınan zemin kaldırır: alçak güneşte olmaz.
		Devils[k]->SetVisibility(Sun.Z > 0.38);
	}
}

void AA9MarsGround::EndPlay(const EEndPlayReason::Type Reason)
{
	for (const TWeakObjectPtr<AActor>& W : Hidden) { if (AActor* A = W.Get()) { A->SetActorHiddenInGame(false); } }
	for (const TWeakObjectPtr<ULightComponent>& W : Dark) { if (ULightComponent* L = W.Get()) { L->SetVisibility(true); } }
	Hidden.Reset();
	Dark.Reset();
	Super::EndPlay(Reason);
}
