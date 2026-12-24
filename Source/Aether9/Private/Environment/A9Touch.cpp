// A9Touch.cpp

#include "Environment/A9Touch.h"

#include "Camera/CameraActor.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "PhysicsEngine/BodySetup.h"
#include "Audio/A9AcousticsSubsystem.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

namespace
{
	constexpr float Reach = 210.f;
	// Kütleler türünün tipik değeridir, tartılmadı.
	const UA9Touch::FKind Kinds[] = {
		{ TEXT("SM_LN_Fincan"), 0.25f, TEXT("LN_Seramik"), TEXT("Su") },
		{ TEXT("SM_LN_Tas"), 0.05f, TEXT("LN_Tas"), nullptr },
		{ TEXT("SM_AL_Osiloskop"), 18.f, TEXT("DK_Sac"), TEXT("Cam") },
		{ TEXT("SM_AL_Dozimetre"), 3.f, TEXT("DK_Sac"), nullptr },
		{ TEXT("SM_AL_Telsiz"), 0.9f, TEXT("DK_Plastik"), TEXT("Pil") },
		{ TEXT("SM_AL_Kartus"), 1.2f, TEXT("DK_Plastik"), TEXT("Makara") },
		{ TEXT("SM_AL_Tup"), 2.f, TEXT("DK_Sac"), nullptr },
		{ TEXT("SM_A9_WS_HandTools_Kit"), 4.f, TEXT("DK_Sac"), TEXT("Pil") } };
}

const UA9Touch::FKind* UA9Touch::KindOf(const FString& Mesh)
{
	for (const FKind& K : Kinds) { if (Mesh.StartsWith(K.Mesh)) { return &K; } }
	return nullptr;
}

void UA9Touch::Solid(const FBox& Local)
{
	UBoxComponent* B = NewObject<UBoxComponent>(GetOwner());
	B->SetBoxExtent(Local.GetExtent());
	B->SetupAttachment(this);
	B->SetRelativeLocation(Local.GetCenter());
	B->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	B->SetCollisionObjectType(ECC_WorldStatic);
	B->SetCollisionResponseToAllChannels(ECR_Ignore);
	B->SetCollisionResponseToChannel(ECC_PhysicsBody, ECR_Block);
	B->SetHiddenInGame(true);
	B->RegisterComponent();
	Kept.Add(B);
}

int32 UA9Touch::Put(const TCHAR* Path, const FVector& Local, const FRotator& Turn)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	const FKind* K = M ? KindOf(M->GetName()) : nullptr;
	if (!K) { UE_LOG(LogTemp, Warning, TEXT("[A9] DOKUNMA eşyası yok: %s"), Path); return INDEX_NONE; }
	if (!M->GetBodySetup() || M->GetBodySetup()->AggGeom.GetElementCount() == 0) { UE_LOG(LogTemp, Error, TEXT("[A9] DOKUNMA çarpışması yok, eşya kalkmaz: %s"), Path); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(GetOwner());
	C->SetStaticMesh(M);
	C->SetMobility(EComponentMobility::Movable);
	C->SetCastShadow(false);
	C->SetLightingChannels(false, true, false);
	C->SetupAttachment(this);
	C->SetRelativeLocationAndRotation(Local, Turn);
	C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	C->SetCollisionObjectType(ECC_PhysicsBody);
	C->SetCollisionResponseToAllChannels(ECR_Ignore);
	C->SetCollisionResponseToChannel(ECC_WorldStatic, ECR_Block);
	C->SetCollisionResponseToChannel(ECC_PhysicsBody, ECR_Block);
	C->SetNotifyRigidBodyCollision(true);
	C->RegisterComponent();
	C->OnComponentHit.AddDynamic(this, &UA9Touch::OnHit);
	Kept.Add(C);
	FItem I;
	I.C = C; I.Kind = K; I.Home = Local; I.Turn = Turn;
	return Items.Add(I);
}

void UA9Touch::Light(int32 Item, const FVector3f (&Six)[6])
{
	if (!Items.IsValidIndex(Item)) { return; }
	for (int32 k = 0; k < 6; ++k) { Items[Item].C->SetCustomPrimitiveDataVector3(k * 3, FVector(Six[k])); }
	Items[Item].C->SetCustomPrimitiveDataFloat(18, 1.f);
}

void UA9Touch::Wake(FItem& I)
{
	if (I.C->IsSimulatingPhysics()) { I.C->WakeRigidBody(); return; }
	I.C->SetSimulatePhysics(true);
	I.C->SetEnableGravity(false);                      // dünyanın yerçekimi değil, odanınki
	I.C->SetLinearDamping(Gravity > 1.f ? 0.05f : 0.02f);
	I.C->SetAngularDamping(Gravity > 1.f ? 0.4f : 0.05f);
	I.C->BodyInstance.SetUseCCD(true);
	I.C->SetMassOverrideInKg(NAME_None, I.Kind->Kg, true);
}

