// A9GeoField.cpp

#include "Industry/A9GeoField.h"

#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Industry/A9Geology.h"
#include "Industry/A9Works.h"
#include "Materials/MaterialInterface.h"
#include "Living/A9LivingMoon.h"
#include "Moonbase/A9BaseSite.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Geo, Log, All);

namespace
{
	constexpr double GeoReach = 420.0, GeoLeave = 620.0;
	const TCHAR* const RockPath[] = { TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Tas_1"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Tas_2"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Tas_3"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Tas_4"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Tas_5") };
	float GeoSeconds(int32 Step) { return Step == A9Geo::Core ? 16.f : 5.f; }
}

AA9GeoField::AA9GeoField()
{
	PrimaryActorTick.bCanEverTick = false;      // işi üs çağırır
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;
	Motor = CreateDefaultSubobject<UAudioComponent>(TEXT("Motor"));
	Motor->SetupAttachment(Root);
	Motor->bAutoActivate = false;
	Motor->bAllowSpatialization = false;        // havasız ortam: sondajın sesi botlardan gelir
}

void AA9GeoField::Begin(AA9BaseSite* InSite)
{
	Site = InSite;
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_EX_AracMotor.SW_EX_AracMotor"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Motor->SetSound(S); }
}

UStaticMeshComponent* AA9GeoField::Part(const TCHAR* Path, const FTransform& T, bool bSolid)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(Path) + TEXT(".") + FPaths::GetBaseFilename(Path)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Geo, Error, TEXT("[A9] EKSIK VARLIK: %s"), Path); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(Root);
	C->SetCollisionEnabled(bSolid ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
	C->SetCollisionObjectType(ECC_WorldDynamic);
	C->SetCollisionResponseToAllChannels(ECR_Ignore);
	if (bSolid) { C->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block); }
	C->SetLightingChannels(true, true, false);
	C->SetCullDistance(26000.f);
	C->RegisterComponent();
	C->SetWorldTransform(T);
	Parts.Add(C);
	return C;
}

UInstancedStaticMeshComponent* AA9GeoField::Stack(const TCHAR* Material)
{
	UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, Material, nullptr, LOAD_NoWarn | LOAD_Quiet)) { C->SetMaterial(0, M); }
	else { UE_LOG(LogA9Geo, Error, TEXT("[A9] EKSIK VARLIK: %s"), Material); }
	C->SetupAttachment(Root);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetLightingChannels(true, true, false);
	C->SetCullDistance(9000.f);
	C->RegisterComponent();
	return C;
}

