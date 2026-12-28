// A9Crane.cpp : dönüş, bom, kanca, dört ayak, sarkaç ve yük.
#include "Florida/A9Crane.h"
#include "Haptics/A9Haptics.h"
#include "Core/Aether9CVars.h"
#include "Florida/A9Birds.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Florida/A9Lowboy.h"
#include "Florida/A9Walker.h"
#include "HAL/IConsoleManager.h"
#include "InputActionValue.h"
#include "Kismet/GameplayStatics.h"
#include "Media/A9MediaSet.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Crane, Log, All);

namespace
{
	const TCHAR* const CraneRoot = TEXT("/Game/Florida/AgirKurtarma/");
	constexpr double BlockKg = 320.0, HookDrop = 0.68, SlewMax = 4.0, BoomMax = 1.6, CableMax = 0.32;      // kg; bloktan kancaya m; derece/sn; derece/sn; m/sn. Hızlar KABUL (25 tonluk sınıf)
	const FVector BoomFoot(-263, 0, 192), SlewAt(-355, 0, 0), RoofAt(-470, 0, 408);
	constexpr double BoomLong = 1218.0, Counter = 6000.0 * 2.6;      // karşı ağırlık (kg·m): 6 t, eksenin 2,6 m gerisinde. Tahmindir, REALISM_REGISTER
	UStaticMeshComponent* Piece(AActor* Of, USceneComponent* On, const TCHAR* Name, const FVector& At)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(CraneRoot) + Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Crane, Error, TEXT("[A9] EKSIK MODEL: %s"), Name); }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Of); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(On); C->SetRelativeLocation(At); C->RegisterComponent();
		return C;
	}
}

AA9Cargo::AA9Cargo()
{
	Box = CreateDefaultSubobject<UBoxComponent>(TEXT("Kutu")); RootComponent = Box; Box->SetMobility(EComponentMobility::Movable);
	Box->SetBoxExtent(FVector(200, 160, 195)); Box->SetCollisionProfileName(TEXT("BlockAllDynamic"));
}

/** Yayımlanmış: yükseklik 8,53 m, üst çap 3,91 m, alt çap 6,60 m, 1.840 kg. Kaldırma çerçevesi ve örtüler 480 kg, askı 3,2 m: KABUL. */
void AA9Cargo::Cone()
{
	Kind = 1; Kg = 2320.0; Mid = 426.0; Ring = 1190.0; MassUp = 380.0; WindM2 = 30.0; Half = FVector2D(230, 230); Box->SetBoxExtent(FVector(235, 235, 426)); for (int32 i = 0; i < 4; ++i) { Lug[i] = FVector((i < 2 ? -1.0 : 1.0) * 132.0, (i % 2 ? 1.0 : -1.0) * 132.0, 868.0); }
}

/** Kök kutunun ortasıdır; modeller tabandan (yer z=0) ölçülüdür. */
void AA9Cargo::BeginPlay()
{
	Super::BeginPlay();
	if (Kind == 1) { Piece(this, Box, TEXT("SM_KN_Koni"), FVector(0, 0, -Mid)); return; }      // helikopterin altında doğar, yere oturtulmaz
	for (const TCHAR* K : { TEXT("SM_F1_Araba"), TEXT("SM_F1_Motor"), TEXT("SM_F1_Agiz_Kapak") }) { Piece(this, Box, K, FVector(0, 0, -200)); }
	FHitResult H; FCollisionQueryParams Q(NAME_None, true, this);      // yere oturur
	if (GetWorld()->LineTraceSingleByChannel(H, GetActorLocation() + FVector(0, 0, 500), GetActorLocation() - FVector(0, 0, 3000), ECC_Visibility, Q)) { SetActorLocation(H.ImpactPoint + FVector(0, 0, 200)); }
}

AA9Crane::AA9Crane() { Ride = 3; }

FVector AA9Crane::Axis() const { return Skin->GetComponentTransform().TransformPosition(SlewAt); }

void AA9Crane::Build()
{
	Super::Build();
	if (!bReady) { return; }
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(CraneRoot) + TEXT("SM_VN_Govde")), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { bReady = false; UE_LOG(LogA9Crane, Error, TEXT("[A9] EKSIK MODEL: SM_VN_Govde")); return; }
	R.Base = 4.265; R.Mass = 22000.0; R.Nose = 0.95; R.Tail = 6.85; R.Half = 1.24; R.Lock = 0.0; R.Drag = 5.0; R.Eye = FVector(-3.43, 0.89, 2.76); R.Power = 0.0; for (double& K : R.Pull) { K = 0.0; }      // vinç görevde yerinde durur: yürüyüşü yoktur
	Skin->SetStaticMesh(M);
	const double Tall = 1.44, Low = 0.42; const FVector Half((R.Nose + R.Tail) * 0.5, R.Half, (Tall - Low) * 0.5), Mid((R.Nose - R.Tail) * 0.5, 0.0, (Tall + Low) * 0.5);
	Body->SetBoxExtent(Half * 100.0, false); Skin->SetRelativeLocation(-Mid * 100.0); Eye->SetRelativeLocation((FVector(R.Eye.X, -R.Eye.Y, R.Eye.Z) - Mid) * 100.0);
	Body->SetMassOverrideInKg(NAME_None, static_cast<float>(R.Mass), true); Body->SetCenterOfMass(FVector((-3.1 - Mid.X) * 100.0, 0.0, (1.15 - Mid.Z) * 100.0));
}

FVector AA9Crane::FootAt(int32 i) const
{
	const FVector Tyre = AA9Car::FootAt(i); if (Legs < 0.98f) { return Tyre; }
	return FVector(i < 2 ? -2.42 : -6.42, i % 2 ? 1.41 + 0.95 : -(1.41 + 0.95), Tyre.Z);
}

