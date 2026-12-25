// A9BaseLocker.cpp
// Kişisel donanım dolabı (sahibin A7L resmi, 25 Aralık 2026): kapıları elle açılır, içinde yedek giysi ve yedek kask durur.
// Yedek kask bir tanedir: çatlayan vizörü hemen değiştirir, yenisi bir parça ve bir gün ister. Dolap boş görünüyorsa gerçekten boştur.
#include "Moonbase/A9BaseSite.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "HAL/IConsoleManager.h"
#include "Moonbase/A9BaseSim.h"
#include "Save/A9SaveSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Locker, Log, All);

namespace
{
	constexpr int32 LockHab = static_cast<int32>(EA9Building::Habitat);
	constexpr double LockYaw = -114.5, LockR = 400.0, LockFloor = 30.0, HingeY = 53.0;      // cm, yapı ekseni: mutfakla yatak bölmesi arası
	constexpr double IceYaw = -128.5;
	constexpr float FoldSeen = 0.15f;                        // bundan azı gözle görülmez
	constexpr float HelmetHours = 24.f, HelmetParts = 1.f;

	FAutoConsoleCommandWithWorldAndArgs CmdLocker(TEXT("a9.Dolap"), TEXT("Donanım dolabı: bak [yakın] | giysi [pay|duzelt] [yakın] | kapi | al | durum"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (AA9BaseSite* S = AA9BaseSite::Find(World)) { S->LockerTest(Args); }
		}));
}

bool AA9BaseSite::SpareHelmet() const { return Rec().HelmetBack <= 0.f || Rec().Hours >= Rec().HelmetBack; }

void AA9BaseSite::TickLocker(float Dt)
{
	const FA9BaseRecord& B = Rec();
	if (!Pel.Num())
	{
		if (B.Buildings[LockHab].Unpacked < 1.f) { return; }
		const FRotator R(0.0, LockYaw, 0.0);
		const FTransform W = FTransform(R, R.Vector() * LockR + FVector(0, 0, LockFloor)) * Place(LockHab);
		for (const TCHAR* N : { TEXT("Dolap"), TEXT("Giysi"), TEXT("Kask"), TEXT("KapiSag"), TEXT("KapiSol") })
		{
			UStaticMeshComponent* C = FaultPart(*FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/SM_A7_%s.SM_A7_%s"), N, N));
			C->SetWorldTransform(W);
			Pel.Add(C);
		}
		Pel[0]->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		PelAt = W;
		// İç giysi dolabın solunda duvardaki askıda. Duvar nerede ise orada: ışın yapının ortasından dışarı bakar.
		const FRotator G(0.0, IceYaw, 0.0);
		const FTransform Hab = Place(LockHab);
		const FVector Mid(0.0, 0.0, LockFloor + 120.0);
		FHitResult Hit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Garment), true);
		for (int32 i = 0; i < Pel.Num(); ++i) { Q.AddIgnoredComponent(Pel[i].Get()); }
		double Wall = 455.0;
		if (GetWorld()->LineTraceSingleByChannel(Hit, Hab.TransformPosition(Mid + G.Vector() * 250.0), Hab.TransformPosition(Mid + G.Vector() * 700.0), ECC_Visibility, Q)) { Wall = 250.0 + Hit.Distance; }
		IceAt = FTransform(G, G.Vector() * (Wall - 0.5) + FVector(0, 0, LockFloor)) * Hab;
		UE_LOG(LogA9Locker, Display, TEXT("[A9] GIYSI askısı: duvar %.0f cm (%s)"), Wall, Hit.GetComponent() ? *Hit.GetComponent()->GetName() : TEXT("ışın boş"));
		for (const TCHAR* N : { TEXT("Ic"), TEXT("Hortum"), TEXT("HortumKivrik") })
		{
			UStaticMeshComponent* C = FaultPart(*FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/SM_A7_%s.SM_A7_%s"), N, N));
			C->SetWorldTransform(IceAt);
			Ice.Add(C);
		}
		PelOpen = -1.f;
	}
	const bool bFold = B.TubeFold > FoldSeen;
	if (Ice[1]->IsVisible() == bFold) { Ice[1]->SetVisibility(!bFold); }
	if (Ice[2]->IsVisible() != bFold) { Ice[2]->SetVisibility(bFold); }
	// Ağır kapı: yavaş kalkar, durağına yumuşak dayanır.
	const float Was = PelOpen;
	PelOpen = Was < 0.f ? 0.f : FMath::FInterpConstantTo(Was, bPelOpen ? 1.f : 0.f, Dt, 0.75f);
	if (PelOpen != Was)
	{
		const double E = FMath::SmoothStep(0.0, 1.0, static_cast<double>(PelOpen));
		Pel[3]->SetWorldTransform(FTransform(FRotator(0.0, -86.0 * E, 0.0), FVector(-3.0, HingeY, 0.0)) * PelAt);
		Pel[4]->SetWorldTransform(FTransform(FRotator(0.0, 96.0 * E, 0.0), FVector(-3.0, -HingeY, 0.0)) * PelAt);
		if (Was > 0.f && PelOpen <= 0.f) { Sound(TEXT("SW_EX_Kafes"), 0.5f); }
	}
	// Kapalı kapının arkası çizilmez.
	const bool bIn = PelOpen > 0.001f;
	if (Pel[1]->IsVisible() != bIn) { Pel[1]->SetVisibility(bIn); }
	if (Pel[2]->IsVisible() != (bIn && SpareHelmet())) { Pel[2]->SetVisibility(bIn && SpareHelmet()); }
}

