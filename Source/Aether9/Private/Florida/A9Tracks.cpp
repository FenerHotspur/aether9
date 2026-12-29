// A9Tracks.cpp : kumda ve toprakta ayak ve lastik izi.
#include "Florida/A9Tracks.h"

#include "Florida/A9Car.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Lowboy.h"
#include "Florida/A9TwoWheel.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetRenderingLibrary.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Tracks, Log, All);
static TAutoConsoleVariable<int32> GTracks(TEXT("a9.Iz"), 1, TEXT("Kumda ayak ve lastik izi: 0 kapali, 1 acik"));

namespace A9Tracks
{
	constexpr double Side = 6144.0, Block = 512.0;      // cm: resmin kenarı ve düzlenen şeridin eni
	constexpr int32 Blocks = 12;
	int32 Wrap(int32 K) { return ((K % Blocks) + Blocks) % Blocks; }
}

bool UA9Tracks::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer); return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld() && W->GetOutermost()->GetName().Contains(TEXT("L_A9_Florida_3km"));
}
TStatId UA9Tracks::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9Tracks, STATGROUP_Tickables); }
UA9Tracks* UA9Tracks::Get(const UObject* Context) { const UWorld* W = Context ? Context->GetWorld() : nullptr; return W ? W->GetSubsystem<UA9Tracks>() : nullptr; }

double UA9Tracks::Softness(const FVector& P) const
{
	const UA9Ears* E = UA9Ears::Get(this); if (!E) { return 0.0; }
	const FVector2f S = const_cast<UA9Ears*>(E)->Soil(P); return FMath::Clamp(0.30 + 0.70 * S.X + 0.35 * S.Y, 0.0, 1.0);      // ot az, kum çok iz tutar
}

void UA9Tracks::Foot(const FVector& At, float Yaw, float Soft, bool bFast)
{
	if (!Map || Soft < 0.05f) { return; }
	bLeft = !bLeft; const FVector2D Out = FVector2D(FRotator(0.0, Yaw + 90.0, 0.0).Vector()) * (bLeft ? -9.0 : 9.0);
	Due.Add({ FVector2D(At) + Out, FVector2D(11.5, 30.0), Yaw + (bLeft ? -7.f : 7.f), Soft * (bFast ? 1.f : 0.85f), 0, bLeft }); ++Feet;
}

void UA9Tracks::Seek()
{
	const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0); if (!Me) { return; } const FVector C = Me->GetActorLocation();
	Wheels.RemoveAll([&C](const FWheel& W) { return !W.Part.IsValid() || FVector::DistSquared(W.Part->GetComponentLocation(), C) > FMath::Square(3600.0); });
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		AActor* A = *It; const bool bTwo = A->IsA<AA9TwoWheel>(); if (!(bTwo || A->IsA<AA9Car>() || A->IsA<AA9Lowboy>()) || FVector::DistSquared(A->GetActorLocation(), C) > FMath::Square(3400.0)) { continue; }
		TInlineComponentArray<UStaticMeshComponent*> Parts(A);
		for (UStaticMeshComponent* P : Parts)
		{
			const UStaticMesh* M = P->GetStaticMesh(); if (!M) { continue; } const FString N = M->GetName();
			const bool bBike = N == TEXT("SM_BK_Teker"), bMoto = bTwo && !bBike && (N.Contains(TEXT("Teker")) || N.Contains(TEXT("OnTek")) || N.Contains(TEXT("ArkaTek")));
			if (!bBike && !bMoto && (bTwo || !N.Contains(TEXT("Teker")))) { continue; }
			if (Wheels.ContainsByPredicate([P](const FWheel& W) { return W.Part == P; })) { continue; }
			FWheel W; W.Part = P; const FVector E = M->GetBounds().BoxExtent; W.Wide = bBike ? 5.0 : FMath::Clamp(FMath::Min(E.X, E.Y) * 2.0, 8.0, 62.0); Wheels.Add(W);
		}
	}
}

