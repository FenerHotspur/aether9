// A9Bay.cpp : bkz. A9Bay.h
#include "Florida/A9Bay.h"

#include "Components/AudioComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Ready.h"
#include "Florida/A9Sky.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Bay, Log, All);
static TAutoConsoleVariable<float> GBayHall(TEXT("a9.BaySalon"), 0.70f, TEXT("BAY 3: gece motorun metalinde yansiyan salon isigi (gok karanlikken motor simsiyahti, 29 Aralik 03:18)"));
static TAutoConsoleVariable<float> GBayLight(TEXT("a9.BayIsik"), 1.5e6f, TEXT("BAY 3 motorunun üstündeki iki tavan lambası (kandela)"));

namespace A9Bay
{
	constexpr double Wide = 395.0, Reach = 760.0, Gate = 0.55;      // kanat 3,95 m kayar; köprü 7,6 m yürür; bu değişten sert indirilen ya da sarsılan yükte bir fiş yuvasından çıkar (KABUL)
	constexpr double Coil[3] = { 9.4, 10.2, 11.1 };      // üç devrenin direnci, ohm (KABUL: dönemin küçük ısıtıcı ve algılayıcı devreleri onlarca ohmun altındadır)
	USoundWave* Wave(const TCHAR* Name)
	{
		const FString P = FString::Printf(TEXT("/Game/Florida/AgirKurtarma/Ses/SW_AK_%s.SW_AK_%s"), Name, Name);
		USoundWave* S = LoadObject<USoundWave>(nullptr, *P, nullptr, LOAD_NoWarn | LOAD_Quiet);
		static TSet<FString> Told; if (!S && !Told.Contains(P)) { Told.Add(P); UE_LOG(LogA9Bay, Error, TEXT("[A9] EKSIK SES: %s"), *P); }
		return S;
	}
}

AA9Bay* AA9Bay::Get(const UWorld* W) { if (W) { for (TActorIterator<AA9Bay> It(W); It; ++It) { return *It; } } return nullptr; }

bool AA9Bay::Keeps(FName K) const
{
	static const TSet<FName> Own = { TEXT("Kayan"), TEXT("Vinc"), TEXT("Kumanda"), TEXT("Halka"), TEXT("Damga"), TEXT("Fis"), TEXT("Rakam"), TEXT("Ibre"), TEXT("Kaydedici"), TEXT("Uc"), TEXT("Uc3"), TEXT("Cingirak"), TEXT("Pvana"), TEXT("Kayit") };
	return AA9House::Keeps(K) && !Own.Contains(K);
}

