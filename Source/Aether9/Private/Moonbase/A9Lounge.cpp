// A9Lounge.cpp

#include "Moonbase/A9Lounge.h"

#include "Player/AstronautPawn.h"
#include "Gamepad/A9PadGuide.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "PhysicsEngine/BodySetup.h"
#include "Audio/A9AcousticsSubsystem.h"
#include "Sound/SoundAttenuation.h"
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
	// Her eşyanın kütlesi ve sesi. Kütle Ay'da da aynıdır: tüplü osiloskop hafif kalkar ama zor durur. Kütleler türünün tipik değeridir, tartılmadı.
	struct FVoice { const TCHAR* Mesh; float Kg; const TCHAR* Hit; const TCHAR* Shake; };
	const FVoice Voices[] = {
		{ TEXT("SM_LN_Fincan"), 0.25f, TEXT("Seramik"), TEXT("Su") },
		{ TEXT("SM_LN_Tas"), 0.05f, TEXT("Tas"), nullptr },
		{ TEXT("SM_AL_Osiloskop"), 18.f, TEXT("Sac"), TEXT("Cam") },
		{ TEXT("SM_AL_Dozimetre"), 3.f, TEXT("Sac"), nullptr },
		{ TEXT("SM_AL_Telsiz"), 0.9f, TEXT("Plastik"), TEXT("Pil") },
		{ TEXT("SM_AL_Kartus"), 1.2f, TEXT("Plastik"), TEXT("Makara") },
		{ TEXT("SM_AL_Tup"), 2.f, TEXT("Sac"), nullptr } };
	const FVoice& VoiceOf(const UStaticMesh* M)
	{
		const FString N = M ? M->GetName() : FString();
		for (const FVoice& V : Voices) { if (N.StartsWith(V.Mesh)) { return V; } }
		return Voices[1];
	}
	// Fincanın içi (cm, modelin ölçüsünden): eksen kulp yüzünden merkezden kaçık; ağız 2.4. Yarıçap yükseklikle açılır.
	const FVector CupAxis(0.0, 0.92, 0.0);
	constexpr double CupRim = 2.35, CupFloor = -1.9, CupFull = 1.25;
	double CupRadius(double Z)
	{
		static const double T[9] = { 1.55, 1.80, 2.03, 2.45, 2.70, 2.89, 3.05, 3.24, 3.45 };      // -2 .. +2, yarım cm arayla
		const double X = FMath::Clamp((Z + 2.0) * 2.0, 0.0, 7.999);
		const int32 I = static_cast<int32>(X);
		return FMath::Lerp(T[I], T[I + 1], X - I);
	}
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
		if (!M->GetBodySetup() || M->GetBodySetup()->AggGeom.GetElementCount() == 0) { UE_LOG(LogTemp, Error, TEXT("[A9] DOKUNMA çarpışması yok, eşya kalkmaz: %s"), R.Mesh); }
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
		FLoose L; L.C = C; L.Home = R.At; L.Kind = R.Kind; L.Yaw = R.Yaw; L.Kg = VoiceOf(M).Kg;
		if (R.Kind == 0)
		{
			UStaticMesh* Disc = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"), nullptr, LOAD_NoWarn | LOAD_Quiet);
			UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Moonbase/Materials/M_LN_Kahve.M_LN_Kahve"), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (Disc && Mat)
			{
				UStaticMeshComponent* D = NewObject<UStaticMeshComponent>(this);
				D->SetStaticMesh(Disc);
				D->SetMobility(EComponentMobility::Movable);
				D->SetupAttachment(Room);
				D->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				D->SetCastShadow(false);
				D->SetLightingChannels(false, true, false);
				D->RegisterComponent();
				D->SetMaterial(0, Mat);
				if (UMaterialInstanceDynamic* I = D->CreateDynamicMaterialInstance(0)) { Glow.Add(I); }
				L.Drink = D;
				L.Fluid.Level = CupFull;
			}
			else { UE_LOG(LogTemp, Error, TEXT("[A9] EKSIK MALZEME: M_LN_Kahve")); }
		}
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
	C->SetMassOverrideInKg(NAME_None, Loose[i].Kg, true);
	Held = i;
	HoldAt = Loose[i].Kg > 6.f ? 78.f : 62.f;
	HandAt = C->GetComponentLocation(); HandV = FVector::ZeroVector;
	HeldRot = FRotator(0.0, Eye->GetActorRotation().Yaw, 0.0).Quaternion().Inverse() * C->GetComponentQuat();
	Voice(TEXT("SW_LN_Kavra"), C->GetComponentLocation(), 0.4f);
	return true;
}

void AA9Lounge::Release(float Push)
{
	if (!Loose.IsValidIndex(Held)) { Held = INDEX_NONE; return; }
	UStaticMeshComponent* C = Loose[Held].C;
	// Eşya elin gerisinden gelir; atış yönünü geciken eşya değil el belirler. Ağır eşya elin hızına yetişemez.
	const double Share = 1.0 / (1.0 + 0.12 * Loose[Held].Kg);
	C->SetPhysicsLinearVelocity(FMath::Lerp(C->GetPhysicsLinearVelocity(), HandV, Share).GetClampedToMaxSize(180.0) + (Eye && Push > 0.f ? Eye->GetActorForwardVector() * Push : FVector::ZeroVector));
	Held = INDEX_NONE;
}

