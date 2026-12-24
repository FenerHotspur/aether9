// A9HorizonSite.cpp

#include "Horizon/A9HorizonSite.h"

#include "Blueprint/UserWidget.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Expedition/A9ExpeditionSave.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarRover.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9MissionProgram.h"
#include "Sound/SoundBase.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Horizon, Log, All);

namespace
{
	constexpr float BeatSeconds = 41.f, CoreSeconds = 14.f;
	constexpr double GearReach = 3000.0;                // donanım araçtan ya da ay aracından bu kadar uzağa taşınır, cm
	const TCHAR* const SampleMesh[] = { TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Tas_1"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Tas_2"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Tas_3"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Tas_4") };

	bool HorizonPilot() { static const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.TestPilot")); return V && V->GetInt() != 0; }
	FString MeshPath(const FString& M) { const FString P = M.StartsWith(TEXT("/")) ? M : TEXT("/Game/Aether9/DarkHorizon/Meshes/") + M; return P + TEXT(".") + FPaths::GetBaseFilename(P); }
	int32 Bits(int32 V) { int32 N = 0; for (; V; V &= V - 1) { ++N; } return N; }

	FAutoConsoleCommandWithWorldAndArgs CmdFarSide(TEXT("a9.UzakYuz"), TEXT("Dark Horizon yüzeyi: durum | kamera <0..6>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			AA9HorizonSite* S = AA9HorizonSite::Find(World);
			if (S && Args.Num() > 1 && Args[0] == TEXT("kamera")) { S->DebugCamera(FCString::Atoi(*Args[1])); return; }
			if (S && Args.Num() && Args[0] == TEXT("kur") && FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { S->DebugBuild(); }
			UE_LOG(LogA9Horizon, Display, TEXT("[A9] %s"), S ? *S->DebugText() : TEXT("Uzak yüz sahnede yok"));
		}));
}

AA9HorizonSite::AA9HorizonSite()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
}

AA9HorizonSite* AA9HorizonSite::Find(const UWorld* World)
{
	if (!World) { return nullptr; }
	for (TActorIterator<AA9HorizonSite> It(World); It; ++It) { if (IsValid(*It)) { return *It; } }
	return nullptr;
}

FA9FarSideRecord& AA9HorizonSite::Rec() const { return GetWorld()->GetSubsystem<UA9MissionProgram>()->Expedition().FarSide; }

UStaticMeshComponent* AA9HorizonSite::Part(const TCHAR* Mesh, const FTransform& T, bool bSolid)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *MeshPath(Mesh), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Horizon, Error, TEXT("[A9] EKSIK VARLIK: %s"), Mesh); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(Root);
	C->SetCollisionEnabled(bSolid ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
	C->SetCollisionObjectType(ECC_WorldDynamic);
	C->SetCollisionResponseToAllChannels(ECR_Ignore);
	if (bSolid) { C->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block); }
	C->SetLightingChannels(true, true, false);
	C->RegisterComponent();
	C->SetWorldTransform(T);
	Parts.Add(C);
	return C;
}

bool AA9HorizonSite::Ground(const FVector& At, FVector& P, FVector& N) const
{
	const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
	return Moon && Moon->GroundAt(At, P, N);
}

void AA9HorizonSite::SetRover(AA9LunarRover* R) { Rover = R; }
void AA9HorizonSite::Tell(const FString& T, float S) { NoticeText = T; NoticeLeft = S; }
void AA9HorizonSite::Sound(const TCHAR* Name, float V) const { if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, V, FMath::FRandRange(0.95f, 1.05f)); } }
// Bu sefer tek oturumda uçulur: oyuncunun Complete Expedition kaydının üzerine yazılmaz. Sonuç, sefer bitince ay belleğine geçer.
void AA9HorizonSite::Save() { SaveIn = 30.f; }

void AA9HorizonSite::Say(const TCHAR* Line)
{
	// Dünya yalnız röle üzerinden duyulur. Bağlantı yoksa söz bekler, bağlantı gelince söylenir.
	if (Quality < 0.25f) { Held.AddUnique(Line); return; }
	if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Line, false); }
	SaidAt = Clock;
}

