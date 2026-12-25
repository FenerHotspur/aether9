// A9ItvOrbit.cpp

#include "Itv/A9ItvOrbit.h"
#include "Player/AstronautPawn.h"
#include "Gamepad/A9PadGuide.h"
#include "Health/A9GymRoom.h"

#include "Blueprint/UserWidget.h"
#include "Camera/CameraActor.h"
#include "Components/AudioComponent.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Crew/A9CrewBody.h"
#include "Crew/A9CrewGrowth.h"
#include "Defense/A9HeliosDesk.h"
#include "Operations/A9Calendar.h"
#include "Operations/A9Operations.h"
#include "Sound/SoundWave.h"
#include "UI/A9Tablet.h"
#include "Save/A9SaveStore.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/MeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Living/A9LunarMemory.h"
#include "Misc/Paths.h"
#include "Moonbase/A9BaseSim.h"
#include "Moonbase/A9BaseSite.h"
#include "Sound/SoundBase.h"
#include "Talk/A9ShipTalk.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Itv, Log, All);

namespace
{
	constexpr double High = 6.0e6;              // cm: sahnenin haritadan yüksekliği
	constexpr double MoonAway = 3.0e6;          // cm: Ay küresinin merkezi kameranın bu kadar altında
	constexpr double MoonKm = 1737.4, OrbitKm = 110.0;
	constexpr double EyeSpeed = 0.35;           // bakım aracı, m/s2
	FString Asset(const FString& Path) { return Path + TEXT(".") + FPaths::GetBaseFilename(Path); }
	/** X çevresinde dönüş (derece), model betiğindeki (sağ elli) yönle aynı; Unreal'da Y ters. */
	FQuat Roll(double Deg) { return FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-Deg)); }
	constexpr double RoomX = -480.0;            // cm: odanın sıfırı geminin burnuna göre
	double HullEnd(const FA9BaseRecord& B) { return B.Itv.Joined > 0 ? A9Yard::Piece()[FMath::Min(B.Itv.Joined, A9Yard::Pieces) - 1].Back : 0.0; }
}

AA9ItvOrbit::AA9ItvOrbit()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	Root->SetMobility(EComponentMobility::Movable);
	Helios = CreateDefaultSubobject<UA9HeliosDesk>(TEXT("Helios"));
}

UStaticMeshComponent* AA9ItvOrbit::Put(const TCHAR* Name, USceneComponent* To, const FTransform& T)
{
	const FString Path = Name[0] == TEXT('/') ? FString(Name) : FString(TEXT("/Game/Aether9/Itv/Meshes/SM_ITV_")) + Name;
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Asset(Path), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Itv, Error, TEXT("[A9] EKSIK MODEL: %s"), *Path); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(To);
	C->SetRelativeTransform(T);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->bReceivesDecals = false;
	C->RegisterComponent();
	return C;
}

UInstancedStaticMeshComponent* AA9ItvOrbit::Many(const TCHAR* Name, USceneComponent* To, const TArray<FTransform>& T)
{
	const FString Path = FString(TEXT("/Game/Aether9/Itv/Meshes/SM_ITV_")) + Name;
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Asset(Path), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Itv, Error, TEXT("[A9] EKSIK MODEL: %s"), *Path); }
	UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(To);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->bReceivesDecals = false;
	C->RegisterComponent();
	C->AddInstances(T, false);
	return C;
}

USceneComponent* AA9ItvOrbit::Part(int32 I)
{
	if (Parts.Num() < A9Yard::Pieces) { Parts.SetNum(A9Yard::Pieces); }
	if (Parts[I]) { return Parts[I]; }
	USceneComponent* S = NewObject<USceneComponent>(this);
	S->SetMobility(EComponentMobility::Movable);
	S->SetupAttachment(Root);
	S->RegisterComponent();
	Parts[I] = S;
	auto At = [](double AtX, double AtY, double AtZ, const FQuat& Q = FQuat::Identity) { return FTransform(Q, FVector(AtX, -AtY, AtZ) * 100.0); };
	switch (I)
	{
	case 0: Put(TEXT("1_Komuta"), S); break;
	case 1: Put(TEXT("2_Yasam"), S); break;
	case 2: Put(TEXT("3_Lab"), S); break;
	case 3: Put(TEXT("4_Kilit"), S); Put(TEXT("4_Kol"), S); break;
	case 4: Put(TEXT("5_Kimya"), S); break;
	case 5:
	{
		TArray<FTransform> Bay, Tank, Hall, Ion;
		for (int32 i = 0; i < 11; ++i) { Bay.Add(At(-57.0 - i * 5.0, 0, 0)); }
		for (int32 i = 0; i < 4; ++i)
		{
			const double A = 45.0 + i * 90.0, C = FMath::Cos(FMath::DegreesToRadians(A)), Sn = FMath::Sin(FMath::DegreesToRadians(A));
			for (const double AtX : { -59.5, -64.0 }) { Tank.Add(At(AtX, 3.55 * C, 3.55 * Sn, Roll(A - 90.0))); }
		}
		for (const double Side : { 1.0, -1.0 })
		{
			const FQuat Q = Roll(Side > 0.0 ? 0.0 : 180.0);
			Put(TEXT("6_Kol"), S, At(-69.0, 0, 0, Q));
			for (int32 i = 0; i < 5; ++i) { for (const double Z : { -0.6, 0.6 }) { Hall.Add(At(-69.3, Side * (11.5 + i * 0.70), Side * Z, Q)); } }
		}
		Many(TEXT("6_Kafes"), S, Bay);
		Many(TEXT("6_Ksenon"), S, Tank);
		Many(TEXT("6_Itici"), S, Hall);
		Glow = Many(TEXT("6_Isi"), S, Hall);
		Glow->SetCastShadow(false);
		break;
	}
	case 6:
	{
		Put(TEXT("7_Uretec"), S);
		TArray<FTransform> Fan;
		static const TPair<double, int32> Wing[] = { { -107.0, 3 }, { -97.0, 5 }, { -87.0, 7 }, { -77.0, 8 }, { -67.0, 9 } };
		for (const TPair<double, int32>& W : Wing) { for (const double Side : { 1.0, -1.0 }) { for (int32 i = 0; i < W.Value; ++i) { Fan.Add(At(W.Key, 0, Side * (2.6 + i * 2.5), Roll(Side > 0.0 ? 0.0 : 180.0))); } } }
		Panels = Many(TEXT("7_Panel"), S, Fan);
		break;
	}
	default: Put(TEXT("8_Reaktor"), S); break;
	}
	return S;
}

void AA9ItvOrbit::ShowParts()
{
	const FA9ItvRecord& R = A9LunarMemory::Get().Base.Itv;
	const bool bWaits = R.Joined < A9Yard::Pieces && (R.Step == static_cast<uint8>(A9Yard::EStep::Waiting) || R.Step == static_cast<uint8>(A9Yard::EStep::Arm));
	for (int32 i = 0; i < A9Yard::Pieces; ++i)
	{
		const bool bOn = i < R.Joined || (i == R.Joined && bWaits);
		if (!bOn && (Parts.Num() <= i || !Parts[i])) { continue; }
		USceneComponent* S = Part(i);
		S->SetVisibility(bOn && !bInside, true);
		// Ay yörüngesinde ilk parça zaten gemidir; bekleyen parça arkada, aynı hızla uçar.
		FVector Off = FVector::ZeroVector;
		if (bOn && i == R.Joined && i > 0) { Off = bJoining ? J.P : (R.Step == static_cast<uint8>(A9Yard::EStep::Arm) ? FVector(-2.0, 0, 0) : FVector(-26.0, 1.9, -1.2)); }
		S->SetRelativeLocation(Off * 100.0);
	}
	if (Panels) { Panels->SetVisibility(!bInside && (R.Tests & 4) != 0 && R.Joined > 6); }
	if (Glow) { Glow->SetVisibility(!bInside && R.Test == 5); }
}

