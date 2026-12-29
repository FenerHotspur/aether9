// A9PaperMap.cpp : ölçüler Tools/defter/harita.py ile aynıdır (kâğıt 64 x 36 cm, sekiz panel; çizim 1920 x 1080).

#include "Florida/A9PaperMap.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Notebook.h"
#include "Florida/A9Sky.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Rendering/A9Upscale.h"
#include "RenderingThread.h"
#include "Slate/WidgetRenderer.h"
#include "Sound/SoundBase.h"
#include "UI/A9MapTable.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Paper, Log, All);

namespace A9Paper
{
	const TCHAR* Home = TEXT("/Game/Florida/Defter/");
	UStaticMesh* Mesh(const FString& N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%s%s.%s"), Home, *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	/** y ekseni çevresinde: +x aşağı iner (A9Notebook, Bend). */
	FQuat AboutY(double A) { return FMatrix(FVector(FMath::Cos(A), 0.0, -FMath::Sin(A)), FVector(0.0, 1.0, 0.0), FVector(FMath::Sin(A), 0.0, FMath::Cos(A)), FVector::ZeroVector).ToQuat(); }
	/** x ekseni çevresinde: +y (kâğıdın altı) geriye katlanır, -y (yukarısı) göze gelir. */
	FQuat AboutX(double B) { return FMatrix(FVector(1.0, 0.0, 0.0), FVector(0.0, FMath::Cos(B), -FMath::Sin(B)), FVector(0.0, FMath::Sin(B), FMath::Cos(B)), FVector::ZeroVector).ToQuat(); }
	double Smooth(double T) { T = FMath::Clamp(T, 0.0, 1.0); return T * T * (3.0 - 2.0 * T); }
	void Put(const TCHAR* Key, float V) { if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(Key, false)) { C->SetWithCurrentPriority(V); } }
}

AA9PaperMap::AA9PaperMap()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	Base = CreateDefaultSubobject<USceneComponent>(TEXT("Base")); RootComponent = Base;
	auto Make = [this](const FString& Name) { UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(*Name); C->SetupAttachment(Base); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetGenerateOverlapEvents(false); C->SetCanEverAffectNavigation(false); C->bCastInsetShadow = true; C->bReceivesDecals = false; C->SetVisibility(false); return C; };
	for (int32 i = 0; i < 8; ++i) { Panel.Add(Make(FString::Printf(TEXT("Panel%d"), i))); }
	for (int32 i = 0; i < 24; ++i) { Needle.Add(Make(FString::Printf(TEXT("Needle%d"), i))); }
	Pencil = Make(TEXT("Pencil"));
	Torch = CreateDefaultSubobject<USpotLightComponent>(TEXT("Torch")); Torch->SetupAttachment(Base); Torch->SetMobility(EComponentMobility::Movable); Torch->SetIntensityUnits(ELightUnits::Candelas); Torch->SetIntensity(0.f); Torch->SetAttenuationRadius(150.f); Torch->SetSourceRadius(0.8f); Torch->SetInnerConeAngle(16.f); Torch->SetOuterConeAngle(44.f); Torch->SetLightColor(FLinearColor(1.f, 0.78f, 0.50f)); Torch->SetCastShadows(true); Torch->SetVisibility(false);
	Rise.Init(0.f, 24); In.Init(0.f, 24);
}

AA9PaperMap* AA9PaperMap::Get(UWorld* World, bool bMake)
{
	if (!World) { return nullptr; }
	for (TActorIterator<AA9PaperMap> It(World); It; ++It) { return *It; }
	return bMake ? World->SpawnActor<AA9PaperMap>() : nullptr;
}

