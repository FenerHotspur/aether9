// A9ExpeditionStreet.cpp : üssün sokak lambaları. Direkler tek çizimle kopyadır (Tools/a9_dv_lamba.py), mercekleri kumaşta yanar.
// Gerçek ışık yalnız oyuncuya en yakın beş lambadadır, gölgesizdir; sıradaki lamba yaklaşırken söner gibi değil, yumuşak geçer. Yalnız gün ağarmadan önce.
// Renk: 1960'ların cıva buharlı lambası, mavimsi beyaz (yaklaşık 5700 K, kırmızısı az).

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/StaticMesh.h"
#include "HAL/IConsoleManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Street, Log, All);

namespace
{
	TAutoConsoleVariable<float> CVarStreet(TEXT("a9.SokakLamba"), 1.5e6f, TEXT("Sokak lambasının ışık şiddeti; üssün gündüze göre sabit pozlamasına ayarlıdır. 0: kapalı."));
	/** Yer (tünel ekseni, m), kolun baktığı yön (derece), kol tipi: 0 direk, 1 elektrik direğine takılı kol. */
	struct FStreetLamp { double X, Y, Face; int32 Arm; };
	const FStreetLamp Lamps[] = {
		{ 51.85, 12.5, 180.0, 0 }, { 42.95, 24.0, 0.0, 0 }, { 51.85, 43.0, 180.0, 0 }, { 42.95, 60.0, 0.0, 0 }, { 51.85, 76.0, 180.0, 0 }, { 42.95, 92.0, 0.0, 0 }, { 51.85, 110.5, 180.0, 0 }, { 42.95, 124.0, 0.0, 0 }, { 51.85, 138.0, 180.0, 0 }, { 42.95, 153.0, 0.0, 0 },
		{ 29.0, -7.4, 90.0, 1 }, { 60.0, -7.4, 90.0, 1 }, { 91.0, -7.4, 90.0, 1 }, { 122.0, -7.4, 90.0, 1 } };
	constexpr int32 LampN = UE_ARRAY_COUNT(Lamps), BeamN = 5;
	constexpr double LampReach = 62.0;
	FVector LampHead(int32 i) { const FStreetLamp& L = Lamps[i]; const double R = L.Arm ? 2.45 : 2.35, A = FMath::DegreesToRadians(L.Face); return FVector(L.X + R * FMath::Cos(A), L.Y + R * FMath::Sin(A), (L.Arm ? 7.20 : 7.44) + A9Base::GroundUp(L.X, L.Y)); }
}

bool A9Base::AtLamp(double X, double Y, double Grow)
{
	for (const FStreetLamp& L : Lamps) { if (FMath::Abs(X - L.X) < 0.13 + Grow && FMath::Abs(Y - L.Y) < 0.13 + Grow) { return true; } }
	return false;
}

void AA9ExpeditionController::BuildStreet(USceneComponent* Frame)
{
	for (int32 Kind = 0; Kind < 2; ++Kind)
	{
		const TCHAR* const Name = Kind ? TEXT("SM_DV_LambaKol") : TEXT("SM_DV_Lamba");
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Street, Error, TEXT("[A9] EKSIK MODEL: %s"), Name); continue; }
		TArray<FTransform> T;
		for (const FStreetLamp& L : Lamps) { if (L.Arm == Kind) { T.Add(FTransform(FRotator(0.0, -L.Face, 0.0), FVector(L.X, -L.Y, A9Base::GroundUp(L.X, L.Y)) * 100.0)); } }
		UHierarchicalInstancedStaticMeshComponent* H = NewObject<UHierarchicalInstancedStaticMeshComponent>(this);
		H->SetMobility(EComponentMobility::Movable);
		H->SetStaticMesh(M);
		H->SetupAttachment(Frame);
		H->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		H->SetCastShadow(true);
		H->SetCullDistances(24000, 30000);
		H->RegisterComponent();
		H->AddInstances(T, false);
		StreetPoles.Add(H);
	}
}

void AA9ExpeditionController::ClearStreet()
{
	for (UHierarchicalInstancedStaticMeshComponent* H : StreetPoles) { if (H) { H->DestroyComponent(); } }
	StreetPoles.Reset();
	for (USpotLightComponent* L : StreetBeam) { if (L) { L->DestroyComponent(); } }
	StreetBeam.Reset(); StreetIs.Reset();
}

void AA9ExpeditionController::TickStreet()
{
	const float Full = CVarStreet.GetValueOnGameThread();
	if (!Tunnel || !Camera || Dawn < 0.25f || Full <= 0.f || IsIndoors()) { for (USpotLightComponent* L : StreetBeam) { if (L) { L->SetVisibility(false); } } return; }
	if (!StreetBeam.Num())
	{
		for (int32 i = 0; i < BeamN; ++i)
		{
			USpotLightComponent* L = NewObject<USpotLightComponent>(this);
			L->SetMobility(EComponentMobility::Movable);
			L->SetupAttachment(Tunnel);
			L->SetIntensityUnits(ELightUnits::Candelas);
			L->SetIntensity(0.f);
			L->SetLightColor(FLinearColor(0.80f, 0.98f, 1.f));
			L->SetAttenuationRadius(1900.f);
			L->SetOuterConeAngle(70.f);
			L->SetInnerConeAngle(38.f);
			L->SetSourceRadius(14.f);
			L->SetCastShadows(false);
			L->SetLightingChannels(true, true, false);
			L->RegisterComponent();
			StreetBeam.Add(L); StreetIs.Add(-1);
		}
	}
	// Sıralama: uzaklık. Işık, sıradaki (altıncı) lambanın uzaklığına yaklaştıkça sıfıra iner: atama değişirken göze çarpan sıçrama olmaz.
	const FVector Me = Tunnel->GetComponentTransform().InverseTransformPosition(Camera->GetComponentLocation()) / 100.0;
	TArray<TPair<double, int32>, TInlineAllocator<LampN>> By;
	for (int32 i = 0; i < LampN; ++i) { const FVector H = LampHead(i); By.Add({ FVector2D::Distance(FVector2D(Me.X, -Me.Y), FVector2D(H)), i }); }
	By.Sort([](const TPair<double, int32>& A, const TPair<double, int32>& B) { return A.Key < B.Key; });
	const double Edge = FMath::Min(LampReach, By[BeamN].Key);
	const float Night = FMath::Clamp((Dawn - 0.25f) / 0.35f, 0.f, 1.f);
	for (int32 k = 0; k < BeamN; ++k)
	{
		USpotLightComponent* L = StreetBeam[k];
		const float On = static_cast<float>(1.0 - FMath::SmoothStep(Edge - 9.0, Edge, By[k].Key)) * Night;
		L->SetVisibility(On > 0.002f);
		if (StreetIs[k] != By[k].Value)
		{
			StreetIs[k] = By[k].Value;
			const FVector H = LampHead(By[k].Value);
			L->SetRelativeLocationAndRotation(FVector(H.X, -H.Y, H.Z) * 100.0, FRotator(-90.0, 0.0, 0.0));
		}
		L->SetIntensity(Full * On);
	}
}
