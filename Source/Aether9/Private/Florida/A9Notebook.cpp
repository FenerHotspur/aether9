// A9Notebook.cpp

#include "Florida/A9Notebook.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9PaperRound.h"
#include "Florida/A9Recovery.h"
#include "GameFramework/Character.h"
#include "GameFramework/PawnMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Notebook, Log, All);

namespace A9Notebook
{
	/** Ölçüler Tools/defter/kisiler.py ile aynıdır (cm): sayfa eni, boyu, defterin kalınlığı. Satır sayısı yazılabilecek en çok satır. */
	struct FBook { const TCHAR* Name; double Wide, Tall, Thick; int32 Lines; };
	const FBook Books[] = { { TEXT("Gazeteci"), 9.0, 14.0, 1.1, 3 }, { TEXT("Earl"), 9.0, 15.0, 2.0, 4 }, { TEXT("Eddie"), 10.0, 15.5, 1.8, 6 }, { TEXT("Walt"), 13.0, 20.0, 2.6, 5 }, { TEXT("Oyuncu"), 9.6, 15.6, 2.4, 5 } };
	const FBook* Find(const FString& Who) { for (const FBook& B : Books) { if (Who == B.Name) { return &B; } } return nullptr; }
	const TCHAR* Home = TEXT("/Game/Florida/Defter/");
}

AA9Notebook::AA9Notebook()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostUpdateWork;      // kamera bu karedeki yerini almış olur: defter gözün arkasından titremez
	Base = CreateDefaultSubobject<USceneComponent>(TEXT("Base")); RootComponent = Base;
	auto Make = [this](const TCHAR* Name) { UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(Name); C->SetupAttachment(Base); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetGenerateOverlapEvents(false); C->SetCanEverAffectNavigation(false); C->bCastInsetShadow = true; C->bReceivesDecals = false; C->SetVisibility(false); return C; };
	Right = Make(TEXT("Right")); Left = Make(TEXT("Left")); Spine = Make(TEXT("Spine"));
}

AA9Notebook* AA9Notebook::Get(UWorld* World, bool bMake)
{
	if (!World) { return nullptr; }
	for (TActorIterator<AA9Notebook> It(World); It; ++It) { return *It; }
	return bMake ? World->SpawnActor<AA9Notebook>() : nullptr;
}

void AA9Notebook::Ask(FString& Who, int32& Lines, int32& Struck) const
{
	if (!Forced.IsEmpty()) { Who = Forced; Lines = ForcedLines; Struck = ForcedStruck; return; }
	const UA9PaperRound* Boy = UA9PaperRound::Get(this); if (Boy && Boy->Running()) { Who = TEXT("Gazeteci"); Lines = 3; Struck = 0; return; }
	const UA9Recovery* Job = UA9Recovery::Get(this); const EA9Haul Step = Job ? Job->Now() : EA9Haul::Off;
	auto Set = [&](const TCHAR* W, int32 L, int32 S) { Who = W; Lines = L; Struck = S; };
	switch (Step)
	{
	case EA9Haul::Dawn: Set(TEXT("Earl"), 2, 0); break;
	case EA9Haul::Lift: Set(TEXT("Earl"), 4, 0b0011); break;
	case EA9Haul::Tie: Set(TEXT("Eddie"), 2, 0); break;
	case EA9Haul::Road: Set(TEXT("Eddie"), 3, 0b0001); break;
	case EA9Haul::Steam: Set(TEXT("Eddie"), 4, 0b0001); break;
	case EA9Haul::Call: Set(TEXT("Eddie"), 5, 0b0001); break;
	case EA9Haul::Second: Set(TEXT("Walt"), 2, 0); break;
	case EA9Haul::Clear: Set(TEXT("Walt"), 3, 0b0010); break;
	case EA9Haul::Hitch: Set(TEXT("Walt"), 4, 0b0110); break;
	case EA9Haul::Home: Set(TEXT("Walt"), 5, 0b1110); break;
	case EA9Haul::Next: Set(TEXT("Oyuncu"), 5, 0b0110); break;
	case EA9Haul::Off: case EA9Haul::Done: Set(TEXT("Oyuncu"), 3, 0); break;
	default: Who.Reset(); Lines = Struck = 0; break;      // pilot, yük sorumlusu, meteorolog, Evi: kendi sayfaları gelince
	}
}

