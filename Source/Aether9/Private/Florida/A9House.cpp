// A9House.cpp : bkz. A9House.h. Parçalar yalnız hareket ederken işler; duran ev kare süresine yük olmaz.

#include "Florida/A9House.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Loose.h"
#include "Florida/A9Ground.h"
#include "Florida/A9Sky.h"
#include "Florida/A9Walker.h"

#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Media/A9MediaSet.h"
#include "Sound/ReverbEffect.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9House, Log, All);

static TAutoConsoleVariable<float> GRelief(TEXT("a9.Kabarti"), 1.f, TEXT("Duvar derzlerinin gercek derinligi (BAY 3 ve SILO-4): 0 duz, 1 olagan"));

namespace
{
	USoundBase* Wave(const TCHAR* Name)
	{
		const FString P = FString::Printf(TEXT("/Game/Florida/Ses/SW_YE_%s.SW_YE_%s"), Name, Name);
		USoundBase* S = LoadObject<USoundBase>(nullptr, *P, nullptr, LOAD_NoWarn | LOAD_Quiet);
		static TSet<FString> Told;
		if (!S && !Told.Contains(P)) { Told.Add(P); UE_LOG(LogA9House, Error, TEXT("[A9] EKSIK SES: %s"), *P); }
		return S;
	}
	bool Turns(FName K) { return K == TEXT("Kapi") || K == TEXT("Kapak") || K == TEXT("Firin") || K == TEXT("Musluk") || K == TEXT("Sifon") || K == TEXT("Lamba") || K == TEXT("Telefon"); }
	bool Slides(FName K) { return K == TEXT("Kayan") || K == TEXT("Cekmece"); }
	/** Bir parçanın açılış ve kapanış sesi. */
	void Voices(const FA9Part& P, const TCHAR*& Open, const TCHAR*& Shut)
	{
		const FString N = P.Name.ToString();
		if (P.Kind == TEXT("Cekmece")) { Open = TEXT("Cekmece_Ac"); Shut = TEXT("Cekmece_Kapa"); }
		else if (P.Kind == TEXT("Kayan")) { Open = TEXT("Cam_Ac"); Shut = TEXT("Cam_Kapa"); }
		else if (P.Kind == TEXT("Firin")) { Open = TEXT("Firin_Ac"); Shut = TEXT("Firin_Kapa"); }
		else if (N.StartsWith(TEXT("Buz"))) { Open = TEXT("Buz_Ac"); Shut = TEXT("Buz_Kapa"); }
		else if (N == TEXT("Ecza")) { Open = TEXT("Ecza_Ac"); Shut = TEXT("Ecza_Kapa"); }
		else if (N == TEXT("Kapak")) { Open = Shut = TEXT("Kapak"); }
		else if (P.Kind == TEXT("Kapak")) { Open = TEXT("Dolap_Ac"); Shut = TEXT("Dolap_Kapa"); }
		else { Open = TEXT("Kapi_Ac"); Shut = TEXT("Kapi_Kapa"); }
	}
}

AA9House::AA9House()
{
	PrimaryActorTick.bCanEverTick = true;
	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Govde"));
	RootComponent = Body;
	Body->SetMobility(EComponentMobility::Static);
	Body->SetCollisionProfileName(TEXT("BlockAll"));
}

int32 AA9House::Find(FName Name) const { return Parts.IndexOfByPredicate([Name](const FA9Part& P) { return P.Name == Name; }); }

int32 AA9House::PartOf(const UPrimitiveComponent* C) const
{
	const int32 i = Comps.IndexOfByPredicate([C](const TObjectPtr<UStaticMeshComponent>& X) { return X.Get() == C; });
	return i != INDEX_NONE && Parts[i].Kind != TEXT("Su") ? i : -1;
}

