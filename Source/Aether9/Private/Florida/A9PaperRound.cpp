// A9PaperRound.cpp : bkz. A9PaperRound.h.
#include "Florida/A9PaperRound.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Farmhouse.h"
#include "Florida/A9FloridaCard.h"
#include "Florida/A9Recovery.h"
#include "Florida/A9Sky.h"
#include "Florida/A9TwoWheel.h"
#include "Florida/A9Walker.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Gamepad/A9PadGuide.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "TimerManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Round, Log, All);

namespace A9Round
{
	/** Evler (m): kutunun içine düşen gazete o evindir. Komşular Kaynak_Varliklar/Florida/Ciftlik/yer.json binalarıdır; kutular a9_cv_kur.py'nin bitki temizlediği yerlerle aynıdır. Aim: sundurma döşemesinin önü, a9_cv_yol.py'nin koyev ölçülerinden (önceki noktalar evden 15 m uzakta, çimdeydi: gz4, 29 Aralık). */
	struct FHome { const TCHAR* Who; FVector2D Lo, Hi, Aim; };
	const FHome Homes[] = {
		{ TEXT("KomsuC"), { -399.0, -1192.0 }, { -357.5, -1151.0 }, { -387.4, -1170.0 } },
		{ TEXT("KomsuB"), { -347.0, -1063.0 }, { -309.0, -1032.0 }, { -321.6, -1052.0 } },
		{ TEXT("KomsuA"), { -496.0, -924.0 }, { -466.0, -892.0 }, { -478.0, -901.8 } },
		{ TEXT("Earl"), { -582.0, -821.0 }, { -536.0, -782.0 }, { -560.0, -805.0 } } };
	constexpr int32 Earl = 3, Bag = 9;      // üç yedek: ıskalayan yeniden atar
	const FVector Begin(-350.4, -1262.0, 0.0);      // sahil yolundan kuzeye dönmüş, sağ şerit
	void Sound(const UObject* On, const TCHAR* Path, const FVector& At, float Level, float Pitch)
	{
		UA9Ears* E = UA9Ears::Get(On); USoundBase* K = LoadObject<USoundBase>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet); if (E && K) { E->Strike(K, At, Level, Pitch); }
	}
	void Drop(const UObject* On, const FVector& At, float Level, float Pitch) { Sound(On, *FString::Printf(TEXT("/Game/Florida/Gazete/SW_GZ_Dus_%d"), FMath::RandRange(1, 3)), At, Level, Pitch); }
}

AA9NewsRoll::AA9NewsRoll()
{
	PrimaryActorTick.bCanEverTick = true;
	Roll = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Rulo")); RootComponent = Roll;
	Roll->SetMobility(EComponentMobility::Movable); Roll->SetCollisionProfileName(TEXT("PhysicsActor")); Roll->SetNotifyRigidBodyCollision(true); Roll->BodyInstance.bUseCCD = true;
}

void AA9NewsRoll::Send(const FVector& V, const FVector& Spin)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Florida/Insan/SM_GZ_Rulo.SM_GZ_Rulo")); if (!M) { UE_LOG(LogA9Round, Error, TEXT("[A9] EKSIK MODEL: SM_GZ_Rulo")); return; }
	Roll->SetStaticMesh(M); Roll->SetSimulatePhysics(true); Roll->SetMassOverrideInKg(NAME_None, 0.30f, true);      // 24 sayfalık gazete ~300 g (KABUL)
	Roll->SetLinearDamping(0.12f); Roll->SetAngularDamping(1.6f); Roll->OnComponentHit.AddUniqueDynamic(this, &AA9NewsRoll::OnHit);
	Roll->SetPhysicsLinearVelocity(V); Roll->SetPhysicsAngularVelocityInDegrees(Spin);
}

void AA9NewsRoll::OnHit(UPrimitiveComponent*, AActor*, UPrimitiveComponent*, FVector, const FHitResult& Hit)
{
	const float V = static_cast<float>(Roll->GetPhysicsLinearVelocity().Size()); const bool bUp = FMath::Abs(Hit.ImpactNormal.Z) < 0.5;
	if (bUp && !bWall) { bWall = true; WallAt = Hit.ImpactPoint; }
	if (Quiet > 0.f || V < 45.f) { return; } Quiet = 0.14f; A9Round::Drop(this, Hit.ImpactPoint, FMath::Clamp(V / 520.f, 0.15f, 1.f) * (bUp ? 1.15f : 0.85f), (bUp ? 0.86f : 1.f) * FMath::FRandRange(0.95f, 1.05f));
}

