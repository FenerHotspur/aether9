// A9Loose.cpp : elde tutulan eşya: yay, kütle, savurma, çarpma sesi, yere düşen gölge.
#include "Florida/A9Loose.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Dom/JsonValue.h"
#include "EngineUtils.h"
#include "Florida/A9Ears.h"
#include "Florida/A9House.h"
#include "Florida/A9Walker.h"
#include "Gamepad/A9Gamepad.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "PhysicsEngine/BodySetup.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Loose, Log, All);

namespace
{
	const AA9Loose::FKind GKinds[] = {
		//  model               kg     ses                sesin perdesi, sekme, sürtünme, yuvarlanma sönümü
		{ TEXT("SM_CV_E_Top"), 0.145f, TEXT("Tahta"), 1.35f, 0.46f, 0.55f, 0.25f },            // beyzbol topu: 5,00-5,25 ons
		{ TEXT("SM_CV_E_Domates"), 0.16f, TEXT("Yumusak"), 1.00f, 0.12f, 0.60f, 0.9f },
		{ TEXT("SM_CV_E_Tabak"), 0.24f, TEXT("Sac"), 1.12f, 0.22f, 0.35f, 0.6f },
		{ TEXT("SM_CV_E_Catal"), 0.045f, TEXT("Sac"), 1.55f, 0.20f, 0.35f, 0.8f },
		{ TEXT("SM_CV_E_Konserve"), 0.45f, TEXT("Metal"), 1.10f, 0.14f, 0.40f, 0.35f },
		{ TEXT("SM_CV_E_Tuzluk"), 0.09f, TEXT("Sac"), 1.38f, 0.20f, 0.40f, 0.5f },
		{ TEXT("SM_CV_E_Cekic"), 0.68f, TEXT("Agir"), 1.12f, 0.10f, 0.55f, 0.9f },
		{ TEXT("SM_CV_E_Anahtar"), 0.24f, TEXT("Sac"), 1.18f, 0.16f, 0.35f, 0.9f },
		{ TEXT("SM_CV_E_Kupa"), 0.34f, TEXT("Sac"), 1.02f, 0.20f, 0.42f, 0.6f },
		{ TEXT("SM_CV_E_Kilit"), 0.36f, TEXT("Agir"), 1.38f, 0.14f, 0.45f, 0.9f },
		{ TEXT("SM_CV_E_Yagdan"), 0.31f, TEXT("Metal"), 1.22f, 0.16f, 0.40f, 0.5f },
		{ TEXT("SM_CV_E_Mektup"), 0.012f, TEXT("Yumusak"), 1.60f, 0.02f, 0.60f, 2.5f },      // pullu zarf
		{ TEXT("SM_CV_E_Odun"), 1.60f, TEXT("Odun"), 1.00f, 0.12f, 0.70f, 0.7f } };
	double Grip(double Kg) { return 18.0 / (1.0 + 0.7 * FMath::Sqrt(FMath::Max(Kg, 0.0))); }      // ağır eşya eli yavaşlatır
	const TCHAR* Under(const FHitResult& H, const AA9House* E, const FVector& At)
	{
		if (Cast<AA9House>(H.GetActor()) || E) { return E && H.ImpactNormal.Z > 0.7 && At.Z < E->GetActorLocation().Z + 12.0 && FCString::Strcmp(E->FloorAt(At), TEXT("Fayans")) == 0 ? TEXT("") : TEXT("Tahta"); }
		return TEXT("");
	}
}

AA9Loose::AA9Loose()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PrePhysics;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Esya")); RootComponent = Mesh; Mesh->SetMobility(EComponentMobility::Movable);
	Mesh->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); Mesh->SetCollisionObjectType(ECC_PhysicsBody);
	Mesh->SetCollisionResponseToAllChannels(ECR_Block); Mesh->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore); Mesh->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Mesh->SetNotifyRigidBodyCollision(true); Mesh->SetCachedMaxDrawDistance(4000.f); Mesh->SetCastShadow(true);
	Shade = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Golge")); Shade->SetupAttachment(Mesh); Shade->SetUsingAbsoluteLocation(true); Shade->SetUsingAbsoluteRotation(true); Shade->SetUsingAbsoluteScale(true);
	Shade->SetCollisionEnabled(ECollisionEnabled::NoCollision); Shade->SetCastShadow(false); Shade->SetCachedMaxDrawDistance(1500.f);
}

