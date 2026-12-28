// A9Lowboy.cpp : alçak dorse, beşinci teker bağlantısı, ayaklar, hava hortumları.
#include "Florida/A9Lowboy.h"
#include "Haptics/A9Haptics.h"
#include "Florida/A9Ears.h"
#include "Florida/A9HeavyTruck.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PhysicsEngine/BodyInstance.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Lowboy, Log, All);

namespace
{
	const TCHAR* const Home_ = TEXT("/Game/Florida/AgirKurtarma/");
	constexpr double PinUp = 128.5, AxleX = -775.0, LegX = -206.0, TyreR_ = 42.0, Dry = 7600.0;      // cm; boş ağırlık KABUL (bu boyda üç dingilli alçak dorsenin yuvarlak sınıf ağırlığı)
	constexpr double LiftUp = 0.95, Sink = 0.08, Hang = 0.14;      // m: ışının yerden yüksekliği, boşken yayın ezilmesi, sarkma payı
}

AA9Lowboy::AA9Lowboy() { Ride = 3; AutoPossessPlayer = EAutoReceiveInput::Disabled; }

void AA9Lowboy::Build()
{
	Super::Build();
	if (!bReady) { return; }
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(Home_) + TEXT("SM_DS_Govde")), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { bReady = false; UE_LOG(LogA9Lowboy, Error, TEXT("[A9] EKSIK MODEL: SM_DS_Govde")); return; }
	R.Base = 7.75; R.Mass = Dry; R.Nose = 0.7; R.Tail = 9.7; R.Half = 1.33; R.Drag = 1.2; R.Grip = 4.2;
	Skin->SetStaticMesh(M);
	// Alçak tabla: x -970..-235, z 58..108. Boyun ayrı kutudur ki altına çekici girebilsin.
	Body->SetBoxExtent(FVector(367, 133, 25), false); Skin->SetRelativeLocation(-FVector(-602.5, 0, 83));
}

FVector AA9Lowboy::FootAt(int32 i) const
{
	const double S = i % 2 ? 1.0 : -1.0;
	return i < 2 ? FVector(LegX * 0.01, S * 0.70, LiftUp) : FVector(AxleX * 0.01, S * 0.98, LiftUp);
}

FVector AA9Lowboy::Pin() const { return Skin->GetComponentTransform().TransformPosition(FVector(0, 0, PinUp)); }

void AA9Lowboy::BeginPlay()
{
	Super::BeginPlay();
	if (!bReady) { return; }
	Neck = NewObject<UBoxComponent>(this); Neck->SetMobility(EComponentMobility::Movable); Neck->SetCollisionProfileName(TEXT("Vehicle")); Neck->SetCollisionResponseToAllChannels(ECR_Block);
	Neck->SetBoxExtent(FVector(152, 62, 21), false); Neck->SetupAttachment(Body); Neck->SetRelativeLocation(Skin->GetRelativeLocation() + FVector(-83, 0, 155)); Neck->SetHiddenInGame(true); Neck->RegisterComponent(); Neck->SetMassOverrideInKg(NAME_None, 1.f, true); Neck->WeldTo(Body);

	FString Text; TSharedPtr<FJsonObject> J;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/A9_DS.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), J) || !J) { UE_LOG(LogA9Lowboy, Error, TEXT("[A9] EKSIK: Data/A9_DS.json")); return; }
	auto Make = [this](const FString& N, const FVector& At)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(Home_) + N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Lowboy, Error, TEXT("[A9] EKSIK MODEL: %s"), *N); }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(Skin); C->SetRelativeLocation(At); C->RegisterComponent();
		C->SetCustomPrimitiveDataFloat(0, static_cast<float>(At.Z)); return C;
	};
	for (const auto& It : J->Values)
	{
		const FString N(It.Key); if (N == TEXT("_") || N == TEXT("Govde") || N == TEXT("Teker")) { continue; }
		const TArray<TSharedPtr<FJsonValue>>& A = It.Value->AsObject()->GetArrayField(TEXT("pv")); const FVector V(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber());
		Pivot.Add(*N, V); Part.Add(*N, Make(TEXT("SM_DS_") + N, V));
	}
	for (const double X : { -660.0, -775.0, -890.0 }) { for (int32 i = 0; i < 2; ++i) { for (const double Y : { 111.5, 85.5 }) { UStaticMeshComponent* C = Make(TEXT("SM_DS_Teker"), FVector(X, i ? Y : -Y, TyreR_)); C->ComponentTags.Add(i ? TEXT("R") : TEXT("L")); C->ComponentTags.Add(Y > 100.0 ? TEXT("Dis") : TEXT("Ic")); Wheel.Add(C); } } }
	Weigh();
	UE_LOG(LogA9Lowboy, Display, TEXT("[A9] DORSE hazir: %d parca, %d teker, %.0f kg"), Part.Num(), Wheel.Num(), Body->GetMass());
}