void AA9NewsRoll::Tick(float Dt)
{
	Super::Tick(Dt); Quiet -= Dt; Age += Dt; if (bRests) { return; }
	Still = Roll->GetPhysicsLinearVelocity().Size() < 9.0 ? Still + Dt : 0.f; if (Still < 0.5f && Age < 9.f) { return; }
	bRests = true; const FVector P = GetActorLocation(); FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Rulo), true, this);
	// Sundurma: rulonun altındaki döşeme, bir metre çevresindeki en alçak zeminden bir basamak yüksekse.
	if (GetWorld()->LineTraceSingleByChannel(H, P + FVector(0, 0, 8.0), P - FVector(0, 0, 60.0), ECC_Visibility, Q) && H.ImpactNormal.Z > 0.95)
	{
		double Low = H.ImpactPoint.Z; for (int32 k = 0; k < 8; ++k) { const FVector S = P + FRotator(0.0, 45.0 * k, 0.0).Vector() * 330.0; FHitResult G; if (GetWorld()->LineTraceSingleByChannel(G, S + FVector(0, 0, 40.0), S - FVector(0, 0, 260.0), ECC_Visibility, Q)) { Low = FMath::Min(Low, G.ImpactPoint.Z); } }
		bPorch = H.ImpactPoint.Z - Low > 22.0; UE_LOG(LogA9Round, Display, TEXT("[A9] DAGITIM rulo durdu: altindaki yer %.0f cm, cevrenin en alcagi %.0f cm, %s"), H.ImpactPoint.Z, Low, H.GetComponent() ? *H.GetComponent()->GetName() : TEXT("-"));
	}
	Roll->SetSimulatePhysics(false); SetActorTickEnabled(false);
}

bool UA9PaperRound::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer); return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld() && W->GetOutermost()->GetName().Contains(TEXT("L_A9_Florida_3km"));
}
TStatId UA9PaperRound::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9PaperRound, STATGROUP_Tickables); }
UA9PaperRound* UA9PaperRound::Get(const UObject* Context) { const UWorld* W = Context ? Context->GetWorld() : nullptr; return W ? W->GetSubsystem<UA9PaperRound>() : nullptr; }

double UA9PaperRound::Floor(double X, double Y) const
{
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Dagitim), false); if (const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0)) { Q.AddIgnoredActor(P); }
	return GetWorld()->LineTraceSingleByChannel(H, FVector(X * 100.0, Y * 100.0, 1400.0), FVector(X * 100.0, Y * 100.0, -300.0), ECC_Visibility, Q) ? H.ImpactPoint.Z : -1.0e6;
}

bool UA9PaperRound::Start()
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController(); AA9Walker* W = PC ? Cast<AA9Walker>(PC->GetPawn()) : nullptr;
	if (!W || !AA9Farmhouse::Get(GetWorld()) || !LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Florida/Insan/SM_GZ_Rulo.SM_GZ_Rulo"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { return false; }
	Stop(); if (W->Resting()) { W->Stir(); }
	if (AA9FloridaMode* M = GetWorld()->GetAuthGameMode<AA9FloridaMode>()) { M->WarmJob(); }
	if (AA9Sky* S = AA9Sky::Get(GetWorld())) { S->Year = 1969; S->Month = 7; S->Day = 14; S->Hour = 6.35; S->Pass(0.0); }      // 14 Temmuz'da burada güneş 6.35 dolayında doğar
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(1.f, 1.f, 0.1f, FLinearColor::Black, true, true); }
	W->GetCharacterMovement()->DisableMovement(); W->SetActorLocation(FVector(A9Round::Begin.X * 100.0, A9Round::Begin.Y * 100.0, 900.0), false, nullptr, ETeleportType::TeleportPhysics);
	Stage = 1; In = Rode = 0.f; Got = Good = 0; Left = A9Round::Bag; bTold = false; UE_LOG(LogA9Round, Display, TEXT("[A9] DAGITIM basladi")); return true;
}