void AA9Bay::BeginPlay()
{
	Super::BeginPlay();
	Leaf[0] = Find(TEXT("Kanat0")); Leaf[1] = Find(TEXT("Kanat1")); PLid = Find(TEXT("Kaydedici")); PRec = Find(TEXT("KayIbre")); POhm = Find(TEXT("OlcIbre")); PLead = Find(TEXT("Uclar"));
	PBridge = Find(TEXT("Kopru")); PTrolley = Find(TEXT("Araba")); PPend = Find(TEXT("Kumanda")); PRing = Find(TEXT("Halka")); PStamp = Find(TEXT("Damga")); PSlip[0] = Find(TEXT("FisBeyaz")); PSlip[1] = Find(TEXT("FisPembe"));
	for (int32 k = 0; k < 3; ++k) { Plug[k] = Find(*FString::Printf(TEXT("Kf%d"), k)); }
	AA9ReadyBoard::Hang(this, FVector(-610.0, 1293.4, 162.0), 180.0);      // ön duvarda, küçük kapı ile büyük kapının arası: içeri giren görür
	for (int32 i = 0; i < Parts.Num(); ++i)
	{
		if (Parts[i].Kind == TEXT("Rakam")) { Comps[i]->SetVisibility(false); Comps[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
		if (Parts[i].Kind == TEXT("Ibre")) { Comps[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
	}
	LampWant[0] = LampWant[1] = 1.f; bLampDirty = true;
	if (const int32 S = Find(TEXT("LmbSalon")); S != INDEX_NONE) { Moves[S].bOn = true; Moves[S].At = Moves[S].Want = Parts[S].Amount; Pose(S); }
	Lamps(0.f); Turn(POhm, -60.0); Ohm = -60.0; Rec = 0.0; Hang();
}

void AA9Bay::Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch, float Loud) const
{
	if (bQuiet) { return; }
	USoundWave* S = A9Bay::Wave(*FString::Printf(TEXT("%s_%d"), Name, FMath::RandRange(1, 3)));
	if (UA9Ears* E = UA9Ears::Get(this); E && S) { E->Strike(S, At, Level, Pitch * FMath::FRandRange(0.97f, 1.03f), Loud); }
}

UAudioComponent* AA9Bay::Voice(const TCHAR* Name, USceneComponent* Where, float Level)
{
	USoundWave* S = A9Bay::Wave(Name); if (!S || !Where) { return nullptr; }
	S->bLooping = true; UAudioComponent* C = NewObject<UAudioComponent>(this); C->bAutoDestroy = false; C->SetupAttachment(Where); C->AttenuationSettings = Near; C->SetSound(S); C->SetVolumeMultiplier(FMath::Max(Level, 0.001f)); C->RegisterComponent(); C->Play(FMath::FRandRange(0.f, 1.f));
	return C;
}

void AA9Bay::Turn(int32 i, double Deg)
{
	if (Comps.IsValidIndex(i)) { Comps[i]->SetRelativeRotation(FQuat(Parts[i].Axis.GetSafeNormal(), -FMath::DegreesToRadians(Deg))); }
}

/** Fişin uçları değiyorsa devrenin kendi direnci, değmiyorsa açık devre. */
double AA9Bay::Ohms(int32 k) const { return Loose[k] > 0.25 ? 1.0e9 : A9Bay::Coil[k]; }

void AA9Bay::Receive(double Crane, double Road)
{
	Peak = FMath::Max3(Crane, Road, 0.0); for (int32 k = 0; k < 3; ++k) { Loose[k] = 0.0; Seen[k] = 0; }
	// Neden sonuç: sert değiş, kutunun en ucundaki (en uzun kolu olan) fişi yarım santim çıkarır.
	if (Peak > A9Bay::Gate) { Loose[2] = 0.55; }
	for (int32 k = 0; k < 3; ++k) { if (Comps.IsValidIndex(Plug[k])) { Comps[Plug[k]]->SetRelativeLocation(Parts[Plug[k]].At + Parts[Plug[k]].Axis.GetSafeNormal() * Loose[k]); } }
	bRead = bMended = false; Slip = Wrote = 0; On = -1; Lead = 0.0; for (UStaticMeshComponent* C : Ink) { if (C) { C->DestroyComponent(); } } Ink.Reset();
	if (Engine.Num() == 0)
	{
		for (const TCHAR* N : { TEXT("SM_F1_Araba"), TEXT("SM_F1_Motor"), TEXT("SM_F1_Agiz_Kapak") })
		{
			UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Florida/AgirKurtarma/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9Bay, Error, TEXT("[A9] BAY model yok: %s"), N); continue; }
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(Body); C->SetStaticMesh(M); C->SetRelativeLocationAndRotation(FVector(0.0, -60.0, 0.0), FRotator(0.0, 90.0, 0.0)); C->SetCollisionProfileName(TEXT("BlockAll")); C->SetLightingChannels(true, true, false); C->RegisterComponent(); Engine.Add(C);
		}
	}
	if (High.Num() == 0)      // yalnız motoru görür (ışık kanalı 1): pişmiş salon ikinci kez aydınlanmaz
	{
		for (const double X : { 620.0, -620.0 })
		{
			const FVector At(X, 260.0, 900.0); USpotLightComponent* L = NewObject<USpotLightComponent>(this); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(Body);
			L->SetRelativeLocationAndRotation(At, (FVector(0.0, -60.0, 190.0) - At).Rotation()); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0.f); L->SetLightColor(FLinearColor(1.f, 0.93f, 0.82f));
			L->SetOuterConeAngle(38.f); L->SetInnerConeAngle(20.f); L->SetAttenuationRadius(1700.f); L->SetSourceRadius(45.f); L->SetLightingChannels(false, true, false); L->SetCastShadows(X > 0.0); L->MaxDrawDistance = 4500.f; L->MaxDistanceFadeRange = 600.f; L->RegisterComponent(); High.Add(L);
		}
	}
	for (UStaticMeshComponent* C : Trace) { if (C) { C->DestroyComponent(); } } Trace.Reset();
	// Üç kalemin mürekkebi kâğıtta kalır: vinç, yol, yanal (yanal ölçülmez, yolun üçte biri sayılır). Tepe gerçek değerdir; sönüşün biçimi varsayımdır.
	const int32 PInk = Find(TEXT("KayIz"));
	if (Parts.IsValidIndex(PRec) && Parts.IsValidIndex(PInk) && Parts[PInk].Mesh)
	{
		auto Line = [&](const FVector2D& A, const FVector2D& B)
		{
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(Body); C->SetStaticMesh(Parts[PInk].Mesh); C->SetMaterial(0, Comps[PInk]->GetMaterial(0)); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetCachedMaxDrawDistance(350.f); C->LDMaxDrawDistance = 350.f; C->RegisterComponent();
			const FVector2D D = B - A, M = (A + B) * 0.5; C->SetRelativeLocationAndRotation(FVector(M, Parts[PRec].At.Z - 0.62), FRotator(0.0, FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)), 0.0)); C->SetRelativeScale3D(FVector(D.Size() + 0.03, 0.06, 1.0)); Trace.Add(C);
		};
		const double Tall[3] = { Crane, Road, Road * 0.35 }; static const double Swing[6] = { 1.0, -0.72, 0.46, -0.28, 0.15, 0.0 };
		for (int32 k = 0; k < 3; ++k)      // kâğıt uçtan geriye akar: yakın uç yeni, uzak uç eski
		{
			const double X0 = Parts[PRec].At.X + 10.4, Y0 = Parts[PRec].At.Y - (k - 1) * 6.24, S0 = k == 0 ? 2.7 : 1.3; FVector2D Was(X0, Y0);
			if (Tall[k] > 0.03) { FVector2D At(X0 - S0 + 0.72, Y0); Line(Was, At); Was = At; for (int32 n = 0; n < 6; ++n) { At = FVector2D(X0 - S0 + 0.6 - 0.12 * n, Y0 - FMath::Min(Tall[k] * 1.5, 2.6) * Swing[5 - n]); Line(Was, At); Was = At; } }
			Line(Was, FVector2D(X0 - 4.1, Y0));
		}
	}
	UE_LOG(LogA9Bay, Display, TEXT("[A9] BAY motor iceride: en sert degis %.2f m/s, gevsek fis %s"), Peak, Loose[2] > 0.0 ? TEXT("var") : TEXT("yok"));
}

