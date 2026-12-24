// A9Lounge.cpp

#include "Moonbase/A9Lounge.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "InputCoreTypes.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Moonbase/A9BaseSite.h"
#include "Radio/A9RadioSubsystem.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9MenuSubsystem.h"

AA9Lounge::AA9Lounge()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	Room = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Room"));
	RootComponent = Room;
	Room->SetMobility(EComponentMobility::Movable);
	// Oda ve eşyalar: ışıkları önceden pişti (Tools/a9_ln_mesh.py), gerçek zamanlı lamba yalnız parlama verir.
	for (int32 i = 0; i < 2; ++i)
	{
		UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(i ? TEXT("Furniture") : TEXT("Interior"));
		C->SetupAttachment(Room);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetLightingChannels(false, true, false);
		Inside.Add(C);
	}
	for (int32 i = 0; i < 2; ++i)
	{
		UPointLightComponent* L = CreateDefaultSubobject<UPointLightComponent>(*FString::Printf(TEXT("Lamp%d"), i));
		L->SetupAttachment(Room);
		L->SetUseInverseSquaredFalloff(false);
		L->SetLightFalloffExponent(2.4f);
		L->SetCastShadows(false);
		L->SetIntensity(0.f);
		L->SetLightColor(i ? FLinearColor(1.f, 0.66f, 0.36f) : FLinearColor(1.f, 0.84f, 0.64f));   // masa lambası ve tavan
		L->SetAttenuationRadius(i ? 260.f : 430.f);
		L->SetRelativeLocation(i ? FVector(-215, -170, 160) : FVector(-95, 0, 290));
		Lamps.Add(L);
	}
}

bool AA9Lounge::Ready() const
{
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	return B.LoungeWork >= 1.f && A9Base::Running(B, EA9Building::Power) && A9Base::Running(B, EA9Building::Habitat);
}

void AA9Lounge::Begin(AA9BaseSite* InSite)
{
	Site = InSite;
	Room->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/Moonbase/Meshes/SM_MB_LOUNGE_Modul.SM_MB_LOUNGE_Modul"), nullptr, LOAD_NoWarn | LOAD_Quiet));
	if (!Room->GetStaticMesh()) { UE_LOG(LogTemp, Error, TEXT("[A9] EKSIK MODEL: SM_MB_LOUNGE_Modul")); }
	Room->SetLightingChannels(true, true, false);
	const TCHAR* const Names[2] = { TEXT("SM_MB_LOUNGE_Ic"), TEXT("SM_MB_LOUNGE_Esya") };
	for (int32 i = 0; i < Inside.Num(); ++i)
	{
		Inside[i]->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/%s.%s"), Names[i], Names[i]), nullptr, LOAD_NoWarn | LOAD_Quiet));
		if (!Inside[i]->GetStaticMesh()) { UE_LOG(LogTemp, Error, TEXT("[A9] EKSIK MODEL: %s"), Names[i]); }
	}
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	if (B.LoungeAt.IsZero())
	{
		FVector At;
		if (!InSite->LoungePlace(At)) { At = B.Lander + FVector(2400, 1800, 0); }
		const UA9LivingMoonSubsystem* M = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
		const FVector E = M ? M->EarthDirection() : FVector::ForwardVector;
		B.LoungeAt = At;
		B.LoungeYaw = static_cast<float>(E.Rotation().Yaw);   // geniş pencere Dünya'ya bakar
	}
	SetActorLocationAndRotation(B.LoungeAt + FVector(0, 0, 46), FRotator(0, B.LoungeYaw, 0));
	Glow.Reset();
	for (UStaticMeshComponent* C : { Room.Get(), Inside[0].Get(), Inside[1].Get() }) { for (int32 k = 0; k < C->GetNumMaterials(); ++k) { if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(k)) { Glow.Add(D); } } }
	ShownGlow = -1.f;
	Pose();
	UE_LOG(LogTemp, Display, TEXT("[A9] Seyir odası: %s, yön %.0f, kurulum %.0f%%"), *B.LoungeAt.ToCompactString(), B.LoungeYaw, B.LoungeWork * 100.f);
}