void AA9Crane::BeginPlay()
{
	Super::BeginPlay();
	if (!bReady) { return; }
	FString Text; TSharedPtr<FJsonObject> J;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/A9_VN.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), J) || !J) { UE_LOG(LogA9Crane, Error, TEXT("[A9] EKSIK: Data/A9_VN.json")); return; }
	for (int32 Pass = 0; Pass < 2; ++Pass)
	{
		for (const auto& It : J->Values)
		{
			const FString N(It.Key); if (N == TEXT("_")) { continue; }
			const TSharedPtr<FJsonObject> O = It.Value->AsObject(); const FString Up = O->GetStringField(TEXT("ust")); if (Up.IsEmpty() || (Up == TEXT("Govde")) != (Pass == 0)) { continue; }
			const TArray<TSharedPtr<FJsonValue>>& A = O->GetArrayField(TEXT("pv")); const FVector At(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber());
			USceneComponent* On = Pass == 0 ? static_cast<USceneComponent*>(Skin) : static_cast<USceneComponent*>(Part.FindRef(*Up)); if (!On) { continue; }
			UStaticMeshComponent* C = Piece(this, On, *(TEXT("SM_VN_") + N), Pass == 0 ? At : At - Pivot.FindRef(*Up)); C->SetCustomPrimitiveDataFloat(0, static_cast<float>(At.Z)); Pivot.Add(*N, At); Part.Add(*N, C);
		}
	}
	Part.Add(TEXT("Kanca_Blok"), Piece(this, Skin, TEXT("SM_VN_Kanca_Blok"), FVector::ZeroVector)); Part[TEXT("Kanca_Blok")]->SetUsingAbsoluteLocation(true); Part[TEXT("Kanca_Blok")]->SetUsingAbsoluteRotation(true); Part[TEXT("Kanca_Blok")]->SetCustomPrimitiveDataFloat(0, 240.f);
	Part.Add(TEXT("Halka"), Piece(this, Skin, TEXT("SM_VN_Aski_Halkasi"), FVector::ZeroVector)); Part[TEXT("Halka")]->SetUsingAbsoluteLocation(true); Part[TEXT("Halka")]->SetVisibility(false);
	for (int32 i = 0; i < 10; ++i) { UStaticMeshComponent* C = Piece(this, Skin, TEXT("SM_VN_Halat"), FVector::ZeroVector); C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true); C->SetCustomPrimitiveDataFloat(0, 300.f); if (i > 5) { C->SetVisibility(false); } Rope.Add(C); }      // 0-2 kanca, 3-4 bom, 5 tambur, 6-9 askı
	for (int32 i = 0; i < 2; ++i) { Wheel.Add(Piece(this, Skin, TEXT("SM_VN_Teker_On"), FVector(0, i ? 102 : -102, 54.25))); if (i) { Wheel.Last()->SetRelativeRotation(FRotator(0, 180, 0)); } }
	for (const double X : { -362.0, -491.0 }) { for (int32 i = 0; i < 2; ++i) { for (const double Y : { 106.0, 74.5 }) { Wheel.Add(Piece(this, Skin, TEXT("SM_VN_Teker_Arka"), FVector(X, i ? Y : -Y, 54.25))); if ((i == 1) == (Y > 100.0)) { Wheel.Last()->SetRelativeRotation(FRotator(0, 180, 0)); } } } }
	if (UStaticMeshComponent* U = Part.FindRef(TEXT("Ust"))) { Eye->AttachToComponent(U, FAttachmentTransformRules::KeepRelativeTransform); Eye->SetRelativeLocation(FVector(-343, -89, 276) - Pivot.FindRef(TEXT("Ust"))); }
	CabBox = NewObject<UBoxComponent>(this); CabBox->SetMobility(EComponentMobility::Movable); CabBox->SetCollisionProfileName(TEXT("Vehicle")); CabBox->SetCollisionResponseToAllChannels(ECR_Block); CabBox->SetBoxExtent(FVector(136, 112, 60), false); CabBox->SetupAttachment(Body); CabBox->SetRelativeLocation(Skin->GetRelativeLocation() + FVector(-55, 0, 205)); CabBox->SetHiddenInGame(true); CabBox->RegisterComponent(); CabBox->SetMassOverrideInKg(NAME_None, 1.f, true); CabBox->WeldTo(Body); TrueMass(R.Mass, FVector(-310.0, 0.0, 115.0));
	UE_LOG(LogA9Crane, Display, TEXT("[A9] VINC hazir: %d parca, %d teker"), Part.Num(), Wheel.Num());
}

void AA9Crane::Say(const TCHAR* Name, float Volume, float Pitch, const FVector& World) const
{
	USoundBase* S = nullptr; for (const TCHAR* K : { TEXT("/Game/Florida/AgirKurtarma/Ses/SW_CK_"), TEXT("/Game/Florida/Kamyonet/Ses/SW_MP_") }) { if (!S) { S = LoadObject<USoundBase>(nullptr, *(FString(K) + Name), nullptr, LOAD_NoWarn | LOAD_Quiet); } }
	if (!S) { UE_LOG(LogA9Crane, Warning, TEXT("[A9] EKSIK SES %s"), Name); return; }
	static USoundAttenuation* Near = nullptr;
	if (!Near) { Near = NewObject<USoundAttenuation>(GetTransientPackage()); Near->AddToRoot(); Near->Attenuation.AttenuationShapeExtents = FVector(260.0); Near->Attenuation.FalloffDistance = 6500.f; Near->Attenuation.bAttenuateWithLPF = true; }
	UGameplayStatics::PlaySoundAtLocation(this, S, World, FRotator::ZeroRotator, Volume, Pitch, 0.f, Near);
}