bool AA9Notebook::Wear(const FString& Who)
{
	const A9Notebook::FBook* B = A9Notebook::Find(Who); const int32 Now = FMath::Clamp(A9Language::Interface(), 0, 2);
	if (!B) { return false; }
	if (Worn == Who && Tongue == Now && Skins.Num()) { return true; }
	auto Mesh = [&Who](const TCHAR* P) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%sSM_DF_%s_%s.SM_DF_%s_%s"), A9Notebook::Home, *Who, P, *Who, P), nullptr, LOAD_NoWarn | LOAD_Quiet); };
	UStaticMesh* const M[3] = { Mesh(TEXT("Sag")), Mesh(TEXT("Sol")), Mesh(TEXT("Sirt")) };
	if (!M[0] || !M[1] || !M[2]) { UE_LOG(LogA9Notebook, Warning, TEXT("[A9] DEFTER modeli yok: %s"), *Who); return false; }
	const TCHAR* const Code[3] = { TEXT("EN"), TEXT("DA"), TEXT("TR") };
	UTexture* Text = LoadObject<UTexture>(nullptr, *FString::Printf(TEXT("%sT_DF_%s_Yazi_%s.T_DF_%s_Yazi_%s"), A9Notebook::Home, *Who, Code[Now], *Who, Code[Now]), nullptr, LOAD_NoWarn | LOAD_Quiet);
	Skins.Reset(); UStaticMeshComponent* const C[3] = { Right, Left, Spine };
	for (int32 i = 0; i < 3; ++i)
	{
		C[i]->SetStaticMesh(M[i]); C[i]->EmptyOverrideMaterials(); C[i]->SetForcedLodModel(1); C[i]->bForceMipStreaming = true;
		for (int32 n = 0; n < C[i]->GetNumMaterials(); ++n) { if (UMaterialInstanceDynamic* D = C[i]->CreateDynamicMaterialInstance(n)) { if (Text) { D->SetTextureParameterValue(TEXT("Yazi"), Text); } Skins.Add(D); } }
	}
	Worn = Who; Tongue = Now; Wide = B->Wide; Tall = B->Tall; Thick = B->Thick;
	UE_LOG(LogA9Notebook, Display, TEXT("[A9] DEFTER %s, dil %s, yazi %s, malzeme %d"), *Who, Code[Now], Text ? TEXT("var") : TEXT("YOK"), Skins.Num());
	return true;
}

bool AA9Notebook::Ready() { FString Who; int32 L = 0, S = 0; Ask(Who, L, S); return A9Notebook::Find(Who) && Wear(Who); }

void AA9Notebook::Sound(const TCHAR* Name, float Volume, float Pitch) const
{
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Florida/AgirKurtarma/Ses/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, Pitch); }
	else { UE_LOG(LogA9Notebook, Warning, TEXT("[A9] DEFTER sesi yok: %s"), Name); }
}

void AA9Notebook::Open()
{
	if (bUp || !Ready()) { return; }
	FString Who; int32 L = 0, S = 0; Ask(Who, L, S); const FIntPoint Was = Seen.FindRef(Who);
	bUp = true; Pen = -1.05f; Line = static_cast<float>(FMath::Min(Was.X, L)); Marks = Was.Y & S; Striking = -1; Strike = 1.f; bPen = false; Lag = FQuat::Identity; EyeWas = FVector::ZeroVector; RoofIn = 0.f;
	Sound(*FString::Printf(TEXT("SW_AK_CvKagit_%d"), FMath::RandRange(1, 3)), 0.55f, FMath::FRandRange(0.95f, 1.04f));
	UE_LOG(LogA9Notebook, Display, TEXT("[A9] DEFTER acildi: %s"), *Report());
}

void AA9Notebook::Close()
{
	if (!bUp) { return; }
	bUp = false; Sound(*FString::Printf(TEXT("SW_AK_CvKagit_%d"), FMath::RandRange(1, 3)), 0.40f, 0.88f);
}

