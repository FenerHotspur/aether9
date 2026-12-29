// A9Notebook.cpp

#include "Florida/A9Notebook.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9PaperRound.h"
#include "Florida/A9Recovery.h"
#include "Florida/A9Sky.h"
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
	struct FBook { const TCHAR* Name; double Wide, Tall, Thick; int32 Lines; const TCHAR* Stuff; double Board; };      // Stuff: kapağın malzemesi, sesi ondan seçilir
	const FBook Books[] = { { TEXT("Gazeteci"), 9.0, 14.0, 1.1, 3, TEXT("Karton"), 0.06 }, { TEXT("Earl"), 9.0, 15.0, 2.0, 4, TEXT("Bez"), 0.22 }, { TEXT("Eddie"), 10.0, 15.5, 1.8, 6, TEXT("Bez"), 0.22 }, { TEXT("Walt"), 13.0, 20.0, 2.6, 5, TEXT("Bez"), 0.28 }, { TEXT("Kanca"), 11.0, 18.0, 2.4, 3, TEXT("Bez"), 0.26 }, { TEXT("Evi"), 19.0, 24.0, 2.6, 3, TEXT("Bez"), 0.28 }, { TEXT("Pilot"), 14.0, 23.5, 2.2, 3, TEXT("Metal"), 0.0 }, { TEXT("Oyuncu"), 9.6, 15.6, 2.4, 5, TEXT("Deri"), 0.30 } };
	const FBook* Find(const FString& Who) { for (const FBook& B : Books) { if (Who == B.Name) { return &B; } } return nullptr; }
	const TCHAR* Home = TEXT("/Game/Florida/Defter/");
}

AA9Notebook::AA9Notebook()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostUpdateWork;      // kamera bu karedeki yerini almış olur: defter gözün arkasından titremez
	Base = CreateDefaultSubobject<USceneComponent>(TEXT("Base")); RootComponent = Base;
	auto Make = [this](const TCHAR* Name) { UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(Name); C->SetupAttachment(Base); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetGenerateOverlapEvents(false); C->SetCanEverAffectNavigation(false); C->bCastInsetShadow = true; C->bReceivesDecals = false; C->SetVisibility(false); return C; };
	Right = Make(TEXT("Right")); Left = Make(TEXT("Left")); Spine = Make(TEXT("Spine")); Wrap = Make(TEXT("Wrap")); Cord = Make(TEXT("Cord")); Lead = Make(TEXT("Lead")); Glass = Make(TEXT("Glass"));
	Red = CreateDefaultSubobject<UPointLightComponent>(TEXT("Red")); Red->SetupAttachment(Base); Red->SetMobility(EComponentMobility::Movable); Red->SetIntensityUnits(ELightUnits::Candelas); Red->SetIntensity(0.f); Red->SetAttenuationRadius(70.f); Red->SetSourceRadius(0.6f); Red->SetLightColor(FLinearColor(1.f, 0.10f, 0.04f)); Red->SetCastShadows(false); Red->SetVisibility(false); for (int32 i = 0; i < 4; ++i) { Leaf.Add(Make(*FString::Printf(TEXT("Leaf%d"), i))); }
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
	case EA9Haul::Sky: Set(TEXT("Pilot"), 3, 0); break;
	case EA9Haul::Cone: Set(TEXT("Kanca"), 3, Job->Part() >= 2 ? 0b011 : 0); break;
	case EA9Haul::Bay: Set(TEXT("Evi"), 3, Job->Part() >= 4 ? 0b111 : Job->Part() == 3 ? 0b011 : Job->Part() == 2 ? 0b001 : 0); break;
	case EA9Haul::Next: Set(TEXT("Oyuncu"), 5, 0b0110); break;
	case EA9Haul::Off: case EA9Haul::Done: Set(TEXT("Oyuncu"), 3, 0); break;
	default: Who.Reset(); Lines = Struck = 0; break;      // meteorolog: defteri yok, dürbünü ve zili var
	}
}