UAudioComponent* AA9Crane::Keep(const TCHAR* Name, USceneComponent* On, const FVector& At)
{
	if (TObjectPtr<UAudioComponent>* C = Loops.Find(Name)) { return *C; }
	USoundBase* S = nullptr; for (const TCHAR* K : { TEXT("/Game/Florida/AgirKurtarma/Ses/SW_CK_"), TEXT("/Game/Florida/Kamyonet/Ses/SW_MP_") }) { if (!S) { S = LoadObject<USoundBase>(nullptr, *(FString(K) + Name), nullptr, LOAD_NoWarn | LOAD_Quiet); } }
	if (!S || !On) { Loops.Add(Name, nullptr); return nullptr; }
	UAudioComponent* C = NewObject<UAudioComponent>(this); C->SetSound(S); C->SetupAttachment(On); C->SetRelativeLocation(At); C->bAllowSpatialization = true; C->bOverrideAttenuation = true; C->AttenuationOverrides.AttenuationShapeExtents = FVector(260.0); C->AttenuationOverrides.FalloffDistance = 9000.f; C->AttenuationOverrides.bAttenuateWithLPF = true;
	C->RegisterComponent(); C->SetVolumeMultiplier(0.001f); C->Play(); Loops.Add(Name, C); return C;
}

/** Halat parçası: modeli X boyunca 1 m'dir. */
void AA9Crane::Span(UStaticMeshComponent* C, const FVector& A, const FVector& B) const { const FVector D = B - A; C->SetWorldLocationAndRotation(A, D.Rotation()); C->SetWorldScale3D(FVector(FMath::Max(D.Size(), 1.0) / 100.0, 1.0, 1.0)); }

FVector AA9Crane::Tip() const
{
	const UStaticMeshComponent* B = Part.FindRef(TEXT("Bom")); return B ? B->GetComponentTransform().TransformPosition(FVector(BoomLong, 0, -6)) : GetActorLocation();
}

double AA9Crane::SurfaceUnder(const FVector& At, const AActor* Skip, AActor** Who) const
{
	FHitResult H; FCollisionQueryParams Q(NAME_None, true, this); if (Skip) { Q.AddIgnoredActor(Skip); }
	if (!GetWorld()->LineTraceSingleByChannel(H, At + FVector(0, 0, 60), At - FVector(0, 0, 4000), ECC_Visibility, Q)) { return -1.0e6; }
	if (Who) { *Who = H.GetActor(); } return H.ImpactPoint.Z;
}

/** Yükün yanı bir şeye değer mi: değerse olduğu yerde durur, dönüş durur, ses çıkar. Üstüne basılan yer sayılmaz. */
bool AA9Crane::Bump(AA9Cargo* L, const FVector& From, const FQuat& Yaw, double Below)
{
	const FVector2D Step(P.X - From.X, P.Y - From.Y); if (Step.SizeSquared() < 1e-10) { return false; }
	const FVector Mid(0, 0, -Below + 0.45 + 1.2), A = (From + Mid) * 100.0, E = (FVector(P.X, P.Y, From.Z) + FVector(Step.GetSafeNormal() * 0.04, 0.0) + Mid) * 100.0;      // tabandan 45 cm yukarısı: araba iskeletinin üstü
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Yuk), false, this); Q.AddIgnoredActor(L); FCollisionObjectQueryParams O; O.AddObjectTypesToQuery(ECC_WorldStatic); O.AddObjectTypesToQuery(ECC_WorldDynamic); O.AddObjectTypesToQuery(ECC_Vehicle); O.AddObjectTypesToQuery(ECC_PhysicsBody);
	FHitResult H; if (!GetWorld()->SweepSingleByObjectType(H, A, E, Yaw, O, FCollisionShape::MakeBox(FVector(L->Half.X * 0.94, L->Half.Y * 0.94, 118.0)), Q) || H.bStartPenetrating || FMath::Abs(H.ImpactNormal.Z) > 0.6) { return false; }
	const FVector2D N = FVector2D(H.ImpactNormal).GetSafeNormal(); const double In = -(V.X * N.X + V.Y * N.Y); if (In <= 0.0) { return false; }
	V.X += N.X * In * 1.15; V.Y += N.Y * In * 1.15; SlewV *= 0.5;
	if (In > 0.10) { L->Knock = FMath::Max(L->Knock, In); if (GetWorld()->TimeSince(LastBump) > 0.4) { LastBump = GetWorld()->GetTimeSeconds(); Say(TEXT("KapakVur"), FMath::Clamp(static_cast<float>(In) * 1.6f, 0.2f, 1.f), 0.5f, H.ImpactPoint); UE_LOG(LogA9Crane, Display, TEXT("[A9] VINC yuk carpti: %s, %.2f m/s"), *GetNameSafe(H.GetActor()), In); } }
	return true;
}

