#include "Florida/A9TownLamps.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/SceneComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Sky.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9TownLamps, Log, All);

AA9TownLamps::AA9TownLamps()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Kok"));
	for (int32 I = 0; I < Pool; ++I) { Held[I] = -1; Now[I] = 0.f; }
}

void AA9TownLamps::BeginPlay()
{
	Super::BeginPlay();
	for (int32 I = 0; I < Pool; ++I)
	{
		USpotLightComponent* L = NewObject<USpotLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(RootComponent); L->SetWorldRotation(FRotator(-90.f, 0.f, 0.f));
		L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0.f); L->SetLightColor(FLinearColor(1.f, 0.70f, 0.38f));
		L->SetAttenuationRadius(2600.f); L->SetInnerConeAngle(30.f); L->SetOuterConeAngle(74.f); L->SetSourceRadius(12.f);
		L->SetCastShadows(false); L->SetVisibility(false);
		if (!Aim.IsZero()) { L->SetLightColor(FLinearColor(0.92f, 0.97f, 1.f)); L->SetAttenuationRadius(22000.f); L->SetInnerConeAngle(16.f); L->SetOuterConeAngle(34.f); L->SetSourceRadius(60.f); }
		L->RegisterComponent(); Lights.Add(L);
	}
}

void AA9TownLamps::Tick(float Dt)
{
	Super::Tick(Dt);
	const AA9Sky* Sky = AA9Sky::Get(GetWorld()); if (!Sky || Heads.Num() == 0) { return; }
	const float Night = Sky->Night();
	if (Night < 0.05f && Now[0] <= 0.f && !Lights[0]->IsVisible()) { return; }
	if ((Look -= Dt) <= 0.f)
	{
		Look = 0.25f;
		const APlayerController* P = GetWorld()->GetFirstPlayerController(); if (!P || !P->PlayerCameraManager) { return; }
		// Arkadaki direk de zemini aydınlatır; yalnız çok geridekiler öne bakılan yöndekine yer açar.
		const FVector Eye = P->PlayerCameraManager->GetCameraLocation() + P->PlayerCameraManager->GetCameraRotation().Vector() * 900.f;
		TArray<int32> Order; for (int32 I = 0; I < Heads.Num(); ++I) { Order.Add(I); }
		Order.Sort([&](int32 A, int32 B) { return FVector::DistSquared(Heads[A], Eye) < FVector::DistSquared(Heads[B], Eye); });
		Order.SetNum(FMath::Min(Pool, Order.Num()));
		TArray<int32> Free; for (int32 I = 0; I < Pool; ++I) { if (Held[I] >= 0 && Order.Contains(Held[I])) { Order.Remove(Held[I]); } else { Free.Add(I); } }
		for (int32 I : Free) { if (Now[I] <= 0.01f && Order.Num() > 0) { Held[I] = Order[0]; Order.RemoveAt(0); Lights[I]->SetWorldLocation(Heads[Held[I]]); if (!Aim.IsZero()) { Lights[I]->SetWorldRotation((Aim - Heads[Held[I]]).Rotation()); } } else if (Held[I] >= 0) { Held[I] = -2 - FMath::Max(Held[I], 0); } }
	}
	if (Aim.IsZero())
	{	// En yakın iki lamba gerçek gölge verir; ötekilerin gölgesi uzaktan seçilmez, ekran kartı da küçüktür.
		const FVector Eye = GetWorld()->GetFirstPlayerController() && GetWorld()->GetFirstPlayerController()->PlayerCameraManager ? GetWorld()->GetFirstPlayerController()->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
		int32 A = -1, B = -1; double Da = 1e18, Db = 1e18;
		for (int32 I = 0; I < Pool; ++I) { if (Now[I] <= 0.f) { continue; } const double D = FVector::DistSquared(Lights[I]->GetComponentLocation(), Eye) * (Lights[I]->CastShadows ? 0.7 : 1.0); if (D < Da) { B = A; Db = Da; A = I; Da = D; } else if (D < Db) { B = I; Db = D; } }
		for (int32 I = 0; I < Pool; ++I) { const bool bCast = I == A || I == B; if (static_cast<bool>(Lights[I]->CastShadows) != bCast) { Lights[I]->SetCastShadows(bCast); } }
	}
	for (int32 I = 0; I < Pool; ++I)
	{
		// Her fotoselin eşiği biraz başkadır: lambalar aynı anda değil, birer birer yanar.
		const int32 H = Held[I]; const float Edge = 0.42f + 0.16f * FMath::Frac(FMath::Abs(H) * 0.618f), Want = H >= 0 && Night > Edge ? 1.f : 0.f;
		Now[I] = FMath::FInterpConstantTo(Now[I], Want, Dt, Want > 0.f ? 0.8f : 1.6f);
		const bool bOn = Now[I] > 0.f; if (Lights[I]->IsVisible() != bOn) { Lights[I]->SetVisibility(bOn); }
		if (bOn) { Lights[I]->SetIntensity(Power * Now[I] * Now[I]); }
	}
}

FString AA9TownLamps::Report() const
{
	int32 On = 0; for (const USpotLightComponent* L : Lights) { On += L->IsVisible(); }
	return FString::Printf(TEXT("SOKAK LAMBASI: %d direk, %d isik yaniyor, guc %.0f cd"), Heads.Num(), On, Power);
}

static FAutoConsoleCommandWithWorldAndArgs GTownLamps(TEXT("a9.EskiLamba"), TEXT("Sokak lambalari: durum ya da guc (kandela)"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	for (TActorIterator<AA9TownLamps> It(W); It; ++It) { if (A.Num() > 0) { It->Power = FCString::Atof(*A[0]); } UE_LOG(LogA9TownLamps, Display, TEXT("[A9] %s"), *It->Report()); }
}));