void AA9Bay::Door(bool bOpen)
{
	const float To = bOpen ? 1.f : 0.f; if (DoorTo == To) { return; } DoorTo = To; Hear(TEXT("KepenkBas"), GetActorTransform().TransformPosition(FVector(0.0, 1300.0, 120.0)), 1.f, 0.8f, 0.3f);
}

void AA9Bay::Use(int32 i, const APawn* Who)
{
	if (!Parts.IsValidIndex(i)) { return; }
	const FName K = Parts[i].Kind; const FVector At = Comps[i]->Bounds.Origin;
	if (K == TEXT("Kayan")) { Door(DoorTo < 0.5f); return; }
	if (K == TEXT("Halka")) { SpinV += 26.0; Hear(TEXT("Kapak"), At, 0.8f, 0.6f, 0.1f); return; }
	if (K == TEXT("Kumanda")) { if (BridgeGo) { BridgeWas = BridgeGo; BridgeGo = 0; } else { BridgeGo = Bridge > A9Bay::Reach - 1.0 ? -1 : Bridge < 1.0 ? 1 : -BridgeWas; } Hear(TEXT("Dugme"), At, 0.8f); return; }
	if (K == TEXT("Kaydedici"))
	{
		FMove& M = Moves[i]; M.bOn = !M.bOn; M.Want = M.bOn ? Parts[i].Amount : 0.f; Hear(TEXT("Kapak"), At, 0.8f, M.bOn ? 1.f : 0.9f);
		if (M.bOn && !bRead) { bRead = true; Rec = 1.6; RecV = 0.0; UE_LOG(LogA9Bay, Display, TEXT("[A9] BAY kaydedici okundu: %.2f m/s"), Peak); } return;
	}
	if (K == TEXT("Pvana"))
	{
		for (int32 n = 0; n < 10; ++n) { if (PWheel[n] == i) { FLine& L = Duct[n % 5]; double& W = L.Want[n / 5]; W = W > 0.5 ? 0.0 : 1.0; Busy = n % 5; Hear(TEXT("Vana"), At, 0.7f, W > 0.5 ? 1.f : 0.92f); UE_LOG(LogA9Bay, Display, TEXT("[A9] BAY hat %d %s cark %s, hat %.0f psi"), n % 5 + 1, n < 5 ? TEXT("dolum") : TEXT("bosaltma"), W > 0.5 ? TEXT("acik") : TEXT("kapali"), L.P2); } }
		return;
	}
	if (K == TEXT("Uc")) { On = -1; HoldT = 0.f; Hear(TEXT("Dugme"), At, 0.4f, 1.3f); return; }      // uçlar yerine
	if (K == TEXT("Uc3"))
	{
		const int32 k = i == Plug[0] ? 0 : i == Plug[1] ? 1 : 2;
		if (Seen[k] == 2 && Loose[k] > 0.0) { Loose[k] = 0.0; bMended = true; Seen[k] = 0; On = -1; Comps[i]->SetRelativeLocation(Parts[i].At); Hear(TEXT("FisOtur"), At, 1.f); UE_LOG(LogA9Bay, Display, TEXT("[A9] BAY fis %d yerine oturdu"), k); return; }
		On = k; HoldT = 0.f; Hear(TEXT("UcDeger"), At, 0.6f); return;
	}
	if (K == TEXT("Fis") && Slip == 0) { Slip = i == PSlip[1] ? 2 : 1; StampT = 0.f; UE_LOG(LogA9Bay, Display, TEXT("[A9] BAY karar: %s; saglam devre %d, onarilan %d"), Slip == 1 ? TEXT("beyaz") : TEXT("pembe"), Sound(), bMended ? 1 : 0); return; }
	if (K == TEXT("Cingirak")) { Hear(TEXT("Cingirak"), At, 0.9f); return; }      // tezgâh zili: karşılık bekleyen yok, ses salonda söner
	if (K == TEXT("Damga")) { if (StampT < 0.f) { Hear(TEXT("Damga"), At, 0.5f, 1.1f); } return; }
	if (K == TEXT("Vinc") || K == TEXT("Fis") || K == TEXT("Ibre") || K == TEXT("Rakam")) { return; }
	Super::Use(i, Who);
}