void AA9House::BeginPlay()
{
	Super::BeginPlay();
	if (Body->GetStaticMesh()) { UA9Ground::Bare(this, Body->Bounds.GetBox().ExpandBy(FVector(12.0, 12.0, 60.0))); }      // odanın içinde ot bitmez
	Near = NewObject<USoundAttenuation>(this);
	FSoundAttenuationSettings& A = Near->Attenuation;
	A.bAttenuate = A.bSpatialize = true; A.AttenuationShapeExtents = FVector(60.f); A.FalloffDistance = 1500.f;
	A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.dBAttenuationAtMax = -40.f;
	A.bEnableReverbSend = true; A.ReverbSendMethod = EReverbSendMethod::Linear; A.ReverbWetLevelMin = 0.25f; A.ReverbWetLevelMax = 0.7f; A.ReverbDistanceMin = 60.f; A.ReverbDistanceMax = 700.f;
	A.bEnableOcclusion = true; A.OcclusionTraceChannel = ECC_Visibility; A.bUseComplexCollisionForOcclusion = true;      // duvarın ardındaki musluk boğuk gelir, kapı açılınca açılır
	A.OcclusionLowPassFilterFrequency = 900.f; A.OcclusionVolumeAttenuation = 0.45f; A.OcclusionInterpolationTime = 0.35f;

	if (Body->GetStaticMesh() && Body->GetMaterial(0)) { Skin = Body->CreateDynamicMaterialInstance(0); }
	else { UE_LOG(LogA9House, Error, TEXT("[A9] EV: govde modeli ya da malzemesi yok")); }
	const FVector O = GetActorLocation(); const double Yaw = FMath::DegreesToRadians(GetActorRotation().Yaw);
	if (Skin)
	{
		Skin->SetVectorParameterValue(TEXT("EvYer"), FLinearColor(O.X, O.Y, O.Z, 0.f));
		Skin->SetVectorParameterValue(TEXT("EvYon"), FLinearColor(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.f, 0.f));
	}
	Moves.SetNum(Parts.Num());
	int32 Missing = 0;
	const FString Mine = Ours();
	for (int32 i = 0; i < Parts.Num(); ++i)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		Comps.Add(C);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(Parts[i].Mesh);
		C->SetupAttachment(Body);
		C->SetRelativeLocation(Parts[i].At);
		C->SetCastShadow(false);
		C->SetCachedMaxDrawDistance(4500.f);
		const bool bWater = Parts[i].Kind == TEXT("Su");
		C->SetCollisionProfileName(bWater ? TEXT("NoCollision") : TEXT("BlockAllDynamic"));
		if (Parts[i].Kind != TEXT("Kapi") && Parts[i].Kind != TEXT("Kayan")) { C->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore); }      // dolap kapağı oyuncuyu sıkıştırmaz
		if (bWater || Parts[i].Kind == TEXT("Radyo")) { C->SetVisibility(false); }
		C->RegisterComponent();
		if (Skin && !bWater && Parts[i].Mesh && Parts[i].Mesh->GetName().StartsWith(Mine)) { C->SetMaterial(0, Skin); }
		const bool bOurs = Parts[i].Mesh && Parts[i].Mesh->GetName().StartsWith(Mine);      // giriş kapısı dış cephenin boyasını kullanır (0-2: boya)
		for (int32 k = 0; k < 3; ++k) { C->SetCustomPrimitiveDataFloat(k, bOurs ? 0.f : 1.f); }
		if (!Parts[i].Mesh) { ++Missing; }
		if (Parts[i].Kind == TEXT("Telsiz")) { Wireless(i); }
		if (Parts[i].Kind == TEXT("TV") || Parts[i].Kind == TEXT("Radyo"))
		{
			// Alıcı ve yayınlar eski üssün kendi sistemidir (UA9MediaSet); burada yalnız yeri ve ekran ölçüsü verilir.
			const bool bTv = Parts[i].Kind == TEXT("TV");
			UA9MediaSet* S = NewObject<UA9MediaSet>(this);
			S->SetupAttachment(Body);
			const FVector F = Parts[i].Axis.GetSafeNormal2D();
			S->SetRelativeTransform(FTransform(FRotator(0.0, FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X)), 0.0), Parts[i].At + (bTv ? F * 0.6 : FVector(0.0, 0.0, -8.0)), bTv ? FVector(1.0, 1.82, 1.25) : FVector::OneVector));
			S->RegisterComponent();
			S->Build(bTv, !bTv && !Radio(i), bTv ? 4.0 : 1240.0, 0, 1.f);
			Sets.Add(i, S);
		}
	}
	if (const int32 F = Find(TEXT("Buzdolabi")); F != INDEX_NONE) { Loop(F, TEXT("BuzUgultu"), 0.30f); }
	// Veranda lambası, uydu biçimli avizenin yerinde (Tools/a9_fc_ev.py: -1,70 0,35 2,28).
	Porch = NewObject<UPointLightComponent>(this);
	Porch->SetMobility(EComponentMobility::Movable); Porch->SetupAttachment(Body); Porch->SetRelativeLocation(PorchSpot());
	Porch->SetIntensityUnits(ELightUnits::Candelas); Porch->SetIntensity(0.f); Porch->SetLightColor(FLinearColor(1.f, 0.74f, 0.42f)); Porch->SetAttenuationRadius(1100.f); Porch->SetSourceRadius(9.f); Porch->SetCastShadows(true); Porch->SetVisibility(false);
	Porch->RegisterComponent();
	if (const int32 V = Find(TEXT("LmbVeranda")); V != INDEX_NONE) { Moves[V].bOn = true; Moves[V].At = Moves[V].Want = Parts[V].Amount; Pose(V); }
	if (Diner())      // gece gündüz açık: floresanlar yanar, soğutucu ve floresan uğuldar
	{
		LampWant[0] = 1.f;
		if (const int32 S = Find(TEXT("LmbSalon")); S != INDEX_NONE) { Moves[S].bOn = true; Moves[S].At = Moves[S].Want = Parts[S].Amount; Pose(S); }
		if (const int32 S = Find(TEXT("Kasa")); S != INDEX_NONE) { Loop(S, TEXT("BuzUgultu"), 0.34f); }
	}
	AA9Loose::Lay(this, Mine.Mid(3, Mine.Len() - 4));      // "SM_BA_" -> BA
	bLampDirty = true; Lamps(0.f);
	UE_LOG(LogA9House, Display, TEXT("[A9] EV: %d parca, %d modeli yok"), Parts.Num(), Missing);
}

void AA9House::Play(const TCHAR* Name, const FVector& At, float Level, float Pitch) const
{
	if (bQuiet) { return; }
	if (USoundBase* S = Wave(Name)) { UGameplayStatics::PlaySoundAtLocation(this, S, At, FRotator::ZeroRotator, Level, Pitch * FMath::FRandRange(0.97f, 1.03f), 0.f, Near); }
}

