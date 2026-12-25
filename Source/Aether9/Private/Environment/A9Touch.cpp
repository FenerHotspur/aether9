// A9Touch.cpp

#include "Environment/A9Touch.h"

#include "Camera/CameraActor.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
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
		{ TEXT("SM_A9_WS_HandTools_Kit"), 4.f, TEXT("DK_Sac"), TEXT("Pil") },
		{ TEXT("SM_A9_SG_Sigorta"), 0.12f, TEXT("LN_Seramik"), nullptr },
		{ TEXT("SM_A9_SG_Kagit"), 0.02f, TEXT("DK_Kagit"), TEXT("Kagit") },
		{ TEXT("SM_MG_Folyo"), 1.6f, TEXT("DK_Folyo"), TEXT("Folyo"), true },
		{ TEXT("SM_MG_Aku"), 14.f, TEXT("DK_Sac"), nullptr },
		{ TEXT("SM_MG_Lamba"), 1.1f, TEXT("DK_Plastik"), nullptr },
		{ TEXT("SM_A9_SG_Tel"), 0.02f, TEXT("DK_Pil"), nullptr },
		{ TEXT("SM_SL_Fener"), 0.45f, TEXT("DK_Pil"), nullptr, false, true },
		{ TEXT("SM_SL_Anahtar"), 0.34f, TEXT("DK_Celik"), nullptr },
		{ TEXT("SM_SL_Tornavida"), 0.18f, TEXT("DK_Celik"), nullptr },
		{ TEXT("SM_SL_Cekic"), 0.72f, TEXT("DK_Celik"), nullptr },
		{ TEXT("SM_SL_Yagdanlik"), 0.42f, TEXT("DK_Sac"), TEXT("Su") },
		{ TEXT("SM_SL_Baret"), 0.45f, TEXT("DK_Plastik"), nullptr },
		{ TEXT("SM_SL_Kupa"), 0.22f, TEXT("DK_Sac"), nullptr } };
}

const UA9Touch::FKind* UA9Touch::KindOf(const FString& Mesh)
{
	for (const FKind& K : Kinds) { if (Mesh.StartsWith(K.Mesh)) { return &K; } }
	return nullptr;
}

void UA9Touch::Solid(const FBox& Local, double Yaw)
{
	UBoxComponent* B = NewObject<UBoxComponent>(GetOwner());
	B->SetBoxExtent(Local.GetExtent());
	B->SetupAttachment(this);
	B->SetRelativeLocation(Local.GetCenter());
	if (Yaw != 0.0) { B->SetRelativeRotation(FRotator(0.0, Yaw, 0.0)); }      // kutunun kendi ortasında döner
	B->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	B->SetCollisionObjectType(ECC_WorldStatic);
	B->SetCollisionResponseToAllChannels(ECR_Ignore);
	B->SetCollisionResponseToChannel(ECC_PhysicsBody, ECR_Block);
	B->SetHiddenInGame(true);
	B->RegisterComponent();
	Kept.Add(B);
}