/** Sarkaç. Blok (ve yük) tek kütledir; halat uzunluğu Cable'dan kısa ise gevşektir. Yük bir yere değince taban onu taşır, halat boşalır. */
void AA9Crane::Swing(double Dt)
{
	// Askıdaki yük vincin gövdesiyle itişmez: yükü her kare biz koyuyoruz, fizik motoru iç içe geçmeyi patlamayla çözüyordu.
	if (AA9Cargo* H_ = Held.Get(); H_ != Loose.Get())
	{
		if (AA9Cargo* Was = Loose.Get()) { TInlineComponentArray<UPrimitiveComponent*> All(Was); for (UPrimitiveComponent* X : All) { if (X->GetCollisionEnabled() == ECollisionEnabled::QueryOnly) { X->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); } } }
		if (H_) { TInlineComponentArray<UPrimitiveComponent*> All(H_); for (UPrimitiveComponent* X : All) { if (X->GetCollisionEnabled() == ECollisionEnabled::QueryAndPhysics) { X->SetCollisionEnabled(ECollisionEnabled::QueryOnly); } } }
		Loose = H_;
	}
	const FVector T1 = Tip() * 0.01; if (!bSet) { bSet = true; TipWas = T1; P = T1 - FVector(0, 0, Cable); V = FVector::ZeroVector; }
	AA9Cargo* L = Held.Get(); const double Mass = BlockKg + (L ? L->Kg : 0.0), Below = L ? L->Ring * 0.01 + HookDrop : HookDrop + 0.12;
	// Taban neyin üstüne gelir: beş nokta, en yükseği.
	double Floor = -1.0e4; AActor* On = nullptr;
	const FVector C = P * 100.0; const FQuat Yaw(FVector::ZAxisVector, FMath::DegreesToRadians(LoadYaw));
	for (int32 i = 0; i < (L ? 5 : 1); ++i)
	{
		const FVector2D S = L ? L->Half : FVector2D::ZeroVector; const FVector Off = Yaw.RotateVector(FVector(i == 0 ? 0.0 : (i < 3 ? 1.0 : -1.0) * S.X, i == 0 ? 0.0 : (i % 2 ? 1.0 : -1.0) * S.Y, 0.0));
		AActor* Who = nullptr; const double Z = SurfaceUnder(FVector(C.X + Off.X, C.Y + Off.Y, C.Z - Below * 100.0), L, &Who) * 0.01; if (Z > Floor && Z < P.Z - Below + 0.6) { Floor = Z; On = Who; }
	}
	const int32 N = FMath::Clamp(FMath::CeilToInt32(Dt * 240.0), 1, 24); const double H = Dt / N; double Pulled = 0.0; bRested = false;
	for (int32 i = 1; i <= N; ++i)
	{
		const FVector A = FMath::Lerp(TipWas, T1, static_cast<double>(i) / N), Va = ((T1 - TipWas) / FMath::Max(Dt, 1e-4)).GetClampedToMaxSize(3.0);      // bom ucu bundan hızlı gidemez
		V.Z -= 9.81 * H; V -= V * FMath::Min((L ? 0.035 : 0.10) * H, 0.2);
		const FVector Old = P; P += V * H; if (L && Bump(L, Old, Yaw, Below)) { P.X = Old.X; P.Y = Old.Y; }
		if (P.Z - Below < Floor) { if (V.Z < -0.05 && L) { L->Knock = FMath::Max(L->Knock, -V.Z); if (V.Z < -0.12) { Say(TEXT("KapakVur"), FMath::Clamp(static_cast<float>(-V.Z) * 1.6f, 0.2f, 1.f), 0.55f, FVector(P.X, P.Y, Floor) * 100.0); } } if (L && V.Z < -0.12) { AA9Birds::Scare(this, FVector(P.X, P.Y, Floor) * 100.0, 5000.f); } P.Z = Floor + Below; V.Z = FMath::Max(V.Z, 0.0); const FVector2D Flat(V.X, V.Y); const double Speed = Flat.Size(), Drag = 0.5 * 9.81 * H; const double K = Speed > Drag ? 1.0 - Drag / Speed : 0.0; V.X *= K; V.Y *= K; bRested = true; }
		const FVector D = P - A; const double Far = D.Size();
		if (Far > Cable) { const FVector E = D / Far; P = A + E * Cable; const double Out = FVector::DotProduct(V - Va, E) + CableV; if (Out > 0.0) { V -= E * Out; Pulled += Out * Mass; } }
	}
	// Halatın çektiği kuvvet yükün ağırlığının 1,8 katını geçemez (gerçek vinçte dinamik katsayı 1,1-1,5): ani sıçrama vinci uçuruyordu (28 Aralık 05:33).
	Tension = FMath::FInterpTo(Tension, FMath::Min(Pulled / FMath::Max(Dt, 1e-4), Mass * 9.81 * 1.8), Dt, 9.0); TipWas = T1;
	// Kılavuz ipi: yerdekiler yükü çevirir; yük yere yakınken eli yetişir. Yoksa yük olduğu yönde kalır.
	TagT = FMath::Max(TagT - static_cast<float>(Dt), 0.f); const double Want = L && TagT > 0.f && P.Z - Below - Floor < 4.0 && !bRested ? TagTo * 7.0 : 0.0;
	LoadYawV = FMath::FInterpTo(LoadYawV, Want, Dt, 1.4); LoadYaw += LoadYawV * Dt;
	if (L)
	{
		const FVector Rod = bRested ? FVector::UpVector : (T1 - P).GetSafeNormal(); const FQuat Lean = FQuat::FindBetweenNormals(FVector::UpVector, Rod), Q = Lean * Yaw;
		const FVector Ring = (P - Rod * HookDrop) * 100.0; L->SetActorLocationAndRotation(Ring - Q.RotateVector(FVector(0, 0, L->Ring - 200.0)), Q);
		L->Bed = bRested ? Cast<AA9Lowboy>(On) : nullptr;
	}
	// Vincin kendisi de çekilir, ayaklarında eğilir. Devirme etkisi ayaklı vincin dengesinin onda yedisini geçemez: gerçek vinçte emniyet kilidi (LMI) o sınırda durur; geçince vinç devrilip yaylarından fırlıyordu (sahip gördü, 28 Aralık 14:46).
	const double Arm = FMath::Max(FVector::Dist2D(T1 * 100.0, Skin->GetComponentTransform().TransformPosition(SlewAt)) * 0.01 - 2.36, 0.5), Most = 0.7 * R.Mass * 9.81 * (Legs > 0.98f ? 2.36 : 0.9) / Arm;
	Over = Tension / Most; Body->SetAngularDamping(Legs > 0.98f ? 4.f : 0.6f); Body->SetLinearDamping(Legs > 0.98f ? 2.f : 0.05f);
	Body->AddForceAtLocation((T1 - P).GetSafeNormal() * -FMath::Min(Tension, Most) * 100.0, T1 * 100.0);
	if (L && (ScareIn -= static_cast<float>(Dt)) <= 0.f && !bRested) { ScareIn = 0.8f; AA9Birds::Scare(this, L->GetActorLocation(), 700.f + 500.f * static_cast<float>(V.Size())); }      // on bir ton yaklaşınca kuş kalkar
}

