// A9CascadeWatch.cpp

#include "Defense/A9CascadeWatch.h"

#include "Components/StaticMeshComponent.h"
#include "Defense/A9Cascade.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Health/A9Health.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Save/A9SaveSubsystem.h"
#include "Sound/SoundBase.h"
#include "Station/A9OrbitalStation.h"
#include "UI/A9BaseBoardWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Cascade, Log, All);

namespace
{
	constexpr double Km = 410.0, Wide = 900.0, Edge = 90.0, Rush = 4.0, StationKg = 95000.0;

	FAutoConsoleCommandWithWorldAndArgs CmdCascade(TEXT("a9.Kaskad"), TEXT("CASCADE-09: basla | saat <dakika> | ufuk | radar | yan | it <m/s> | vana | durum"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			AA9OrbitalStation* S = AA9OrbitalStation::Find(World);
			UA9CascadeWatch* C = S ? S->FindComponentByClass<UA9CascadeWatch>() : nullptr;
			if (!A9Save::IsTest()) { return; }
			UE_LOG(LogA9Cascade, Display, TEXT("[A9] KASKAD %s"), C ? *C->Debug(Args) : TEXT("istasyon yok"));
		}));
}

// ---------------------------------------------------------------------------
// Kurallar
// ---------------------------------------------------------------------------

void A9Cascade::FWatch::Step(double Dt)
{
	Left -= Dt;
	if (bRadar) { Radar += Dt; }
	Cells = FMath::Clamp(Cells + Dt * (bEdge ? -1.0 / 1800.0 : 1.0 / 3600.0), 0.0, 1.0);
	if (Cells <= 0.0) { bEdge = false; }                                    // akü bitti: kanatlar güneşe döner
}

void A9Cascade::FWatch::Burn(double Dv)
{
	// Bilgisayarın sıfırı kaymışsa itki yetmiş bir derece yana gider: ileri payı üçte birdir.
	const double Ahead = bSight ? Dv : Dv * FMath::Cos(FMath::DegreesToRadians(71.0));
	Moved += Shift(Km, Ahead, FMath::Max(Left, 0.0));
	bWrong = !bSight;
}

double A9Cascade::FWatch::Chance() const { return HitChance(Thin(Density, Moved.Size(), CloudKm), bEdge ? Edge : Wide); }

double A9Cascade::FWatch::Ground() const
{
	const double Sure = FMath::Clamp(1.0 - (Left - 600.0) / 1620.0, 0.0, 1.0), Real = FMath::Max(Chance(), 1.0e-5);
	return FMath::Exp(FMath::Lerp(FMath::Loge(FMath::Min(1.0 / 900.0, Real)), FMath::Loge(Real), Sure));
}

void A9Cascade::FWatch::Again()
{
	// Bir tur sonra bulut daha seyrek ve daha geniştir; kaçış payı durduğu yerde büyümeye devam eder, burada yalnız eskisi sayılır.
	++Pass; Left = 93.0 * 60.0; Density *= 0.12; CloudKm *= 3.0; bRadar = false; Radar = 0.0;
}

bool A9Cascade::WatchTest(FString& Out)
{
	FWatch Early, Late, Blind, Side, Idle;
	for (FWatch* P : { &Early, &Late, &Blind, &Side }) { P->bSight = P != &Blind; }
	Early.Step(120.0); Early.Burn(1.75); Early.Step(2100.0);
	Late.Step(1920.0); Late.Burn(1.75); Late.Step(300.0);
	Blind.Step(120.0); Blind.Burn(0.5); Blind.Step(2100.0);
	Side.Step(1800.0); Side.bEdge = true; Side.Step(420.0);
	FWatch Soon; Soon.bEdge = true; Soon.Step(1900.0); const bool bEmpty = !Soon.bEdge;
	const double Far = Idle.Ground();
	Idle.Step(2220.0);
	FWatch Back = Idle; Back.Again();
	Out = FString::Printf(TEXT("isabet: bekle %%%.0f, erken itki %%%.2f, geç itki %%%.0f, ufuksuz itki %%%.0f, panel yan %%%.0f, ikinci geçiş %%%.0f; yer önce 1/%.0f der; panel erken yan dönerse akü biter: %d"),
		Idle.Chance() * 100.0, Early.Chance() * 100.0, Late.Chance() * 100.0, Blind.Chance() * 100.0, Side.Chance() * 100.0, Back.Chance() * 100.0, 1.0 / Far, bEmpty);
	return Idle.Hits() && !Early.Hits() && Late.Hits() && Blind.Hits() && !Side.Hits() && !Back.Hits() && bEmpty && Far < 0.002 && FMath::IsNearlyEqual(Idle.Ground(), Idle.Chance(), 1.0e-3);
}