AA9Loose* AA9Loose::Put(AA9House* In, const FString& Folder, const TCHAR* Model, const FVector& Local, const FRotator& Turn)
{
	const FKind* K = nullptr; for (const FKind& X : GKinds) { if (FCString::Strcmp(X.Mesh, Model) == 0) { K = &X; } }
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Florida/%s/%s.%s"), *Folder, Model, Model), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!In || !K || !M) { UE_LOG(LogA9Loose, Error, TEXT("[A9] ESYA yok: %s (tur %d, model %d)"), Model, K ? 1 : 0, M ? 1 : 0); return nullptr; }
	if (!M->GetBodySetup() || M->GetBodySetup()->AggGeom.GetElementCount() == 0) { UE_LOG(LogA9Loose, Error, TEXT("[A9] ESYA carpismasi yok: %s"), Model); }
	const FTransform T = FTransform(Turn, Local) * In->GetActorTransform();
	AA9Loose* L = In->GetWorld()->SpawnActor<AA9Loose>(T.GetLocation(), T.Rotator()); if (!L) { return nullptr; }
	L->Kind = K; L->Home = In; L->Born = T; L->Mesh->SetStaticMesh(M); L->Name_ = FName(*FString::Printf(TEXT("Esya/%s_%d_%d"), Model + 8, FMath::RoundToInt32(Local.X), FMath::RoundToInt32(Local.Y)));
	In->Dress(L->Mesh, FCString::Strcmp(Model, TEXT("SM_CV_E_Mektup")) == 0); L->Mesh->OnComponentHit.AddDynamic(L, &AA9Loose::OnHit);
	UPhysicalMaterial* P = NewObject<UPhysicalMaterial>(L); P->Friction = K->Rub; P->Restitution = K->Bounce; L->Mesh->SetPhysMaterialOverride(P);
	if (UStaticMesh* Flat = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"))) { L->Shade->SetStaticMesh(Flat); }
	if (UMaterialInterface* S = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Florida/Kasaba/M_FL_EsyaGolge.M_FL_EsyaGolge"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { L->Shade->SetMaterial(0, S); } else { L->Shade->SetVisibility(false); }
	return L;
}

/** Odanın eşyası listeden konur. Yükseklik ezberden değil ölçüden gelir: verilen noktadan aşağı ışın, ilk yüzey. */
void AA9Loose::Lay(AA9House* In, const FString& Code)
{
	FString T; TArray<TSharedPtr<FJsonValue>> L; const FString File = FPaths::ProjectContentDir() / FString::Printf(TEXT("Data/Florida/esya_%s.json"), *Code);
	if (!FPaths::FileExists(File)) { return; } if (!FFileHelper::LoadFileToString(T, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), L)) { UE_LOG(LogA9Loose, Error, TEXT("[A9] ESYA listesi okunamadi: %s"), *File); return; }
	int32 N = 0, Lost = 0; const FTransform H = In->GetActorTransform();
	for (const TSharedPtr<FJsonValue>& V : L)
	{
		const TArray<TSharedPtr<FJsonValue>>& X = V->AsArray(); if (X.Num() < 7) { continue; } const FVector At(X[1]->AsNumber(), X[2]->AsNumber(), X[3]->AsNumber());
		AA9Loose* A = Put(In, TEXT("Kasaba/Ciftlik"), *X[0]->AsString(), At, FRotator(X[4]->AsNumber(), X[5]->AsNumber(), X[6]->AsNumber())); if (!A) { ++Lost; continue; }
		FHitResult R; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9EsyaYer), true, A);
		if (!In->GetWorld()->LineTraceSingleByChannel(R, H.TransformPosition(At), H.TransformPosition(At - FVector(0, 0, 70.0)), ECC_Visibility, Q) || R.bStartPenetrating) { UE_LOG(LogA9Loose, Warning, TEXT("[A9] ESYA altinda yuzey yok: %s %s (%.0f %.0f)"), *Code, *X[0]->AsString(), At.X, At.Y); A->Destroy(); ++Lost; continue; }
		const FBox B = A->Mesh->Bounds.GetBox(); A->SetActorLocation(FVector(A->GetActorLocation().X, A->GetActorLocation().Y, R.ImpactPoint.Z + (A->GetActorLocation().Z - B.Min.Z) + 0.15)); A->Born = A->GetActorTransform(); ++N;
	}
	UE_LOG(LogA9Loose, Display, TEXT("[A9] ESYA %s: %d kondu, %d konamadi"), *Code, N, Lost);
}

