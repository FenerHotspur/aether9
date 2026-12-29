// A9Farmhouse.cpp : bkz. A9Farmhouse.h. Yerler Tools/a9_cv_oda.py ve a9_cv_avlu.py ile aynıdır (Unreal'de Y ters).
#include "Florida/A9Farmhouse.h"
#include "Dom/JsonValue.h"
#include "Florida/A9Loose.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Flock.h"
#include "Florida/A9Mailbox.h"
#include "Florida/A9Paper.h"
#include "Florida/A9Recovery.h"
#include "Florida/A9Sky.h"
#include "Florida/A9Walker.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Farm, Log, All);

namespace A9Farm
{
	constexpr double RodUp = -6.9;      // cm: kolun ucu kalkınca ön ucu, onunla mil iner
	const FVector Pump(520.0, -740.0, -62.0), Feed(-1240.0, 30.0, -60.0), Bed(-1450.0, 1175.0, -55.0), Paper(560.0, 12520.0, 60.0);      // tulumba, kümesin kapısı, bostanın ucu, posta kutusu
	constexpr float Boils = 24.f;      // orta alevde bir demlik suyun kaynaması gerçekte dakikalar sürer; burada 24 sn: oyunun saati 12 kat hızlıdır (KABUL)
	USoundWave* Wave(const FString& Name)
	{
		const FString P = FString::Printf(TEXT("/Game/Florida/AgirKurtarma/Ses/SW_AK_%s.SW_AK_%s"), *Name, *Name);
		USoundWave* S = LoadObject<USoundWave>(nullptr, *P, nullptr, LOAD_NoWarn | LOAD_Quiet);
		static TSet<FString> Told; if (!S && !Told.Contains(P)) { Told.Add(P); UE_LOG(LogA9Farm, Error, TEXT("[A9] EKSIK SES: %s"), *P); }
		return S;
	}
}

void AA9Farmhouse::Morning(FVector& Foot, FVector& Head, const AActor* Who) const
{
	const FTransform T = GetActorTransform(); FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Sabah), true, Who); FHitResult H; Foot = Bedside(); Head = Pillow();
	const FVector P = T.InverseTransformPosition(Pillow()), B = T.InverseTransformPosition(Bedside());
	double Top = 0.0; if (GetWorld()->LineTraceSingleByChannel(H, T.TransformPosition(FVector(P.X, P.Y, 150.0)), T.TransformPosition(FVector(P.X, P.Y, -20.0)), ECC_Visibility, Q)) { Top = T.InverseTransformPosition(H.ImpactPoint).Z; if (Top > 35.0 && Top < 100.0) { Head = T.TransformPosition(FVector(P.X, P.Y, Top + 16.0)); } }
	double Best = 1.0e9, Low = 0.0; FCollisionQueryParams Qc(SCENE_QUERY_STAT(A9SabahYer), false, Who);
	for (double X = -470.0; X <= -220.0; X += 10.0)
	{
		for (double Y = -320.0; Y <= -50.0; Y += 10.0)
		{
			const double D = FMath::Square(X - B.X) + FMath::Square(Y - B.Y); if (D >= Best) { continue; }
			if (!GetWorld()->LineTraceSingleByChannel(H, T.TransformPosition(FVector(X, Y, 150.0)), T.TransformPosition(FVector(X, Y, -30.0)), ECC_Visibility, Q)) { continue; }
			const double Z = T.InverseTransformPosition(H.ImpactPoint).Z; if (FMath::Abs(Z) > 6.0) { continue; }      // döşeme değil: yatak, komodin, sandalye
			const FVector Mid = T.TransformPosition(FVector(X, Y, Z + 95.0)); if (GetWorld()->OverlapBlockingTestByChannel(Mid, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(31.f, 88.f), Qc)) { continue; }
			Best = D; Low = Z; Foot = T.TransformPosition(FVector(X, Y, Z));
		}
	}
	const FVector A = T.InverseTransformPosition(Foot); UE_LOG(LogTemp, Display, TEXT("[A9] CIFTLIK uyanis: yatagin yuzu %.0f cm, ayak %.0f %.0f %.0f, beklenen yerden %.0f cm%s"), Top, A.X, A.Y, Low, Best < 1.0e8 ? FMath::Sqrt(Best) : -1.0, Best < 1.0e8 ? TEXT("") : TEXT(" (BOS YER YOK)"));
}

