// A9HandSubsystem.cpp

#include "Player/A9HandSubsystem.h"

#include "Camera/CameraComponent.h"
#include "Cockpit/BaseCockpitSwitch.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Animation/Skeleton.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Interaction/InteractableInterface.h"
#include "Materials/MaterialInterface.h"
#include "Player/AstronautPawn.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Hand, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarHands(TEXT("a9.Eller"), 1, TEXT("Oyuncunun elleri: 0 kapalı, 1 açık"));

	FAutoConsoleCommandWithWorldAndArgs CmdTry(TEXT("a9.ElDene"), TEXT("a9.ElDene <SwitchId> [bas]"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UA9HandSubsystem* H = World && Args.Num() ? World->GetSubsystem<UA9HandSubsystem>() : nullptr) { H->Try(Args[0], Args.Num() > 1); }
	}));

	// Tools/a9_hd_mesh.py iskelet() ile aynı: eklem, uç (sağ el, cm)
	const double Rig[FA9HandRig::Bones][6] = {
		{ 0, 0, 0, 9.2, -.2, .1 },
		{ 9.3, -3.05, .25, 13.7, -3.45, .05 }, { 13.7, -3.45, .05, 16.4, -3.65, -.35 }, { 16.4, -3.65, -.35, 18.5, -3.75, -.85 },
		{ 9.7, -.95, .45, 14.6, -1.05, .25 }, { 14.6, -1.05, .25, 17.6, -1.1, -.2 }, { 17.6, -1.1, -.2, 19.9, -1.1, -.75 },
		{ 9.3, 1.15, .30, 13.8, 1.35, .10 }, { 13.8, 1.35, .10, 16.7, 1.45, -.35 }, { 16.7, 1.45, -.35, 18.9, 1.5, -.9 },
		{ 8.6, 3.05, -.05, 12.0, 3.5, -.25 }, { 12.0, 3.5, -.25, 14.2, 3.75, -.6 }, { 14.2, 3.75, -.6, 16.0, 3.9, -1.05 },
		{ 2.6, -2.5, -.9, 6.0, -5.0, -1.9 }, { 6.0, -5.0, -1.9, 9.3, -6.6, -2.4 }, { 9.3, -6.6, -2.4, 12.0, -7.6, -2.7 } };
	constexpr double PadRadius = 0.95;        // parmak ucunun yarıçapı: yüzeye merkez değil deri değer

	FQuat Basis(const FVector& X, const FVector& Z) { return FRotationMatrix::MakeFromXZ(X, Z).ToQuat(); }

	/** Elin iki yönünü (parmak yönü f, yan yön u) dünyadaki iki yöne oturtur. */
	FQuat Align(const FVector& F, const FVector& U, const FVector& WantF, const FVector& WantU) { return Basis(WantF, WantU) * Basis(F, U).Inverse(); }

	/** Parçanın kutusunun bu yöndeki en uzak noktası, merkezden cm. */
	double Reach(const UStaticMeshComponent* M, const FVector& Dir)
	{
		const FTransform T = M->GetComponentTransform();
		const FBox B = M->GetStaticMesh() ? M->GetStaticMesh()->GetBoundingBox() : FBox(FVector(-0.5), FVector(0.5));
		const FVector E = B.GetExtent() * T.GetScale3D().GetAbs();
		const FVector L = T.GetRotation().UnrotateVector(Dir);
		return FMath::Abs(L.X) * E.X + FMath::Abs(L.Y) * E.Y + FMath::Abs(L.Z) * E.Z;
	}
	FVector Middle(const UStaticMeshComponent* M)
	{
		return M->GetComponentTransform().TransformPosition(M->GetStaticMesh() ? M->GetStaticMesh()->GetBoundingBox().GetCenter() : FVector::ZeroVector);
	}
	float Ease(float Dt, float Half) { return 1.f - FMath::Exp2(-Dt / FMath::Max(Half, 0.001f)); }
}

// ---------------------------------------------------------------------------
// Pozlar ve iskelet
// ---------------------------------------------------------------------------