// ---------------------------------------------------------------------------
// Nöbet
// ---------------------------------------------------------------------------

UA9CascadeWatch::UA9CascadeWatch() { PrimaryComponentTick.bCanEverTick = true; PrimaryComponentTick.bStartWithTickEnabled = false; }

void UA9CascadeWatch::Say(const TCHAR* Text) const { if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Text, true); } }

void UA9CascadeWatch::Sound(const TCHAR* File, float Volume, float InPitch) const
{
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%s.%s"), File, *FPaths::GetBaseFilename(File)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, InPitch); }
}

void UA9CascadeWatch::Begin()
{
	if (bOn) { return; }
	W = A9Cascade::FWatch();
	bOn = true;
	bLeak = bStruck = bFive = bUpset = false;
	Passing = -1.f; Since = 0.f; LostKg = 0.0; Dose = 0.0;
	SetComponentTickEnabled(true);
	Say(TEXT("CS_Warn"));
	Sound(TEXT("/Game/Aether9/Immersion/Audio/SW_IM_Zil"), 0.35f, 0.9f);
	A9FlightLog::AddStat(TEXT("CascadeRuns"));
	UE_LOG(LogA9Cascade, Display, TEXT("[A9] KASKAD başladı: %.0f dakika"), W.Left / 60.0);
}

void UA9CascadeWatch::Sighted()
{
	if (!bOn || W.bSight || !bUpset) { return; }
	W.bSight = true;
	Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Bip"), 0.3f, 1.2f);
}

void UA9CascadeWatch::CloseValves()
{
	if (!bLeak) { return; }
	bLeak = false;
	Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.5f, 0.8f);
	A9Station::Note(AA9OrbitalStation::Rec(), FString::Printf(TEXT("Tank struck. %.0f kg lost, valves closed by hand"), LostKg));
	A9LunarMemory::Save();
}

void UA9CascadeWatch::Fill(TArray<FA9BoardRow>& Rows, TArray<FString>& Side, FString& Sub) const
{
	auto Add = [&Rows](const FString& T, const FString& V, bool bCan = true, bool bHead = false) { FA9BoardRow& X = Rows.AddDefaulted_GetRef(); X.Text = T; X.Value = V; X.bEnabled = bCan; X.bHead = bHead; };
	auto Odds = [](double P) { return P > 0.09 ? FString::Printf(TEXT("%.0f %%"), P * 100.0) : (P < 1.0e-4 ? FString(TEXT("under 1 in 10,000")) : FString::Printf(TEXT("1 in %.0f"), 1.0 / P)); };
	const bool bTime = W.Left > 0.0;
	Sub = bTime ? FString::Printf(TEXT("DEBRIS CROSSES IN %.0f MIN      BATTERIES %.0f %%"), FMath::CeilToDouble(W.Left / 60.0), W.Cells * 100.0) : FString(TEXT("DEBRIS IS CROSSING NOW"));
	Add(TEXT("CHANCE OF A HIT"), TEXT(""), true, true);
	Add(TEXT("Houston's forecast"), Odds(W.Ground()), false);
	Add(TEXT("Our own radar"), W.Radar > 150.0 ? Odds(W.Chance()) : (W.bRadar ? TEXT("Searching") : TEXT("Point it at the cloud")), bTime && !W.bRadar);
	Add(TEXT("MOVE THE STATION FORWARD"), TEXT(""), true, true);
	for (const double Dv : { 0.5, 1.0, 1.75 }) { Add(FString::Printf(TEXT("Burn %.2f m/s"), Dv), FString::Printf(TEXT("%.0f kg, %.1f km clear"), A9Station::BurnKg(StationKg, Dv, 300.0), (W.Moved + A9Cascade::Shift(Km, Dv, FMath::Max(W.Left, 0.0))).Size()), bTime && Thrust <= 0.f); }
	Add(TEXT("MAKE THE STATION SMALL"), TEXT(""), true, true);
	Add(W.bEdge ? TEXT("Turn the wings back to the Sun") : TEXT("Turn the wings edge-on"), W.bEdge ? FString::Printf(TEXT("%.0f min left"), W.Cells * 30.0) : FString(TEXT("lasts 30 min")), W.bEdge || W.Cells > 0.05);
	Side.Add(TEXT("#Attitude"));
	Side.Add(W.bSight ? TEXT("Zero confirmed by the horizon.") : TEXT("The computer has restarted. Its zero is not proven. Look at the horizon through the lower window, then burn."));
	if (W.bWrong) { Side.Add(TEXT("The last burn went sideways.")); }
	Side.Add(TEXT(""));
	// Fırtına ile enkaz iki ayrı tehlikedir; sayılar hangisinin acele ettiğini gösterir.
	const double Tank = AA9OrbitalStation::Rec().TankKg;
	Side.Add(TEXT("#Solar storm"));
	Side.Add(FString::Printf(TEXT("Dose where you float: %.2f mGy-Eq an hour"), A9Cascade::StormRate(Tank, Behind)));
	Side.Add(FString::Printf(TEXT("Close behind the tanks: %.2f"), A9Cascade::StormRate(Tank, 1.0)));
	Side.Add(FString::Printf(TEXT("Taken so far: %.2f"), Dose));
	Side.Add(TEXT("The tanks stop protons. They are also what the debris can hit."));
	Side.Add(TEXT(""));
	Side.Add(TEXT("#Remember"));
	Side.Add(TEXT("A small push early moves us further than a large push late."));
}