bool AA9Notebook::Wear(const FString& Who)
{
	const A9Notebook::FBook* B = A9Notebook::Find(Who); const int32 Now = FMath::Clamp(A9Language::Interface(), 0, 2);
	if (!B) { return false; }
	if (Worn == Who && Tongue == Now && Skins.Num()) { return true; }
	auto Mesh = [&Who](const TCHAR* P) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%sSM_DF_%s_%s.SM_DF_%s_%s"), A9Notebook::Home, *Who, P, *Who, P), nullptr, LOAD_NoWarn | LOAD_Quiet); };
	UStaticMesh* const M[3] = { Mesh(TEXT("Sag")), Mesh(TEXT("Sol")), Mesh(TEXT("Sirt")) };
	if (!M[0] || !M[1]) { UE_LOG(LogA9Notebook, Warning, TEXT("[A9] DEFTER modeli yok: %s"), *Who); return false; }
	const TCHAR* const Code[3] = { TEXT("EN"), TEXT("DA"), TEXT("TR") };
	UTexture* Text = LoadObject<UTexture>(nullptr, *FString::Printf(TEXT("%sT_DF_%s_Yazi_%s.T_DF_%s_Yazi_%s"), A9Notebook::Home, *Who, Code[Now], *Who, Code[Now]), nullptr, LOAD_NoWarn | LOAD_Quiet);
	Skins.Reset(); UStaticMeshComponent* const C[3] = { Right, Left, Spine };
	for (int32 i = 0; i < 3; ++i)
	{
		C[i]->SetStaticMesh(M[i]); C[i]->EmptyOverrideMaterials(); if (!M[i]) { continue; } C[i]->SetForcedLodModel(1); C[i]->bForceMipStreaming = true;
		for (int32 n = 0; n < C[i]->GetNumMaterials(); ++n) { if (UMaterialInstanceDynamic* D = C[i]->CreateDynamicMaterialInstance(n)) { if (Text) { D->SetTextureParameterValue(TEXT("Yazi"), Text); } Skins.Add(D); } }
	}
	Thin.Reset();
	Glass->SetStaticMesh(Mesh(TEXT("Isik"))); Glass->EmptyOverrideMaterials(); Glow = Glass->GetStaticMesh() ? Glass->CreateDynamicMaterialInstance(0) : nullptr; for (UStaticMeshComponent* K : Leaf) { K->SetStaticMesh(nullptr); }
	if (UStaticMesh* Sheet = Mesh(TEXT("Yaprak"))) { for (UStaticMeshComponent* K : Leaf) { K->SetStaticMesh(Sheet); K->EmptyOverrideMaterials(); K->bForceMipStreaming = true; if (UMaterialInstanceDynamic* D = K->CreateDynamicMaterialInstance(0)) { Thin.Add(D); } } }
	Bits.Reset(); const TCHAR* const Extra[3] = { TEXT("Ek"), TEXT("Ip"), TEXT("Kalem") }; UStaticMeshComponent* const Slot[3] = { Wrap, Cord, Lead };
	for (int32 i = 0; i < 3; ++i) { Slot[i]->SetStaticMesh(Mesh(Extra[i])); Slot[i]->EmptyOverrideMaterials(); if (Slot[i]->GetStaticMesh()) { if (UMaterialInstanceDynamic* D = Slot[i]->CreateDynamicMaterialInstance(0)) { Bits.Add(D); } } }
	Board = B->Board; Stuff = B->Stuff; Worn = Who; Tongue = Now; Wide = B->Wide; Tall = B->Tall; Thick = B->Thick;
	UE_LOG(LogA9Notebook, Display, TEXT("[A9] DEFTER %s, dil %s, yazi %s, malzeme %d"), *Who, Code[Now], Text ? TEXT("var") : TEXT("YOK"), Skins.Num());
	return true;
}

bool AA9Notebook::Ready() { FString Who; int32 L = 0, S = 0; Ask(Who, L, S); return A9Notebook::Find(Who) && Wear(Who); }