FA9HandPose FA9HandPose::Of(EA9Grip G)
{
	auto Make = [](std::initializer_list<float> B, float O) { FA9HandPose P; int32 i = 0; for (float X : B) { P.Bend[i++] = X; } P.Oppose = O; return P; };
	switch (G)
	{
	case EA9Grip::Ready: return Make({ 14, 18, 10,  24, 28, 14,  30, 32, 16,  34, 34, 16,  8, 14, 10 }, 5.f);
	case EA9Grip::Press: return Make({ 10, 12, 6,  62, 78, 40,  70, 82, 42,  72, 80, 40,  -8, 50, 44 }, 8.f);       // işaret parmağı uzanır, ötekiler kapanır
	case EA9Grip::Pinch: return Make({ 40, 60, 30,  56, 56, 28,  62, 64, 32,  66, 66, 32,  27, 24, 9 }, -1.f);       // kol, başparmakla işaret parmağı arasında
	case EA9Grip::Knob:  return Make({ 36, 54, 28,  59, 71, 33,  56, 60, 30,  62, 64, 32,  38, 23, 8 }, -5.f);       // üç parmak kadranın çevresinde
	case EA9Grip::Lift:  return Make({ 22, 34, 24,  60, 76, 40,  68, 80, 42,  70, 78, 40,  -8, 50, 42 }, 7.f);      // parmak ucu kapağın altına girer
	case EA9Grip::Carry: return Make({ 18, 24, 14,  22, 28, 16,  26, 30, 16,  28, 32, 16,  4, 10, 8 }, -4.f);         // kutunun yanında, parmaklar altına kıvrık
	default:             return Make({ 20, 26, 14,  26, 32, 16,  30, 34, 18,  34, 36, 18,  10, 18, 12 }, 6.f);
	}
}

void FA9HandPose::Blend(const FA9HandPose& To, float A)
{
	for (int32 i = 0; i < 15; ++i) { Bend[i] = FMath::Lerp(Bend[i], To.Bend[i], A); }
	Oppose = FMath::Lerp(Oppose, To.Oppose, A);
}

const TCHAR* FA9HandRig::BoneName(int32 I)
{
	static const TCHAR* const N[Bones] = { TEXT("El"), TEXT("Isaret1"), TEXT("Isaret2"), TEXT("Isaret3"), TEXT("Orta1"), TEXT("Orta2"), TEXT("Orta3"), TEXT("Yuzuk1"), TEXT("Yuzuk2"), TEXT("Yuzuk3"), TEXT("Serce1"), TEXT("Serce2"), TEXT("Serce3"), TEXT("Bas1"), TEXT("Bas2"), TEXT("Bas3") };
	return N[I];
}
FVector FA9HandRig::Joint(int32 I, bool bLeft) { return FVector(Rig[I][0], Rig[I][1] * (bLeft ? -1.0 : 1.0), Rig[I][2]); }
FVector FA9HandRig::Tip(int32 I, bool bLeft) { return FVector(Rig[I][3], Rig[I][4] * (bLeft ? -1.0 : 1.0), Rig[I][5]); }

void FA9HandRig::Solve(const FA9HandPose& P, bool bLeft, FTransform (&Out)[Bones])
{
	Out[0] = FTransform::Identity;
	const double Side = bLeft ? -1.0 : 1.0;
	for (int32 i = 1; i < Bones; ++i)
	{
		const bool bThumb = i >= 13, bRoot = (i - 1) % 3 == 0;
		const FVector J = Joint(i, bLeft), D = (Tip(i, bLeft) - J).GetSafeNormal();
		const FVector Palm = bThumb ? FVector(-0.2, 0.55 * Side, -0.8).GetSafeNormal() : FVector(0, 0, -1);
		FQuat Turn(FVector::CrossProduct(D, Palm).GetSafeNormal(), FMath::DegreesToRadians(static_cast<double>(P.Bend[i - 1])));
		// Başparmak önce bilek çevresinde avucun altına döner (karşıya gelme), sonra bükülür.
		if (bThumb && bRoot) { Turn = FQuat(FVector(1, 0, 0), FMath::DegreesToRadians(static_cast<double>(P.Oppose) * Side)) * Turn; }
		const FTransform Local(Turn, J - Turn.RotateVector(J));      // eklem çevresinde dönüş, duruş uzayında
		Out[i] = Local * Out[bRoot ? 0 : i - 1];
	}
}