bool UA9CascadeWatch::Choose(int32 Row, bool bPumping)
{
	if (!bOn) { return false; }
	if (Row == 2 && !W.bRadar) { W.bRadar = true; Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Bip"), 0.3f, 0.9f); return true; }
	if (Row >= 4 && Row <= 6 && W.Left > 0.0 && Thrust <= 0.f && !bPumping)
	{
		const double Dv = Row == 4 ? 0.5 : (Row == 5 ? 1.0 : 1.75);
		FA9StationRecord& R = AA9OrbitalStation::Rec();
		const float Need = static_cast<float>(A9Station::BurnKg(StationKg, Dv, 300.0));
		if (R.TankKg < Need) { return false; }
		R.TankKg -= Need;
		W.Burn(Dv);
		Thrust = 4.f + static_cast<float>(Dv) * 4.f;
		A9FlightLog::AddStat(TEXT("CascadeBurns"));
		UE_LOG(LogA9Cascade, Display, TEXT("[A9] KASKAD itki %.2f m/s, ufuk %d, sapma %.1f km, isabet %%%.1f"), Dv, W.bSight, W.Moved.Size(), W.Chance() * 100.0);
		return true;
	}
	if (Row == 8) { W.bEdge = !W.bEdge; Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.35f, 0.6f); return true; }
	return false;
}

void UA9CascadeWatch::Strike()
{
	bStruck = bLeak = true;
	LightNow = 0.05f;
	Sound(TEXT("/Game/Aether9/Immersion/Audio/SW_IM_Citirti_1"), 1.f, 0.55f);
	Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.9f, 0.6f);
	Say(TEXT("CS_Hit"));
	A9FlightLog::AddStat(TEXT("CascadeHits"));
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	UMaterialInterface* Skin = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_Metal.M_EX_Metal"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	FRandomStream Rng(9);
	// Kendi parçalarımız: gövdeden ağır ağır uzaklaşır. Gökteki çizgiler başkasınındır, bunlar bizimdir.
	for (int32 i = 0; i < 14; ++i)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(GetOwner());
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(Cube);
		if (Skin) { C->SetMaterial(0, Skin); }
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetupAttachment(GetOwner()->GetRootComponent());
		C->SetRelativeScale3D(FVector(Rng.FRandRange(0.08f, 0.7f), Rng.FRandRange(0.05f, 0.4f), 0.012f));
		C->RegisterComponent();
		Shard.Add(C);
		ShardAt.Add(FVector(Rng.FRandRange(-250.f, 250.f), -700.0, -420.0));
		ShardGo.Add(FVector(Rng.FRandRange(-60.f, 60.f), Rng.FRandRange(-60.f, 90.f), Rng.FRandRange(-170.f, -60.f)));
	}
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { PC->PlayDynamicForceFeedback(1.f, 0.5f, true, true, true, true); }
	UE_LOG(LogA9Cascade, Display, TEXT("[A9] KASKAD isabet: olasılık %%%.0f"), W.Chance() * 100.0);
}