/** Kütle ve ağırlık merkezi: dorsenin kendisi artı yük. */
void AA9Lowboy::Weigh()
{
	const FVector Own(-560.0, 0.0, 88.0); const double All = Dry + LoadKg; const FVector Want = (Own * Dry + LoadAt * LoadKg) / All;
	TrueMass(All, Want);
	WantMass.store(All);
	Body->WakeRigidBody();
}

void AA9Lowboy::Carry(double Kg, const FVector& At) { LoadKg = FMath::Max(Kg, 0.0); LoadAt = At; Weigh(); }

void AA9Lowboy::Say(const TCHAR* Name, float Volume, float Pitch, const FVector& At) const
{
	USoundBase* S = nullptr;
	// Üç çekimden biri (SES_DERSI.md 2); ses dünyanın yankısından geçer.
	for (const TCHAR* K : { TEXT("/Game/Florida/AgirKurtarma/Ses/SW_CK_"), TEXT("/Game/Florida/Kamyonet/Ses/SW_MP_") })
	{
		TArray<USoundBase*, TInlineAllocator<3>> All; for (int32 i = 0; i < 3; ++i) { USoundBase* X = LoadObject<USoundBase>(nullptr, *(FString(K) + Name + (i ? FString::Printf(TEXT("_%d"), i + 1) : FString())), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!X) { break; } All.Add(X); }
		if (All.Num()) { S = All[FMath::RandHelper(All.Num())]; break; }
	}
	Pitch *= FMath::FRandRange(0.965f, 1.035f);
	if (!S) { UE_LOG(LogA9Lowboy, Warning, TEXT("[A9] EKSIK SES %s"), Name); return; }
	if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, Skin->GetComponentTransform().TransformPosition(At), Volume, Pitch, 0.3f * Volume); return; }
	static USoundAttenuation* Near = nullptr;
	if (!Near) { Near = NewObject<USoundAttenuation>(GetTransientPackage()); Near->AddToRoot(); Near->Attenuation.AttenuationShapeExtents = FVector(220.0); Near->Attenuation.FalloffDistance = 5200.f; Near->Attenuation.bAttenuateWithLPF = true; }
	UGameplayStatics::PlaySoundAtLocation(this, S, Skin->GetComponentTransform().TransformPosition(At), FRotator::ZeroRotator, Volume, Pitch, 0.f, Near);
}