bool UA9HandSubsystem::SelfTest(FString& Out)
{
	// Eklemler parçayı uzatmaz; uçlar doğru yere gelir; sol el sağ elin aynasıdır; tutuşlarda parmaklar buluşur.
	bool bOk = true;
	double Worst = 0.0, Mirror = 0.0, Pinch = 0.0, Knob = 0.0, Press = 0.0;
	for (int32 g = 0; g < static_cast<int32>(EA9Grip::Count); ++g)
	{
		FTransform R[FA9HandRig::Bones], L[FA9HandRig::Bones];
		const FA9HandPose P = FA9HandPose::Of(static_cast<EA9Grip>(g));
		FA9HandRig::Solve(P, false, R); FA9HandRig::Solve(P, true, L);
		for (int32 i = 1; i < FA9HandRig::Bones; ++i)
		{
			const FVector A = R[i].TransformPosition(FA9HandRig::Joint(i, false)), B = R[i].TransformPosition(FA9HandRig::Tip(i, false));
			Worst = FMath::Max(Worst, FMath::Abs(FVector::Dist(A, B) - FVector::Dist(FA9HandRig::Joint(i, false), FA9HandRig::Tip(i, false))));
			if ((i - 1) % 3) { Worst = FMath::Max(Worst, FVector::Dist(A, R[i - 1].TransformPosition(FA9HandRig::Tip(i - 1, false)))); }
			const FVector C = L[i].TransformPosition(FA9HandRig::Tip(i, true));
			Mirror = FMath::Max(Mirror, FVector::Dist(C, FVector(B.X, -B.Y, B.Z)));
		}
		const FVector I = R[3].TransformPosition(FA9HandRig::Tip(3, false)), M = R[6].TransformPosition(FA9HandRig::Tip(6, false)), T = R[15].TransformPosition(FA9HandRig::Tip(15, false));
		if (static_cast<EA9Grip>(g) == EA9Grip::Pinch) { Pinch = FVector::Dist(I, T); }
		if (static_cast<EA9Grip>(g) == EA9Grip::Knob) { Knob = FMath::Min(FVector::Dist(I, T), FVector::Dist(M, T)); }
		if (static_cast<EA9Grip>(g) == EA9Grip::Press) { Press = I.X - FMath::Max(M.X, T.X); }
	}
	bOk = Worst < 0.01 && Mirror < 0.01 && Pinch > 1.5 && Pinch < 3.0 && Knob > 2.5 && Knob < 5.0 && Press > 4.0;
	Out = FString::Printf(TEXT("kemik hatası %.3f, ayna %.3f cm | tutuşta uçlar arası %.1f, kadranda %.1f, basışta parmak %.1f cm önde"), Worst, Mirror, Pinch, Knob, Press);
	return bOk;
}

// ---------------------------------------------------------------------------
// Alt sistem
// ---------------------------------------------------------------------------

bool UA9HandSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9HandSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9HandSubsystem, STATGROUP_Tickables); }