bool AA9PaperMap::Take(UA9MapTable* InTable)
{
	if (!InTable) { return false; }
	if (!bReady)
	{
		for (int32 i = 0; i < 8; ++i) { UStaticMesh* M = A9Paper::Mesh(FString::Printf(TEXT("SM_HR_P%d%d"), i / 4, i % 4)); if (!M) { UE_LOG(LogA9Paper, Warning, TEXT("[A9] KAGIT HARITA modeli yok: panel %d"), i); return false; } Panel[i]->SetStaticMesh(M); Panel[i]->bForceMipStreaming = true; }
		Sheet = NewObject<UTextureRenderTarget2D>(this); Sheet->ClearColor = FLinearColor::Transparent; Sheet->InitCustomFormat(2048, 1152, PF_B8G8R8A8, false); Sheet->UpdateResourceImmediate(true);
		for (UStaticMeshComponent* C : Panel) { for (int32 n = 0; n < C->GetNumMaterials(); ++n) { if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(n)) { D->SetTextureParameterValue(TEXT("Murekkep"), Sheet); Skins.Add(D); } } }
		const TArray<UA9MapTable::FPin>& L = UA9MapTable::Pins(true);
		for (int32 i = 0; i < Needle.Num() && i < L.Num(); ++i) { if (L[i].Art < 0) { continue; } Needle[i]->SetStaticMesh(A9Paper::Mesh(FString::Printf(TEXT("SM_HR_Igne%d"), L[i].Art))); if (Needle[i]->GetStaticMesh()) { if (UMaterialInstanceDynamic* D = Needle[i]->CreateDynamicMaterialInstance(0)) { Skins.Add(D); } } }
		Pencil->SetStaticMesh(A9Paper::Mesh(TEXT("SM_DF_Oyuncu_Kalem"))); if (Pencil->GetStaticMesh()) { if (UMaterialInstanceDynamic* D = Pencil->CreateDynamicMaterialInstance(0)) { Skins.Add(D); } }
		bReady = true;
	}
	Table = InTable; return true;
}

void AA9PaperMap::Foley(const TCHAR* What, float Volume, float Pitch) const
{
	const FString N = FString::Printf(TEXT("SW_DF_%s_%d"), What, FMath::RandRange(1, 3));
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%s%s.%s"), A9Paper::Home, *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, Pitch * FMath::FRandRange(0.97f, 1.03f)); }
	else { UE_LOG(LogA9Paper, Warning, TEXT("[A9] KAGIT HARITA sesi yok: %s"), *N); }
}

void AA9PaperMap::Ink(float D)
{
	if (!Table || !Sheet) { return; }
	if (!Printer) { Printer = new FWidgetRenderer(false, true); }
	Printer->DrawWidget(Sheet, Table->TakeWidget(), FVector2D(2048.0, 1152.0), D);
}

/** Harita ekranı kapladığı sürece ince yazı tam çözünürlükte çizilir; kapanınca eski değer geri konur. */
void AA9PaperMap::Sharp(bool bOn)
{
	if (bOn == (OldPercent > 0.f)) { return; }
	const IConsoleVariable* P = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"), false); const IConsoleVariable* M = IConsoleManager::Get().FindConsoleVariable(TEXT("r.DynamicRes.OperationMode"), false);
	if (bOn) { if (!P || A9Upscale::Active() == A9Upscale::EMode::FSR || P->GetFloat() >= 99.f) { return; } OldPercent = P->GetFloat(); OldMode = M ? M->GetInt() : -1; if (OldMode > 0) { A9Paper::Put(TEXT("r.DynamicRes.OperationMode"), 0.f); } A9Paper::Put(TEXT("r.ScreenPercentage"), 100.f); }
	else { A9Paper::Put(TEXT("r.ScreenPercentage"), OldPercent); if (OldMode > 0) { A9Paper::Put(TEXT("r.DynamicRes.OperationMode"), static_cast<float>(OldMode)); } OldPercent = -1.f; }
}

void AA9PaperMap::EndPlay(const EEndPlayReason::Type Why)
{
	Sharp(false); if (Printer) { BeginCleanup(Printer); Printer = nullptr; }
	Super::EndPlay(Why);
}

FString AA9PaperMap::Report() const { return FString::Printf(TEXT("hazir %d, acilma %.2f, igne %.2f, kalkis %.2f, cati %.0f, kuculme %.2f, lamba %.1f cd, yer %s"), bReady ? 1 : 0, Spread, Pins, Lift, Roof, Shrink, Torch->Intensity, *GetActorLocation().ToCompactString()); }