bool AA9Crane::Work(const FString& N)
{
	if (N == TEXT("ayak"))
	{
		if (Held.IsValid()) { return true; }
		LegsTo = LegsTo > 0.5f ? 0.f : 1.f; Say(TEXT("HavaPark"), 0.7f, 0.8f, GetActorLocation());
	}
	else if (N == TEXT("bagla"))
	{
		if (Held.IsValid()) { return true; }
		for (TActorIterator<AA9Cargo> It(GetWorld()); It; ++It)
		{
			const FVector Ring = It->GetActorTransform().TransformPosition(FVector(0, 0, It->Ring - 200.0)), At = (P - FVector(0, 0, HookDrop)) * 100.0;
			if (FVector::Dist2D(Ring, At) > 70.0 || FMath::Abs(Ring.Z - At.Z) > 90.0) { continue; }
			if (AA9Lowboy* B = It->Bed.Get()) { B->Carry(0.0, FVector::ZeroVector); It->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform); It->Bed.Reset(); }
			Held = *It; LoadYaw = It->GetActorRotation().Yaw; LoadYawV = 0.0; P = Ring * 0.01 + FVector(0, 0, HookDrop); V = FVector::ZeroVector; Cable = FMath::Max(Cable, FVector::Dist(P, Tip() * 0.01));
			for (int32 i = 6; i < 10; ++i) { Rope[i]->SetVisibility(true); } Part[TEXT("Halka")]->SetVisibility(true); Say(TEXT("Zincir"), 0.9f, 0.8f, Ring); break;
		}
		if (!Held.IsValid()) { Say(TEXT("Tik"), 0.5f, 0.6f, P * 100.0); }
	}
	else if (N == TEXT("birak"))
	{
		AA9Cargo* L = Held.Get(); if (!L) { return true; }
		if (!bRested || Tension > 6000.0) { Say(TEXT("Tik"), 0.7f, 0.5f, P * 100.0); return true; }      // askıda ya da halat gerginken kanca açılmaz
		if (AA9Lowboy* B = L->Bed.Get())
		{
			const FTransform T = B->Skin->GetComponentTransform(); const FVector At = T.InverseTransformPosition(L->GetActorLocation()); L->AttachToComponent(B->Skin, FAttachmentTransformRules::KeepWorldTransform); L->SetActorEnableCollision(false);
			B->Carry(L->Kg, At + FVector(0, 0, L->MassUp - 200.0)); A9Media::Tell(2); UE_LOG(LogA9Crane, Display, TEXT("[A9] VINC yuk dorsede: %.1f %.1f cm, yon farki %.1f, en sert degis %.2f m/s"), At.X, At.Y, FMath::FindDeltaAngleDegrees(B->Skin->GetComponentRotation().Yaw, LoadYaw), L->Knock);
		}
		Held.Reset(); for (int32 i = 6; i < 10; ++i) { Rope[i]->SetVisibility(false); } Part[TEXT("Halka")]->SetVisibility(false); Say(TEXT("Zincir"), 0.8f, 1.f, P * 100.0);
	}
	else { return false; }
	UE_LOG(LogA9Crane, Display, TEXT("[A9] VINC el: %s"), *N);
	return true;
}

bool AA9Crane::Grab()
{
	if (Held.IsValid()) { if (bRested) { Work(TEXT("birak")); return true; } return true; }      // yük askıdayken operatör yerinden kalkmaz
	Work(TEXT("bagla")); return Held.IsValid();
}

bool AA9Crane::Touch(AA9Walker* Who, const FVector& From, const FVector& Dir)
{
	const FTransform T = Skin->GetComponentTransform(); const FVector A = T.InverseTransformPosition(From), D = T.InverseTransformVectorNoScale(Dir).GetSafeNormal();
	for (const FVector& S : { FVector(-242, -141, 85), FVector(-242, 141, 85), FVector(-642, -141, 85), FVector(-642, 141, 85) }) { const FVector To = S - A; const double Far = FVector::DotProduct(To, D); if (Far > 5.0 && Far < 300.0 && (To - D * Far).Size() < 32.0) { Work(TEXT("ayak")); return true; } }
	return false;
}

void AA9Crane::Enter(AA9Walker* Who)
{
	if (!Who || !bReady || Driver) { return; }
	Say(TEXT("KapiAc"), 0.7f, 0.95f, GetActorLocation()); Super::Enter(Who); LookPitch = 6.f; if (Driver) { Say(TEXT("Mars"), 0.9f, 1.f, GetActorLocation()); }
}

void AA9Crane::OnClutch(const FInputActionValue& Value) { bBoom = Value.Get<bool>(); }
void AA9Crane::OnHorn() { Say(TEXT("HavaliKorna"), 0.9f, 1.05f, GetActorLocation() + FVector(0, 0, 200)); }