bool UA9HandSubsystem::Build(APawn* Body, UCameraComponent* View, bool bOuter)
{
	Owner = Body;
	for (TObjectPtr<UPoseableMeshComponent>& Old : Meshes) { if (Old) { Old->DestroyComponent(); Old = nullptr; } }
	for (int32 s = 0; s < 2; ++s)
	{
		const FString N = FString::Printf(TEXT("SK_HD_%s_%s"), bOuter ? TEXT("Dis") : TEXT("Ic"), s ? TEXT("Sol") : TEXT("Sag"));
		USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Hands/Meshes/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M || !M->GetSkeleton()) { bFailed = true; UE_LOG(LogA9Hand, Warning, TEXT("[A9] El modeli yok: %s"), *N); return false; }
		UPoseableMeshComponent* C = NewObject<UPoseableMeshComponent>(Body);
		C->SetupAttachment(View);
		C->SetSkinnedAssetAndUpdate(M);
		if (UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, bOuter ? TEXT("/Game/Aether9/Hands/Materials/M_HD_Dis.M_HD_Dis") : TEXT("/Game/Aether9/Hands/Materials/M_HD_Ic.M_HD_Ic"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { C->SetMaterial(0, Mat); }
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(false);
		C->bReceivesDecals = false;
		C->SetMobility(EComponentMobility::Movable);
		C->SetBoundsScale(1.5f);
		C->SetVisibility(false);
		C->RegisterComponent();
		Meshes[s] = C;
		double Off = 0.0;
		for (int32 i = 0; i < FA9HandRig::Bones; ++i)
		{
			// Kök kemik bu modellerde yok (aktarım onu bileşene katlar); aranırsa her açılışta uyarı yazılır.
			if (C->GetBoneIndex(FA9HandRig::BoneName(i)) == INDEX_NONE) { RefPose[s][i] = FTransform::Identity; if (i) { UE_LOG(LogA9Hand, Error, TEXT("[A9] EKSIK KEMIK: %s %s"), *N, FA9HandRig::BoneName(i)); } continue; }
			RefPose[s][i] = C->GetBoneTransformByName(FA9HandRig::BoneName(i), EBoneSpaces::ComponentSpace);
			Off = FMath::Max(Off, FVector::Dist(RefPose[s][i].GetLocation(), FA9HandRig::Joint(i, s == 1)));
		}
		UE_LOG(LogA9Hand, Display, TEXT("[A9] El %s: iskelet farkı en çok %.2f cm"), *N, Off);
		Hands[s] = FHand();
	}
	return true;
}

void UA9HandSubsystem::Try(const FString& SwitchId, bool bPress)
{
	if (AA9SurfaceAstronaut* Walker = Cast<AA9SurfaceAstronaut>(Owner.Get())) { if (SwitchId == TEXT("tasi")) { Walker->TestHands(true); } else if (SwitchId == TEXT("uzan")) { Walker->TestHands(false); } else { Walker->FacePitch(FCString::Atof(*SwitchId)); } return; }      // yüzeyde: a9.ElDene -40 = aşağı bak
	for (TActorIterator<ABaseCockpitSwitch> It(GetWorld()); It; ++It)
	{
		if (It->GetSwitchId() == FName(*SwitchId))
		{
			TryAt = *It; TryIn = 0.9f; bTryPress = bPress;
			if (AAstronautPawn* Pilot = Cast<AAstronautPawn>(Owner.Get())) { Pilot->SetPanelLocked(true); }
			return;
		}
	}
	UE_LOG(LogA9Hand, Warning, TEXT("[A9] ElDene: %s yok"), *SwitchId);
}

void UA9HandSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	const APlayerController* PC = World && World->HasBegunPlay() ? World->GetFirstPlayerController() : nullptr;
	if (!PC || bFailed) { return; }
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	if (AA9SurfaceAstronaut* Walker = Cast<AA9SurfaceAstronaut>(PC->GetViewTarget()))      // yürüyüşçü sahiplenilmez, görüş hedefidir
	{
		if ((!Meshes[0] || Owner.Get() != Walker) && !Build(Walker, Walker->GetEye(), true)) { return; }
		const float Dt = FMath::Min(DeltaTime, 0.05f);
		Clock += Dt;
		const bool bSee = CVarHands.GetValueOnGameThread() != 0 && Walker->IsActive() && !Walker->IsDriving() && !(Menu && Menu->IsMenuOpen()) && PC->GetViewTarget() == Walker;
		for (int32 s = 0; s < 2; ++s)
		{
			Walk(s, Walker, Dt);
			const bool bShow = bSee && Hands[s].Shown > 0.5f;
			if (Meshes[s]->IsVisible() != bShow) { Meshes[s]->SetVisibility(bShow); }
			if (bShow) { Apply(s); }
		}
		return;
	}
	AAstronautPawn* Pilot = Cast<AAstronautPawn>(PC->GetPawn());
	if (!Pilot || !Pilot->GetViewCamera()) { return; }
	if ((!Meshes[0] || Owner.Get() != Pilot) && !Build(Pilot, Pilot->GetViewCamera(), false)) { return; }
	const bool bSee = CVarHands.GetValueOnGameThread() != 0 && !Pilot->IsMenuLookActive() && !(Menu && Menu->IsMenuOpen()) && PC->GetViewTarget() == Pilot;
	const float Dt = FMath::Min(DeltaTime, 0.05f);
	Clock += Dt;

	if (TryRelease > 0.f && (TryRelease -= Dt) <= 0.f && TryAt.IsValid()) { IInteractableInterface::Execute_OnInteractReleased(TryAt.Get(), Pilot); }
	if (TryAt.IsValid())
	{
		Pilot->AimHeadAt(Middle(TryAt->GetMovingMesh()));
		if (TryIn > 0.f)
		{
			TryIn -= Dt;
			if (TryIn <= 0.f)
			{
				AActor* At = Pilot->GetFocusedInteractable();
				UE_LOG(LogA9Hand, Display, TEXT("[A9] ElDene %s: odakta %s, bas %d"), *TryAt->GetSwitchId().ToString(), At ? *At->GetName() : TEXT("yok"), bTryPress ? 1 : 0);
				if (bTryPress) { IInteractableInterface::Execute_OnInteractPressed(TryAt.Get(), Pilot); TryRelease = 0.18f; }
			}
		}
	}

	const bool bPanel = bSee && Pilot->GetControlMode() == EAstronautControlMode::Panel;
	ABaseCockpitSwitch* Focus = bPanel ? Cast<ABaseCockpitSwitch>(TryAt.IsValid() ? TryAt.Get() : Pilot->GetFocusedInteractable()) : nullptr;
	int32 Side = -1;
	if (Focus && Focus->GetMovingMesh() && Focus->GetMovingMesh()->GetStaticMesh())
	{
		// Parça hangi yandaysa o el uzanır; ortadakini, zaten orada olan el ya da sağ el alır.
		const double Y = Pilot->GetActorTransform().InverseTransformPosition(Middle(Focus->GetMovingMesh())).Y;
		Side = Hands[1].Target.Get() == Focus ? (Y > 12.0 ? 0 : 1) : (Y < -14.0 ? 1 : 0);
	}
	for (int32 s = 0; s < 2; ++s)
	{
		Drive(s, Pilot, s == Side ? Focus : nullptr, Dt);
		const bool bShow = bSee && Hands[s].Shown > 0.01f;
		if (Meshes[s]->IsVisible() != bShow) { Meshes[s]->SetVisibility(bShow); }
		if (bShow) { Apply(s); }
	}
}