void AA9HorizonSite::Begin(AA9SurfaceAstronaut* InWho, const FVector& InLander, const FVector& InLadder)
{
	Who = InWho;
	Lander = InLander;
	Ladder = InLadder;
	FVector N;
	Ground(Lander, Lander, N);
	SetActorLocation(Lander);
	// Kaynak: araçtan 330-430 m uzakta, ulaşılabilir (eğim < 14) ve hafif yüksek bir yamaç. Aynı iniş yerinde hep aynı nokta çıkar.
	double Best = -1.0e12;
	for (int32 a = 0; a < 36; ++a)
	{
		for (int32 r = 0; r < 3; ++r)
		{
			FVector P, PN, Q, QN;
			const FVector Dir = FRotator(0, a * 10.0, 0).Vector();
			if (!Ground(Lander + Dir * (33000.0 + r * 5000.0), P, PN)) { continue; }
			const double Slope = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(PN.Z, -1.0, 1.0)));
			if (Slope > 14.0) { continue; }
			double Worst = 0.0;     // yol: 40 m adımlarla en dik parça
			double Z = Lander.Z;
			for (double d = 4000.0; d < 33000.0; d += 4000.0) { if (Ground(Lander + Dir * d, Q, QN)) { Worst = FMath::Max(Worst, FMath::Abs(Q.Z - Z) / 4000.0); Z = Q.Z; } }
			const double S = Slope * 1.0 - Worst * 60.0 + FMath::Clamp((P.Z - Lander.Z) * 0.0008, -4.0, 4.0);
			if (S > Best) { Best = S; Source = P; SourceN = PN; }
		}
	}
	const FRotator Face(0, (Lander - Source).Rotation().Yaw + 90.0, 0);
	Part(TEXT("SM_DH_Kaya_1"), FTransform(Face, Source - FVector(0, 0, 40)), true);
	const FVector Side = FRotator(0, Face.Yaw, 0).Vector(), Front = (Lander - Source).GetSafeNormal2D();
	FVector P;
	if (Ground(Source + Side * 620.0 + Front * 260.0, P, N)) { Part(TEXT("SM_DH_Kaya_2"), FTransform(Face + FRotator(0, 38, 0), P - FVector(0, 0, 25)), true); }
	if (Ground(Source - Side * 660.0 + Front * 330.0, P, N)) { Part(TEXT("SM_DH_Kaya_3"), FTransform(Face + FRotator(0, -52, 0), P - FVector(0, 0, 18)), true); }
	// Toplanacak dört örnek: toprak araç yanında, ötekiler yol boyunca ve kaynağın yakınında.
	const FVector Dir = (Source - Lander).GetSafeNormal2D(), Cross = FVector::CrossProduct(FVector::UpVector, Dir);
	const FVector Want[4] = { Lander + FRotator(0, 40, 0).RotateVector(Dir) * 1500.0, Lander + Dir * 12000.0 + Cross * 2200.0, Lander + Dir * 21000.0 - Cross * 2600.0, Source + Front * 1900.0 + Side * 1500.0 };
	FA9FarSideRecord& R = Rec();
	for (int32 i = 0; i < 4; ++i)
	{
		if (!Ground(Want[i], SoilAt[i], N)) { SoilAt[i] = Want[i]; }
		UStaticMeshComponent* C = Part(SampleMesh[i], FTransform(FRotator(0, i * 77.0, 0), SoilAt[i] + FVector(0, 0, 9), FVector(1.3)));
		C->SetVisibility(!(R.Collected & (1 << i)));
		Rocks.Add(C);
	}
	// Kayıttan sürme: kurulanlar yerinde.
	PickedCargo = R.Loaded;
	if (R.bAntenna) { SetUp(EStep::Antenna, FVector(SpotFor(EStep::Antenna)), FVector::UpVector, 0.0, true); }
	for (EStep S : { EStep::Power, EStep::Telescope1, EStep::Telescope2, EStep::Telescope3, EStep::Shelter, EStep::Storage, EStep::Drill })
	{
		const int32 Bit = S == EStep::Power ? A9FarSide::Power : S == EStep::Telescope1 ? A9FarSide::Telescope1 : S == EStep::Telescope2 ? A9FarSide::Telescope2 : S == EStep::Telescope3 ? A9FarSide::Telescope3 : S == EStep::Shelter ? A9FarSide::Shelter : S == EStep::Storage ? A9FarSide::Storage : A9FarSide::Drill;
		if (R.Kits & Bit) { SetUp(S, SpotFor(S), FVector::UpVector, 0.0, true); }
	}
	for (const FVector& S : R.Seismos) { if (Ground(FVector(S.X, S.Y, Lander.Z), P, N)) { Part(TEXT("SM_DH_Sismo"), FTransform(FRotationMatrix::MakeFromZX(N, FVector::ForwardVector).ToQuat(), P)); } }
	FVector2D Fix;
	if (A9FarSide::Locate(R.Seismos, Fix, FixError)) { bFix = true; Ground(FVector(Fix.X * 100.0, Fix.Y * 100.0, Lander.Z), FixAt, N); }
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { Board = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass()); if (Board) { Board->Place = TEXT("DARK HORIZON"); Board->AddToViewport(9); } }
	UE_LOG(LogA9Horizon, Display, TEXT("[A9] Uzak yüz: kaynak araçtan %.0f m, eğim %.1f; röle %s"), FVector::Dist2D(Source, Lander) * 0.01, FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(SourceN.Z, -1.0, 1.0))), R.bRelay ? TEXT("yörüngede") : TEXT("YOK"));
}

void AA9HorizonSite::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Board) { Board->RemoveFromParent(); Board = nullptr; }
	if (View) { View->Destroy(); View = nullptr; }
	Super::EndPlay(Reason);
}

// ---------------------------------------------------------------------------
// Sıra ve yerler
// ---------------------------------------------------------------------------

AA9HorizonSite::EStep AA9HorizonSite::NextStep() const
{
	const FA9FarSideRecord& R = Rec();
	if (!R.bAntenna) { return EStep::Antenna; }
	if (Quality < 0.25f) { return EStep::Align; }
	if (!(R.Kits & A9FarSide::Power)) { return EStep::Power; }
	if (!(R.Collected & 1)) { return EStep::Soil; }
	if (R.Seismos.Num() < 1) { return EStep::Seismo1; }
	if (!(R.Kits & A9FarSide::Telescope1)) { return EStep::Telescope1; }
	if (!(R.Kits & A9FarSide::Shelter)) { return EStep::Shelter; }
	if (!(R.Kits & A9FarSide::Storage)) { return EStep::Storage; }
	if (R.Seismos.Num() < 2) { return EStep::Seismo2; }
	if (R.Seismos.Num() < 3 || !bFix) { return EStep::Seismo3; }
	if (!R.bSource) { return EStep::Source; }
	if (!(R.Collected & 16)) { return EStep::Melt; }
	if (!(R.Kits & A9FarSide::Drill)) { return EStep::Drill; }
	if (!(R.Collected & 32)) { return EStep::Core; }
	if ((R.Collected & 14) != 14) { return EStep::Samples; }
	if (!(R.Kits & A9FarSide::Telescope2)) { return EStep::Telescope2; }
	if (!(R.Kits & A9FarSide::Telescope3)) { return EStep::Telescope3; }
	if (!R.bPacked) { return EStep::Pack; }
	return EStep::Leave;
}