bool AA9ItvOrbit::Begin(AA9BaseSite* InSite, bool bJoin)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	const bool bWaits = B.Itv.Step == static_cast<uint8>(A9Yard::EStep::Waiting);
	if (!PC || bOpen || (B.Itv.Joined == 0 && !bWaits)) { return false; }
	Site = InSite;
	bOpen = true;
	bJoining = bJoin && bWaits && B.Itv.Joined < A9Yard::Pieces;
	if (bJoining && B.Itv.Joined == 0)
	{
		// İlk parçanın birleşeceği bir şey yok: gemi onunla başlar.
		TArray<FString> News;
		A9Yard::Join(B, 0.f, News);
		bJoining = false;
		A9LunarMemory::Save();
	}
	J = A9Yard::FJoin();
	bTarget = bJoining;
	Params = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Aether9/EarthReturn/Data/MPC_EarthReturn.MPC_EarthReturn"));
	double Best = -1.0;
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
	{
		const ULightComponent* L = It->GetLightComponent();
		if (L && L->IsVisible() && L->Intensity > Best) { Best = L->Intensity; SunL = -L->GetForwardVector(); }
	}
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		AActor* A = *It;
		if (!A || A == this || A->IsHidden() || !A->FindComponentByClass<UMeshComponent>()) { continue; }
		A->SetActorHiddenInGame(true);
		Hidden.Add(A);
	}
	// Güneş bakım aracının tarafından ve biraz arkadan gelir: yan yüz okunur, yanaşma kamerasının gördüğü arka yüz de aydınlıktır.
	SetActorLocationAndRotation(FVector(InSite ? InSite->GetActorLocation().X : 0.0, InSite ? InSite->GetActorLocation().Y : 0.0, High), FRotator(0.0, SunL.Rotation().Yaw - 118.0, 0.0));
	EarthL = GetActorRotation().RotateVector(FRotator(-9.0, -152.0, 0.0).Vector());
	Dome = Put(TEXT("/Engine/BasicShapes/Sphere"), Root);
	Moon = Put(TEXT("/Game/_Project/Orbit/SM_A9_Ay_Kure"), Root);
	for (UStaticMeshComponent* C : { Dome.Get(), Moon.Get() }) { C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true); C->SetCastShadow(false); }
	Dome->SetWorldScale3D(FVector(80000.0));
	Dome->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthReturn/Materials/Master/M_ER_AtmosphereDome.M_ER_AtmosphereDome")));
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/_Project/Orbit/M_A9_Ay_Yorunge.M_A9_Ay_Yorunge"))) { MoonMID = UMaterialInstanceDynamic::Create(M, this); Moon->SetMaterial(0, MoonMID); }
	ShowParts();
	if (bJoining)
	{
		// Yanaşma hedefi: koyu levhanın önünde duran beyaz haç; ortalanmamışsa haç levhadan kayar.
		const double End0 = HullEnd(B);
		auto Bar = [&](const FVector& At, const FVector& Size, const TCHAR* Mat) { UStaticMeshComponent* M = Put(TEXT("/Engine/BasicShapes/Cube"), Root, FTransform(FQuat::Identity, At * 100.0, Size)); M->SetCastShadow(false); M->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, *Asset(FString(TEXT("/Game/Aether9/Station/Materials/")) + Mat))); Target.Add(M); };
		Bar(FVector(End0 - 0.03, 0, 0), FVector(0.02, 0.9, 0.9), TEXT("M_IS_Koyu"));
		Bar(FVector(End0 - 0.22, 0, 0), FVector(0.02, 0.6, 0.05), TEXT("M_IS_DisBeyaz"));
		Bar(FVector(End0 - 0.22, 0, 0), FVector(0.02, 0.05, 0.6), TEXT("M_IS_DisBeyaz"));
	}

	Eye = GetWorld()->SpawnActor<ACameraActor>();
	UCameraComponent* C = Eye->GetCameraComponent();
	C->bConstrainAspectRatio = false;
	C->SetFieldOfView(58.f);
	if (const AActor* W = PC->GetViewTarget()) { if (const UCameraComponent* Old = W->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Old->PostProcessSettings; } }
	FPostProcessSettings& PP = C->PostProcessSettings;
	PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = true;
	PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = 14.2f;
	PP.AutoExposureBias = 0.f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	PP.bOverride_VignetteIntensity = true; PP.VignetteIntensity = 0.22f;
	const double End = HullEnd(B);
	PodP = bJoining ? FVector(End - 7.0, 17.0, 6.5) : FVector(14.0, 21.0 + FMath::Abs(End) * 0.10, 9.0);
	const FRotator To = (FVector(bJoining ? End - 6.0 : End * 0.42, 0, 0) - PodP).Rotation();
	Yaw = static_cast<float>(To.Yaw); Pitch = static_cast<float>(To.Pitch);
	Before = PC->GetViewTarget();
	Eye->Tags.AddUnique(AAstronautPawn::AwayTag);
	Eye->Tags.AddUnique(TEXT("A9ViewTusu"));      // burada View ve Tab sahnenindir, tablet açmaz
	PC->SetViewTargetWithBlend(Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black); }
	Note = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
	if (Note) { Note->SetVisibility(ESlateVisibility::HitTestInvisible); Note->AddToViewport(9); }
	if (bJoining) { Say(FString::Printf(TEXT("%s: bring it to the ship"), A9Yard::Piece()[B.Itv.Joined].Name), TEXT("W / S: closer, slower      A / D, Space / C: sideways      V: docking camera      Q: Leave"), 12.f); }
	else { Say(FString::Printf(TEXT("ITV-01, %.0f tonnes, lunar orbit"), A9Yard::Tonnes(B)), CanBoard() ? TEXT("W A S D, Space / C: move      X: stop      E: Go aboard      Q: Leave") : TEXT("W A S D, Space / C: move      Mouse: look      X: stop      Q: Leave"), 10.f); }
	Sky();
	UE_LOG(LogA9Itv, Display, TEXT("[A9] ITV sahnesi açıldı: %d parça, birleştirme %d, gizlenen %d"), B.Itv.Joined, bJoining, Hidden.Num());
	return true;
}

void AA9ItvOrbit::Leave()
{
	if (!bOpen) { return; }
	Helios->Close();
	bOpen = false;
	for (const TWeakObjectPtr<AActor>& W : Hidden) { if (AActor* A = W.Get()) { A->SetActorHiddenInGame(false); } }
	Hidden.Reset();
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.6f, FLinearColor::Black); }
	}
	if (Note) { Note->RemoveFromParent(); Note = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	A9LunarMemory::Save();
	Destroy();
}

void AA9ItvOrbit::EndPlay(const EEndPlayReason::Type Reason)
{
	if (TapeSound) { TapeSound->Stop(); }
	if (Note) { Note->RemoveFromParent(); Note = nullptr; }
	Super::EndPlay(Reason);
}

void AA9ItvOrbit::Say(const FString& A, const FString& Second, float Seconds) { Head = A; Line = Second; NoteLeft = Seconds; }

void AA9ItvOrbit::Sound(const TCHAR* Path, float Volume, float InPitch) const
{
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *Asset(Path), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, InPitch); }
}