void UA9HandSubsystem::Drive(int32 Side, AAstronautPawn* Pilot, ABaseCockpitSwitch* Want, float Dt)
{
	FHand& H = Hands[Side];
	const bool bLeft = Side == 1;
	const double S = bLeft ? -1.0 : 1.0;
	const FTransform Cam = Pilot->GetViewCamera()->GetComponentTransform();
	auto In = [&Cam](const FVector& V) { return Cam.InverseTransformVectorNoScale(V).GetSafeNormal(); };

	if (Want != H.Target.Get())
	{
		H.Target = Want; H.Touch = H.Hold = H.Use = 0.f;
		H.LastValue = H.KnobFrom = Want ? Want->GetVisualValue() : 0.f;
	}

	// Bekleme yeri kadrajın altındadır; el yalnız kullanırken yukarı uzanır (sahibin kararı, 23.12.2026).
	H.Use -= Dt;
	FTransform Goal(Basis(FVector(0.90, -0.24 * S, 0.34).GetSafeNormal(), FVector(-0.32, -0.20 * S, 0.92).GetSafeNormal()), FVector(27.0, 19.0 * S, -31.0));
	const FVector Wait = Goal.GetLocation();
	EA9Grip Grip = EA9Grip::Ready;
	float Half = 0.085f;

	if (Want)
	{
		const UStaticMeshComponent* M = Want->GetMovingMesh();
		const UStaticMeshComponent* G = Want->GetGuardMesh();
		const float Value = Want->GetVisualValue();
		const bool bMoves = FMath::Abs(Value - H.LastValue) > 0.0005f || Want->IsGuardMoving();
		H.LastValue = Value;
		const bool bButton = Want->GetSwitchType() == ECockpitSwitchType::PushButton, bDial = Want->GetSwitchType() == ECockpitSwitchType::RotaryDial;
		if (bMoves || (bButton && FMath::Abs(Value - Want->GetRestValue()) > 0.02f)) { H.Hold = bDial ? 0.6f : 0.35f; H.Use = bDial ? 1.3f : 0.95f; }
		H.Hold -= Dt;
		H.Touch = FMath::FInterpConstantTo(H.Touch, H.Hold > 0.f ? 1.f : 0.f, Dt, H.Hold > 0.f ? 14.f : 4.5f);

		const FVector Axis = In(Want->GetMotionAxisWorld()), Pivot = Cam.InverseTransformPosition(M->GetComponentLocation()), Mid = Cam.InverseTransformPosition(Middle(M));
		const FVector Elbow(4.0, 27.0 * S, -46.0);          // el aşağıdan ve yandan gelir: bilek parçayı ve göstergeyi örtmez
		FVector Into, At, Up(0.0, -0.30 * S, 0.95);         // parçaya giriş yönü, değme noktası, elin sırtı
		const bool bLift = G && G->GetStaticMesh() && (!Want->IsGuardOpen() || Want->IsGuardMoving());
		if (bLift)
		{
			const FVector Hinge = Cam.InverseTransformPosition(G->GetComponentLocation()), C = Cam.InverseTransformPosition(Middle(G));
			const FVector Out = (C - Hinge).GetSafeNormal(UE_SMALL_NUMBER, FVector(-1, 0, 0));
			At = C + Out * Reach(G, Cam.TransformVectorNoScale(Out));
			Into = FVector(1, 0, 0);
			Grip = EA9Grip::Lift;
		}
		else if (bButton)
		{
			Into = Axis;
			At = Mid - Into * Reach(M, Cam.TransformVectorNoScale(Into));
			Grip = EA9Grip::Press;
		}
		else if (bDial)
		{
			Into = Axis.X >= 0.0 ? Axis : -Axis;
			At = Mid - Into * (Reach(M, Cam.TransformVectorNoScale(Into)) - 0.5);
			Grip = EA9Grip::Knob;
			// El kadranla döner; bileğin sınırında bırakıp yeniden tutar.
			float Turn = Value - H.KnobFrom;
			if (FMath::Abs(Turn) > 55.f) { H.KnobFrom = Value; Turn = 0.f; H.Touch = 0.35f; }
			Up = FQuat(Axis, FMath::DegreesToRadians(static_cast<double>(Turn))).RotateVector(Up);
		}
		else
		{
			FVector Lever = (Mid - Pivot).GetSafeNormal(UE_SMALL_NUMBER, FVector(-1, 0, 0));
			if (Lever.X > 0.2) { Lever = -Lever; }
			Into = -Lever;
			At = Mid + Lever * (Reach(M, Cam.TransformVectorNoScale(Lever)) - 0.35);
			FVector Swing = FVector::CrossProduct(Axis, Lever).GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector);
			Up = Swing.Z < 0.0 ? -Swing : Swing;            // başparmak altta, işaret parmağı üstte: kol ikisinin arasında
			Grip = EA9Grip::Pinch;
		}
		// Bilek kolun geldiği yöne yaklaşır: el panele dik durmaz.
		const FVector Arm = (At - Elbow).GetSafeNormal();
		const FVector F = (Into * (Grip == EA9Grip::Pinch ? 0.30 : 0.42) + Arm * 0.85).GetSafeNormal();

		FTransform B[FA9HandRig::Bones];
		FA9HandRig::Solve(FA9HandPose::Of(Grip), bLeft, B);
		const FVector I0 = B[3].TransformPosition(FA9HandRig::Joint(3, bLeft)), I = B[3].TransformPosition(FA9HandRig::Tip(3, bLeft)), T = B[15].TransformPosition(FA9HandRig::Tip(15, bLeft));
		FQuat Q;
		FVector Point;        // elde, parçaya oturan nokta
		if (Grip == EA9Grip::Pinch) { Q = Align(FVector(1, 0, 0), I - T, F, Up); Point = (I + T) * 0.5; }
		else if (Grip == EA9Grip::Knob) { Q = Align(FVector(1, 0, 0), FVector(0, 0, 1), F, Up); Point = (I + T) * 0.5; }
		else { Q = Align((I - I0).GetSafeNormal(), FVector(0, 0, 1), (Into * 0.8 + F * 0.4).GetSafeNormal(), Up); Point = I; At -= Into * PadRadius; }
		if (Grip == EA9Grip::Lift) { At -= FVector(0, 0, 0.6); }
		const float Near = FMath::SmoothStep(0.f, 1.f, H.Touch);
		At -= Into * FMath::Lerp(2.6, 0.0, static_cast<double>(Near));
		if (H.Use > 0.f)
		{
			Goal = FTransform(Q, At - Q.RotateVector(Point));
			Half = FMath::Lerp(0.05f, 0.022f, Near);
		}
	}

	Settle(H, Goal, Grip, Half, Dt);
	H.Shown = H.Use > 0.f || FVector::Dist(H.At.GetLocation(), Wait) > 1.5 ? 1.f : 0.f;
}