int32 UA9Touch::Aim(const ACameraActor* Eye) const
{
	if (!Eye) { return INDEX_NONE; }
	const FVector From = Eye->GetActorLocation(), Dir = Eye->GetActorForwardVector();
	int32 Best = INDEX_NONE;
	double Score = 0.955;
	for (int32 i = 0; i < Items.Num(); ++i)
	{
		const FVector D = Items[i].C->Bounds.Origin - From;
		if (D.Size() > Reach) { continue; }
		const double Q = FVector::DotProduct(D.GetSafeNormal(), Dir);
		if (Q > Score) { Score = Q; Best = i; }
	}
	return Best;
}

bool UA9Touch::Grab(const ACameraActor* Eye)
{
	if (Held != INDEX_NONE) { Release(); return true; }
	const int32 i = Aim(Eye);
	if (i == INDEX_NONE) { return false; }
	FItem& I = Items[i];
	Wake(I);
	Held = i;
	HoldAt = I.Kind->Kg > 6.f ? 78.f : 62.f;
	HandAt = I.C->GetComponentLocation();
	HandV = FVector::ZeroVector;
	HeldTurn = FRotator(0.0, Eye->GetActorRotation().Yaw, 0.0).Quaternion().Inverse() * I.C->GetComponentQuat();
	Voice(TEXT("LN_Kavra"), HandAt, 0.4f, 1.f);
	return true;
}

void UA9Touch::Release(const FVector& Push)
{
	if (Items.IsValidIndex(Held))
	{
		// Atış yönünü geciken eşya değil el belirler; ağır eşya elin hızına yetişemez.
		UStaticMeshComponent* C = Items[Held].C;
		const double Share = 1.0 / (1.0 + 0.12 * Items[Held].Kind->Kg);
		C->SetPhysicsLinearVelocity(FMath::Lerp(C->GetPhysicsLinearVelocity(), HandV, Share).GetClampedToMaxSize(180.0) + Push * Share);
	}
	Held = INDEX_NONE;
}

void UA9Touch::Work(float Dt, const ACameraActor* Eye)
{
	const double Step = FMath::Clamp(static_cast<double>(Dt), 1.0e-3, 0.1);
	for (int32 i = 0; i < Items.Num(); ++i)
	{
		FItem& I = Items[i];
		I.Quiet -= Dt;
		I.Shake -= Dt;
		if (!I.C->IsSimulatingPhysics()) { continue; }
		const FVector V = I.C->GetPhysicsLinearVelocity();
		I.Accel = FMath::VInterpTo(I.Accel, ((V - I.LastV) / Step).GetClampedToMaxSize(6000.0), Dt, 22.f);
		I.LastV = V;
		if (i == Held && Eye)
		{
			const FVector To = Eye->GetActorLocation() + Eye->GetActorForwardVector() * HoldAt - FVector(0, 0, 4);
			const double W = Grip(I.Kind->Kg), Den = 1.0 + 2.0 * W * Step + W * W * Step * Step;
			HandV = FMath::VInterpTo(HandV, ((To - HandAt) / Step).GetClampedToMaxSize(400.0), Dt, 16.f);
			HandAt = To;
			const FVector Off = (To - I.C->GetComponentLocation()).GetClampedToMaxSize(60.0);
			I.C->SetPhysicsLinearVelocity(((V + (Off * W * W + HandV * 2.0 * W) * Step) / Den).GetClampedToMaxSize(420.0));
			const FVector Lean = FVector::CrossProduct(FVector::UpVector, I.Accel) * (0.00045 * FMath::Min(1.f + I.Kind->Kg * 0.15f, 2.5f));
			FQuat Turn = FQuat::MakeFromRotationVector(Lean.GetClampedToMaxSize(0.45)) * FRotator(0.0, Eye->GetActorRotation().Yaw, 0.0).Quaternion() * HeldTurn * I.C->GetComponentQuat().Inverse();
			Turn.EnforceShortestArcWith(FQuat::Identity);
			I.C->SetPhysicsAngularVelocityInRadians((Turn.ToRotationVector() * W * 0.7).GetClampedToMaxSize(9.0));
			if (I.Kind->Shake && I.Shake <= 0.f && I.Accel.Size() > 900.0)
			{
				I.Shake = 0.28f;
				++Shakes;
				Voice(*(FString(TEXT("DK_")) + I.Kind->Shake), I.C->GetComponentLocation(), FMath::GetMappedRangeValueClamped(FVector2f(900.f, 4000.f), FVector2f(0.10f, 0.45f), static_cast<float>(I.Accel.Size())), FMath::FRandRange(0.95f, 1.05f));
			}
			if (FVector::Dist(To, I.C->GetComponentLocation()) > 150.0) { Release(); }
		}
		else if (Gravity > 1.f && I.C->IsAnyRigidBodyAwake())
		{
			I.Still = V.Size() < 2.0 && I.C->GetPhysicsAngularVelocityInDegrees().Size() < 6.0 ? I.Still + Dt : 0.f;
			if (I.Still > 0.8f) { I.C->PutRigidBodyToSleep(); I.Still = 0.f; }
			else { I.C->AddForce(FVector(0, 0, -Gravity), NAME_None, true); }
		}
		// Güvenlik ağı: odadan çıkan eşya yerine döner.
		if (FVector::Dist(I.C->GetComponentLocation(), GetComponentTransform().TransformPosition(I.Home)) > 900.0)
		{
			if (i == Held) { Held = INDEX_NONE; }
			I.C->SetSimulatePhysics(false);
			I.C->AttachToComponent(this, FAttachmentTransformRules::KeepWorldTransform);
			I.C->SetRelativeLocationAndRotation(I.Home, I.Turn);
		}
	}
}