/** Pim yuvaya girdi: iki cisim o noktada menteşelenir. Dönüş serbest, yunuslama ve yalpa beşinci tekerin izin verdiği kadar. */
void AA9Lowboy::Couple(AA9HeavyTruck* T)
{
	if (!T || Coupled() || !bReady) { return; }
	const FVector By = T->Plate() - Pin(); SetActorLocation(GetActorLocation() + By, false, nullptr, ETeleportType::ResetPhysics); Join(T); Leg = LegTo = 1.f;
}
void AA9Lowboy::Join(AA9HeavyTruck* T)
{
	Truck = T; Mate = T; T->Hitch(this); if (UA9Haptics* H = UA9Haptics::Get(this); H && T->IsPlayerControlled()) { H->Strike(FMath::Clamp(0.45f + 0.5f * static_cast<float>(FMath::Abs(T->Pace())), 0.f, 1.f), 0.16f, true, 2); }      // çene pimi kapar: tok bir vuruş, giriş hızıyla
	const FTransform A = T->Frame()->GetComponentTransform(), B = Body->GetComponentTransform();
	Gap = A.InverseTransformPosition(Pin()) - A.InverseTransformPosition(T->Plate()); Settle = 0.f;
	Hinge = NewObject<UPhysicsConstraintComponent>(this); Hinge->SetupAttachment(Body); Hinge->SetWorldLocationAndRotation(Pin(), T->Heading());
	FConstraintInstance& C = Hinge->ConstraintInstance;
	C.SetLinearXMotion(ELinearConstraintMotion::LCM_Locked); C.SetLinearYMotion(ELinearConstraintMotion::LCM_Locked); C.SetLinearZMotion(ELinearConstraintMotion::LCM_Locked);
	C.SetAngularSwing1Limit(EAngularConstraintMotion::ACM_Limited, 92.f); C.SetAngularSwing2Limit(EAngularConstraintMotion::ACM_Limited, 14.f); C.SetAngularTwistLimit(EAngularConstraintMotion::ACM_Limited, 5.f);
	C.SetDisableCollision(true);
	Hinge->RegisterComponent();
	Hinge->SetConstrainedComponents(T->Frame(), NAME_None, Body, NAME_None);
	Hinge->SetConstraintReferenceOrientation(EConstraintFrame::Frame1, A.InverseTransformVectorNoScale(T->Heading().GetForwardVector()), A.InverseTransformVectorNoScale(T->Heading().GetRightVector()));
	Hinge->SetConstraintReferenceOrientation(EConstraintFrame::Frame2, B.InverseTransformVectorNoScale(Skin->GetForwardVector()), B.InverseTransformVectorNoScale(Skin->GetRightVector()));
	Hinge->SetConstraintReferencePosition(EConstraintFrame::Frame2, B.InverseTransformPosition(Pin()));
	Say(TEXT("KapakVur"), 1.f, 0.62f, FVector(0, 0, PinUp));
	UE_LOG(LogA9Lowboy, Display, TEXT("[A9] DORSE pim kilitlendi, aralik %.1f %.1f %.1f cm"), Gap.X, Gap.Y, Gap.Z);
}

void AA9Lowboy::Part_()
{
	if (Hinge) { Hinge->BreakConstraint(); Hinge->DestroyComponent(); Hinge = nullptr; }
	if (AA9HeavyTruck* T = Truck.Get()) { T->Hitch(nullptr); Freed = T; }
	Truck.Reset(); Mate = nullptr; Settle = -1.f; Away = 4.f;
	Say(TEXT("KapakVur"), 0.9f, 0.75f, FVector(0, 0, PinUp));
	UE_LOG(LogA9Lowboy, Display, TEXT("[A9] DORSE pim acildi"));
}

bool AA9Lowboy::Work(const FString& N)
{
	if (N == TEXT("ayak"))
	{
		if (!Coupled() && LegTo > 0.5f) { Say(TEXT("Tik"), 0.6f, 0.6f, FVector(LegX, 70, 90)); return true; }      // bağlı değilken ayak kalkmaz: dorse burnuna düşer
		LegTo = LegTo > 0.5f ? 0.f : 1.f;
	}
	else if (N == TEXT("hortum"))
	{
		if (!Coupled()) { return true; }
		bHose = !bHose; Say(bHose ? TEXT("HavaPark") : TEXT("HavaFren"), 0.7f, bHose ? 1.15f : 0.9f, FVector(-60, 0, 150)); if (bHose) { Truck->TakeAir(9.0); }      // boş hazne dolar
	}
	else if (N == TEXT("pim"))
	{
		if (!Coupled()) { return true; }
		if (Leg < 0.95f || bHose) { Say(TEXT("Tik"), 0.7f, 0.55f, FVector(0, 0, PinUp)); return true; }      // önce ayak iner, hortum sökülür
		Part_();
	}
	else if (N == TEXT("yuk"))
	{
		bLoaded = !bLoaded;
		if (bLoaded && !Cargo.Num())
		{
			for (const TCHAR* K : { TEXT("SM_F1_Araba"), TEXT("SM_F1_Motor"), TEXT("SM_F1_Agiz_Kapak") })
			{
				UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *(FString(Home_) + K), nullptr, LOAD_NoWarn | LOAD_Quiet));
				C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(Skin); C->SetRelativeLocation(FVector(-422, 0, 103.6)); C->RegisterComponent(); Cargo.Add(C);
			}
		}
		for (UStaticMeshComponent* C : Cargo) { C->SetVisibility(bLoaded); }
		Carry(bLoaded ? 8400.0 + 2500.0 : 0.0, FVector(-422, 0, 300));      // motor 18.500 lb, taşıma arabası 5.500 lb: yayımlanmış ölçü (NOT.md)
	}
	else { return false; }
	UE_LOG(LogA9Lowboy, Display, TEXT("[A9] DORSE el: %s"), *N);
	return true;
}