void AA9Loose::Awake()
{
	bMoved = true; Still = 0.f;
	if (Mesh->IsSimulatingPhysics()) { Mesh->WakeRigidBody(); return; }
	Mesh->SetSimulatePhysics(true); Mesh->BodyInstance.SetUseCCD(true); Mesh->SetMassOverrideInKg(NAME_None, Kind->Kg, true); Mesh->SetLinearDamping(0.05f); Mesh->SetAngularDamping(Kind->Roll);
}

void AA9Loose::Grab(const FVector& Eye, const FRotator& View)
{
	if (!Kind) { return; }
	Awake(); bHeld = true; bSlipped = false; Far = 0.f; HandAt = Mesh->GetCenterOfMass(); HandV = FVector::ZeroVector; Mesh->SetEnableGravity(false);
	Held = FRotator(0.0, View.Yaw, 0.0).Quaternion().Inverse() * Mesh->GetComponentQuat();
	Say(TEXT("ElKavra"), HandAt, 0.35f, FMath::FRandRange(0.95f, 1.06f)); A9Gamepad::Kick(this, 0.10f + 0.12f * FMath::Min(Kind->Kg, 2.f), 0.05f, Kind->Kg > 0.5f);
	UE_LOG(LogA9Loose, Display, TEXT("[A9] ESYA alindi %s"), *Name_.ToString());
}

void AA9Loose::Follow(const FVector& Eye, const FRotator& View, bool bClose, float Dt)
{
	if (!bHeld || Dt <= 0.f) { return; }
	const double Step = FMath::Clamp(static_cast<double>(Dt), 1.0e-3, 0.1), Size = Mesh->Bounds.SphereRadius;
	const FRotationMatrix R(View); const FVector To = Eye + R.GetUnitAxis(EAxis::X) * (bClose ? 26.0 + 1.5 * Size : 46.0 + 1.1 * Size) + R.GetUnitAxis(EAxis::Y) * (bClose ? 0.0 : 9.0) - R.GetUnitAxis(EAxis::Z) * (bClose ? 1.0 : 11.0);
	const FVector At = Mesh->GetCenterOfMass(), V = Mesh->GetPhysicsLinearVelocity();
	const double W = Grip(Kind->Kg) * 1.25, Den = 1.0 + 2.0 * W * Step + W * W * Step * Step;
	HandV = FMath::VInterpTo(HandV, ((To - HandAt) / Step).GetClampedToMaxSize(900.0), Dt, 16.f); HandAt = To;
	const FVector Off = (To - At).GetClampedToMaxSize(70.0);
	Mesh->SetPhysicsLinearVelocity(((V + (Off * W * W + HandV * 2.0 * W) * Step) / Den).GetClampedToMaxSize(700.0));
	FQuat Turn = FRotator(bClose ? View.Pitch : 0.0, View.Yaw, 0.0).Quaternion() * Held * Mesh->GetComponentQuat().Inverse(); Turn.EnforceShortestArcWith(FQuat::Identity);
	Mesh->SetPhysicsAngularVelocityInRadians((Turn.ToRotationVector() * W * 0.8).GetClampedToMaxSize(11.0));
	Far = FVector::Dist(To, At) > 85.0 ? Far + Dt : 0.f; if (Far > 0.35f) { bSlipped = true; }      // duvarın ardında kaldı: el bırakır
}