void UA9PaperRound::Stop()
{
	Stage = 0; Wait = 0.f;
	if (bAuto && FSlateApplication::IsInitialized()) { for (const FKey& K : { EKeys::Gamepad_LeftX, EKeys::Gamepad_RightX, EKeys::Gamepad_RightTriggerAxis, EKeys::Gamepad_LeftTriggerAxis }) { FSlateApplication::Get().ProcessAnalogInputEvent(FAnalogInputEvent(K, FModifierKeysState(), 0, false, 0, 0, 0.f)); } } bAuto = false;      // sınama sürücüsü elini çeker
}

int32 UA9PaperRound::Next() const { for (int32 k = 0; k < UE_ARRAY_COUNT(A9Round::Homes); ++k) { if (!(Got & (1u << k))) { return k; } } return -1; }

bool UA9PaperRound::Where(FVector& Out) const { const int32 k = Next(); if (k < 0) { return false; } Out = FVector(A9Round::Homes[k].Aim * 100.0, 0.0); return true; }

bool UA9PaperRound::Throw()
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const APawn* Me = PC ? PC->GetPawn() : nullptr; if (!Me || !PC->PlayerCameraManager || Left <= 0 || Stage != 2) { return false; }
	const FVector Eye = PC->PlayerCameraManager->GetCameraLocation(); FRotator View = PC->PlayerCameraManager->GetCameraRotation(); View.Roll = 0.0;
	// Yandan, bilekle: bakılan yöne 9 m/sn, 16 derece yukarı. Bisikletin hızı eklenir; giderken eve bakıp atan ileri kaçırır, biraz erken atan tutturur.
	const FVector Side = FRotationMatrix(FRotator(0.0, View.Yaw, 0.0)).GetUnitAxis(EAxis::Y), From = Eye + View.Vector() * 45.0 + Side * 20.0 - FVector(0, 0, 22.0); FVector V = FRotator(FMath::Clamp(View.Pitch + 16.0, -30.0, 60.0), View.Yaw, 0.0).Vector() * 900.0 + Me->GetVelocity();
	// Çocuk bu işi her sabah yapar: baktığı ev yakınsa kolu sundurmayı bilir. Fizik değişmez, yalnız kolun hızı ve yönü seçilir (en çok 15 m/sn); en zor düzeyde atış bütünüyle oyuncunundur.
	const int32 Ease = UA9PadGuide::Level(); double Best = Ease <= 0 ? 0.0 : Ease == 1 ? 9.0 : 16.0;
	for (int32 k = 0; k < UE_ARRAY_COUNT(A9Round::Homes); ++k)
	{
		if (Got & (1u << k)) { continue; }
		const FVector2D In2 = (A9Round::Homes[k].Aim * 100.0 - FVector2D(From)).GetSafeNormal(), To = A9Round::Homes[k].Aim * 100.0 + In2 * 70.0; const double D = FVector2D::Distance(To, FVector2D(From)), Off = FMath::Abs(FMath::FindDeltaAngleDegrees(View.Yaw, FMath::RadiansToDegrees(FMath::Atan2(In2.Y, In2.X))));
		if (D < 350.0 || D > 2100.0 || Off > Best) { continue; }
		FHitResult Deck; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Sundurma), false, Me);      // yukarıdan değil göz hizasından: çatı değil döşeme bulunur
		if (!GetWorld()->LineTraceSingleByChannel(Deck, FVector(To, From.Z + 60.0), FVector(To, From.Z - 400.0), ECC_Visibility, Q)) { continue; }
		const double Up = Deck.ImpactPoint.Z + 12.0 - From.Z, A = FMath::DegreesToRadians(33.0), Drop = D * FMath::Tan(A) - Up; if (Drop < 20.0) { continue; }
		const double Fast = FMath::Sqrt(980.0 * D * D / (2.0 * FMath::Square(FMath::Cos(A)) * Drop)) * 1.03; if (Fast > 1500.0) { continue; }
		UE_LOG(LogA9Round, Display, TEXT("[A9] DAGITIM hedef %s: %.1f m, doseme %.0f cm (%s)"), A9Round::Homes[k].Who, D * 0.01, Deck.ImpactPoint.Z, Deck.GetComponent() ? *Deck.GetComponent()->GetName() : TEXT("-"));
		Best = Off; V = FVector(In2 * FMath::Cos(A), FMath::Sin(A)) * Fast;      // bisikletin hızı kolun içinde: çocuk onu da hesaba katar
	}
	FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; AA9NewsRoll* R = GetWorld()->SpawnActor<AA9NewsRoll>(From, FRotator(0.0, View.Yaw + 90.0, 0.0), P); if (!R) { return false; }
	R->Send(V, FVector(0.0, 0.0, 620.0)); Thrown.Add(R); --Left;
	A9Round::Sound(this, *FString::Printf(TEXT("/Game/Florida/Espri/Ses/SW_ESP_Kagit_%d"), FMath::RandRange(1, 3)), From, 0.7f, FMath::FRandRange(0.95f, 1.08f)); UE_LOG(LogA9Round, Display, TEXT("[A9] DAGITIM atildi, hiz %.1f m/sn, kalan %d"), V.Size() * 0.01, Left); return true;
}