// ---------------------------------------------------------------------------
// Ele alınan eşyalar: gerçek Ay yerçekimi, malzemenin kendi sesi.
// ---------------------------------------------------------------------------

namespace
{
	struct FPropRow { const TCHAR* Mesh; FVector At; uint8 Kind; double Yaw = 0.0; };   // Kind: 0 seramik, 1 taş, 2 cihaz
	const FPropRow PropRows[] = {
#include "A9LoungeProps.inl"
		// Sahibin eşyaları, boş konsolun üstünde: ön yüzleri odaya bakar (z: konsol üstü).
		{ TEXT("SM_AL_Kartus"), FVector(-229, 203, 99.2), 2, 82.0 },
		{ TEXT("SM_AL_Osiloskop"), FVector(-194, 206, 99.2), 2, 90.0 },
		{ TEXT("SM_AL_Telsiz"), FVector(-166, 199, 99.2), 2, 104.0 },
		{ TEXT("SM_AL_Dozimetre"), FVector(-138, 206, 99.2), 2, 92.0 },
		{ TEXT("SM_AL_Tup"), FVector(-178, -204, 99.2), 2, 6.0 },
	};
	constexpr float MoonG = 162.f;      // cm/s²
	constexpr float Reach = 230.f;
	constexpr float PropKg[3] = { 0.25f, 0.05f, 3.f };
	const TCHAR* const Keys = TEXT("J: World radio      L: Lights      A / D: Other chair      E: Leave");
}

void AA9Lounge::BuildProps()
{
	if (Loose.Num()) { return; }
	for (UStaticMeshComponent* C : Inside)
	{
		C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		C->SetCollisionResponseToAllChannels(ECR_Block);
		C->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
	}
	for (const FPropRow& R : PropRows)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/%s.%s"), R.Mesh, R.Mesh), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogTemp, Error, TEXT("[A9] EKSIK MODEL: %s"), R.Mesh); continue; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetStaticMesh(M);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(Room);
		C->RegisterComponent();
		C->SetRelativeLocationAndRotation(R.At, FRotator(0.0, R.Yaw, 0.0));
		C->SetLightingChannels(false, true, false);
		C->SetCollisionObjectType(ECC_PhysicsBody);
		C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		C->SetCollisionResponseToAllChannels(ECR_Block);
		C->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
		C->SetNotifyRigidBodyCollision(true);
		C->OnComponentHit.AddDynamic(this, &AA9Lounge::OnPropHit);
		for (int32 k = 0; k < C->GetNumMaterials(); ++k) { if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(k)) { Glow.Add(D); } }
		FLoose L; L.C = C; L.Home = R.At; L.Kind = R.Kind; L.Yaw = R.Yaw;
		Loose.Add(L);
	}
	ShownGlow = -1.f;
	UE_LOG(LogTemp, Display, TEXT("[A9] Seyir odası eşyaları: %d"), Loose.Num());
}

int32 AA9Lounge::Aim() const
{
	if (!Eye) { return INDEX_NONE; }
	// İnce parçalar kolay seçilsin: bakış çizgisine açıca en yakın olan.
	const FVector From = Eye->GetActorLocation(), Dir = Eye->GetActorForwardVector();
	int32 Best = INDEX_NONE;
	double Score = 0.9988;     // ~2.8 derece
	for (int32 i = 0; i < Loose.Num(); ++i)
	{
		const FVector D = Loose[i].C->GetComponentLocation() - From;
		if (D.Size() > Reach) { continue; }
		const double Q = FVector::DotProduct(D.GetSafeNormal(), Dir);
		if (Q > Score) { Score = Q; Best = i; }
	}
	return Best;
}