void AA9Crane::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!bReady || !Part.Num() || Dt <= 0.f) { return; }
	{ FScopeLock Lk(&Gate); Order.Gas = Order.Turn = 0.f; Order.bHand = true; }
	Dt = FMath::Min(Dt, 0.1f);
	if (Legs != LegsTo) { Legs = FMath::FInterpConstantTo(Legs, LegsTo, Dt, 0.20f); if (Legs == LegsTo) { Say(TEXT("KapakVur"), 0.7f, 0.6f, GetActorLocation()); } }
	FrontK = RearK = Legs > 0.98f ? 9.0 : 2.2;
	const float Out = FMath::SmoothStep(0.f, 0.6f, Legs), Down = FMath::SmoothStep(0.6f, 1.f, Legs);
	for (const TCHAR* K : { TEXT("OL"), TEXT("OR"), TEXT("AL"), TEXT("AR") }) { const double S = K[1] == 'L' ? -1.0 : 1.0; if (UStaticMeshComponent* C = Part.FindRef(*(FString(TEXT("Kiris_")) + K))) { C->SetRelativeLocation(FVector(0, S * 95.0 * Out, 0)); } if (UStaticMeshComponent* C = Part.FindRef(*(FString(TEXT("Pabuc_")) + K))) { C->SetRelativeLocation(FVector(0, S * 95.0 * Out, -36.0 * Down)); } }
	// Kollar: ayak açık değilken bom ve kanca boşta çalışır, yük kalkmaz.
	const bool bIn = Driver != nullptr && Since > 1.f; float C0 = bIn ? Turn : 0.f, C1 = bIn && bBoom ? Gas : 0.f, C2 = bIn && !bBoom ? Gas : 0.f;
	if (bAuto)
	{
		auto To = [](double Err, double Band) { return static_cast<float>(FMath::Clamp(Err / Band, -1.0, 1.0)); };
		double Far = FMath::FindDeltaAngleDegrees(Slew, AutoAt.X); const double S0 = FMath::UnwindDegrees(Slew), S1 = FMath::UnwindDegrees(AutoAt.X);
		if (Held.IsValid() && S0 * S1 < 0.0 && FMath::Abs(S0) + FMath::Abs(S1) > 40.0) { Far = (S0 < 0.0 ? -1.0 : 1.0) * (360.0 - FMath::Abs(S0) - FMath::Abs(S1)); }      // yük kabinin ve çekicinin üstünden değil, vincin arkasından dolaşır
		C0 = To(Far, 6.0); C1 = To(AutoAt.Y - Boom, 2.0); C2 = To(Cable - AutoAt.Z, 0.5);
		// Yük önce yükselir, sonra döner, yerine gelince iner: taban, yolun üstündeki en yüksek aracı (3,3 m) geçer.
		if (const AA9Cargo* L = Held.Get(); L && FMath::Abs(Far) > 2.5)
		{
			const double Bottom = P.Z - L->Ring * 0.01 - HookDrop - Skin->GetComponentLocation().Z * 0.01, Up = Cable - (3.3 - Bottom);
			C2 = To(Cable - FMath::Min(Up, AutoAt.Z), 0.5); if (Bottom < 3.0 && Cable > 1.3) { C0 = 0.f; C1 = To(FMath::Max(AutoAt.Y, 60.0) - Boom, 2.0); }
		}
		else if (L && FMath::Abs(SlewV) > 0.4 && AutoAt.Z > Cable) { C2 = 0.f; }      // dönüş durmadan inilmez
		if (FMath::Abs(C0) + FMath::Abs(C1) + FMath::Abs(C2) < 0.02f) { bAuto = false; UE_LOG(LogA9Crane, Display, TEXT("[A9] VINC hedefte")); }
	}
	if (C1 < 0.f && Strain > 1.f) { C1 = 0.f; }      // devirme sınırında bom daha yatmaz
	const bool bTaut = Held.IsValid() && Tension > 9.81 * BlockKg * 1.5; if (bTaut && Legs < 0.98f && C2 > 0.f) { C2 = 0.f; }
	const double Heavy = Held.IsValid() ? 0.55 : 1.0;
	// Kolay düzey: usta vinççinin alışkanlığı. Yük geride kalınca bomun ucu yükün üstüne doğru biraz izler, salınım söner. Sarkacın fiziği değişmez; öteki düzeylerde bunu oyuncu yapar.
	double EaseS = 0.0, EaseB = 0.0;
	if (bIn && !bAuto && bTaut && Aether9CVars::IsSimpleMode())
	{
		const FVector Hang = P - Tip() * 0.01; FVector Ray = Tip() * 0.01 - Skin->GetComponentTransform().TransformPosition(SlewAt) * 0.01; Ray.Z = 0.0; const double Reach = FMath::Max(Ray.Size2D(), 2.0); Ray /= Reach;
		auto Past = [](double D) { return FMath::Sign(D) * FMath::Max(FMath::Abs(D) - 0.05, 0.0); };      // rüzgârın küçük sapmasına karışmaz
		EaseS = FMath::Clamp(FMath::RadiansToDegrees(Past(-Ray.Y * Hang.X + Ray.X * Hang.Y) / Reach), -1.1, 1.1); EaseB = FMath::Clamp(-FMath::RadiansToDegrees(0.7 * Past(Ray.X * Hang.X + Ray.Y * Hang.Y) / FMath::Max(Reach * FMath::Tan(FMath::DegreesToRadians(Boom)), 3.0)), Strain > 1.f ? 0.0 : -0.6, 0.6);
	}
	SlewV = FMath::FInterpTo(SlewV, C0 * SlewMax * Heavy + EaseS, Dt, EaseS != 0.0 ? 2.2 : 1.3); BoomV = FMath::FInterpTo(BoomV, C1 * BoomMax * Heavy + EaseB, Dt, 2.0); CableV = FMath::FInterpTo(CableV, -C2 * CableMax * (Held.IsValid() ? 0.7 : 1.6), Dt, 4.0);
	Slew = FMath::UnwindDegrees(Slew + SlewV * Dt); const double Was = Boom; Boom = FMath::Clamp(Boom + BoomV * Dt, 24.0, 79.0); if (Boom == Was) { BoomV = 0.0; }
	const double Old = Cable; Cable = FMath::Clamp(Cable + CableV * Dt, 1.2, 16.0); if (Cable == Old) { CableV = 0.0; } Drum += (Cable - Old) * 3.0 / 0.18;
	if (UStaticMeshComponent* U = Part.FindRef(TEXT("Ust"))) { U->SetRelativeRotation(FRotator(0, Slew, 0)); }
	if (UStaticMeshComponent* B = Part.FindRef(TEXT("Bom"))) { B->SetRelativeRotation(FRotator(Boom, 0, 0)); }
	Swing(Dt);
	const FVector T1 = Tip(), Ax = Part.FindRef(TEXT("Ust")) ? Part.FindRef(TEXT("Ust"))->GetRightVector() : FVector::RightVector, Blk = P * 100.0, Rod = (T1 - Blk).GetSafeNormal();
	if (UStaticMeshComponent* K = Part.FindRef(TEXT("Kanca_Blok"))) { K->SetWorldLocationAndRotation(Blk, FRotationMatrix::MakeFromZY(Rod, Ax).ToQuat()); }
	for (int32 i = 0; i < 3; ++i) { Span(Rope[i], T1 + Ax * (i - 1) * 9.0, Blk + Ax * (i - 1) * 9.0); }
	const UStaticMeshComponent* U = Part.FindRef(TEXT("Ust")); const UStaticMeshComponent* B = Part.FindRef(TEXT("Bom"));
	if (U && B)
	{
		const FTransform Tu = U->GetComponentTransform(), Tb = B->GetComponentTransform(); const FVector Pu = Pivot.FindRef(TEXT("Ust"));
		for (int32 i = 0; i < 2; ++i) { Span(Rope[3 + i], Tu.TransformPosition(RoofAt - Pu + FVector(0, i ? 12 : -12, 14)), Tb.TransformPosition(FVector(1200, i ? 12 : -12, 14))); }
		Span(Rope[5], Tu.TransformPosition(FVector(-353, 0, 228) - Pu), Tb.TransformPosition(FVector(1202, 0, 18)));
	}
	if (AA9Cargo* L = Held.Get())
	{
		const FTransform T = L->GetActorTransform(); const FVector Ring = T.TransformPosition(FVector(0, 0, L->Ring - 200.0)); for (int32 i = 0; i < 4; ++i) { Span(Rope[6 + i], Ring, T.TransformPosition(L->Lug[i] - FVector(0, 0, 200))); }
		Part[TEXT("Halka")]->SetWorldLocation(Ring + FVector(0, 0, 4));
	}
	if (UStaticMeshComponent* D = Part.FindRef(TEXT("Tambur_K"))) { D->SetRelativeRotation(FQuat(FVector::YAxisVector, Drum)); }
	if (UStaticMeshComponent* D = Part.FindRef(TEXT("Tambur_B"))) { D->SetRelativeRotation(FQuat(FVector::YAxisVector, FMath::DegreesToRadians(-Boom) * 9.0)); }
	const float To[3] = { C0, C1, C2 }; const TCHAR* const Name[3] = { TEXT("Kol_Donus"), TEXT("Kol_Bom"), TEXT("Kol_Kanca") };
	for (int32 i = 0; i < 3; ++i) { Kol[i] = FMath::FInterpTo(Kol[i], To[i], Dt, 9.f); if (UStaticMeshComponent* K = Part.FindRef(Name[i])) { K->SetRelativeRotation(FRotator(i ? 14.f * Kol[i] : 0.f, 0, i ? 0.f : 14.f * Kol[i])); } }
	auto Dial = [this](const TCHAR* N, double Deg) { if (UStaticMeshComponent* C = Part.FindRef(N)) { C->SetRelativeRotation(FQuat(-FVector::XAxisVector, FMath::DegreesToRadians(Deg))); } };
	Dial(TEXT("Ibre_Aci"), -60.0 + 120.0 * Boom / 90.0); Dial(TEXT("Ibre_Yuk"), -60.0 + 120.0 * FMath::Clamp(Tension / 9810.0 / 25.0, 0.0, 1.0));
	// Zil: yükün devirme etkisi, ayaklı vincin taşıyabileceğinin beşte dördünü geçince çalar.
	const FVector Pivot_ = Skin->GetComponentTransform().TransformPosition(SlewAt); const double Reach_ = FVector::Dist2D(T1, Pivot_) * 0.01, Moment = Tension * FMath::Max(Reach_ - 2.36, 0.0), Hold_ = 9.81 * (R.Mass * (Legs > 0.98f ? 2.36 : 1.0) + Counter);
	Strain = Held.IsValid() ? static_cast<float>(Moment / Hold_) : 0.f; Bell = Strain > 0.8f ? 1.f : 0.f;
	if (!Driver) { for (auto& It : Loops) { if (It.Value) { It.Value->SetVolumeMultiplier(0.001f); } } }
}