void UA9PaperRound::Tick(float Dt)
{
	Super::Tick(Dt); if (!Stage) { return; } In += Dt;
	APlayerController* PC = GetWorld()->GetFirstPlayerController(); APawn* Me = PC ? PC->GetPawn() : nullptr; if (!Me) { return; }
	if (Stage == 1)
	{
		const double Z = Floor(A9Round::Begin.X, A9Round::Begin.Y); AA9Walker* W = Cast<AA9Walker>(Me); if (In < 1.f || Z < -9.0e5 || !W) { if (In > 25.f) { UE_LOG(LogA9Round, Error, TEXT("[A9] DAGITIM: zemin gelmedi, gorev Earl'den basliyor")); Stop(); if (UA9Recovery* G = UA9Recovery::Get(this)) { G->Begin(true); } } return; }
		if (!Bike)
		{
			const FTransform T(FRotator(0.0, 90.0, 0.0), FVector(A9Round::Begin.X * 100.0, A9Round::Begin.Y * 100.0, Z + 4.0)); Bike = GetWorld()->SpawnActorDeferred<AA9TwoWheel>(AA9TwoWheel::StaticClass(), T, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn); if (!Bike) { return; }
			Bike->bMotor = false; Bike->Child = 1.f; UGameplayStatics::FinishSpawningActor(Bike, T); In = 0.6f; return;
		}
		W->GetCharacterMovement()->SetMovementMode(MOVE_Walking); Bike->Enter(W); if (PC->GetPawn() != Bike) { return; }
		Stage = 2; In = 0.f; if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 2.6f, FLinearColor::Black, true, false); }
		UE_LOG(LogA9Round, Display, TEXT("[A9] DAGITIM bisiklette, %d gazete"), Left); return;
	}
	if (Stage == 2)
	{
		if (Me == Bike) { Rode += Dt; if (bAuto) { Ride(Dt); } }
		if (!bTold && In > 3.2f) { bTold = true; UA9FloridaCard::Tell(this, EA9Moment::Started, TEXT("dagitim"), TEXT("The paper boy"), TEXT("PORT HALCYON    14 JULY 1969"), TEXT("Four papers left, four houses. Throw when you are close.")); }
		if (PC->WasInputKeyJustPressed(EKeys::LeftMouseButton) || PC->WasInputKeyJustPressed(EKeys::Gamepad_RightShoulder)) { Throw(); }
		for (const TObjectPtr<AA9NewsRoll>& R : Thrown)
		{
			if (!IsValid(R)) { continue; } const FVector2D P = FVector2D(R->GetActorLocation()) * 0.01;
			for (int32 k = 0; k < UE_ARRAY_COUNT(A9Round::Homes); ++k)
			{
				const A9Round::FHome& H = A9Round::Homes[k]; if ((Got & (1u << k)) || P.X < H.Lo.X || P.X > H.Hi.X || P.Y < H.Lo.Y || P.Y > H.Hi.Y) { continue; }
				const bool bLast = k == A9Round::Earl; if (!R->Rests() && !(bLast && R->Banged())) { continue; }
				Got |= 1u << k; if (R->OnPorch()) { Good |= 1u << k; } UE_LOG(LogA9Round, Display, TEXT("[A9] DAGITIM %s: %s, yer %.1f %.1f, %.0f sn"), H.Who, bLast && R->Banged() ? TEXT("kapiya vurdu") : R->OnPorch() ? TEXT("sundurmada") : TEXT("cimde"), P.X, P.Y, Rode);
				if (bLast) { Stage = 3; In = 0.f; }
			}
		}
		if (Left <= 0 && Next() >= 0) { bool bMoving = false; for (const TObjectPtr<AA9NewsRoll>& R : Thrown) { bMoving |= IsValid(R) && !R->Rests(); } if (!bMoving) { Left = 2; } }      // çanta boşaldıysa dipte iki tane daha vardır: iş kilitlenmez
		return;
	}
	// Çarpma sesinin kuyruğu bitmeden göz kapanır; aynı ses yatakta, duvarın arkasından gelir.
	if (Stage == 3 && In > 0.55f)
	{
		if (Bike && PC->GetPawn() == Bike) { if (PC->PlayerCameraManager && Wait == 0.f) { PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 0.35f, FLinearColor::Black, true, true); Wait = 1.f; In = 0.1f; return; } Bike->Halt(); if (!Bike->Leave()) { if (In < 4.f) { return; } } }
		const AA9Farmhouse* H = AA9Farmhouse::Get(GetWorld()); const FVector Door = H ? H->GetActorTransform().TransformPosition(FVector(-45.0, -364.0, 60.0)) : FVector::ZeroVector;
		Stop(); if (Bike) { Bike->Destroy(); Bike = nullptr; } if (UA9Recovery* G = UA9Recovery::Get(this)) { G->Begin(true); } A9Round::Drop(this, Door, 1.f, 0.8f);
	}
}