void AA9ItvOrbit::Stay(FVector& P, FVector& V) const
{
	// Bakım aracı gövdeye, radyatörlere ve bekleyen parçaya girmez.
	const FA9ItvRecord& R = A9LunarMemory::Get().Base.Itv;
	const double End = HullEnd(A9LunarMemory::Get().Base);
	const double Near = 9.5, Ax = FMath::Clamp(P.X, End - (R.Step >= 2 && R.Joined < A9Yard::Pieces ? 60.0 : 0.0), 0.0);
	const FVector D = P - FVector(Ax, 0, 0);
	const double L = D.Size();
	if (L < Near) { const FVector N = L > 0.01 ? D / L : FVector::UpVector; P = FVector(Ax, 0, 0) + N * Near; V -= N * FMath::Min(0.0, FVector::DotProduct(V, N)); }
	if ((R.Tests & 4) && P.X < -60.0 && P.X > -114.0 && FMath::Abs(P.Z) < 27.0 && FMath::Abs(P.Y) < 4.0) { P.Y = P.Y < 0.0 ? -4.0 : 4.0; V.Y = 0.0; }
	const FVector Mid(-64.0, 0, 0);
	if (FVector::Dist(P, Mid) > 320.0) { P = Mid + (P - Mid).GetSafeNormal() * 320.0; V = FVector::ZeroVector; }
}

void AA9ItvOrbit::Keys(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return 1.0; } } return 0.0; };
	auto Axis = [PC](const FKey& K) { const double V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.02 ? V : 0.0; };
	if (Helios->IsAway()) { Helios->Watch(); return; }
	if (Helios->IsOpen()) { Helios->Work(); return; }
	if (bInside) { Cabin(Dt); return; }
	if (!bJoining && CanBoard() && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Bottom })) { Board(true); return; }
	if (Clock > 0.4f && Hit({ EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { Leave(); return; }
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	Yaw = FRotator::NormalizeAxis(Yaw + MX * 1.2f + static_cast<float>(Axis(EKeys::Gamepad_RightX)) * 70.f * Dt);
	Pitch = FMath::Clamp(Pitch + MY * 1.2f + static_cast<float>(Axis(EKeys::Gamepad_RightY)) * 55.f * Dt, -85.f, 85.f);
	FVector Go(Held({ EKeys::W, EKeys::Up }) - Held({ EKeys::S, EKeys::Down }) + Axis(EKeys::Gamepad_LeftY), Held({ EKeys::D, EKeys::Right }) - Held({ EKeys::A, EKeys::Left }) + Axis(EKeys::Gamepad_LeftX),
		Held({ EKeys::SpaceBar }) - Held({ EKeys::C, EKeys::LeftControl }) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis));
	if (TestLeft > 0.f) { TestLeft -= Dt; Go = TestGo; }
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, TEXT("Pod"), {
			{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), !bJoining && CanBoard() ? TEXT("Go aboard") : TEXT(""), true },
			{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Move the pod") },
			{ { EKeys::Gamepad_RightTriggerAxis, EKeys::Gamepad_LeftTriggerAxis }, TEXT("SPACE / C"), TEXT("Up / down") },
			{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
			{ { EKeys::Gamepad_LeftShoulder }, TEXT("X"), bJoining ? TEXT("") : TEXT("Stop the pod") },
			{ { EKeys::Gamepad_FaceButton_Top }, TEXT("V"), bJoining ? TEXT("Docking camera") : TEXT("") },
			{ { EKeys::Gamepad_FaceButton_Right }, TEXT("Q"), TEXT("Exit") } }, 2);
	}
	if (!bJoining)
	{
		const FVector Acc = FRotator(Pitch, Yaw, 0).RotateVector(FVector(Go.X, Go.Y, 0.0)) + FVector(0, 0, Go.Z);
		if (Held({ EKeys::X, EKeys::Gamepad_LeftShoulder }) > 0.0) { PodV -= PodV.GetClampedToMaxSize(EyeSpeed * 1.6 * Dt); }
		else { PodV = (PodV + Acc.GetClampedToMaxSize(1.0) * EyeSpeed * 4.0 * Dt).GetClampedToMaxSize(9.0); }
		PodP += PodV * Dt;
		Stay(PodP, PodV);
		return;
	}
	// ---- elle birleştirme
	if (Hit({ EKeys::V, EKeys::Gamepad_FaceButton_Top })) { bTarget = !bTarget; Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Bip"), 0.25f); }
	if (bPilot)
	{
		const double Want = FMath::Clamp(-J.P.X * 0.05, 0.08, 0.6);
		Go = FVector((Want - J.V.X) * 8.0, FMath::Abs(J.P.Y) > 0.03 ? (-J.P.Y * 0.12 - J.V.Y) * 20.0 : 0.0, FMath::Abs(J.P.Z) > 0.03 ? (-J.P.Z * 0.12 - J.V.Z) * 20.0 : 0.0);
	}
	// Yan itişler yanaşma kamerasının sağı ve yukarısıdır; dış görüntü yalnız bakmak içindir.
	const float Used = J.Gas;
	const double Hit0 = J.V.X;
	const A9Yard::EContact C = A9Yard::Fly(J, Go, Dt);
	Puff -= Dt;
	if (J.Gas - Used > 0.0002f && Puff <= 0.f) { Puff = 0.22f; Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.14f, 0.7f); }
	if (C == A9Yard::EContact::Joined)
	{
		TArray<FString> News;
		A9Yard::Join(B, FMath::Max(0.01f, static_cast<float>(Hit0)), News);
		bJoining = false;
		bTarget = false;
		for (UStaticMeshComponent* M : Target) { if (M) { M->DestroyComponent(); } }
		Target.Reset();
		Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.8f, 0.9f);
		const double End = HullEnd(B);
		PodP = FVector(End * 0.5 + 10.0, 24.0 + FMath::Abs(End) * 0.14, 9.0); PodV = FVector::ZeroVector;
		const FRotator To = (FVector(End * 0.6, 0, 0) - PodP).Rotation();
		Yaw = static_cast<float>(To.Yaw); Pitch = static_cast<float>(To.Pitch);
		Say(FString::Printf(TEXT("%s joined at %.2f m/s"), A9Yard::Piece()[B.Itv.Joined - 1].Name, Hit0), FString::Printf(TEXT("%d of %d pieces, %.0f tonnes      Q: Leave"), B.Itv.Joined, A9Yard::Pieces, A9Yard::Tonnes(B)), 12.f);
		A9LunarMemory::Save();
		UE_LOG(LogA9Itv, Display, TEXT("[A9] ITV birleşti: %d parça, temas %.3f m/s, gaz %.2f m/s"), B.Itv.Joined, Hit0, J.Gas);
	}
	else if (C != A9Yard::EContact::None)
	{
		Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.6f, 0.7f);
		Say(C == A9Yard::EContact::TooFast ? FString::Printf(TEXT("Too fast: %.2f m/s, the limit is %.2f"), Hit0, A9Yard::MaxClose) : FString(TEXT("Off centre: the rings did not hold")), TEXT("The springs pushed the piece away. Line it up and try again"), 5.f);
	}
}

// ---------------------------------------------------------------------------
// Geminin içi. Ölçüler Tools/a9_iv_mesh.py ile aynıdır (cm, Y Unreal'da ters; kullanılan sınırlar iki yanda eşit).
// ---------------------------------------------------------------------------

bool AA9ItvOrbit::CanBoard() const { return A9LunarMemory::Get().Base.Itv.Joined >= 2; }

bool AA9ItvOrbit::Talking() const { const UA9ShipTalkSubsystem* Life = GetWorld()->GetSubsystem<UA9ShipTalkSubsystem>(); return Life && Life->IsTalking(); }