bool AA9Lounge::Grab()
{
	if (Held != INDEX_NONE) { Release(); return true; }
	const int32 i = Aim();
	if (i == INDEX_NONE) { return false; }
	UStaticMeshComponent* C = Loose[i].C;
	C->SetSimulatePhysics(true);
	C->SetEnableGravity(false);
	C->SetLinearDamping(0.05f);
	C->SetAngularDamping(0.4f);
	C->BodyInstance.SetUseCCD(true);
	C->SetMassOverrideInKg(NAME_None, PropKg[Loose[i].Kind], true);
	Held = i;
	HoldAt = 62.f;
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Moonbase/Audio/SW_LN_Kavra.SW_LN_Kavra"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, 0.4f * UA9RadioSubsystem::Ambient(this)); }
	return true;
}

void AA9Lounge::Release(float Push)
{
	if (!Loose.IsValidIndex(Held)) { Held = INDEX_NONE; return; }
	UStaticMeshComponent* C = Loose[Held].C;
	C->SetPhysicsLinearVelocity(C->GetPhysicsLinearVelocity().GetClampedToMaxSize(180.0) + (Eye && Push > 0.f ? Eye->GetActorForwardVector() * Push : FVector::ZeroVector));
	Held = INDEX_NONE;
}

void AA9Lounge::TickProps(float Dt)
{
	for (int32 i = 0; i < Loose.Num(); ++i)
	{
		FLoose& L = Loose[i];
		L.Quiet -= Dt;
		if (!L.C->IsSimulatingPhysics()) { continue; }
		if (i == Held && Eye)
		{
			// El: hedefe yay gibi gider, engelde takılır; içinden geçmez.
			const FVector To = Eye->GetActorLocation() + Eye->GetActorForwardVector() * HoldAt - FVector(0, 0, 4);
			L.C->SetPhysicsLinearVelocity(((To - L.C->GetComponentLocation()) * 11.0).GetClampedToMaxSize(320.0));
			L.C->SetPhysicsAngularVelocityInDegrees(L.C->GetPhysicsAngularVelocityInDegrees() * FMath::Exp(-6.f * Dt));
			if (FVector::Dist(To, L.C->GetComponentLocation()) > 150.0) { Release(); }
		}
		else if (L.C->IsAnyRigidBodyAwake())
		{
			// Durunca uyur; yoksa sürekli kuvvet onu sonsuza dek uyanık tutar.
			L.Still = L.C->GetPhysicsLinearVelocity().Size() < 2.0 && L.C->GetPhysicsAngularVelocityInDegrees().Size() < 6.0 ? L.Still + Dt : 0.f;
			if (L.Still > 0.8f) { L.C->PutRigidBodyToSleep(); L.Still = 0.f; }
			else { L.C->AddForce(FVector(0, 0, -MoonG), NAME_None, true); }
		}
		// Odadan çıkan eşya yerine döner (cam kapalıdır; bu yalnız bir güvenlik ağıdır).
		if (FVector::Dist(L.C->GetComponentLocation(), GetActorLocation()) > 700.0) { L.C->SetSimulatePhysics(false); L.C->AttachToComponent(Room, FAttachmentTransformRules::KeepWorldTransform); L.C->SetRelativeLocationAndRotation(L.Home, FRotator(0.0, L.Yaw, 0.0)); if (i == Held) { Held = INDEX_NONE; } }
	}
}