void AA9PaperMap::Tick(float Dt)
{
	Super::Tick(Dt);
	const float D = FMath::Min(Dt, 0.05f); const bool bUp = bReady && Table && Table->IsOpen();
	if (bUp != bWas) { bWas = bUp; Heard = 0; if (bUp) { bFresh = Lift <= 0.f; RoofIn = 0.f; } }
	const AA9Notebook* Book = AA9Notebook::Get(GetWorld(), false); const bool bWait = bUp && Lift <= 0.f && Book && Book->Shown();      // önce defter cebe girer
	if (bUp && !bWait) { Lift = FMath::Min(Lift + D * 2.2f, 1.f); if (Lift > 0.7f) { Spread = FMath::Min(Spread + D * 0.56f, 1.f); } if (Spread > 0.96f) { Pins = FMath::Min(Pins + D * 1.5f, 1.f); } }
	else if (!bUp && Lift > 0.f) { Pins = FMath::Max(Pins - D * 5.f, 0.f); if (Pins <= 0.f) { Spread = FMath::Max(Spread - D * 0.95f, 0.f); } if (Spread <= 0.03f) { Lift = FMath::Max(Lift - D * 3.f, 0.f); } }
	const bool bSee = Lift > 0.f; for (UStaticMeshComponent* C : Panel) { if (C->GetVisibleFlag() != bSee) { C->SetVisibility(bSee); } }
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!bSee || !PC || !PC->PlayerCameraManager) { for (UStaticMeshComponent* C : Needle) { if (C->GetVisibleFlag()) { C->SetVisibility(false); } } if (Pencil->GetVisibleFlag()) { Pencil->SetVisibility(false); } if (Torch->GetVisibleFlag()) { Torch->SetVisibility(false); } Sharp(false); return; }

	// Büyük kâğıt: her kat ayrı duyulur.
	auto Once = [this](int32 Bit, bool bNow) { if (!bNow || (Heard & Bit)) { return false; } Heard |= Bit; return true; };
	if (bUp) { if (Once(256, Lift > 0.f)) { Foley(TEXT("Cep"), 0.45f, 0.92f); } if (Once(1, Spread > 0.04f)) { Foley(TEXT("Ac_Karton"), 0.5f, 0.92f); } if (Once(2, Spread > 0.20f)) { Foley(TEXT("Yaprak"), 0.55f, 0.80f); } if (Once(4, Spread > 0.50f)) { Foley(TEXT("Yaprak"), 0.62f, 0.72f); } if (Once(8, Spread > 0.90f)) { Foley(TEXT("Otur"), 0.42f, 0.80f); } }
	else { if (Once(16, Spread < 0.88f)) { Foley(TEXT("Yaprak"), 0.55f, 0.76f); } if (Once(32, Spread < 0.42f)) { Foley(TEXT("Yaprak"), 0.50f, 0.88f); } if (Once(64, Spread < 0.05f)) { Foley(TEXT("Kapa_Karton"), 0.5f, 0.95f); } if (Once(128, Lift < 0.6f)) { Foley(TEXT("Cep"), 0.36f, 0.9f); } }
	Sharp(bUp && Spread > 0.9f);

	// Duruş: açık kâğıt görüşün yüksekliğini doldurur; geriye hafif yatık.
	FVector Eye; FRotator View; PC->PlayerCameraManager->GetCameraViewPoint(Eye, View); const FQuat Q = View.Quaternion(); if (bFresh) { Lag = Q; bFresh = false; }
	Lag = FQuat::Slerp(Lag, Q, FMath::Min(D * 13.f, 1.f)).GetNormalized();
	if ((RoofIn -= D) <= 0.f)
	{
		RoofIn = 0.25f; FHitResult H; FCollisionQueryParams P(SCENE_QUERY_STAT(A9Kagit), true, this); if (const APawn* Me = PC->GetPawn()) { P.AddIgnoredActor(Me); }
		Roof = GetWorld()->LineTraceSingleByChannel(H, Eye, Eye + FVector(0, 0, 2500.0), ECC_Visibility, P) ? 1.f : 0.f; Shrink = 1.f;
		for (const FVector2D& K : { FVector2D(0, 0), FVector2D(-30, 0), FVector2D(30, 0), FVector2D(0, -17) }) { const FVector To = Eye + Q.RotateVector(FVector(50.0, K.X, K.Y)); if (GetWorld()->LineTraceSingleByChannel(H, Eye, To, ECC_Visibility, P)) { Shrink = FMath::Min(Shrink, FMath::Clamp(H.Time * 0.94f, 0.36f, 1.f)); } }
	}
	RoofNow = FMath::FInterpTo(RoofNow, Roof, D, 5.f);
	const double Now = GetWorld()->GetTimeSeconds(), Ease = FMath::InterpEaseOut(0.0, 1.0, static_cast<double>(Lift), 2.6), Half = FMath::Tan(FMath::DegreesToRadians(PC->PlayerCameraManager->GetFOVAngle() * 0.5));
	const double Fold = A9Paper::Smooth(Spread / 0.56), Drop = A9Paper::Smooth((Spread - 0.44) / 0.52), Full = FMath::Max(32.0 / Half, 18.0 * (16.0 / 9.0) / Half) / 0.955 + 3.0, Far = FMath::Lerp(Full * 0.86, Full, Fold), Lean = FMath::DegreesToRadians(FMath::Lerp(20.0, 9.0, Drop) + (1.0 - Ease) * 34.0);
	const FVector F = Lag.GetForwardVector(), Rt = Lag.GetRightVector(), Up = Lag.GetUpVector(), PageUp = Up * FMath::Cos(Lean) + F * FMath::Sin(Lean), Out = FVector::CrossProduct(Rt, -PageUp);
	const FVector At = Eye + (F * Far - Up * ((1.0 - Ease) * 30.0 + FMath::Sin(Now * 1.35) * 0.07) + Rt * FMath::Sin(Now * 0.7) * 0.05) * Shrink;
	SetActorLocationAndRotation(At, FMatrix(Rt, -PageUp, Out, FVector::ZeroVector).ToQuat() * FQuat(FVector::UnitZ(), FMath::DegreesToRadians(-0.5 + FMath::Sin(Now * 0.9) * 0.10)), false, nullptr, ETeleportType::TeleportPhysics); SetActorScale3D(FVector(Shrink));

	// Katlar: önce dört sütun akordeon gibi açılır (kapak göze bakarken bütün deste döner), sonra alt sıra arkadan aşağı iner.
	const double Breath = FMath::Sin(Now * 1.1) * 0.15, A = FMath::DegreesToRadians(FMath::Lerp(88.0, 0.25 + (1.35 + Breath) * Drop, Fold)), B = FMath::DegreesToRadians(FMath::Lerp(179.0, 4.0 + Breath * 2.0, Drop)), Wide = FMath::Max(16.0 * FMath::Cos(A), 0.16);
	const FQuat Pack = A9Paper::AboutY(UE_DOUBLE_HALF_PI * (1.0 - Fold)); const FVector Shift(0.0, 9.0 * (1.0 - Drop), 0.0); FTransform Pose[8];
	for (int32 i = 0; i < 8; ++i)
	{
		const int32 R = i / 4, C = i % 4; const FQuat Col = A9Paper::AboutY(C % 2 ? -A : A); const FQuat Turn = R ? Col * A9Paper::AboutX(B) : Col;
		const FVector P = FVector((C - 1.5) * Wide, 0.0, 0.0) + (R ? Col.RotateVector(FVector(0.0, 0.0, -0.05 * (1.0 - FMath::Cos(B)) * 0.5)) : FVector::ZeroVector);
		Pose[i] = FTransform(Pack * Turn, Pack.RotateVector(P) + Shift); Panel[i]->SetRelativeTransform(Pose[i]);
	}
	auto OnPaper = [&Pose](const FVector2f& S) { const double X = (S.X / 1920.0 - 0.5) * 64.0, Y = (S.Y / 1080.0 - 0.5) * 36.0; const int32 C = FMath::Clamp(FMath::FloorToInt32((X + 32.0) / 16.0), 0, 3); return Pose[(Y > 0.0 ? 4 : 0) + C].TransformPosition(FVector(X - (C - 1.5) * 16.0, Y, 0.0)); };

	// İğneler: sırayla kâğıda batar; seçilen yerinden kalkar.
	const TArray<UA9MapTable::FPin>& L = UA9MapTable::Pins(true); const int32 Chosen = Table ? Table->GetPin() : -1;
	for (int32 i = 0; i < Needle.Num(); ++i)
	{
		const bool bShow = i < L.Num() && Needle[i]->GetStaticMesh() && Pins > 0.f; if (!bShow) { if (Needle[i]->GetVisibleFlag()) { Needle[i]->SetVisibility(false); } continue; }
		In[i] = static_cast<float>(FMath::Clamp((Pins * 1.6 - i * 0.05) / 0.55, 0.0, 1.0)); if (Needle[i]->GetVisibleFlag() != (In[i] > 0.f)) { Needle[i]->SetVisibility(In[i] > 0.f); }
		Rise[i] = FMath::FInterpTo(Rise[i], bUp && i == Chosen ? 1.f : 0.f, D, 11.f);
		const FQuat Stand = A9Paper::AboutX(FMath::DegreesToRadians(36.0 + (i * 37 % 7) - 3.0)); const double High = -0.16 + Rise[i] * 0.55 + (1.0 - A9Paper::Smooth(In[i])) * 2.6;
		Needle[i]->SetRelativeLocationAndRotation(OnPaper(L[i].At) + Stand.RotateVector(FVector(0.0, -High, 0.0)), Stand); Needle[i]->SetRelativeScale3D(FVector(1.06 + 0.16 * Rise[i]));
	}
	FVector2f Tip; const bool bWrite = bUp && Pins >= 1.f && Table->Writing(Tip) && Pencil->GetStaticMesh(); if (Pencil->GetVisibleFlag() != bWrite) { Pencil->SetVisibility(bWrite); }
	if (bWrite) { const FQuat Hold = FQuat(FVector::UnitZ(), FMath::DegreesToRadians(-38.0)) * A9Paper::AboutX(FMath::DegreesToRadians(-42.0)); const FBoxSphereBounds Bd = Pencil->GetStaticMesh()->GetBounds(); const FVector Point(Bd.Origin.X, Bd.Origin.Y - Bd.BoxExtent.Y, Bd.Origin.Z); Pencil->SetRelativeLocationAndRotation(OnPaper(Tip) + FVector(0.0, 0.0, 0.05) - Hold.RotateVector(Point), Hold); }

	// Gece küçük cep lambası yanar: ışık soldan yukarıdan gelir, iğnelerin gölgesi kâğıda düşer.
	const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const float Dark = Sky ? FMath::Clamp(Sky->Night() * 1.4f, 0.f, 1.f) : 0.f, Glow = Dark * static_cast<float>(Ease) * 15.f; if (Torch->GetVisibleFlag() != (Glow > 0.05f)) { Torch->SetVisibility(Glow > 0.05f); }
	if (Glow > 0.05f) { Torch->SetIntensity(Glow * Shrink * Shrink); const FVector From(-15.0, -21.0, 36.0), Aim(5.0, 3.0, 0.0); Torch->SetRelativeLocationAndRotation(From, (Aim - From).Rotation()); }
	for (UMaterialInstanceDynamic* M : Skins) { M->SetScalarParameterValue(TEXT("Kapali"), RoofNow); }
	if (Table) { Table->Beat(Spread > 0.86f ? D : 0.f); } Ink(D);
}

static FAutoConsoleCommandWithWorldAndArgs GPaper(TEXT("a9.KagitHarita"), TEXT("Katlanan haritanın durumu"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* W) { const AA9PaperMap* M = AA9PaperMap::Get(W, false); UE_LOG(LogA9Paper, Display, TEXT("[A9] KAGIT HARITA %s"), M ? *M->Report() : TEXT("yok")); }));