bool AA9Lowboy::Touch(AA9Walker* Who, const FVector& From, const FVector& Dir)
{
	const FTransform T = Skin->GetComponentTransform(); const FVector A = T.InverseTransformPosition(From), D = T.InverseTransformVectorNoScale(Dir).GetSafeNormal();
	struct FSpot { const TCHAR* N; FVector At; double Size; };
	const FSpot Spots[] = { { TEXT("ayak"), FVector(LegX, 78, 75), 38.0 }, { TEXT("ayak"), FVector(LegX, -78, 75), 38.0 }, { TEXT("hortum"), FVector(68, -25, 155), 30.0 }, { TEXT("hortum"), FVector(68, 25, 155), 30.0 }, { TEXT("pim"), FVector(-10, -58, 134), 32.0 }, { TEXT("pim"), FVector(-10, 58, 134), 32.0 } };
	const TCHAR* Best = nullptr; double Good = 1.0;
	for (const FSpot& S : Spots) { const FVector To = S.At - A; const double Far = FVector::DotProduct(To, D); if (Far < 5.0 || Far > 300.0) { continue; } const double Off = (To - D * Far).Size() / S.Size; if (Off < Good) { Good = Off; Best = S.N; } }
	if (Best) { Work(Best); }
	return true;      // dorseye binilmez
}

void AA9Lowboy::Rattle(float Dt)
{
	const FVector Go = Body->GetPhysicsLinearVelocityAtPoint(Skin->GetComponentTransform().TransformPosition(FVector(-700, 0, 90))) * 0.01, A = (Go - WasGo_) / FMath::Max(Dt, 0.004f); const float Jolt = static_cast<float>((A - WasPush_).Size()); WasGo_ = Go; WasPush_ = FMath::Lerp(WasPush_, A, 0.35);
	Shake_ = FMath::Max(Shake_ - Dt * 12.f, FMath::Min(Jolt, 30.f)); BoomIn -= Dt; LinkIn -= Dt;
	const float V = static_cast<float>(FMath::Abs(SeenV.load()));
	if (V > 0.4f && Shake_ > 5.5f && BoomIn <= 0.f) { BoomIn = FMath::FRandRange(0.25f, 0.5f); Say(TEXT("Tabla"), FMath::Clamp((Shake_ - 4.f) * 0.05f, 0.08f, 0.7f) * (LoadKg > 0.0 ? 0.7f : 1.f), LoadKg > 0.0 ? 0.9f : 1.08f, FVector(-600, 0, 95)); }      // boş döşeme daha çok gümler
	const float Need = FMath::Lerp(7.f, 1.6f, FMath::Clamp(Loose, 0.f, 1.f));
	if (LoadKg > 0.0 && V > 0.4f && Shake_ > Need && LinkIn <= 0.f) { LinkIn = FMath::FRandRange(0.12f, 0.4f); Say(TEXT("ZincirTik"), FMath::Clamp((Shake_ - Need) * 0.05f + 0.35f * Loose, 0.05f, 0.7f), 1.f, FVector(FMath::RandBool() ? -716 : -196, FMath::RandBool() ? 127 : -127, 105)); }
	// Dorsenin kendi röle sübabı: fren bırakılınca arkadan bir tıslama daha.
	const float B = Truck.IsValid() && bHose ? Truck->Brake() : 0.f; if (B > HeldBrake) { HeldBrake = B; } else if (HeldBrake > 0.12f && B < HeldBrake * 0.4f) { Say(TEXT("HavaFren"), 0.2f + 0.35f * HeldBrake, 0.88f, FVector(-880, 0, 60)); HeldBrake = 0.f; }
}