void UA9Touch::ClearSolids()
{
	for (UPrimitiveComponent* C : Kept) { if (IsValid(C) && C->IsA<UBoxComponent>()) { C->DestroyComponent(); } }
	Kept.Reset(); Items.Reset(); Sockets.Reset(); Held = INDEX_NONE;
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

void UA9Touch::Power(float Level)
{
	for (auto& X : Items) { if (X.C) { X.C->SetCustomPrimitiveDataFloat(18, Level); } }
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
	if (Held != INDEX_NONE) { Release(FVector::ZeroVector, Eye); return true; }
	const int32 i = Aim(Eye);
	if (i == INDEX_NONE) { return false; }
	FItem& I = Items[i];
	const int32 Was = I.Socket;
	I.Socket = INDEX_NONE; I.bSliding = false; I.bMoved = true;
	Wake(I);
	Held = i;
	if (Was != INDEX_NONE) { Voice(TEXT("DK_Sigorta"), I.C->GetComponentLocation(), 0.55f, 1.12f); if (OnSocket) { OnSocket(Was, INDEX_NONE); } }
	HoldAt = I.Kind->Kg > 6.f ? 78.f : 62.f;
	HandAt = I.C->GetComponentLocation();
	HandV = FVector::ZeroVector;
	HeldTurn = FRotator(0.0, Eye->GetActorRotation().Yaw, 0.0).Quaternion().Inverse() * I.C->GetComponentQuat();
	if (I.Kind->bStand || I.Kind->bLook) { HeldTurn = FQuat::Identity; }        // yüzü bakışla aynı yöne döner: aynayı gözünle nişanlarsın
	Voice(TEXT("LN_Kavra"), HandAt, 0.4f, 1.f);
	return true;
}

void UA9Touch::Release(const FVector& Push, const ACameraActor* Eye)
{
	if (Items.IsValidIndex(Held))
	{
		if (const int32 S = Push.IsNearlyZero() ? FreeSocket(Items[Held], Eye) : INDEX_NONE; S != INDEX_NONE)
		{
			// Yuvaya kayar: yer ve ses Work içinde tamamlanır.
			FItem& I = Items[Held];
			I.C->SetSimulatePhysics(false);
			I.C->AttachToComponent(this, FAttachmentTransformRules::KeepWorldTransform);
			I.Socket = S; I.bSliding = true;
			Held = INDEX_NONE;
			return;
		}
		if (Items[Held].Kind->bStand && Eye && HandV.Size() < 60.0)
		{
			// Ayağını açar ve bırakıldığı yönde kalır.
			UStaticMeshComponent* F = Items[Held].C;
			F->SetSimulatePhysics(false);
			F->AttachToComponent(this, FAttachmentTransformRules::KeepWorldTransform);
			Voice(TEXT("DK_Sac"), F->GetComponentLocation(), 0.3f, 1.3f);
			Held = INDEX_NONE;
			return;
		}
		// Atış yönünü geciken eşya değil el belirler; ağır eşya elin hızına yetişemez.
		UStaticMeshComponent* C = Items[Held].C;
		const double Share = 1.0 / (1.0 + 0.12 * Items[Held].Kind->Kg);
		C->SetPhysicsLinearVelocity(FMath::Lerp(C->GetPhysicsLinearVelocity(), HandV, Share).GetClampedToMaxSize(Throw) + Push * Share);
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
		if (I.bSliding && Sockets.IsValidIndex(I.Socket))
		{
			const FSocket& S = Sockets[I.Socket];
			const float K = 1.f - FMath::Exp(-Dt * 16.f);
			const FVector To = FMath::Lerp(I.C->GetRelativeLocation(), S.At, K);
			I.C->SetRelativeLocationAndRotation(To, FQuat::Slerp(I.C->GetRelativeRotation().Quaternion(), S.Turn.Quaternion(), K));
			if (FVector::Dist(To, S.At) < 0.4) { const int32 At = I.Socket; Seat(i, At); Voice(TEXT("DK_Sigorta"), I.C->GetComponentLocation(), 0.8f, 0.95f); if (OnSocket) { OnSocket(At, i); } }
			continue;
		}
		const FVector Draught = Wind && I.Socket == INDEX_NONE ? Wind(i, I.C->GetComponentLocation()) : FVector::ZeroVector;
		if (!I.C->IsSimulatingPhysics()) { if (Draught.Size() > Gravity * 1.2 && Gravity > 1.f) { Wake(I); I.bMoved = true; } else { continue; } }
		if (i != Held && Draught.SizeSquared() > 25.0)
		{
			I.Still = 0.f;
			I.C->WakeRigidBody();
			I.C->AddForce(Draught, NAME_None, true);
			// Deliğe varan eşyayı basınç farkı yerine çeker.
			if (const int32 S = Draught.Size() > Gravity * 1.5 ? FreeSocket(I, nullptr) : INDEX_NONE; S != INDEX_NONE)
			{
				I.C->SetSimulatePhysics(false);
				I.C->AttachToComponent(this, FAttachmentTransformRules::KeepWorldTransform);
				I.Socket = S; I.bSliding = true;
				continue;
			}
		}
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
			// Akımdaki kağıt: üstten tutulur, altı akıma gider ve çırpınır.
			const double Pull = FMath::Atan(Draught.Size() / FMath::Max(Gravity, 20.f));
			const FVector Sway = Draught.IsNearlyZero(1.0) ? FVector::ZeroVector : FVector::CrossProduct(Draught.GetSafeNormal(), FVector::UpVector) * (Pull * (1.0 + 0.35 * FMath::Sin(GetWorld()->GetTimeSeconds() * 31.0)));
			FQuat Turn = FQuat::MakeFromRotationVector(Lean.GetClampedToMaxSize(0.45) + Sway.GetClampedToMaxSize(1.2)) * (I.Kind->bStand || I.Kind->bLook ? Eye->GetActorQuat() : FRotator(0.0, Eye->GetActorRotation().Yaw, 0.0).Quaternion()) * HeldTurn * I.C->GetComponentQuat().Inverse();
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
		if (FVector::Dist(I.C->GetComponentLocation(), GetComponentTransform().TransformPosition(I.Home)) > Range || GetComponentTransform().InverseTransformPosition(I.C->GetComponentLocation()).Z < Bottom)
		{
			if (i == Held) { Held = INDEX_NONE; }
			I.C->SetSimulatePhysics(false);
			I.C->AttachToComponent(this, FAttachmentTransformRules::KeepWorldTransform);
			I.C->SetRelativeLocationAndRotation(I.Home, I.Turn);
			I.bMoved = false;
		}
	}
}

// ---------------------------------------------------------------- yuva ve hatırlama
int32 UA9Touch::Socket(const FVector& Local, const FRotator& Turn, const TCHAR* Kind)
{
	FSocket S;
	S.At = Local; S.Turn = Turn; S.Kind = Kind;
	return Sockets.Add(S);
}

int32 UA9Touch::InSocket(int32 Which) const { return Which < 0 ? INDEX_NONE : Items.IndexOfByPredicate([Which](const FItem& I) { return I.Socket == Which; }); }

int32 UA9Touch::FreeSocket(const FItem& I, const ACameraActor* Eye) const
{
	// Eşya yuvaya yakınsa ya da bakış yuvadan geçiyorsa: insan eli son santimetreyi kendi bulur.
	int32 Best = INDEX_NONE;
	double Near2 = 15.0;
	for (int32 s = 0; s < Sockets.Num(); ++s)
	{
		if (Sockets[s].bShut || (!Sockets[s].Kind.IsEmpty() && !FString(I.Kind->Mesh).StartsWith(Sockets[s].Kind)) || InSocket(s) != INDEX_NONE) { continue; }
		const FVector At = GetComponentTransform().TransformPosition(Sockets[s].At);
		double D = FVector::Dist(At, I.C->GetComponentLocation());
		if (Eye && FVector::Dist(At, Eye->GetActorLocation()) < Reach) { D = FMath::Min(D, FMath::PointDistToLine(At, Eye->GetActorForwardVector(), Eye->GetActorLocation()) * 1.6); }
		if (D < Near2) { Near2 = D; Best = s; }
	}
	return Best;
}

void UA9Touch::Seat(int32 Item, int32 S)
{
	if (!Items.IsValidIndex(Item) || !Sockets.IsValidIndex(S)) { return; }
	FItem& I = Items[Item];
	if (I.C->IsSimulatingPhysics()) { I.C->SetSimulatePhysics(false); I.C->AttachToComponent(this, FAttachmentTransformRules::KeepWorldTransform); }
	I.C->SetRelativeLocationAndRotation(Sockets[S].At, Sockets[S].Turn);
	I.Socket = S; I.bSliding = false; I.bMoved = true;
}

void UA9Touch::Hand(int32 Item, const ACameraActor* Eye)
{
	if (!Items.IsValidIndex(Item) || !Eye) { return; }
	Held = INDEX_NONE;
	const int32 Was = Items[Item].Socket;
	Items[Item].Socket = INDEX_NONE; Items[Item].bSliding = false; Items[Item].bMoved = true;
	Items[Item].C->SetWorldLocationAndRotation(Eye->GetActorLocation() + Eye->GetActorForwardVector() * 60.0, FRotator(0.0, Eye->GetActorRotation().Yaw + 180.0, 0.0), false, nullptr, ETeleportType::TeleportPhysics);
	if (Was != INDEX_NONE && OnSocket) { OnSocket(Was, INDEX_NONE); }
	Wake(Items[Item]);
	Held = Item; HoldAt = 62.f; HandAt = Items[Item].C->GetComponentLocation(); HandV = FVector::ZeroVector;
	HeldTurn = Items[Item].Kind->bStand || Items[Item].Kind->bLook ? FQuat::Identity : FRotator(0.0, 180.0, 0.0).Quaternion();
}

void UA9Touch::Drop(int32 Which)
{
	const int32 i = InSocket(Which);
	if (i == INDEX_NONE) { return; }
	Items[i].Socket = INDEX_NONE; Items[i].bSliding = false;
	Wake(Items[i]);
}

void UA9Touch::SetMark(int32 Item, uint8 NewMark, const TCHAR* Mesh)
{
	if (!Items.IsValidIndex(Item)) { return; }
	Items[Item].Mark = NewMark;
	if (UStaticMesh* M = Mesh ? LoadObject<UStaticMesh>(nullptr, Mesh, nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr) { Items[Item].C->SetStaticMesh(M); }
}

void UA9Touch::Remember()
{
	if (Room.IsNone()) { return; }
	TArray<FA9ThingSave>& All = A9LunarMemory::Get().Things;
	All.RemoveAll([this](const FA9ThingSave& X) { return X.Room == Room; });
	for (int32 i = 0; i < Items.Num() && i < 255; ++i)
	{
		const FItem& I = Items[i];
		if (!I.bMoved && I.Mark == 0) { continue; }
		FA9ThingSave X;
		X.Room = Room; X.Item = static_cast<uint8>(i); X.Socket = static_cast<int8>(I.Socket); X.Mark = I.Mark;
		// Eldeki eşya kapıda bırakılmaz: yerine döner.
		X.At = i == Held ? I.Home : GetComponentTransform().InverseTransformPosition(I.C->GetComponentLocation());
		X.Turn = i == Held ? I.Turn : GetComponentTransform().InverseTransformRotation(I.C->GetComponentQuat()).Rotator();
		All.Add(X);
	}
	if (All.Num() > 200) { All.RemoveAt(0, All.Num() - 200); }
}

void UA9Touch::Recall()
{
	// Önce kayıttaki eşyalar yuvalarından çıkar: yoksa kendi yuvasına geri konmuş sigorta, yuvayı dolu sanıp dışarıda kalıyordu.
	for (const FA9ThingSave& X : A9LunarMemory::Get().Things) { if (X.Room == Room && Items.IsValidIndex(X.Item)) { Items[X.Item].Socket = INDEX_NONE; } }
	for (const FA9ThingSave& X : A9LunarMemory::Get().Things)
	{
		if (X.Room != Room || !Items.IsValidIndex(X.Item)) { continue; }
		FItem& I = Items[X.Item];
		I.Mark = X.Mark;
		if (Sockets.IsValidIndex(X.Socket) && InSocket(X.Socket) == INDEX_NONE) { Seat(X.Item, X.Socket); continue; }
		I.Socket = INDEX_NONE;
		const bool bSane = !X.At.ContainsNaN() && !X.Turn.ContainsNaN() && FVector::Dist(X.At, I.Home) < Range;
		I.C->SetRelativeLocationAndRotation(bSane ? X.At : I.Home, bSane ? X.Turn : I.Turn);
		I.bMoved = bSane;
	}
}

void UA9Touch::OnHit(UPrimitiveComponent* Mine, AActor*, UPrimitiveComponent* Other, FVector Impulse, const FHitResult& Hit)
{
	FItem* I = Items.FindByPredicate([Mine](const FItem& X) { return X.C == Mine; });
	if (!I || !I->C->IsSimulatingPhysics()) { return; }
	if (FItem* O = Items.FindByPredicate([Other](const FItem& X) { return X.C == Other; }); O && O->Socket == INDEX_NONE && !O->C->IsSimulatingPhysics()) { Wake(*O); O->bMoved = true; }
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