/** Deftere kurşun kalemle tek sayı: yolda yükün gördüğü en sert değiş. */
void AA9Bay::Write()
{
	const FString T = FString::Printf(TEXT("%.2f"), FMath::Min(Peak, 9.99)); double X = -950.0;      // defter +Y'den okunur: satır -X'e gider
	for (int32 k = 0; k < T.Len(); ++k)
	{
		const bool bDot = T[k] == TEXT('.'); const int32 i = Find(bDot ? FName(TEXT("Rn")) : FName(*FString::Printf(TEXT("R%c"), T[k]))); if (i == INDEX_NONE || !Parts[i].Mesh) { continue; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(Body); C->SetStaticMesh(Parts[i].Mesh); for (int32 m = 0; m < Comps[i]->GetNumMaterials(); ++m) { C->SetMaterial(m, Comps[i]->GetMaterial(m)); }
		C->SetRelativeLocationAndRotation(FVector(X, 1053.0, 79.7), FRotator(0.0, 180.0, 0.0)); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetVisibility(false); C->RegisterComponent(); Ink.Add(C); X -= bDot ? 1.3 : 2.3;
	}
	WriteIn = 0.f; Wrote = 0;
}

void AA9Bay::Tick(float Dt)
{
	Super::Tick(Dt); Dt = FMath::Min(Dt, 0.05f); const FTransform T = GetActorTransform();
	if (Engine.Num()) { const AA9Sky* Sky0 = AA9Sky::Get(GetWorld()); const float Hall = GBayHall.GetValueOnGameThread() * (Sky0 ? static_cast<float>(Sky0->Night()) : 0.f); if (FMath::Abs(Hall - HallWas) > 0.002f) { HallWas = Hall; for (UStaticMeshComponent* C : Engine) { if (C) { C->SetCustomPrimitiveDataFloat(2, Hall); } } } }
	if (High.Num()) { const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const float N = Sky ? Sky->Night() : 0.f, P = GBayLight.GetValueOnGameThread() * FMath::Lerp(1.f, 0.28f, N); for (USpotLightComponent* L : High) { if (L && !FMath::IsNearlyEqual(L->Intensity, P, P * 0.01f)) { L->SetIntensity(P); } } }      // gece pozlaması 1,9 EV açıktır
	// Kapı: iki kanat birlikte, ağır başlar, tamponda durur.
	if (FMath::Abs(DoorTo - DoorAt) > 1e-4f)
	{
		const float Gap = DoorTo - DoorAt, Want = FMath::Sign(Gap) * FMath::Min(0.14f, 0.02f + FMath::Abs(Gap) * 1.2f); DoorV = FMath::FInterpTo(DoorV, Want, Dt, 1.4f); DoorAt = FMath::Clamp(DoorAt + DoorV * Dt, 0.f, 1.f);
		if (FMath::Abs(DoorTo - DoorAt) < 0.003f) { DoorAt = DoorTo; DoorV = 0.f; Hear(TEXT("KepenkDur"), T.TransformPosition(FVector(0.0, 1300.0, 240.0)), 1.f, 0.75f, 0.4f); }
		for (int32 b = 0; b < 2; ++b) { if (Comps.IsValidIndex(Leaf[b])) { Comps[Leaf[b]]->SetRelativeLocation(Parts[Leaf[b]].At + Parts[Leaf[b]].Axis.GetSafeNormal() * DoorAt * A9Bay::Wide); } }
		if (!Rail) { Rail = Voice(TEXT("Kepenk"), Comps.IsValidIndex(Leaf[0]) ? Comps[Leaf[0]].Get() : Body.Get(), 0.001f); }
	}
	if (Rail) { const float M = FMath::Abs(DoorV) / 0.14f; Rail->SetVolumeMultiplier(FMath::Max(0.001f, 0.9f * M)); Rail->SetPitchMultiplier(0.62f + 0.18f * M); }
	// Köprü vinç: motor hızı yavaş kurulur, fren bırakınca durur; kumanda kutusu ve araba onunla gider.
	if (BridgeGo || FMath::Abs(BridgeV) > 0.01)
	{
		BridgeV = FMath::FInterpConstantTo(BridgeV, BridgeGo * 42.0, Dt, 30.0); Bridge += BridgeV * Dt; if (Bridge >= A9Bay::Reach || Bridge <= 0.0) { Bridge = FMath::Clamp(Bridge, 0.0, A9Bay::Reach); if (BridgeGo) { BridgeWas = BridgeGo; Hear(TEXT("KepenkDur"), T.TransformPosition(FVector(0.0, 400.0 - Bridge, 930.0)), 0.8f, 0.7f, 0.3f); } BridgeGo = 0; BridgeV = 0.0; }
		for (const int32 i : { PBridge, PTrolley, PPend }) { if (Comps.IsValidIndex(i)) { Comps[i]->SetRelativeLocation(Parts[i].At - FVector(0.0, Bridge, 0.0)); } } if (!Motor && Comps.IsValidIndex(PTrolley)) { Motor = Voice(TEXT("BayMotor"), Comps[PTrolley], 0.001f); }
	}
	if (Motor) { const float M = static_cast<float>(FMath::Abs(BridgeV) / 42.0); Motor->SetVolumeMultiplier(FMath::Max(0.001f, 1.1f * M)); Motor->SetPitchMultiplier(0.55f + 0.45f * M); }
	Gas(Dt); Chart(Dt);
	if (FMath::Abs(SpinV) > 0.05) { SpinV -= (FMath::Sign(SpinV) * 3.2 + SpinV * 0.22) * Dt; Spin += SpinV * Dt; Turn(PRing, Spin); if (FMath::Abs(SpinV) < 0.1) { SpinV = 0.0; } }
	// Ölçerin ibresi ikinci dereceden bir sarkaçtır (0,9 sn, sönüm 0,55).
	if (bRead && FMath::Abs(Rec) + FMath::Abs(RecV) > 0.01) { RecV += (-Rec * 900.0 - RecV * 9.0) * Dt; Rec += RecV * Dt; Turn(PRec, Rec); }      // kapak açılınca yay kola vurur, 5 Hz titrer, durur
	Lead = FMath::FInterpTo(Lead, On >= 0 ? 1.0 : 0.0, Dt, 9.0); const double R = On >= 0 && Lead > 0.93 ? Ohms(On) : 1.0e9, Aim = -60.0 + 120.0 * (1.0 - R / (R + 10.0)); OhmV += ((Aim - Ohm) * 49.0 - OhmV * 7.7) * Dt; Ohm += OhmV * Dt; if (Ohm < -61.5) { Ohm = -61.5; OhmV = 0.0; } Turn(POhm, Ohm);
	if (Comps.IsValidIndex(PLead)) { const FVector Home = Parts[PLead].At, To = On >= 0 ? Parts[Plug[On]].At + FVector(22.0, 0.0, 1.0) : Home; static FVector Was = Home; if (On >= 0) { Was = To; } Comps[PLead]->SetRelativeLocation(FMath::Lerp(Home, Was, Lead) + FVector(0.0, 0.0, 7.0 * FMath::Sin(UE_PI * Lead))); }
	if (On >= 0 && Lead > 0.93) { HoldT += Dt; if (HoldT > 1.6f && Seen[On] == 0) { Seen[On] = R > 1.0e6 ? 2 : 1; UE_LOG(LogA9Bay, Display, TEXT("[A9] BAY devre %d: %s"), On, Seen[On] == 1 ? TEXT("saglam") : TEXT("ACIK")); } }
	// Damga: yerinden kalkar, seçilen fişe iner, döner. Sonra kalem deftere yazar.
	if (StampT >= 0.f && Comps.IsValidIndex(PStamp) && Comps.IsValidIndex(PSlip[0]))
	{
		const float Was = StampT; StampT += Dt; const FVector Home = Parts[PStamp].At, To = Parts[Slip == 2 ? PSlip[1] : PSlip[0]].At + FVector(0.0, 5.0, 5.0); const float A = FMath::SmoothStep(0.f, 0.5f, StampT) - FMath::SmoothStep(0.95f, 1.5f, StampT), Hop = StampT < 0.62f ? 14.f * FMath::Sin(UE_PI * FMath::Clamp(StampT / 0.62f, 0.f, 1.f)) : StampT > 0.8f ? 12.f * FMath::Sin(UE_PI * FMath::Clamp((StampT - 0.8f) / 0.7f, 0.f, 1.f)) : 0.f;
		Comps[PStamp]->SetRelativeLocation(FMath::Lerp(Home, To, static_cast<double>(A)) + FVector(0.0, 0.0, Hop)); if (Was < 0.62f && StampT >= 0.62f) { Hear(TEXT("Damga"), T.TransformPosition(To), 1.f, 1.f, 0.2f); } if (StampT > 1.6f) { StampT = -1.f; Comps[PStamp]->SetRelativeLocation(Home); Write(); }
	}
	if (WriteIn >= 0.f && Ink.Num()) { if (WriteIn == 0.f) { if (USoundWave* S = A9Bay::Wave(TEXT("Kalem"))) { if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, T.TransformPosition(FVector(-965.0, 1053.0, 80.0)), 0.8f, 1.f, 0.f); } } } WriteIn += Dt; const int32 N = FMath::Min(Ink.Num(), FMath::FloorToInt32(WriteIn / 0.42f) + 1); while (Wrote < N) { Ink[Wrote++]->SetVisibility(true); } if (Wrote >= Ink.Num() && WriteIn > 2.2f) { WriteIn = -1.f; } }
}

