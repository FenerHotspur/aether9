#include "Florida/A9RoadLink.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Core/A9Crossing.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Car.h"
#include "Florida/A9MotorPool08.h"
#include "Florida/A9PlantField.h"
#include "Florida/A9Sky.h"
#include "Florida/A9TwoWheel.h"
#include "Florida/A9Walker.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Media/A9MediaSet.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundWave.h"
#include "UObject/Package.h"
#include "UObject/UObjectIterator.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Link, Log, All);

namespace A9Link
{
	enum { New = 0, Old = 1, Road = 2 };
	const TCHAR* const Maps[3] = { TEXT("/Game/Florida/Maps/L_A9_Florida"), TEXT("/Game/Florida/EskiSehir/Harita/L_A9_FL_EskiSehir"), TEXT("/Game/Florida/MeseYolu/Harita/L_A9_FL_MeseYolu") };
	const TCHAR* const Names[3] = { TEXT("yeni sehir"), TEXT("eski sehir"), TEXT("Mese Yolu") };
	// Yolun haritadan çıktığı nokta ve dışarı bakan yönü, metre. Yeni: A1A'nın güney ucu (yollar.json, A1A_guneybati). Eski: ana caddenin kuzey ucu. Meşe Yolu: Tools/a9_my_hazir.py'nin yol.json'u.
	struct FEnd { int32 Here; FVector2D Edge, Out; double Half; int32 To; };      // To: karşıdaki uç
	const FEnd Ends[4] = {
		{ New, FVector2D(-300.0, 516.0), FVector2D(0.5617, 0.8273), 4.2, 2 },
		{ Old, FVector2D(47.25, -1306.0), FVector2D(0.0, -1.0), 4.6, 3 },
		{ Road, FVector2D(-398.27, -1182.96), FVector2D(-0.5769, -0.8168), 5.25, 0 },
		{ Road, FVector2D(266.6, 602.92), FVector2D(-0.4984, 0.867), 5.25, 1 } };
	/** Bu dünyadaki uç: 3 x 3 km haritada A1A güneyde haritanın kenarına kadar iner (yollar_3km.json, A1A_guney). */
	FEnd End(int32 e, const UWorld* W) { FEnd E = Ends[e]; if (e == 0 && W && W->GetOutermost()->GetName().Contains(TEXT("_3km"))) { E.Edge = FVector2D(-20.0, 1300.0); E.Out = FVector2D(0.0, 1.0); } return E; }
	const TCHAR* MapPath(int32 m) { return m == New ? UA9Crossing::EarthMap() : Maps[m]; }
	constexpr double Gate = 34.0, Preload = 460.0, Arrive = 62.0, Grove = 250.0;      // kapı, belleğe alma, varış yeri (kenardan içeri), meşelik boyu
	int32 MapOf(const FString& N) { return N.Contains(TEXT("L_A9_Florida")) ? New : N.Contains(TEXT("L_A9_FL_EskiSehir")) ? Old : N.Contains(TEXT("L_A9_FL_MeseYolu")) ? Road : -1; }
	/** Karşı uç. Meşe Yolu pakette yoksa iki şehir doğrudan bağlanır: yol hiçbir zaman boşluğa çıkmaz. */
	int32 Across(int32 e) { const int32 T = Ends[e].To; return T < 2 || FPackageName::DoesPackageExist(Maps[Road]) ? T : 1 - e; }
}

bool UA9RoadLink::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer); 
	return W && W->IsGameWorld() && A9Link::MapOf(W->GetOutermost()->GetName()) >= 0 && Super::ShouldCreateSubsystem(Outer);
}

TStatId UA9RoadLink::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9RoadLink, STATGROUP_Tickables); }

/** Yolun üstünde, haritanın kenarından Back metre içeride, yolun ortasından Side metre sağda (dışarı bakarken). */
FVector UA9RoadLink::OnRoad(int32 e, double Back, double Side) const
{
	const A9Link::FEnd E = A9Link::End(e, GetWorld()); const FVector2D P = E.Edge - E.Out * Back + FVector2D(-E.Out.Y, E.Out.X) * Side;
	return FVector(P.X, P.Y, 0.0) * 100.0;
}