void UA9CascadeWatch::Lines(float Dt)
{
	// 7,8 km/s: bir kilometre 0,13 saniyede geçer. Göz parçayı değil, ışık çizgisini görür. Ses yoktur.
	if (Line.Num() == 0)
	{
		UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
		UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_TZ_Goktasi.M_TZ_Goktasi"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!Plane || !M) { return; }
		LineMID = UMaterialInstanceDynamic::Create(M, this);
		LineMID->SetScalarParameterValue(TEXT("Cizgi"), 1.f);
		LineMID->SetScalarParameterValue(TEXT("Guc"), 9000.f);
		LineMID->SetScalarParameterValue(TEXT("Beyaz"), 1.f);
		for (int32 i = 0; i < 6; ++i)
		{
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(GetOwner());
			C->SetMobility(EComponentMobility::Movable);
			C->SetStaticMesh(Plane);
			C->SetMaterial(0, LineMID);
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetCastShadow(false);
			C->SetupAttachment(GetOwner()->GetRootComponent());
			C->SetVisibility(false);
			C->RegisterComponent();
			Line.Add(C);
			LineLeft.Add(0.f);
		}
	}
	for (int32 i = 0; i < Line.Num(); ++i) { if (LineLeft[i] > 0.f && (LineLeft[i] -= Dt) <= 0.f) { Line[i]->SetVisibility(false); } }
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	NextLine -= Dt;
	if (Passing < 0.f || Passing > 26.f || NextLine > 0.f || !PC || !PC->PlayerCameraManager) { return; }
	// Bulutun ortasından geçiyorsak sık, kenarından geçiyorsak seyrek.
	const double Near = A9Cascade::Thin(1.0, W.Moved.Size(), W.CloudKm);
	NextLine = static_cast<float>(FMath::Lerp(4.0, 0.25, Near)) * FMath::FRandRange(0.5f, 1.5f);
	const int32 I = LineLeft.IndexOfByPredicate([](float L) { return L <= 0.f; });
	if (I < 0) { return; }
	const FVector Look = PC->PlayerCameraManager->GetCameraRotation().Vector(), From = PC->PlayerCameraManager->GetCameraLocation();
	const FVector Way = GetOwner()->GetActorTransform().TransformVectorNoScale(FVector(-0.35, 0.93, 0.02)).GetSafeNormal();
	const FVector Mid = From + (Look + FMath::VRand() * 0.45).GetSafeNormal() * FMath::FRandRange(30000.f, 90000.f);
	const FVector Face = (From - Mid).GetSafeNormal();
	const double Size = FVector::Dist(From, Mid);
	Line[I]->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZX(Face, Way).ToQuat(), Mid, FVector(Size * 0.012, Size * 0.00004, 1.0)));
	Line[I]->SetVisibility(true);
	LineLeft[I] = 0.12f;
}

void UA9CascadeWatch::Close(bool bWhole)
{
	FA9StationRecord& R = AA9OrbitalStation::Rec();
	R.Cascade = bWhole ? 1 : 2;
	if (bWhole) { A9FlightLog::AddStat(TEXT("CascadeWhole")); }
	A9Station::Note(R, bWhole ? FString::Printf(TEXT("Debris cloud passed %.1f km away. Station whole"), W.Moved.Size()) : FString(TEXT("Debris cloud passed. One tank struck")));
	A9LunarMemory::Save();
}

void UA9CascadeWatch::WriteDose()
{
	FA9HealthRecord& H = A9LunarMemory::Get().Health;
	if (Dose <= 0.0) { return; }
	A9Health::Init(H);
	H.Crew[0].StormMGyEq += static_cast<float>(Dose);
	UE_LOG(LogA9Cascade, Display, TEXT("[A9] KASKAD fırtına dozu %.2f mGy-Eq"), Dose);
	Dose = 0.0;
}

void UA9CascadeWatch::PassNow(float Dt)
{
	const float Was = Passing;
	Passing += Dt;
	if (Was < 12.f && Passing >= 12.f && W.Hits() && !bStruck) { Strike(); }
	if (Passing < 30.f) { return; }
	Passing = -1.f;
	if (!bStruck) { Say(W.Pass == 1 ? TEXT("CS_Clear") : TEXT("CS_Back")); }
	if (W.Pass == 1) { Close(!bStruck); W.Again(); bFive = false; }
	else { bOn = false; WriteDose(); }
	W.bEdge = false;
}

void UA9CascadeWatch::Abandon()
{
	if (!bOn) { return; }
	WriteDose();
	FA9StationRecord& R = AA9OrbitalStation::Rec();
	if (bLeak) { R.TankKg = FMath::Max(0.f, R.TankKg - 2600.f); A9Station::Note(R, TEXT("Tank struck and left open. It emptied into space")); bLeak = false; }
	if (W.Pass == 1)
	{
		// Kimse kalmadı: verilmiş kararlar olduğu gibi işler.
		const bool bHurt = W.Hits();
		if (bHurt) { R.TankKg = FMath::Max(0.f, R.TankKg - 2600.f); }
		Close(!bHurt);
		A9FlightLog::AddStat(TEXT("CascadeLeft"));
	}
	bOn = false;
	SetComponentTickEnabled(false);
	A9LunarMemory::Save();
}