void AA9Bay::Hang()
{
	auto Set = [this](int32 n, const FString& Name) { Hand[n].Part = Find(*Name); };
	for (int32 n = 0; n < 2; ++n) { Set(n, FString::Printf(TEXT("PnB%d"), n)); PPen[n] = Find(*FString::Printf(TEXT("KyKalem%d"), n)); PStroke[n] = Find(*FString::Printf(TEXT("KyIz%d"), n)); PScope[n] = Find(*FString::Printf(TEXT("RkIz%d"), n)); }
	for (int32 n = 0; n < 10; ++n) { Set(2 + n, FString::Printf(TEXT("PnK%d"), n)); PWheel[n] = Find(*FString::Printf(TEXT("PnV%d"), n)); }
	for (int32 n = 0; n < 3; ++n) { Set(12 + n, FString::Printf(TEXT("RkN%d"), n)); }
	PPaper = Find(TEXT("KyKagit"));
	for (int32 i = 0; i < Parts.Num(); ++i) { if (Parts[i].Kind == TEXT("Kayit")) { Comps[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision); } }
	if (Hand[0].Part == INDEX_NONE) { UE_LOG(LogA9Bay, Warning, TEXT("[A9] BAY basinc panosu bu modelde yok")); return; }
	for (FNeedle& N : Hand) { N.At = 1.0e9; }      // ilk karede yerine oturur, zıplamaz
	for (int32 p = 0; p < 2; ++p)
	{
		if (!Parts.IsValidIndex(PStroke[p]) || !Parts[PStroke[p]].Mesh) { continue; }
		for (int32 n = 0; n < 40; ++n)
		{
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(Body); C->SetStaticMesh(Parts[PStroke[p]].Mesh); C->SetMaterial(0, Comps[PStroke[p]]->GetMaterial(0)); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetCachedMaxDrawDistance(350.f); C->LDMaxDrawDistance = 350.f; C->SetVisibility(false); C->RegisterComponent();
			Strokes.Add(C); Ink2[p].Seg.Add(C); Ink2[p].A.Add(FVector2D::ZeroVector); Ink2[p].B.Add(FVector2D::ZeroVector);
		}
	}
}