/** Meşe Yolu'nun ekseni, metre, 10 m aralık (Content/Data/A9_MeseYolu.bin). */
bool UA9RoadLink::ReadAxis()
{
	if (Axis.Num()) { return true; }
	TArray<uint8> B; FFileHelper::LoadFileToArray(B, *(FPaths::ProjectContentDir() + TEXT("Data/A9_MeseYolu.bin"))); const float* F = reinterpret_cast<const float*>(B.GetData());
	for (int32 i = 0; i + 2 < B.Num() / 4; i += 3) { Axis.Add(FVector2D(F[i], F[i + 1])); }
	if (Axis.Num() < 2) { static bool bSaid = false; if (!bSaid) { bSaid = true; UE_LOG(LogA9Link, Error, TEXT("[A9] EKSIK: Data/A9_MeseYolu.bin, varis yeri yolu bilmiyor")); } }
	return Axis.Num() > 1;
}

/** Varış yeri ve yönü. Meşe Yolu kapıya kadar kıvrılır: düz çizgiyle hesaplanan yer yoldan 11 m dışarıda kalıyor, araç meşeye giriyordu (28 Aralık 04:54); eksen boyunca yürünür. */
FVector UA9RoadLink::Spot(int32 e, double Back, double Side, double& Yaw)
{
	const A9Link::FEnd E = A9Link::End(e, GetWorld()); Yaw = FMath::RadiansToDegrees(FMath::Atan2(-E.Out.Y, -E.Out.X));
	if (Here != A9Link::Road || !ReadAxis()) { return OnRoad(e, Back, -Side); }
	int32 n = 0; double Best = 1e18; for (int32 i = 0; i < Axis.Num(); ++i) { const double D = FVector2D::DistSquared(Axis[i], E.Edge); if (D < Best) { Best = D; n = i; } }
	const int32 Step = n < Axis.Num() / 2 ? 1 : -1; int32 k = n; double Left = Back;
	while (Axis.IsValidIndex(k + 2 * Step)) { const double D = FVector2D::Distance(Axis[k], Axis[k + Step]); if (Left <= D) { break; } Left -= D; k += Step; }
	const FVector2D Dir = (Axis[k + Step] - Axis[k]).GetSafeNormal(), P = Axis[k] + Dir * Left + FVector2D(-Dir.Y, Dir.X) * Side; Yaw = FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X));
	return FVector(P.X, P.Y, 0.0) * 100.0;
}

void UA9RoadLink::OnWorldBeginPlay(UWorld& W)
{
	Super::OnWorldBeginPlay(W);
	Here = A9Link::MapOf(W.GetOutermost()->GetName()); Born = FPlatformTime::Seconds();
}

/** İki yanda canlı meşe: dallar yolun üstünde kavuşur, haritanın kenarı görünmez. Yerler rastgele değil: iki sıra, 9-12 m aralık, gövde yoldan 3-5 m uzakta. */
void UA9RoadLink::Trees()
{
	TArray<UStaticMesh*, TInlineAllocator<4>> Kind;      // ince gövdeli, açık yeşil ağaçlar (sahip, 28 Aralık 06:14: meşenin yaprağı yolun ortasına sarkıyordu)
	for (TActorIterator<AA9PlantField> It(GetWorld()); It; ++It)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> Parts(*It);
		for (UInstancedStaticMeshComponent* C : Parts) { UStaticMesh* M = C->GetStaticMesh(); if (M && (M->GetName().Contains(TEXT("Elm")) || M->GetName().Contains(TEXT("Maple"))) && Kind.Num() < 4) { Kind.AddUnique(M); } }
	}
	if (!Kind.Num()) { UE_LOG(LogA9Link, Warning, TEXT("[A9] YOL BAGI: agac modeli yok")); Oaks = -1; return; }
	const int32 e = Here; const A9Link::FEnd E = A9Link::End(e, GetWorld()); FRandomStream Seed(1969); TArray<FTransform> At[4];
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Mese), false);
	for (int32 s = 0; s < 2; ++s)
	{
		for (double B = 4.0 + 5.0 * s; B < A9Link::Grove; B += Seed.FRandRange(9.0, 12.0))
		{
			const int32 k = Seed.RandHelper(Kind.Num()); const FBox Box = Kind[k]->GetBoundingBox(); const double Tall = Seed.FRandRange(10.5, 14.0), Size = Tall * 100.0 / FMath::Max(100.0, Box.Max.Z);      // boy modelin kendi ölçüsünden
			const double Crown = 0.01 * Size * FMath::Max(Box.GetExtent().X, Box.GetExtent().Y);
			const FVector P = OnRoad(e, B, (s ? 1.0 : -1.0) * (E.Half + FMath::Clamp(Crown - 0.8, 4.5, 8.0) + Seed.FRandRange(0.0, 1.2))); FHitResult H;
			if (!GetWorld()->LineTraceSingleByChannel(H, P + FVector(0, 0, 4000), P - FVector(0, 0, 4000), ECC_Visibility, Q) || H.GetComponent()->IsA<UStaticMeshComponent>()) { continue; }      // yalnız toprağa: direk, çit, yol üstüne ağaç dikilmez
			At[k].Add(FTransform(FRotator(0.0, Seed.FRandRange(0.0, 360.0), 0.0), H.ImpactPoint - FVector(0, 0, 14), FVector(Size)));
		}
	}
	AActor* Holder = GetWorld()->SpawnActor<AActor>();
	for (int32 k = 0; k < Kind.Num(); ++k)
	{
		UHierarchicalInstancedStaticMeshComponent* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(Holder);
		C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(Kind[k]); C->SetCollisionProfileName(TEXT("BlockAll")); C->bReceivesDecals = false; C->SetCullDistances(30000, 34000); C->RegisterComponent(); C->AddInstances(At[k], false, true); Oaks += At[k].Num();
	}
	UE_LOG(LogA9Link, Display, TEXT("[A9] YOL BAGI: %d agac, %s"), Oaks, A9Link::Names[Here]);
}