void AA9Lounge::OnPropHit(UPrimitiveComponent* Mine, AActor*, UPrimitiveComponent* Other, FVector Impulse, const FHitResult& Hit)
{
	FLoose* L = Loose.FindByPredicate([Mine](const FLoose& X) { return X.C == Mine; });
	if (!L || !L->C->IsSimulatingPhysics()) { return; }
	// Çarpılan taş da serbest kalır.
	if (FLoose* O = Loose.FindByPredicate([Other](const FLoose& X) { return X.C == Other; }); O && !O->C->IsSimulatingPhysics())
	{
		O->C->SetSimulatePhysics(true); O->C->SetEnableGravity(false); O->C->SetLinearDamping(0.05f); O->C->SetAngularDamping(0.4f); O->C->SetMassOverrideInKg(NAME_None, PropKg[O->Kind], true);
	}
	const float Mass = FMath::Max(L->C->GetMass(), 0.01f), Hard = static_cast<float>(Impulse.Size()) / Mass;     // hız değişimi, cm/s
	if (L->Quiet > 0.f || Hard < 9.f) { return; }
	L->Quiet = 0.09f;
	++Clinks;
	const FString Name = FString::Printf(TEXT("SW_LN_%s_%d"), L->Kind ? TEXT("Tas") : TEXT("Seramik"), FMath::RandRange(1, 3));
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Moonbase/Audio/%s.%s"), *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		UGameplayStatics::PlaySound2D(this, S, FMath::Clamp(FMath::Pow(Hard / 150.f, 0.7f), 0.06f, 0.8f) * UA9RadioSubsystem::Ambient(this), FMath::FRandRange(0.96f, 1.05f));
	}
}

void AA9Lounge::Rattle(float Power)
{
	RattleLeft = 2.6f;
	RattlePower = Power;
}

FString AA9Lounge::PropState() const
{
	const int32 A = Aim();
	int32 Free = 0, Awake = 0;
	double Low = 1.0e9;
	for (const FLoose& L : Loose) { if (L.C->IsSimulatingPhysics()) { ++Free; Awake += L.C->IsAnyRigidBodyAwake() ? 1 : 0; Low = FMath::Min(Low, GetActorTransform().InverseTransformPositionNoScale(L.C->GetComponentLocation()).Z); } }
	const FVector H = Loose.IsValidIndex(Held) ? GetActorTransform().InverseTransformPositionNoScale(Loose[Held].C->GetComponentLocation()) : FVector::ZeroVector;
	return FString::Printf(TEXT("eşya %d, bakılan %s, elde %s (%.0f %.0f %.0f), serbest %d, uyanık %d, en alçak %.1f cm, ses %d, t=%.2f"), Loose.Num(), A == INDEX_NONE ? TEXT("-") : *Loose[A].C->GetStaticMesh()->GetName(), Held == INDEX_NONE ? TEXT("-") : *Loose[Held].C->GetStaticMesh()->GetName(), H.X, H.Y, H.Z, Free, Awake, Free ? Low : 0.0, Clinks, GetWorld()->GetTimeSeconds());
}