bool AA9ItvOrbit::Free(const FVector& P)
{
	const double Y = FMath::Abs(P.Y), Side = FMath::Sqrt(P.Y * P.Y + P.Z * P.Z);
	const bool bDeck = P.X > 22.0 && P.X < 405.0 && Y < 158.0 && P.Z > -96.0 && P.Z < 100.0 && Y + FMath::Abs(P.Z) < 232.0;
	const bool bWay = P.X > -190.0 && P.X < 40.0 && Side < 40.0;
	const bool bGalley = P.X > (Y > 78.0 ? -645.0 : -680.0) && P.X < -184.0 && Y < 163.0 && P.Z > -100.0 && P.Z < 106.0 && Y + FMath::Abs(P.Z) < 245.0;
	if (const int32 W = Zone(P); W == 2)
	{
		const double X = FMath::Abs(P.X - HubX);
		return X < 118.0 && Y < 118.0 && X + Y < 186.0 && FMath::Abs(P.Z + 2.0) < 106.0;
	}
	else if (W >= 3)
	{
		// Oval oda: U kapıdan uca, V iskelede konsollara, serada kıça doğru artar.
		const double U = Y - SideY, V = W == 3 ? P.X - HubX : HubX - P.X;
		auto In = [U, V](double A, double B) { return U > -238.0 && FMath::Pow(FMath::Abs(U) / A, 2.6) + FMath::Pow(FMath::Abs(V) / B, 2.6) < 1.0; };
		if (P.Z < -108.0 || P.Z > 104.0 || !In(270.0, 150.0)) { return false; }
		if (W == 4) { return In(228.0, 108.0) && !(P.Z < -30.0 && FMath::Square((U + 10.0) / 138.0) + FMath::Square(V / 74.0) < 1.0); }
		if (FMath::Abs(U - BayU) < 62.0 && V < BayV + 58.0 && P.Z < 78.0) { return false; }                                          // mikro yerçekimi dolabı
		if (P.Z < 6.0 && ((V > 70.0 && U > -210.0 && U < 128.0) || (V > 36.0 && U > 112.0))) { return false; }                    // konsollar
		for (const FVector2D& S : { FVector2D(-118, 66), FVector2D(36, 72), FVector2D(-60, -86), FVector2D(80, -86) }) { if (P.Z < 6.0 && FVector2D::DistSquared(S, FVector2D(U, V)) < 44.0 * 44.0) { return false; } }
		return !(P.Z > 66.0 && (FMath::Square(U + 90.0) + V * V < 2500.0 || FMath::Square(U - 95.0) + V * V < 2500.0));      // halka lambalar
	}
	else if (W == 1)
	{
		// Mürettebat bölümü: iki yanda kabinler ve dolaplar, ortada masa (Tools/a9_oda_mesh.py).
		const double X = P.X - QuartersX;
		if (X < -196.0 || X > 196.0 || Y > 126.0 || P.Z < -112.0 || P.Z > 104.0) { return false; }
		return !(P.Z < -34.0 && FMath::Square(X - 36.0) + P.Y * P.Y < FMath::Square(P.Z > -72.0 ? 66.0 : 96.0));
	}
	if (!bDeck && !bWay && !bGalley) { return false; }
	if (P.X > -232.0 && P.X < -184.0 && Y > 80.0) { return false; }                                   // yemek ünitesi, ilk yardım, sandık
	if (P.X < 74.0 && P.X > 0.0 && P.Y > 88.0 && P.Z < 46.0) { return false; }                        // bitki dolabı
	if (P.Z < 26.0 && P.X > (Y > 88.0 ? 296.0 : 332.0)) { return false; }                             // konsollar
	if (P.Z < 26.0 && P.X > 228.0 && P.X < 332.0 && Y > 16.0 && Y < 110.0) { return false; }          // koltuklar
	if (P.Z < -20.0 && P.X > 246.0 && Y < 38.0) { return false; }                                     // uçuş kolları
	const double Tx = (P.X + 440.0) / 116.0, Ty = P.Y / 96.0;
	if (P.Z < -12.0 && Tx * Tx + Ty * Ty < 1.0) { return false; }                                     // masa
	return !(P.Z > 38.0 && FMath::Square(P.X + 440.0) + P.Y * P.Y < 50.0 * 50.0);                     // lamba
}