UAudioComponent* AA9House::Loop(int32 Part, const TCHAR* Name, float Level)
{
	Hush(Part, 0.05f);
	USoundWave* S = Cast<USoundWave>(Wave(Name));
	if (!S) { return nullptr; }
	S->bLooping = true;
	UAudioComponent* C = NewObject<UAudioComponent>(this);
	C->bAutoDestroy = false; C->SetupAttachment(Comps[Part]); C->AttenuationSettings = Near;
	C->SetSound(S); C->SetVolumeMultiplier(Level); C->RegisterComponent();
	C->FadeIn(0.18f, 1.f);
	Loops.Add(Part, C);
	return C;
}

void AA9House::Hush(int32 Part, float Fade)
{
	TObjectPtr<UAudioComponent> C;
	if (Loops.RemoveAndCopyValue(Part, C) && C) { C->bAutoDestroy = true; C->FadeOut(Fade, 0.f); }
}

void AA9House::Pose(int32 i)
{
	const FA9Part& P = Parts[i];
	if (Slides(P.Kind)) { Comps[i]->SetRelativeLocation(P.At + P.Axis * Moves[i].At); return; }
	FVector Lift = FVector::ZeroVector;
	if (P.Kind == TEXT("Telefon") && P.Amount != 0.f) { Lift = FVector(0.0, 0.0, 16.0) * (Moves[i].At / P.Amount); }
	Comps[i]->SetRelativeLocationAndRotation(P.At + Lift, FQuat(P.Axis.GetSafeNormal(), FMath::DegreesToRadians(Moves[i].At)));
}

/** Oda kapısının önünde biri varsa kanat durur ve bekler. */
bool AA9House::Blocked(int32 i, float Next) const
{
	if (Parts[i].Kind != TEXT("Kapi") || Parts[i].Name.ToString().StartsWith(TEXT("Buz"))) { return false; }
	const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0);
	if (!P || !Parts[i].Mesh) { return false; }
	const FVector H = GetActorTransform().InverseTransformPosition(P->GetActorLocation()) - Parts[i].At;
	const FBox B = Parts[i].Mesh->GetBoundingBox();
	auto Gap = [&](float Deg)
	{
		const FVector L = FQuat(Parts[i].Axis.GetSafeNormal(), FMath::DegreesToRadians(Deg)).UnrotateVector(H);
		return FMath::Sqrt(FMath::Square(FMath::Max3(B.Min.X - L.X, 0.0, L.X - B.Max.X)) + FMath::Square(FMath::Max3(B.Min.Y - L.Y, 0.0, L.Y - B.Max.Y)));
	};
	return Gap(Next) < 30.0 && Gap(Next) < Gap(Moves[i].At);
}

void AA9House::Use(int32 i, const APawn* Who)
{
	if (!Parts.IsValidIndex(i)) { return; }
	const FA9Part& P = Parts[i]; FMove& M = Moves[i];
	const FVector At = Comps[i]->Bounds.Origin;
	const FName K = P.Kind;
	if (K == TEXT("TV") || K == TEXT("Radyo"))
	{
		// Tek tuş: aç, sıradaki yayın, son yayından sonra kapat.
		UA9MediaSet* S = Sets.FindRef(i);
		const int32 Last = 2;
		if (!S->IsOn()) { M.Press = 1; S->TuneTo(K == TEXT("TV") ? 4.0 : 1240.0); S->SetOn(true); Play(K == TEXT("TV") ? TEXT("TV_Ac") : TEXT("Dugme"), At, 0.8f); }
		else if (M.Press < Last) { ++M.Press; S->TuneTo(K == TEXT("TV") ? 9.0 : 880.0); Play(TEXT("Dugme"), At, 0.7f); }
		else { S->SetOn(false); M.Press = 0; Play(TEXT("Dugme"), At, 0.7f); }
		M.bOn = S->IsOn();
	}
	else if (K == TEXT("Lamba"))
	{
		if (P.Room == 5) { bPorch = !bPorch; M.bOn = bPorch; }
		if (P.Room >= 0 && P.Room < 5) { LampWant[P.Room] = LampWant[P.Room] > 0.5f ? 0.f : 1.f; M.bOn = LampWant[P.Room] > 0.5f; bLampDirty = true; }
		M.Want = M.bOn ? P.Amount : 0.f; M.bLive = true;
		if (P.Amount == 0.f) { M.Hold = 0.30f; Play(TEXT("Ip"), At, 0.7f); } else { Play(TEXT("Lamba"), At, 0.6f, M.bOn ? 1.05f : 0.93f); }
	}
	else if (K == TEXT("Musluk"))
	{
		M.bOn = !M.bOn; M.Want = M.bOn ? P.Amount : 0.f; M.bLive = true;
		const int32 S = Find(P.Stream);
		if (S != INDEX_NONE)
		{
			Comps[S]->SetVisibility(M.bOn); Moves[S].bOn = M.bOn;
			if (M.bOn) { const bool bShower = P.Stream == TEXT("SuDus"); Loop(S, bShower ? TEXT("Dus") : TEXT("Musluk"), bShower ? 0.9f : 0.65f); } else { Hush(S, 0.35f); }
		}
		Play(TEXT("Dugme"), At, 0.35f, 0.8f);
	}
	else if (K == TEXT("Sifon")) { if (!M.bLive) { M.Want = P.Amount; M.Hold = 0.45f; M.bLive = true; Play(TEXT("Sifon"), At, 0.9f); } }
	else if (K == TEXT("Goz")) { M.bOn = !M.bOn; M.bLive = true; Play(TEXT("Dugme"), At, 0.6f); if (M.bOn) { Loop(i, TEXT("Goz_Isin"), 0.7f); } else { Hush(i, 0.8f); } }
	else if (K == TEXT("Klima")) { M.bOn = !M.bOn; Play(TEXT("Klima_Ac"), At, 0.8f, M.bOn ? 1.f : 0.85f); if (M.bOn) { Loop(i, TEXT("Klima"), 0.75f); } else { Hush(i, 0.9f); } }
	else if (K == TEXT("Telefon"))
	{
		M.bOn = !M.bOn; M.Want = M.bOn ? P.Amount : 0.f; M.bLive = true;
		Play(M.bOn ? TEXT("Tel_Kaldir") : TEXT("Tel_Koy"), At, 0.8f);
		if (M.bOn && bCalling) { bCalling = false; bTook = true; UE_LOG(LogA9House, Display, TEXT("[A9] EV telefon acildi, %d. calista"), CallBells); } else if (M.bOn) { Loop(i, TEXT("Tel_Ses"), 0.22f); } else { Hush(i, 0.02f); }
	}
	else if (K == TEXT("Plak")) { Disc(i); }
	else if (K == TEXT("Koltuk") || K == TEXT("Yatak"))
	{
		// Yastık yeri gösterir; eksen yüzün döneceği yöndür. Oturanın gözü minderden 72 cm, uzananınki 16 cm yukarıdadır.
		if (const AA9Walker* W = Cast<AA9Walker>(Who))
		{
			const bool bBed = K == TEXT("Yatak"); const FVector F = GetActorTransform().TransformVectorNoScale(P.Axis.GetSafeNormal2D());
			const_cast<AA9Walker*>(W)->Rest(At + F * (bBed ? 0.0 : 30.0) + FVector(0.0, 0.0, bBed ? 16.0 : 72.0 - 10.0), static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X))), bBed);
		}
	}
	else if (Turns(K) || Slides(K))
	{
		const TCHAR *Open = nullptr, *Shut = nullptr; Voices(P, Open, Shut);
		M.bOn = !M.bOn; M.Want = M.bOn ? P.Amount : 0.f; M.bLive = true;
		if (M.bOn) { Play(Open, At, 0.8f); } else if (Slides(K)) { Play(Shut, At, 0.8f); }
	}
	UE_LOG(LogA9House, Display, TEXT("[A9] EV %s %s"), *P.Name.ToString(), M.bOn ? TEXT("acik") : TEXT("kapali"));
}