void AA9GeoField::ShowWorks()
{
	const FA9BaseRecord& B = Site->Rec();
	const FA9WorksRecord& W = B.Industry.Works;
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if (!Moon) { return; }
	const int32 Hab = static_cast<int32>(EA9Building::Habitat), Depot = static_cast<int32>(EA9Building::Storage);
	if (PathNow != W.Slabs && A9Base::Running(B, EA9Building::Habitat))
	{
		if (!Slabs) { Slabs = Stack(TEXT("/Game/Aether9/Moonbase/Materials/M_MB_Toprak.M_MB_Toprak")); }
		if (PathNow > W.Slabs) { Slabs->ClearInstances(); PathNow = 0; }
		// Kapıdan üssün ortasına; başka bir yapının altına taş konmaz. Taşlar kaydedilmez, sayıdan yeniden dizilir.
		const FTransform T = Site->Place(Hab);
		for (; PathNow < W.Slabs; ++PathNow)
		{
			const FVector At = T.TransformPosition(FVector(A9Base::Buildings()[Hab].DoorM * 100.0 + 45.0 + (PathNow / 2) * 84.0, PathNow % 2 ? 42.0 : -42.0, 0.0));
			bool bFree = true;
			for (int32 k = 0; k < B.Buildings.Num(); ++k) { bFree &= k == Hab || !B.Buildings[k].State || FVector::Dist2D(B.Buildings[k].At, At) > A9Base::Buildings()[k].RadiusM * 100.0; }
			FVector P, N;
			if (!bFree || !Moon->GroundAt(At, P, N)) { continue; }
			const FRotator R = FRotationMatrix::MakeFromZX(N, T.GetUnitAxis(EAxis::X)).Rotator();
			FRandomStream Rnd(PathNow * 71 + 5);
			Slabs->AddInstance(FTransform(R + FRotator(0, Rnd.FRandRange(-1.6f, 1.6f), 0), P + N * 1.2, FVector(0.80, 0.80, 0.05)), true);
		}
	}
	// Bir külçe 20 kg, en çok 30 külçe görünür.
	const int32 Want = FMath::Min(30, FMath::CeilToInt((W.Iron + W.Alloy) / 20.f));
	if (BarsNow != Want && A9Base::Running(B, EA9Building::Storage))
	{
		if (!Bars) { Bars = Stack(TEXT("/Game/Aether9/Expedition/Materials/M_EX_Alu.M_EX_Alu")); }
		Bars->ClearInstances();
		BarsNow = Want;
		const FTransform T = Site->Place(Depot);
		const double Out = A9Base::Buildings()[Depot].RadiusM * 100.0 + 90.0;
		FVector P, N;
		if (!Moon->GroundAt(T.TransformPosition(FVector(Out, 0, 0)), P, N)) { return; }
		for (int32 k = 0; k < Want; ++k)
		{
			const int32 Row = k / 6, In = k % 6;      // her kat bir öncekine çapraz
			const FVector L = Row % 2 ? FVector((In - 2.5) * 11.0, 0, 0) : FVector(0, (In - 2.5) * 11.0, 0);
			Bars->AddInstance(FTransform(FRotator(0, T.Rotator().Yaw + (Row % 2 ? 90.0 : 0.0), 0), P + FRotator(0, T.Rotator().Yaw, 0).RotateVector(L) + FVector(0, 0, 3.0 + Row * 7.0), FVector(0.62, 0.095, 0.065)), true);
		}
	}
}

void AA9GeoField::PlaceSites()
{
	FA9BaseRecord& B = Site->Rec();
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	if (!Moon) { return; }
	const double Begun = FPlatformTime::Seconds();
	for (int32 i = 0; i < B.Industry.Sites.Num(); ++i)
	{
		FA9GeoSite& S = B.Industry.Sites[i];
		if (!S.At.IsZero()) { continue; }
		const FA9GeoType& T = A9Geo::Types()[S.Type];
		double Best = -1.0e12;
		FVector Pick = B.Lander;
		for (int32 k = 0; k < 24; ++k)
		{
			const FVector Dir = FRotator(0, i * 45.0 + (k % 6 - 2.5) * 6.5, 0).Vector();
			const double R = T.Metres * 100.0 * (0.85 + 0.1 * (k / 6));
			FVector P, N, Q, QN;
			if (!Moon->GroundAt(B.Lander + Dir * R, P, N)) { continue; }
			double Ring = 0.0, Score = -FMath::Max(0.0, FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(N.Z, -1.0, 1.0))) - 6.0) * 4.0;
			for (int32 a = 0; a < 6; ++a) { if (Moon->GroundAt(P + FRotator(0, a * 60.0, 0).Vector() * 1100.0, Q, QN)) { Ring += (Q.Z - P.Z) / 6.0; } }
			Score += T.Bowl * FMath::Clamp(Ring * 0.12, -25.0, 25.0);
			for (const FA9BaseBuilding& O : B.Buildings) { if (O.State && FVector::Dist2D(O.At, P) < 3500.0) { Score -= 200.0; } }
			if (B.bDrop && FVector::Dist2D(B.Drop, P) < 4500.0) { Score -= 200.0; }
			if (Score > Best) { Best = Score; Pick = P; }
		}
		S.At = Pick;
		UE_LOG(LogA9Geo, Display, TEXT("[A9] JEOLOJI yer %d: tür %d, araçtan %.0f m, puan %.0f"), i + 1, S.Type, FVector::Dist2D(Pick, B.Lander) * 0.01, Best);
	}
	UE_LOG(LogA9Geo, Display, TEXT("[A9] JEOLOJI yerleşim %.1f ms"), (FPlatformTime::Seconds() - Begun) * 1000.0);
}