void AA9ItvOrbit::Board(bool bIn)
{
	if (bIn == bInside || (bIn && (!CanBoard() || bJoining))) { return; }
	if (TapeSound) { TapeSound->Stop(); TapeLeft = 0.f; }
	bWindow = false;
	if (bIn && Rooms.Num() == 0)
	{
		for (const TCHAR* N : { TEXT("Kabuk"), TEXT("Esya"), TEXT("Cam") })
		{
			UStaticMeshComponent* C = Put(*(FString(TEXT("/Game/Aether9/Itv/Meshes/SM_IV_")) + N), Root, FTransform(FVector(RoomX, 0, 0)));
			C->SetCastShadow(false);
			C->SetLightingChannels(false, true, false);      // ışık önceden pişti; dışarıdaki güneş duvardan geçmesin
			Rooms.Add(C);
		}
		BuildDesk();
		// Yemek odasının arka duvarı: sahibin tasarladığı hava kilidi kapısı, bilgisayar dolabı ve yaşam destek rafı (Tools/a9_alet2_mesh.py).
		struct FThing { const TCHAR* Name; FVector At; double Yaw = 180.0; };      // yüzü odaya bakar: 180 = +X, 0 = -X
		for (const FThing& Q : { FThing{ TEXT("Kapi"), FVector(-706, 0, 0) }, FThing{ TEXT("Bilgisayar"), FVector(-692, -122, -131) }, FThing{ TEXT("Yasam"), FVector(-694, 122, -131) }, FThing{ TEXT("Kart1"), FVector(-704.0, 172, 4) }, FThing{ TEXT("Yemek"), FVector(-186, -122, -60), 0.0 }, FThing{ TEXT("Medikal"), FVector(-180, 122, -22), 0.0 },
			FThing{ TEXT("Sandik"), FVector(-192, 124, -131), 0.0 }, FThing{ TEXT("Bitki"), FVector(34, 134, -118) }, FThing{ TEXT("Oda"), FVector(QuartersX, 0, 0), 0.0 },
			FThing{ TEXT("Hub"), FVector(HubX, 0, 0), 0.0 }, FThing{ TEXT("Gozlem"), FVector(HubX, -SideY, 0), -90.0 }, FThing{ TEXT("Bahce"), FVector(HubX, SideY, 0), 90.0 },
			FThing{ TEXT("HubCam"), FVector(HubX, 0, 0), 0.0 }, FThing{ TEXT("GozlemCam"), FVector(HubX, -SideY, 0), -90.0 }, FThing{ TEXT("BahceCam"), FVector(HubX, SideY, 0), 90.0 },
			FThing{ TEXT("Kapi"), FVector(HubX + 143, 0, 0), 0.0 }, FThing{ TEXT("Cark"), FVector(HubX + 134.5, -3.2, -6.9), 0.0 }, FThing{ TEXT("Kapi"), FVector(HubX - 143, 0, 0) }, FThing{ TEXT("Cark"), FVector(HubX - 134.5, 3.2, -6.9) },
			FThing{ TEXT("Kapi"), FVector(HubX, 143, 0), 90.0 }, FThing{ TEXT("Cark"), FVector(HubX + 3.2, 134.5, -6.9), 90.0 }, FThing{ TEXT("Kapi"), FVector(HubX, -143, 0), -90.0 }, FThing{ TEXT("Cark"), FVector(HubX - 3.2, -134.5, -6.9), -90.0 },
			FThing{ TEXT("Kapi"), FVector(HubX, SideY - 263, 0), -90.0 }, FThing{ TEXT("Cark"), FVector(HubX - 3.2, SideY - 254.5, -6.9), -90.0 }, FThing{ TEXT("Kapi"), FVector(HubX, 263 - SideY, 0), 90.0 }, FThing{ TEXT("Cark"), FVector(HubX + 3.2, 254.5 - SideY, -6.9), 90.0 },
			FThing{ TEXT("Kapi"), FVector(QuartersX - 213, 0, 0) }, FThing{ TEXT("Cark"), FVector(QuartersX - 204.5, 3.2, -6.9) }, FThing{ TEXT("Kapi"), FVector(QuartersX + 213, 0, 0), 0.0 }, FThing{ TEXT("Cark"), FVector(QuartersX + 204.5, -3.2, -6.9), 0.0 }, FThing{ TEXT("Is_Bol1"), FVector(4, 96, 74) }, FThing{ TEXT("Is_Yama"), FVector(-166, 104, 80), 0.0 }, FThing{ TEXT("Is_Bol2"), FVector(-166, -104, 80), 0.0 },
			FThing{ TEXT("Is_Bol3"), FVector(QuartersX + 212.0, -104, 62), 0.0 }, FThing{ TEXT("Is_Bol4"), FVector(QuartersX - 212.0, 104, 62) }, FThing{ TEXT("Is_Yama"), FVector(QuartersX - 212.0, -104, 62) },
			FThing{ TEXT("Cark"), FVector(-697.5, 3.2, -6.9) } })
		{
			UStaticMeshComponent* C = Put(*(FString(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_")) + Q.Name), Root, FTransform(FRotator(0.0, Q.Yaw, 0.0), Q.At + FVector(RoomX, 0, 0)));
			C->SetCastShadow(false);
			C->SetLightingChannels(false, true, false);
			for (int32 k = 0; k < C->GetNumMaterials(); ++k) { if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(k)) { D->SetScalarParameterValue(TEXT("Guc"), 1.f); D->SetScalarParameterValue(TEXT("Pis"), Q.At.X == QuartersX || (Q.At.X == HubX && Q.At.Z == 0.0 && FCString::Strcmp(Q.Name, TEXT("Kapi")) != 0) ? 1.f : 0.f); if (Q.At.X == QuartersX) { Night.Add(D); } } }
			Rooms.Add(C);
			Wheel = C;      // sonuncusu çarktır
		}
		{
			// Mikro yerçekimi dolabı (sahibin bilim paketi): Ay'da yerçekimi vardır, işi ancak burada olur. Gözlem odasının kapı yanı.
			UStaticMeshComponent* C = Put(TEXT("/Game/Aether9/Moonbase/Meshes/SM_LB_Mikro"), Root, FTransform(FRotator(0.0, 180.0, 0.0), FVector(HubX + BayV, -(SideY + BayU), -131.0) + FVector(RoomX, 0, 0)));
			C->SetCastShadow(false);
			C->SetLightingChannels(false, true, false);
			if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(0)) { D->SetScalarParameterValue(TEXT("Guc"), 2.6f); }
			Rooms.Add(C);
		}
		Air = NewObject<UAudioComponent>(this);
		if (USoundWave* W = LoadObject<USoundWave>(nullptr, TEXT("/Game/Aether9/Station/Audio/SW_IS_Hava.SW_IS_Hava"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { W->bLooping = true; Air->SetSound(W); }
		Air->SetupAttachment(Root);
		Air->bAutoActivate = false;
		Air->bAllowSpatialization = false;
		Air->RegisterComponent();
	}
	bInside = bIn;
	if (bIn) { WheelLeft = 5.f; }      // arkandan kapı kilitlenir
	if (bIn)
	{
		// Modeli olan herkes kendi yerinde görünür; olmayan yalnız sesle vardır.
		for (const A9ShipTalk::FPerson& P : A9ShipTalk::Aboard())
		{
			if (People.Num() >= 4 || !AA9CrewBody::Has(P.Id) || People.ContainsByPredicate([&P](const AA9CrewBody* B) { return B && B->Who() == P.Id; })) { continue; }
			AA9CrewBody* B = GetWorld()->SpawnActor<AA9CrewBody>();
			if (B && B->Init(P.Id)) { People.Add(B); } else if (B) { B->Destroy(); }
		}
	}
	for (AA9CrewBody* B : People) { if (B) { B->SetActorHiddenInGame(!bIn); } }
	for (UStaticMeshComponent* C : Props) { if (C) { C->SetVisibility(bIn); } }
	if (bIn && People.Num()) { WakeCrew(); }
	for (UStaticMeshComponent* C : Rooms) { C->SetVisibility(bIn); }
	if (Air) { if (bIn) { Air->FadeIn(1.2f, 0.45f); } else { Air->FadeOut(0.4f, 0.f); } }
	HeadP = FVector(-120.0, 0, 0); HeadV = FVector(34.0, 0, 0);
	Yaw = 0.f; Pitch = 0.f; Page = 0;
	if (!bIn) { PodP = FVector(16.0, 20.0, 7.0); PodV = FVector::ZeroVector; const FRotator To = (FVector(-20.0, 0, 0) - PodP).Rotation(); Yaw = static_cast<float>(To.Yaw); Pitch = static_cast<float>(To.Pitch); }
	Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.35f, bIn ? 1.f : 0.9f);
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.0f, FLinearColor::Black); } }
	if (bIn) { Say(TEXT("ITV-01, flight deck ahead"), TEXT("Push off from the walls. In the middle of the room you can only drift"), 9.f); }
	else { NoteLeft = 0.f; }
	ShowParts();
	UE_LOG(LogA9Itv, Display, TEXT("[A9] ITV %s"), bIn ? TEXT("içine girildi") : TEXT("dışına çıkıldı"));
}