void AA9House::Call(bool bOn) { bCalling = bOn; CallIn = 0.f; CallBells = 0; if (bOn) { bTook = false; if (const int32 i = Find(TEXT("Telefon")); i != INDEX_NONE && Moves[i].bOn) { PutDown(); } } }
void AA9House::PutDown()
{
	const int32 i = Find(TEXT("Telefon")); if (i == INDEX_NONE || !Moves[i].bOn) { return; }
	Moves[i].bOn = false; Moves[i].Want = 0.f; Moves[i].bLive = true; Hush(i, 0.02f); Play(TEXT("Tel_Koy"), Comps[i]->Bounds.Origin, 0.8f);
}

bool AA9House::Keeps(FName K) const { return K != TEXT("Su") && K != TEXT("Sifon") && K != TEXT("Telefon") && K != TEXT("Plak") && K != TEXT("Koltuk") && K != TEXT("Yatak"); }

void AA9House::Remember(TMap<FString, int32>& Out) const
{
	for (int32 i = 0; i < Moves.Num(); ++i)
	{
		if (Keeps(Parts[i].Kind)) { Out.Add(Place.ToString() / Parts[i].Name.ToString(), Moves[i].bOn ? FMath::Max(1, Moves[i].Press) : 0); }
	}
}

void AA9House::Restore(const TMap<FString, int32>& In)
{
	bQuiet = true;
	for (int32 i = 0; i < Moves.Num(); ++i)
	{
		const int32* W = Keeps(Parts[i].Kind) ? In.Find(Place.ToString() / Parts[i].Name.ToString()) : nullptr;
		if (!W) { continue; }
		for (int32 k = 0; k < 4 && (Moves[i].bOn ? FMath::Max(1, Moves[i].Press) : 0) != *W; ++k) { Use(i, nullptr); }
		if (Turns(Parts[i].Kind) || Slides(Parts[i].Kind)) { Moves[i].At = Moves[i].Want; Moves[i].Speed = 0.f; Moves[i].bLive = false; Pose(i); }
	}
	bLampDirty = true; bQuiet = false;
}

void AA9House::Focus(int32 i)
{
	if (i == Lit) { return; }
	auto Own = [this](int32 k) { return Comps.IsValidIndex(k) && Parts[k].Name != TEXT("KapiOn"); };
	if (Own(Lit)) { Comps[Lit]->SetCustomPrimitiveDataFloat(0, 0.f); }
	Lit = i;
	if (Own(Lit)) { Comps[Lit]->SetCustomPrimitiveDataFloat(0, 1.f); }
}