AA9Farmhouse* AA9Farmhouse::Get(const UWorld* W) { if (W) { for (TActorIterator<AA9Farmhouse> It(W); It; ++It) { return *It; } } return nullptr; }

bool AA9Farmhouse::Keeps(FName K) const
{
	static const TSet<FName> Own = { TEXT("Calar"), TEXT("Saat"), TEXT("Demlik"), TEXT("Kupa"), TEXT("Kilitli"), TEXT("Giysi"), TEXT("Yemek"), TEXT("Ocak") };
	return AA9House::Keeps(K) && !Own.Contains(K);
}

void AA9Farmhouse::BeginPlay()
{
	Super::BeginPlay();
	PHammer = Find(TEXT("Tokmak")); PPot = Find(TEXT("Demlik")); PCup = Find(TEXT("Kupa")); PSpout = Find(TEXT("SuTulumba"));
	const TCHAR* const H[4] = { TEXT("CalarSaat"), TEXT("CalarDakika"), TEXT("SaatAkrep"), TEXT("SaatYelkovan") }; for (int32 k = 0; k < 4; ++k) { Hand[k] = Find(H[k]); Knob[k] = Find(*FString::Printf(TEXT("Gaz%d"), k)); if (Comps.IsValidIndex(Hand[k])) { Comps[Hand[k]]->SetCollisionEnabled(ECollisionEnabled::NoCollision); } }
	if (UStaticMeshComponent* P = Thing(TEXT("SM_CV_TulGovde"), A9Farm::Pump)) { P->SetCollisionProfileName(TEXT("BlockAll")); } Lever = Thing(TEXT("SM_CV_TulKol"), A9Farm::Pump + FVector(0.0, -12.0, 114.0)); Rod = Thing(TEXT("SM_CV_TulMil"), A9Farm::Pump + FVector(0.0, 0.0, 114.4)); Thing(TEXT("SM_CV_Kova"), A9Farm::Pump + FVector(0.0, 27.3, 17.0)); Thing(TEXT("SM_CV_KovaYem"), A9Farm::Feed + FVector(28.0, 10.0, 0.0));
	Wet = NewObject<UInstancedStaticMeshComponent>(this); Wet->SetupAttachment(Body); Wet->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Florida/AgirKurtarma/SM_AK_Damla.SM_AK_Damla"))); Wet->SetCollisionEnabled(ECollisionEnabled::NoCollision); Wet->SetCastShadow(false); Wet->SetMobility(EComponentMobility::Movable);
	Wet->RegisterComponent();

	// Tulumba: ilk iki çekişte yalnız hava gelir (silindir dolar), üçüncüde su. Kova altı çekişte dolar.
	Yard(A9Farm::Pump + FVector(0.0, -30.0, 90.0), FVector(28.0, 40.0, 45.0), [this](AA9Handy* A) { if (StrokeT >= 0.f) { return; } StrokeT = 0.f; ++Strokes; Hear(TEXT("CvPompa"), A->GetActorLocation(), 0.9f); if (Strokes == 3) { Mark(Pumped, TEXT("tulumba su verdi")); } });
	// Yem: her kepçe avuç avuç serpilir; üç kepçe yeter.
	Yard(A9Farm::Feed + FVector(28.0, 10.0, 25.0), FVector(26.0), [this](AA9Handy* A) { if (++A->Count > 3) { Hear(TEXT("Kapak"), A->GetActorLocation(), 0.4f, 0.8f); return; } Hear(TEXT("CvYem"), A->GetActorLocation(), 0.8f); if (Flock) { Flock->Grain(FVector2D(-1235.0 + FMath::FRandRange(-30.f, 30.f), -95.0 + FMath::FRandRange(-20.f, 20.f))); } if (A->Count == 1) { Mark(Fed, TEXT("tavuklar yemlendi")); } });
	// Bostan: suyu tulumbadan gelir. Kova boşsa toprak koyulaşmaz.
	for (int32 r = 0; r < 6; ++r)
	{
		Yard(FVector(-960.0, 1610.0 - 170.0 * r, -45.0), FVector(45.0, 70.0, 45.0), [this, r](AA9Handy* A)
		{
			if (Bucket < 1 || (Rows & (1 << r))) { Hear(TEXT("Kapak"), A->GetActorLocation(), 0.35f, 0.7f); return; }
			--Bucket; Rows |= 1 << r; Hear(TEXT("CvFiskir"), A->GetActorLocation(), 0.7f, 0.85f); Mark(Watered, TEXT("bostan sulandi"));
			for (int32 k = 0; k < 12; ++k)      // ıslak yerler sırtın üstüne: yapraklar atlanır, arazi aranır; sırt araziden 17 cm yüksektir
			{
				const FVector W = GetActorTransform().TransformPosition(FVector(-985.0 - 80.0 * k, 1610.0 - 170.0 * r, 0.0)); FCollisionQueryParams Q; Q.AddIgnoredActor(A); FHitResult Hit; bool bSoil = false;
				for (int32 n = 0; n < 8 && !bSoil && GetWorld()->LineTraceSingleByChannel(Hit, W + FVector(0, 0, 220), W - FVector(0, 0, 300), ECC_Visibility, Q); ++n) { bSoil = Hit.GetComponent() && Hit.GetComponent()->GetClass()->GetName().Contains(TEXT("Landscape")); if (!bSoil) { Q.AddIgnoredComponent(Hit.GetComponent()); } }
				if (bSoil) { Soak.Add(FTransform(FQuat(FVector::UpVector, 0.12 * ((k * 5) % 3 - 1)), Hit.ImpactPoint + FVector(0, 0, 20.5), FVector(1.15, 0.62, 1.0))); }
			}
			UE_LOG(LogA9Farm, Display, TEXT("[A9] CIFTLIK bostan sirasi %d: %d islak yer, ilkinin yerel kotu %.1f cm, model %d"), r, Soak.Num(), Soak.Num() ? GetActorTransform().InverseTransformPosition(Soak.Last().GetLocation()).Z : 0.0, Wet && Wet->GetStaticMesh() ? 1 : 0);
		});
	}
	// Yol ağzındaki gazete borusu: kır evine gazete kapıya değil boruya bırakılır. Çekilen gazete gerçekten okunur (Tools/a9_gz_sayfa.py, 14 Temmuz sayısı).
	Yard(A9Farm::Paper, FVector(35.0), [this](AA9Handy* A)
	{
		AA9Walker* W = Cast<AA9Walker>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!W) { return; }
		if (!News)
		{
			UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Florida/Gazete/M_GZ_14.M_GZ_14"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9Farm, Error, TEXT("[A9] EKSIK MALZEME: M_GZ_14")); return; }
			const FTransform At((W->GetActorLocation() - A->GetActorLocation()).GetSafeNormal2D().Rotation(), A->GetActorLocation(), FVector(0.004, 0.29, 0.414)); News = GetWorld()->SpawnActorDeferred<AA9Paper>(AA9Paper::StaticClass(), At); if (!News) { return; } News->Size = FVector2D(29.0, 41.4); News->Face = M; News->bTube = true; News->FinishSpawning(At);
		}
		News->Use(W); Hear(TEXT("CvKagit"), A->GetActorLocation(), 0.8f); Mark(Read, TEXT("gazete okundu"));
	});
	// Posta kutusu: direğin tablasında, ağzı yola bakar (yeri Tools/a9_cv_avlu.py'nin ölçtüğü zemindendir: avlu.json).
	{ const FTransform At = FTransform(FRotator(0.0, 90.0, 0.0), FVector(640.0, 12564.0, 133.5)) * GetActorTransform(); if (AA9Mailbox* B = GetWorld()->SpawnActorDeferred<AA9Mailbox>(AA9Mailbox::StaticClass(), At)) { B->Whose = TEXT("Earl"); B->bStake = true; B->FinishSpawning(At); } }
	Flock = GetWorld()->SpawnActor<AA9Flock>(AA9Flock::StaticClass(), GetActorTransform());
	// Elde tutulan eşyalar (Tools/a9_cv_el.py yazar): her birinin yeri ve sebebi YERLESIM_DEFTERI.csv'de.
	{
		FString T; TArray<TSharedPtr<FJsonValue>> L; if (FFileHelper::LoadFileToString(T, *(FPaths::ProjectContentDir() / TEXT("Data/Florida/esya_ciftlik.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), L))
		{
			for (const TSharedPtr<FJsonValue>& V : L) { const TArray<TSharedPtr<FJsonValue>>& X = V->AsArray(); if (X.Num() > 6) { AA9Loose::Put(this, TEXT("Kasaba/Ciftlik"), *X[0]->AsString(), FVector(X[1]->AsNumber(), X[2]->AsNumber(), X[3]->AsNumber()), FRotator(X[4]->AsNumber(), X[5]->AsNumber(), X[6]->AsNumber())); } }
		}
		else { UE_LOG(LogTemp, Error, TEXT("[A9] CIFTLIK esya listesi okunamadi")); }
	}
	// Portakal ağaçlarının gövdesi katıdır, tacı değildir (Tools/a9_cv_meyve.py yazar).
	{
		FString T; TArray<TSharedPtr<FJsonValue>> L; if (FFileHelper::LoadFileToString(T, *(FPaths::ProjectContentDir() / TEXT("Data/Florida/meyve_ciftlik.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), L))
		{
			int32 k = 0; for (const TSharedPtr<FJsonValue>& V : L) { const TArray<TSharedPtr<FJsonValue>>& X = V->AsArray(); if (X.Num() < 3) { continue; } UCapsuleComponent* C = NewObject<UCapsuleComponent>(this, *FString::Printf(TEXT("Agac%d"), k++)); C->SetupAttachment(Body); C->InitCapsuleSize(15.f, 70.f); C->SetRelativeLocation(FVector(X[0]->AsNumber(), -X[1]->AsNumber(), X[2]->AsNumber() + 0.6) * 100.0); C->SetCollisionProfileName(TEXT("BlockAll")); C->RegisterComponent(); }
		}
	}
	Lamps(0.f);
}

void AA9Farmhouse::EndPlay(const EEndPlayReason::Type Why) { for (AA9Handy* A : Spots) { if (IsValid(A)) { A->Destroy(); } } Spots.Reset(); if (IsValid(Flock)) { Flock->Destroy(); } Super::EndPlay(Why); }

void AA9Farmhouse::Poke(int32 k) { if (Spots.IsValidIndex(k) && Spots[k]) { Spots[k]->Take(nullptr); } }

void AA9Farmhouse::Mark(uint32 Bit, const TCHAR* What) { if (Done & Bit) { return; } Done |= Bit; UE_LOG(LogA9Farm, Display, TEXT("[A9] CIFTLIK %s"), What); }

UStaticMeshComponent* AA9Farmhouse::Thing(const TCHAR* Mesh, const FVector& Local)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Florida/Kasaba/Ciftlik/%s.%s"), Mesh, Mesh), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9Farm, Error, TEXT("[A9] EKSIK MODEL: %s"), Mesh); return nullptr; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(Body); C->SetStaticMesh(M); C->SetRelativeLocation(Local); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->RegisterComponent(); return C;
}

AA9Handy* AA9Farmhouse::Yard(const FVector& Local, const FVector& Half, TFunction<void(AA9Handy*)> Fn)
{
	AA9Handy* H = GetWorld()->SpawnActor<AA9Handy>(); if (!H) { return nullptr; } H->Box->SetBoxExtent(Half); H->Do = MoveTemp(Fn); H->SetActorLocation(GetActorTransform().TransformPosition(Local)); Spots.Add(H); return H;
}

void AA9Farmhouse::Hear(const TCHAR* Name, const FVector& At, float Level, float Pitch, float Loud) const
{
	if (bQuiet) { return; } USoundWave* S = A9Farm::Wave(FString::Printf(TEXT("%s_%d"), Name, FMath::RandRange(1, 3)));
	if (UA9Ears* E = UA9Ears::Get(this); E && S) { E->Strike(S, At, Level, Pitch * FMath::FRandRange(0.97f, 1.03f), Loud); }
}

UAudioComponent* AA9Farmhouse::Voice(const TCHAR* Name, USceneComponent* On, float Level)
{
	USoundWave* S = A9Farm::Wave(Name); if (!S || !On) { return nullptr; }
	S->bLooping = true; UAudioComponent* C = NewObject<UAudioComponent>(this); C->bAutoDestroy = false; C->SetupAttachment(On); C->AttenuationSettings = Near; C->SetSound(S); C->SetVolumeMultiplier(FMath::Max(Level, 0.001f)); C->RegisterComponent(); C->Play(); return C;
}

void AA9Farmhouse::Turn(int32 i, double Deg) { if (Comps.IsValidIndex(i)) { Comps[i]->SetRelativeRotation(FQuat(Parts[i].Axis.GetSafeNormal(), -FMath::DegreesToRadians(Deg))); } }

void AA9Farmhouse::Use(int32 i, const APawn* Who)
{
	if (!Parts.IsValidIndex(i)) { return; }
	const FName K = Parts[i].Kind; const FVector At = Comps[i]->Bounds.Origin; FMove& M = Moves[i];
	auto Gone = [this, i]() { Comps[i]->SetVisibility(false); Comps[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision); };
	if (K == TEXT("Calar")) { if (bRing) { bRing = false; Hear(TEXT("CvCalarSus"), At, 0.8f); Mark(Woke, TEXT("saat sustu")); } else { Hear(TEXT("Dugme"), At, 0.3f, 1.3f); } return; }
	if (K == TEXT("Kilitli")) { Shiver = 0.4f; Hear(TEXT("CvTokmak"), At, 0.7f); Mark(Knocked, TEXT("kapali odanin tokmagi")); return; }
	if (K == TEXT("Giysi")) { const bool bBoots = Parts[i].Name == TEXT("Botlar"); Hear(bBoots ? TEXT("CvBot") : TEXT("CvKumas"), At, 0.8f); if (Parts[i].Name != TEXT("Kasket")) { Mark(bBoots ? Booted : Dressed, bBoots ? TEXT("botlar giyildi") : TEXT("giyindi")); } Gone(); return; }
	if (K == TEXT("Yemek")) { Hear(TEXT("Kapak"), At, 0.7f, 0.8f); Mark(Lunch, TEXT("sefer tasi alindi")); Gone(); return; }
	if (K == TEXT("Ocak"))
	{
		M.bOn = !M.bOn; M.Want = M.bOn ? Parts[i].Amount : 0.f; M.bLive = true; if (M.bOn) { Hear(TEXT("CvAtes"), At, 0.8f); } else { Hear(TEXT("Dugme"), At, 0.4f, 0.8f); } return;
	}
	if (K == TEXT("Demlik"))
	{
		if (Heat >= 1.f && !bFull) { bFull = true; PourT = 0.f; Hear(TEXT("CvDok"), At, 0.8f); UE_LOG(LogA9Farm, Display, TEXT("[A9] CIFTLIK kahve dolduruldu")); } else { Hear(TEXT("Kapak"), At, 0.4f, Heat > 0.5f ? 1.f : 0.85f); } return;      // soğuk demlik boş döner: önce altını yakmak gerekir
	}
	if (K == TEXT("Kupa")) { if (bFull) { bFull = false; Hear(TEXT("CvYudum"), At, 0.8f); Mark(Coffee, TEXT("kahve icildi")); } else { Hear(TEXT("Kapak"), At, 0.35f, 1.4f); } return; }
	if (K == TEXT("Saat") || K == TEXT("Su")) { return; }
	Super::Use(i, Who);
}

void AA9Farmhouse::Tick(float Dt)
{
	Super::Tick(Dt); Dt = FMath::Min(Dt, 0.05f);
	const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0); const bool bNear = Me && FVector::DistSquared2D(Me->GetActorLocation(), GetActorLocation()) < FMath::Square(4500.0);
	if (const AA9Sky* Sky = AA9Sky::Get(GetWorld()); Sky && bNear) { const double H = FMath::Fmod(Sky->Hour + 24.0, 24.0), Min = FMath::Frac(H) * 360.0, Hr = FMath::Fmod(H, 12.0) * 30.0; Turn(Hand[0], Hr); Turn(Hand[1], Min); Turn(Hand[2], Hr); Turn(Hand[3], Min); }
	if (bRing) { RingIn -= Dt; if (RingIn <= 0.f) { RingIn = 1.06f; Hear(TEXT("CvCalarZil"), Comps.IsValidIndex(PHammer) ? Comps[PHammer]->Bounds.Origin : GetActorLocation(), 0.75f); } }
	if (Comps.IsValidIndex(PHammer)) { Turn(PHammer, bRing ? 16.0 * FMath::Sin(GetWorld()->GetTimeSeconds() * 41.0) : 0.0); }
	// Gaz: yanan her göz tıslar. Demlik sağ ön gözdedir (üçüncü düğme); altı yanınca ısınır, sönünce ağır ağır soğur.
	int32 On = 0; bool bUnder = false; for (int32 k = 0; k < 4; ++k) { if (Moves.IsValidIndex(Knob[k]) && Moves[Knob[k]].bOn) { ++On; bUnder |= k == 2; } }
	if (On && !Gas && Comps.IsValidIndex(PPot)) { Gas = Voice(TEXT("CvGaz"), Comps[PPot], 0.001f); } if (Gas) { Gas->SetVolumeMultiplier(FMath::FInterpTo(Gas->VolumeMultiplier, On ? 0.30f + 0.10f * On : 0.001f, Dt, 6.f)); }
	Heat = FMath::Clamp(Heat + (bUnder ? Dt / A9Farm::Boils : -Dt / 240.f), 0.f, 1.25f); const float Boil = FMath::Clamp((Heat - 0.80f) * 4.f, 0.f, 1.f) * (bUnder ? 1.f : 0.f);
	if (Boil > 0.f && !Pot && Comps.IsValidIndex(PPot)) { Pot = Voice(TEXT("Demlik"), Comps[PPot], 0.001f); } if (Pot) { Pot->SetVolumeMultiplier(FMath::Max(0.001f, Boil * 0.7f)); }
	if (Comps.IsValidIndex(PPot))
	{
		if (PourT >= 0.f) { PourT += Dt; const float A = FMath::SmoothStep(0.f, 0.4f, PourT) - FMath::SmoothStep(1.6f, 2.1f, PourT); const FVector To = Parts[PCup].At + FVector(-14.0, 0.0, 26.0); Comps[PPot]->SetRelativeLocationAndRotation(FMath::Lerp(Parts[PPot].At, To, static_cast<double>(A)) + FVector(0, 0, 30.0 * FMath::Sin(UE_PI * FMath::Clamp(PourT / 2.1f, 0.f, 1.f)) * (1.0 - A)), FRotator(48.0 * A, 180.0 * A, 0.0)); if (PourT > 2.1f) { PourT = -1.f; Comps[PPot]->SetRelativeLocationAndRotation(Parts[PPot].At, FQuat::Identity); Hear(TEXT("Kapak"), Comps[PPot]->Bounds.Origin, 0.5f, 0.9f); } }
		else if (Boil > 0.05f) { LidT += Dt * (18.f + 14.f * Boil); const double J = FMath::Max(0.f, FMath::Sin(LidT) * FMath::Sin(LidT * 0.31f + 1.f)) * Boil; Comps[PPot]->SetRelativeLocation(Parts[PPot].At + FVector(0, 0, 0.18 * J)); }
	}
	if (Shiver > 0.f) { Shiver -= Dt; if (const int32 D = Find(TEXT("KapiKapali")); Comps.IsValidIndex(D)) { Comps[D]->SetRelativeLocation(Parts[D].At + FVector(Shiver > 0.f ? 0.25 * FMath::Sin(Shiver * 60.0) : 0.0, 0, 0)); } }      // kilitli kapı yalnız titrer
	if (Wet && Soaked < Soak.Num() && (SoakT -= Dt) <= 0.f) { SoakT = 0.11f; Wet->AddInstance(Soak[Soaked++], true); }      // su sıra boyunca yürür, toprak arkasından koyulaşır
	if (StrokeT >= 0.f)
	{
		StrokeT += Dt; const double A = StrokeT < 0.55f ? FMath::SmoothStep(0.f, 0.55f, StrokeT) : 1.0 - FMath::SmoothStep(0.55f, 1.0f, StrokeT); if (Lever) { Lever->SetRelativeRotation(FRotator(0.0, 0.0, 34.0 * A)); }
		if (Rod) { Rod->SetRelativeLocation(A9Farm::Pump + FVector(0.0, 0.0, 114.4 + A9Farm::RodUp * A)); }      // mil kolun ucuyla kalkar, dik kalır
		const bool bWater = Strokes > 2 && StrokeT > 0.20f && StrokeT < 0.95f; if (Comps.IsValidIndex(PSpout) && Comps[PSpout]->IsVisible() != bWater) { Comps[PSpout]->SetVisibility(bWater); if (bWater) { Hear(TEXT("CvFiskir"), Comps[PSpout]->Bounds.Origin, 0.8f); Bucket = FMath::Min(Bucket + 1, 6); } }
		if (StrokeT >= 1.05f) { StrokeT = -1.f; if (Lever) { Lever->SetRelativeRotation(FRotator::ZeroRotator); } if (Rod) { Rod->SetRelativeLocation(A9Farm::Pump + FVector(0.0, 0.0, 114.4)); } }
	}
}

int32 AA9Farmhouse::RoomAt(const FVector& World) const
{
	const FVector L = GetActorTransform().InverseTransformPosition(World) * 0.01; const double X = L.X, Y = -L.Y; if (L.Z < -0.4 || L.Z > 2.65 || FMath::Abs(X) > 5.12 || FMath::Abs(Y) > 3.57) { return -1; }
	if (Y < -0.2) { return X < 1.92 ? 0 : -1; } if (X < -1.8) { return 2; } if (X < 2.5) { return 1; } return Y > 0.9 ? 3 : -1;
}

float AA9Farmhouse::Openness(const FVector& World) const { const int32 R = RoomAt(World); if (R < 0) { return 1.f; } const int32 D = Find(TEXT("KapiOn")); const float A = D != INDEX_NONE && Parts[D].Amount != 0.f ? FMath::Clamp(Moves[D].At / Parts[D].Amount, 0.f, 1.f) : 0.f; return (R == 0 ? 0.20f + 0.35f * A : 0.18f + 0.10f * A); }      // ince tahta duvar: dışarısı hep duyulur

FString AA9Farmhouse::Report() const { return FString::Printf(TEXT("CIFTLIK zil %d, demlik %.2f, kupa %d, cekis %d, kova %d, sira %d, isler %u, oda %d"), bRing, Heat, bFull, Strokes, Bucket, Rows, Done, Heard) + TEXT("\n") + (Flock ? Flock->Report() : FString(TEXT("[A9] TAVUK yok"))); }

static FAutoConsoleCommandWithWorldAndArgs GFarm(TEXT("a9.Ciftlik"), TEXT("Earl'ün evi: a9.Ciftlik cal | kullan <parca> | el <sira> | durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	AA9Farmhouse* B = AA9Farmhouse::Get(W); if (!B) { UE_LOG(LogA9Farm, Warning, TEXT("[A9] CIFTLIK haritada yok")); return; } const FString C = A.Num() ? A[0] : TEXT("durum");
	if (C == TEXT("cal")) { B->Ring(true); } else if (C == TEXT("el") && A.Num() > 1) { B->Poke(FCString::Atoi(*A[1])); } else if (C == TEXT("kullan") && A.Num() > 1) { B->Use(B->Find(*A[1]), UGameplayStatics::GetPlayerPawn(W, 0)); }
	UE_LOG(LogA9Farm, Display, TEXT("[A9] %s"), *B->Report());
}));