void AA9Crane::Cabin(float Dt) {}

void AA9Crane::Sound(float Dt)
{
	USceneComponent* U = Part.FindRef(TEXT("Ust")); const float Work_ = FMath::Clamp(static_cast<float>(FMath::Abs(SlewV) / SlewMax * 0.4 + FMath::Abs(BoomV) / BoomMax * 0.7 + FMath::Abs(CableV) / CableMax * (Held.IsValid() ? 1.2 : 0.5)), 0.f, 1.f);
	Engine = FMath::FInterpTo(Engine, Work_, Dt, 2.2f);
	if (UAudioComponent* C = Keep(TEXT("Motor_1"), U, FVector(-90, 0, 220))) { C->SetVolumeMultiplier(FMath::Clamp(Since, 0.001f, 1.f) * (0.34f + 0.30f * Engine)); C->SetPitchMultiplier(0.78f + 0.62f * Engine); C->SetLowPassFilterEnabled(true); C->SetLowPassFilterFrequency(1400.f + 3000.f * Engine); }
	if (UAudioComponent* C = Keep(TEXT("Disli"), U, FVector(0, 0, 210))) { C->SetVolumeMultiplier(FMath::Max(0.16f * Work_, 0.001f)); C->SetPitchMultiplier(0.45f + 0.35f * Work_); }
	if (UAudioComponent* C = Keep(TEXT("Zil"), U, FVector(90, -90, 300))) { C->SetVolumeMultiplier(Bell > 0.5f ? 0.35f : 0.001f); }
}