bool AA9House::Radio(int32 i)
{
	const UMaterialInterface* Own = Body->GetMaterial(0) ? Body->GetMaterial(0)->GetBaseMaterial() : nullptr; if (!Own) { return false; }
	FString Code = Own->GetName(); if (!Code.Split(TEXT("_Esya"), &Code, nullptr)) { return false; }
	const TCHAR* Kind = nullptr; UMaterialInterface* Mat = nullptr;
	for (const TCHAR* K : { TEXT("Krem"), TEXT("Ceviz") }) { const FString N = FString::Printf(TEXT("%s_Fr%s"), *Code, K); Mat = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Florida/RadyoAlici/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet); if (Mat) { Kind = K; break; } }
	if (!Mat || !Parts[i].Mesh) { return false; }
	bDialPlain = FCString::Strcmp(Kind, TEXT("Krem")) == 0;
	// Radyo eski kutunun yerine, onun altının değdiği yere oturur: masanın üstünde havada durmaz.
	const FBox B = Parts[i].Mesh->GetBoundingBox(); FVector F = Parts[i].Axis.GetSafeNormal2D(); if (F.IsNearlyZero()) { F = FVector(0.989, -0.149, 0.0); }      // Earl'ün masası: Tools/a9_cv_oda.py, radyo9
	const FTransform Seat(FRotator(0.0, FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X)), 0.0), Parts[i].At + FVector(B.GetCenter().X, B.GetCenter().Y, B.Min.Z + (bDialPlain ? 0.5 : 0.35)));
	for (const FString& N : { FString::Printf(TEXT("SM_FR_%s"), Kind), FString(TEXT("SM_FR_Ibre")), FString(TEXT("SM_FR_Dugme")), FString::Printf(TEXT("SM_FR_%sIsik"), Kind) })
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Florida/RadyoAlici/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9House, Error, TEXT("[A9] EKSIK MODEL: %s"), *N); }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetupAttachment(Dial.Num() ? static_cast<USceneComponent*>(Dial[0]) : static_cast<USceneComponent*>(Body));
		if (!Dial.Num()) { C->SetRelativeTransform(Seat); } C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetCachedMaxDrawDistance(4500.f); C->RegisterComponent();
		if (Dial.Num() < 3) { C->SetMaterial(0, Mat); Dress(C, true); } else { C->SetVisibility(false); }
		Dial.Add(C);
	}
	Under(Dial[0]); DialOf = i; DialWas = -1.0; return true;
}

void AA9House::Under(UStaticMeshComponent* C)
{
	UStaticMesh* Flat = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")); UMaterialInterface* S = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Florida/Kasaba/M_FL_EsyaGolge.M_FL_EsyaGolge"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!C || !C->GetStaticMesh() || !Flat || !S) { return; }
	const FBox B = C->GetStaticMesh()->GetBoundingBox(); UStaticMeshComponent* P = NewObject<UStaticMeshComponent>(this); P->SetMobility(EComponentMobility::Movable); P->SetStaticMesh(Flat); P->SetMaterial(0, S); P->SetupAttachment(C);
	P->SetRelativeLocation(FVector(B.GetCenter().X, B.GetCenter().Y, B.Min.Z - 0.05)); P->SetRelativeScale3D(FVector(B.GetExtent().X * 3.6, B.GetExtent().Y * 3.2, 100.0) * 0.01); P->SetCollisionEnabled(ECollisionEnabled::NoCollision); P->SetCastShadow(false); P->SetCachedMaxDrawDistance(1500.f); P->SetCustomPrimitiveDataFloat(0, 1.3f); P->RegisterComponent();
}

void AA9House::Wireless(int32 i)
{
	const UMaterialInterface* Own = Body->GetMaterial(0) ? Body->GetMaterial(0)->GetBaseMaterial() : nullptr; FString Code = Own ? Own->GetName() : FString(); if (!Code.Split(TEXT("_Esya"), &Code, nullptr) || !Parts[i].Mesh) { return; }
	const FString N = Code + TEXT("_FrTelsiz"); UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Florida/RadyoAlici/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!Mat) { return; }
	const FBox B = Parts[i].Mesh->GetBoundingBox(); FVector F = Parts[i].Axis.GetSafeNormal2D(); if (F.IsNearlyZero()) { F = FVector(-0.989, 0.149, 0.0); }      // siren odası: masa doğu duvarında, yüzü oturana (Tools/a9_so_oda.py)
	const FTransform Seat(FRotator(0.0, FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X)), 0.0), Parts[i].At + FVector(B.GetCenter().X, B.GetCenter().Y, B.Min.Z + 0.1));
	auto Put = [&](const TCHAR* Name, const FTransform& T, UMaterialInterface* M, USceneComponent* On)
	{
		const FString P = FString::Printf(TEXT("/Game/Florida/RadyoAlici/%s.%s"), Name, Name); UStaticMesh* S = LoadObject<UStaticMesh>(nullptr, *P, nullptr, LOAD_NoWarn | LOAD_Quiet); if (!S) { UE_LOG(LogA9House, Error, TEXT("[A9] EKSIK MODEL: %s"), Name); return static_cast<UStaticMeshComponent*>(nullptr); }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(S); C->SetupAttachment(On); C->SetRelativeTransform(T); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetCachedMaxDrawDistance(4500.f); C->RegisterComponent(); if (M) { C->SetMaterial(0, M); Dress(C, true); } return C;
	};
	UStaticMeshComponent* Set = Put(TEXT("SM_FR_Telsiz"), Seat, Mat, Body); if (!Set) { return; }
	Under(Set); Under(Put(TEXT("SM_FR_Mikrofon"), FTransform(FRotator(0.0, -14.0, 0.0), FVector(21.0, -30.0, 0.0)), Mat, Set));      // mikrofon öne ve yana: konuşan elini uzatır
	if (UStaticMeshComponent* L = Put(TEXT("SM_FR_TelsizLamba"), FTransform(FVector(13.7, 16.5, 9.56)), nullptr, Set)) { L->SetCustomPrimitiveDataFloat(1, 0.7f); }
	if (Comps.IsValidIndex(i) && Comps[i]) { Comps[i]->SetVisibility(false); }
}