FVector AA9HorizonSite::SpotFor(EStep S) const
{
	const FVector D = (Source - Lander).GetSafeNormal2D();
	// Önerilen yer eğimliyse en yakın düz yere kayar (24 m'ye kadar); yer bir kez aranır, sonra değişmez.
	auto At = [&](double Deg, double M) -> FVector
	{
		if (const FVector* Known = Spots.Find(static_cast<uint8>(S))) { return *Known; }
		const FVector W = Lander + FRotator(0, Deg, 0).RotateVector(D) * M * 100.0;
		FVector P, N, Best = W;
		bool bFound = false;
		for (int32 r = 0; r <= 8 && !bFound; ++r)
		{
			for (int32 a = 0; a < (r ? 12 : 1); ++a)
			{
				const FVector Q = W + FRotator(0, a * 30.0, 0).Vector() * r * 300.0;
				if (!Ground(Q, P, N)) { continue; }
				if (r == 0) { Best = P; }
				if (!CheckPlace(S, Q, P, N, false).IsEmpty()) { continue; }
				// Çevresi de düz olmalı: oyuncu tam noktaya basmaz.
				bool bWide = true;
				for (int32 k = 0; k < 4 && bWide; ++k) { FVector P2, N2; bWide = CheckPlace(S, Q + FRotator(0, k * 90.0, 0).Vector() * 110.0, P2, N2, false).IsEmpty(); }
				if (bWide) { Best = P; bFound = true; break; }
			}
		}
		Spots.Add(static_cast<uint8>(S), Best);
		UE_LOG(LogA9Horizon, Display, TEXT("[A9] Kurulum yeri %d: %s, %.0f m kaydı"), static_cast<int32>(S), bFound ? TEXT("düz") : TEXT("DÜZ YER YOK"), FVector::Dist2D(W, Best) * 0.01);
		return Best;
	};
	const FA9FarSideRecord& R = Rec();
	switch (S)
	{
	case EStep::Antenna: case EStep::Align: return DishAt.IsZero() ? At(-62.0, 17.0) : DishAt;
	case EStep::Power: return At(-86.0, 22.0);
	case EStep::Soil: return SoilAt[0];
	case EStep::Seismo1: return At(70.0, 38.0);
	case EStep::Telescope1: return At(-130.0, 30.0);
	case EStep::Telescope2: return At(-152.0, 38.0);
	case EStep::Telescope3: return At(-112.0, 40.0);
	case EStep::Shelter: return At(-100.0, 14.0) + FVector(0, 0, 0);
	case EStep::Storage: return At(152.0, 9.0);
	case EStep::Seismo2: return At(58.0, 175.0);
	case EStep::Seismo3: return At(-34.0, 190.0);
	case EStep::Source: return bFix ? FixAt : Source;
	case EStep::Melt: { FVector P, N; const FVector W = Source + (Lander - Source).GetSafeNormal2D() * 330.0; return Ground(W, P, N) ? P : W; }
	case EStep::Drill: case EStep::Core: { if (!DrillAt.IsZero()) { return DrillAt; } FVector P, N; const FVector W = Source + (Lander - Source).GetSafeNormal2D() * 1000.0; return Ground(W, P, N) ? P : W; }
	case EStep::Samples: { double B = 1.0e12; FVector O = Lander; for (int32 i = 1; i < 4; ++i) { const double Q = Who.IsValid() ? FVector::Dist2D(Who->GetActorLocation(), SoilAt[i]) : i; if (!(R.Collected & (1 << i)) && Q < B) { B = Q; O = SoilAt[i]; } } return O; }
	default: return Ladder;
	}
}

bool AA9HorizonSite::HasGear(const FVector& P) const { return FVector::Dist2D(P, Lander) < 4600.0 || (Rover.IsValid() && FVector::Dist2D(P, Rover->GetActorLocation()) < GearReach); }

FString AA9HorizonSite::CheckPlace(EStep S, const FVector& At, FVector& P, FVector& N, bool bNeedGear) const
{
	if (!Ground(At, P, N)) { return TEXT("No ground here"); }
	if (bNeedGear && !HasGear(At)) { return TEXT("The equipment is on the rover. Bring it closer"); }
	const double Slope = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(N.Z, -1.0, 1.0)));
	const double Max = S == EStep::Shelter ? 7.0 : (S == EStep::Drill ? 16.0 : 11.0);
	if (Slope > Max) { return FString::Printf(TEXT("Too steep here: %.0f of %.0f degrees"), Slope, Max); }
	if (FVector::Dist2D(P, Lander) < 700.0) { return TEXT("Too close to the lander. Lift-off would blow it over"); }
	if (S == EStep::Seismo1 || S == EStep::Seismo2 || S == EStep::Seismo3)
	{
		for (const FVector& X : Rec().Seismos) { const double D = FVector::Dist2D(P, X) * 0.01; if (D < A9FarSide::SeismoSpacing) { return FString::Printf(TEXT("Too close to the last seismometer. Go %.0f m farther"), A9FarSide::SeismoSpacing - D); } }
	}
	if (S == EStep::Drill && FVector::Dist2D(P, Source) > 2600.0) { return TEXT("Drill beside the buried slab"); }
	return FString();
}

void AA9HorizonSite::SetUp(EStep S, const FVector& P, const FVector& N, double Yaw, bool bLoad)
{
	FA9FarSideRecord& R = Rec();
	const FQuat Q = FRotationMatrix::MakeFromZX(N, FRotator(0, Yaw, 0).Vector()).ToQuat();
	UStaticMeshComponent* C = nullptr;
	switch (S)
	{
	case EStep::Antenna: C = Part(TEXT("SM_DH_Anten"), FTransform(P)); Dish = Part(TEXT("SM_DH_Canak"), FTransform(P + FVector(0, 0, 162))); DishAt = P; R.bAntenna = true; PoseDish(); break;
	case EStep::Power:
	{
		const FVector Sun = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>()->SunDirection();
		C = Part(TEXT("SM_DH_Gunes"), FTransform(FRotator(0, Sun.Rotation().Yaw, 0), P)); R.Kits |= A9FarSide::Power; break;
	}
	case EStep::Shelter: C = Part(TEXT("SM_DH_Siginak"), FTransform(FRotator(0, (Lander - P).Rotation().Yaw, 0), P), true); R.Kits |= A9FarSide::Shelter; break;
	case EStep::Storage: C = Part(TEXT("SM_DH_Sandik"), FTransform(Q, P), true); R.Kits |= A9FarSide::Storage; break;
	case EStep::Telescope1: case EStep::Telescope2: case EStep::Telescope3:
		C = Part(TEXT("SM_DH_Dipol"), FTransform(P)); R.Kits |= S == EStep::Telescope1 ? A9FarSide::Telescope1 : (S == EStep::Telescope2 ? A9FarSide::Telescope2 : A9FarSide::Telescope3); if (S == EStep::Telescope1) { TelescopeAt = P; } break;
	case EStep::Drill: C = Part(TEXT("SM_DH_Matkap"), FTransform(FRotator(0, Yaw, 0), P)); DrillAt = P; R.Kits |= A9FarSide::Drill; break;
	case EStep::Seismo1: case EStep::Seismo2: case EStep::Seismo3:
	{
		C = Part(TEXT("SM_DH_Sismo"), FTransform(Q, P));
		const double Range = A9FarSide::MeasuredRange(FVector2D(P.X, P.Y) * 0.01, FVector2D(Source.X, Source.Y) * 0.01, R.Seismos.Num());
		R.Seismos.Add(FVector(P.X, P.Y, Range));
		BeatIn = 6.f;
		break;
	}
	default: break;
	}
	if (C && !bLoad)
	{
		Rising.Add({ C, 0.f });
		if (S == EStep::Antenna) { Rising.Add({ Dish, 0.f }); }
		Sound(TEXT("SW_EX_Ornek"), 0.9f);
		UE_LOG(LogA9Horizon, Display, TEXT("[A9] Uzak yüz: kuruldu %d, araçtan %.0f m, donanım %d/7, sismometre %d"), static_cast<int32>(S), FVector::Dist2D(P, Lander) * 0.01, Bits(R.Kits), R.Seismos.Num());
		Save();
	}
}