void AA9Lowboy::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!bReady || !Part.Num()) { return; }
	Rattle(Dt);
	AA9HeavyTruck* T = Truck.Get();
	if (T && Hinge && T->IsPlayerControlled()) { const double Go = FVector::DotProduct(Body->GetPhysicsLinearVelocity(), Skin->GetForwardVector()) * 0.01, Kg = 7600.0 + LoadKg; const float Pull = static_cast<float>(Kg * ((Go - TugV) / FMath::Max(static_cast<double>(Dt), 0.004) + (FMath::Abs(Go) > 0.2 ? 0.08 : 0.0)) * 0.001); TugV = Go; TugKn = FMath::FInterpTo(TugKn, FMath::Clamp(Pull, -250.f, 250.f), Dt, 8.f); T->Tugged(TugKn); }      // pimin çektiği (kütle x ivme + yuvarlanma): motorun bağlantı kuvveti okunamıyor, 28 Aralık tk1'de sıfır verdi
	Away = FMath::Max(Away - Dt, 0.f);
	if (!T && Away <= 0.f)      // beşinci teker pimin altına geldi mi
	{
		for (TActorIterator<AA9HeavyTruck> It(GetWorld()); It; ++It)
		{
			const FVector Off = It->Heading().UnrotateVector(Pin() - It->Plate()); const double Yaw = FMath::Abs(FMath::FindDeltaAngleDegrees(It->Heading().Rotator().Yaw, Skin->GetComponentRotation().Yaw));
			if (*It == Freed.Get()) { if (Off.Size() < 60.0) { continue; } Freed.Reset(); }      // açılan pim, çekici altından çıkmadan yeniden kilitlenmez
			double& Last = WasOff.FindOrAdd(*It, -1000.0); const double Was = Last; Last = Off.X;      // her çekicinin kendi kaydı: tek kayıtta duran çekici ötekinin geçişini siliyordu (28 Aralık 16:16)
			// Çene pimi hangi hızda gelirse gelsin tutar: iki kare arasında pimin öbür yanına geçtiyse de (28 Aralık, ds1: çekici hızlı girince kabin boynun altına kadar kaymıştı)
			const bool bAt = FMath::Abs(Off.X) < 9.0 || (Was > -900.0 && Was * Off.X < 0.0 && FMath::Abs(Was - Off.X) < 120.0);
			if (bAt && FMath::Abs(Off.Y) < 40.0 && FMath::Abs(Off.Z) < 28.0 && Yaw < 50.0) { UE_LOG(LogA9Lowboy, Display, TEXT("[A9] DORSE pim yuvada, hiz %.2f m/s"), It->Pace()); WasOff.Reset(); Join(*It); break; }
			if (Was > -900.0 && Was * Off.X < 0.0 && FMath::Abs(Off.X) < 120.0) { UE_LOG(LogA9Lowboy, Warning, TEXT("[A9] DORSE pim kacti: yan %.0f, yukseklik %.0f cm, aci %.0f"), Off.Y, Off.Z, Yaw); }      // tablanın ağzı pimi ortaya alır
		}
	}
	if (T && Settle >= 0.f)      // ağız pimi ortaya çeker: aralık yarım saniyede kapanır
	{
		Settle += Dt / 0.5f; const FTransform A = T->Frame()->GetComponentTransform();
		Hinge->SetConstraintReferencePosition(EConstraintFrame::Frame1, A.InverseTransformPosition(T->Plate()) + Gap * (1.f - FMath::SmoothStep(0.f, 1.f, FMath::Min(Settle, 1.f))));
		if (Settle >= 1.f) { Settle = -1.f; }
	}
	// Ayak: kol çevrilir, her turda bir tık.
	if (Leg != LegTo) { Leg = FMath::FInterpConstantTo(Leg, LegTo, Dt, 0.16f); Click += Dt; if (Click > 0.42f) { Click = 0.f; Say(TEXT("ElFrenCek"), 0.35f, 0.8f, FVector(LegX, 75, 80)); } }
	WantLeg.store(Leg);
	for (const TCHAR* N : { TEXT("Ayak_L"), TEXT("Ayak_R") }) { if (UStaticMeshComponent* C = Part.FindRef(N)) { C->SetRelativeLocation(Pivot.FindRef(N) - FVector(0, 0, 16.5 * Leg)); } }
	// Fren: hortum bağlıysa çekicinin pedalını izler; hava yoksa acil fren kendi tutar.
	const bool bAir = T && bHose && T->AirPsi() > 45.0; TrailB = FMath::FInterpTo(TrailB, T ? T->Brake() : 0.f, Dt, 1.f / 0.42f); const double B = !bAir ? 1.0 : FMath::Max(static_cast<double>(TrailB), T->Parked() ? 1.0 : 0.0);      // hava dorseye daha geç varır: önce çekici tutar, dorse arkadan iter
	WantBrake.store(B);
	const double V = SeenV.load(); Turned = FMath::Fmod(Turned + static_cast<float>(V * Dt / 0.42), UE_TWO_PI);
	for (int32 i = 2; i < 4; ++i) { Rise[i] = FMath::FInterpTo(Rise[i], FMath::Clamp(SeenPress[i].load() - static_cast<float>(Sink), -0.12f, 0.08f) * 100.f, Dt, 26.f); }
	for (UStaticMeshComponent* C : Wheel)
	{
		const bool bR = C->ComponentHasTag(TEXT("R")), bFlip = bR == C->ComponentHasTag(TEXT("Dis")); FVector At = C->GetRelativeLocation(); At.Z = TyreR_ + Rise[bR ? 3 : 2];
		C->SetRelativeLocationAndRotation(At, FQuat(FVector::YAxisVector, Turned) * FQuat(FVector::ZAxisVector, bFlip ? UE_PI : 0.0));
	}
	const bool bLit = T && bHose, bStop = bLit && T->Brake() > 0.1f; const int32 Side = bLit ? T->Turning() : 0;
	for (int32 i = 0; i < 2; ++i) { for (int32 k = 0; k < 3; ++k) { if (UStaticMeshComponent* C = Part.FindRef(*FString::Printf(TEXT("Stop%d_%s"), k, i ? TEXT("R") : TEXT("L")))) { C->SetCustomPrimitiveDataFloat(1, k == 1 && Side == (i ? 1 : -1) ? 1.f : bStop ? 1.f : bLit && T->BeamsOn() ? 0.25f : 0.f); } } }
}