/** Ağırlıksız hareket: itiş ancak kol boyundaki bir yüzeyden gelir; ortada kalan süzülür. */
void AA9ItvOrbit::Cabin(float Dt)
{
	if (Gym.IsValid()) { NoteLeft = 0.f; bWasGym = true; return; }
	if (Passing != 0) { Pass(Dt); return; }
	DrawDesk(Dt);
	if (bWasGym) { bWasGym = false; if (Air) { Air->FadeIn(0.6f, 0.45f); } return; }        // kapatan tuş burada yeniden okunmasın
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return 1.0; } } return 0.0; };
	auto Axis = [PC](const FKey& K) { const double V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.02 ? V : 0.0; };
	if (Hit({ EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { Board(false); return; }
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	Yaw = FRotator::NormalizeAxis(Yaw + MX * 1.4f + static_cast<float>(Axis(EKeys::Gamepad_RightX)) * 100.f * Dt);
	Pitch = FMath::Clamp(Pitch + MY * 1.4f + static_cast<float>(Axis(EKeys::Gamepad_RightY)) * 75.f * Dt, -86.f, 86.f);
	FVector Go(Held({ EKeys::W, EKeys::Up }) - Held({ EKeys::S, EKeys::Down }) + Axis(EKeys::Gamepad_LeftY), Held({ EKeys::D, EKeys::Right }) - Held({ EKeys::A, EKeys::Left }) + Axis(EKeys::Gamepad_LeftX),
		Held({ EKeys::SpaceBar, EKeys::Gamepad_RightShoulder }) - Held({ EKeys::C, EKeys::LeftControl, EKeys::Gamepad_LeftShoulder }) + Axis(EKeys::Gamepad_RightTriggerAxis) - Axis(EKeys::Gamepad_LeftTriggerAxis));
	if (TestLeft > 0.f) { TestLeft -= Dt; Go = TestGo; }
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, TEXT("Ship"), {
			{ { EKeys::Gamepad_LeftX }, TEXT("W A S D"), TEXT("Push off and float") },
			{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
			{ { EKeys::Gamepad_RightTriggerAxis, EKeys::Gamepad_LeftTriggerAxis }, TEXT("SPACE / C"), TEXT("Up / down") },
			{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), TEXT("Use") },
			{ { EKeys::Gamepad_FaceButton_Left }, TEXT("LMB"), TEXT("Grab or throw") },
			{ { EKeys::Gamepad_FaceButton_Right }, TEXT("Q"), TEXT("Leave the ship") } }, 2);
	}
	const FVector Wish = (FRotator(Pitch, Yaw, 0).RotateVector(FVector(Go.X, Go.Y, 0.0)) + FVector(0, 0, Go.Z)).GetClampedToMaxSize(1.0);
	// Kol boyu: altı yönde 60 cm içinde yüzey varsa tutunulur.
	double Grip = 0.18;
	for (int32 a = 0; a < 3; ++a) { for (const double S : { -1.0, 1.0 }) { FVector Reach = HeadP; Reach[a] += S * 60.0; if (!Free(Reach)) { Grip = 1.0; } } }
	HeadV += Wish * 175.0 * Grip * Dt;
	HeadV *= FMath::Exp(-Dt * (Wish.IsNearlyZero(0.05) ? (Grip > 0.5 ? 0.9 : 0.12) : 0.55));
	HeadV = HeadV.GetClampedToMaxSize(115.0);
	// Yuvarlak geçide yönelen kendini elleriyle ortalar.
	const double Ahead = (-75.0 - HeadP.X) * FMath::Sign(HeadV.X);
	if (FMath::Abs(HeadV.X) > 8.0 && Ahead > -115.0 && Ahead < 210.0 && FMath::Abs(HeadP.Y) < 85.0 && FMath::Abs(HeadP.Z) < 85.0)
	{
		const double K = 1.0 - FMath::Exp(-Dt * 2.6);
		FVector To = HeadP; To.Y -= To.Y * K; To.Z -= To.Z * K;
		if (Free(To)) { HeadP = To; }
	}
	const FVector Step = HeadV * Dt;
	for (int32 a = 0; a < 3; ++a)
	{
		FVector N = HeadP;
		N[a] += Step[a];
		if (Free(N)) { HeadP = N; }
		else { if (FMath::Abs(HeadV[a]) > 45.0) { Sound(TEXT("/Game/Aether9/Immersion/Audio/SW_IM_Citirti_1"), 0.14f, 1.2f); } HeadV[a] *= -0.15; }
	}
	// Gemideki hayat: ekip kendi arasında konuşur; söz oyuncuya gelirse iki yanıt, susmak da yanıttır.
	if (UA9ShipTalkSubsystem* Life = GetWorld()->GetSubsystem<UA9ShipTalkSubsystem>())
	{
		Life->At(HeadP.X > -60.0 ? TEXT("deck") : TEXT("galley"));
		FString One, Two;
		if (Life->Options(One, Two))
		{
			Say(TEXT("1   ") + One, TEXT("2   ") + Two, 0.3f);
			if (Hit({ EKeys::One, EKeys::Gamepad_DPad_Left })) { Life->Answer(1); }
			else if (Hit({ EKeys::Two, EKeys::Gamepad_DPad_Right })) { Life->Answer(2); }
		}
	}
	if (Hit({ EKeys::LeftMouseButton, EKeys::Gamepad_FaceButton_Left })) { GrabLoose(); }
	if (!Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom }) && !TestUse) { return; }
	TestUse = false;
	if (FireUse()) { return; }
	if (const int32 F = NearFood(); F >= 0) { EatFood(F); return; }
	if (NearTape()) { PlayTape(); return; }
	if (const int32 W = Zone(HeadP); W == 2)
	{
		switch (HubDoor())
		{
		case 0: Through(FVector(QuartersX - 165.0, 0, 10), 0.f); break;
		case 1: if (Air) { Air->FadeOut(0.3f, 0.f); } HeadV = FVector::ZeroVector; Gym = AA9GymRoom::Open(GetWorld(), true); break;
		case 2: Through(FVector(HubX, 215.0 - SideY, 10), -90.f); break;
		default: Through(FVector(HubX, SideY - 215.0, 10), 90.f); break;
		}
	}
	else if (W >= 3)
	{
		if (FMath::Abs(HeadP.Y) < SideY - 150.0) { Through(FVector(HubX, W == 3 ? -85.0 : 85.0, 10), W == 3 ? 90.f : -90.f); }
		else if (W == 4) { Say(TEXT("Fresh food, and a little oxygen"), TEXT("The machines still make most of the air"), 7.f); }
		else if (AtBay()) { FloatDrop(); }
		else if (AtDesk()) { Helios->Open(); }
	}
	else if (HeadP.X > 230.0) { ShipStatus(); }
	else if (HeadP.X < GymDoor && HeadP.X > QuartersX + 230.0) { Through(FVector(QuartersX + 170.0, 0, 10), 180.f); }
	else if (InQuarters() && HeadP.X > QuartersX + 120.0) { Through(FVector(-640.0, 0, 10), 0.f); }
	else if (InQuarters() && HeadP.X > QuartersX - 130.0)
	{
		if (NearBerth()) { Sleep(); } else { Say(TEXT("Three berths, three lockers"), TEXT("CMD   ENG   SCI"), 6.f); }
	}
	else if (InQuarters()) { Through(FVector(HubX + 85.0, 0, 10), 180.f); }
	else if (HeadP.X < -260.0)
	{
		FString Names;
		for (int32 q = 0; q < A9Crew::Posts; ++q) { const FString N = A9Crew::OnDuty(static_cast<EA9CrewPost>(q)); if (!N.IsEmpty() && !Names.Contains(N)) { Names += (Names.IsEmpty() ? TEXT("") : TEXT("   ")) + N; } }
		Say(Names.IsEmpty() ? FString(TEXT("Four places, nobody yet")) : Names, Names.IsEmpty() ? TEXT("Certify a crew in the Crew Selection Center") : TEXT("Your certified crew"), 9.f);
	}
}

bool AA9ItvOrbit::AtBay() const { return Zone(HeadP) == 3 && FMath::Abs(FMath::Abs(HeadP.Y) - SideY - BayU) < 95.0 && HeadP.X - HubX < 60.0; }

/** Boşta duran su damlası titrer; titreşimin hızı yüzey gerilimini verir (Rayleigh, ikinci kip). */
void AA9ItvOrbit::FloatDrop()
{
	const double R = 0.010, Tension = 0.0728, Density = 998.0;      // m, N/m, kg/m3 (20 derece)
	Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.3f);
	Say(FString::Printf(TEXT("The drop trembles %.1f times a second"), FMath::Sqrt(8.0 * Tension / (Density * R * R * R)) / UE_DOUBLE_TWO_PI), TEXT("One centimetre in radius. From this we know the pull of its surface"), 11.f);
}

/** Geminin durumu: uçuş güvertesinde ve seyir odasının konsollarında. */
void AA9ItvOrbit::ShipStatus()
{
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.3f);
	switch (Page++ % 3)
	{
	case 0: Say(FString::Printf(TEXT("%d of %d pieces, %.0f tonnes"), B.Itv.Joined, A9Yard::Pieces, A9Yard::Tonnes(B)), A9Yard::StateText(B), 9.f); break;
	case 1: Say(FString::Printf(TEXT("%d of %d ship tests passed"), static_cast<int32>(FMath::CountBits64(static_cast<uint32>(B.Itv.Tests))), A9Yard::TestCount), A9Yard::Ready(B) ? TEXT("The ship can leave when Mars is in the right place") : TEXT("The ship cannot leave yet"), 9.f); break;
	default:
	{
		const TArray<A9Orbit::FMarsTrip> W = A9Calendar::Windows(A9Ops::Today(B), 1);
		if (W.Num() && W[0].bOk) { Say(FString::Printf(TEXT("Next way to Mars: leave %s"), *A9Ops::DateText(W[0].Depart)), FString::Printf(TEXT("%.0f days on the way"), W[0].Days), 9.f); }
		else { Say(TEXT("No way to Mars found"), FString(), 6.f); }
	}
	}
}