/** Harita değişirken ses susmaz (sahip, 28 Aralık 13:32: "radyo 5 saniye susuyor"): aracın o an duyulan sesleri, radyo ve yolun müziği, yükleme boyunca kendi başına çalan kopyalarla sürer; yeni haritadaki araç ses verince söner. */
namespace A9Bridge
{
	TArray<TWeakObjectPtr<UAudioComponent>> On; double Since = 0.0, Fade = -1.0;
	void Build(UWorld* W, const APawn* P, UAudioComponent* Song, double SongAt)
	{
		On.Reset(); Since = FPlatformTime::Seconds(); Fade = -1.0;
		const APlayerController* PC = W->GetFirstPlayerController(); const FVector Ear = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : P->GetActorLocation();
		const UA9MediaSet* Set = P->FindComponentByClass<UA9MediaSet>(); const UAudioComponent* Talk = Set ? Set->OnAirNow() : nullptr;
		TArray<UAudioComponent*> All; for (TObjectIterator<UAudioComponent> It; It; ++It) { if (It->GetWorld() == W && IsValid(*It) && (It->GetOwner() == P || *It == Song) && It->IsPlaying() && It->Sound) { All.Add(*It); } }
		for (UAudioComponent* C : All)
		{
			const USoundWave* Wv = Cast<USoundWave>(C->Sound); const bool bLoop = Wv && Wv->bLooping; if (!bLoop && C != Talk && C != Song) { continue; }
			float Level = C->VolumeMultiplier; if (C != Song) { if (const FSoundAttenuationSettings* A = C->GetAttenuationSettingsToApply()) { Level *= A->Evaluate(C->GetComponentTransform(), Ear); } }
			if (Level < 0.004f) { continue; }
			UAudioComponent* N = UGameplayStatics::CreateSound2D(W, C->Sound, Level, C->PitchMultiplier, 0.f, nullptr, true, false); if (!N) { continue; }
			N->bIgnoreForFlushing = true; N->SourceEffectChain = C->SourceEffectChain; N->bEnableLowPassFilter = C->bEnableLowPassFilter; N->LowPassFilterFrequency = C->LowPassFilterFrequency; N->AddToRoot();
			N->FadeIn(0.05f, 1.f, C == Talk ? static_cast<float>(Set->Playhead()) : C == Song ? static_cast<float>(SongAt) : 0.f); On.Add(N);
		}
		UE_LOG(LogA9Link, Display, TEXT("[A9] YOL BAGI: %d ses kopruden suruyor, radyo %d"), On.Num(), Talk ? 1 : 0);
	}
	void Tick(bool bHere)
	{
		if (!On.Num()) { return; }
		const double Now = FPlatformTime::Seconds();
		if (Fade < 0.0 && (bHere || Now - Since > 30.0)) { Fade = Now; for (auto& C : On) { if (C.IsValid()) { C->FadeOut(1.4f, 0.f); } } }
		if (Fade > 0.0 && Now - Fade > 2.5) { for (auto& C : On) { if (C.IsValid()) { C->Stop(); C->RemoveFromRoot(); C->MarkAsGarbage(); } } On.Reset(); }
	}
}