void AA9Notebook::Sound(const TCHAR* Name, float Volume, float Pitch) const
{
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Florida/AgirKurtarma/Ses/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, Pitch); }
	else { UE_LOG(LogA9Notebook, Warning, TEXT("[A9] DEFTER sesi yok: %s"), Name); }
}

void AA9Notebook::Foley(const FString& What, float Volume, float Pitch) const
{
	const FString N = FString::Printf(TEXT("SW_DF_%s_%d"), *What, FMath::RandRange(1, 3));
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%s%s.%s"), A9Notebook::Home, *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, Pitch * FMath::FRandRange(0.97f, 1.03f)); }
	else { UE_LOG(LogA9Notebook, Warning, TEXT("[A9] DEFTER sesi yok: %s"), *N); }
}

void AA9Notebook::Open()
{
	if (bUp || !Ready()) { return; }
	FString Who; int32 L = 0, S = 0; Ask(Who, L, S); const FIntPoint Was = Seen.FindRef(Who);
	bUp = true; Pen = -1.05f; Line = static_cast<float>(FMath::Min(Was.X, L)); Marks = Was.Y & S; Striking = -1; Strike = 1.f; bPen = false; Lag = FQuat::Identity; EyeWas = FVector::ZeroVector; RoofIn = 0.f;
	Turned = Free = 0.f; Sway = SwayV = FVector2D::ZeroVector; HungAt = FVector::ZeroVector; Settle = 9.f; Heard = 0; Pen = -2.0f; Foley(TEXT("Cep"), 0.45f);
	UE_LOG(LogA9Notebook, Display, TEXT("[A9] DEFTER acildi: %s"), *Report());
}

void AA9Notebook::Close()
{
	if (!bUp) { return; }
	bUp = false; Heard = 0;
}