void AA9Lounge::Pose()
{
	const float U = A9LunarMemory::Get().Base.LoungeWork;
	if (FMath::Abs(U - ShownWork) < 0.002f) { return; }
	ShownWork = U;
	// Katlanmış paket önce yayılır, sonra hava ile kalkar.
	const float Flat = FMath::SmoothStep(0.f, 0.45f, U), Tall = FMath::SmoothStep(0.35f, 1.f, U);
	Room->SetWorldScale3D(FVector(FMath::Lerp(0.35, 1.0, Flat), FMath::Lerp(0.35, 1.0, Flat), FMath::Lerp(0.12, 1.0, Tall)));
	Room->SetCollisionEnabled(U >= 1.f ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
}

void AA9Lounge::Work(float Hours)
{
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	if (B.LoungeWork < 1.f && B.bRobots && A9Base::Running(B, EA9Building::Power)) { B.LoungeWork = FMath::Min(1.f, B.LoungeWork + Hours / A9Base::LoungeHours); }
	Pose();
}

FString AA9Lounge::Prompt(const FVector& P) const
{
	const FVector L = GetActorTransform().InverseTransformPositionNoScale(P);
	if (FVector::Dist2D(L, FVector(-430, 0, 0)) > 260.0) { return FString(); }
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	if (B.LoungeWork < 1.f) { return A9Base::Running(B, EA9Building::Power) ? FString::Printf(TEXT("OBSERVATION LOUNGE   The robots are setting it up, %.0f%%"), B.LoungeWork * 100.f) : FString(TEXT("OBSERVATION LOUNGE   Needs power from POWER-03")); }
	return Ready() ? FString(TEXT("E: Go in and sit down")) : FString(TEXT("OBSERVATION LOUNGE   Needs air from HAB-01"));
}

bool AA9Lounge::Use(const FVector& P)
{
	if (bSeated) { Sit(false); return true; }
	if (!Prompt(P).StartsWith(TEXT("E:"))) { return false; }
	Sit(true);
	return true;
}

void AA9Lounge::OutsideView() { bOutside = !bOutside; if (!bSeated) { Sit(true); } }

void AA9Lounge::Sit(bool bDown)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || bDown == bSeated) { return; }
	bSeated = bDown;
	if (!bDown)
	{
		bOutside = false;
		Release();
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.5f, FLinearColor::Black); }
		if (Note) { Note->RemoveFromParent(); Note = nullptr; }
		return;
	}
	if (!Eye)
	{
		Eye = GetWorld()->SpawnActor<ACameraActor>();
		if (!Eye) { bSeated = false; return; }
		Eye->GetCameraComponent()->bConstrainAspectRatio = false;
		if (const AActor* V = PC->GetViewTarget()) { if (const UCameraComponent* C = V->FindComponentByClass<UCameraComponent>()) { Eye->GetCameraComponent()->PostProcessSettings = C->PostProcessSettings; } }
		Eye->GetCameraComponent()->SetFieldOfView(84.f);
	}
	Yaw = 0.f; Pitch = 10.f;
	BuildProps();
	Before = PC->GetViewTarget();
	PC->SetViewTargetWithBlend(Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black); }
	Note = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
	if (Note) { Note->Strip = { TEXT("OBSERVATION LOUNGE"), Keys }; Note->AddToViewport(9); }
	NoteLeft = 7.f;
	UE_LOG(LogTemp, Display, TEXT("[A9] Seyir odasına oturuldu"));
}