void AA9Loose::Spin(double Yaw, double Pitch, const FRotator& View)
{
	Held = FQuat(FVector::UpVector, FMath::DegreesToRadians(-Yaw)) * FQuat(FVector::RightVector, FMath::DegreesToRadians(Pitch)) * Held; Held.Normalize();
}

void AA9Loose::Drop()
{
	if (!bHeld) { return; }
	bHeld = false; Mesh->SetEnableGravity(true);
	// Yavaş el bırakır, hızlı el fırlatır: kol bileğin hızını büyütür; ağır eşya elin hızına yetişemez.
	const double Share = 1.0 / (1.0 + 0.22 * Kind->Kg), Fast = HandV.Size(); const FVector Go = Fast < 45.0 ? HandV * 0.6 : HandV * FMath::GetMappedRangeValueClamped(FVector2D(45.0, 180.0), FVector2D(0.8, 3.4), Fast) * Share + FVector(0, 0, Fast > 110.0 ? 70.0 : 0.0);
	Mesh->SetPhysicsLinearVelocity(Go.GetClampedToMaxSize(1300.0)); if (Fast > 110.0) { Say(TEXT("ElSavur"), HandAt, 0.35f, FMath::FRandRange(0.92f, 1.08f)); }
	UE_LOG(LogA9Loose, Display, TEXT("[A9] ESYA birakildi %s el %.0f cm/s, cikis %.0f cm/s"), *Name_.ToString(), Fast, Go.Size());
}

void AA9Loose::Place(const FTransform& At)
{
	if (At.ContainsNaN() || FVector::Dist(At.GetLocation(), Born.GetLocation()) > 60000.0) { return; }
	bHeld = false; if (Mesh->IsSimulatingPhysics()) { Mesh->SetSimulatePhysics(false); } SetActorTransform(At, false, nullptr, ETeleportType::ResetPhysics); bMoved = true;
}

void AA9Loose::Tick(float Dt)
{
	Super::Tick(Dt); Quiet -= Dt; if (!Kind) { return; }
	if (Mesh->IsSimulatingPhysics() && !bHeld)
	{
		Still = Mesh->GetPhysicsLinearVelocity().Size() < 2.0 && Mesh->GetPhysicsAngularVelocityInDegrees().Size() < 8.0 ? Still + Dt : 0.f;
		if (Still > 1.f) { Mesh->SetSimulatePhysics(false); Still = 0.f; }      // duran eşya hesap yemez; dokunulunca yine uyanır
		if (GetActorLocation().Z < Born.GetLocation().Z - 2500.0) { Mesh->SetSimulatePhysics(false); SetActorTransform(Born, false, nullptr, ETeleportType::ResetPhysics); bMoved = false; }
	}
	const bool bLive = Mesh->IsSimulatingPhysics(); if (!bLive && Shade->ComponentHasTag(TEXT("Durdu"))) { return; }
	// Gölge: odanın ışığı önceden pişmiştir, hareketli eşya ona gölge düşüremez; altındaki yüzeye yumuşak bir leke konur, yükseldikçe açılır ve solar.
	const FBoxSphereBounds B = Mesh->Bounds; FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9EsyaGolge), true, this);
	const bool bHit = GetWorld()->LineTraceSingleByChannel(H, B.Origin, B.Origin - FVector(0, 0, 130.0), ECC_Visibility, Q); const double Up = bHit ? FMath::Max(B.Origin.Z - B.BoxExtent.Z - H.ImpactPoint.Z, 0.0) : 200.0;
	Shade->SetVisibility(bHit && Up < 90.0);
	if (bHit) { Shade->SetWorldLocationAndRotation(H.ImpactPoint + H.ImpactNormal * 0.25, FRotationMatrix::MakeFromZX(H.ImpactNormal, GetActorForwardVector()).Rotator()); Shade->SetWorldScale3D(FVector((B.BoxExtent.X * 2.7 + Up * 0.5) * 0.01, (B.BoxExtent.Y * 2.7 + Up * 0.5) * 0.01, 1.0)); Shade->SetCustomPrimitiveDataFloat(0, static_cast<float>(0.72 / (1.0 + Up * 0.09))); }
	if (bLive) { Shade->ComponentTags.Reset(); } else { Shade->ComponentTags.AddUnique(TEXT("Durdu")); }
}