void AA9Notebook::Tick(float Dt)
{
	Super::Tick(Dt);
	const float D = FMath::Min(Dt, 0.05f); Lift = FMath::Clamp(Lift + (bUp ? D * 2.1f : -D * 3.0f), 0.f, 1.f);
	const bool bSee = Lift > 0.f; for (UStaticMeshComponent* C : { Right.Get(), Left.Get(), Spine.Get() }) { if (C->GetVisibleFlag() != bSee) { C->SetVisibility(bSee); } }
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!bSee || !PC || !PC->PlayerCameraManager) { return; }
	FString Who; int32 L = 0, S = 0; Ask(Who, L, S); if (bUp && Who != Worn) { Close(); }      // el değişti: herkes kendi defterini kendi açar

	// Yazı: yeni satır soldan sağa yazılır, biten işin üstü çizilir; önce çizer, sonra yazar.
	if (bUp && Who == Worn)
	{
		Pen += D;
		if (Pen > 0.f)
		{
			if (Striking < 0) { const int32 Left_ = S & ~Marks; if (Left_) { Striking = static_cast<int32>(FMath::CountTrailingZeros(static_cast<uint32>(Left_))); Strike = 0.f; Sound(TEXT("SW_AK_Kalem"), 0.45f, 1.25f); } }
			if (Striking >= 0) { Strike += D * 2.4f; if (Strike >= 1.f) { Marks |= 1 << Striking; Striking = -1; Strike = 1.f; Pen = -0.35f; } }
			else if (Line < static_cast<float>(L)) { const float Full = FMath::FloorToFloat(Line + 1.0e-3f); if (!bPen) { bPen = true; Sound(TEXT("SW_AK_Kalem"), 0.5f, FMath::FRandRange(0.94f, 1.06f)); } Line += D * 0.72f; if (Line >= Full + 1.f) { Line = Full + 1.f; bPen = false; Pen = -0.45f; } }
		}
		if (Pen > 18.f) { Close(); }      // okundu: cebe girer
		Seen.Add(Worn, FIntPoint(FMath::FloorToInt32(Line + 1.0e-3f), Marks));
	}

	// Duruş: gözün 27 cm önünde, sayfa göze dönük. Baş dönünce geriden gelir, yürürken adımla sallanır.
	FVector Eye; FRotator View; PC->PlayerCameraManager->GetCameraViewPoint(Eye, View); const FQuat Q = View.Quaternion();
	if (EyeWas.IsZero() || FVector::DistSquared(EyeWas, Eye) > 250000.0) { EyeWas = Eye; Lag = Q; Drift = FVector::ZeroVector; }
	Lag = FQuat::Slerp(Lag, Q, FMath::Min(D * 13.f, 1.f)).GetNormalized(); if (Lag.AngularDistance(Q) > 0.16) { Lag = FQuat::Slerp(Q, Lag, 0.16 / Lag.AngularDistance(Q)); }
	const APawn* Me = PC->GetPawn(); const bool bFoot = Me && Me->GetMovementComponent() && Me->IsA(ACharacter::StaticClass()); const double Go = bFoot ? Me->GetVelocity().Size2D() : 0.0; Walk += static_cast<float>(FMath::Min(Go, 500.0) * D * 0.042); EyeWas = Eye;
	Drift = FMath::VInterpTo(Drift, FVector(0.0, FMath::Sin(Walk * 0.5) * 0.55, -FMath::Abs(FMath::Cos(Walk * 0.5)) * 0.55) * FMath::Min(Go / 220.0, 1.0), D, 8.f);
	const double T = GetWorld()->GetTimeSeconds(), Breath = FMath::Sin(T * 1.35) * 0.10, Ease = FMath::InterpEaseOut(0.0, 1.0, static_cast<double>(Lift), 2.6);
	if ((RoofIn -= D) <= 0.f)
	{
		RoofIn = 0.25f; FHitResult H; FCollisionQueryParams P(SCENE_QUERY_STAT(A9Defter), true, this); if (Me) { P.AddIgnoredActor(Me); }
		Roof = GetWorld()->LineTraceSingleByChannel(H, Eye, Eye + FVector(0, 0, 2500.0), ECC_Visibility, P) ? 1.f : 0.f;
		Shrink = GetWorld()->LineTraceSingleByChannel(H, Eye, Eye + View.Vector() * 55.0, ECC_Visibility, P) ? FMath::Clamp(static_cast<float>(H.Distance) / 55.f, 0.45f, 1.f) : 1.f;      // duvar yakınsa göze doğru küçülür: görüntü aynı kalır, defter duvara girmez
	}
	const double Far = (Wide * 2.0 + 0.6) * 1.18 + 4.0, Low = Tall * 0.20 + (1.0 - Ease) * 26.0, Lean = FMath::DegreesToRadians(24.0 + (1.0 - Ease) * 38.0);
	const FVector Local(Far, -0.2, -Low); const FVector At = Eye + (Lag.RotateVector(Local) + Lag.RotateVector(Drift + FVector(0.0, 0.0, Breath))) * Shrink;
	const FVector F = Lag.GetForwardVector(), R = Lag.GetRightVector(), U = Lag.GetUpVector(); const FVector PageUp = U * FMath::Cos(Lean) + F * FMath::Sin(Lean), Out = FVector::CrossProduct(R, -PageUp);
	const FQuat Turn = FMatrix(R, -PageUp, Out, FVector::ZeroVector).ToQuat() * FQuat(FVector::UnitZ(), FMath::DegreesToRadians(-2.2 + FMath::Sin(T * 0.9) * 0.25 + Drift.Y * 1.1));
	SetActorLocationAndRotation(At, Turn, false, nullptr, ETeleportType::TeleportPhysics); SetActorScale3D(FVector(Shrink));

	// Kapak: sırt yarı açı, sol yarı tam açı döner (Tools/defter/model.py, katla).
	Fold = static_cast<float>(FMath::DegreesToRadians(FMath::Lerp(152.0, 9.0 + Breath * 4.0, FMath::SmoothStep(0.15, 1.0, static_cast<double>(Lift))))); const double H = Thick * 0.5, C2 = FMath::Cos(Fold * 0.5), S2 = FMath::Sin(Fold * 0.5);
	auto Bend = [](double A) { return FMatrix(FVector(FMath::Cos(A), 0.0, -FMath::Sin(A)), FVector(0.0, 1.0, 0.0), FVector(FMath::Sin(A), 0.0, FMath::Cos(A)), FVector::ZeroVector).ToQuat(); };      // +x aşağı, -x yukarı
	Right->SetRelativeLocation(FVector::ZeroVector); Spine->SetRelativeLocationAndRotation(FVector(H, 0.0, 0.0), Bend(Fold * 0.5)); Left->SetRelativeLocationAndRotation(FVector(H - Thick * C2, 0.0, Thick * S2), Bend(Fold));

	RoofNow = FMath::FInterpTo(RoofNow, Roof, D, 5.f);
	for (UMaterialInstanceDynamic* M : Skins) { M->SetScalarParameterValue(TEXT("Yazilan"), Line); M->SetScalarParameterValue(TEXT("Cizilen"), static_cast<float>(Marks | (Striking >= 0 ? 1 << Striking : 0))); M->SetScalarParameterValue(TEXT("CizYeni"), static_cast<float>(Striking)); M->SetScalarParameterValue(TEXT("CizPay"), Strike); M->SetScalarParameterValue(TEXT("Kapali"), RoofNow); }
}