void AA9Lounge::TickProps(float Dt)
{
	for (int32 i = 0; i < Loose.Num(); ++i)
	{
		FLoose& L = Loose[i];
		L.Quiet -= Dt;
		if (!L.C->IsSimulatingPhysics()) { TickDrink(L, Dt); continue; }
		{
			const FVector V = L.C->GetPhysicsLinearVelocity();
			L.Accel = FMath::VInterpTo(L.Accel, ((V - L.LastV) / FMath::Max(Dt, 1.0e-3f)).GetClampedToMaxSize(6000.0), Dt, 22.f);
			L.LastV = V;
		}
		TickDrink(L, Dt);
		if (i == Held && Eye)
		{
			// El: kütleye göre yumuşayan yay. Küçük taş ele yapışır, 18 kiloluk osiloskop geriden gelir ve geç durur. Engelde takılır, içinden geçmez.
			const FVector To = Eye->GetActorLocation() + Eye->GetActorForwardVector() * HoldAt - FVector(0, 0, 4);
			const double Step = FMath::Max(static_cast<double>(Dt), 1.0e-3), W = 18.0 / (1.0 + 0.7 * FMath::Sqrt(L.Kg));
			HandV = FMath::VInterpTo(HandV, ((To - HandAt) / Step).GetClampedToMaxSize(400.0), Dt, 16.f);
			HandAt = To;
			const FVector V = L.C->GetPhysicsLinearVelocity(), Off = (To - L.C->GetComponentLocation()).GetClampedToMaxSize(60.0);
			// Örtük çözüm: düşük kare hızında da taşmaz.
			const double Den = 1.0 + 2.0 * W * Step + W * W * Step * Step;
			const FVector Next = ((V + (Off * W * W + HandV * 2.0 * W) * Step) / Den).GetClampedToMaxSize(420.0);
			L.C->SetPhysicsLinearVelocity(Next);
			// Bilek: eşya bakışa göre yönünü korur, hızlanınca geriye yatar.
			const FVector Lean = FVector::CrossProduct(FVector::UpVector, L.Accel) * (0.00045 * FMath::Min(1.f + L.Kg * 0.15f, 2.5f));
			const FQuat Want = FQuat::MakeFromRotationVector(Lean.GetClampedToMaxSize(0.45)) * FRotator(0.0, Eye->GetActorRotation().Yaw, 0.0).Quaternion() * HeldRot;
			FQuat Turn = Want * L.C->GetComponentQuat().Inverse();
			Turn.EnforceShortestArcWith(FQuat::Identity);
			L.C->SetPhysicsAngularVelocityInRadians((Turn.ToRotationVector() * W * 0.7).GetClampedToMaxSize(9.0));
			// Sallanınca içindeki ses verir: kahve, gevşek pil, bant makarası.
			L.ShakeWait -= Dt;
			const FVoice& Say = VoiceOf(L.C->GetStaticMesh());
			if (Say.Shake && L.ShakeWait <= 0.f && L.Accel.Size() > 900.0 && (!L.Drink || L.Fluid.Level > CupFloor + 0.4))
			{
				L.ShakeWait = 0.28f;
				++Shakes;
				Voice(FString::Printf(TEXT("SW_DK_%s_%d"), Say.Shake, FMath::RandRange(1, 3)), L.C->GetComponentLocation(), FMath::GetMappedRangeValueClamped(FVector2f(900.f, 4000.f), FVector2f(0.10f, 0.45f), static_cast<float>(L.Accel.Size())), FMath::FRandRange(0.95f, 1.06f));
			}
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
		O->C->SetSimulatePhysics(true); O->C->SetEnableGravity(false); O->C->SetLinearDamping(0.05f); O->C->SetAngularDamping(0.4f); O->C->SetMassOverrideInKg(NAME_None, O->Kg, true);
	}
	const float Mass = FMath::Max(L->C->GetMass(), 0.01f), Hard = static_cast<float>(Impulse.Size()) / Mass;     // hız değişimi, cm/s
	if (L->Quiet > 0.f || Hard < 9.f) { return; }
	L->Quiet = 0.09f;
	++Clinks;
	const FVoice& Say = VoiceOf(L->C->GetStaticMesh());
	const bool bOld = L->Kind != 2;
	// Ağır eşya daha pes ve daha dolgun vurur.
	Voice(FString::Printf(TEXT("SW_%s_%s_%d"), bOld ? TEXT("LN") : TEXT("DK"), Say.Hit, FMath::RandRange(1, 3)), Hit.ImpactPoint, FMath::Clamp(FMath::Pow(Hard / 150.f, 0.7f) * (bOld ? 1.f : 1.f + 0.03f * L->Kg), 0.06f, 0.9f), FMath::FRandRange(0.96f, 1.05f) * (bOld ? 1.f : FMath::Pow(FMath::Max(L->Kg, 0.1f), -0.08f)));
}

void AA9Lounge::Voice(const FString& Name, const FVector& At, float Volume, float Tone)
{
	if (!Near)
	{
		Near = NewObject<USoundAttenuation>(this);
		Near->Attenuation.bAttenuate = true;
		Near->Attenuation.bSpatialize = true;
		Near->Attenuation.AttenuationShape = EAttenuationShape::Sphere;
		Near->Attenuation.AttenuationShapeExtents = FVector(90.f);
		Near->Attenuation.FalloffDistance = 620.f;
		A9Acoustics::Send(Near->Attenuation);
	}
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Moonbase/Audio/%s.%s"), *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		UGameplayStatics::PlaySoundAtLocation(this, S, At, Volume * UA9RadioSubsystem::Ambient(this), Tone, 0.f, Near);
	}
	else { UE_LOG(LogTemp, Warning, TEXT("[A9] EKSIK SES: %s"), *Name); }
}