void UA9RoadLink::Go(APawn* P, int32 e)
{
	UA9Crossing* X = UA9Crossing::Get(GetWorld()); if (!X) { return; }
	const A9Link::FEnd E = A9Link::End(e, GetWorld()); FA9Ride R; R.bOn = true; R.End = A9Link::Across(e);
	const FVector2D Off = FVector2D(P->GetActorLocation()) * 0.01 - E.Edge;
	R.Side = FMath::Clamp(FVector2D::DotProduct(Off, FVector2D(-E.Out.Y, E.Out.X)), -E.Half + 1.2, E.Half - 1.2);
	R.Pace = P->GetVelocity().Size2D() * 0.01;
	if (const AA9Car* C = Cast<AA9Car>(P)) { R.Kind = 1; R.Which = C->Ride; R.Class = C->GetClass(); }
	else if (const AA9TwoWheel* T = Cast<AA9TwoWheel>(P)) { R.Kind = 2; R.Which = T->bMotor ? 1 : 0; R.Class = T->GetClass(); }
	if (const AA9Sky* S = AA9Sky::Get(GetWorld())) { R.Hour = S->Hour; R.Year = S->Year; R.Month = S->Month; R.Day = S->Day; }
	R.Left = FPlatformTime::Seconds();
	UE_LOG(LogA9Link, Display, TEXT("[A9] YOL BAGI: cikis, tur %d no %d hiz %.1f m/s yan %.1f saat %.2f, bellekte %d"), R.Kind, R.Which, R.Pace, R.Side, R.Hour, bLoaded ? 1 : 0);
	A9Bridge::Build(GetWorld(), P, Song, SongFor); A9Media::Depart(GetWorld());
	bGone = X->ByRoad(A9Link::MapPath(A9Link::Ends[R.End].Here), R);
}

bool UA9RoadLink::Land(float Dt)
{
	UA9Crossing* X = UA9Crossing::Get(GetWorld()); if (!X || !X->Ride.bOn) { return false; }
	APlayerController* PC = GetWorld()->GetFirstPlayerController(); AA9Walker* W = PC ? Cast<AA9Walker>(PC->GetPawn()) : nullptr;
	const AA9FloridaMode* Mode = GetWorld()->GetAuthGameMode<AA9FloridaMode>(); if (!W || !Mode || !Mode->Settled()) { return true; }
	const FA9Ride R = X->Ride;
	double Yaw = 0.0; FVector To = Spot(R.End, A9Link::Arrive, R.Side, Yaw); const FRotator Face(0.0, Yaw, 0.0);
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Varis2), false, W); FHitResult H;
	if (!GetWorld()->LineTraceSingleByChannel(H, To + FVector(0, 0, 3000), To - FVector(0, 0, 4000), ECC_Visibility, Q) && FPlatformTime::Seconds() - Born < 20.0)
	{
		W->GetCharacterMovement()->DisableMovement(); W->SetActorLocation(To + FVector(0, 0, 300), false, nullptr, ETeleportType::TeleportPhysics); PC->SetControlRotation(Face); return true;      // zemin yüklenene kadar beklenir
	}
	To.Z = H.ImpactPoint.Z; X->Ride = FA9Ride(); X->Coming = nullptr;
	if (AA9Sky* S = AA9Sky::Get(GetWorld())) { S->Year = R.Year; S->Month = R.Month; S->Day = R.Day; S->Hour = R.Hour; S->Pass(0.0); }
	W->SetActorLocation(To + FVector(0, 0, 100), false, nullptr, ETeleportType::TeleportPhysics); W->GetCharacterMovement()->SetMovementMode(MOVE_Walking); PC->SetControlRotation(Face);
	if (R.Kind == 1)
	{
		AA9Car* C = nullptr; for (TActorIterator<AA9Car> It(GetWorld()); It; ++It) { if (It->GetClass() == R.Class && It->Ride == R.Which) { C = *It; break; } }
		if (!C) { const FTransform T(Face, To + FVector(0, 0, 120)); C = GetWorld()->SpawnActorDeferred<AA9Car>(R.Class.Get(), T, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn); C->Ride = R.Which; UGameplayStatics::FinishSpawningActor(C, T); }
		C->Arrive(W, To, Face, R.Pace);
	}
	else if (R.Kind == 2)
	{
		AA9TwoWheel* T = nullptr; for (TActorIterator<AA9TwoWheel> It(GetWorld()); It; ++It) { if (It->bMotor == (R.Which == 1)) { T = *It; break; } }
		const FTransform At(Face, To);
		if (!T) { T = GetWorld()->SpawnActorDeferred<AA9TwoWheel>(R.Class.Get(), At, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn); T->bMotor = R.Which == 1; UGameplayStatics::FinishSpawningActor(T, At); }
		T->Arrive(W, At, R.Pace);
	}
	Landed_ = FPlatformTime::Seconds();
	UE_LOG(LogA9Link, Display, TEXT("[A9] YOL BAGI: varis, gecis %.2f sn, haritanin acilisindan %.2f sn sonra"), FPlatformTime::Seconds() - R.Left, FPlatformTime::Seconds() - Born);
	return false;
}