/** İbre kadranda istasyonun yerinde durur, düğme onunla döner, lamba yavaşça ısınır ve söner. */
void AA9House::RadioTick(float Dt)
{
	if (Dial.Num() < 4) { return; } const UA9MediaSet* S = Sets.FindRef(DialOf); if (!S) { return; }
	DialGlow = FMath::FInterpTo(DialGlow, S->IsOn() ? 1.f : 0.f, Dt, S->IsOn() ? 1.6f : 5.f); const bool bLit = DialGlow > 0.02f; if (Dial[3]->IsVisible() != bLit) { Dial[3]->SetVisibility(bLit); }
	if (bLit) { Dial[3]->SetCustomPrimitiveDataFloat(1, DialGlow); }
	const double To = S->Dial(), Now = DialWas < 0.0 ? To : FMath::FInterpTo(DialWas, To, static_cast<double>(Dt), 5.0); if (FMath::Abs(Now - DialWas) < 0.02) { return; } DialWas = Now;
	const FVector2D R = A9Media::Range(0); const double T = FMath::Clamp((Now - R.X) / (R.Y - R.X), 0.0, 1.0);
	Dial[1]->SetRelativeLocation(bDialPlain ? FVector(6.09, -1.31 - 9.20 * T, 11.3) : FVector(7.62, 9.0 - 15.8 * T, 15.0));
	Dial[2]->SetRelativeLocationAndRotation(bDialPlain ? FVector(5.98, -9.51, 4.83) : FVector(7.45, -10.66, 8.76), FRotator(0.0, 0.0, -T * 1500.0));
}

void AA9House::Tick(float Dt)
{
	Super::Tick(Dt); RadioTick(Dt);
	Dt = FMath::Min(Dt, 0.05f);
	for (int32 i = 0; i < Moves.Num(); ++i)
	{
		FMove& M = Moves[i];
		if (!M.bLive) { continue; }
		const FA9Part& P = Parts[i];
		if (P.Kind == TEXT("Goz"))      // tel yavaş ısınır, daha yavaş soğur
		{
			M.At = FMath::FInterpTo(M.At, M.bOn ? 1.f : 0.f, Dt, M.bOn ? 0.55f : 0.30f);
			if (FMath::Abs(M.At - (M.bOn ? 1.f : 0.f)) < 0.004f) { M.At = M.bOn ? 1.f : 0.f; M.bLive = false; }
			Comps[i]->SetCustomPrimitiveDataFloat(1, M.At);
			continue;
		}
		if (P.Kind == TEXT("Lamba") && P.Amount == 0.f)      // ip çekilir, geri gelir
		{
			M.Hold -= Dt; Comps[i]->SetRelativeLocation(P.At - FVector(0.0, 0.0, 5.0 * FMath::Sin(PI * FMath::Clamp(M.Hold / 0.30f, 0.f, 1.f))));
			if (M.Hold <= 0.f) { M.bLive = false; }
			continue;
		}
		if (P.Kind == TEXT("Sifon")) { M.Hold -= Dt; if (M.Hold <= 0.f) { M.Want = 0.f; } }
		const float K = P.Kind == TEXT("Kapi") ? 26.f : P.Kind == TEXT("Lamba") || P.Kind == TEXT("Sifon") ? 420.f : 48.f, D = 2.f * FMath::Sqrt(K) * 0.88f;
		M.Speed += ((M.Want - M.At) * K - M.Speed * D) * Dt;
		const float Next = M.At + M.Speed * Dt;
		if (Blocked(i, Next)) { M.Speed = 0.f; continue; }
		M.At = Next;
		const float Scale = FMath::Max(FMath::Abs(P.Amount), 1.f);
		if (FMath::Abs(M.Want - M.At) < Scale * 0.004f && FMath::Abs(M.Speed) < Scale * 0.05f && M.Hold <= 0.f)
		{
			M.At = M.Want; M.Speed = 0.f; M.bLive = false;
			if (M.Want == 0.f && (P.Kind == TEXT("Kapi") || P.Kind == TEXT("Kapak") || P.Kind == TEXT("Firin")))
			{
				const TCHAR *Open = nullptr, *Shut = nullptr; Voices(P, Open, Shut); Play(Shut, Comps[i]->Bounds.Origin, 0.75f);
			}
		}
		Pose(i);
		if (P.Kind == TEXT("Kapi") || P.Kind == TEXT("Firin")) { bLampDirty = true; }
	}
	if (bCalling && (CallIn -= Dt) <= 0.f)
	{
		CallIn = 6.f; ++CallBells; const int32 i = Find(TEXT("Telefon")); USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Florida/AgirKurtarma/Ses/SW_AK_Telefon_%d"), FMath::RandRange(1, 3)), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (UA9Ears* E = UA9Ears::Get(this); E && S && i != INDEX_NONE) { E->Strike(S, Comps[i]->Bounds.Origin, 0.9f, 1.f, 0.2f); }
	}
	Lamps(Dt);
	Air();
	if (RecordLeft > 0.f && (RecordLeft -= Dt) <= 0.f) { RecordLeft = 0.f; if (const int32 J = Find(TEXT("Plak")); J != INDEX_NONE) { Moves[J].bOn = false; } }
	if (DropIn > 0.f && (DropIn -= Dt) <= 0.f)
	{
		DropIn = 0.f;
		const FString P = FString::Printf(TEXT("/Game/Florida/Ses/SW_LL_Plak%d.SW_LL_Plak%d"), Record, Record);
		USoundBase* S = LoadObject<USoundBase>(nullptr, *P, nullptr, LOAD_NoWarn | LOAD_Quiet); const int32 J = Find(TEXT("Plak"));
		if (!S) { UE_LOG(LogA9House, Error, TEXT("[A9] EKSIK SES: %s"), *P); }
		else if (J != INDEX_NONE)
		{
			UAudioComponent* V = NewObject<UAudioComponent>(this);
			V->SetupAttachment(Comps[J]); V->AttenuationSettings = Near; V->SetSound(S); V->SetVolumeMultiplier(0.8f); V->RegisterComponent(); V->Play();
			Loops.Add(J, V); RecordLeft = S->GetDuration();
		}
	}
	if (Porch)
	{
		// Işığın gücü ekranın birimindedir: 1,5 m öteki beyaz duvar gece 0,55. Gündüz güneşin yanında aynı ampul yirmide birdir (göz kısılır).
		PorchNow = FMath::FInterpConstantTo(PorchNow, bPorch ? 1.f : 0.f, Dt, 8.f);
		const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const float K = PorchNow * FMath::Lerp(0.05f, 1.f, Sky ? Sky->Night() : 1.f);
		if (FMath::Abs(K - PorchShown) > 0.004f)
		{
			PorchShown = K; Porch->SetIntensity(PorchPower() * K); Porch->SetVisibility(K > 0.08f);
			if (Shell) { Shell->GetStaticMeshComponent()->SetCustomPrimitiveDataFloat(3, PorchNow * FMath::Max(0.35f, K)); }
		}
	}
}

