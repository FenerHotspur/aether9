// A9Sky.cpp : Florida'nın tek göğü (bkz. A9Sky.h).

#include "Florida/A9Sky.h"
#include "Florida/A9SkyState.h"
#include "Florida/A9Ears.h"

#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Camera/PlayerCameraManager.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"

static TAutoConsoleVariable<float> GContact(TEXT("a9.TemasGolge"), 0.f, TEXT("Yeni haritada gunesin ince temas golgesi, ekran boyunun payi: 0 kapali, 0.03 olagan. Laptopta olculene kadar kapali"));
DEFINE_LOG_CATEGORY_STATIC(LogA9Hava, Log, All);

AA9Sky::AA9Sky()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;      // kamera yerine oturduktan sonra: kubbe bir kare geride kalmaz
	Dome = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Kubbe")); RootComponent = Dome;
	Dome->SetMobility(EComponentMobility::Movable);
	Dome->SetCollisionEnabled(ECollisionEnabled::NoCollision); Dome->SetCastShadow(false);
	Dome->bUseAsOccluder = false; Dome->SetReceivesDecals(false);
}

AA9Sky* AA9Sky::Get(const UWorld* World)
{
	if (World) { for (TActorIterator<AA9Sky> It(const_cast<UWorld*>(World)); It; ++It) { return *It; } }
	return nullptr;
}

void AA9Sky::BeginPlay()
{
	Super::BeginPlay();
	auto Must = [](UObject* O, const TCHAR* Name) { if (!O) { UE_LOG(LogA9Hava, Error, TEXT("[A9] EKSIK: %s"), Name); } return O != nullptr; };
	Dome->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere")));
	UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Florida/Hava/M_FL_Gok.M_FL_Gok"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (Must(M, TEXT("M_FL_Gok"))) { Dome->SetMaterial(0, M); } else { Dome->SetVisibility(false); }
	Dome->SetWorldScale3D(FVector(56000.0));
	Air_ = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Florida/Hava/MPC_FL_Hava.MPC_FL_Hava"), nullptr, LOAD_NoWarn | LOAD_Quiet); Must(Air_, TEXT("MPC_FL_Hava"));
	Old = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Aether9/EarthReturn/Data/MPC_EarthReturn.MPC_EarthReturn"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	Map = LoadObject<UTextureRenderTarget2D>(nullptr, TEXT("/Game/Florida/Hava/RT_FL_Gok.RT_FL_Gok"), nullptr, LOAD_NoWarn | LOAD_Quiet); Must(Map, TEXT("RT_FL_Gok"));
	MapMat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Florida/Hava/M_FL_GokHarita.M_FL_GokHarita"), nullptr, LOAD_NoWarn | LOAD_Quiet); Must(MapMat, TEXT("M_FL_GokHarita"));
	int32 Count = 0;
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It) { ++Count; if (!Lamp.IsValid()) { Lamp = *It; } }
	if (Count != 1) { UE_LOG(LogA9Hava, Error, TEXT("[A9] HAVA: haritada %d güneş var, bir olmalı"), Count); }
	if (Lamp.IsValid())
	{
		if (UMaterialInterface* F = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Florida/Hava/M_FL_BulutGolge.M_FL_BulutGolge"), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			Lamp->GetLightComponent()->SetLightFunctionMaterial(F); Lamp->GetLightComponent()->SetLightFunctionScale(FVector(1024.0)); Lamp->GetLightComponent()->SetLightFunctionFadeDistance(1.0e7f);
		}
	}
	Apply(true);
	UE_LOG(LogA9Hava, Display, TEXT("[A9] HAVA kuruldu: %s"), *Report());
}

void AA9Sky::Turn()
{
	if (Hour >= 24.0) { Hour -= 24.0; static const int32 Len[12] = { 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31 }; const int32 L = Len[Month - 1] + (Month == 2 && Year % 4 == 0 ? 1 : 0); if (++Day > L) { Day = 1; if (++Month > 12) { Month = 1; ++Year; } } }
}

void AA9Sky::Tick(float Dt)
{
	Super::Tick(Dt);
	Hour += FMath::Min(Dt, 0.25f) * Rate / 3600.0;
	Turn();
	Drift += Air * FMath::Min(Dt, 0.25f) * 3.0;      // bulut gerçek rüzgârın üç katıyla sürüklenir: saat on iki kat hızlıdır, göz dörtte birini görür
	Apply(false);
	if (const APlayerCameraManager* C = UGameplayStatics::GetPlayerCameraManager(this, 0)) { Dome->SetWorldLocation(C->GetCameraLocation()); }
	Eye(Dt);
}