/** Yolun müziği (sahip, 03:36: "AAA bir müzik çalsın orada"): yola araçla girince başlar, kapıya yaklaşırken söner. Yürüyen kuşları dinler. */
void UA9RoadLink::Music(float Dt, const APawn* P, double Near)
{
	if (Here != A9Link::Road) { return; }
	const bool bRide = !P->IsA<AA9Walker>() && P->GetVelocity().Size2D() > 250.0;
	if (!Song && !bSung && bRide && FPlatformTime::Seconds() - Born > 2.0)
	{
		bSung = true; USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/Florida/MeseYolu/Ses/SW_MY_Muzik"), nullptr, LOAD_NoWarn);
		if (S) { Song = UGameplayStatics::SpawnSound2D(this, S, 1.f, 1.f, 0.f, nullptr, false, false); }
		UE_LOG(LogA9Link, Display, TEXT("[A9] MESE YOLU: muzik %s"), Song ? TEXT("basladi") : TEXT("YOK"));
	}
	if (!Song) { return; }
	const AA9MotorPool08* Truck = Cast<AA9MotorPool08>(P); const float Hush = Truck && Truck->RadioOn() ? 0.f : 1.f;      // oyuncu radyoyu açtıysa yolun müziği susar
	SongFor += Dt; const float Want = Hush * static_cast<float>(FMath::Clamp((Near - 40.0) / 130.0, 0.0, 1.0)) * 0.62f;
	Loud = FMath::FInterpTo(Loud, SongFor < 4.f ? FMath::Min(Want, 0.2f + 0.105f * SongFor) : Want, Dt, 1.6f); Song->SetVolumeMultiplier(FMath::Max(Loud, 0.001f));
}

void UA9RoadLink::Tick(float Dt)
{
	Super::Tick(Dt);
	A9Bridge::Tick(Landed_ > 0.0 && FPlatformTime::Seconds() - Landed_ > 0.7);
	if (bGone || Land(Dt)) { return; }
	if (Here != A9Link::Road && Oaks == 0 && FPlatformTime::Seconds() - Born > 0.5) { Trees(); }
	// Haber: fırlatmadan önceki gece ve fırlatma sabahı saatle gelir; ötekileri görevler söyler (A9Media::Tell). 16 Temmuz 1969, 09.32.
	if (const AA9Sky* Sky = AA9Sky::Get(GetWorld())) { const double Day = Sky->Day + Sky->Hour / 24.0; if (Sky->Year == 1969 && Sky->Month == 7) { if (Day >= 16.92 && Day < 17.25) { if (A9Media::Told() != 10) { A9Media::Tell(10); } } else if (Day >= 16.40 && Day < 16.92 && A9Media::Told() < 8) { A9Media::Tell(8); } else if (Day >= 15.94 && Day < 16.25 && A9Media::Told() < 8) { A9Media::Tell(7); } } }
	APawn* P = UGameplayStatics::GetPlayerPawn(this, 0); if (!P) { return; }
	Chauffeur(P);
	double Near = 1e9;
	for (int32 e = 0; e < 4; ++e)
	{
		const A9Link::FEnd E = A9Link::End(e, GetWorld()); if (E.Here != Here) { continue; }
		const FVector2D Off = E.Edge - FVector2D(P->GetActorLocation()) * 0.01;
		const double Left = FVector2D::DotProduct(Off, E.Out), Side = FMath::Abs(FVector2D::DotProduct(Off, FVector2D(-E.Out.Y, E.Out.X))), Toward = FVector2D::DotProduct(FVector2D(P->GetVelocity()) * 0.01, E.Out);
		if (Toward > 0.5) { Near = FMath::Min(Near, Off.Size()); }
		if (Asking != e && Left < A9Link::Preload && Off.Size() < A9Link::Preload + 60.0 && Toward > 0.5)
		{
			Asking = e; bLoaded = false; Asked = FPlatformTime::Seconds();
			const TCHAR* const To = A9Link::MapPath(A9Link::Ends[A9Link::Across(e)].Here);      // türü verilmez: harita "uykuda" yüklenir. Oyun dünyası olarak yüklenince motor onu temizlenmemiş eski dünya sayıp çöküyordu (28 Aralık 04:37)
			LoadPackageAsync(To, FLoadPackageAsyncDelegate::CreateWeakLambda(this, [this, e](const FName& N, UPackage* Pack, EAsyncLoadingResult::Type Result)
			{
				if (Asking != e) { return; }
				bLoaded = Result == EAsyncLoadingResult::Succeeded; if (UA9Crossing* X = UA9Crossing::Get(GetWorld())) { X->Coming = Pack ? UWorld::FindWorldInPackage(Pack) : nullptr; }
				UE_LOG(LogA9Link, Display, TEXT("[A9] YOL BAGI: %s bellege alindi %d, %.1f sn"), *N.ToString(), bLoaded ? 1 : 0, FPlatformTime::Seconds() - Asked);
			}));
		}
		if (Left < A9Link::Gate && Left > -40.0 && Side < 14.0 && Toward > 0.5) { Go(P, e); return; }
	}
	Music(Dt, P, Near);
}