/** Ele giden: devirme payı, halatın gerginliği ve bir anda değişmesi (yük kalkar, değer, savrulur), pompanın işi. */
void AA9Crane::Feels(A9Haptic::FTelemetry& T)
{
	const double Dt = FMath::Max(static_cast<double>(GetWorld()->GetDeltaSeconds()), 0.004), Snatch = FMath::Abs(Tension - FeltPull) / 9810.0 / Dt; FeltPull = Tension;
	const float Moving = FMath::Clamp(static_cast<float>(FMath::Abs(SlewV) / 8.0 + FMath::Abs(BoomV) / 3.0 + FMath::Abs(CableV) / 0.6), 0.f, 1.f), Full = FMath::Clamp(static_cast<float>(Over), 0.f, 1.2f);
	T = A9Haptic::FTelemetry(); T.Rpm = static_cast<float>(SeenRpm.load()); T.Torque = Moving * (0.2f + 0.8f * Full); T.Flow = Moving * (0.25f + 0.75f * Full); T.Strain = FMath::Max(Strain, Full); T.Jolt = static_cast<float>(Snatch / 45.0); T.Gas = FMath::Abs(Gas);
}
FString AA9Crane::Report() const
{
	const FVector T1 = Tip() * 0.01, D = P - T1; const FRotator Q = GetActorRotation();
	return FString::Printf(TEXT("VINC donus %.1f bom %.1f halat %.2f kanca %.2f %.2f %.2f salinim %.2f m gerilim %.1f t ayak %.2f egim %.2f yalpa %.2f yuk %d dayali %d zil %.0f zorlanma %.2f devirme %.2f"), Slew, Boom, Cable, P.X, P.Y, P.Z - HookDrop, FVector2D(D.X, D.Y).Size(), Tension / 9810.0, Legs, Q.Pitch, Q.Roll, Held.IsValid() ? 1 : 0, bRested ? 1 : 0, Bell, Over, Strain);
}

static FAutoConsoleCommandWithWorldAndArgs GCrane(TEXT("a9.Vinc"), TEXT("Vinc denemesi: a9.Vinc ayak | bagla | birak | durum | hedef donus bom halat | ustune (yukun halkasina git) | dorseye | bak x y z hx hy hz [aci]"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	if (!W || !A.Num()) { return; }
	for (TActorIterator<AA9Crane> It(W); It; ++It)
	{
		auto Reach = [&](const FVector& Goal, double HookZ)      // hedefin üstüne: dönüş ve bom açısı geometriden
		{
			const FTransform T = It->Skin->GetComponentTransform(); const FVector G = T.InverseTransformPosition(Goal) - SlewAt; const double R0 = FVector2D(G.X, G.Y).Size() - (BoomFoot.X - SlewAt.X), Bm = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(R0 / BoomLong, 0.1, 0.95)));
			const double TipZ = T.TransformPosition(BoomFoot).Z + BoomLong * FMath::Sin(FMath::DegreesToRadians(Bm)); It->Aim(FMath::RadiansToDegrees(FMath::Atan2(G.Y, G.X)), Bm, (TipZ - HookZ) * 0.01 - HookDrop);
		};
		if (A[0] == TEXT("durum")) { UE_LOG(LogA9Crane, Display, TEXT("[A9] %s"), *It->Report()); }
		else if (A[0] == TEXT("hedef") && A.Num() > 3) { It->Aim(FCString::Atod(*A[1]), FCString::Atod(*A[2]), FCString::Atod(*A[3])); }
		else if (A[0] == TEXT("ustune")) { for (TActorIterator<AA9Cargo> L(W); L; ++L) { if (L->Kind) { continue; } const FVector Ring = L->GetActorTransform().TransformPosition(FVector(0, 0, L->Ring - 200.0)); Reach(Ring, Ring.Z); break; } }
		else if (A[0] == TEXT("dorseye")) { for (TActorIterator<AA9Lowboy> L(W); L; ++L) { const FVector At = L->Skin->GetComponentTransform().TransformPosition(FVector(-422, 0, 103.6)); Reach(At, At.Z + 565.0 + (A.Num() > 1 ? FCString::Atod(*A[1]) : 0.0)); break; } }
		else if (A[0] == TEXT("bak") && A.Num() > 6)
		{
			APlayerController* PC = W->GetFirstPlayerController(); static TWeakObjectPtr<ACameraActor> Cam; if (!Cam.IsValid()) { Cam = W->SpawnActor<ACameraActor>(); if (Cam.IsValid()) { Cam->GetCameraComponent()->SetConstraintAspectRatio(false); } } if (!PC || !Cam.IsValid()) { return; }
			const FTransform T = It->Skin->GetComponentTransform(); const FVector E = T.TransformPosition(FVector(FCString::Atod(*A[1]), FCString::Atod(*A[2]), FCString::Atod(*A[3]))), H = T.TransformPosition(FVector(FCString::Atod(*A[4]), FCString::Atod(*A[5]), FCString::Atod(*A[6])));
			Cam->SetActorLocationAndRotation(E, (H - E).Rotation()); Cam->GetCameraComponent()->SetFieldOfView(A.Num() > 7 ? FCString::Atof(*A[7]) : 70.f); FPostProcessSettings& S = Cam->GetCameraComponent()->PostProcessSettings; S = It->Eye->PostProcessSettings; PC->SetViewTargetWithBlend(Cam.Get(), 0.f);
		}
		else if (A[0] == TEXT("bak")) { if (APlayerController* PC = W->GetFirstPlayerController()) { PC->SetViewTargetWithBlend(PC->GetPawn(), 0.f); } }
		else if (!It->Work(A[0])) { UE_LOG(LogA9Crane, Warning, TEXT("[A9] VINC boyle is yok: %s"), *A[0]); }
		return;
	}
	UE_LOG(LogA9Crane, Warning, TEXT("[A9] VINC haritada yok"));
}));