void UA9PaperRound::Ride(float Dt)
{
	// Yol: sahil yolundan güneye, her evin kendi ağzından girilir, sundurmanın önünde küçük bir halka çizilip çıkılır. Son sayı: durulacak ev.
	struct FLeg { double X, Y; int32 House; double Fast; };
	static const FLeg Way[] = { { -350.4, -1262.0, -1, 5.5 }, { -350.4, -1178.0, -1, 5.5 }, { -355.0, -1170.0, -1, 2.4 }, { -366.0, -1170.0, -1, 2.4 }, { -371.0, -1173.0, -1, 1.8 }, { -376.0, -1170.0, 0, 1.8 }, { -371.0, -1167.0, -1, 1.8 }, { -366.0, -1170.0, -1, 1.8 }, { -355.0, -1170.0, -1, 2.4 }, { -350.4, -1163.0, -1, 2.4 },
		{ -350.4, -1059.0, -1, 5.5 }, { -347.0, -1052.0, -1, 2.4 }, { -342.0, -1052.0, -1, 2.2 }, { -337.0, -1055.0, -1, 1.8 }, { -332.0, -1052.0, 1, 1.8 }, { -337.0, -1049.0, -1, 1.8 }, { -342.0, -1052.0, -1, 1.8 }, { -346.5, -1051.0, -1, 2.2 }, { -350.4, -1044.0, -1, 2.4 },
		{ -350.4, -940.0, -1, 5.5 }, { -358.0, -931.5, -1, 2.6 }, { -470.0, -931.5, -1, 5.5 }, { -477.6, -926.0, -1, 2.2 }, { -477.6, -922.0, -1, 2.0 }, { -480.6, -917.0, -1, 1.8 }, { -477.6, -912.0, 2, 1.8 }, { -474.6, -917.0, -1, 1.8 }, { -477.6, -922.0, -1, 1.8 }, { -479.5, -927.5, -1, 2.0 }, { -486.0, -931.5, -1, 2.4 },
		{ -552.0, -931.0, -1, 5.5 }, { -561.0, -925.0, -1, 2.4 }, { -560.4, -830.0, -1, 5.0 }, { -560.0, -815.5, 3, 2.6 } };
	const int32 N = UE_ARRAY_COUNT(Way); if (!Bike || !FSlateApplication::IsInitialized() || Leg >= N) { return; }
	auto Send = [](const FKey& Key, double Value) { FSlateApplication::Get().ProcessAnalogInputEvent(FAnalogInputEvent(Key, FModifierKeysState(), 0, false, 0, 0, static_cast<float>(Value))); };
	auto Press = [](bool bOn) { const FKeyEvent E(EKeys::Gamepad_RightShoulder, FModifierKeysState(), 0, false, 0, 0); if (bOn) { FSlateApplication::Get().ProcessKeyDownEvent(E); } else { FSlateApplication::Get().ProcessKeyUpEvent(E); } };
	const FVector2D Spot = FVector2D(Bike->GetActorLocation()) * 0.01, Nose = FVector2D(Bike->GetActorForwardVector()).GetSafeNormal(); const double V = Bike->GetVelocity().Size2D() * 0.01;
	auto P2 = [](int32 k) { return FVector2D(Way[k].X, Way[k].Y); };
	auto Along = [&](int32 k, double& U) { const FVector2D A = P2(k - 1), S = P2(k) - A; U = FVector2D::DotProduct(Spot - A, S) / FMath::Max(S.SizeSquared(), 0.01); return A + S * FMath::Clamp(U, 0.0, 1.0); };
	double U = 0.0; FVector2D On = Along(Leg, U); while (Leg < N - 1 && U >= 1.0 && Way[Leg].House < 0) { ++Leg; On = Along(Leg, U); }
	const int32 House = Way[Leg].House; const double Left_ = FVector2D::Distance(Spot, P2(Leg)); const bool bHere = House >= 0 && (Left_ < 1.4 || U >= 0.97); static float Tremble = 0.006f; Tremble = -Tremble;
	if ((Note -= Dt) < 0.f) { Note = 6.f; UE_LOG(LogA9Round, Display, TEXT("[A9] DAGITIM surus yeri %.1f %.1f, parca %d, sapma %.2f m, hiz %.1f, derz %d, bakis %.0f"), Spot.X, Spot.Y, Leg, FVector2D::Distance(Spot, On), V, Bike->Knocks, GetWorld()->GetFirstPlayerController() && GetWorld()->GetFirstPlayerController()->PlayerCameraManager ? GetWorld()->GetFirstPlayerController()->PlayerCameraManager->GetCameraRotation().Yaw : 0.0); }
	if (bHere)
	{
		// Durur, sundurmaya bakar, atar; gazete durana kadar bekler.
		const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const FVector2D To = (A9Round::Homes[House].Aim - Spot).GetSafeNormal(); const double Off = PC && PC->PlayerCameraManager ? FMath::FindDeltaAngleDegrees(PC->PlayerCameraManager->GetCameraRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))) : 0.0;
		Send(EKeys::Gamepad_LeftX, 0.0); Send(EKeys::Gamepad_RightTriggerAxis, 0.0); Send(EKeys::Gamepad_LeftTriggerAxis, V > 0.35 ? 0.7 : 0.0); if (V > 0.5) { return; }
		Pause += Dt; Send(EKeys::Gamepad_RightX, FMath::Abs(Off) > 2.5 ? FMath::Clamp(Off * 0.03, -0.75, 0.75) + FMath::Sign(Off) * 0.18 + Tremble : 0.0);      // el titrer: kıpırdamayan çubuğu oyun aşınmış sayıp ortalar
		if (bPressed) { Press(false); bPressed = false; } if (Got & (1u << House)) { Send(EKeys::Gamepad_RightX, 0.0); Pause = 0.f; ++Leg; return; }
		if (Pause > 1.2f && FMath::Abs(Off) < 6.0) { UE_LOG(LogA9Round, Display, TEXT("[A9] DAGITIM surus: %s onunde, %.1f m, bakis farki %.1f"), A9Round::Homes[House].Who, FVector2D::Distance(Spot, A9Round::Homes[House].Aim), Off); Press(true); bPressed = true; Pause = -4.5f; }
		return;
	}
	// Takılan binici, gerçek oyuncu gibi, frene basıp iki adım geri gelir ve yeniden dener.
	static float Held = 0.f; Held = Held < 0.f ? Held + Dt : V < 0.25 ? Held + Dt : 0.f; if (Held > 4.f) { Held = -2.2f; UE_LOG(LogA9Round, Display, TEXT("[A9] DAGITIM surus: takildi, geri geliyor, %.1f %.1f"), Spot.X, Spot.Y); }
	if (Held < 0.f) { Send(EKeys::Gamepad_LeftX, 0.5 + Tremble); Send(EKeys::Gamepad_RightTriggerAxis, 0.0); Send(EKeys::Gamepad_LeftTriggerAxis, 0.8); return; }
	double Ahead = 1.8 + 0.8 * V; int32 k9 = Leg; FVector2D To = On; while (Ahead > 0.0) { const double Gap = FVector2D::Distance(To, P2(k9)); if (Gap >= Ahead) { To += (P2(k9) - To).GetSafeNormal() * Ahead; break; } Ahead -= Gap; To = P2(k9); if (k9 == N - 1 || Way[k9].House >= 0) { break; } ++k9; }
	const FVector2D T = (To - Spot).GetSafeNormal(); const double Turn = FMath::Atan2(Nose.X * T.Y - Nose.Y * T.X, FVector2D::DotProduct(Nose, T)); double Want = FMath::Abs(Turn) > 0.35 ? FMath::Min(Way[Leg].Fast, 2.0) : Way[Leg].Fast; if (Leg < N - 1 && Left_ < 12.0) { Want = FMath::Min(Want, FMath::Max(Way[Leg + 1].Fast, 1.8)); } if (House >= 0) { Want = FMath::Min(Want, 0.7 + 0.5 * Left_); }
	const double Stick = FMath::Clamp(Turn * 1.0, -0.9, 0.9); Send(EKeys::Gamepad_LeftX, FMath::Abs(Stick) > 0.01 ? Stick + Tremble : 0.0); Send(EKeys::Gamepad_RightTriggerAxis, FMath::Clamp((Want - V) * 0.5 + 0.2, 0.0, 1.0)); Send(EKeys::Gamepad_LeftTriggerAxis, V > Want + 0.8 ? 0.35 : 0.0);
}