void UA9Tracks::Press()
{
	UCanvas* Page = nullptr; FVector2D Size; FDrawToRenderTargetContext Draw; UKismetRenderingLibrary::BeginDrawCanvasToRenderTarget(this, Map, Page, Size, Draw); if (!Page) { return; }
	const double K = Size.X / A9Tracks::Side;
	const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0);
	if (Me)
	{
		const int32 X0 = FMath::FloorToInt32(Me->GetActorLocation().X / A9Tracks::Block) - 6, Y0 = FMath::FloorToInt32(Me->GetActorLocation().Y / A9Tracks::Block) - 6; const double S = Size.X / A9Tracks::Blocks; const FLinearColor Flat(0.5f, 0.5f, 0.5f, 1.f);
		for (int32 i = 0; i < A9Tracks::Blocks; ++i)
		{
			const int32 X = X0 + i, Y = Y0 + i, C = A9Tracks::Wrap(X), R = A9Tracks::Wrap(Y);
			if (!bOwned || Col[C] != X) { Col[C] = X; Page->K2_DrawTexture(nullptr, FVector2D(C * S, 0.0), FVector2D(S, Size.Y), FVector2D::ZeroVector, FVector2D::UnitVector, Flat, BLEND_Opaque); }
			if (!bOwned || Row[R] != Y) { Row[R] = Y; Page->K2_DrawTexture(nullptr, FVector2D(0.0, R * S), FVector2D(Size.X, S), FVector2D::ZeroVector, FVector2D::UnitVector, Flat, BLEND_Opaque); }
		}
		bOwned = true;
	}
	if (FadeIn <= 0.f) { FadeIn = 24.f; Page->K2_DrawTexture(nullptr, FVector2D::ZeroVector, Size, FVector2D::ZeroVector, FVector2D::UnitVector, FLinearColor(0.5f, 0.5f, 0.5f, 0.02f), BLEND_Translucent); }      // rüzgâr kumu geri doldurur: yarım saatte silinir
	for (const FStamp& P : Due)
	{
		const FVector2D Big = P.Size * K; const double U = FMath::Fmod(FMath::Fmod(P.At.X, A9Tracks::Side) + A9Tracks::Side, A9Tracks::Side) * K, V = FMath::Fmod(FMath::Fmod(P.At.Y, A9Tracks::Side) + A9Tracks::Side, A9Tracks::Side) * K, Far = Big.GetMax();
		for (int32 i = -1; i < 2; ++i) { for (int32 j = -1; j < 2; ++j)
		{
			const FVector2D C(U + i * Size.X, V + j * Size.Y); if (C.X < -Far || C.Y < -Far || C.X > Size.X + Far || C.Y > Size.Y + Far) { continue; }
			// Resmin yukarısı gidilen yön: tuvalde -V, dünyada açı X'ten Y'ye artar.
			Page->K2_DrawTexture(Kinds[P.Kind], C - Big * 0.5, Big, FVector2D(P.bMirror ? 1.0 : 0.0, 0.0), FVector2D(P.bMirror ? -1.0 : 1.0, 1.0), FLinearColor(1.f, 1.f, 1.f, P.Force), BLEND_Translucent, P.Yaw + 90.f, FVector2D(0.5, 0.5));
		} }
	}
	Due.Reset(); UKismetRenderingLibrary::EndDrawCanvasToRenderTarget(this, Draw);
}

void UA9Tracks::Tick(float Dt)
{
	Super::Tick(Dt); if (GTracks.GetValueOnGameThread() == 0) { Due.Reset(); return; }
	if (!bTried)
	{
		bTried = true; Map = LoadObject<UTextureRenderTarget2D>(nullptr, TEXT("/Game/Florida/Izler/RT_FL_Iz.RT_FL_Iz"), nullptr, LOAD_NoWarn | LOAD_Quiet); const TCHAR* const N[] = { TEXT("Ayak"), TEXT("Lastik"), TEXT("Bisiklet") }; bool bAll = Map != nullptr;
		for (int32 i = 0; i < 3; ++i) { Kinds[i] = LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/Florida/Izler/T_FL_Iz_%s.T_FL_Iz_%s"), N[i], N[i]), nullptr, LOAD_NoWarn | LOAD_Quiet); bAll &= Kinds[i] != nullptr; }
		if (!bAll) { Map = nullptr; UE_LOG(LogA9Tracks, Error, TEXT("[A9] IZ: resimler yok (a9_iz_kur.py)")); } else { UE_LOG(LogA9Tracks, Display, TEXT("[A9] IZ hazir, %d x %d"), Map->SizeX, Map->SizeY); }
	}
	if (!Map) { return; }
	FadeIn -= Dt; SeekIn -= Dt; if (SeekIn <= 0.f) { SeekIn = 1.5f; Seek(); }
	for (FWheel& W : Wheels)
	{
		if (!W.Part.IsValid()) { continue; } const FBoxSphereBounds B = W.Part->Bounds; const FVector2D Now(B.Origin); if (!W.bStarted) { W.bStarted = true; W.Last = Now; continue; }
		const double Gone = FVector2D::Distance(Now, W.Last); if (Gone < 12.0) { continue; } if (Gone > 400.0) { W.Last = Now; continue; }
		const FVector2D Way = (Now - W.Last).GetSafeNormal(); FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Iz), false, W.Part->GetOwner());
		if (GetWorld()->LineTraceSingleByChannel(H, B.Origin, B.Origin - FVector(0.0, 0.0, B.BoxExtent.Z + 12.0), ECC_Visibility, Q) && !Cast<UStaticMeshComponent>(H.GetComponent()))
		{
			const float Soft = static_cast<float>(Softness(H.ImpactPoint)); const double Long = 16.0; const float Yaw = static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X))); const int32 N = FMath::Clamp(FMath::CeilToInt32(Gone / 12.0), 1, 34);
			for (int32 k = 1; k <= N; ++k) { Due.Add({ FMath::Lerp(W.Last, Now, static_cast<double>(k) / N), FVector2D(W.Wide, Long), Yaw, Soft, W.Wide < 6.0 ? 2 : 1, false }); } Tyres += N;
		}
		W.Last = Now;
	}
	if (Due.Num() || !bOwned || FadeIn <= 0.f) { Press(); }
}

void UA9Tracks::Wipe() { bOwned = false; }
FString UA9Tracks::State() const { return FString::Printf(TEXT("IZ ayak %d, lastik %d, izlenen teker %d, resim %s"), Feet, Tyres, Wheels.Num(), Map ? TEXT("var") : TEXT("yok")); }

static FAutoConsoleCommandWithWorldAndArgs GA9Tracks(TEXT("a9.IzDurum"), TEXT("Kumdaki izler: a9.IzDurum [sil]"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	UA9Tracks* T = W ? W->GetSubsystem<UA9Tracks>() : nullptr; if (!T) { return; } if (A.Num() && A[0] == TEXT("sil")) { T->Wipe(); } UE_LOG(LogA9Tracks, Display, TEXT("[A9] %s"), *T->State());
}));