void AA9GeoField::BuildSite(int32 I)
{
	const FA9GeoSite& S = Site->Rec().Industry.Sites[I];
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	FVector P, N;
	if (!Moon || !Moon->GroundAt(S.At, P, N)) { return; }
	Part(TEXT("/Game/Aether9/Moonbase/Meshes/SM_MB_Kazik"), FTransform(FRotator(0, I * 40.0, 0), P), false);
	// Taş sayısı ve boyu türe göre: lav bloklu, eski toprak neredeyse boş.
	static const int32 Count[] = { 2, 9, 6, 3, 7, 8, 6, 2 };
	static const float Size[] = { 0.7f, 2.6f, 1.9f, 0.8f, 1.6f, 2.2f, 1.3f, 0.7f };
	static const int32 Look[] = { 0, 1, 2, 3, 4, 1, 4, 0 };
	FRandomStream R(S.Type * 977 + I * 131 + 7);
	for (int32 k = 0; k < Count[S.Type]; ++k)
	{
		FVector Q, QN;
		const FVector At = P + FRotator(0, R.FRandRange(0.f, 360.f), 0).Vector() * R.FRandRange(150.f, 720.f);
		if (!Moon->GroundAt(At, Q, QN)) { continue; }
		const float Scale = Size[S.Type] * R.FRandRange(0.55f, 1.35f);
		Part(RockPath[Look[S.Type]], FTransform(FRotator(R.FRandRange(-14.f, 14.f), R.FRandRange(0.f, 360.f), R.FRandRange(-14.f, 14.f)), Q - FVector(0, 0, 3.0 * Scale), FVector(Scale)), false);
	}
}

int32 AA9GeoField::Near(const FVector& P) const
{
	const TArray<FA9GeoSite>& L = Site->Rec().Industry.Sites;
	for (int32 i = 0; i < L.Num(); ++i) { if (!L[i].At.IsZero() && FVector::Dist2D(P, L[i].At) < GeoReach) { return i; } }
	return -1;
}

FString AA9GeoField::Work(float Dt, const FVector& Player)
{
	if (!Site.IsValid()) { return FString(); }
	FA9BaseRecord& B = Site->Rec();
	FA9IndustryRecord& I = B.Industry;
	if (Built < I.Sites.Num())
	{
		if (Built == 0) { PlaceSites(); }
		BuildSite(Built++);      // kare başına bir yer
	}
	ShowWorks();
	if (!Job) { return FString(); }
	if (!I.Sites.IsValidIndex(JobSite) || FVector::Dist2D(Player, I.Sites[JobSite].At) > GeoLeave)
	{
		Job = 0;
		Motor->Stop();
		if (Rig) { Rig->SetVisibility(false); }
		return TEXT("Too far away. The measurement stopped");
	}
	JobT += Dt;
	if (Job == A9Geo::Core && Rig)
	{
		const float K = FMath::Clamp(JobT / GeoSeconds(Job), 0.f, 1.f);
		Rig->SetRelativeRotation(FRotator(FMath::Sin(JobT * 41.f) * 0.15f, Rig->GetRelativeRotation().Yaw, FMath::Cos(JobT * 37.f) * 0.15f));
		Motor->SetPitchMultiplier(0.62f - 0.14f * K);
	}
	if (JobT < GeoSeconds(Job)) { return FString(); }
	const int32 Done = Job;
	Job = 0;
	Motor->Stop();
	if (!A9Geo::Measure(B, JobSite, Done)) { return FString(); }
	const FA9GeoType& T = A9Geo::Types()[I.Sites[JobSite].Type];
	UE_LOG(LogA9Geo, Display, TEXT("[A9] JEOLOJI yer %d adım %d bitti, eldeki karot %d, tüp %d"), JobSite + 1, Done, A9Geo::Carried(B), I.Tubes);
	if (Done == A9Geo::Spectrum) { return FString::Printf(TEXT("Iron oxide about %.0f %%, aluminium oxide about %.0f %%"), T.Ox[3], T.Ox[2]); }
	if (Done == A9Geo::Magnet) { return T.Nt > 20.f ? FString::Printf(TEXT("Magnetic field: %.0f nT. Metal is close"), T.Nt) : (T.Nt > 3.f ? FString::Printf(TEXT("Magnetic field: %.0f nT. A little metal"), T.Nt) : FString(TEXT("Magnetic field: nothing unusual"))); }
	if (I.Track == JobSite) { I.Track = -1; }
	return FString::Printf(TEXT("Core %d of %d in hand. Take it to SCI-02"), A9Geo::Carried(B), A9Geo::CarryMax);
}