void AA9Loose::OnHit(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent*, FVector Impulse, const FHitResult& Hit)
{
	if (!Kind) { return; }
	if (AA9Loose* O = Cast<AA9Loose>(OtherActor); O && O->Kind && !O->Mesh->IsSimulatingPhysics() && Impulse.Size() > 3.0) { O->Awake(); O->Mesh->AddImpulseAtLocation(-Impulse * 0.6, Hit.ImpactPoint); }      // çarpılan eşya da uyanır
	const double Hard = Impulse.Size() / FMath::Max(Kind->Kg, 0.01f); if (Quiet > 0.f || Hard < 14.0) { return; }      // hız değişimi, cm/s
	Quiet = 0.07f; ++Hits; Hardest = FMath::Max(Hardest, Hard);
	const float Loud = static_cast<float>(FMath::Clamp(FMath::Pow(Hard / 420.0, 0.75), 0.05, 1.0)) * FMath::Clamp(0.55f + 0.35f * FMath::Sqrt(Kind->Kg), 0.5f, 1.f);
	Say(FString::Printf(TEXT("Vur%s_%d"), Kind->Sound, FMath::RandRange(1, 3)), Hit.ImpactPoint, Loud, Kind->Pitch * FMath::FRandRange(0.95f, 1.06f));
	if (const TCHAR* F = Under(Hit, Home.Get(), Hit.ImpactPoint); *F && Kind->Kg > 0.08f) { Say(FString::Printf(TEXT("Vur%s_%d"), F, FMath::RandRange(1, 3)), Hit.ImpactPoint, Loud * 0.5f, FMath::FRandRange(0.72f, 0.84f)); }      // döşeme de ses verir
}

void AA9Loose::Say(const FString& What, const FVector& At, float Volume, float Pitch) const
{
	const FString N = TEXT("SW_FL_") + What; USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Florida/Ses/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (S) { if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, At, Volume, Pitch); } } else { UE_LOG(LogA9Loose, Warning, TEXT("[A9] EKSIK SES: %s"), *N); }
}

FString AA9Loose::Report() const
{
	const FVector L = Home.IsValid() ? Home->GetActorTransform().InverseTransformPosition(GetActorLocation()) : GetActorLocation();
	return FString::Printf(TEXT("%s elde %d canli %d oynadi %d vurus %d en sert %.0f yer %.0f %.0f %.0f"), *Name_.ToString(), bHeld, Mesh->IsSimulatingPhysics(), bMoved, Hits, Hardest, L.X, L.Y, L.Z);
}

// a9.Esya durum | al <ad parçası> | birak      Sınama: gerçek tuş yolu a9.Pad ile ayrıca denenir.
static FAutoConsoleCommandWithWorldAndArgs GA9EsyaCmd(TEXT("a9.Esya"), TEXT("Elde tutulan eşya: durum, al <ad>, birak"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	AA9Walker* Me = W ? Cast<AA9Walker>(UGameplayStatics::GetPlayerPawn(W, 0)) : nullptr; int32 N = 0;
	for (TActorIterator<AA9Loose> It(W); It; ++It)
	{
		if (!A.Num() || A[0] == TEXT("durum")) { ++N; UE_LOG(LogA9Loose, Display, TEXT("[A9] ESYA %s"), *It->Report()); }
		else if (A[0] == TEXT("al") && A.Num() > 1 && Me && It->Key().ToString().Contains(A[1])) { Me->Give(*It); return; }
	}
	if (A.Num() && A[0] == TEXT("birak") && Me && Me->Holding()) { Me->Give(nullptr); }
	UE_LOG(LogA9Loose, Display, TEXT("[A9] ESYA sayi %d elde %s"), N, Me && Me->Holding() ? *Me->Holding()->Key().ToString() : TEXT("-"));
}));