/** Göz karanlığa yavaş (saniyeler), aydınlığa çabuk alışır. Pozlama gün ışığına kilitliydi: gece sokak lambalar arasında kapkaraydı (28 Aralık, mp4). Işığı yanan odada göz açılmaz. */
void AA9Sky::Eye(float Dt)
{
	const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0); UCameraComponent* C = P ? P->FindComponentByClass<UCameraComponent>() : nullptr; if (!C) { return; }
	const UA9Ears* Ears = UA9Ears::Get(this);
	const float Out = Ears ? FMath::SmoothStep(0.15f, 0.55f, Ears->Sky01()) : 1.f, Want = 1.9f * FMath::SmoothStep(0.35f, 0.95f, NightNow) * Out;
	Wide = FMath::FInterpTo(Wide, Want, Dt, Want > Wide ? 0.55f : 2.2f);
	C->PostProcessSettings.AutoExposureMinBrightness = C->PostProcessSettings.AutoExposureMaxBrightness = 14.2f - Wide;
}

void AA9Sky::Apply(bool bAll)
{
	const A9Sun::FState S = A9Sun::Look(Year, Month, Day, Hour, Cover, -Drift.X, -Drift.Y);
	NightNow = static_cast<float>(S.Night); SunUp = S.Sun[3]; Heat = static_cast<float>(S.Celsius); Blow = static_cast<float>(S.Wind);
	{
		const double Now = S.Fill[1] + S.LightRgb[1] * FMath::Max(S.Light[2], 0.0);      // yatay beyaz yüzeyin parlaklığı
		if (WasUp > -900.0) { StepUp = FMath::Max(StepUp, FMath::Abs(SunUp - WasUp)); StepLevel = FMath::Max(StepLevel, FMath::Abs(Now - WasLevel)); }
		WasUp = SunUp; WasLevel = Now;
	}
	const double To = FMath::DegreesToRadians(S.WindFrom + 180.0);
	Air = FVector2D(FMath::Sin(To), -FMath::Cos(To)) * S.Wind;      // x doğu, y güney
	auto Vec = [](const double* V) { return FLinearColor(static_cast<float>(V[0]), static_cast<float>(V[1]), static_cast<float>(V[2]), static_cast<float>(V[3])); };
	if (UMaterialParameterCollectionInstance* I = Air_ ? GetWorld()->GetParameterCollectionInstance(Air_) : nullptr)
	{
		I->SetVectorParameterValue(TEXT("GunYon"), Vec(S.Sun)); I->SetVectorParameterValue(TEXT("AyYon"), Vec(S.Moon)); I->SetVectorParameterValue(TEXT("Isik"), Vec(S.Light)); I->SetVectorParameterValue(TEXT("IsikRenk"), Vec(S.LightRgb));
		I->SetVectorParameterValue(TEXT("Disk"), Vec(S.Disc)); I->SetVectorParameterValue(TEXT("Dolgu"), Vec(S.Fill)); I->SetVectorParameterValue(TEXT("Yer"), Vec(S.Ground)); I->SetVectorParameterValue(TEXT("GokKat"), Vec(S.Sky));
		I->SetVectorParameterValue(TEXT("Bulut"), Vec(S.Cloud)); I->SetVectorParameterValue(TEXT("Bulut2"), Vec(S.Cloud2)); I->SetVectorParameterValue(TEXT("Yildiz"), Vec(S.Star));
		I->SetVectorParameterValue(TEXT("Ev"), FLinearColor(static_cast<float>(S.Morning), static_cast<float>(S.Evening), NightNow, static_cast<float>(Hour)));
	}
	// Eski dünyadan ödünç alınan malzemeler (araçlar) kendi sayılarını okur: aynı gökten beslenir.
	if (UMaterialParameterCollectionInstance* I = Old ? GetWorld()->GetParameterCollectionInstance(Old) : nullptr)
	{
		I->SetScalarParameterValue(TEXT("Nit"), 17000.f); I->SetScalarParameterValue(TEXT("Safak"), NightNow); I->SetScalarParameterValue(TEXT("Yagis"), 0.f); I->SetScalarParameterValue(TEXT("Karli"), 0.f);
		I->SetScalarParameterValue(TEXT("Clock"), GetWorld()->GetTimeSeconds()); I->SetVectorParameterValue(TEXT("SunDir"), Vec(S.Sun));
	}
	if (Lamp.IsValid())
	{
		const double Far = FMath::Abs(S.Light[0] - Shown[0]) + FMath::Abs(S.Light[1] - Shown[1]) + FMath::Abs(S.Light[2] - Shown[2]);
		if (bAll || Far > 0.0006)      // gölge kenarı her karede kıpırdamasın: güneş 0,03 derecede bir ilerler
		{
			for (int32 i = 0; i < 3; ++i) { Shown[i] = S.Light[i]; }
			Lamp->SetActorRotation(FVector(-S.Light[0], -S.Light[1], -FMath::Max(S.Light[2], 0.02)).Rotation());
		}
		const double Top = FMath::Max3(S.LightRgb[0], S.LightRgb[1], S.LightRgb[2]);
		UDirectionalLightComponent* L = Cast<UDirectionalLightComponent>(Lamp->GetLightComponent());
		L->SetIntensity(static_cast<float>(Top * 17000.0 * UE_PI));
		if (const float Near = FMath::Clamp(GContact.GetValueOnGameThread(), 0.f, 0.2f); FMath::Abs(L->ContactShadowLength - Near) > 1.e-4f) { L->ContactShadowLength = Near; L->ContactShadowLengthInWS = false; L->MarkRenderStateDirty(); }      // taşın, tekerin, ayağın dibi: güneşin ince temas gölgesi
		if (Top > 1.0e-6) { L->SetLightColor(FLinearColor(static_cast<float>(S.LightRgb[0] / Top), static_cast<float>(S.LightRgb[1] / Top), static_cast<float>(S.LightRgb[2] / Top)), false); }
		const bool bOn = Top > 5.0e-4; if (L->IsVisible() != bOn) { L->SetVisibility(bOn); }
	}
	if (Map && MapMat && (bAll || FMath::Abs(Hour - MapHour) > 0.004 || FMath::Abs(S.Cloud[0] - MapCover) > 0.01))
	{
		MapHour = Hour; MapCover = S.Cloud[0];
		UKismetRenderingLibrary::DrawMaterialToRenderTarget(this, Map, MapMat);
	}
}