/** Sınama şoförü (a9.Sofor km/sa): yolu gerçek kumanda girdisiyle sürer; direksiyonu kumandanın girdi yolundan çevirir, araca dokunmaz. Meşe Yolu'nda eksen Content/Data/A9_MeseYolu.bin, şehirlerde yolun son düzlüğü. */
void UA9RoadLink::Chauffeur(const APawn* P)
{
	if (!FSlateApplication::IsInitialized()) { return; }
	auto Send = [](const FKey& Key, double Value) { FSlateApplication::Get().ProcessAnalogInputEvent(FAnalogInputEvent(Key, FModifierKeysState(), 0, false, 0, 0, static_cast<float>(Value))); };      // a9.Pad'in yolu
	if (Pilot() <= 0.0 || P->IsA<AA9Walker>())      // iş bitince çubuk ve tetik bırakılır: basılı kalan son değer, düşen sürücüyü kendi kendine kaydırıyordu (sahip gördü, 28 Aralık 06:15)
	{
		if (bHands) { bHands = false; Send(EKeys::Gamepad_LeftX, 0.0); Send(EKeys::Gamepad_RightTriggerAxis, 0.0); Send(EKeys::Gamepad_LeftTriggerAxis, 0.0); }
		return;
	}
	bHands = true; double Want = Pilot() / 3.6; const bool bTwo = P->IsA<AA9TwoWheel>();
	const FVector2D At = FVector2D(P->GetActorLocation()) * 0.01, Nose = FVector2D(P->GetActorForwardVector()).GetSafeNormal(); const double V = P->GetVelocity().Size2D() * 0.01;
	FVector2D Aim; const double Look = 7.0 + 0.75 * V;
	if (Here == A9Link::Road)
	{
		if (!ReadAxis()) { return; }
		int32 n = 0; double Best = 1e18; for (int32 i = 0; i < Axis.Num(); ++i) { const double D = FVector2D::DistSquared(Axis[i], At); if (D < Best) { Best = D; n = i; } }
		const int32 a = FMath::Clamp(n, 0, Axis.Num() - 2); const bool bOn = FVector2D::DotProduct((Axis[a + 1] - Axis[a]).GetSafeNormal(), Nose) > 0.0;
		const double S = FMath::Clamp(n + (bOn ? 1.0 : -1.0) * Look / 10.0, 0.0, Axis.Num() - 1.001); const int32 k = FMath::FloorToInt32(S); const FVector2D Dir = (Axis[k + 1] - Axis[k]).GetSafeNormal() * (bOn ? 1.0 : -1.0);
		const int32 Way = bOn ? 1 : -1;      // dönüşe girmeden yavaşlar: yarıçap yol ekseninden, yan ivme 2,4 m/s2, yavaşlama 1,8 m/s2
		for (int32 j = n; Axis.IsValidIndex(j - 2 * Way) && Axis.IsValidIndex(j + 2 * Way) && FMath::Abs(j - n) < 12; j += Way)
		{
			const FVector2D U = Axis[j] - Axis[j - 2 * Way], W = Axis[j + 2 * Way] - Axis[j]; const double Bend = FMath::Abs(FMath::Atan2(U.X * W.Y - U.Y * W.X, FVector2D::DotProduct(U, W))) / FMath::Max(1.0, 0.5 * (U.Size() + W.Size()));
			Want = FMath::Min(Want, FMath::Sqrt(2.4 / FMath::Max(Bend, 1e-4) + 2.0 * 1.8 * FMath::Max(0, FMath::Abs(j - n) - 1) * 10.0));
		}
		Aim = FMath::Lerp(Axis[k], Axis[k + 1], S - k) + FVector2D(-Dir.Y, Dir.X) * 2.4;      // sağ şerit
	}
	else { const A9Link::FEnd E = A9Link::End(Here, GetWorld()); const double S = FMath::Max(0.0, FVector2D::DotProduct(E.Edge - At, E.Out)); Aim = E.Edge - E.Out * (S - Look) + FVector2D(-E.Out.Y, E.Out.X) * 1.4; }
	const FVector2D To = (Aim - At).GetSafeNormal(); const double Turn = FMath::Atan2(Nose.X * To.Y - Nose.Y * To.X, FVector2D::DotProduct(Nose, To));
	const double Lean = FMath::Atan(V * V * 2.0 * FMath::Sin(Turn) / FMath::Max(3.0, FVector2D::Distance(Aim, At)) / 9.81);      // iki teker yatarak döner: hedefe giden yayın istediği yatış
	const double Wheel = bTwo ? FMath::Clamp(V > 3.0 ? Lean / 0.55 : Turn * 0.5, -0.75, 0.75) : FMath::Clamp(Turn * 2.6, -1.0, 1.0), Gas = FMath::Clamp((Want - V) * 0.22 + 0.22, 0.0, 1.0), Brake = V > Want + 0.8 ? FMath::Min(0.45, 0.10 + 0.10 * (V - Want)) : 0.0;
	Send(EKeys::Gamepad_LeftX, FMath::Abs(Wheel) < 0.004 ? 0.0 : FMath::Sign(Wheel) * (0.1 + 0.9 * FMath::Abs(Wheel))); Send(EKeys::Gamepad_RightTriggerAxis, Gas); Send(EKeys::Gamepad_LeftTriggerAxis, Brake);      // 0,1: arabanın kendi ölü bölgesi
}
double& UA9RoadLink::Pilot() { static double Kmh = 0.0; return Kmh; }
static FAutoConsoleCommandWithWorldAndArgs GA9Sofor(TEXT("a9.Sofor"), TEXT("Sinama soforu: a9.Sofor <km/sa>, 0 birakir"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld*) { UA9RoadLink::Pilot() = A.Num() ? FCString::Atod(*A[0]) : 0.0; }));