// ---------------------------------------------------------------------------
// Oyuncu
// ---------------------------------------------------------------------------

FString AA9HorizonSite::Prompt(const FVector& P) const
{
	const FA9FarSideRecord& R = Rec();
	auto Near = [&P](const FVector& A, double M) { return FVector::Dist2D(P, A) < M * 100.0; };
	if (Coring >= 0.f) { return FString::Printf(TEXT("Drilling   %.1f of 2.4 m"), Coring / CoreSeconds * 2.4f); }
	if (R.bAntenna && Near(DishAt, 2.4)) { return FString::Printf(TEXT("E: Point the antenna   Signal %.0f%%"), Quality * 100.f); }
	for (int32 i = 0; i < 4; ++i) { if (!(R.Collected & (1 << i)) && Near(SoilAt[i], 2.4)) { return FString::Printf(TEXT("E: Collect %s"), *FString(A9FarSide::Cargo()[i].Name).ToLower()); } }
	if (R.bSource && !(R.Collected & 16) && Near(Source, 7.0)) { return TEXT("E: Cut a piece of the layered rock"); }
	if (!R.bSource && Near(Source, 13.0)) { return TEXT("E: Look closely at the rock"); }
	if ((R.Kits & A9FarSide::Drill) && !(R.Collected & 32) && Near(DrillAt, 2.6)) { return TEXT("E: Start the drill"); }
	const EStep S = NextStep();
	switch (S)
	{
	case EStep::Antenna: case EStep::Power: case EStep::Seismo1: case EStep::Seismo2: case EStep::Seismo3: case EStep::Telescope1: case EStep::Telescope2: case EStep::Telescope3: case EStep::Shelter: case EStep::Storage: case EStep::Drill:
	{
		static const TMap<EStep, const TCHAR*> Name = { { EStep::Antenna, TEXT("the relay antenna") }, { EStep::Power, TEXT("the solar panel") }, { EStep::Seismo1, TEXT("the seismometer") }, { EStep::Seismo2, TEXT("the second seismometer") }, { EStep::Seismo3, TEXT("the third seismometer") },
			{ EStep::Telescope1, TEXT("the radio telescope") }, { EStep::Telescope2, TEXT("telescope antenna 2") }, { EStep::Telescope3, TEXT("telescope antenna 3") }, { EStep::Shelter, TEXT("the shelter") }, { EStep::Storage, TEXT("the sample chest") }, { EStep::Drill, TEXT("the core drill") } };
		// Yazı yalnız işin yerine yaklaşınca çıkar; koşula uyan her yere kurulabilir.
		if (FVector::Dist2D(P, SpotFor(S)) > 2500.0) { return FString(); }
		FVector G, N;
		const FString Why = CheckPlace(S, P + FRotator(0, Who.IsValid() ? Who->LookYawDeg() : 0.f, 0).Vector() * 230.0, G, N);
		return Why.IsEmpty() ? FString::Printf(TEXT("E: Set up %s here"), Name[S]) : Why;
	}
	case EStep::Pack: return Near(Ladder, 3.4) ? FString(TEXT("E: Choose what to bring home")) : FString();
	case EStep::Leave: return Near(Ladder, 2.6) ? FString(TEXT("E: Climb aboard")) : FString();
	default: return Near(Ladder, 3.4) && R.Collected ? FString(TEXT("E: Choose what to bring home, or keep working")) : FString();
	}
}

bool AA9HorizonSite::CanLeave(FString& Why) const
{
	if (Rec().bPacked) { return true; }
	Why = TEXT("Choose what to bring home first");
	return false;
}