/** Dorsenin kendi fiziği: üç dingil yan başına bir yaylı temas, ayaklar sert dayanak. Motoru ve direksiyonu yoktur. */
void AA9Lowboy::AsyncPhysicsTickActor(float Dt, float Sim)
{
	AActor::AsyncPhysicsTickActor(Dt, Sim);
	FBodyInstance* B = bReady ? Body->GetBodyInstance() : nullptr;
	const FPhysicsActorHandle Actor = B ? B->GetPhysicsActorHandle() : nullptr;
	Chaos::FRigidBodyHandle_Internal* H = Actor ? Actor->GetPhysicsThreadAPI() : nullptr;
	if (!H || !H->CanTreatAsRigid() || H->ObjectState() != Chaos::EObjectStateType::Dynamic) { return; }
	FOrder O; { FScopeLock L(&Gate); O = Order; }
	const double Mass = WantMass.load(), Stop = WantBrake.load(), Legs = WantLeg.load();
	const FQuat Rot(H->R()); const FVector X = H->X(), Com = X + Rot.RotateVector(H->CenterOfMass()), V = H->V(), W = H->W();
	const FVector Fwd = Rot.GetForwardVector(), Up = Rot.GetUpVector(), Origin = X + Rot.RotateVector(Skin->GetRelativeLocation());
	const double Speed = FVector::DotProduct(V, Fwd) * 0.01;
	FVector Force = FVector::ZeroVector, Torque = FVector::ZeroVector; int32 Down = 0;
	auto Push = [&](const FVector& F, const FVector& At) { Force += F; Torque += FVector::CrossProduct((At - Com) * 0.01, F); };
	const double ShareEmpty = Dry * 0.36, Spring = ShareEmpty * 9.81 / Sink, Damp = 2.0 * 0.45 * FMath::Sqrt(Spring * Mass * 0.40);
	for (int32 i = 0; i < 4; ++i)
	{
		SeenPress[i].store(-static_cast<float>(Hang));
		if (!O.G[i].bHit) { continue; }
		const FVector A = Origin + Rot.RotateVector(FootAt(i) * 100.0); const double Dn = FVector::DotProduct(-Up, O.G[i].N); if (Dn > -0.2) { continue; }
		const double Far = FVector::DotProduct(O.G[i].P - A, O.G[i].N) / Dn * 0.01; const bool bLeg = i < 2;
		const double Press = bLeg ? LiftUp - 0.165 * (1.0 - Legs) - Far : LiftUp + Sink - Far;
		if (Press <= 0.0) { continue; }
		++Down; SeenPress[i].store(static_cast<float>(Press));
		const FVector C = A - Up * Far * 100.0, Vc = (V + FVector::CrossProduct(W, C - Com)) * 0.01;
		const double K = bLeg ? 1.6e6 : Spring, D = bLeg ? 9.0e4 : Damp;
		double Fz = K * Press - D * FVector::DotProduct(Vc, Up); if (!bLeg && Press > Sink * 2.6) { Fz += Spring * 5.0 * (Press - Sink * 2.6); }
		Fz = FMath::Clamp(Fz, 0.0, Mass * 9.81 * 3.0); Push(Up * Fz, A);
		const FVector N = O.G[i].N, F = FVector::VectorPlaneProject(Fwd, N).GetSafeNormal(), S = FVector::CrossProduct(N, F);
		const double Weight = Fz / 9.81, Side0 = -FVector::DotProduct(Vc, S) * Weight * 9.0, Roll = FVector::DotProduct(Vc, F), Limit = (bLeg ? 0.55 : 0.75) * Fz;
		double Along = -FMath::Clamp(Roll * 10.0, -1.0, 1.0) * (bLeg ? Limit : Stop * 5.4 * Weight + Fz * 0.012), Side = Side0;
		const double All = FMath::Sqrt(Side * Side + Along * Along); if (All > Limit) { Side *= Limit / All; Along *= Limit / All; }
		Push(S * Side + F * Along, C + Up * 12.0);
	}
	Force -= V.GetSafeNormal() * R.Drag * FMath::Square(V.Size() * 0.01);
	H->AddForce(Force * 100.0); H->AddTorque(Torque * 10000.0);
	SeenV.store(Speed); SeenDown.store(Down);
}