float UA9RoadLink::AirReach(const UObject* Context)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr; const UA9RoadLink* L = W ? W->GetSubsystem<UA9RoadLink>() : nullptr; const APawn* P = L ? UGameplayStatics::GetPlayerPawn(L, 0) : nullptr;
	if (!P || L->Here != A9Link::Road) { return 1.f; }
	const FVector2D At = FVector2D(P->GetActorLocation()) * 0.01; const double D = FMath::Min(FVector2D::Distance(At, A9Link::Ends[2].Edge), FVector2D::Distance(At, A9Link::Ends[3].Edge));
	return static_cast<float>(FMath::Lerp(1.0, 0.40, FMath::SmoothStep(150.0, 850.0, D)));
}

FString UA9RoadLink::State() const { return FString::Printf(TEXT("YOL BAGI %s, %d mese, istendi %d, bellekte %d"), A9Link::Names[FMath::Clamp(Here, 0, 2)], Oaks, Asking, bLoaded ? 1 : 0); }

static FAutoConsoleCommandWithWorldAndArgs GA9Link(TEXT("a9.YolBagi"), TEXT("Iki sehri baglayan yolun durumu"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* W)
{
	if (const UA9RoadLink* L = W ? W->GetSubsystem<UA9RoadLink>() : nullptr) { UE_LOG(LogA9Link, Display, TEXT("[A9] %s"), *L->State()); }
}));