bool AA9HorizonSite::Use(const FVector& P, double Yaw)
{
	FA9FarSideRecord& R = Rec();
	auto Near = [&P](const FVector& A, double M) { return FVector::Dist2D(P, A) < M * 100.0; };
	if (Coring >= 0.f) { return true; }
	if (R.bAntenna && Near(DishAt, 2.4)) { Panel = EPanel::Antenna; Sound(TEXT("SW_EX_Bip"), 0.3f); return true; }
	for (int32 i = 0; i < 4; ++i)
	{
		if ((R.Collected & (1 << i)) || !Near(SoilAt[i], 2.4)) { continue; }
		R.Collected |= 1 << i;
		Rocks[i]->SetVisibility(false);
		Sound(TEXT("SW_EX_Ornek"), 0.9f);
		Tell(FString::Printf(TEXT("%s. %.0f kg"), A9FarSide::Cargo()[i].What, A9FarSide::Cargo()[i].Kg), 7.f);
		Save();
		return true;
	}
	if (!R.bSource && Near(Source, 13.0)) { Found(); return true; }
	if (R.bSource && !(R.Collected & 16) && Near(Source, 7.0)) { R.Collected |= 16; Sound(TEXT("SW_EX_Ornek"), 1.f); Tell(TEXT("Layers of melted rock, laid down in a single day"), 8.f); Save(); return true; }
	if ((R.Kits & A9FarSide::Drill) && !(R.Collected & 32) && Near(DrillAt, 2.6)) { Coring = 0.f; Tell(TEXT("Keep clear of the drill string"), 4.f); return true; }
	const EStep S = NextStep();
	if (Near(Ladder, 3.4) && R.Collected && !(S == EStep::Leave)) { PickedCargo = R.Loaded; Pick = 0; Panel = EPanel::Pack; Say(TEXT("DH_Pack")); return true; }
	if (S == EStep::Leave || S == EStep::Pack || S == EStep::Align || S == EStep::Soil || S == EStep::Source || S == EStep::Melt || S == EStep::Core || S == EStep::Samples) { return false; }
	if (FVector::Dist2D(P, SpotFor(S)) > 2500.0) { return false; }
	FVector G, N;
	const FString Why = CheckPlace(S, P + FRotator(0, Yaw, 0).Vector() * 230.0, G, N);
	if (!Why.IsEmpty()) { Tell(Why, 3.f); return true; }
	SetUp(S, G, N, Yaw, false);
	switch (S)
	{
	case EStep::Antenna: Tell(TEXT("Antenna up. Now point it at the relay: northwest, about 41 degrees high"), 9.f); break;
	case EStep::Power: Tell(TEXT("Power on. The Sun does not move much here: one lunar day lasts 29 Earth days"), 7.f); break;
	case EStep::Seismo1: Tell(TEXT("Seismometer running. Something is knocking"), 7.f); break;
	case EStep::Seismo2: Tell(FString::Printf(TEXT("Second station: source %.0f m away. Two circles cross in two places"), R.Seismos[1].Z), 9.f); Say(TEXT("DH_Second")); break;
	case EStep::Seismo3:
	{
		FVector2D Fix;
		if (A9FarSide::Locate(R.Seismos, Fix, FixError))
		{
			bFix = true;
			Ground(FVector(Fix.X * 100.0, Fix.Y * 100.0, Lander.Z), FixAt, N);
			Tell(FString::Printf(TEXT("Source found: %.0f m from here, within %.0f m"), FVector::Dist2D(FixAt, G) * 0.01, FixError), 9.f);
			Say(TEXT("DH_Fix"));
			UE_LOG(LogA9Horizon, Display, TEXT("[A9] Kaynak hesaplandı: gerçek yerden %.0f m, bildirilen hata %.0f m"), FVector::Dist2D(FixAt, Source) * 0.01, FixError);
		}
		else { R.Seismos.Pop(); if (Parts.Num()) { Parts.Last()->SetVisibility(false); } Tell(TEXT("The three stations stand in one line. Set this one up to the side"), 8.f); }
		break;
	}
	case EStep::Telescope1: Tell(TEXT("Listening. For the first time, no radio from Earth reaches the receiver"), 8.f); break;
	case EStep::Shelter: Tell(TEXT("Shelter tight. It gives you air for a longer stay"), 6.f); break;
	case EStep::Drill: Tell(TEXT("Drill level. Start it when you are ready"), 5.f); break;
	default: break;
	}
	return true;
}

void AA9HorizonSite::Found()
{
	FA9FarSideRecord& R = Rec();
	R.bSource = true;
	const FVector F = (Lander - Source).GetSafeNormal2D(), S = FVector::CrossProduct(FVector::UpVector, F);
	ShowView(Source + F * 1500.0 + S * 900.0 + FVector(0, 0, 260), Source + FVector(0, 0, 130), 9.f, 46.f);
	Tell(TEXT("A slab of ancient melt rock. Sunlight warms its edge, the buried part stays cold, and it cracks"), 12.f);
	Say(TEXT("DH_Source"));
	Sound(TEXT("SW_EX_Bip"), 0.4f);
	UE_LOG(LogA9Horizon, Display, TEXT("[A9] Gömülü yapı bulundu"));
	Save();
}

FString AA9HorizonSite::GoalText(FVector& Where, bool& bHere) const
{
	bHere = false;
	const EStep S = NextStep();
	Where = SpotFor(S);
	switch (S)
	{
	case EStep::Antenna: return TEXT("Set up the relay antenna on open ground");
	case EStep::Align: return Held.Num() ? TEXT("Point the antenna. A message is waiting") : TEXT("Point the antenna at the relay satellite");
	case EStep::Power: return TEXT("Set up the solar panel");
	case EStep::Soil: return TEXT("Collect the first soil sample");
	case EStep::Seismo1: return TEXT("Set up the first seismometer");
	case EStep::Telescope1: return TEXT("Set up the radio telescope");
	case EStep::Shelter: return TEXT("Raise the shelter");
	case EStep::Storage: return TEXT("Set up the sample chest");
	case EStep::Seismo2: return TEXT("Take the rover and set up the second seismometer");
	case EStep::Seismo3: return TEXT("Set up the third seismometer, off to the side");
	case EStep::Source: return FString::Printf(TEXT("Find the source of the beat, within %.0f m of the mark"), FixError);
	case EStep::Melt: return TEXT("Take a sample of the layered rock");
	case EStep::Drill: return TEXT("Set up the drill beside the slab");
	case EStep::Core: return TEXT("Drill a core");
	case EStep::Samples: return TEXT("Collect the marked samples");
	case EStep::Telescope2: return TEXT("Optional: second telescope antenna");
	case EStep::Telescope3: return TEXT("Optional: third telescope antenna");
	case EStep::Pack: return TEXT("Back to the ladder. Choose what to bring home");
	default: return TEXT("Climb aboard");
	}
}

FVector AA9HorizonSite::NearestAir(const FVector& P) const
{
	const FVector Tent = SpotFor(EStep::Shelter);
	return (Rec().Kits & A9FarSide::Shelter) && FVector::Dist2D(P, Tent) < FVector::Dist2D(P, Ladder) ? Tent : Ladder;
}

FString AA9HorizonSite::StatusText() const
{
	const FA9FarSideRecord& R = Rec();
	return R.bAntenna ? FString::Printf(TEXT("RELAY %s   DATA %.0f MB"), Quality < 0.25f ? TEXT("LOST") : *FString::Printf(TEXT("%.0f%%"), Quality * 100.f), R.SentMb) : FString(TEXT("NO LINK TO EARTH"));
}

void AA9HorizonSite::AddKeepOut(TArray<TPair<FVector, double>>& Out) const
{
	Out.Emplace(Source, 720.0);
	const FA9FarSideRecord& R = Rec();
	if (R.Kits & A9FarSide::Shelter) { Out.Emplace(SpotFor(EStep::Shelter), 420.0); }
	if (R.bAntenna) { Out.Emplace(DishAt, 220.0); }
}

// ---------------------------------------------------------------------------
// Panolar
// ---------------------------------------------------------------------------