/** Müzik kutusu: düğmeye basınca kol plağı bulur, yatırır, iğne iner; çalarken basınca susar. */
void AA9House::Disc(int32 i)
{
	FMove& M = Moves[i];
	if (DropIn > 0.f) { return; }
	const FVector At = Comps[i]->Bounds.Origin;
	Play(TEXT("Plak_Kol"), At, 0.8f);
	if (M.bOn) { Hush(i, 0.25f); M.bOn = false; RecordLeft = 0.f; return; }
	Record = (Record + 1) % 3; DropIn = 3.05f; M.bOn = true;
}

void AA9House::Dress(UStaticMeshComponent* C, bool bOwn)
{
	if (bOwn)
	{
		UMaterialInstanceDynamic* M = C->CreateDynamicMaterialInstance(0); if (!M) { return; } const FVector O = GetActorLocation(); const double Yaw = FMath::DegreesToRadians(GetActorRotation().Yaw);
		M->SetVectorParameterValue(TEXT("EvYer"), FLinearColor(O.X, O.Y, O.Z, 0.f)); M->SetVectorParameterValue(TEXT("EvYon"), FLinearColor(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.f, 0.f)); SkinOwn.Add(M); bLampDirty = true; return;
	}
	if (!SkinLoose)
	{
		// Eşya hangi odadaysa onun ışığını alır: M_BA_Esya'nın yanındaki M_BA_El (Tools/a9_el_ortak.py).
		if (const UMaterialInterface* Own = Body->GetMaterial(0) ? Body->GetMaterial(0)->GetBaseMaterial() : nullptr)
		{
			FString Path = Own->GetPathName(); if (Path.Contains(TEXT("_Esya"))) { Path.ReplaceInline(TEXT("_Esya"), TEXT("_El")); if (UMaterialInterface* El = LoadObject<UMaterialInterface>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) { C->SetMaterial(0, El); } else { UE_LOG(LogA9House, Warning, TEXT("[A9] EV: elde tutulan esyanin malzemesi yok: %s"), *Path); } }
		}
		SkinLoose = C->CreateDynamicMaterialInstance(0); if (!SkinLoose) { return; }
		const FVector O = GetActorLocation(); const double Yaw = FMath::DegreesToRadians(GetActorRotation().Yaw);
		SkinLoose->SetVectorParameterValue(TEXT("EvYer"), FLinearColor(O.X, O.Y, O.Z, 0.f)); SkinLoose->SetVectorParameterValue(TEXT("EvYon"), FLinearColor(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.f, 0.f));
	}
	C->SetMaterial(0, SkinLoose); bLampDirty = true;
}

/** Odaların lambaları ve dolapların içi: tek malzeme okur. */
void AA9House::Lamps(float Dt)
{
	const float Rel = GRelief.GetValueOnGameThread();
	if (Skin && Rel != ReliefNow) { ReliefNow = Rel; Skin->SetScalarParameterValue(TEXT("Kabarti"), Rel); }
	if (!bLampDirty || !Skin) { return; }
	bool bMoving = false;
	for (int32 k = 0; k < 5; ++k)
	{
		Lamp[k] = Dt > 0.f ? FMath::FInterpConstantTo(Lamp[k], LampWant[k], Dt, 9.f) : LampWant[k];
		bMoving |= Lamp[k] != LampWant[k];
	}
	auto Ajar = [this](const TCHAR* N) { const int32 i = Find(N); return i != INDEX_NONE && Parts[i].Amount != 0.f ? FMath::Clamp(FMath::Abs(Moves[i].At / Parts[i].Amount) * 8.f, 0.f, 1.f) : 0.f; };
	const float In[3] = { Ajar(TEXT("Buzdolabi")), Ajar(TEXT("Buzluk")), Ajar(TEXT("Firin")) };
	Skin->SetVectorParameterValue(TEXT("Lamba"), FLinearColor(Lamp[0], Lamp[1], Lamp[2], Lamp[3]));
	Skin->SetScalarParameterValue(TEXT("Lamba5"), Lamp[4]);
	Skin->SetVectorParameterValue(TEXT("Ic"), FLinearColor(In[0], In[1], In[2], 0.f));
	for (UMaterialInstanceDynamic* M : SkinOwn) { if (M) { M->SetVectorParameterValue(TEXT("Lamba"), FLinearColor(Lamp[0], Lamp[1], Lamp[2], Lamp[3])); M->SetScalarParameterValue(TEXT("Lamba5"), Lamp[4]); } }
	if (SkinLoose) { SkinLoose->SetVectorParameterValue(TEXT("Lamba"), FLinearColor(Lamp[0], Lamp[1], Lamp[2], Lamp[3])); SkinLoose->SetScalarParameterValue(TEXT("Lamba5"), Lamp[4]); }
	bLampDirty = bMoving;
}