bool AA9BaseSite::AtLocker(const FVector& P) const
{
	if (!Pel.Num() || !A9Base::Running(Rec(), EA9Building::Habitat)) { return false; }
	return FVector::Dist2D(Local(LockHab, P), FRotator(0.0, LockYaw, 0.0).Vector() * (LockR - 95.0)) < 100.0;
}

bool AA9BaseSite::AtGarment(const FVector& P) const
{
	if (!Ice.Num() || Rec().TubeFold <= FoldSeen || !A9Base::Running(Rec(), EA9Building::Habitat)) { return false; }
	const double Mine = FVector::Dist2D(P, IceAt.TransformPosition(FVector(-85.0, 0.0, 0.0)));
	return Mine < 85.0 && Mine < FVector::Dist2D(Local(LockHab, P), FRotator(0.0, LockYaw, 0.0).Vector() * (LockR - 95.0));
}

void AA9BaseSite::UseGarment()
{
	UE_LOG(LogA9Locker, Display, TEXT("[A9] GIYSI hortumu düzeltildi (katlanma %.2f idi)"), Rec().TubeFold);
	Rec().TubeFold = 0.f;
	Sound(TEXT("SW_DU_Bant"), 0.35f);
}

FString AA9BaseSite::LockerPrompt() const
{
	if (!bPelOpen) { return TEXT("E: Open the suit locker"); }
	if (Who.IsValid() && Who->VisorHurt()) { return SpareHelmet() ? FString(TEXT("E: Take the spare helmet")) : FString::Printf(TEXT("The spare helmet is back in %.0f h      E: Close the suit locker"), Rec().HelmetBack - Rec().Hours); }
	return TEXT("E: Close the suit locker");
}

void AA9BaseSite::UseLocker()
{
	FA9BaseRecord& B = Rec();
	if (bPelOpen && Who.IsValid() && Who->VisorHurt() && SpareHelmet())
	{
		Who->NewHelmet();
		// Parça varsa yenisi bir günde hazırdır; yoksa üç gün sürer (sökülen kaskın sağlam parçaları kullanılır).
		const bool bPart = B.Parts >= HelmetParts;
		if (bPart) { B.Parts -= HelmetParts; }
		B.HelmetBack = B.Hours + HelmetHours * (bPart ? 1.f : 3.f);
		Sound(TEXT("SW_EX_Kayit"), 0.5f);
		UE_LOG(LogA9Locker, Display, TEXT("[A9] DOLAP yedek kask alındı, yenisi %.0f. saatte"), B.HelmetBack);
		return;
	}
	bPelOpen = !bPelOpen;
	if (bPelOpen) { Sound(TEXT("SW_EX_Kafes"), 0.45f); }
}

void AA9BaseSite::LockerTest(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	if (!A9Save::IsTest()) { return; }
	if (A == TEXT("giysi") && Ice.Num())
	{
		if (Args.Num() > 1) { if (Args[1] == TEXT("duzelt")) { UseGarment(); } else { Rec().TubeFold = FCString::Atof(*Args[1]); } }
		const bool bNear = Args.Num() > 2;
		ShowView(true, IceAt.TransformPosition(bNear ? FVector(-95.0, 45.0, 122.0) : FVector(-270.0, 30.0, 135.0)), IceAt.TransformPosition(bNear ? FVector(-14.0, 8.0, 103.0) : FVector(-5.0, 0.0, 105.0)));
		ViewHold = 8.f;
		UE_LOG(LogA9Locker, Display, TEXT("[A9] GIYSI katlanma %.2f, sağlam %d, ezik %d"), Rec().TubeFold, Ice[1]->IsVisible(), Ice[2]->IsVisible());
	}
	else if (A == TEXT("kapi") || A == TEXT("al")) { UseLocker(); }
	else if (A == TEXT("bak") && Pel.Num())
	{
		const bool bClose = Args.Num() > 1;
		ShowView(true, PelAt.TransformPosition(bClose ? FVector(-120.0, 26.0, 150.0) : FVector(-330.0, -20.0, 150.0)), PelAt.TransformPosition(bClose ? FVector(10.0, 0.0, 138.0) : FVector(10.0, 0.0, 104.0)));
		ViewHold = 8.f;
	}
	UE_LOG(LogA9Locker, Display, TEXT("[A9] DOLAP parça %d, kapı %.2f, yedek kask %d (dönüş %.0f, saat %.0f), vizör hasarlı %d, yazı: %s"), Pel.Num(), PelOpen, SpareHelmet() ? 1 : 0, Rec().HelmetBack, Rec().Hours, Who.IsValid() && Who->VisorHurt() ? 1 : 0, *LockerPrompt());
}