bool AA9ItvOrbit::IsAway() const { return Helios && Helios->IsAway(); }

const TCHAR* AA9ItvOrbit::Prompt() const
{
	const int32 W = Zone(HeadP);
	if (W == 2)
	{
		switch (HubDoor())
		{
		case 0: return TEXT("E: Crew quarters      Q: Leave the ship");
		case 1: return TEXT("E: Exercise room      Q: Leave the ship");
		case 2: return TEXT("E: Observation room      Q: Leave the ship");
		default: return TEXT("E: Greenhouse      Q: Leave the ship");
		}
	}
	if (W >= 3) { return FMath::Abs(HeadP.Y) < SideY - 150.0 ? TEXT("E: Open the hatch      Q: Leave the ship") : W == 4 ? TEXT("E: Look at the plants      Q: Leave the ship") : AtBay() ? TEXT("E: Let a drop of water float      Q: Leave the ship") : AtDesk() ? TEXT("E: Ship status      Q: Leave the ship") : TEXT("Q: Leave the ship"); }
	return HeadP.X > 230.0 ? TEXT("E: Ship status      Q: Leave the ship") : (InQuarters() ? (HeadP.X > QuartersX + 120.0 ? TEXT("E: Open the hatch      Q: Leave the ship") : HeadP.X < QuartersX - 130.0 ? TEXT("E: Open the hatch      Q: Leave the ship") : NearBerth() ? TEXT("E: Sleep      Q: Leave the ship") : TEXT("Q: Leave the ship")) : HeadP.X < GymDoor ? TEXT("E: Open the hatch      Q: Leave the ship") : HeadP.X < -260.0 ? TEXT("E: Who sits at this table      Q: Leave the ship") : TEXT("Q: Leave the ship"));
}

bool AA9ItvOrbit::NearBerth() const { return InQuarters() && FMath::Abs(HeadP.Y) > 52.0 && HeadP.X > QuartersX - 190.0 && HeadP.X < QuartersX - 10.0; }

/** Kapının çarkı döner, görüntü kararır, öbür yanda açılır. */
void AA9ItvOrbit::Through(const FVector& To, float ToYaw)
{
	if (Passing != 0) { return; }
	Passing = 1;
	PassTo = To;
	PassYaw = ToYaw;
	PassLeft = 1.5f;
	WheelLeft = 2.4f;
	HeadV = FVector::ZeroVector;
	Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.6f, 0.7f);
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { if (PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 1.3f, FLinearColor::Black, false, true); } }
}

void AA9ItvOrbit::Sleep()
{
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	if (Passing != 0) { return; }
	if (!A9Save::IsTest() && B.Awake < 10.f) { Say(TEXT("Not tired yet"), FString(), 5.f); return; }
	Passing = 2;
	PassLeft = 3.2f;
	HeadV = FVector::ZeroVector;
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { if (PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 3.0f, FLinearColor::Black, false, true); } }
}

void AA9ItvOrbit::Pass(float Dt)
{
	// Uykuya dalarken lambalar kısılır, kapıdan geçerken yanık kalır.
	if (Passing == 2) { for (UMaterialInstanceDynamic* D : Night) { D->SetScalarParameterValue(TEXT("Guc"), FMath::Clamp((PassLeft - 0.6f) / 2.4f, 0.10f, 1.f)); } }
	PassLeft -= Dt;
	if (PassLeft > 0.f) { return; }
	if (Passing == 2)
	{
		// Bir gece: üssün saati de aynı kadar ilerler; olanlar tablete yazılır.
		FA9BaseRecord& B = A9LunarMemory::Get().Base;
		const float Hours = FMath::Clamp(static_cast<float>(A9LunarMemory::Get().Health.SleepHours), 5.f, 10.f);
		TArray<FString> While;
		if (B.bFounded) { A9Base::Tick(B, Hours, While); }
		B.Awake = 0.f;
		for (const FString& E : While) { UA9TabletSubsystem::Heard(this, TEXT("NOTE"), E); }
		A9LunarMemory::Save();
		for (UMaterialInstanceDynamic* D : Night) { D->SetScalarParameterValue(TEXT("Guc"), 1.f); }
		Say(TEXT("Good morning"), FString(), 6.f);
		UE_LOG(LogA9Itv, Display, TEXT("[A9] Gemide uyku: %.0f saat, %d olay"), Hours, While.Num());
	}
	else
	{
		HeadP = PassTo;
		Yaw = PassYaw;
		Pitch = 0.f;
		UE_LOG(LogA9Itv, Display, TEXT("[A9] Kapıdan geçildi: bölge %d"), Zone(HeadP));
	}
	Passing = 0;
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.1f, FLinearColor::Black); } }
}

void AA9ItvOrbit::Sky()
{
	const FVector Cam = Eye->GetActorLocation();
	Dome->SetWorldLocation(Cam);
	auto Num = [this](const TCHAR* N, float V) { if (Params) { UKismetMaterialLibrary::SetScalarParameterValue(this, Params, N, V); } };
	auto Vec = [this](const TCHAR* N, const FVector& V) { if (Params) { UKismetMaterialLibrary::SetVectorParameterValue(this, Params, N, FLinearColor(V.X, V.Y, V.Z)); } };
	// Dünya 380.000 km uzakta: gök kubbesinde kendi çerçevesinin -Z yönünde durur.
	const FQuat E = FRotationMatrix::MakeFromZX(-EarthL, FVector::UpVector).ToQuat();
	Num(TEXT("AltKm"), 378000.f); Num(TEXT("RangeKm"), 9000.f); Num(TEXT("Kara"), 0.f); Num(TEXT("Clock"), Clock); Num(TEXT("Nit"), 17000.f); Num(TEXT("Cockpit"), 0.f);
	Num(TEXT("Plasma"), 0.f); Num(TEXT("Dark"), 0.f); Num(TEXT("Downwash"), 0.f); Num(TEXT("SplashTime"), -1.f);
	Vec(TEXT("BasisX"), E.UnrotateVector(FVector::ForwardVector)); Vec(TEXT("BasisY"), E.UnrotateVector(FVector::RightVector)); Vec(TEXT("BasisZ"), E.UnrotateVector(FVector::UpVector));
	Vec(TEXT("SunDir"), E.UnrotateVector(SunL));
	// Ay: gerçek açısal büyüklük; yüzey iki saatlik turla altımızdan kayar.
	const double R = MoonAway * MoonKm / (MoonKm + OrbitKm);
	const FQuat Turn(GetActorRightVector(), -Clock * UE_TWO_PI / 7080.0);
	Moon->SetWorldLocationAndRotation(Cam - FVector(0, 0, MoonAway), Turn * FRotator(18.0, 40.0, 96.0).Quaternion());
	Moon->SetWorldScale3D(FVector(R / 100.0));
	if (MoonMID)
	{
		MoonMID->SetVectorParameterValue(TEXT("SunDir"), FLinearColor(SunL.X, SunL.Y, SunL.Z, 0.f));
		MoonMID->SetScalarParameterValue(TEXT("Brightness"), 5200.f);
		MoonMID->SetScalarParameterValue(TEXT("Ambient"), 26.f);
		const double N = 1.0 - OrbitKm / 400.0;
		const float Oct = FMath::Log2(static_cast<float>(FMath::Lerp(60.0, 480.0, N * N * N) / 60.0)), Fl = FMath::FloorToFloat(Oct), T = 60.f * FMath::Pow(2.f, Fl);
		MoonMID->SetScalarParameterValue(TEXT("DetailTiling"), T);
		MoonMID->SetScalarParameterValue(TEXT("DetailTilingB"), T * 2.f);
		MoonMID->SetScalarParameterValue(TEXT("DetailBlend"), Oct - Fl);
		MoonMID->SetScalarParameterValue(TEXT("DelikCm"), 0.f);
	}
}