/** Basınçlı azot, eş sıcaklıkta: akış, girişin mutlak basıncı ile basınç oranının kökü kadardır (boğulmuş akışta sabit). Hacimler ve delikler KABUL. */
void AA9Bay::Gas(float Dt)
{
	if (Hand[0].Part == INDEX_NONE) { return; }
	constexpr double Air = 14.7; auto Run = [](double A, double B) { const double Hi = FMath::Max(A, B) + Air, Lo = FMath::Min(A, B) + Air, r = Lo / Hi; return (A >= B ? 1.0 : -1.0) * Hi * (r < 0.53 ? 1.0 : FMath::Sqrt(FMath::Max(0.0, 1.0 - FMath::Square((r - 0.53) / 0.47)))); };
	double Out = 0.0; const int32 Steps = 6; const double h = FMath::Min(static_cast<double>(Dt), 0.1) / Steps;
	for (int32 k = 0; k < 5; ++k) { for (int32 e = 0; e < 2; ++e) { Duct[k].Open[e] = FMath::FInterpConstantTo(Duct[k].Open[e], Duct[k].Want[e], static_cast<double>(Dt), 0.8); } }
	for (int32 s = 0; s < Steps; ++s)
	{
		const double Feed = FMath::Clamp((400.0 - Header) * 9.0, 0.0, 420.0) * (Bottle > Header ? 1.0 : 0.0); double Take = 0.0;
		for (int32 k = 0; k < 5; ++k)
		{
			FLine& L = Duct[k]; const double In = 0.55 * L.Open[0] * Run(Header, L.P1), Mid = 0.62 * Run(L.P1, L.P2), Vent = 0.50 * L.Open[1] * Run(L.P2, 0.0), Leak = k == 3 && Peak > A9Bay::Gate ? 0.020 * Run(L.P2, 0.0) : 0.0;
			L.P1 = FMath::Max(0.0, L.P1 + (In - Mid) / 0.7 * h); L.P2 = FMath::Max(0.0, L.P2 + (Mid - Vent - Leak) / 1.0 * h); Take += In; Out += (Vent + Leak * 4.0) * h;
		}
		Header = FMath::Clamp(Header + (Feed - Take) / 2.2 * h, 0.0, 400.0); Bottle = FMath::Max(0.0, Bottle - Feed * 0.012 * h);
	}
	const double Now = Out / FMath::Max(1.0e-4, h * Steps); Flow = FMath::FInterpTo(Flow, Now, static_cast<double>(Dt), 12.0);
	auto Face = [](double P, double Full) { return -135.0 + 270.0 * FMath::Clamp(P / Full, 0.0, 1.04); };
	Hand[0].Aim = Face(Bottle, 3000.0); Hand[1].Aim = Face(Header, 500.0); for (int32 k = 0; k < 5; ++k) { Hand[2 + k].Aim = Face(Duct[k].P1, 500.0); Hand[7 + k].Aim = Face(Duct[k].P2, 500.0); }
	Hand[12].Aim = -47.0 + 94.0 * Header / 500.0; Hand[13].Aim = -47.0 + 94.0 * Duct[Busy].P2 / 500.0; Hand[14].Aim = -47.0 + 94.0 * FMath::Clamp(Flow / 220.0, 0.0, 1.0);
	for (FNeedle& N : Hand)      // burdon borusu ve ibre: 2 Hz, sönüm 0,5; hafifçe geçer, geri oturur
	{
		if (N.At > 1.0e8) { N.At = N.Aim; Turn(N.Part, N.At); continue; }
		if (FMath::Abs(N.Aim - N.At) + FMath::Abs(N.V) < 0.02) { continue; }
		N.V += ((N.Aim - N.At) * 150.0 - N.V * 12.0) * FMath::Min(Dt, 0.05f); N.At += N.V * FMath::Min(Dt, 0.05f); Turn(N.Part, N.At);
	}
	for (int32 n = 0; n < 10; ++n) { const double O = Duct[n % 5].Open[n / 5], W = Duct[n % 5].Want[n / 5]; if (FMath::Abs(O - W) > 1.0e-6 || FMath::Abs(O - FMath::RoundToDouble(O)) > 1.0e-6) { Turn(PWheel[n], -540.0 * O); } else if (O > 0.5) { Turn(PWheel[n], -540.0); } else { Turn(PWheel[n], 0.0); } }      // vana sola açılır, bir buçuk tur
	const float Loud = static_cast<float>(FMath::Clamp(FMath::Sqrt(Flow / 260.0), 0.0, 1.0));
	if (!Hiss && Loud > 0.02f && Comps.IsValidIndex(Hand[1].Part)) { Hiss = Voice(TEXT("Buhar"), Comps[Hand[1].Part], 0.001f); }
	if (Hiss) { Hiss->SetVolumeMultiplier(FMath::Max(0.001f, 0.75f * Loud)); Hiss->SetPitchMultiplier(1.15f + 0.45f * Loud); }
}