void AA9HorizonSite::PoseDish()
{
	// Kuzey, arazi verisinde -X yönüdür (oyunun +X'i güneydir); doğu ise -Y.
	if (Dish) { const FA9FarSideRecord& R = Rec(); Dish->SetWorldRotation(FRotator(R.AntennaEl, 180.0 + R.AntennaAz, 0)); }
}

void AA9HorizonSite::FillPanel()
{
	if (!Board) { return; }
	const FA9FarSideRecord& R = Rec();
	Board->bOpen = Panel != EPanel::Closed;
	Board->Rows.Reset(); Board->Side.Reset();
	auto Add = [this](const FString& T, const FString& V, bool bOn = true, bool bHead = false) { FA9BoardRow& X = Board->Rows.AddDefaulted_GetRef(); X.Text = T; X.Value = V; X.bEnabled = bOn; X.bHead = bHead; };
	if (Panel == EPanel::Antenna)
	{
		Board->Title = TEXT("Relay Antenna");
		Board->Sub = FString::Printf(TEXT("SIGNAL %.0f%%      %s"), Quality * 100.f, Quality < 0.25f ? TEXT("NO LINK") : (Quality < 0.7f ? TEXT("WEAK LINK") : TEXT("GOOD LINK")));
		Board->Foot = TEXT("A / D: turn      W / S: tilt      E or Q: close");
		Add(TEXT("Direction, from north"), FString::Printf(TEXT("%+.0f degrees"), R.AntennaAz));
		Add(TEXT("Height above the horizon"), FString::Printf(TEXT("%.0f degrees"), R.AntennaEl));
		FString Bar;
		for (int32 i = 0; i < 20; ++i) { Bar += i < FMath::RoundToInt(Quality * 20.f) ? TEXT("|") : TEXT("."); }
		Add(TEXT("Signal"), Bar);
		Add(TEXT("Data sent"), FString::Printf(TEXT("%.1f MB"), R.SentMb));
		Add(TEXT("Data waiting"), FString::Printf(TEXT("%.1f MB"), R.WaitingMb));
		Board->Side.Add(TEXT("#Why a relay"));
		Board->Side.Add(TEXT("Earth is never above this horizon. The relay satellite sees both sides."));
		Board->Side.Add(TEXT("It drifts on a wide loop, so the antenna needs a new direction from time to time."));
		Board->Side.Add(TEXT("Start at -36 degrees, northwest, about 41 degrees high."));
		Board->Selected = -1;
	}
	else if (Panel == EPanel::Pack)
	{
		const float Kg = A9FarSide::LoadKg(PickedCargo);
		Board->Title = TEXT("What Comes Home");
		Board->Sub = FString::Printf(TEXT("%.0f OF %.0f KG      SCIENCE %d"), Kg, A9FarSide::CapacityKg, A9FarSide::Science(PickedCargo));
		Board->Foot = TEXT("Up / Down: choose      E: take or leave      Q: close without deciding");
		for (int32 i = 0; i < A9FarSide::Cargo().Num(); ++i)
		{
			const FA9FarCargo& C = A9FarSide::Cargo()[i];
			const bool bHave = (R.Collected & (1 << i)) != 0, bIn = (PickedCargo & (1 << i)) != 0;
			Add(C.Name, !bHave ? FString(TEXT("Not collected")) : FString::Printf(TEXT("%s   %.0f kg"), bIn ? TEXT("TAKE") : TEXT("leave"), C.Kg), bHave && (bIn || Kg + C.Kg <= A9FarSide::CapacityKg));
		}
		Add(TEXT("Seal the boxes"), FString::Printf(TEXT("%.0f kg"), Kg), PickedCargo != 0);
		if (A9FarSide::Cargo().IsValidIndex(Pick)) { const FA9FarCargo& C = A9FarSide::Cargo()[Pick]; Board->Side.Add(FString(TEXT("#")) + C.Name); Board->Side.Add(C.What); Board->Side.Add(FString::Printf(TEXT("%.0f kg, science %d"), C.Kg, C.Science)); Board->Side.Add(TEXT("")); }
		Board->Side.Add(TEXT("#The limit"));
		Board->Side.Add(TEXT("The ascent stage can lift 45 kg of extra weight. What stays here, stays for good."));
		Board->Selected = Pick;
	}
	Board->Redraw();
}

void AA9HorizonSite::PanelInput(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	if (!PC || Panel == EPanel::Closed || (Menu && Menu->IsMenuOpen())) { return; }
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Down = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return 1.f; } } return 0.f; };
	FA9FarSideRecord& R = Rec();
	const bool bUseKey = Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom }), bBack = Hit({ EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right });
	if (Panel == EPanel::Antenna)
	{
		auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.01f ? V : 0.f; };
		const float Turn = Down({ EKeys::D, EKeys::Right }) - Down({ EKeys::A, EKeys::Left }) + Axis(EKeys::Gamepad_LeftX), Tilt = Down({ EKeys::W, EKeys::Up }) - Down({ EKeys::S, EKeys::Down }) + Axis(EKeys::Gamepad_LeftY);
		R.AntennaAz = FMath::UnwindDegrees(R.AntennaAz + Turn * 14.f * Dt);
		R.AntennaEl = FMath::Clamp(R.AntennaEl + Tilt * 10.f * Dt, 0.f, 88.f);
		PoseDish();
		if (bUseKey || bBack) { Panel = EPanel::Closed; Save(); }
		return;
	}
	const int32 Last = A9FarSide::Cargo().Num();
	if (Hit({ EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up })) { Pick = (Pick + Last) % (Last + 1); Sound(TEXT("SW_EX_Bip"), 0.12f); }
	if (Hit({ EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down })) { Pick = (Pick + 1) % (Last + 1); Sound(TEXT("SW_EX_Bip"), 0.12f); }
	if (bBack) { Panel = EPanel::Closed; return; }
	if (!bUseKey) { return; }
	if (Pick < Last)
	{
		const int32 Bit = 1 << Pick;
		if (!(R.Collected & Bit)) { return; }
		if (PickedCargo & Bit) { PickedCargo &= ~Bit; }
		else if (A9FarSide::LoadKg(PickedCargo | Bit) <= A9FarSide::CapacityKg) { PickedCargo |= Bit; }
		Sound(TEXT("SW_EX_Bip"), 0.25f);
	}
	else if (PickedCargo)
	{
		R.Loaded = PickedCargo; R.bPacked = true;
		Panel = EPanel::Closed;
		Sound(TEXT("SW_EX_Ornek"), 1.f);
		Tell(TEXT("Boxes sealed and aboard"), 5.f);
		Say(TEXT("DH_Leave"));
		UE_LOG(LogA9Horizon, Display, TEXT("[A9] Yük kapandı: %.0f kg, bilim %d, puan %d"), A9FarSide::LoadKg(R.Loaded), A9FarSide::Science(R.Loaded), A9FarSide::Score(R));
		Save();
	}
}