void AA9Notebook::Tick(float Dt)
{
	Super::Tick(Dt);
	// Sıra: kapalı defter gelir, kapağı görünür, sonra kapak döner. Kapanırken önce kapak kapanır, defter sonra iner.
	const float D = FMath::Min(Dt, 0.05f); if (bUp) { Lift = FMath::Min(Lift + D * 2.0f, 1.f); if (Lift > 0.86f) { Free = FMath::Min(Free + D * (Wrap->GetStaticMesh() ? 1.9f : 100.f), 1.f); } if (Free >= 0.92f) { Turned = FMath::Min(Turned + D * 0.92f, 1.f); } } else { Turned = FMath::Max(Turned - D * 1.75f, 0.f); if (Turned <= 0.02f) { Free = FMath::Max(Free - D * (Wrap->GetStaticMesh() ? 3.2f : 100.f), 0.f); } if (Turned <= 0.02f && Free <= 0.05f) { Lift = FMath::Max(Lift - D * 2.6f, 0.f); } }
	auto Once = [this](int32 Bit, bool bNow) { if (!bNow || (Heard & Bit)) { return false; } Heard |= Bit; return true; };
	if (Wrap->GetStaticMesh() && Once(64, bUp ? Free > 0.02f : Free < 0.98f && Turned <= 0.02f)) { Foley(Stuff == TEXT("Deri") ? TEXT("Bag") : TEXT("Lastik"), 0.5f, bUp ? 1.f : 0.94f); }
	if (bUp) { if (Once(1, Turned > 0.03f)) { Foley(TEXT("Ac_") + Stuff, 0.62f); } if (Once(2, Turned > 0.36f)) { Foley(TEXT("Yaprak"), 0.42f); } if (Once(4, Turned >= 0.93f)) { Foley(TEXT("Otur"), 0.34f); Settle = 0.f; } }
	else if (Lift > 0.f) { if (Once(8, Turned < 0.80f && Turned > 0.05f)) { Foley(TEXT("Yaprak"), 0.36f, 1.12f); } if (Once(16, Turned <= 0.03f)) { Foley(TEXT("Kapa_") + Stuff, 0.60f); Settle = 0.f; } if (Once(32, Lift < 0.62f)) { Foley(TEXT("Cep"), 0.36f, 0.92f); } }
	Settle += D; const bool bSee = Lift > 0.f; for (UStaticMeshComponent* C : { Right.Get(), Left.Get(), Spine.Get() }) { if (C->GetVisibleFlag() != bSee) { C->SetVisibility(bSee); } }
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!bSee || !PC || !PC->PlayerCameraManager) { for (UStaticMeshComponent* C : Leaf) { if (C->GetVisibleFlag()) { C->SetVisibility(false); } } for (UStaticMeshComponent* C : { Wrap.Get(), Cord.Get(), Lead.Get(), Glass.Get() }) { if (C->GetVisibleFlag()) { C->SetVisibility(false); } } Red->SetVisibility(false); return; }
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
	const double Far = (Wide * 2.0 + 0.6) * 1.02 + 3.4, Low = Tall * 0.13 + (1.0 - Ease) * 26.0, Swing = FMath::SmoothStep(0.0, 0.86, static_cast<double>(Turned)), Bump = 0.0 + (Settle < 1.5f ? FMath::Exp(-7.0 * Settle) * FMath::Sin(17.0 * Settle) : 0.0), Lean = FMath::DegreesToRadians(24.0 + (1.0 - Ease) * 38.0 - (1.0 - Swing) * 9.0 + Bump * 1.6);
	const FVector Local(Far, -0.2 - (1.0 - Swing) * Wide * 0.5, -Low - Bump * 0.25);      // kapalıyken defter ortada durur, açılınca dikiş ortaya gelir
	 const FVector At = Eye + (Lag.RotateVector(Local) + Lag.RotateVector(Drift + FVector(0.0, 0.0, Breath))) * Shrink;
	const FVector F = Lag.GetForwardVector(), R = Lag.GetRightVector(), U = Lag.GetUpVector(); const FVector PageUp = U * FMath::Cos(Lean) + F * FMath::Sin(Lean), Out = FVector::CrossProduct(R, -PageUp);
	const FQuat Turn = FMatrix(R, -PageUp, Out, FVector::ZeroVector).ToQuat() * FQuat(FVector::UnitZ(), FMath::DegreesToRadians(-2.2 + FMath::Sin(T * 0.9) * 0.25 + Drift.Y * 1.1));
	SetActorLocationAndRotation(At, Turn, false, nullptr, ETeleportType::TeleportPhysics); SetActorScale3D(FVector(Shrink));

	// Kapak: sol yarı dikişin çevresinde döner, sırt iki kapağın arasında gerilir (Tools/defter/model.py, katla).
	Fold = static_cast<float>(FMath::DegreesToRadians(FMath::Lerp(180.0, 9.0 + Breath * 4.0, Swing) + (Turned > 0.5f ? Bump * 7.0 : FMath::Min(0.0, -FMath::Abs(Bump) * 5.0)))); const double LX = -0.35 * Thick * FMath::Sin(Fold), LZ = Thick * (1.0 - FMath::Cos(Fold)) * 0.5, Gap = FMath::Sqrt(LX * LX + LZ * LZ);
	auto Bend = [](double A) { return FMatrix(FVector(FMath::Cos(A), 0.0, -FMath::Sin(A)), FVector(0.0, 1.0, 0.0), FVector(FMath::Sin(A), 0.0, FMath::Cos(A)), FVector::ZeroVector).ToQuat(); };      // +x aşağı, -x yukarı
	Right->SetRelativeLocation(FVector::ZeroVector); Left->SetRelativeLocationAndRotation(FVector(LX, 0.0, LZ), Bend(Fold)); Spine->SetRelativeLocationAndRotation(FVector(LX * 0.5, 0.0, LZ * 0.5), Bend(FMath::Atan2(LZ, -LX))); Spine->SetRelativeScale3D(FVector(FMath::Max(Gap / Thick, 0.02), 1.0, 1.0));

	// Lastik aşağı sıyrılır ve düşer; deri bağ ucundan dibine doğru çözülür; ip, elin hareketinden sallanır.
	{
		auto Show = [](UStaticMeshComponent* C, bool b) { b = b && C->GetStaticMesh(); if (C->GetVisibleFlag() != b) { C->SetVisibility(b); } return b; };
		const bool bStrap = Stuff == TEXT("Deri");
		if (Show(Wrap, Free < 0.99f))
		{
			const double Slip = bStrap ? 0.0 : Free * Free, Fall = bStrap ? 0.0 : FMath::Max(0.0, Free - 0.62) / 0.38;
			Wrap->SetRelativeLocationAndRotation(FVector(0.0, Slip * (Tall * 0.62 + 4.0) + Fall * Fall * 9.0, -Fall * Fall * 3.0), FRotator(Fall * 26.0, Fall * -14.0, 0.0));
		}
		if (Show(Lead, true) && Worn == TEXT("Evi")) { static const FTransform Shut(Bend(UE_DOUBLE_PI), FVector(0.0, 0.0, 1.0)); FTransform Lid = Shut; Lid.SetTranslation(FVector(0.0, 0.0, Thick)); Lead->SetRelativeTransform(Lid.Inverse() * Left->GetRelativeTransform()); }      // Evi'nin kalemi ön kapağa takılıdır, kapakla döner
		else { Lead->SetRelativeTransform(FTransform::Identity); }
		if (Show(Glass, true) && Glow)
		{
			const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const float Dark = Sky ? Sky->Night() : 0.f;
			Burn = FMath::FInterpTo(Burn, Turned > 0.55f ? Dark : 0.f, D, 9.f); Glow->SetScalarParameterValue(TEXT("Yanik"), Burn); Red->SetVisibility(Burn > 0.01f); Red->SetIntensity(Burn * 90.f); Red->SetRelativeLocation(FVector(6.8, -8.6, 7.5));
		}
		if (Show(Cord, true))
		{
			const FTransform Flap = Left->GetRelativeTransform(); const FVector Hole = Flap.TransformPosition(FVector(-0.85, -(Tall * 0.5 - 1.05), -Board)); const FVector HoleW = GetActorTransform().TransformPosition(Hole);      // delik ön kapağın sırt köşesindedir
			if (HungAt.IsZero()) { HungAt = HoleW; HungV = FVector::ZeroVector; } const FVector V = (HoleW - HungAt) / FMath::Max(D, 0.004f), Acc = ((V - HungV) / FMath::Max(D, 0.004f)).GetClampedToMaxSize(2600.0); HungAt = HoleW; HungV = V;
			const FVector Down = (FVector(0.0, 0.0, -980.0) - Acc).GetSafeNormal(); const FVector N = GetActorTransform().InverseTransformVectorNoScale(Down);
			// sarkaç: ipin boyu 9 cm, denge yönü o anki yerçekimi ve ivme
			const FVector2D Want(FMath::Atan2(-N.X, FMath::Max(N.Y, 0.15)), FMath::Clamp(FMath::Atan2(-N.Z, FMath::Max(N.Y, 0.15)), -0.55, 0.55)); const double W2 = 980.0 / 9.0; const int32 Steps = 3; const double H9 = D / Steps;
			for (int32 k = 0; k < Steps; ++k) { SwayV += (W2 * (Want - Sway) - 3.2 * SwayV) * H9; Sway += SwayV * H9; } Sway.X = FMath::Clamp(Sway.X, -1.3, 1.3); Sway.Y = FMath::Clamp(Sway.Y, -0.7, 0.7);
			Cord->SetRelativeLocationAndRotation(Hole, FRotator(0.0, FMath::RadiansToDegrees(Sway.X), FMath::RadiansToDegrees(Sway.Y)));
		}
		for (UMaterialInstanceDynamic* M : Bits) { M->SetScalarParameterValue(TEXT("Acik"), bStrap ? 1.02f - 1.04f * FMath::Min(Free / 0.95f, 1.f) : 2.f); M->SetScalarParameterValue(TEXT("Kapali"), Roof); }
	}

	// Yapraklar: kapağın ardından sırayla kalkar, ucu geriden gelir, öbür yana yatar.
	const FVector AX = GetActorForwardVector(), AZ = GetActorUpVector();
	for (int32 i = 0; i < Leaf.Num(); ++i)
	{
		const double P = FMath::Clamp((Turned * 1.52 - 0.34 - 0.13 * i) / 0.66, 0.0, 1.0); const bool bFly = P > 0.0 && P < 1.0 && Thin.IsValidIndex(i); if (Leaf[i]->GetVisibleFlag() != bFly) { Leaf[i]->SetVisibility(bFly); } if (!bFly) { continue; }
		const double Up01 = P * P * (3.0 - 2.0 * P), Late = FMath::Clamp(P * 1.25 - 0.25, 0.0, 1.0), Tip = Late * Late * (3.0 - 2.0 * Late), A = FMath::Lerp(1.02, UE_DOUBLE_PI - 1.02, Up01), B = FMath::Lerp(-1.12, 1.12, Tip) + FMath::Sin(T * 23.0 + i * 1.7) * 0.05 * FMath::Sin(P * UE_DOUBLE_PI);
		Leaf[i]->SetRelativeLocation(FVector(0.0, 0.0, Thick * 0.10 + 0.03 * i)); UMaterialInstanceDynamic* M = Thin[i];
		M->SetScalarParameterValue(TEXT("Aci"), static_cast<float>(A)); M->SetScalarParameterValue(TEXT("Bukum"), static_cast<float>(B)); M->SetScalarParameterValue(TEXT("En"), static_cast<float>((Wide - 0.06) * Shrink)); M->SetVectorParameterValue(TEXT("EksenX"), FLinearColor(AX)); M->SetVectorParameterValue(TEXT("EksenZ"), FLinearColor(AZ)); M->SetScalarParameterValue(TEXT("Kapali"), Roof);
	}
	RoofNow = FMath::FInterpTo(RoofNow, Roof, D, 5.f);
	for (UMaterialInstanceDynamic* M : Skins) { M->SetScalarParameterValue(TEXT("Yazilan"), Line); M->SetScalarParameterValue(TEXT("Cizilen"), static_cast<float>(Marks | (Striking >= 0 ? 1 << Striking : 0))); M->SetScalarParameterValue(TEXT("CizYeni"), static_cast<float>(Striking)); M->SetScalarParameterValue(TEXT("CizPay"), Strike); M->SetScalarParameterValue(TEXT("Kapali"), RoofNow); }
}