void AA9Lounge::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const bool bLit = Ready();
	// Oturunca ışıklar kısılır: pencerede Dünya ve ufuk kalır. L ile değişir.
	const float Level = !bLit ? 0.f : (bSeated && !bOutside ? (bBright ? 1.f : 0.16f) : 0.8f);
	Lit = FMath::FInterpTo(Lit, Level, DeltaSeconds, bSeated ? 0.9f : 2.f);
	const float Want[2] = { 1300.f * Lit, 1500.f * Lit };
	for (int32 i = 0; i < Lamps.Num(); ++i) { Lamps[i]->SetIntensity(FMath::FInterpTo(Lamps[i]->Intensity, Want[i], DeltaSeconds, 2.f)); Lamps[i]->SetVisibility(bLit); }
	if (FMath::Abs(Lit - ShownGlow) > 0.002f) { ShownGlow = Lit; for (UMaterialInstanceDynamic* D : Glow) { if (D) { D->SetScalarParameterValue(TEXT("Guc"), Lit); } } }
	TickProps(DeltaSeconds);
	if (RattleLeft > 0.f && bSeated)
	{
		RattleLeft -= DeltaSeconds;
		RattleNext -= DeltaSeconds;
		if (RattleNext <= 0.f)
		{
			RattleNext = FMath::FRandRange(0.07f, 0.24f);
			const FString Name = FString::Printf(TEXT("SW_LN_Seramik_%d"), FMath::RandRange(1, 3));
			if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Moonbase/Audio/%s.%s"), *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, 0.10f * RattlePower * FMath::Min(RattleLeft, 1.f), FMath::FRandRange(1.0f, 1.12f)); }
		}
	}
	if (!bSeated || !Eye) { return; }
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	const UA9RadioSubsystem* Radio = UA9RadioSubsystem::Get(this);
	const bool bBusy = !PC || (Menu && Menu->IsMenuOpen()) || (Radio && Radio->IsPanelOpen());
	NoteLeft -= DeltaSeconds;
	if (Note) { Note->SetVisibility(bBusy || bOutside ? ESlateVisibility::Hidden : ESlateVisibility::HitTestInvisible); Note->SetRenderOpacity(FMath::Clamp(NoteLeft, 0.f, 1.f)); }
	if (!bBusy)
	{
		float MX = 0.f, MY = 0.f;
		PC->GetInputMouseDelta(MX, MY);
		auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.01f ? V : 0.f; };
		Yaw = FMath::Clamp(Yaw + MX * 1.4f + Axis(EKeys::Gamepad_RightX) * 80.f * DeltaSeconds, -165.f, 165.f);
		Pitch = FMath::Clamp(Pitch + MY * 1.4f + Axis(EKeys::Gamepad_RightY) * 60.f * DeltaSeconds, -55.f, 80.f);
		if (FMath::Abs(MX) + FMath::Abs(MY) > 2.f && NoteLeft < 0.f && NoteLeft > -0.5f) { NoteLeft = 0.f; }
		if (PC->WasInputKeyJustPressed(EKeys::A) || PC->WasInputKeyJustPressed(EKeys::D) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Left)) { Chair = -Chair; }
		if (PC->WasInputKeyJustPressed(EKeys::L) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Top)) { SetBright(!bBright); }
		if (PC->WasInputKeyJustPressed(EKeys::LeftMouseButton) || PC->WasInputKeyJustPressed(EKeys::Gamepad_RightTrigger)) { Grab(); }
		if (Held != INDEX_NONE)
		{
			if (PC->WasInputKeyJustPressed(EKeys::RightMouseButton) || PC->WasInputKeyJustPressed(EKeys::Gamepad_LeftTrigger)) { Release(130.f); }
			if (PC->WasInputKeyJustPressed(EKeys::MouseScrollUp)) { HoldAt = FMath::Min(HoldAt + 9.f, 125.f); }
			if (PC->WasInputKeyJustPressed(EKeys::MouseScrollDown)) { HoldAt = FMath::Max(HoldAt - 9.f, 34.f); }
		}
		// Uzanılabilir bir şeye bakınca tek satır; başka hiçbir işaret yok.
		if (Note)
		{
			const int32 A = Held == INDEX_NONE ? Aim() : INDEX_NONE;
			const FString Hint = Held != INDEX_NONE ? TEXT("Click: Let go      Right click: Push") : (A != INDEX_NONE ? TEXT("Click: Pick up") : TEXT(""));
			if (!Hint.IsEmpty()) { Note->Strip = { TEXT(""), Hint }; NoteLeft = FMath::Max(NoteLeft, 0.35f); }
			else if (NoteLeft > 0.35f) { Note->Strip = { TEXT("OBSERVATION LOUNGE"), Keys }; }
		}
		if (PC->WasInputKeyJustPressed(EKeys::E) || PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom)) { if (NoteLeft < 6.6f) { Sit(false); return; } }
	}
	const FTransform T = GetActorTransform();
	if (bOutside) { const FVector E = T.TransformPositionNoScale(FVector(900, 760, 260)); Eye->SetActorLocationAndRotation(E, (T.TransformPositionNoScale(FVector(0, 0, 130)) - E).Rotation()); return; }
	const float Breath = 0.35f * FMath::Sin(GetWorld()->GetTimeSeconds() * 1.4f);
	Eye->SetActorLocationAndRotation(T.TransformPositionNoScale(FVector(-4, Chair * 84.0, 149 + Breath)), FRotator(Pitch, T.Rotator().Yaw + Yaw, 0));
}

void AA9Lounge::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Reason == EEndPlayReason::Destroyed) { Sit(false); }
	if (Note) { Note->RemoveFromParent(); Note = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	Super::EndPlay(Reason);
}