void AA9HorizonSite::ShowView(const FVector& Eye, const FVector& At, float Seconds, float Fov)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	if (!View) { View = GetWorld()->SpawnActor<ACameraActor>(); if (View) { View->GetCameraComponent()->bConstrainAspectRatio = false; } }
	if (!View) { return; }
	FVector E = Eye, G, N;
	if (Ground(Eye, G, N)) { E.Z = FMath::Max(E.Z, G.Z + 120.0); }
	View->SetActorLocationAndRotation(E, (At - E).Rotation());
	View->GetCameraComponent()->SetFieldOfView(Fov);
	if (ViewHold <= 0.f) { ViewBefore = PC->GetViewTarget(); if (const APlayerCameraManager* M = PC->PlayerCameraManager) { View->GetCameraComponent()->PostProcessSettings = FPostProcessSettings(); if (const AActor* T = ViewBefore) { if (const UCameraComponent* C = T->FindComponentByClass<UCameraComponent>()) { View->GetCameraComponent()->PostProcessSettings = C->PostProcessSettings; View->GetCameraComponent()->PostProcessBlendWeight = C->PostProcessBlendWeight; } } (void)M; } }
	ViewHold = Seconds;
	PC->SetViewTargetWithBlend(View, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
}

// ---------------------------------------------------------------------------
// Zaman
// ---------------------------------------------------------------------------

void AA9HorizonSite::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!Who.IsValid()) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;
	NoticeLeft -= Dt;
	FA9FarSideRecord& R = Rec();
	// Bağlantı: röle yavaşça gezer; 40 dakikalık yüzey işinde anten bir iki kez yeniden çevrilir.
	Quality = R.bRelay && R.bAntenna ? static_cast<float>(A9FarSide::LinkQuality(R.AntennaAz, R.AntennaEl, Clock / 3600.0)) : 0.f;
	const bool bNow = Quality >= 0.25f;
	if (bNow && !bLinked) { if (!bToldFade) { Say(TEXT("DH_Link")); } bToldFade = false; Sound(TEXT("SW_EX_Bip"), 0.6f); UE_LOG(LogA9Horizon, Display, TEXT("[A9] Bağlantı kuruldu: %.0f%%"), Quality * 100.f); }
	if (!bNow && bLinked) { bToldFade = true; Tell(TEXT("Relay signal lost. Point the antenna again"), 8.f); Sound(TEXT("SW_EX_Bip"), 0.6f); UE_LOG(LogA9Horizon, Display, TEXT("[A9] Bağlantı koptu")); }
	bLinked = bNow;
	if (bNow && Held.Num() && Clock - SaidAt > 9.f && Panel == EPanel::Closed) { const TCHAR* L = Held[0]; Held.RemoveAt(0); Say(L); }
	// Veri: aletler üretir, bağlantı gönderir. Bağlantı yokken birikir, kaybolmaz.
	const int32 Sources = R.Seismos.Num() + Bits(R.Kits & (A9FarSide::Telescope1 | A9FarSide::Telescope2 | A9FarSide::Telescope3));
	if (R.Kits & A9FarSide::Power) { R.WaitingMb = FMath::Min(80.f, R.WaitingMb + Sources * 0.7f * Dt / 60.f); }
	const float Send = FMath::Min(R.WaitingMb, static_cast<float>(A9FarSide::DataRate(Quality)) * Dt / 60.f);
	R.WaitingMb -= Send; R.SentMb += Send;
	// Kayıtlar ve bant: aletler çalıştıkça eve götürülebilir hale gelir.
	if (R.Seismos.Num() >= 3) { R.Collected |= 64; }
	if (R.Kits & A9FarSide::Telescope1) { R.Collected |= 128; }
	if (R.bSource) { R.Collected |= 256; }
	// Vuruş: yalnız kurulmuş sismometre duyar.
	if (R.Seismos.Num())
	{
		BeatIn -= Dt;
		if (BeatIn <= 0.f)
		{
			BeatIn = BeatSeconds;
			const double Range = R.Seismos.Last().Z;
			Sound(TEXT("SW_EX_Bip"), 0.22f);
			if (!R.bSource && NoticeLeft <= 0.f) { Tell(FString::Printf(TEXT("Seismometer: a knock, every 41 seconds. Two waves %.1f s apart, source %.0f m away"), A9FarSide::Delay(Range), Range), 6.f); }
			if (!bBeat) { bBeat = true; Say(TEXT("DH_Beat")); }
		}
	}
	if (Coring >= 0.f)
	{
		Coring += Dt;
		if (Coring >= CoreSeconds) { Coring = -1.f; R.Collected |= 32 | 512; Tell(TEXT("Core out: 2.4 m, every layer in order. 14 kg"), 8.f); Say(TEXT("DH_Core")); Sound(TEXT("SW_EX_Ornek"), 1.f); Save(); }
	}
	for (int32 i = Rising.Num() - 1; i >= 0; --i)
	{
		FRise& X = Rising[i];
		X.T = FMath::Min(1.f, X.T + Dt / 2.2f);
		if (X.C.IsValid()) { X.C->SetWorldScale3D(FVector(FMath::Lerp(0.35, 1.0, FMath::SmoothStep(0.0, 0.6, static_cast<double>(X.T))), FMath::Lerp(0.35, 1.0, FMath::SmoothStep(0.0, 0.6, static_cast<double>(X.T))), FMath::Lerp(0.15, 1.0, FMath::SmoothStep(0.2, 1.0, static_cast<double>(X.T))))); }
		if (X.T >= 1.f) { Rising.RemoveAt(i); }
	}
	if (ViewHold > 0.f)
	{
		ViewHold -= Dt;
		if (View) { View->AddActorLocalOffset(FVector(0, 9.0 * Dt, 0)); }
		if (ViewHold <= 0.f) { if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { PC->SetViewTargetWithBlend(IsValid(ViewBefore) ? ViewBefore.Get() : Cast<AActor>(Who.Get()), 0.f); if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); } } }
	}
	SaveIn -= Dt;
	if (SaveIn <= 0.f) { Save(); }
	PanelInput(Dt);
	FillPanel();
}