void AA9ItvOrbit::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bOpen || !Eye) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;
	if (Wheel && WheelLeft > 0.f) { WheelLeft -= Dt; WheelAt += Dt * 150.f * FMath::Clamp(WheelLeft / 1.4f, 0.f, 1.f); Wheel->SetRelativeRotation(FRotator(0.0, 180.0, WheelAt)); }
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	if (!(Menu && Menu->IsMenuOpen())) { Keys(Dt); }
	if (!bOpen) { return; }
	ShowParts();
	const FTransform T = GetActorTransform();
	FVector P = bInside ? (HeadP + FVector(RoomX, 0, 0)) * 0.01 : PodP;
	FRotator Q(Pitch, Yaw, 0.f);
	if (bTarget && bJoining)
	{
		// Yanaşma kamerası gelen parçanın ön halkasının ortasındadır: gemi tam ortada büyümeli.
		P = FVector(HullEnd(A9LunarMemory::Get().Base) + 0.05, 0, 0) + J.P;
		Q = FRotator::ZeroRotator;
	}
	if (!bFixed)
	{
		Eye->SetActorLocationAndRotation(T.TransformPositionNoScale(P * 100.0), T.TransformRotation(Q.Quaternion()));
		Eye->GetCameraComponent()->SetFieldOfView(bInside || (bTarget && bJoining) ? 74.f : 58.f);
	}
	Sky();
	if (bInside && !Gym.IsValid()) { Bodies(Dt); TickFire(Dt); TickLoose(Dt); TickToss(Dt); }
	NoteLeft -= Dt;
	if (Note)
	{
		Note->Strip.Reset();
		Note->bPlate = bInside;
		if (Helios->IsAway() || Helios->IsOpen()) { }
		else if (NoteLeft > 0.f) { Note->Strip = { Head, Line }; }
		else if (bJoining)
		{
			Note->Strip = { FString::Printf(TEXT("%.1f m     %.2f m/s"), FMath::Max(0.0, -J.P.X), J.V.X),
				FString::Printf(TEXT("right %+.2f m     up %+.2f m     contact below %.2f m/s"), J.P.Y, J.P.Z, A9Yard::MaxClose) };
		}
		else if (bInside && !Gym.IsValid() && FireJob() != 0) { Note->Strip = { FString(), FirePrompt() }; }      // alarmda konuşma ipucunu gizlemez
		else if (bInside && (Gym.IsValid() || Talking())) { }        // altyazı ya da spor odası kendi satırını yazar
		else if (const FString Job = bInside ? FirePrompt() : FString(); !Job.IsEmpty()) { Note->Strip = { FString(), Job }; }
		else if (bInside && NearFood() >= 0) { const int32 F = NearFood(); Note->Strip = { FString(), F == 3 || F == 4 || F >= 6 ? TEXT("E: Drink") : TEXT("E: Eat") }; }
		else if (bInside && NearTape()) { Note->Strip = { FString(), TapeLeft > 0.f ? TEXT("E: Stop the tape") : TEXT("E: Play the tape") }; }
		else if (bInside) { Note->Strip = { FString(), Prompt() }; }
		else if (PodV.Size() > 0.05) { Note->Strip = { FString(), FString::Printf(TEXT("%.1f m/s"), PodV.Size()) }; }
		Note->Redraw();
	}
}

FString AA9ItvOrbit::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	auto F = [&Args](int32 i) { return Args.IsValidIndex(i) ? FCString::Atod(*Args[i]) : 0.0; };
	if (A == TEXT("helios")) { TArray<FString> Rest = Args; Rest.RemoveAt(0); return Helios->Debug(Rest); }
	if (A == TEXT("bak") && Args.Num() > 6)
	{
		const FVector P(F(1), F(2), F(3));
		PodP = P; PodV = FVector::ZeroVector; bTarget = false;
		const FRotator To = (FVector(F(4), F(5), F(6)) - P).Rotation();
		Yaw = static_cast<float>(To.Yaw); Pitch = static_cast<float>(To.Pitch);
		NoteLeft = 0.f;
	}
	else if (A == TEXT("yangin")) { TestFire(); }
	else if (A == TEXT("bas")) { FireUse(); }
	else if (A == TEXT("e")) { TestUse = true; }
	else if (A == TEXT("teyp")) { PlayTape(); }
	else if (A == TEXT("ye") && Args.Num() > 1) { EatFood(FCString::Atoi(*Args[1])); }
	else if (A == TEXT("al")) { GrabLoose(); return FString::Printf(TEXT("elde %d, bakılan %d, çarpma %d"), LooseHeld, AimLoose(), LooseHits); }
	else if (A == TEXT("don")) { Yaw += static_cast<float>(F(1)); Pitch += static_cast<float>(F(2)); }
	else if (A == TEXT("it")) { TestGo = FVector(F(1), F(2), F(3)); TestLeft = Args.Num() > 4 ? static_cast<float>(F(4)) : 1.f; }
	else if (A == TEXT("gir")) { Board(true); }
	else if (A == TEXT("cik")) { Board(false); }
	else if (A == TEXT("ic") && Args.Num() > 5) { HeadP = FVector(F(1), F(2), F(3)); HeadV = FVector::ZeroVector; Yaw = static_cast<float>(F(4)); Pitch = static_cast<float>(F(5)); NoteLeft = 0.f; }
	else if (A == TEXT("pilot")) { bPilot = !bPilot; }
	else if (A == TEXT("hedef")) { bTarget = F(1) > 0.5; NoteLeft = 0.f; }
	const FA9ItvRecord& R = A9LunarMemory::Get().Base.Itv;
	if (bInside && A == TEXT("at")) { TestToss(static_cast<int32>(F(1)), static_cast<int32>(F(2)), Args.Num() > 3 ? F(3) : 120.0); return TossText(); }
	if (bInside && A == TEXT("atis")) { return TossText(); }
	if (bInside && A == TEXT("hayat")) { return LifeText(); }
	if (bInside && A == TEXT("ver")) { TestDeed(static_cast<int32>(F(1)), Args.IsValidIndex(2) ? Args[2] : FString(), F(3) > 0.5); return LifeText(); }
	if (bInside && A == TEXT("ekip")) { FString Q; for (const AA9CrewBody* B : People) { if (B) { Q += B->Report() + TEXT(" | "); } } return Q; }
	if (bInside) { return FString::Printf(TEXT("içeride %s hız %.0f cm/s, boş yer %d"), *HeadP.ToCompactString(), HeadV.Size(), Free(HeadP)); }
	return FString::Printf(TEXT("parça %d adım %d yük %d deneme %d | araç %s hız %.2f | birleştirme %d uzaklık %.2f yan %.2f %.2f hız %.3f"), R.Joined, R.Step, R.Loads, R.Tests, *PodP.ToCompactString(), PodV.Size(), bJoining, -J.P.X, J.P.Y, J.P.Z, J.V.X);
}