void AA9Lounge::TickDrink(FLoose& L, float Dt)
{
	if (!L.Drink) { return; }
	const FTransform T(L.C->GetComponentQuat(), L.C->GetComponentLocation());
	const FVector Axis = T.GetUnitAxis(EAxis::Z);
	const bool bLoose = L.C->IsSimulatingPhysics() && L.C->IsAnyRigidBodyAwake();
	const double R = CupRadius(L.Fluid.Level), Depth = L.Fluid.Level - CupFloor;
	if (Depth > 0.25) { L.Fluid.Step(FVector(0, 0, -MoonG) - (bLoose ? L.Accel : FVector::ZeroVector), Axis, R, Depth, CupRim, FMath::Min(Dt, 0.05f)); }
	const bool bAny = L.Fluid.Level - CupFloor > 0.25;
	if (L.Drink->IsVisible() != bAny) { L.Drink->SetVisibility(bAny); }
	if (!bAny) { return; }
	// Eğik yüzeyin kesiti elipstir: eğim yönünde 1/cos kadar uzar.
	const FVector N = L.Fluid.Up;
	const double C = FMath::Clamp(FVector::DotProduct(N, Axis), 0.35, 1.0);
	FVector Side = FVector::CrossProduct(Axis, N);
	Side = Side.SizeSquared() > 1.0e-6 ? Side.GetSafeNormal() : T.GetUnitAxis(EAxis::Y);
	const FQuat Q = FRotationMatrix::MakeFromZY(N, Side).ToQuat();
	const double Size = R * 2.0 / 100.0 * 0.995;
	L.Drink->SetWorldLocationAndRotation(T.TransformPositionNoScale(CupAxis + FVector(0, 0, L.Fluid.Level)) - N * 0.02, Q);
	L.Drink->SetWorldScale3D(FVector(Size / C, Size, 0.0004));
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
	const FLoose* Cup = Loose.IsValidIndex(Held) && Loose[Held].Drink ? &Loose[Held] : Loose.FindByPredicate([](const FLoose& X) { return X.Drink != nullptr; });
	return FString::Printf(TEXT("eşya %d, bakılan %s, elde %s (%.0f %.0f %.0f), serbest %d, uyanık %d, en alçak %.1f cm, ses %d, sallama %d, sıvı %.1f derece / %.1f cm, t=%.2f"), Loose.Num(), A == INDEX_NONE ? TEXT("-") : *Loose[A].C->GetStaticMesh()->GetName(), Held == INDEX_NONE ? TEXT("-") : *Loose[Held].C->GetStaticMesh()->GetName(), H.X, H.Y, H.Z, Free, Awake, Free ? Low : 0.0, Clinks, Shakes, Cup ? FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Cup->Fluid.Up.Z, -1.0, 1.0))) : 0.0, Cup ? Cup->Fluid.Level : 0.0, GetWorld()->GetTimeSeconds());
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
	for (FLoose& L : Loose) { if (L.Drink && !L.C->IsSimulatingPhysics()) { L.Fluid = FA9Slosh(); L.Fluid.Level = CupFull; } }   // masadaki fincan her oturuşta dolu
	Before = PC->GetViewTarget();
	Eye->Tags.AddUnique(AAstronautPawn::AwayTag);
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
			Voice(Name, GetActorTransform().TransformPositionNoScale(FVector(102, 0, 75)), 0.10f * RattlePower * FMath::Min(RattleLeft, 1.f), FMath::FRandRange(1.0f, 1.12f));
			for (FLoose& L : Loose) { if (L.Drink) { L.Fluid.Spin += FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), 0.f) * 0.9f * RattlePower; } }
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
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("Lounge"), {
				{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), TEXT("Stand up") },
				{ { EKeys::Gamepad_RightX }, TEXT("MOUSE"), TEXT("Look around") },
				{ { EKeys::Gamepad_FaceButton_Left }, TEXT("A / D"), TEXT("Other chair") },
				{ { EKeys::Gamepad_FaceButton_Top }, TEXT("L"), TEXT("Lights") },
				{ { EKeys::Gamepad_RightTrigger }, TEXT("LMB"), TEXT("Pick up") } }, 2);
		}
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