FString AA9Notebook::Report() const
{
	FString Who; int32 L = 0, S = 0; Ask(Who, L, S); return FString::Printf(TEXT("kisi %s, giyilen %s, satir %d (yazilan %.2f), cizik %d (cizilen %d), acik %d, kalkis %.2f, kapak %.2f, cati %.0f, yer %s"), *Who, *Worn, L, Line, S, Marks, bUp ? 1 : 0, Lift, Turned, Roof, *GetActorLocation().ToCompactString());
}

static FAutoConsoleCommandWithWorldAndArgs GBook(TEXT("a9.Defter"), TEXT("Cep defteri: a9.Defter ac | kapat | kisi <ad> <satir> <cizik bitleri> | durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	AA9Notebook* N = AA9Notebook::Get(W, true); if (!N) { return; } const FString C = A.Num() ? A[0] : TEXT("durum");
	if (C == TEXT("ac")) { N->Open(); } else if (C == TEXT("kapat")) { N->Close(); } else if (C == TEXT("kisi")) { N->Force(A.Num() > 1 ? A[1] : FString(), A.Num() > 2 ? FCString::Atoi(*A[2]) : 0, A.Num() > 3 ? FCString::Atoi(*A[3]) : 0); }
	UE_LOG(LogA9Notebook, Display, TEXT("[A9] DEFTER %s"), *N->Report());
}));