// ---------------------------------------------------------------------------
// Test
// ---------------------------------------------------------------------------

bool AA9HorizonSite::PilotTick(float Dt, FVector& Where, bool& bUseNow, bool& bDrive)
{
	// Test pilotu oyuncunun yolundan yürür; panolarda oyuncunun basabileceği değerleri kurar.
	PilotT += Dt;
	bUseNow = false;
	const EStep S = NextStep();
	Where = SpotFor(S);
	bDrive = FVector::Dist2D(Where, Who->GetActorLocation()) > 9000.0;
	FA9FarSideRecord& R = Rec();
	if (Coring >= 0.f || ViewHold > 0.f) { Where = Who->GetActorLocation(); return true; }
	if (Panel == EPanel::Antenna)
	{
		double Az, El;
		A9FarSide::RelayLook(Clock / 3600.0, Az, El);
		R.AntennaAz = FMath::FInterpConstantTo(R.AntennaAz, static_cast<float>(Az), Dt, 14.f);
		R.AntennaEl = FMath::FInterpConstantTo(R.AntennaEl, static_cast<float>(El), Dt, 10.f);
		PoseDish();
		if (Quality > 0.97f && PilotT > 3.f) { Panel = EPanel::Closed; PilotT = 0.f; Save(); }
		return true;
	}
	if (Panel == EPanel::Pack)
	{
		if (PilotT < 4.f) { return true; }
		int32 Best = 0, Top = -1;
		for (int32 b = 0; b < (1 << A9FarSide::Cargo().Num()); ++b) { if (!(b & ~R.Collected) && A9FarSide::LoadKg(b) <= A9FarSide::CapacityKg && A9FarSide::Science(b) > Top) { Top = A9FarSide::Science(b); Best = b; } }
		R.Loaded = PickedCargo = Best; R.bPacked = true; Panel = EPanel::Closed; PilotT = 0.f;
		Say(TEXT("DH_Leave"));
		UE_LOG(LogA9Horizon, Display, TEXT("[A9] Yük kapandı: %.0f kg, bilim %d, puan %d"), A9FarSide::LoadKg(R.Loaded), A9FarSide::Science(R.Loaded), A9FarSide::Score(R));
		Save();
		return true;
	}
	const double D = FVector::Dist2D(Where, Who->GetActorLocation());
	const double Stop = S == EStep::Source ? 1100.0 : (S == EStep::Melt ? 420.0 : 210.0);
	if (D < Stop) { Where = Who->GetActorLocation() + (Where - Who->GetActorLocation()).GetSafeNormal2D() * 10.0; if (PilotT > 1.6f) { PilotT = 0.f; bUseNow = true; } }
	else { PilotT = FMath::Min(PilotT, 1.f); }
	return true;
}

void AA9HorizonSite::DebugCamera(int32 I)
{
	const FVector D = (Source - Lander).GetSafeNormal2D(), S = FVector::CrossProduct(FVector::UpVector, D);
	switch (I)
	{
	case 0: ShowView(Lander - D * 3400.0 - S * 3200.0 + FVector(0, 0, 900), Lander - S * 900.0 + FVector(0, 0, 150), 4.f, 55.f); break;
	case 1: ShowView(DishAt + (DishAt - Lander).GetSafeNormal2D() * 620.0 + S * 260.0 + FVector(0, 0, 210), DishAt + FVector(0, 0, 130), 4.f); break;
	case 2: ShowView(SpotFor(EStep::Shelter) + (Lander - SpotFor(EStep::Shelter)).GetSafeNormal2D() * 760.0 + FVector(0, 0, 220) + S * 300.0, SpotFor(EStep::Shelter) + FVector(0, 0, 90), 4.f, 55.f); break;
	case 3: ShowView(SpotFor(EStep::Telescope1) + FVector(620, 420, 230), SpotFor(EStep::Telescope1) + FVector(0, 0, 80), 4.f, 60.f); break;
	case 4: ShowView(Source + (Lander - Source).GetSafeNormal2D() * 1700.0 + S * 700.0 + FVector(0, 0, 240), Source + FVector(0, 0, 120), 4.f, 50.f); break;
	case 5: ShowView(SpotFor(EStep::Drill) + (Lander - Source).GetSafeNormal2D() * 560.0 + S * 320.0 + FVector(0, 0, 190), SpotFor(EStep::Drill) + FVector(0, 0, 90), 4.f); break;
	default: ShowView(Lander + D * 6000.0 + FVector(0, 0, 2600), Lander + D * 60000.0 + FVector(0, 0, 1500), 4.f, 70.f); break;
	}
}

void AA9HorizonSite::DebugBuild()
{
	FVector N;
	Rec().bRelay = true;
	for (EStep S : { EStep::Antenna, EStep::Power, EStep::Telescope1, EStep::Telescope2, EStep::Telescope3, EStep::Shelter, EStep::Storage, EStep::Seismo1, EStep::Drill })
	{
		FVector P = SpotFor(S);
		if (Ground(P, P, N)) { SetUp(S, P, N, 0.0, true); }
	}
	double Az = 0.0, El = 0.0;
	A9FarSide::RelayLook(Clock / 3600.0, Az, El);
	Rec().AntennaAz = static_cast<float>(Az); Rec().AntennaEl = static_cast<float>(El);
	PoseDish();
}

FString AA9HorizonSite::DebugText() const
{
	const FA9FarSideRecord& R = Rec();
	return FString::Printf(TEXT("UZAK YÜZ: adım %d, bağ %.0f%%, veri %.1f gitti %.1f bekliyor, donanım %d/7, sismometre %d, kaynak %s, toplanan %d, yük %.0f kg, puan %d"), static_cast<int32>(NextStep()), Quality * 100.f, R.SentMb, R.WaitingMb, Bits(R.Kits), R.Seismos.Num(), R.bSource ? TEXT("bulundu") : (bFix ? TEXT("hesaplandı") : TEXT("-")), Bits(R.Collected), A9FarSide::LoadKg(R.Loaded), A9FarSide::Score(R));
}