int32 AA9House::RoomAt(const FVector& World) const
{
	const FVector L = GetActorTransform().InverseTransformPosition(World) * 0.01;
	const double X = L.X, Y = -L.Y;
	if (Diner()) { return L.Z > -0.4 && L.Z < 2.7 && FMath::Abs(X) < 5.4 && FMath::Abs(Y) < 3.05 ? 0 : -1; }
	if (L.Z < -0.6 || L.Z > 2.7 || X < -6.9 || X > 3.4 || Y < 0.1 || Y > 7.95) { return -1; }
	if (X > -2.6) { if (Y < 1.24 && X < -0.8) { return -1; } return Y < 4.55 ? 0 : 1; }
	return Y < 4.25 ? 2 : X > -5.15 ? 3 : 4;
}

const TCHAR* AA9House::FloorAt(const FVector& World) const
{
	const FVector L = GetActorTransform().InverseTransformPosition(World) * 0.01;
	if (Diner()) { return TEXT("Asfalt"); }      // karo
	switch (RoomAt(World)) { case 0: return L.X > -0.79 ? TEXT("Hali") : TEXT("Asfalt"); case 1: case 3: return TEXT("Asfalt"); default: return TEXT("Tahta"); }
}

float AA9House::Openness(const FVector& World) const
{
	const int32 R = RoomAt(World);
	if (R < 0) { return 1.f; }
	if (Diner()) { const int32 D = Find(TEXT("KapiOn")); return 0.10f + (D != INDEX_NONE && Parts[D].Amount != 0.f ? 0.45f * FMath::Clamp(Moves[D].At / Parts[D].Amount, 0.f, 1.f) : 0.f); }
	const int32 G = Find(TEXT("KapiBahce"));
	const float Glass = G != INDEX_NONE && Parts[G].Amount != 0.f ? FMath::Clamp(Moves[G].At / Parts[G].Amount, 0.f, 1.f) : 0.f;
	return (R == 1 ? 0.14f + 0.50f * Glass : R == 0 ? 0.12f + 0.22f * Glass : R == 4 ? 0.04f : 0.09f);
}

/** Dinleyen odaya girince o odanın yankısı ve durgun havası; çıkınca ikisi de çekilir. */
void AA9House::Air()
{
	const APlayerCameraManager* C = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!C) { return; }
	const int32 R = RoomAt(C->GetCameraLocation());
	if (R == Heard) { return; }
	Heard = R;
	if (R < 0)
	{
		UGameplayStatics::DeactivateReverbEffect(this, TEXT("Ev"));
		if (Tone) { Tone->FadeOut(0.6f, 0.f); }
		return;
	}
	static const float Decay[5] = { 0.42f, 0.62f, 0.38f, 0.95f, 0.26f }, Wet[5] = { 0.30f, 0.42f, 0.26f, 0.62f, 0.18f }, High[5] = { 0.45f, 0.75f, 0.40f, 0.86f, 0.25f };
	UReverbEffect* E = NewObject<UReverbEffect>(this);
	E->DecayTime = Decay[R]; E->DecayHFRatio = High[R]; E->Gain = Wet[R]; E->GainHF = High[R]; E->Density = 0.9f; E->Diffusion = 0.85f; E->ReflectionsGain = 0.35f; E->ReflectionsDelay = 0.004f; E->LateGain = 0.8f; E->LateDelay = 0.009f;
	UGameplayStatics::ActivateReverbEffect(this, E, TEXT("Ev"), 1.f, 1.f, 0.4f);
	if (!Tone)
	{
		if (USoundWave* S = Cast<USoundWave>(Wave(TEXT("Oda")))) { S->bLooping = true; Tone = UGameplayStatics::CreateSound2D(this, S, 0.5f); if (Tone) { Tone->bAutoDestroy = false; } }
	}
	if (Tone && !Tone->IsPlaying()) { Tone->FadeIn(0.8f, 1.f); } else if (Tone) { Tone->AdjustVolume(0.5f, 1.f); }
}

FString AA9House::Report() const
{
	FString S;
	for (int32 i = 0; i < Parts.Num(); ++i) { if (Moves.IsValidIndex(i) && (Moves[i].bOn || Moves[i].At != 0.f)) { S += FString::Printf(TEXT(" %s=%.0f"), *Parts[i].Name.ToString(), Moves[i].At); } }
	return FString::Printf(TEXT("EV acik:%s | lamba %.1f %.1f %.1f %.1f %.1f | dongu %d | oda %d"), *S, Lamp[0], Lamp[1], Lamp[2], Lamp[3], Lamp[4], Loops.Num(), Heard);
}