/** Kâğıt saniyede 2,5 mm yürür; kırmızı kalem dağıtım basıncını, mavi kalem son dokunulan hattın ucunu yazar. */
void AA9Bay::Chart(float Dt)
{
	if (!Parts.IsValidIndex(PPaper) || !Parts.IsValidIndex(PPen[0]) || !Parts.IsValidIndex(PPen[1])) { return; }
	const APawn* Near1 = GetWorld()->GetFirstPlayerController() ? GetWorld()->GetFirstPlayerController()->GetPawn() : nullptr; if (!Near1 || FVector::DistSquared(Near1->GetActorLocation(), Comps[PPaper]->GetComponentLocation()) > FMath::Square(1400.0)) { return; }
	constexpr double Speed = 0.25, Span = 9.64, Down = 10.0; Paper += Speed * Dt; Comps[PPaper]->SetRelativeLocation(Parts[PPaper].At - FVector(0.0, 0.0, FMath::Fmod(Paper, 1.0) - 0.5));
	const double Now[2] = { Header, Duct[Busy].P2 };
	for (int32 p = 0; p < 2; ++p)
	{
		Pen[p] = FMath::FInterpTo(Pen[p], Now[p] / 500.0 * Span, static_cast<double>(Dt), 9.0); Comps[PPen[p]]->SetRelativeLocation(Parts[PPen[p]].At - FVector(0.0, Pen[p], 0.0));
		FInk& K = Ink2[p]; if (!K.Seg.Num()) { continue; }
		const FVector Tip = Parts[PPen[p]].At; const int32 Last = (K.Next + K.Seg.Num() - 1) % K.Seg.Num(); const FVector2D P(Pen[p], Paper); bool bNew = !K.Seg[Last]->GetVisibleFlag();
		if (!bNew)      // çizgi düz gidiyorsa son parça uzar, bükülüyorsa yenisi başlar
		{
			const FVector2D D0 = K.B[Last] - K.A[Last], D1 = P - K.A[Last]; const double Off = D0.Size() > 0.02 ? FMath::Abs(FVector2D::CrossProduct(D0.GetSafeNormal(), D1)) : 0.0;
			if (Off < 0.012 && D1.Y < Down * 0.6) { K.B[Last] = P; } else { bNew = true; }
		}
		if (bNew && (K.Seg[Last]->GetVisibleFlag() == false || (P - K.B[Last]).Size() > 0.03)) { const int32 n = K.Next; K.A[n] = K.Seg[Last]->GetVisibleFlag() ? K.B[Last] : P; K.B[n] = P; K.Seg[n]->SetVisibility(true); K.Next = (n + 1) % K.Seg.Num(); }
		for (int32 n = 0; n < K.Seg.Num(); ++n)
		{
			UStaticMeshComponent* C = K.Seg[n]; if (!C->GetVisibleFlag()) { continue; } const double Low = Paper - K.A[n].Y; if (Paper - K.B[n].Y > Down) { C->SetVisibility(false); continue; }
			FVector2D A = K.A[n]; const FVector2D& B = K.B[n]; if (Low > Down) { A = FMath::Lerp(K.B[n], K.A[n], (Down - (Paper - B.Y)) / FMath::Max(1.0e-6, B.Y - A.Y)); }
			const FVector2D D = B - A, M = (A + B) * 0.5; C->SetRelativeLocationAndRotation(FVector(Tip.X - 0.03, Tip.Y - M.X, Tip.Z - (Paper - M.Y)), FRotator(0.0, 0.0, FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)))); C->SetRelativeScale3D(FVector(1.0, FMath::Max(D.Size(), 0.02) + 0.02, 0.045));
		}
	}
	if ((ScopeT += Dt) > 0.05f)
	{
		ScopeT = 0.f; for (const int32 i : PScope) { if (Comps.IsValidIndex(i)) { const double Amp = 0.06 + 1.5 * FMath::Clamp(Flow / 220.0, 0.0, 1.0); Comps[i]->SetRelativeScale3D(FVector(1.0, FMath::RandBool() ? 1.0 : -1.0, Amp * FMath::FRandRange(0.7, 1.3) * (FMath::RandBool() ? 1.0 : -1.0))); } }
	}
}