FString AA9GeoField::Prompt(const FVector& P) const
{
	if (!Site.IsValid()) { return FString(); }
	if (Job) { return FString::Printf(TEXT("%s   %.0f %%"), Job == A9Geo::Core ? TEXT("DRILLING") : TEXT("MEASURING"), JobT / GeoSeconds(Job) * 100.f); }
	const int32 i = Near(P);
	if (i < 0) { return FString(); }
	const FA9IndustryRecord& I = Site->Rec().Industry;
	const int32 S = I.Sites[i].Steps;
	if (!(S & A9Geo::Spectrum)) { return TEXT("E: Read the rock with X-rays"); }
	if (!(S & A9Geo::Magnet)) { return TEXT("E: Measure the magnetic field"); }
	if (S & A9Geo::Core) { return FString(); }
	if (I.Tubes <= 0) { return TEXT("No core tubes left. Make more at the base board"); }
	if (A9Geo::Carried(Site->Rec()) >= A9Geo::CarryMax) { return TEXT("Three cores in hand. Take them to SCI-02 first"); }
	return FString::Printf(TEXT("E: Drill a core, 2.4 m      tubes left: %d"), I.Tubes);
}

bool AA9GeoField::Use(const FVector& P)
{
	if (!Site.IsValid()) { return false; }
	if (Job) { return true; }
	const int32 i = Near(P);
	if (i < 0) { return false; }
	const FA9BaseRecord& B = Site->Rec();
	const int32 S = B.Industry.Sites[i].Steps;
	const int32 Next = !(S & A9Geo::Spectrum) ? A9Geo::Spectrum : (!(S & A9Geo::Magnet) ? A9Geo::Magnet : (!(S & A9Geo::Core) ? A9Geo::Core : 0));
	if (!Next) { return false; }
	if (Next == A9Geo::Core && (B.Industry.Tubes <= 0 || A9Geo::Carried(B) >= A9Geo::CarryMax)) { return true; }
	Job = Next;
	JobSite = i;
	JobT = 0.f;
	if (Next == A9Geo::Core)
	{
		const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
		const FVector To = (B.Industry.Sites[i].At - P).GetSafeNormal2D(1.0e-4, FVector::ForwardVector);
		FVector Q, N;
		if (Moon && Moon->GroundAt(P + To * 230.0, Q, N))
		{
			const FTransform T(FRotator(0, To.Rotation().Yaw + 90.0, 0), Q);
			if (!Rig) { Rig = Part(TEXT("/Game/Aether9/DarkHorizon/Meshes/SM_DH_Matkap"), T, false); }
			Rig->SetWorldTransform(T);
			Rig->SetVisibility(true);
		}
		Motor->SetVolumeMultiplier(0.5f);
		Motor->Play();
	}
	return true;
}

bool AA9GeoField::Goal(FString& OutText, FVector& OutWhere) const
{
	if (!Site.IsValid()) { return false; }
	const FA9IndustryRecord& I = Site->Rec().Industry;
	if (!I.Sites.IsValidIndex(I.Track) || I.Sites[I.Track].At.IsZero()) { return false; }
	OutWhere = I.Sites[I.Track].At;
	OutText = FString::Printf(TEXT("Site %d: %s"), I.Track + 1, *A9Geo::Title(I.Sites[I.Track]));
	return true;
}

FString AA9GeoField::Debug() const
{
	if (!Site.IsValid()) { return FString(); }
	const FA9BaseRecord& B = Site->Rec();
	FString T = FString::Printf(TEXT("tarama %.1f, yer %d, tüp %d, elde %d, laboratuvar %d %.1f sa, görev %d, hedef %d, iş %d"), B.Industry.Survey, B.Industry.Sites.Num(), B.Industry.Tubes, A9Geo::Carried(B), B.Industry.LabSite, B.Industry.LabHours, B.Industry.Missions, B.Industry.Track, Job);
	for (int32 i = 0; i < B.Industry.Sites.Num(); ++i) { T += FString::Printf(TEXT(" | %d:t%d a%d"), i + 1, B.Industry.Sites[i].Type, B.Industry.Sites[i].Steps); }
	return T;
}