FString AA9Notebook::Report() const
{
	FString Who; int32 L = 0, S = 0; Ask(Who, L, S); return FString::Printf(TEXT("kisi %s, giyilen %s, satir %d (yazilan %.2f), cizik %d (cizilen %d), acik %d, kalkis %.2f, cati %.0f, yer %s"), *Who, *Worn, L, Line, S, Marks, bUp ? 1 : 0, Lift, Roof, *GetActorLocation().ToCompactString());
}

static FAutoConsoleCommandWithWorldAndArgs GBook(TEXT("a9.Defter"), TEXT("Cep defteri: a9.Defter ac | kapat | kisi <ad> <satir> <cizik bitleri> | durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	AA9Notebook* N = AA9Notebook::Get(W, true); if (!N) { return; } const FString C = A.Num() ? A[0] : TEXT("durum");
	if (C == TEXT("ac")) { N->Open(); } else if (C == TEXT("kapat")) { N->Close(); } else if (C == TEXT("kisi")) { N->Force(A.Num() > 1 ? A[1] : FString(), A.Num() > 2 ? FCString::Atoi(*A[2]) : 0, A.Num() > 3 ? FCString::Atoi(*A[3]) : 0); }
	UE_LOG(LogA9Notebook, Display, TEXT("[A9] DEFTER %s"), *N->Report());
}));