int32 AA9Bay::RoomAt(const FVector& World) const { const FVector L = GetActorTransform().InverseTransformPosition(World) * 0.01; return L.Z > -0.4 && L.Z < 13.5 && FMath::Abs(L.X) < 12.0 && FMath::Abs(L.Y) < 13.0 ? 0 : -1; }

float AA9Bay::Openness(const FVector& World) const { return RoomAt(World) < 0 ? 1.f : 0.10f + 0.65f * DoorAt; }

FString AA9Bay::Report() const { return FString::Printf(TEXT("BAY kapi %.2f, kopru %.0f cm, degis %.2f, okundu %d, devreler %d %d %d, ibre %.0f, onarildi %d, karar %d | tup %.0f, dagitim %.0f, hatlar %.0f %.0f %.0f %.0f %.0f psi, akis %.0f"), DoorAt, Bridge, Peak, bRead ? 1 : 0, Seen[0], Seen[1], Seen[2], Ohm, bMended ? 1 : 0, Slip, Bottle, Header, Duct[0].P2, Duct[1].P2, Duct[2].P2, Duct[3].P2, Duct[4].P2, Flow); }

static FAutoConsoleCommandWithWorldAndArgs GBay(TEXT("a9.Bay"), TEXT("BAY 3 denemesi: a9.Bay motor <degis> | ac | kapa | kullan <parca> | durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	AA9Bay* B = AA9Bay::Get(W); if (!B) { UE_LOG(LogA9Bay, Warning, TEXT("[A9] BAY haritada yok")); return; } const FString C = A.Num() ? A[0] : TEXT("durum");
	if (C == TEXT("motor")) { B->Receive(A.Num() > 1 ? FCString::Atod(*A[1]) : 0.3, A.Num() > 2 ? FCString::Atod(*A[2]) : 0.1); } else if (C == TEXT("ac")) { B->Door(true); } else if (C == TEXT("kapa")) { B->Door(false); } else if (C == TEXT("kullan") && A.Num() > 1) { B->Use(B->Find(*A[1]), nullptr); }
	UE_LOG(LogA9Bay, Display, TEXT("[A9] %s"), *B->Report());
}));