void UA9Touch::OnHit(UPrimitiveComponent* Mine, AActor*, UPrimitiveComponent* Other, FVector Impulse, const FHitResult& Hit)
{
	FItem* I = Items.FindByPredicate([Mine](const FItem& X) { return X.C == Mine; });
	if (!I || !I->C->IsSimulatingPhysics()) { return; }
	if (FItem* O = Items.FindByPredicate([Other](const FItem& X) { return X.C == Other; }); O && !O->C->IsSimulatingPhysics()) { Wake(*O); }
	const float Hard = static_cast<float>(Impulse.Size()) / FMath::Max(I->Kind->Kg, 0.01f);      // hız değişimi, cm/s
	if (I->Quiet > 0.f || Hard < 9.f) { return; }
	I->Quiet = 0.09f;
	++Hits;
	Voice(I->Kind->Hit, Hit.ImpactPoint, FMath::Clamp(FMath::Pow(Hard / 150.f, 0.7f) * (1.f + 0.03f * I->Kind->Kg), 0.06f, 0.9f), FMath::FRandRange(0.96f, 1.05f) * (1.f - 0.012f * FMath::Min(I->Kind->Kg, 18.f)));
}

void UA9Touch::Voice(const TCHAR* Material, const FVector& At, float Volume, float Pitch)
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
	const FString One = FString::Printf(TEXT("SW_%s"), Material), Name = One.EndsWith(TEXT("Kavra")) ? One : FString::Printf(TEXT("%s_%d"), *One, FMath::RandRange(1, 3));
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Moonbase/Audio/%s.%s"), *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySoundAtLocation(this, S, At, Volume, Pitch, 0.f, Near); }
	else { UE_LOG(LogTemp, Warning, TEXT("[A9] EKSIK SES: %s"), *Name); }
}

FString UA9Touch::State() const
{
	int32 Free = 0;
	for (const FItem& I : Items) { Free += I.C->IsSimulatingPhysics() ? 1 : 0; }
	return FString::Printf(TEXT("eşya %d, serbest %d, elde %s, çarpma %d, sallama %d, g %.0f"), Items.Num(), Free, Items.IsValidIndex(Held) ? Items[Held].Kind->Mesh : TEXT("-"), Hits, Shakes, Gravity);
}

bool UA9Touch::SelfTest(FString& Out)
{
	// Tablo: her eşyanın kütlesi ve sesi var. El: hafif eşya hızlı, ağır eşya yavaş izler; yay hiçbir kare hızında taşmaz.
	bool bOk = true;
	for (const FKind& K : Kinds) { bOk &= K.Kg > 0.f && K.Hit != nullptr && KindOf(K.Mesh) == &K; }
	auto Settle = [](double Kg, double Step)
	{
		double X = 0.0, V = 0.0, T = 0.0, Over = 0.0;
		const double W = Grip(Kg);
		for (; T < 5.0 && FMath::Abs(30.0 - X) > 0.6; T += Step) { V = (V + (30.0 - X) * W * W * Step) / (1.0 + 2.0 * W * Step + W * W * Step * Step); X += V * Step; Over = FMath::Max(Over, X - 30.0); }
		return FVector2D(T, Over);
	};
	const FVector2D Cup = Settle(0.25, 1.0 / 60.0), Scope = Settle(18.0, 1.0 / 60.0), Slow = Settle(0.25, 1.0 / 20.0);
	bOk &= Cup.X < 0.6 && Scope.X > Cup.X * 1.8 && Scope.X < 2.5 && Cup.Y < 0.7 && Scope.Y < 0.7 && Slow.Y < 0.7 && !KindOf(TEXT("SM_Bilinmeyen"));
	Out = FString::Printf(TEXT("%d eşya; el 30 cm'yi fincanla %.2f sn, 18 kg ile %.2f sn izler, taşma %.2f cm"), static_cast<int32>(UE_ARRAY_COUNT(Kinds)), Cup.X, Scope.X, FMath::Max3(Cup.Y, Scope.Y, Slow.Y));
	return bOk;
}