void UA9PaperRound::Help()
{
	const int32 k = Next(); if (Stage != 2 || k < 0 || !Bike) { return; } const A9Round::FHome& H = A9Round::Homes[k];
	// Evin yoluna, 9 m ötesine konur ve eve bakar; atış oyuncununkidir.
	const FVector2D Out[] = { { 9.0, 0.0 }, { -9.0, 0.0 }, { 0.0, -9.0 }, { 0.0, -8.0 } }; const FVector2D P = H.Aim + Out[k]; const double Z = Floor(P.X, P.Y), Yaw = FMath::RadiansToDegrees(FMath::Atan2(-Out[k].Y, -Out[k].X));
	Bike->Put(FTransform(FRotator(0.0, Yaw, 0.0), FVector(P.X * 100.0, P.Y * 100.0, Z + 4.0))); Wait = 0.f; FTimerHandle Later; GetWorld()->GetTimerManager().SetTimer(Later, [this]() { Throw(); }, 0.7f, false);      // göz yeni yöne dönmeden atılan ilk gazete yardımsız gidiyordu (gz3)
}

FString UA9PaperRound::State() const { return FString::Printf(TEXT("DAGITIM asama %d, kalan %d, dagitilan %d, sundurmada %d, siradaki %d, %.0f sn"), Stage, Left, FMath::CountBits(Got), FMath::CountBits(Good), Next(), Rode); }

static FAutoConsoleCommandWithWorldAndArgs GA9Round(TEXT("a9.Dagitim"), TEXT("Gazeteci cocuk: a9.Dagitim basla | at | yap | surus | durum | bitir"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	UA9PaperRound* R = W ? W->GetSubsystem<UA9PaperRound>() : nullptr; if (!R) { UE_LOG(LogA9Round, Display, TEXT("[A9] DAGITIM bu haritada yok")); return; }
	if (A.Num()) { if (A[0] == TEXT("basla")) { R->Start(); } else if (A[0] == TEXT("at")) { R->Throw(); } else if (A[0] == TEXT("yap")) { R->Help(); } else if (A[0] == TEXT("surus")) { R->Pedal(); } else if (A[0] == TEXT("bitir")) { R->Stop(); } }
	UE_LOG(LogA9Round, Display, TEXT("[A9] %s"), *R->State());
}));