void UA9HandSubsystem::Settle(FHand& H, const FTransform& Goal, EA9Grip Grip, float Half, float Dt)
{
	if (!H.bPlaced) { H.bPlaced = true; H.At = Goal; H.Pose = FA9HandPose::Of(Grip); }
	const float A = Ease(Dt, Half);
	H.At.SetLocation(FMath::Lerp(H.At.GetLocation(), Goal.GetLocation(), static_cast<double>(A)));
	H.At.SetRotation(FQuat::Slerp(H.At.GetRotation(), Goal.GetRotation(), Ease(Dt, FMath::Max(Half, 0.03f))).GetNormalized());
	H.Pose.Blend(FA9HandPose::Of(Grip), Ease(Dt, 0.055f));
	H.Grip = Grip;
}

void UA9HandSubsystem::Walk(int32 Side, AA9SurfaceAstronaut* Walker, float Dt)
{
	FHand& H = Hands[Side];
	const double S = Side == 1 ? -1.0 : 1.0;
	const FTransform Cam = Walker->GetEye()->GetComponentTransform();
	const FTransform Suit(FRotator(0.0, Walker->LookYawDeg(), 0.0), Cam.GetLocation());      // giysi başla birlikte eğilmez
	const float Speed = static_cast<float>(Walker->GetVelocity().Size2D());
	const double Swing = FMath::Sin(Clock * 3.4) * FMath::Min(Speed / 170.f, 1.f) * S;
	// Eller yalnız yük taşırken ya da bir şey kullanırken görünür (sahibin kararı, 23.12.2026).
	const FVector Wait(34.0, 25.0 * S, -72.0);
	FVector P = Wait + FVector(3.0 * Swing, 0.0, 0.0);
	bool bWork = false;
	FQuat Q = Basis(FVector(0.86, -0.34 * S, -0.10 + 0.10 * Swing).GetSafeNormal(), FVector(0.05, 0.42 * S, 0.90).GetSafeNormal());
	EA9Grip Grip = EA9Grip::Rest;
	float Half = 0.03f;
	if (const UStaticMeshComponent* Load = Walker->GetLoad())
	{
		const FVector C = Suit.InverseTransformPosition(Middle(Load));
		const double Wide = Reach(Load, Suit.TransformVectorNoScale(FVector(0, 1, 0))), Tall = Reach(Load, Suit.TransformVectorNoScale(FVector(0, 0, 1)));
		Q = Basis(FVector(0.93, 0.0, -0.36).GetSafeNormal(), FVector(0.0, S, 0.05).GetSafeNormal());      // avuç yüke, el sırtı dışa
		P = C + FVector(0.0, (Wide + 1.9) * S, Tall * 0.2) - Q.RotateVector(FVector(6.5, 0.0, 0.0));
		Grip = EA9Grip::Carry;
		bWork = true;
		Half = 0.03f;
	}
	else if (const double Since = Walker->GetWorld()->GetTimeSeconds() - Walker->GetUsedAt(); Side == 0 && Since < 0.75)
	{
		const double Out = FMath::Sin(FMath::Clamp(Since / 0.75, 0.0, 1.0) * UE_DOUBLE_PI);
		P = FMath::Lerp(P, FVector(46.0, 13.0, -27.0), Out);
		Q = FQuat::Slerp(Q, Basis(FVector(0.80, -0.32, 0.46).GetSafeNormal(), FVector(-0.45, 0.10, 0.88).GetSafeNormal()), Out);
		Grip = EA9Grip::Press;
		bWork = true;
		Half = 0.04f;
	}
	const FTransform World = FTransform(Q, P) * Suit;
	Settle(H, World.GetRelativeTransform(Cam), Grip, Half, Dt);
	H.Shown = bWork || FVector::Dist(H.At.GetLocation(), Cam.InverseTransformPosition(Suit.TransformPosition(Wait))) > 6.0 ? 1.f : 0.f;
}

void UA9HandSubsystem::Apply(int32 Side)
{
	UPoseableMeshComponent* C = Meshes[Side];
	FTransform D[FA9HandRig::Bones];
	FA9HandRig::Solve(Hands[Side].Pose, Side == 1, D);
	C->SetRelativeTransform(Hands[Side].At);
	for (int32 i = 1; i < FA9HandRig::Bones; ++i) { C->SetBoneTransformByName(FA9HandRig::BoneName(i), RefPose[Side][i] * D[i], EBoneSpaces::ComponentSpace); }
}