FString AA9Sky::Report() const
{
	return FString::Printf(TEXT("HAVA %04d-%02d-%02d saat %02d:%02d gunes %.1f gece %.2f sicaklik %.1f ruzgar %.1f (%.1f %.1f) | en buyuk adim %.3f derece, isik %.4f"), Year, Month, Day, FMath::FloorToInt32(Hour), FMath::FloorToInt32(FMath::Frac(Hour) * 60.0), SunUp, NightNow, Heat, Blow, Air.X, Air.Y, StepUp, StepLevel);
}

#if !UE_BUILD_SHIPPING
namespace
{
	void Hava(const TArray<FString>& A, UWorld* W)
	{
		AA9Sky* S = AA9Sky::Get(W); if (!S) { return; }
		if (A.Num() > 1)
		{
			if (A[0] == TEXT("saat")) { S->Hour = FMath::Fmod(FCString::Atod(*A[1]), 24.0); }
			else if (A[0] == TEXT("hiz")) { S->Rate = FCString::Atod(*A[1]); }
			else if (A[0] == TEXT("bulut")) { S->Cover = FCString::Atod(*A[1]); }
			else if (A[0] == TEXT("gun") && A.Num() > 3) { S->Year = FCString::Atoi(*A[1]); S->Month = FMath::Clamp(FCString::Atoi(*A[2]), 1, 12); S->Day = FMath::Clamp(FCString::Atoi(*A[3]), 1, 31); }
		}
		UE_LOG(LogA9Hava, Display, TEXT("[A9] %s"), *S->Report());
		if (A.Num() > 1 || (A.Num() == 1 && A[0] == TEXT("olc"))) { S->ForgetSteps(); }
	}
	FAutoConsoleCommandWithWorldAndArgs GHava(TEXT("a9.Hava"), TEXT("Florida'nın göğü: saat 6.5 | hiz 24 | bulut 0.4 (-1: günün kendisi) | gun 1969 7 16"), FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&Hava));
}
#endif