void UA9CascadeWatch::TickComponent(float InDt, ELevelTick Type, FActorComponentTickFunction* Fn)
{
	Super::TickComponent(InDt, Type, Fn);
	const float Dt = FMath::Min(InDt, 0.1f);
	Since += Dt;
	if (bOn) { Dose += A9Cascade::StormRate(AA9OrbitalStation::Rec().TankKg, Behind) * Dt * Rush / 3600.0; }
	if (bOn && Passing < 0.f)
	{
		const bool bWasEdge = W.bEdge;
		W.Step(Dt * Rush);
		if (bWasEdge && !W.bEdge) { Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.35f, 0.6f); }
		if (!bUpset && Since > 26.f) { bUpset = true; Say(TEXT("CS_Upset")); }
		if (!bFive && W.Left < 300.0) { bFive = true; if (W.Pass == 1) { Say(TEXT("CS_Five")); } }
		if (W.bWrong && Thrust > 0.f && Thrust <= Dt * 1.5f) { Say(TEXT("CS_Wrong")); }
		if (W.Left <= 0.0) { Passing = 0.f; }
	}
	else if (bOn) { PassNow(Dt); }
	if (Thrust > 0.f)
	{
		// İtki gövdeden duyulur: alçak bir uğultu ve vuruşlar.
		if (FMath::FloorToInt(Thrust * 2.f) != FMath::FloorToInt((Thrust - Dt) * 2.f)) { Sound(TEXT("/Game/Aether9/Immersion/Audio/SW_IM_RCS_1"), 0.4f, 0.5f); }
		Thrust = FMath::Max(0.f, Thrust - Dt);
	}
	if (bLeak)
	{
		FA9StationRecord& R = AA9OrbitalStation::Rec();
		const float Out = FMath::Min(R.TankKg, 26.f * Dt);
		R.TankKg -= Out; LostKg += Out;
		if (LostKg > 2600.0) { bLeak = false; A9Station::Note(R, TEXT("Tank struck and left open. It emptied into space")); A9LunarMemory::Save(); }
	}
	for (int32 i = 0; i < Shard.Num(); ++i) { ShardAt[i] += ShardGo[i] * Dt; Shard[i]->SetRelativeLocationAndRotation(ShardAt[i], FRotator(Since * (17.0 + i * 5.0), Since * (23.0 - i * 3.0), 0.0)); if (ShardAt[i].Size() > 60000.0) { Shard[i]->SetVisibility(false); } }
	LightNow = FMath::FInterpTo(LightNow, W.bEdge && bOn ? 0.42f : 1.f, Dt, bStruck ? 0.35f : 1.4f);
	Lines(Dt);
	if (!bOn && !bLeak && Since > 60.f && LightNow > 0.99f && Shard.Num() == 0) { SetComponentTickEnabled(false); }
}

FString UA9CascadeWatch::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	const double V = Args.IsValidIndex(1) ? FCString::Atod(*Args[1]) : 0.0;
	if (A == TEXT("basla")) { Begin(); }
	else if (A == TEXT("saat")) { W.Left = V * 60.0; }
	else if (A == TEXT("ufuk")) { bUpset = true; Sighted(); }
	else if (A == TEXT("radar")) { Choose(2, false); }
	else if (A == TEXT("yan")) { Choose(8, false); }
	else if (A == TEXT("it")) { Choose(V > 1.4 ? 6 : (V > 0.8 ? 5 : 4), false); }
	else if (A == TEXT("vana")) { CloseValves(); }
	else if (A == TEXT("sifirla")) { bOn = false; Begin(); }
	return FString::Printf(TEXT("açık %d, geçiş %d, kalan %.1f dk, ufuk %d, sapma %.2f km, isabet %%%.1f, yer %%%.2f, yan %d, akü %.2f, vuruldu %d, sızıntı %d, kayıp %.0f kg, depo %.0f kg, ışık %.2f, doz %.3f mGy-Eq (hız %.2f, siper %.2f)"),
		bOn, W.Pass, W.Left / 60.0, W.bSight, W.Moved.Size(), W.Chance() * 100.0, W.Ground() * 100.0, W.bEdge, W.Cells, bStruck, bLeak, LostKg, AA9OrbitalStation::Rec().TankKg, LightNow, Dose, A9Cascade::StormRate(AA9OrbitalStation::Rec().TankKg, Behind), Behind);
}