FString AA9Lowboy::Report() const
{
	const FVector P = Skin->GetComponentLocation() * 0.01; const FRotator Q = Skin->GetComponentRotation(); const AA9HeavyTruck* T = Truck.Get();
	return FString::Printf(TEXT("DORSE yer %.2f %.2f %.2f yon %.1f egim %.2f yalpa %.2f hiz %.2f temas %d bagli %d hortum %d ayak %.2f fren %.2f kutle %.0f pim aralik %.1f cm yay %.3f %.3f"), P.X, P.Y, P.Z, Q.Yaw, Q.Pitch, Q.Roll, SeenV.load(), SeenDown.load(), T ? 1 : 0, bHose ? 1 : 0, Leg, WantBrake.load(), WantMass.load(), T ? FVector::Dist(Pin(), T->Plate()) : -1.0, SeenPress[2].load(), SeenPress[3].load());
}

static FAutoConsoleCommandWithWorldAndArgs GLowboy(TEXT("a9.Dorse"), TEXT("Alcak dorse denemesi: a9.Dorse ayak | hortum | pim | yuk | durum | koy x y yon"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	if (!W || !A.Num()) { return; }
	for (TActorIterator<AA9Lowboy> It(W); It; ++It)
	{
		if (A[0] == TEXT("durum")) { UE_LOG(LogA9Lowboy, Display, TEXT("[A9] %s"), *It->Report()); }
		else if (A[0] == TEXT("koy") && A.Num() > 3)
		{
			const FRotator Q(0, FCString::Atod(*A[3]), 0); const FVector At(FCString::Atod(*A[1]) * 100., FCString::Atod(*A[2]) * 100., 0.); FHitResult Hit; FCollisionQueryParams P(NAME_None, false, *It);
			if (W->LineTraceSingleByChannel(Hit, At + FVector(0, 0, 350), At - FVector(0, 0, 1500), ECC_Visibility, P)) { It->SetActorLocationAndRotation(Hit.ImpactPoint - Q.RotateVector(It->Skin->GetRelativeLocation()) + FVector(0, 0, 4), Q, false, nullptr, ETeleportType::ResetPhysics); }
		}
		else if (!It->Work(A[0])) { UE_LOG(LogA9Lowboy, Warning, TEXT("[A9] DORSE boyle is yok: %s"), *A[0]); }
		return;
	}
	UE_LOG(LogA9Lowboy, Warning, TEXT("[A9] DORSE haritada yok"));
}));
