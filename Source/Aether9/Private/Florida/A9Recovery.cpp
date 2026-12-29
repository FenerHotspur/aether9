// A9Recovery.cpp : bkz. A9Recovery.h. Konuşmalar Tools/a9_ak_ses.py, modeller Tools/a9_ak_mesh.py, saha Tools/a9_ak_kur.py.
#include "Florida/A9Recovery.h"
#include "Florida/A9Ready.h"
#include "Gamepad/A9Gamepad.h"
#include "Core/Aether9CVars.h"
#include "Florida/A9Bay.h"
#include "Language/A9Language.h"
#include "Florida/A9DockHut.h"
#include "Florida/A9Farmhouse.h"
#include "Florida/A9Garage.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Florida/A9SkyCrane.h"
#include "Florida/A9WindStation.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/OverlapResult.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Crane.h"
#include "Florida/A9Deer.h"
#include "Florida/A9Ears.h"
#include "Florida/A9FloridaCard.h"
#include "Florida/A9FloridaSave.h"
#include "Florida/A9HeavyTruck.h"
#include "Florida/A9Lowboy.h"
#include "Florida/A9Sky.h"
#include "Florida/A9PaperRound.h"
#include "Florida/A9Passer.h"
#include "Florida/A9TwoWheel.h"
#include "Florida/A9Walker.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundWave.h"
#include "UI/A9Subtitle.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Haul, Log, All);

namespace A9Haul
{
	const TCHAR* const Home = TEXT("/Game/Florida/AgirKurtarma/");
	/** Rıhtımdaki saha (YERLESIM_DEFTERI.csv): vinç batıdan doğuya, rıhtıma paralel; yük güneyde, dorse kuzeyde. Metre, derece. */
	const FVector2D CraneAt(-600.0, -1306.0), LoadAt(0.0, -1299.4), BedAt(0.0, -1312.5);      // x sahada ölçülür: yük ve dorsenin tablası vincin dönme ekseniyle aynı hizada, 6,5 m yarıçapta
	const double YardYaw = 180.0;
	/** Yol: rıhtım, batı yolu, geçit yolu (SR), A1A, üs yolu, kapı, beton saha. */
	const FVector2D Way[] = { { -620, -1312.5 }, { -676, -1310 }, { -704, -1294 }, { -728, -1282 }, { -848, -1279 }, { -865, -1262 }, { -865, -948 }, { -848, -930 }, { -700, -929 }, { -400, -931 }, { 60, -935 }, { 108, -932 }, { 140, -912 }, { 155, -880 }, { 158, -850 }, { 146, -770 }, { 160, -749.5 }, { 500, -745 }, { 740, -741.5 }, { 776, -739 }, { 784, -738.6 }, { 790, -740.4 }, { 795, -744 }, { 798.6, -749 }, { 800.2, -755 }, { 800.5, -762 }, { 800.5, -786 }, { 799.5, -792 }, { 796, -798 }, { 790.5, -802.8 }, { 784, -805.3 }, { 777, -806 }, { 715, -806 } };      // son dönüş rampanın kapısından geçer: tırın süpürdüğü alan kapının modeliyle ölçüldü, en dar yerde 1,1 m kalır
	const FVector2D Drop(745.0, -806.0);
	constexpr double Boil = 107.0, DeerAt = 1150.0;
	/** Zincirin dorsedeki kancası, dorse ekseninde cm; öteki ucu yükün gerçek kulağıdır (AA9Cargo::Lug): 0-1 arka, 2-3 ön. */
	const FVector Hooks[4] = { FVector(-716, -127, 101), FVector(-716, 127, 101), FVector(-196, -127, 101), FVector(-196, 127, 101) };
	UStaticMesh* Mesh(const TCHAR* N)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(Home) + N + TEXT(".") + N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Haul, Error, TEXT("[A9] EKSIK MODEL: %s"), N); }
		return M;
	}
	USoundBase* Sound(const FString& N)
	{
		for (const TCHAR* K : { TEXT("Ses/SW_AK_"), TEXT("Ses/SW_CK_") }) { if (USoundBase* S = LoadObject<USoundBase>(nullptr, *(FString(Home) + K + N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { return S; } }
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, *(FString(TEXT("/Game/Florida/Kamyonet/Ses/SW_MP_")) + N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { return S; }
		UE_LOG(LogA9Haul, Error, TEXT("[A9] EKSIK SES: %s"), *N); return nullptr;
	}
	/** Görevin bütün sözleri üç dilde: Content/Data/Language/agir_sozler.txt (sahip, 28 Aralık 18:58: her sahnede altyazı). */
	struct FWords { FString Who, Text[3]; };
	const TMap<FString, FWords>& Words()
	{
		static TMap<FString, FWords> T; static bool bRead = false; if (bRead) { return T; } bRead = true;
		TArray<FString> Rows; const FString P = FPaths::ProjectContentDir() / TEXT("Data/Language/agir_sozler.txt"); if (!FFileHelper::LoadFileToStringArray(Rows, *P)) { UE_LOG(LogA9Haul, Error, TEXT("[A9] EKSIK ALTYAZI dosyasi: %s"), *P); return T; }
		for (const FString& Row : Rows) { TArray<FString> C; if (Row.StartsWith(TEXT(";")) || Row.ParseIntoArray(C, TEXT("|"), false) < 5) { continue; } FWords& X = T.Add(C[0]); X.Who = C[1]; for (int32 k = 0; k < 3; ++k) { X.Text[k] = C[2 + k]; } }
		UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV altyazi: %d soz, uc dil"), T.Num()); return T;
	}
	/** Söz başlarken yazısı çıkar. Telsizden gelen sesin adı iki çizgi arasındadır; insanın kendi kendine konuşması çizgisizdir. */
	void Read(const UObject* C, const FString& Id, float Long)
	{
		const FWords* X = Words().Find(Id); if (!X) { UE_LOG(LogA9Haul, Error, TEXT("[A9] EKSIK ALTYAZI: %s"), *Id); return; }
		const int32 L = FMath::Clamp(A9Language::Subtitles(), 0, 2); const FString Name = X->Who == TEXT("Evi") ? FString(TEXT("Evi Alia")) : X->Who;
		const bool bAir = X->Who == TEXT("Ruth") || X->Who == TEXT("Gus") || Id == TEXT("DotIyi") || Id == TEXT("DotKotu") || Id == TEXT("HalGeldi") || Id == TEXT("RuthBurasiDort");
		UA9SubtitleSubsystem::Say(C, TEXT("gorev"), bAir ? A9Subs::EVoice::Radio : A9Subs::EVoice::Person, Name, X->Text[L].IsEmpty() ? X->Text[0] : X->Text[L], Long > 0.f ? Long : 1.2f + X->Text[L].Len() * 0.055f, Name);
	}
	void Hit(const UObject* C, const FString& N, const FVector& At, float V, float P = 1.f) { if (UA9Ears* E = UA9Ears::Get(C)) { if (USoundBase* S = Sound(N)) { E->Strike(S, At, V, P * FMath::FRandRange(0.97f, 1.03f)); } } }
	const TCHAR* const Names[] = { TEXT("kapali"), TEXT("vinc"), TEXT("zincir"), TEXT("yol"), TEXT("buhar"), TEXT("telsiz"), TEXT("ikinci sofor"), TEXT("yolu ac"), TEXT("aktarma"), TEXT("teslim"), TEXT("ruzgar"), TEXT("goklift"), TEXT("koni"), TEXT("atolye"), TEXT("bitti"), TEXT("sabah"), TEXT("ertesi sabah") };
	/** Koninin beşiği (YERLESIM_DEFTERI.csv): beyaz çizginin batısında, ağaçların arasında açılmış kum daire. Beşiğin oturma yüzü 60 cm. */
	const FVector Cradle(690.0, -772.0, 2.33); constexpr double Seat = 0.60;
}

// ---------------------------------------------------------------- elle tutulan yerler
AA9Handy::AA9Handy()
{
	PrimaryActorTick.bCanEverTick = false;
	Box = CreateDefaultSubobject<UBoxComponent>(TEXT("Yer")); RootComponent = Box; Box->SetMobility(EComponentMobility::Movable);
	Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly); Box->SetCollisionObjectType(ECC_WorldDynamic); Box->SetCollisionResponseToAllChannels(ECR_Ignore); Box->SetCollisionResponseToChannel(ECC_Visibility, ECR_Overlap); Box->SetHiddenInGame(true); Box->SetBoxExtent(FVector(20.0));
}
UStaticMeshComponent* AA9Handy::Wear(const TCHAR* Name)
{
	Shape = NewObject<UStaticMeshComponent>(this); Shape->SetMobility(EComponentMobility::Movable); Shape->SetStaticMesh(A9Haul::Mesh(Name)); Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision); Shape->SetupAttachment(Box); Shape->RegisterComponent(); return Shape;
}

AA9TieDown::AA9TieDown() { PrimaryActorTick.bCanEverTick = true; }
void AA9TieDown::Lay(AA9Lowboy* Bed_, const FVector& From, const FVector& To)
{
	A = From; B = To; AttachToComponent(Bed_->Skin, FAttachmentTransformRules::SnapToTargetNotIncludingScale); SetActorRelativeLocation(FMath::Lerp(A, B, 0.42)); Box->SetBoxExtent(FVector(34.0, 30.0, 34.0));
	Link = NewObject<UInstancedStaticMeshComponent>(this); Link->SetMobility(EComponentMobility::Movable); Link->SetStaticMesh(A9Haul::Mesh(TEXT("SM_AK_Bakla"))); Link->SetCollisionEnabled(ECollisionEnabled::NoCollision); Link->SetupAttachment(Box); Link->RegisterComponent();
	// Cırcırlı gergi: gövde vidaları çevirir, kol salınır, iki ucun kancası içeri çekilir (sahibin resmi, baglama_sahip/02).
	Lever = Wear(TEXT("SM_AK_GergiGovde"));
	auto Part = [this](const TCHAR* N) { UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(A9Haul::Mesh(N)); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(Box); C->RegisterComponent(); return C; };
	Arm = Part(TEXT("SM_AK_GergiKol")); Tip[0] = Part(TEXT("SM_AK_GergiUc")); Tip[1] = Part(TEXT("SM_AK_GergiUc")); Draw();
}
void AA9TieDown::Between(const FVector& From, const FVector& To, double Slack)
{
	if (!Link)
	{
		Link = NewObject<UInstancedStaticMeshComponent>(this); Link->SetMobility(EComponentMobility::Movable); Link->SetStaticMesh(A9Haul::Mesh(TEXT("SM_AK_Bakla"))); Link->SetCollisionEnabled(ECollisionEnabled::NoCollision); Link->SetupAttachment(Box); Link->RegisterComponent();
		Box->SetCollisionEnabled(ECollisionEnabled::NoCollision); bOn = true;
	}
	if (Loop >= 0.0 && A.Equals(From, 0.3) && B.Equals(To, 0.3) && FMath::Abs(Loop - Slack) < 0.3) { return; }
	A = From; B = To; Loop = FMath::Max(Slack, 0.0); FHitResult H; const FVector M = (A + B) * 0.5; Low = GetWorld()->LineTraceSingleByChannel(H, M, M - FVector(0, 0, 300.0), ECC_Visibility) ? H.ImpactPoint.Z + 3.0 : A.Z - 60.0;
	SetActorLocation(A); Draw();
}
void AA9TieDown::Take(AA9Walker* Who)
{
	if (Loop >= 0.0) { return; }
	const FVector At = GetActorLocation();
	if (!bOn) { bOn = true; Pull = 0.6f; A9Haul::Hit(this, TEXT("Zincir"), At, 0.9f, 0.9f); }
	else if (Pull < 4.5f) { Pull = bRust && Pull < 3.f ? Pull + 0.5f : FMath::Min(FMath::FloorToFloat(Pull) + 1.f, 5.f); Swing = 1.f; A9Haul::Hit(this, TEXT("ElFrenCek"), At, 0.75f, (bRust ? 0.58f : 0.72f) + 0.11f * Pull); if (bRust && Pull < 4.f) { A9Haul::Hit(this, TEXT("Gicir"), At, 0.55f, 0.62f + 0.05f * Pull); } if (Pull >= 4.f) { A9Haul::Hit(this, TEXT("Gicir"), At, 0.35f, 1.35f); } }
	else { A9Haul::Hit(this, TEXT("Tik"), At, 0.7f, 0.55f); }      // dolu diş: kol artık kıpırdamaz
	Shown = -1.f; UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV zincir %.1f dis"), Pull);
	if (Do) { Do(this); }
}
void AA9TieDown::Tick(float Dt)
{
	Super::Tick(Dt);
	if (Swing > 0.f) { Swing = FMath::Max(Swing - Dt * 1.5f, 0.f); Shown = -1.f; }
	if (Shown < 0.f) { Draw(); }
}
/** Zincir iki uç arasında sarkar: sarkma gerginlikle azalır. Takılı değilken dorsenin yanında yığılı durur. */
void AA9TieDown::Draw()
{
	Shown = Pull; if (!Link) { return; }
	const FVector O = Loop >= 0.0 ? A : FMath::Lerp(A, B, 0.42); const double Long = FVector::Dist(A, B), Pitch = 4.6; const int32 N = FMath::CeilToInt32(Long / Pitch);
	const double Sag = Loop >= 0.0 ? FMath::Min(FMath::Sqrt(0.375 * Long * Loop), FMath::Max(FMath::Min(A.Z, B.Z) - Low, 2.0)) : bOn ? FMath::Lerp(17.0, 0.4, FMath::Clamp(Pull / 4.0, 0.0, 1.0)) : 0.0; Link->ClearInstances();
	for (int32 i = 0; i < N; ++i)
	{
		const double t = (i + 0.5) / N; if (bOn && Lever && FMath::Abs(t - 0.42) * Long < 30.5) { continue; }      // gerginin yeri
		FVector P = FMath::Lerp(A, B, t); P.Z -= Sag * 4.0 * t * (1.0 - t); FVector D = B - A; D.Z -= Sag * 4.0 * (1.0 - 2.0 * t);
		if (!bOn) { const double w = i * 0.9; P = A + FVector(9.0 * FMath::Sin(w) * (1.0 - 0.3 * t), 7.0 * FMath::Cos(w * 1.31), 2.0 + 5.0 * t); D = FVector(FMath::Cos(w), -FMath::Sin(w * 1.31), 0.15); }
		Link->AddInstance(FTransform(FRotationMatrix::MakeFromXZ(D.GetSafeNormal(), i % 2 ? FVector::UpVector : FVector::RightVector).ToQuat(), P - O));
	}
	if (Lever && Arm && Tip[0] && Tip[1])
	{
		// Kol: çekiş vuruşunda (ilk yarı) dişliyi götürür, dönüşte mandal dişlerin üstünden atlar ve gövde yerinde kalır.
		const FVector C(0, 0, -Sag * 4.0 * 0.42 * 0.58); const FQuat Q = FRotationMatrix::MakeFromX((B - A).GetSafeNormal()).ToQuat(); const double Go = 1.0 - Swing, Hub = Swing > 0.f ? FMath::SmoothStep(0.0, 0.5, Go) : 1.0, Throw = Swing > 0.f ? FMath::SmoothStep(0.0, 0.5, Go) - FMath::SmoothStep(0.5, 1.0, Go) : 0.0;
		auto Roll = [&Q](double Deg) { return Q * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(Deg)); };
		Lever->SetRelativeLocationAndRotation(C, Roll((FMath::Max(Pull - 1.f, 0.f) + Hub) * 62.0)); Arm->SetRelativeLocationAndRotation(C, Roll(-14.0 + 62.0 * Throw));
		const double Out = 1.8 * (1.0 - FMath::Clamp((Pull - 0.6) / 4.4, 0.0, 1.0)); Tip[0]->SetRelativeLocationAndRotation(C + Q.GetForwardVector() * Out, Q); Tip[1]->SetRelativeLocationAndRotation(C - Q.GetForwardVector() * Out, Q * FQuat(FVector::UpVector, UE_PI));
		for (UStaticMeshComponent* K : { Lever.Get(), Arm.Get(), Tip[0].Get(), Tip[1].Get() }) { K->SetVisibility(bOn); }
	}
}

// ---------------------------------------------------------------- görev
UA9Recovery* UA9Recovery::Get(const UObject* C) { const UWorld* W = C ? C->GetWorld() : nullptr; return W ? W->GetSubsystem<UA9Recovery>() : nullptr; }
bool UA9Recovery::ShouldCreateSubsystem(UObject* Outer) const { const UWorld* W = Cast<UWorld>(Outer); return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld() && W->GetOutermost()->GetName().Contains(TEXT("L_A9_Florida_3km")); }
TStatId UA9Recovery::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9Recovery, STATGROUP_Tickables); }

double UA9Recovery::Ground(double X, double Y, const AActor* Skip) const
{
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Gorev), false); if (Skip) { Q.AddIgnoredActor(Skip); } for (const AActor* A : TArray<const AActor*>{ Crane, Load, Bed, One, Two }) { if (A) { Q.AddIgnoredActor(A); } }
	return GetWorld()->LineTraceSingleByChannel(H, FVector(X * 100.0, Y * 100.0, 1400.0), FVector(X * 100.0, Y * 100.0, -300.0), ECC_Visibility, Q) ? H.ImpactPoint.Z : -1.0e6;
}
double UA9Recovery::Along(const FVector& P, double* Off) const
{
	const FVector2D Q = FVector2D(P) * 0.01; double Best = 1e9, At = 0.0, S = 0.0;
	for (int32 i = 0; i + 1 < UE_ARRAY_COUNT(A9Haul::Way); ++i) { const FVector2D A = A9Haul::Way[i], D = A9Haul::Way[i + 1] - A; const double L = D.Size(), t = FMath::Clamp(FVector2D::DotProduct(Q - A, D) / (L * L), 0.0, 1.0), F = (A + D * t - Q).Size(); if (F < Best) { Best = F; At = S + L * t; } S += L; }
	if (Off) { *Off = Best; } return At;
}
FVector UA9Recovery::Point(double Want, double* Yaw) const
{
	double S = 0.0;
	for (int32 i = 0; i + 1 < UE_ARRAY_COUNT(A9Haul::Way); ++i) { const FVector2D A = A9Haul::Way[i], D = A9Haul::Way[i + 1] - A; const double L = D.Size(); if (Want <= S + L || i + 2 == UE_ARRAY_COUNT(A9Haul::Way)) { const FVector2D P = A + D * FMath::Clamp((Want - S) / L, 0.0, 1.0); if (Yaw) { *Yaw = FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); } return FVector(P * 100.0, 0.0); } S += L; }
	return FVector::ZeroVector;
}

bool UA9Recovery::Talking() const { return Voice && Voice->IsPlaying(); }
USoundBase* UA9Recovery::Clip(const FString& Id) { return A9Haul::Sound(TEXT("Soz_") + Id); }
void UA9Recovery::Caption(const UObject* Context, const FString& Id, float Long) { A9Haul::Read(Context, Id, Long); }
void UA9Recovery::Say(const TCHAR* Id, const FVector* From)
{
	Line.Add(Id); if (Line.Num() > 5) { Line.RemoveAt(0); }
	UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV soz sirada: %s"), Id);
}
/** Oyuncu uzun süre işi bulamazsa telsizdeki insan bir kez hatırlatır; ekrana yazı çıkmaz. */
void UA9Recovery::Hint(float Dt, float After, const TCHAR* Id)
{
	// Açık dünya: işin başından ayrılan oyuncuya kimse söylenmez; döndüğünde süre baştan sayılır.
	if (Step != EA9Haul::Dawn) { const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0); if (Me && FVector::Dist2D(Me->GetActorLocation(), Waits()) > 9000.0) { HintIn = FMath::Min(HintIn, 0.f); return; } }
	HintIn += Dt; if (HintIn > After && !Talking()) { HintIn = -40.f; Say(Id); }
}

AA9Walker* UA9Recovery::Person(bool bOut)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC) { return nullptr; }
	if (AA9Car* C = Cast<AA9Car>(PC->GetPawn()); C && bOut) { if (!C->Leave()) { return nullptr; } }
	AA9Walker* W = Cast<AA9Walker>(PC->GetPawn()); if (W && bOut && W->Resting()) { W->Stir(); }      // yataktan ya da koltuktan başka yere geçen beden orada oturur kalmaz
	return W;
}
void UA9Recovery::Stand(const FVector& M, double Yaw, double Pitch)
{
	AA9Walker* W = Person(true); if (!W) { return; }
	W->SetActorLocation(M + FVector(0, 0, 95.0), false, nullptr, ETeleportType::TeleportPhysics); W->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { PC->SetControlRotation(FRotator(Pitch, Yaw, 0.0)); if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); } }
}
void UA9Recovery::Sit(AA9Car* Car)
{
	AA9Walker* W = Person(true); if (!W || !Car) { return; }
	W->SetActorLocation(Car->GetActorLocation() + FVector(0, 0, 250.0), false, nullptr, ETeleportType::TeleportPhysics);
	Car->Arrive(W, Car->Skin->GetComponentLocation(), FRotator(0.0, Car->GetActorRotation().Yaw, 0.0), 0.0);
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
}
AA9Handy* UA9Recovery::Spot(AActor* On, const FVector& At, const FVector& Half, TFunction<void(AA9Handy*)> Fn)
{
	AA9Handy* H = GetWorld()->SpawnActor<AA9Handy>(); H->Box->SetBoxExtent(Half); H->Do = MoveTemp(Fn);
	if (AA9Car* C = Cast<AA9Car>(On)) { H->AttachToComponent(C->Skin, FAttachmentTransformRules::SnapToTargetNotIncludingScale); H->SetActorRelativeLocation(At); } else { H->SetActorLocation(At); }
	return H;
}

void UA9Recovery::Start(EA9Haul First, double Hour)
{
	End(); Step = First; Sub = 0; In = 0.f; bSet = false; HintIn = 0.f; Knock = Farthest = Tight = Shaken = Bump = 0.0; Cool = 0.f; bSaved = false; bClamp = bPuddle = bLocked = bGloves = false; Rode = 0.f; RideAt = 0; bSlept = false; Calls = 0; Began = FPlatformTime::Seconds();
	if (AA9Sky* S = AA9Sky::Get(GetWorld())) { S->Year = 1969; S->Month = 7; S->Day = 14; S->Hour = Hour; S->Pass(0.0); }      // sabahın ilk işi: güneş yeni doğmuş
	UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV basladi: Agir Kurtarma, %s"), A9Haul::Names[static_cast<int32>(First)]);
}
static TAutoConsoleVariable<int32> CVarEarlMotor(TEXT("a9.EarlMotor"), 1, TEXT("1: Earl limana motosikletle iner (sahip, 29 Aralik 01:46); 0: bisikletle"));
static TAutoConsoleVariable<int32> CVarBoy(TEXT("a9.Gazeteci"), 1, TEXT("1: Agir Kurtarma safakta gazeteci cocukla acilir; 0: Earl'un yatagindan"));
void UA9Recovery::Begin(bool bFromBoy)
{
	if (!bFromBoy && CVarBoy.GetValueOnGameThread() > 0) { if (UA9PaperRound* Boy = UA9PaperRound::Get(this); Boy && Boy->Start()) { End(); return; } }
	const AA9Farmhouse* H = AA9Farmhouse::Get(GetWorld()); if (!H) { BeginCrane(); return; }
	Start(EA9Haul::Dawn, 6.62); if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(1.f, 1.f, 0.1f, FLinearColor::Black, true, true); }      // uyanana kadar göz kapalıdır
	if (AA9Walker* W = Person(true)) { W->GetCharacterMovement()->DisableMovement(); W->SetActorLocation(H->Bedside() + FVector(0, 0, 200.0), false, nullptr, ETeleportType::TeleportPhysics); }
}
void UA9Recovery::BeginCrane()
{
	Start(EA9Haul::Lift, 6.7); if (AA9Walker* W = Person(true)) { W->GetCharacterMovement()->DisableMovement(); W->SetActorLocation(FVector(A9Haul::CraneAt * 100.0, 900.0), false, nullptr, ETeleportType::TeleportPhysics); }
}
/** Rıhtımdaki saha: vinç, yük, çekici, dorse. Earl yoldayken kurulur; o vardığında hepsi yerinde durur. */
bool UA9Recovery::Site()
{
	const double Z = Ground(A9Haul::CraneAt.X, A9Haul::CraneAt.Y); if (Z < -9.0e5) { return false; }
	const FRotator F(0.0, A9Haul::YardYaw, 0.0); FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; UWorld* W = GetWorld();
	Crane = W->SpawnActor<AA9Crane>(FVector(A9Haul::CraneAt * 100.0, Z + 130.0), F, P);
	// Dönme ekseni ve tablanın yeri modellerin kendisinden okunur: elle yazılan sayı dorseyi 13 m uzağa koymuştu (28 Aralık 15:12, sahip gördü).
	const double Ax = Crane->Axis().X * 0.01, Fwd = F.RotateVector(FVector::ForwardVector).X;
	Load = W->SpawnActor<AA9Cargo>(FVector(Ax * 100.0, A9Haul::LoadAt.Y * 100.0, Ground(Ax, A9Haul::LoadAt.Y) + 205.0), F, P);
	const double Tx = Ax + Fwd * 8.0; One = W->SpawnActor<AA9HeavyTruck>(FVector(Tx * 100.0, A9Haul::BedAt.Y * 100.0, Ground(Tx, A9Haul::BedAt.Y) + 125.0), F, P);
	const double PinX = Ax + Fwd * 4.22; One->SetActorLocation(One->GetActorLocation() + FVector(PinX * 100.0 - One->Plate().X, 0.0, 0.0), false, nullptr, ETeleportType::ResetPhysics);      // tablanın ortası pimin 4,22 m gerisinde
	const double Bx = PinX - Fwd * 9.0;      // 3 m geride durur, araçlar oturunca pime çekilir; yerinde doğarsa pim 14 cm alçakta kilitleniyordu
	Bed = W->SpawnActor<AA9Lowboy>(FVector(Bx * 100.0, A9Haul::BedAt.Y * 100.0, Ground(Bx, A9Haul::BedAt.Y) + 90.0), F, P);
	UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV saha: eksen %.2f, yuk %.2f, pim %.2f, cekici %.2f"), Ax, Load->GetActorLocation().X * 0.01, PinX, One->GetActorLocation().X * 0.01);
	bSet = true; return true;
}

namespace A9Dawn
{
	/** Bisikletin yolu, metre: çiftliğin yolu, bağlantı yolu, kuzeye inen yol, sahil yolu, rıhtım. Hep sağ şerit; şeridin yeri yolun kendi modelinden ölçüldü (orta çizgi: y -930,65; x -352,25; y -1282). */
	const FVector2D Way[] = { { -563, -809 }, { -563, -815 }, { -563, -925.4 }, { -556, -928.6 }, { -360, -928.6 }, { -352.4, -930.6 }, { -350.4, -938 }, { -350.4, -1272 }, { -352.0, -1281.0 }, { -358, -1284.2 }, { -561, -1284.2 }, { -568, -1290 }, { -570, -1298 } };
	const FVector Rack(-570.0, -1299.6, 0.0);
	struct FLine { uint32 Bit; const TCHAR* Id; };
	const FLine Lines[] = { { AA9Farmhouse::Woke, TEXT("EarlSaat") }, { AA9Farmhouse::Coffee, TEXT("EarlKahve") }, { AA9Farmhouse::Pumped, TEXT("EarlTulumba") }, { AA9Farmhouse::Fed, TEXT("EarlTavuk") }, { AA9Farmhouse::Watered, TEXT("EarlBostan") }, { AA9Farmhouse::Read, TEXT("EarlGazete") } };
}

bool UA9Recovery::EddieAt(FVector& At, double& Yaw, bool& bSit) const
{
	if (!One || Step < EA9Haul::Second || Step > EA9Haul::Home) { return false; }      // öncesinde Eddie oyuncunun kendisidir
	const FTransform T(FRotator(0.0, One->GetActorRotation().Yaw, 0.0), One->Skin->GetComponentLocation()); 
	// Çekilirken direksiyondadır. Kamyon durunca hemen atlamaz: dört saniye kıpırdamadan durmalıdır; yoksa her sarsıntıda bir inip bir biniyordu (sahip, 29 Aralık 11:16).
	const double Now = GetWorld()->GetTimeSeconds(); if (FMath::Abs(One->Pace()) > 0.05) { Rolled = Now; } bSit = Step >= EA9Haul::Clear && Now - Rolled < 4.0;
	At = T.TransformPosition(bSit ? FVector(-172.0, -42.0, 158.0) : FVector(40.0, -205.0, 30.0)); Yaw = T.Rotator().Yaw + (bSit ? 0.0 : 28.0); return true;
}

FVector UA9Recovery::Waits() const
{
	const AActor* A = nullptr;
	switch (Step)
	{
	case EA9Haul::Dawn: if (Sub >= 1) { return A9Dawn::Rack * 100.0; } A = AA9Farmhouse::Get(GetWorld()); break;
	case EA9Haul::Lift: A = Crane; break;
	case EA9Haul::Tie: case EA9Haul::Road: case EA9Haul::Steam: case EA9Haul::Call: A = One; break;
	case EA9Haul::Second: case EA9Haul::Home: A = Two; break;
	case EA9Haul::Clear: case EA9Haul::Hitch: A = Bed; break;
	case EA9Haul::Wind: A = Post; if (!A) { return FVector(70600.0, -75400.0, 0.0); } break;
	case EA9Haul::Sky: case EA9Haul::Cone: A = Bird; break;
	case EA9Haul::Bay: A = AA9Bay::Get(GetWorld()); break;
	default: break;
	}
	return A ? A->GetActorLocation() : FVector::ZeroVector;
}

void UA9Recovery::Dawn_(float Dt)
{
	AA9Farmhouse* H = AA9Farmhouse::Get(GetWorld()); APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0); if (!H || !Me) { BeginCrane(); return; }
	if (Sub == 0)
	{
		const FVector B = H->BikeAt().GetLocation() * 0.01; const double Z = Ground(B.X, B.Y); if (In < 1.f || Z < -9.0e5) { return; }
		if (!Bike) { FTransform T = H->BikeAt(); T.SetLocation(FVector(B.X * 100.0, B.Y * 100.0, Z + 4.0)); Bike = GetWorld()->SpawnActorDeferred<AA9TwoWheel>(AA9TwoWheel::StaticClass(), T, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn); if (Bike) { Bike->bMotor = CVarEarlMotor.GetValueOnGameThread() > 0; UGameplayStatics::FinishSpawningActor(Bike, T); } }
		FVector Foot, Head; H->Morning(Foot, Head, Me); Stand(Foot, H->BedYaw(), -14.0); if (AA9Walker* W = Person(true)) { W->Wake(Head, static_cast<float>(H->GetActorRotation().Yaw + 90.0), 34.f); } H->Ring(true); Card(TEXT("Earl"), TEXT("A SMALL FARM, PORT HALCYON    14 JULY 1969"), TEXT("Get up. The crane on the quay needs you at eight. The tomatoes need you now.")); Sub = 1; In = 0.f; HintIn = 0.f; Told = 0; return;
	}
	for (int32 k = 0; k < UE_ARRAY_COUNT(A9Dawn::Lines); ++k) { if ((H->Did() & A9Dawn::Lines[k].Bit) && !(Told & (1 << k))) { Told |= 1 << k; Say(A9Dawn::Lines[k].Id); HintIn = 0.f; } }      // söz işten sonra gelir, işi istemez
	const bool bOn = Bike && Me == Bike; const FVector At = Me->GetActorLocation() * 0.01; const double Far = FVector2D::Distance(FVector2D(At), FVector2D(A9Dawn::Rack));
	if (!bSet && Far < 520.0) { Site(); }
	if (bOn) { Rode += Dt; }
	if (Sub == 1) { if (bOn || Far < 330.0) { Sub = 2; In = 0.f; UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV sabah: bisiklette, isler %u"), H->Did()); } else { Hint(Dt, 170.f, Bike && Bike->bMotor ? TEXT("EarlMotor") : TEXT("EarlBisiklet")); } return; }
	if (Sub == 2)
	{
		// Yoldan geçenler: gece balığından dönen komşu (sahilden eve, kamyonetle) ve fidelikten portakal almaya giden minibüs. İkisi de kendi evinin ağzında durur ve orada kalır.
		if (Rode > 22.f && !(Told & 1024)) { Told |= 1024; if (AA9Passer* P = GetWorld()->SpawnActor<AA9Passer>()) { P->Go(3, { { -470.0, -1280.4 }, { -362.0, -1280.4 }, { -353.8, -1273.0 }, { -353.8, -940.0 }, { -360.0, -932.5 }, { -468.0, -932.5 }, { -477.0, -927.0 }, { -477.6, -911.0 } }, 52.0); } }
		if (Far < 330.0 && !(Told & 2048)) { Told |= 2048; if (AA9Passer* P = GetWorld()->SpawnActor<AA9Passer>()) { P->Go(0, { { -580.0, -1280.4 }, { -362.0, -1280.4 }, { -353.8, -1273.0 }, { -353.8, -1062.0 }, { -348.0, -1053.0 }, { -334.0, -1052.0 } }, 46.0); } }
		if (Far < 400.0 && !(Told & 256)) { Told |= 256; Say(TEXT("EarlYol")); }
		if (bOn || Far > 70.0) { return; }
		// Bisikletten indi: kilit kadronun yanındadır. Kilitlemeden de gidebilir; o zaman kendi kendine söylenir.
		Say(TEXT("EarlPark")); UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV sabah: rihtimda, bisiklet %.0f sn surdu"), Rode);
		if (Bike && FVector::Dist2D(Me->GetActorLocation(), Bike->GetActorLocation()) < 9000.0) { AA9Handy* K = Spot(nullptr, Bike->GetActorLocation() + FVector(0, 0, 55.0) - Bike->GetActorForwardVector() * 40.0, FVector(22.0), [this](AA9Handy* A) { A9Haul::Hit(A, TEXT("CvKilit_") + FString::FromInt(FMath::RandRange(1, 3)), A->GetActorLocation(), 0.8f); bLocked = !bLocked; UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV sabah: bisiklet %s"), bLocked ? TEXT("kilitli") : TEXT("acik")); }); Knob.Add(K); }
		Sub = 3; In = 0.f; HintIn = 0.f; return;
	}
	if (Sub == 3)
	{
		if (bOn) { Sub = 2; return; } if (!bSet || !Crane) { return; }
		if (!(Told & 4096)) { Told |= 4096; const FVector C = Crane->GetActorLocation() + FVector(-160.0, 330.0, 0.0); const double Z = Ground(C.X * 0.01, C.Y * 0.01); AA9Handy* K = Spot(nullptr, FVector(C.X, C.Y, (Z < -9.0e5 ? C.Z : Z) + 110.0), FVector(80.0, 70.0, 110.0), [this](AA9Handy* A) { const AA9DockHut* Hut = AA9DockHut::Get(GetWorld()); if (!bGloves && Hut && !(Hut->Did() & AA9DockHut::Gloved)) { if (!Talking()) { Say(TEXT("EarlVinc")); } return; } if (!bGloves) { bGloves = true; if (!Hut) { A9Haul::Hit(A, TEXT("CvKumas_") + FString::FromInt(FMath::RandRange(1, 3)), A->GetActorLocation(), 0.8f); Say(TEXT("EarlVinc")); return; } } A9Haul::Hit(A, TEXT("CvBot_") + FString::FromInt(FMath::RandRange(1, 3)), A->GetActorLocation(), 0.8f); Sub = 4; In = 0.f; }); Knob.Add(K); }
		if (const double Apart = Bike ? FVector::Dist2D(Me->GetActorLocation(), Bike->GetActorLocation()) : 0.0; !bLocked && !(Told & 512) && Apart > 1100.0 && Apart < 9000.0) { Told |= 512; Say(TEXT("EarlKilit")); } return;
	}
	if (Sub == 4 && In > 0.5f && !Talking()) { for (AA9Handy* A : Knob) { if (IsValid(A)) { A->Destroy(); } } Knob.Reset(); if (AA9Walker* W = Person(true)) { W->GetCharacterMovement()->DisableMovement(); } Go(EA9Haul::Lift); }
}

/** Sınama oyuncusu: bisikleti yolun noktalarından gerçek kumanda girdisiyle geçirir. Varınca true. */
bool UA9Recovery::Ride(float Dt)
{
	if (!Bike) { return true; } const FVector2D At = FVector2D(Bike->GetActorLocation()) * 0.01, Nose = FVector2D(Bike->GetActorForwardVector()).GetSafeNormal(); const double V = Bike->GetVelocity().Size2D() * 0.01; const int32 N = UE_ARRAY_COUNT(A9Dawn::Way);
	// Çizgiyi izler: bulunduğu parçanın üstünde, birkaç metre ilerisine bakar. Noktadan noktaya gidince yoldan çıkıp komşunun verandasına giriyordu (28 Aralık 20:52).
	auto Along = [&At](int32 k, double& T9) { const FVector2D A = A9Dawn::Way[k - 1], S = A9Dawn::Way[k] - A; T9 = FVector2D::DotProduct(At - A, S) / FMath::Max(S.SizeSquared(), 0.01); return A + S * FMath::Clamp(T9, 0.0, 1.0); };
	RideAt = FMath::Max(RideAt, 1); double T9 = 0.0; FVector2D On = Along(RideAt, T9); while (RideAt < N - 1 && T9 >= 1.0) { ++RideAt; On = Along(RideAt, T9); }
	double Ahead = 3.0 + 0.9 * V; int32 k9 = RideAt; FVector2D To = On; while (Ahead > 0.0) { const double Gap = FVector2D::Distance(To, A9Dawn::Way[k9]); if (Gap >= Ahead) { To += (A9Dawn::Way[k9] - To).GetSafeNormal() * Ahead; break; } Ahead -= Gap; To = A9Dawn::Way[k9]; if (k9 == N - 1) { break; } ++k9; }
	const FVector2D T = (To - At).GetSafeNormal(); const double Left = FVector2D::Distance(At, A9Dawn::Way[RideAt]), Turn = FMath::Atan2(Nose.X * T.Y - Nose.Y * T.X, FVector2D::DotProduct(Nose, T));
	if ((RideLog -= Dt) < 0.f) { RideLog = 8.f; UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV bisiklet yeri %.1f %.1f, parca %d, yoldan sapma %.2f m, hiz %.1f, vurus %d"), At.X, At.Y, RideAt, FVector2D::Distance(At, On), V, Bike->Knocks); }
	const bool bLast = RideAt == N - 1; double Want = FMath::Abs(Turn) > 0.35 ? 2.6 : 6.2; if (bLast) { Want = FMath::Min(Want, FMath::Sqrt(2.0 * 0.6 * FMath::Max(Left - 1.5, 0.0))); } else if (Left < 14.0) { Want = FMath::Min(Want, 3.4); }
	const bool bStop = bLast && Left < 3.0; Hands(FMath::Clamp(Turn * 0.9, -0.8, 0.8), bStop ? 0.0 : FMath::Clamp((Want - V) * 0.5 + 0.2, 0.0, 1.0), bStop ? 0.8 : V > Want + 0.8 ? 0.35 : 0.0, true); return bStop && V < 0.5;
}

void UA9Recovery::End()
{
	for (AActor* A : TArray<AActor*>{ Crane, Load, Bed, One, Two, Hose, TowEye, TowLine, Shell, Bird, Gaze, Post }) { if (IsValid(A)) { A->Destroy(); } }
	for (AA9TieDown* A : Chain) { if (IsValid(A)) { A->Destroy(); } } for (AA9Handy* A : Wedge) { if (IsValid(A)) { A->Destroy(); } }
	for (UStaticMeshComponent* C : Puff) { if (IsValid(C)) { C->DestroyComponent(); } }
	for (TObjectPtr<UAudioComponent>& C : Tune_) { if (C) { C->Stop(); C = nullptr; } } TuneAt = -1.0; Song = 0; Heard = 0; Hush = 1.f; bEnding = false; for (TObjectPtr<AA9Deer>* D : { &Doe, &Fawn }) { if (IsValid(D->Get())) { (*D)->Destroy(); } *D = nullptr; } TuneGain[0] = TuneGain[1] = TuneTo[0] = TuneTo[1] = 0.f;
	bTow = false; if (Drops) { Drops->ClearInstances(); } Spot4.Reset(); SpotN.Reset(); DropAt = 0; if (Hiss) { Hiss->Stop(); } if (Voice) { Voice->Stop(); }
	for (AA9Handy* A : Knob) { if (IsValid(A)) { A->Destroy(); } } Knob.Reset(); Post = nullptr; Bird = nullptr; Shell = nullptr; Gaze = nullptr; Crane = nullptr; Load = nullptr; Bed = nullptr; One = Two = nullptr; Hose = TowEye = nullptr; TowLine = nullptr; Voice = Hiss = nullptr; Chain.Reset(); Wedge.Reset(); Puff.Reset(); PuffAge.Reset(); Line.Reset(); Step = Waking = EA9Haul::Off; CutIn = -1.f;
}
void UA9Recovery::Go(EA9Haul To)
{
	UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV %s -> %s, %.0f sn"), A9Haul::Names[static_cast<int32>(Step)], A9Haul::Names[static_cast<int32>(To)], In);
	Step = To; In = 0.f; Sub = 0; HintIn = 0.f; KeepIn = 3.f;
}

/** Dört zincir ve üst su hortumunun kelepçesi. */
void UA9Recovery::Chains()
{
	for (int32 i = 0; i < 4; ++i) { AA9TieDown* C = GetWorld()->SpawnActor<AA9TieDown>(); C->Lay(Bed, A9Haul::Hooks[i], Bed->Skin->GetComponentTransform().InverseTransformPosition(Load->GetActorTransform().TransformPosition(Load->Lug[i] - FVector(0, 0, 200.0)))); C->bRust = i == 2; Chain.Add(C); }      // dört zincirden biri paslıdır: iki kat çekiş ister, inler (sahibin raporu, 28 Aralık)
	Hose = Spot(One, FVector(38.0, 34.0, 118.0), FVector(20.0), nullptr); Hose->Wear(TEXT("SM_AK_Kelepce"));
	Hose->Do = [this](AA9Handy* H) { if (H->Count < 3) { ++H->Count; A9Haul::Hit(H, TEXT("Gicir"), H->GetActorLocation(), 0.5f, 1.2f + 0.12f * H->Count); H->Shape->AddLocalRotation(FRotator(0, 0, 60)); if (H->Count == 3) { bClamp = true; UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV kelepce sikildi")); } } else { A9Haul::Hit(H, TEXT("Tik"), H->GetActorLocation(), 0.5f, 0.7f); } };
}

void UA9Recovery::Remember(UA9FloridaSave& B) const
{
	B.Parts.Add(TEXT("Gorev/Agir"), static_cast<int32>(Step)); if (Step == EA9Haul::Off) { return; }
	auto N = [&B](const TCHAR* K, double V) { B.Parts.Add(FString(TEXT("Gorev/Agir/")) + K, FMath::RoundToInt32(V)); };
	N(TEXT("Degis"), Knock * 100.0); N(TEXT("Zincir"), Tight * 10.0); N(TEXT("Sarsinti"), Shaken * 100.0); N(TEXT("Fren"), Bump * 100.0); N(TEXT("Kurtuldu"), bSaved); N(TEXT("Kelepce"), bClamp); N(TEXT("Yol"), Farthest); N(TEXT("Uyudu"), bSlept);
	if (One) { N(TEXT("Su"), One->WaterC()); }
	if (Bed) { N(TEXT("Bagli"), Bed->Tractor() == One ? 1 : Bed->Tractor() == Two && Two ? 2 : 0); N(TEXT("Hortum"), Bed->Hosed()); N(TEXT("Ayak"), Bed->LegsDown()); }
	for (int32 i = 0; i < Chain.Num(); ++i) { N(*FString::Printf(TEXT("Dis%d"), i), Chain[i]->Pull * 10.f); }
	auto At = [&B](const TCHAR* K, const AActor* A) { if (A) { B.Cars.Add(FString(TEXT("Gorev/")) + K, A->GetActorTransform()); } }; At(TEXT("Bir"), One); At(TEXT("Iki"), Two); At(TEXT("Dorse"), Bed); At(TEXT("Yuk"), Load);
	if (Running()) { B.Driving.Reset(); }      // görevin araçları haritada doğmaz: oyuncuyu koltuğa görev kendisi oturtur
}
bool UA9Recovery::Resume(const UA9FloridaSave& B)
{
	const int32* S = B.Parts.Find(TEXT("Gorev/Agir")); if (!S || *S <= 0) { return false; }
	if (*S == static_cast<int32>(EA9Haul::Next)) { End(); bSlept = false; Step = EA9Haul::Next; In = 0.f; Sub = 0; Calls = 0; return true; }      // sabah baştan: kendi yatağında uyanır
	if (*S == static_cast<int32>(EA9Haul::Dawn)) { Begin(); return true; }      // sabah kısadır: baştan uyanır
	const EA9Haul To = static_cast<EA9Haul>(FMath::Min(*S, static_cast<int32>(EA9Haul::Done))); End();
	if (To == EA9Haul::Done) { const int32* Z = B.Parts.Find(TEXT("Gorev/Agir/Uyudu")); bSlept = !Z || *Z > 0; Step = To; In = 0.f; return true; }      // eski kayıtta bu satır yoktur: oyuncu yerinden alınmaz
	if (To == EA9Haul::Lift || !B.Cars.Contains(TEXT("Gorev/Bir")) || !B.Cars.Contains(TEXT("Gorev/Dorse")) || !B.Cars.Contains(TEXT("Gorev/Yuk"))) { BeginCrane(); return true; }
	Line.Reset(); WasAt = B.Cars; WasIs = B.Parts; Waking = To == EA9Haul::Call ? EA9Haul::Steam : To == EA9Haul::Cone ? EA9Haul::Sky : To; Step = Waking; In = 0.f; Sub = 0; bSet = false; HintIn = 0.f; Cool = 0.f; Began = FPlatformTime::Seconds();
	auto N = [this](const TCHAR* K) { const int32* V = WasIs.Find(FString(TEXT("Gorev/Agir/")) + K); return V ? *V : 0; };
	Knock = N(TEXT("Degis")) * 0.01; Tight = N(TEXT("Zincir")) * 0.1; Shaken = N(TEXT("Sarsinti")) * 0.01; Bump = N(TEXT("Fren")) * 0.01; bSaved = N(TEXT("Kurtuldu")) > 0; bClamp = N(TEXT("Kelepce")) > 0; Farthest = N(TEXT("Yol"));
	if (AA9Walker* W = Person(true)) { W->GetCharacterMovement()->DisableMovement(); W->SetActorLocation(WasAt[TEXT("Gorev/Bir")].GetLocation() + FVector(0, 0, 700.0), false, nullptr, ETeleportType::TeleportPhysics); }
	UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV kayittan: %s"), A9Haul::Names[static_cast<int32>(Waking)]); return true;
}
/** Kayıttan uyanış: cisimler yerine konur, bağlanır, sonra oyuncu o bölümün insanı olur. */
void UA9Recovery::Wake()
{
	auto N = [this](const TCHAR* K) { const int32* V = WasIs.Find(FString(TEXT("Gorev/Agir/")) + K); return V ? *V : 0; };
	auto Put = [this](const TCHAR* K) { const FTransform* T = WasAt.Find(FString(TEXT("Gorev/")) + K); return T ? *T : FTransform::Identity; };
	const bool bTwo = Waking >= EA9Haul::Second && WasAt.Contains(TEXT("Gorev/Iki"));
	if (!bSet)
	{
		const FTransform A = Put(TEXT("Bir")); if (Ground(A.GetLocation().X * 0.01, A.GetLocation().Y * 0.01) < -9.0e5) { return; }
		FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; UWorld* W = GetWorld(); const FVector Up(0, 0, 6.0);
		One = W->SpawnActor<AA9HeavyTruck>(A.GetLocation() + Up, A.Rotator(), P); Bed = W->SpawnActor<AA9Lowboy>(Put(TEXT("Dorse")).GetLocation() + Up, Put(TEXT("Dorse")).Rotator(), P); if (bTwo) { Two = W->SpawnActor<AA9HeavyTruck>(Put(TEXT("Iki")).GetLocation() + Up, Put(TEXT("Iki")).Rotator(), P); }
		Load = W->SpawnActor<AA9Cargo>(Put(TEXT("Yuk")).GetLocation() + Up, Put(TEXT("Yuk")).Rotator(), P); Load->Knock = Knock; Load->Bed = Bed; Load->AttachToComponent(Bed->Skin, FAttachmentTransformRules::KeepWorldTransform); Load->SetActorEnableCollision(false);
		bSet = true; In = 0.f; return;
	}
	if (In < 1.2f) { return; }
	const FVector At = Bed->Skin->GetComponentTransform().InverseTransformPosition(Load->GetActorLocation()); Bed->Carry(Load->Kg, At + FVector(0, 0, Load->MassUp - 200.0));
	const int32 On = N(TEXT("Bagli")); if (On == 1) { Bed->Couple(One); } else if (On == 2 && Two) { Bed->Couple(Two); }
	if (Bed->Coupled()) { if (N(TEXT("Hortum")) && !Bed->Hosed()) { Bed->Work(TEXT("hortum")); } if (!N(TEXT("Ayak")) && Bed->LegsDown()) { Bed->Work(TEXT("ayak")); } }
	Chains(); for (int32 i = 0; i < Chain.Num(); ++i) { Chain[i]->Pull = N(*FString::Printf(TEXT("Dis%d"), i)) * 0.1f; Chain[i]->bOn = Chain[i]->Pull > 0.f; Chain[i]->Slacken(0.f); } if (bClamp) { Hose->Count = 3; }
	One->Warmed(Waking > EA9Haul::Road ? FMath::Min(N(TEXT("Su")), 96) : N(TEXT("Su"))); if (Waking > EA9Haul::Road && !bSaved) { One->Seize(true); } if (Two) { Two->Warmed(80.0); }
	const EA9Haul To = Waking; Waking = EA9Haul::Off; Step = To; In = 0.f; HintIn = 0.f; Sub = 1;
	auto Foot = [this](AA9HeavyTruck* T) { const FVector P = T->Skin->GetComponentTransform().TransformPosition(FVector(-60.0, -260.0, 0.0)); Stand(FVector(P.X, P.Y, Ground(P.X * 0.01, P.Y * 0.01)), T->Skin->GetComponentRotation().Yaw + 90.0); };
	switch (To)
	{
	case EA9Haul::Tie: Foot(One); break;
	case EA9Haul::Road: Sit(One); Sub = 0; break;
	case EA9Haul::Steam: Sit(One); Sub = 0; break;
	case EA9Haul::Second: if (AA9Garage* Bay = AA9Garage::Get(GetWorld()); Bay && Two && FVector::Dist2D(Bay->GetActorLocation(), Two->GetActorLocation()) < 1500.0) { Foot(Two); Sub = 13; } else if (Two) { Sit(Two); } break;
	case EA9Haul::Clear: TowEye = Spot(One, FVector(98.0, 0.0, 74.0), FVector(40.0, 90.0, 40.0), [this](AA9Handy*) { Sub = 10; }); Sub = Bed->Coupled() ? 0 : 1; Foot(One); break;
	default: if (Two) { Sit(Two); } Sub = 0; break;
	}
}

/** Takoz: arka tekerin önüne ve ardına konur; ikinci dokunuşta yerine kalkar. */
void UA9Recovery::Chock(AA9HeavyTruck* T, bool bPlace)
{
	for (int32 i = 0; i < 2; ++i)
	{
		AA9Handy* H = Spot(T, FVector(-426.0, i ? 118.0 : -118.0, 26.0), FVector(66.0, 26.0, 30.0), nullptr);
		H->Wear(TEXT("SM_AK_Takoz")); H->Shape->SetVisibility(false);
		H->Do = [](AA9Handy* S)
		{
			S->Count = S->Count ? 0 : 1; S->Shape->SetVisibility(S->Count > 0); A9Haul::Hit(S, TEXT("KapakVur"), S->GetActorLocation(), 0.55f, S->Count ? 1.5f : 1.8f); UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV takoz %d"), S->Count);
		};
		Wedge.Add(H);
	}
}

/** Buhar: suyun kaynadığı yerden, kaputun yanındaki aralıktan çıkar; ne kadar sıcaksa o kadar çok. Rüzgârla yatar. */
void UA9Recovery::Steam_(float Dt)
{
	if (!One) { return; }
	const double Hot = One->WaterC(); const float Much = static_cast<float>(FMath::Clamp((Hot - 99.0) / 10.0, 0.0, 1.0));
	if (!Hiss && Much > 0.02f) { if (USoundWave* S = Cast<USoundWave>(A9Haul::Sound(TEXT("Buhar")))) { S->bLooping = true; Hiss = NewObject<UAudioComponent>(One); Hiss->bAutoDestroy = false; Hiss->bAllowSpatialization = true; Hiss->bOverrideAttenuation = true; Hiss->AttenuationOverrides.AttenuationShapeExtents = FVector(180.0); Hiss->AttenuationOverrides.FalloffDistance = 4200.f; Hiss->SetSound(S); Hiss->SetupAttachment(One->Skin); Hiss->SetRelativeLocation(FVector(40, 0, 170)); Hiss->RegisterComponent(); Hiss->Play(); } }
	if (Hiss) { Hiss->SetVolumeMultiplier(FMath::Max(0.75f * Much, 0.001f)); Hiss->SetPitchMultiplier(0.85f + 0.3f * Much); }
	if (Much > 0.02f && !Puff.Num())
	{
		UStaticMesh* M = A9Haul::Mesh(TEXT("SM_AK_Buhar"));
		for (int32 i = 0; i < 16; ++i) { UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(One); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true); C->SetupAttachment(One->Skin); C->RegisterComponent(); C->SetVisibility(false); Puff.Add(C); PuffAge.Add(-0.16f * i); }
	}
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const FVector Cam = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
	for (int32 i = 0; i < Puff.Num(); ++i)
	{
		PuffAge[i] += Dt; const float Life = 2.6f; UStaticMeshComponent* C = Puff[i];
		if (PuffAge[i] > Life) { PuffAge[i] = -FMath::FRand() * 0.2f; }
		if (PuffAge[i] < 0.f) { C->SetVisibility(false); if (PuffAge[i] + Dt >= 0.f && Much > 0.02f) { const double Sd = i % 2 ? 1.0 : -1.0; C->SetWorldLocation(One->Skin->GetComponentTransform().TransformPosition(FVector(FMath::FRandRange(20.0, 70.0), Sd * FMath::FRandRange(20.0, 62.0), FMath::FRandRange(150.0, 172.0)))); } continue; }
		const float a = PuffAge[i] / Life; if (Much <= 0.02f && a < 0.02f) { C->SetVisibility(false); continue; }
		C->SetVisibility(true); C->AddWorldOffset(FVector(70.0 + 40.0 * a, 26.0, 190.0 * (1.0 - 0.55 * a)) * Dt); const FVector To = Cam - C->GetComponentLocation();
		C->SetWorldRotation(FRotationMatrix::MakeFromXZ(To.GetSafeNormal(), FVector::UpVector).ToQuat() * FQuat(FVector::XAxisVector, i * 1.7 + a * 0.5)); C->SetWorldScale3D(FVector(0.35f + 2.4f * a)); C->SetCustomPrimitiveDataFloat(1, Much * FMath::Sin(UE_PI * FMath::Min(a * 1.15f, 1.f)) * (1.f - 0.4f * a)); C->SetCustomPrimitiveDataFloat(2, i * 0.37f);
	}
}

void UA9Recovery::Tune(int32 To, double At, float Fade)
{
	static const TCHAR* const Path[] = { nullptr, TEXT("/Game/Florida/AgirKurtarma/Ses/SW_AK_MuzikYol"), TEXT("/Game/Florida/AgirKurtarma/Ses/SW_AK_MuzikSicak"), TEXT("/Game/Florida/Doga/Ses/SW_MZ_AnaTema") };
	TuneRate = 1.f / FMath::Max(Fade, 0.05f); if (To <= 0) { TuneTo[0] = TuneTo[1] = 0.f; Song = 0; TuneAt = -1.0; return; }
	USoundBase* S = LoadObject<USoundBase>(nullptr, Path[To], nullptr, LOAD_NoWarn | LOAD_Quiet); if (!S) { static uint32 Said = 0; if (!(Said & (1u << To))) { Said |= 1u << To; UE_LOG(LogA9Haul, Error, TEXT("[A9] EKSIK SES: %s"), Path[To]); } return; }
	TuneOn = 1 - TuneOn; TObjectPtr<UAudioComponent>& C = Tune_[TuneOn]; if (!C) { C = UGameplayStatics::CreateSound2D(this, S, 1.f, 1.f, 0.f, nullptr, false, false); } if (!C) { return; }
	C->SetSound(S); C->SetVolumeMultiplier(0.001f); C->Play(static_cast<float>(At)); Song = To; TuneAt = At; TuneGain[TuneOn] = 0.f; TuneTo[TuneOn] = 1.f; TuneTo[1 - TuneOn] = 0.f;
	UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV muzik %d: %.0f. saniyeden"), To, At);
}
void UA9Recovery::Score(float Dt)
{
	// Yol: Eddie yola çıkınca girer; su ısınınca yerini tek notalı gerilime bırakır; motor susunca müzik de susar.
	if (Step == EA9Haul::Road && One)
	{
		if (Song == 0 && One->WaterC() < 94.0 && Along(One->GetActorLocation()) > 150.0 && !Talking()) { Tune(1, 0.0, 1.5f); }
		if (Song != 2 && One->WaterC() > 95.5) { Tune(2, 0.0, 4.f); }
		if (Song == 1 && TuneAt > 98.18) { Tune(1, 21.82, 0.7f); }      // ölçü başından ölçü başına
	}
	if (Song == 2 && TuneAt > 80.0) { Tune(2, 26.67, 0.7f); }
	if (Song != 0 && Song != 3 && Step != EA9Haul::Road && Step != EA9Haul::Off) { Tune(0, 0.0, 2.5f); }
	// Ana temanın haritası (ölçüldü): 0-27 sakin, 27-66 orta, 72-111 doruk, 114-148 kapanış.
	if (Step == EA9Haul::Home && Sub < 2 && Song == 0 && In > 3.f && !Talking()) { Tune(3, 0.0, 2.5f); }
	if (TuneAt >= 0.0) { TuneAt += Dt; }
	if (Song == 3)
	{
		if (!bEnding && Sub < 2 && TuneAt > 110.0) { Tune(3, 30.0, 3.5f); }      // yavaş süren oyuncu: orta bölüme sessizce dönülür
		if (!bEnding && (Sub >= 2 || Step == EA9Haul::Done)) { bEnding = true; if (TuneAt < 106.0) { Tune(3, 112.5, 2.0f); } }
		if (Step == EA9Haul::Done && In > 9.f) { TuneTo[0] = TuneTo[1] = 0.f; TuneRate = 0.12f; }
	}
	// Geyik yola çıkınca müzik bir anda susar: sessizlik en büyük sestir. Yol boşalınca yavaşça geri gelir.
	const bool bDeer = (Doe && Doe->InWay()) || (Fawn && Fawn->InWay()); SinceDeer = bDeer ? 0.f : SinceDeer + Dt; const bool bStill = Doe && SinceDeer < 5.f; Hush = FMath::FInterpConstantTo(Hush, bStill ? 0.f : 1.f, Dt, bStill ? 5.f : 0.3f);
	Duck = FMath::FInterpConstantTo(Duck, Talking() ? 0.355f : 1.f, Dt, Talking() ? 8.f : 1.45f);
	const float Loud = Step == EA9Haul::Road ? 0.50f : 0.72f;      // kabinde motorun altında kalır
	for (int32 i = 0; i < 2; ++i) { if (!Tune_[i]) { continue; } TuneGain[i] = FMath::FInterpConstantTo(TuneGain[i], TuneTo[i], Dt, TuneRate); Tune_[i]->SetVolumeMultiplier(FMath::Max(0.001f, Loud * Duck * Hush * FMath::Sqrt(TuneGain[i]))); if (TuneGain[i] <= 0.f && TuneTo[i] <= 0.f && Tune_[i]->IsPlaying()) { Tune_[i]->Stop(); } }
}

/** Görev yazısı: kim, nerede, saat kaçta, ne iş. Saat oyunun kendi saatidir (AA9Sky): güneş, kamyonun ve helikopterin saati de onu gösterir (sahip, 28 Aralık 17:51). */
void UA9Recovery::Card(const TCHAR* Who, const TCHAR* Where, const TCHAR* Job) const
{
	const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const int32 Min = Sky ? FMath::FloorToInt32(FMath::Fmod(Sky->Hour + 24.0, 24.0) * 60.0) : 0; const FString Clock = Sky ? FString::Printf(TEXT("    %02d:%02d"), Min / 60, Min % 60) : FString();
	UA9FloridaCard::Tell(this, EA9Moment::Started, FString::Printf(TEXT("agir%s%s%.0f"), Who, Where, Began), Who, A9Language::T(Where) + Clock, Job); UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV yeri ve saati: %s | %s%s | %s"), Who, Where, *Clock, Job);
}

bool UA9Recovery::Beast(double Within) const
{
	const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0); if (!P) { return false; }
	for (const AA9Deer* D : { Doe.Get(), Fawn.Get() }) { if (D && D->InWay()) { const FVector To = D->GetActorLocation() - P->GetActorLocation(); if (To.Size2D() < Within * 100.0 && FVector::DotProduct(To, P->GetActorForwardVector()) > 0.0) { return true; } } }
	return false;
}

/** Sözler yolun yerine bağlıdır; geyik ise aracı duyan bir hayvandır. Metre, rıhtımdan ölçülür. */
void UA9Recovery::Alive(float Dt)
{
	const bool bFree = !Talking() && !Line.Num();
	if (Step == EA9Haul::Road && One)
	{
		const double S = Along(One->GetActorLocation()), Hot = One->WaterC(); const FVector Nose = One->Skin->GetComponentTransform().TransformPosition(FVector(95.0, 0.0, 60.0));
		if (S > 45.0 && S < 150.0 && bFree && Once(0)) { Say(TEXT("Yol1")); }
		if (S > 400.0 && S < 700.0 && bFree && Once(1)) { Say(TEXT("Yol2")); }
		if (S > 660.0 && S < 1000.0 && bFree && Once(2)) { Say(TEXT("EddieKendi1")); }
		if (S > 850.0 && !Doe)      // geyikler yolun solundaki otta
		{
			double Yaw = 0.0; const FVector M = Point(A9Haul::DeerAt, &Yaw), N = FRotator(0.0, Yaw, 0.0).RotateVector(FVector::RightVector), X = FRotator(0.0, Yaw, 0.0).Vector(); const double Z = Ground(M.X * 0.01, M.Y * 0.01);
			if (Z > -9.0e5)
			{
				const FVector Up(0, 0, Z); Doe = GetWorld()->SpawnActor<AA9Deer>(); Fawn = GetWorld()->SpawnActor<AA9Deer>();
				Doe->Place(M - N * 1150.0 + Up, M + N * 60.0 + Up, M + N * 3400.0 + X * 900.0 + Up, 1.f, 0.f); Fawn->Place(M - N * 1500.0 - X * 260.0 + Up, M - X * 120.0 + N * 40.0 + Up, M + N * 3300.0 + X * 500.0 + Up, 0.72f, 2.3f); Fawn->Follow(Doe);
			}
		}
		if (Doe)
		{
			Doe->Hear(Nose, One->Pace(), One->HornAgo()); Fawn->Hear(Nose, One->Pace(), One->HornAgo());
			if (Doe->Moved() && Once(3)) { Line.Reset(); if (Voice && Voice->IsPlaying()) { Voice->Stop(); } Quiet = 0.f; Say(Doe->ByHorn() ? TEXT("GeyikKorna") : TEXT("Geyik1")); if (Doe->ByHorn()) { Once(4); } }      // cümlesi ağzında kalır
			if (Doe->Over() && bFree && Once(4)) { Say(TEXT("Geyik2")); }
		}
		if (Tight < 3.0 && Doe && Fawn->Over() && bFree && Once(5)) { Say(TEXT("ZincirDinle")); }
		if (Hot > 92.0 && Hot < 97.0 && S > 900.0 && bFree && (!Doe || Fawn->Over() || !Doe->Moved()) && Once(6)) { Say(TEXT("EddieKendi3")); }
		if (S > 1290.0 && Hot < 92.0 && bFree && Once(7)) { Say(TEXT("EddieKendi2")); }
		if (S > 1420.0 && bFree && Once(8)) { Say(TEXT("Yol3")); }
	}
	else if (Step == EA9Haul::Second && Sub == 1 && Two)
	{
		if (In > (AA9Garage::Get(GetWorld()) ? 3.f : 13.f) && bFree && Once(9)) { Say(TEXT("WaltKendi1")); }
		const double D = FVector::Dist2D(Two->GetActorLocation(), One->GetActorLocation()) * 0.01; if (In > 24.f && D > 110.0 && bFree && Once(10)) { Say(TEXT("WaltKendi2")); }
	}
	else if (Step == EA9Haul::Home && Sub == 0)
	{
		if (In > 6.f && bFree && Once(11)) { Say(TEXT("Yol4")); }
		if (In > 26.f && bFree && Once(12)) { Say(TEXT("WaltKendi3")); }
	}
}

void UA9Recovery::Drip(float Dt)
{
	if (!One || Step >= EA9Haul::Hitch) { return; }
	UWorld* W = GetWorld(); const double Now = W->GetTimeSeconds(), Leak = Step < EA9Haul::Road ? 0.4 : FMath::Max(One->Leak, 0.4); const bool bDry = One->WaterC() > 112.0;
	if (Step < EA9Haul::Road) { One->Leak = Leak; }
	if (!Drops)
	{
		AActor* A = W->SpawnActor<AActor>(); Drops = NewObject<UInstancedStaticMeshComponent>(A); Drops->SetMobility(EComponentMobility::Movable); A->SetRootComponent(Drops); Drops->SetStaticMesh(A9Haul::Mesh(TEXT("SM_AK_Damla"))); Drops->SetCollisionEnabled(ECollisionEnabled::NoCollision); Drops->SetCastShadow(false); Drops->RegisterComponent();
	}
	if ((DropIn -= Dt) <= 0.f && !bDry)
	{
		DropIn = static_cast<float>(FMath::FRandRange(0.8, 1.2) * 1.1 / Leak); const FVector P = One->Skin->GetComponentTransform().TransformPosition(FVector(34.0 + FMath::FRandRange(-5.0, 5.0), 26.0 + FMath::FRandRange(-5.0, 5.0), 60.0));
		FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Damla), true); for (const AActor* A : TArray<const AActor*>{ Crane, Load, Bed, One, Two }) { if (A) { Q.AddIgnoredActor(A); } }
		if (W->LineTraceSingleByChannel(H, P, P - FVector(0, 0, 260.0), ECC_Visibility, Q))
		{
			// Yakındaki ize düşen damla onu büyütür: duran aracın altında gölcük olur (yarıçap, suyun hacminin kareköküyle artar).
			int32 Near = -1; for (int32 i = 0; i < Spot4.Num(); ++i) { if (FVector::DistSquared2D(FVector(Spot4[i]), H.ImpactPoint) < 900.0) { Near = i; break; } }
			if (Near >= 0) { double& R = Spot4[Near].W; R = R - FMath::Fmod(R, 1000.0) + FMath::Min(FMath::Sqrt(FMath::Square(FMath::Fmod(R, 1000.0)) + 26.0), 62.0); }
			else { const FVector4 S(H.ImpactPoint.X, H.ImpactPoint.Y, H.ImpactPoint.Z + 0.8, FMath::FloorToDouble(Now) * 1000.0 + FMath::FRandRange(7.0, 12.0)); if (Spot4.Num() < 220) { Spot4.Add(S); SpotN.Add(H.ImpactNormal); } else { DropAt = (DropAt + 1) % 220; Spot4[DropAt] = S; SpotN[DropAt] = H.ImpactNormal; } }
			DropDraw = 0.f;
		}
	}
	if ((DropDraw -= Dt) > 0.f) { return; }
	DropDraw = 2.f; Drops->ClearInstances();
	for (int32 i = 0; i < Spot4.Num(); ++i)      // temmuz güneşinde ince iz dört dakikada kurur, gölcük kalır
	{
		const double R = FMath::Fmod(Spot4[i].W, 1000.0), Old = Now - FMath::FloorToDouble(Spot4[i].W / 1000.0), Left = 1.0 - FMath::Clamp(Old / (R > 25.0 ? 1500.0 : 240.0), 0.0, 1.0); if (Left < 0.05) { continue; }
		Drops->AddInstance(FTransform(FQuat::FindBetweenNormals(FVector::UpVector, SpotN[i]) * FQuat(FVector::UpVector, i * 1.7), FVector(Spot4[i]), FVector(R * 0.02 * FMath::Sqrt(Left), R * 0.02 * FMath::Sqrt(Left), 1.0)), true);
	}
}

void UA9Recovery::Tick(float Dt)
{
	Super::Tick(Dt);
	if (Step == EA9Haul::Off) { return; }
	In += Dt; if (AutoKmh > 0.0 && Step == EA9Haul::Done && bSlept && In > 12.f) { UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV sinamasi bitti, oyun kapaniyor")); AutoKmh = 0.0; FPlatformMisc::RequestExit(false); return; }
	if (Waking != EA9Haul::Off) { Wake(); return; } Play(Dt); Drip(Dt); Alive(Dt); Score(Dt);
	// Konuşma sırası: sözler üst üste binmez. Kesme aynı cümlenin ortasında olur (ELDEN_ELE.md).
	if (Line.Num() && !Talking() && (Quiet -= Dt) <= 0.f)
	{
		const FString Id = Line[0]; Line.RemoveAt(0); Quiet = 0.45f;
		if (USoundBase* S = A9Haul::Sound(TEXT("Soz_") + Id)) { Voice = UGameplayStatics::SpawnSound2D(this, S, 0.85f, 1.f, 0.f, nullptr, true, false); UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV soz: %s, %.1f sn"), *Id, S->GetDuration()); A9Haul::Read(this, Id, S->GetDuration()); }
		else { A9Haul::Read(this, Id, 0.f); }      // sesi henüz yapılmamış söz yazıyla okunur; söylenmiş gibi yapılmaz
	}
	if (KeepIn > 0.f && (KeepIn -= Dt) <= 0.f) { if (AA9FloridaMode* M = GetWorld()->GetAuthGameMode<AA9FloridaMode>()) { M->Keep(false); } }      // her el değişiminde
	if (CutIn > 0.f) { CutIn -= Dt; if (CutIn <= 0.f) { const EA9Haul To = CutTo; Go(To); } return; }

	if (Step == EA9Haul::Lift)
	{
		if (!bSet) { if (Site()) { In = 0.f; } return; }      // zemin yüklenince saha kurulur
		if (Sub == 0 && In > 1.2f) { One->Warmed(82.0); if (!Bed->Coupled()) { Bed->Couple(One); } Crane->Work(TEXT("ayak")); Sub = 1; }
		if (Sub == 1 && In > 1.6f) { Sit(Crane); Say(TEXT("Gunaydin")); Card(TEXT("The crane"), TEXT("THE QUAY, PORT HALCYON    14 JULY 1969"), TEXT("Lift a rocket engine onto a trailer. Eight tons, and no second one.")); Sub = 2; }
		if (Sub == 2) { if (Crane->Load_()) { Say(TEXT("Kancada")); Sub = 3; HintIn = 0.f; } else { Hint(Dt, 45.f, TEXT("KancaIpucu")); } }
		if (Sub == 3)
		{
			Knock = FMath::Max(Knock, Load->Knock); Hint(Dt, 60.f, TEXT("DorseIpucu"));
			if (!Crane->Load_() && !Load->Bed.IsValid()) { Sub = 2; HintIn = 0.f; }
			else if (!Crane->Load_() && Load->Bed.IsValid()) { Knock = Load->Knock; Say(Knock < 0.35 ? TEXT("Yumurta") : TEXT("Dislerim")); Say(TEXT("Eddie")); CutTo = EA9Haul::Tie; CutIn = -1.f; Sub = 4; In = 0.f; UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV yuk dorsede, en sert degis %.2f m/s"), Knock); }
		}
		if (Sub == 4 && !Line.Num() && Talking() && In > 1.f) { CutIn = 2.25f; Sub = 5; }      // "Eddie. Chain her down," derken kamera Eddie'ye geçer
		return;
	}
	if (Step == EA9Haul::Dawn) { Dawn_(Dt); return; }
	if (Step == EA9Haul::Next) { Next_(Dt); return; }
	if (Step == EA9Haul::Done && !bSlept && In > 14.f && !Talking() && !Line.Num()) { if (Own()) { Go(EA9Haul::Next); } else { bSlept = true; } return; }      // bitiş yazısı okunur, sonra göz kapanır
	if (Step == EA9Haul::Tie)
	{
		if (Sub == 0)
		{
			Chains();
			const FVector At = Bed->Skin->GetComponentTransform().TransformPosition(FVector(-60.0, -330.0, 0.0)); Stand(FVector(At.X, At.Y, Ground(At.X * 0.01, At.Y * 0.01)), Bed->Skin->GetComponentRotation().Yaw + 120.0);
			Say(TEXT("DortZincir")); Card(TEXT("Eddie"), TEXT("THE QUAY, TRACTOR FOUR"), TEXT("Chain the engine down. Then drive it to the pad, and keep an eye on the water.")); Sub = 1;
		}
		Tight = 9.0; int32 On = 0; for (const AA9TieDown* C : Chain) { Tight = FMath::Min(Tight, static_cast<double>(C->Pull)); On += C->Pull >= 3.f ? 1 : 0; }
		if (Sub == 1) { Hint(Dt, 50.f, TEXT("ZincirIpucu")); if (On == 4) { Say(TEXT("Saglam")); Sub = 2; HintIn = 0.f; } }
		if (Sub == 2) { if (!Bed->Hosed() || Bed->LegsDown()) { Hint(Dt, 40.f, TEXT("HortumIpucu")); } if (One->Pace() > 1.2 && One->GetController()) { Go(EA9Haul::Road); } }
		return;
	}
	Steam_(Dt); if (Bed && Chain.Num()) { float Low = 5.f; for (const AA9TieDown* C : Chain) { Low = FMath::Min(Low, C->Pull); } Bed->Loose = FMath::Clamp((3.8f - Low) / 3.f, 0.f, 1.f); }
	if (Step == EA9Haul::Road)
	{
		double Off = 0.0; const double S = Along(One->GetActorLocation(), &Off); Farthest = FMath::Max(Farthest, S);
		// Sebep: üst hortumun kelepçesi gevşek. Sıkan oyuncu suyu daha uzun tutar; hortum yine de yaşlıdır.
		One->Leak = S > 90.0 ? (bClamp ? 1.9 : 3.0) : 0.4;
		// Zincir: sert sarsıntı ve viraj gevşek zinciri daha da gevşetir.
		const FVector V = One->GetVelocity() * 0.01, A = (V - WasV) / FMath::Max(Dt, 0.004f); WasV = V; const double G = FVector2D(A.X, A.Y).Size() / 9.81; if (G > 0.32 && In > 1.f) { Shaken += (G - 0.32) * Dt; for (AA9TieDown* C : Chain) { C->Slacken(static_cast<float>((G - 0.32) * Dt * (C->Pull < 3.f ? 1.6 : 0.35))); } }
		// Sert fren: sekiz ton öne yüklenir, zincirleri çeker; geyiğe basılan fren zincirde kalır.
		const double Stop = FMath::Min(-FVector::DotProduct(A, One->GetActorForwardVector()) / 9.81, 0.8); Push = FMath::FInterpTo(Push, Stop, static_cast<double>(Dt), 6.0); if (In > 1.f) { Bump = FMath::Max(Bump, (Push - 0.30) * 1.96); }      // kaydedicinin yol izi: 0,3 g üstündeki frenin 0,2 saniyede verdiği hız değişimi, m/sn
		 if (Push > 0.26 && In > 1.f) { for (AA9TieDown* C : Chain) { C->Slacken(static_cast<float>((Push - 0.26) * Dt * (C->Pull < 3.f ? 9.0 : 5.0))); } }
		Tight = 9.0; for (const AA9TieDown* C : Chain) { Tight = FMath::Min(Tight, static_cast<double>(C->Pull)); }
		if (Sub == 0 && S > 330.0) { Say(TEXT("RuthKahve")); Sub = 1; }
		if (Sub == 1 && One->WaterC() > 97.0) { Say(TEXT("HavaDurumu")); Sub = 2; }      // balıkçı buharı görür
		// Göstergeyi okuyup kaynamadan duran sürücü motoru kurtarır; su yine bitmiştir, yol yine Walt'undur (GOREV_KITABI.md: iki sonuç da geçerli).
		if (One->WaterC() > 100.0 && FMath::Abs(One->Pace()) < 0.15) { Cool += Dt; } else { Cool = FMath::Max(Cool - Dt, 0.f); }
		if (One->WaterC() > A9Haul::Boil) { One->Seize(true); bSaved = false; Go(EA9Haul::Steam); } else if (Cool > 6.f) { bSaved = true; Go(EA9Haul::Steam); }
		return;
	}
	if (Step == EA9Haul::Steam)
	{
		if (Sub == 0) { Chock(One, false); Say(TEXT("Dur")); Sub = 1; }
		if (bSaved && One->WaterC() > A9Haul::Boil) { bSaved = false; One->Seize(true); }      // yola devam etmeyi deneyenin motoru sıkışır
		const bool bStill = FMath::Abs(One->Pace()) < 0.15; const int32 W = Wedge.Num() == 2 ? Wedge[0]->Count + Wedge[1]->Count : 0;
		if (bStill && !(Heard & (1u << 15))) { Heard |= 1u << 15; Card(TEXT("Eddie"), TEXT("THE CAUSEWAY ROAD"), TEXT("The water is gone. Chock the wheels, close the hose, and get on the radio.")); }
		if (Sub == 1 && bStill && W >= 1) { Sub = 2; HintIn = 0.f; } else if (Sub == 1 && bStill) { Hint(Dt, 35.f, TEXT("TakozIpucu")); }
		if (Sub == 2) { Hint(Dt, 30.f, TEXT("TelsizIpucu")); if (One->OnRadio()) { Go(EA9Haul::Call); } }
		return;
	}
	if (Step == EA9Haul::Call)
	{
		if (AA9Garage* Bay = AA9Garage::Get(GetWorld()); Bay && Sub == 0)      // ikinci çekici kendi garajında durur (sahip, 28 Aralık 16:45)
		{
			const FTransform T = Bay->TruckAt(); const FRotator Q(0.0, T.Rotator().Yaw, 0.0); FActorSpawnParameters Z; Z.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			Two = GetWorld()->SpawnActor<AA9HeavyTruck>(T.GetLocation() + FVector(0, 0, 130.0), Q, Z); Two->SetActorLocation(T.GetLocation() + FVector(0, 0, 4.0) - Q.RotateVector(Two->Skin->GetRelativeLocation()), false, nullptr, ETeleportType::TeleportPhysics);
			Bay->Roll(0, false); Bay->Roll(1, true); Bay->Boil(1.f); Sub = 1; In = 0.f; OutFor = 0.f; Say(TEXT("RuthBurasiDort")); return;
		}
		if (Sub == 0)      // garaj yoksa: ikinci çekici aynı yoldan, 420 m arkadan gelir: dorseyi sollar, öne geçer ve zincire geri yanaşır
		{
			double Yaw = 0.0; const double S = FMath::Max(Along(One->GetActorLocation()) - 420.0, 60.0); const FVector P = Point(S, &Yaw); const FVector2D Out(-FMath::Sin(FMath::DegreesToRadians(Yaw)), FMath::Cos(FMath::DegreesToRadians(Yaw))); const FVector At = P + FVector(Out * 260.0, 0.0);
			const double Z = Ground(At.X * 0.01, At.Y * 0.01); if (Z < -9.0e5) { if (In > 20.f) { UE_LOG(LogA9Haul, Error, TEXT("[A9] GOREV ikinci cekicinin yeri yuklenmedi")); In = 0.f; } return; }
			FActorSpawnParameters Q; Q.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; Two = GetWorld()->SpawnActor<AA9HeavyTruck>(FVector(At.X, At.Y, Z + 125.0), FRotator(0.0, Yaw, 0.0), Q); Sub = 1; In = 0.f; Say(TEXT("RuthBurasiDort"));
		}
		if (Sub == 1 && !Line.Num() && Talking() && In > 1.f) { if (!AA9Garage::Get(GetWorld())) { Two->Warmed(80.0); } CutTo = EA9Haul::Second; CutIn = 5.0f; Sub = 2; }      // "...eight tons of rocket engine and" : cümle ikinci kabinde biter
		return;
	}
	if (Step == EA9Haul::Second)
	{
		if (AA9Garage* Bay = AA9Garage::Get(GetWorld()); Bay && (Sub == 0 || Sub >= 10)) { Office(Dt, Bay); return; }
		if (Sub == 0) { Sit(Two); Say(TEXT("Walt")); Card(TEXT("Walt"), TEXT("WALT'S GARAGE, WEST ROAD"), TEXT("Follow the steam. Move the dead truck, take the trailer, finish the drive.")); Sub = 1; }
		const double D = FVector::Dist2D(Two->GetActorLocation(), One->GetActorLocation()) * 0.01; if (Sub == 1) { Hint(Dt, 90.f, TEXT("WaltIpucu")); if (D < 60.0) { Say(TEXT("OnumeGec")); Sub = 2; } }
		if (Sub == 2 && D < 22.0 && FMath::Abs(Two->Pace()) < 0.3)
		{
			TowEye = Spot(One, FVector(98.0, 0.0, 74.0), FVector(40.0, 90.0, 40.0), [this](AA9Handy*) { Sub = 10; }); Go(EA9Haul::Clear);
		}
		return;
	}
	if (Step == EA9Haul::Clear)
	{
		if (!(Heard & (1u << 16)) && In > 1.5f) { Heard |= 1u << 16; Card(TEXT("Walt"), TEXT("THE CAUSEWAY ROAD"), TEXT("Drop the trailer, chain the dead truck, and pull it out of the way.")); }
		// Önce dorse arızalı çekiciden ayrılır (ayak iner, hortum sökülür, pim açılır), sonra çekici zincirle ileri alınır.
		if (Bed->Coupled() && Bed->Hosed() == false && Bed->LegsDown() && !Talking() && Sub == 0) { Hint(Dt, 25.f, TEXT("PimIpucu")); } else if (Sub == 0 && Bed->Coupled()) { Hint(Dt, 45.f, TEXT("AyakIpucu")); }
		if (Sub == 0 && !Bed->Coupled()) { Say(TEXT("PimAcik")); Sub = 1; HintIn = 0.f; }
		if (Sub == 10)      // çekme zincirine dokunuldu
		{
			const FVector A = Two->Skin->GetComponentTransform().TransformPosition(FVector(-575.0, 0.0, 74.0)), F = Two->Skin->GetComponentTransform().TransformPosition(FVector(98.0, 0.0, 74.0)), B = One->Skin->GetComponentTransform().TransformPosition(FVector(98.0, 0.0, 74.0)); const bool bNose = FVector::Dist(F, B) < FVector::Dist(A, B); const FVector From = bNose ? F : A;
			if (Bed->Coupled() || FVector::Dist(From, B) > 1100.0) { A9Haul::Hit(this, TEXT("Tik"), B, 0.6f, 0.6f); Sub = Bed->Coupled() ? 0 : 1; }
			else
			{
				TowA = Two->Skin->GetComponentTransform().InverseTransformPosition(From); TowB = One->Skin->GetComponentTransform().InverseTransformPosition(B); TowLong = FMath::Max(FVector::Dist(From, B) + 12.0, 400.0); TowWas = FVector::Dist(From, B); TowN = 0.0; bTow = true;
				TowLine = GetWorld()->SpawnActor<AA9TieDown>(); UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV cekme zinciri %.1f m, %s"), TowLong * 0.01, bNose ? TEXT("burundan") : TEXT("arkadan"));
				A9Haul::Hit(this, TEXT("Zincir"), B, 1.f, 0.8f); for (AA9Handy* H : Wedge) { if (H->Count) { H->Do(H); } } One->bLoose = true; Say(TEXT("FrenBosta")); Sub = 11; HintIn = 0.f; Farthest = FVector::Dist2D(One->GetActorLocation(), Bed->GetActorLocation());
			}
		}
		if (Sub == 11)
		{
			Haul_(Dt); const double Room = FVector::Dist2D(One->GetActorLocation(), Bed->GetActorLocation()) - Farthest; Hint(Dt, 60.f, TEXT("CekIpucu"));
			if (Room > 2600.0) { One->bLoose = false; One->Led = 0.f; bTow = false; if (TowLine) { TowLine->Destroy(); TowLine = nullptr; } A9Haul::Hit(this, TEXT("Zincir"), One->GetActorLocation(), 0.8f, 1.1f); Say(TEXT("Yeter")); Go(EA9Haul::Hitch); }
		}
		return;
	}
	if (Step == EA9Haul::Hitch)
	{
		if (Two && !Bed->Coupled())      // kolay düzey: geri geri yanaşırken direksiyonu hafifçe pime doğru tutar; kolun kendisi oyuncuda kalır
		{
			double Far = 0.0, Off = 0.0, Lean = 0.0; const double Want = Back(Far, Off, Lean); const bool bNear = Aether9CVars::IsEasyMode() && AutoKmh <= 0.0 && Two->Pace() < -0.05 && Far > -0.5 && Far < 26.0 && FMath::Abs(Off) < 3.5 && FMath::Abs(Lean) < 35.0; Two->Nudge = FMath::FInterpTo(Two->Nudge, bNear ? static_cast<float>(Want) : 0.f, Dt, 4.f);
		} else if (Two) { Two->Nudge = 0.f; }
		if (Bed->Tractor() == Two) { if (Sub == 0) { Say(TEXT("PimOturdu")); Sub = 1; } if (Bed->Hosed() && !Bed->LegsDown() && Two->Pace() > 1.2) { Say(TEXT("Uyuyan")); Card(TEXT("Walt"), TEXT("THE ROAD TO THE PAD"), TEXT("Take the engine home. Stop inside the white line.")); Go(EA9Haul::Home); } else if (Sub == 1) { Hint(Dt, 40.f, TEXT("HortumIpucu")); } }
		else { Hint(Dt, 70.f, TEXT("GeriIpucu")); }
		return;
	}
	if (Step == EA9Haul::Wind) { Wind_(Dt); return; }
	if (Step == EA9Haul::Sky) { Sky_(Dt); return; }
	if (Step == EA9Haul::Cone) { Cone_(Dt); return; }
	if (Step == EA9Haul::Bay) { Bay_(Dt); return; }
	if (Step == EA9Haul::Home)
	{
		const double D = FVector2D::Distance(FVector2D(Bed->GetActorLocation()) * 0.01, A9Haul::Drop); if (Sub == 0 && D < 150.0) { Say(TEXT("BeyazCizgi")); Sub = 1; }
		if (Sub == 1 && D < 24.0 && FMath::Abs(Two->Pace()) < 0.1 && Two->Parked()) { Say(TEXT("Imza")); Sub = 2; In = 0.f; UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV teslim: degis %.2f m/s, en gevsek zincir %.1f, sarsinti %.2f, motor kurtuldu %d, sure %.0f sn"), Knock, Tight, Shaken, bSaved ? 1 : 0, FPlatformTime::Seconds() - Began); }
		if (Sub == 2 && In > 4.f && !Talking() && !Line.Num()) { Go(EA9Haul::Wind); }
	}
}

void UA9Recovery::Wind_(float Dt)
{
	if (!Post)
	{
		const FVector2D At(706.0, -754.0); const double Z = Ground(At.X, At.Y); if (Z < -9.0e5) { return; } FActorSpawnParameters Q; Q.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; Post = GetWorld()->SpawnActor<AA9WindStation>(FVector(At * 100.0, Z), FRotator(0.0, 200.0, 0.0), Q); if (!Post) { return; }
		Knob.Add(Spot(Post, FVector(-115, -75, 160), FVector(20, 20, 26), [this](AA9Handy*) { Post->Valve(); })); Knob.Add(Spot(Post, FVector(-68, -53, 125), FVector(22, 22, 30), [this](AA9Handy*) { if (Post->Release()) { Say(TEXT("DotBirak")); HintIn = 0.f; } })); Knob.Add(Spot(Post, FVector(-4, 0, 150), FVector(16, 16, 20), [this](AA9Handy*) { Post->Look(!Post->Looking()); }));
	}
	if (Sub == 0)
	{
		if (!Person(true)) { return; } const FVector S = Post->Stand(); Stand(FVector(S.X, S.Y, Post->GetActorLocation().Z), Post->GetActorRotation().Yaw - 30.0); Say(TEXT("DotGiris")); Card(TEXT("Dot"), TEXT("WEATHER POST, PAD ROAD"), TEXT("Fill the balloon, let it go, and follow it through the glass.")); Sub = 1; In = 0.f; HintIn = 0.f; return;
	}
	const int32 St = Post->Stage(); if (St == 0 || (St == 1 && Post->LiftGrams() < 8.0)) { Hint(Dt, 16.f, TEXT("DotDolum")); } if (St == 3 && !Post->Looking()) { Hint(Dt, 7.f, TEXT("DotDurbun")); }
	if (St == 3 && Post->Rungs() >= 3) { Lift_(); }      // helikopter son okumadan önce yola çıkar: ses, söz bitince gelmiş olur
	if (Sub == 1 && St == 4) { if (UA9Ready* Q = UA9Ready::Get(this)) { Q->Note(TEXT("Ruzgar"), Post->Marks() >= 3 ? 1 : 2); } Post->Look(false); Say(Post->Marks() >= 3 ? TEXT("DotIyi") : TEXT("DotKotu")); Say(TEXT("Dinle")); Sub = 2; In = 0.f; }
	if (Sub == 2 && In > 3.f && Line.Num() == 0) { Lift_(); if (!Talking() && In > 6.f) { Go(EA9Haul::Sky); } }      // "Listen." : ses o anda uzaktan gelmeye başlar
}

/** Helikopter ve altındaki koni, duyulacak ama görülmeyecek kadar uzakta. */
void UA9Recovery::Lift_()
{
	if (Bird) { return; }
	const FVector From = A9Haul::Cradle + FVector(-1350.0, 260.0, 95.0); FActorSpawnParameters Q; Q.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Bird = GetWorld()->SpawnActor<AA9SkyCrane>(From * 100.0, FRotator(0.0, -11.0, 0.0), Q); if (!Bird) { return; } Bird->Launch(From, -11.0, 34.0, 9.0);
	const FTransform T(FRotator::ZeroRotator, (From - FVector(0, 0, 22.0)) * 100.0); Shell = GetWorld()->SpawnActorDeferred<AA9Cargo>(AA9Cargo::StaticClass(), T, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn); Shell->Cone(); Shell->FinishSpawning(T);
	Bird->Hold(Shell, 9.0); Bird->Fly(A9Haul::Cradle + FVector(-170.0, 30.0, 48.0), 36.0); SwayMost = ConeOff = ConeHit = Still = 0.f; Trim = FVector2D::ZeroVector; UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV helikopter yolda, 1,4 km"));
}

void UA9Recovery::Sky_(float Dt)
{
	Lift_(); APlayerController* PC = GetWorld()->GetFirstPlayerController(); APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0); if (!Bird || !PC || !Me) { return; }
	const FVector At = Bird->Where(), Ring = A9Haul::Cradle; const double Far = FVector::Dist(At, Me->GetActorLocation() * 0.01);
	if (Sub == 0)      // yaklaşınca göz onu bulur: bulunduğu yerden başlar, ona döner, daralır
	{
		if (Far > 620.0) { return; }
		FVector E; FRotator Q; PC->GetPlayerViewPoint(E, Q); Gaze = GetWorld()->SpawnActor<ACameraActor>(E, Q); if (!Gaze) { Sub = 2; return; }
		UCameraComponent* C = Gaze->GetCameraComponent(); C->SetConstraintAspectRatio(false); C->SetFieldOfView(PC->PlayerCameraManager ? PC->PlayerCameraManager->GetFOVAngle() : 80.f); if (const UCameraComponent* Own = Me->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Own->PostProcessSettings; }
		PC->SetViewTargetWithBlend(Gaze, 0.f); Sub = 1; In = 0.f; Say(TEXT("HalGeldi")); Say(TEXT("RuthKoni")); return;
	}
	if (Sub == 1)
	{
		const float K = FMath::SmoothStep(0.f, 1.f, FMath::Clamp(In / 2.6f, 0.f, 1.f)), Up = 420.f * FMath::SmoothStep(0.5f, 6.f, In); UCameraComponent* C = Gaze->GetCameraComponent(); const FRotator Want = (At * 100.0 - FVector(0, 0, 700.0) - Gaze->GetActorLocation()).Rotation();
		if (OutFor <= 0.f) { OutFor = static_cast<float>(Gaze->GetActorLocation().Z); } Gaze->SetActorLocationAndRotation(FVector(Gaze->GetActorLocation().X, Gaze->GetActorLocation().Y, OutFor + Up), FMath::RInterpTo(Gaze->GetActorRotation(), Want, Dt, 0.6f + 4.f * K)); C->SetFieldOfView(FMath::Lerp(80.f, FMath::Clamp(static_cast<float>(FMath::RadiansToDegrees(2.0 * FMath::Atan(26.0 / FMath::Max(Far, 40.0)))), 12.f, 60.f), K));      // kabinin çatısından yükselir; helikopter ve koni karede kalır
		if (In < 8.5f && !(In > 5.f && Far < 170.0)) { return; }
		Sub = 2; return;
	}
	if (Sub == 2)
	{
		AA9Walker* W = Person(true); if (!W) { return; } W->SetActorLocation(Bird->GetActorLocation() + FVector(0, 0, 300.0), false, nullptr, ETeleportType::TeleportPhysics); Bird->Enter(W); if (UGameplayStatics::GetPlayerPawn(this, 0) != Bird) { return; }
		PC->SetViewTargetWithBlend(Bird, 0.f); if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); } if (Gaze) { Gaze->Destroy(); Gaze = nullptr; } OutFor = 0.f; Bird->Free();
		Card(TEXT("Hal"), TEXT("CRANE ONE, OVER THE PAD ROAD"), TEXT("Bring the cone to the yellow ring. Slow down early, and hold still above it.")); Sub = 3; In = 0.f; HintIn = 0.f; Still = 0.f; return;
	}
	SwayMost = FMath::Max(SwayMost, static_cast<float>(Bird->Sway())); const double Off = FVector::Dist2D(At, Ring), Pace = Bird->Speed().Size(); if (In > 9.f && !(Heard & (1u << 13)) && !Talking()) { Heard |= 1u << 13; Say(TEXT("HalKendi")); }
	if (Off < 130.0 && Pace > 14.0 && !(Heard & (1u << 14)) && !Talking()) { Heard |= 1u << 14; Say(TEXT("HalIpucu")); }
	const double Tall = At.Z - Ring.Z; Still = Off < 9.0 && Pace < 1.6 && Tall > 23.0 && Tall < 60.0 ? Still + Dt : 0.f;
	if (Still > 2.5f) { Say(TEXT("HalAsili")); UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV halkanin ustunde: sapma %.1f m, yukseklik %.1f, en buyuk salinim %.1f m"), Off, Tall, SwayMost); Go(EA9Haul::Cone); }
}

void UA9Recovery::Cone_(float Dt)
{
	if (!Bird || !Shell) { Step = EA9Haul::Sky; Sub = 0; return; }
	if (Sub == 0) { if (Talking() || Line.Num()) { return; } if (UGameplayStatics::GetPlayerPawn(this, 0) == Bird) { Bird->Chair(1); } Say(TEXT("NoraAldi")); Card(TEXT("Nora"), TEXT("CRANE ONE, AFT SEAT, OVER THE YELLOW RING"), TEXT("You have the rope. Set the cone in the ring, then let go.")); Shell->Knock = 0.0; Sub = 1; In = 0.f; HintIn = 0.f; return; }
	const FVector Foot = Shell->GetActorLocation() * 0.01 - FVector(0, 0, Shell->Mid * 0.01); const double Off = FVector::Dist2D(Foot, A9Haul::Cradle); 
	// Beşiğin eğik kılavuzları koninin eteğini ortaya kaydırır: son bir metrede yakalar. Kaymanın hızı sürtünmeyle sınırlıdır (basitleştirme).
	if (Sub == 1 && Off > 0.12 && Off < 1.6 && Foot.Z < A9Haul::Cradle.Z + 1.3) { const FVector2D Way_ = (FVector2D(A9Haul::Cradle) - FVector2D(Foot)).GetSafeNormal(); Bird->Guide(Way_ * FMath::Min(0.9 * Off, 0.5), Dt); }
	const bool bIn = Bird->Rested() && Off < 0.75 && Foot.Z > A9Haul::Cradle.Z + 0.3;
	if (Sub == 1) { Hint(Dt, 45.f, TEXT("NoraIpucu")); if (bIn) { Say(TEXT("NoraOturdu")); Sub = 2; In = 0.f; } else if (Bird->Rested() && Off > 0.75 && Bird->RopeTons() < 1.0 && !Talking() && (Still += Dt) > 2.f) { Still = -30.f; Say(TEXT("NoraKacti")); } }
	if (Sub == 2 && !Bird->Load_() && Bird->Rested())
	{
		ConeOff = static_cast<float>(Off); ConeHit = static_cast<float>(Shell->Knock); if (UA9Ready* Q = UA9Ready::Get(this)) { Q->Note(TEXT("Koni"), ConeHit < 0.40f ? 1 : 2); } UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV koni besikte: sapma %.2f m, degis %.2f m/s, en buyuk salinim %.1f m"), ConeOff, ConeHit, SwayMost); if (ConeHit < 0.40f) { Say(TEXT("NoraYumusak")); } Say(TEXT("RuthSon")); Bird->Reel(4.0); Sub = 3; In = 0.f;
	}
	if (Sub == 3 && In > 4.f && !Talking() && !Line.Num())
	{
		Bird->Fly(Bird->Where() + FVector(-900.0, 60.0, 40.0), 24.0); if (AA9Bay::Get(GetWorld())) { Go(EA9Haul::Bay); } else { Finish(); }
	}
}

/** Bitiş yazısı ölçülenden gelir: iki yükün inişi, en gevşek zincir, motorun hâli, teknisyenin fişi. */
void UA9Recovery::Finish()
{
	TArray<FString> Rows; Rows.Add(Knock < 0.35 ? TEXT("The engine was set down like an egg.") : TEXT("The engine felt the landing. It is in the book.")); Rows.Add(Tight >= 3.0 ? TEXT("Four chains held all the way.") : TEXT("One chain came loose on the road.")); Rows.Add(bSaved ? TEXT("Tractor Four stopped in time. She will drive again.") : TEXT("Tractor Four boiled dry. She needs a new engine.")); Rows.Add(ConeHit < 0.40f ? TEXT("The cone came down and nobody felt it.") : TEXT("The cone came down hard. The ring has a new shape."));
	const AA9Bay* B = AA9Bay::Get(GetWorld()); if (B && B->Verdict()) { Rows.Add(B->Verdict() == 2 ? TEXT("Evi asked for one more day. She got it.") : B->Mended() ? TEXT("One plug came out on the road. Evi pushed it home.") : B->Sound() == 3 ? TEXT("Evi signed the white slip. She has read all three leads.") : TEXT("Evi signed the white slip. She did not read all three leads.")); }
	UA9FloridaCard::Tell(this, EA9Moment::Complete, FString::Printf(TEXT("agirbitti%.0f"), Began), TEXT("Heavy Recovery"), TEXT("THE PAD    14 JULY 1969"), B && B->Verdict() ? TEXT("Delivered by six people who never met in one place.") : TEXT("Delivered by five people who never met in one place."), Rows); Go(EA9Haul::Done);
}

AA9House* UA9Recovery::Own() const { for (TActorIterator<AA9House> It(GetWorld()); It; ++It) { if (It->Place == TEXT("Ev") && It->Find(TEXT("Uyku")) != INDEX_NONE) { return *It; } } return nullptr; }

void UA9Recovery::Next_(float Dt)
{
	AA9House* H = Own(); APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!H || !PC) { bSlept = true; Go(EA9Haul::Done); return; }
	const FA9Part& Bed_ = H->Parts[H->Find(TEXT("Uyku"))]; const FTransform T = H->GetActorTransform(); const FVector F = T.TransformVectorNoScale(Bed_.Axis.GetSafeNormal2D());
	if (Sub == 0) { if (PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 2.6f, FLinearColor::Black, true, true); } Sub = 1; In = 0.f; return; }
	if (Sub == 1)
	{
		if (In < 3.f) { return; } AA9Walker* W = Person(true); if (!W) { return; }
		// Gece: işin araçları sahiplerine döner. Göz kapalıyken geçen tek zaman budur.
		const bool bWas = bSlept; const int32 N = Calls; End(); Step = EA9Haul::Next; bSlept = bWas; Calls = N;
		W->GetCharacterMovement()->DisableMovement(); W->SetActorLocation(T.TransformPosition(Bed_.At + FVector(0, 0, 160.0)), false, nullptr, ETeleportType::TeleportPhysics);
		if (AA9Sky* S = AA9Sky::Get(GetWorld())) { S->Year = 1969; S->Month = 7; S->Day = 15; S->Hour = 6.9; S->Pass(0.0); }
		Sub = 2; In = 0.f; return;
	}
	if (Sub == 2)
	{
		// Yatağın yanındaki boş döşeme aranır; zemin yüklenmeden göz açılmaz.
		if (In < 1.5f) { return; } FCollisionQueryParams Q(SCENE_QUERY_STAT(A9ErtesiSabah), true, PC->GetPawn()); FCollisionQueryParams Qc(SCENE_QUERY_STAT(A9ErtesiYer), false, PC->GetPawn());
		const FVector Pillow = T.TransformPosition(Bed_.At); FVector Foot = FVector::ZeroVector; double Best = 1.0e9; int32 Tried = 0;
		for (double X = -160.0; X <= 260.0; X += 12.0) { for (double Y = -190.0; Y <= 190.0; Y += 12.0)
		{
			const FVector P = T.TransformPosition(FVector(Bed_.At.X + X, Bed_.At.Y + Y, 95.0)); if (H->RoomAt(P) != 2) { continue; } FHitResult Down; ++Tried;
			if (!GetWorld()->LineTraceSingleByChannel(Down, P + FVector(0, 0, 40.0), P - FVector(0, 0, 130.0), ECC_Visibility, Q) || FMath::Abs(T.InverseTransformPosition(Down.ImpactPoint).Z) > 14.0) { continue; }      // yatağın ya da komodinin üstü değil, döşeme
			const FVector At = Down.ImpactPoint + FVector(0, 0, 92.0); if (GetWorld()->OverlapBlockingTestByChannel(At, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(34.f, 86.f), Qc)) { continue; }
			if (const double D = FVector::Dist2D(P, Pillow); D < Best) { Best = D; Foot = Down.ImpactPoint; }
		} }
		if (Best > 1.0e8) { if (In < 25.f) { return; } UE_LOG(LogA9Haul, Error, TEXT("[A9] GOREV ertesi sabah: yatagin yaninda bos yer yok (%d nokta)"), Tried); Foot = Pillow + F * 150.0; }
		Stand(Foot, FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X)), -8.0); AA9Walker* W = Person(true); if (!W) { return; }
		W->Wake(Pillow + FVector(0, 0, 16.0), static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X))), 24.f);
		Card(TEXT("You"), TEXT("YOUR HOUSE, PORT HALCYON    15 JULY 1969"), TEXT("Six people moved an engine for you yesterday. You slept well.")); UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV ertesi sabah: uyandi, ayak yeri yastiktan %.0f cm"), Best); bSlept = true; Sub = 3; In = 0.f; return;
	}
	if (Sub == 3) { const AA9Walker* W = Person(false); if (In > (W && W->Resting() ? 30.f : 9.f)) { H->Call(true); ++Calls; Sub = 4; In = 0.f; } return; }      // telefon kalktıktan biraz sonra çalar; hâlâ yatıyorsa yarım dakika bekler
	if (Sub == 4)
	{
		if (H->Took()) { Say(TEXT("SabahRuth")); Say(TEXT("SabahPano")); Sub = 5; In = 0.f; UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV ertesi sabah: telefon acildi")); return; }
		if (H->Rings() > 12) { H->Call(false); if (Calls >= 3) { Go(EA9Haul::Done); return; } Sub = 6; In = 0.f; } return;      // açmayan oyuncunun peşine kimse düşmez
	}
	if (Sub == 5) { if (In > 2.f && !Talking() && !Line.Num()) { H->PutDown(); Go(EA9Haul::Done); } return; }
	if (Sub == 6 && In > 150.f) { H->Call(true); ++Calls; Sub = 4; In = 0.f; }
}

/** Sayı, rakam rakam ve hep aynı hızla okunur: "Zero. Point. Three. Two." */
void UA9Recovery::Count(double Value) { for (const TCHAR C : FString::Printf(TEXT("%.2f"), FMath::Clamp(Value, 0.0, 9.99))) { Say(C == TEXT('.') ? TEXT("EviNokta") : *FString::Printf(TEXT("EviSayi%c"), C)); } }

void UA9Recovery::Bay_(float Dt)
{
	AA9Bay* B = AA9Bay::Get(GetWorld()); if (!B) { Finish(); return; }
	if (Sub == 0)
	{
		if (Talking() || Line.Num() || In < 1.f) { return; } if (Bird && UGameplayStatics::GetPlayerPawn(this, 0) == Bird) { Bird->HandOver(); } AA9Walker* W = Person(true); if (!W) { return; }
		B->Receive(Knock, Bump); Stand(B->Stand(), B->Facing(), -27.0); Say(TEXT("EviGiris")); Card(TEXT("Evi Alia"), TEXT("BAY 3, RECEIVING AND INSPECTION"), TEXT("Open the box. Read what the road did to the engine.")); Sub = 1; In = 0.f; HintIn = 0.f; Told = 0; Mute = 0.0; return;
	}
	if (Sub == 1)
	{
		Hint(Dt, 22.f, TEXT("EviKutu")); if (!B->Opened() || Talking()) { return; }
		Count(B->Worst()); Say(B->Worst() < 0.35 ? TEXT("EviYumusak") : B->Worst() > 0.55 ? TEXT("EviSert") : TEXT("EviOrta")); if (B->Worst() >= 0.35) { Say(Knock >= Bump ? TEXT("EviVinc") : TEXT("EviYol")); } Say(TEXT("EviUclar")); Sub = 2; In = 0.f; HintIn = 0.f; return;
	}
	if (Sub == 2)
	{
		// Sağlam devre bir sözcükle geçer. Açık devrede önce susar: ibre kalkmaz, dört saniye boyunca kimse konuşmaz.
		if (B->Broken()) { if (Mute == 0.0) { Line.Reset(); } Mute += Dt; if (Mute > 4.0 && !(Told & 8)) { Told |= 8; Say(TEXT("EviAcik")); } HintIn = 0.f; return; }
		const int32 N = B->Sound(); if (N > (Told & 7) && !Talking()) { Told = (Told & 8) | N; HintIn = 0.f; Say((Told & 8) && B->Mended() && N == 3 ? TEXT("EviGeri") : N == 1 ? TEXT("EviBir") : N == 2 ? TEXT("EviIki") : TEXT("EviUc")); }
		if (N < 3) { Hint(Dt, 24.f, TEXT("EviIpucu")); } else if (!Talking() && !Line.Num() && In > 1.f) { Say(TEXT("EviFis")); Sub = 3; In = 0.f; HintIn = 0.f; }
		if (B->Verdict()) { Sub = 3; } return;
	}
	if (Sub == 3) { if (!B->Verdict()) { Hint(Dt, 40.f, TEXT("EviFis")); return; } if (UA9Ready* Q = UA9Ready::Get(this)) { Q->Note(TEXT("Motor"), B->Verdict()); } if (B->Verdict() == 1) { Say(TEXT("EviBeyaz")); } else { Say(TEXT("EviPembe")); } Sub = 4; In = 0.f; return; }
	if (Sub == 4 && In > 6.5f && !Talking() && !Line.Num()) { Say(TEXT("EviSoru")); Sub = 5; In = 0.f; return; }      // kalem durduktan sonra; ona kimse cevap vermez
	if (Sub == 5 && In > 6.f && !Talking() && !Line.Num()) { UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV %s"), *B->Report()); Finish(); }
}

/** Walt'ın ofisi: buharın tıslaması demliğe geçer, cümle masa telsizinde biter, telefon çalar. Ahizeyi kaldıran işi kabul etmiştir; sonra kendi ayağıyla kamyona yürür ve kapıdan çıkar. */
void UA9Recovery::Office(float Dt, AA9Garage* Bay)
{
	AA9Walker* W = Person(false); const bool bIn = Two && UGameplayStatics::GetPlayerPawn(this, 0) == Two;
	if (Sub == 0)
	{
		W = Person(true); if (!W) { return; }
		const double Yaw = Bay->GetActorRotation().Yaw; Stand(Bay->DeskEye() - FVector(0, 0, 200.0), Yaw + 9.0); W->SetActorLocation(W->GetActorLocation() + Bay->DeskEye() - W->Eye->GetComponentLocation(), false, nullptr, ETeleportType::TeleportPhysics); W->Rest(Bay->DeskEye(), static_cast<float>(Yaw + 9.0), false);
		Bay->Boil(1.f); Sub = 10; In = 0.f; return;
	}
	if (Sub == 10)      // telsiz sustu; oda bir an yalnız demliğin sesidir
	{
		if (Talking() || Line.Num() || In < 1.5f) { Quiet3 = 0.f; return; }
		Quiet3 += Dt; Bay->Boil(0.55f); if (Quiet3 > 2.2f) { Bay->Ring(true); Sub = 11; HintIn = 0.f; } return;
	}
	if (Sub == 11)
	{
		if (Bay->Answered()) { Say(TEXT("WaltTelefon")); Say(TEXT("WaltKabul")); Sub = 12; In = 0.f; UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV telefon acildi, is kabul edildi")); } return;
	}
	if (Sub == 12)
	{
		if (Talking() || Line.Num() || In < 2.f) { return; }
		Bay->HangUp(); Bay->Boil(0.f); Card(TEXT("Walt"), TEXT("WALT'S GARAGE, WEST ROAD"), TEXT("Follow the steam. Move the dead truck, take the trailer, finish the drive.")); Sub = 13; In = 0.f; HintIn = 0.f; return;
	}
	if (Sub == 13)
	{
		if (bIn) { Sub = 14; In = 0.f; } else { Hint(Dt, 50.f, TEXT("GarajIpucu")); } return;
	}
	if (!bIn) { Sub = 13; return; }
	if (In > 1.4f && Bay->Rolled(0) < 0.01f) { Bay->Roll(0, true); }      // sürücü camının yanındaki ip: kepengi kabinden de açar
	if (FVector::Dist2D(Two->GetActorLocation(), Bay->GetActorLocation()) > 2400.0) { Bay->Roll(0, false); Sub = 1; In = 0.f; HintIn = 0.f; UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV garajdan cikildi")); }
}

/** Geri yanaşma: beşinci tekerin pime göre yeri ve gereken direksiyon (-1..1). Arka dingil referanslı bisiklet modeli: yana kaçıklık ve açı birlikte söner. */
double UA9Recovery::Back(double& Far, double& Off, double& Lean) const
{
	const FTransform B = Bed->Skin->GetComponentTransform(); const FVector P = B.InverseTransformVectorNoScale(Two->Plate() - Bed->Pin()) * 0.01; const FVector N = B.InverseTransformVectorNoScale(Two->GetActorForwardVector());
	Lean = FMath::RadiansToDegrees(FMath::Atan2(N.Y, N.X)); Off = P.Y; Far = P.X; const double Pass = Far > 24.0 ? -0.5 : 0.0, Steer = FMath::Atan(4.265 * (0.50 * FMath::DegreesToRadians(Lean) - 0.062 * (Off - Pass)));      // arızalı çekici sağda durur: yanından geçerken yarım metre solda
	return FMath::Clamp(FMath::RadiansToDegrees(Steer) / 34.0, -1.0, 1.0);
}

void UA9Recovery::Hands(double Wheel, double Pedal, double Brake, bool bTrue)
{
	if (!FSlateApplication::IsInitialized()) { return; }
	auto Send = [](const FKey& Key, double Value) { FSlateApplication::Get().ProcessAnalogInputEvent(FAnalogInputEvent(Key, FModifierKeysState(), 0, false, 0, 0, static_cast<float>(Value))); };      // a9.Pad'in yolu
	// Direksiyonun ortasındaki ikinci ölü bölge kalktı (28 Aralık 22:11). Çekicilerin sınama şoförü eski, yumuşak tepkiyle ayarlanmıştı: aynı tepki burada hesaplanır, sürüşü değişmesin.
	const double Soft = FMath::Pow(FMath::Clamp((0.9 * FMath::Abs(Wheel) - 0.02) / 0.83, 0.0, 1.0), 1.5), Old = FMath::Max(0.0, (Soft - 0.1) / 0.9);
	// Kıpırtısız duran küçük çubuk, eskimiş çubuğun ortası sayılır ve silinir (A9Gamepad, Tick). El titrer: sınama şoförünün eli de titrer (29 Aralık: yüzde 17'lik düzeltmeler bir saniyede yok oluyordu).
	static float Shake = 0.006f; Shake = -Shake; const float Stick = A9Gamepad::Unshape(static_cast<float>(bTrue ? Wheel : Old < 1e-4 ? 0.0 : FMath::Sign(Wheel) * (0.02 + 0.98 * Old))); Send(EKeys::Gamepad_LeftX, FMath::Abs(Stick) > 0.01f ? Stick + Shake : Stick); Send(EKeys::Gamepad_RightTriggerAxis, Pedal); Send(EKeys::Gamepad_LeftTriggerAxis, Brake);
	bAutoHand = Wheel != 0.0 || Pedal != 0.0 || Brake != 0.0;
}
static TAutoConsoleVariable<float> CVarAgirSerit(TEXT("a9.AgirSerit"), 0.f, TEXT("Sinama soforu seridin bu kadar sagindan gider (metre): bankette duran seylere carpma denemesi."));
bool UA9Recovery::Drive(AA9HeavyTruck* Car, double To, double Side, double Kmh)
{
	Side += CVarAgirSerit.GetValueOnGameThread();
	const FVector Loc = Car->GetActorLocation(); const FVector2D At = FVector2D(Loc) * 0.01, Nose = FVector2D(Car->GetActorForwardVector()).GetSafeNormal(); const double V = Car->Pace(), S = Along(Loc), Left = To - S;
	const double Look = 9.0 + 0.8 * FMath::Max(V, 0.0); double Yaw = 0.0; const FVector G = Point(FMath::Min(S + Look, To + 12.0), &Yaw) * 0.01; const double R = FMath::DegreesToRadians(Yaw); const FVector2D Aim = FVector2D(G) + FVector2D(-FMath::Sin(R), FMath::Cos(R)) * Side;
	double Want = Kmh / 3.6; for (int32 k = 1; k < 9; ++k) { double Y0 = 0.0, Y1 = 0.0; const double D = k * 8.0; Point(S + D - 6.0, &Y0); Point(S + D + 6.0, &Y1); const double Bend = FMath::Abs(FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(Y0, Y1))) / 12.0; Want = FMath::Min(Want, FMath::Sqrt(1.1 / FMath::Max(Bend, 1e-4) + 2.0 * 0.9 * D)); }
	Want = FMath::Min(Want, FMath::Sqrt(2.0 * 0.9 * FMath::Max(Left, 0.0)));
	// Şeridin denetimi: kamyonun süpüreceği yerde duran her şey bir kez günlüğe yazılır (posta kutusu şeridin içindeydi, 28 Aralık 22:46).
	if (V > 1.0 && GetWorld()->GetTimeSeconds() > LaneAt)
	{
		LaneAt = GetWorld()->GetTimeSeconds() + 0.7f; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Serit), true, Car); if (Bed) { Q.AddIgnoredActor(Bed.Get()); }
		for (double D = 14.0; D < 74.0; D += 5.0)
		{
			double Y9 = 0.0; const FVector C = Point(S + D, &Y9); const FRotator Q9(0.0, Y9, 0.0); const FVector W = C + Q9.RotateVector(FVector(0.0, Side * 100.0, 0.0)); const double Z = Ground(W.X * 0.01, W.Y * 0.01); if (Z < -9.0e5) { continue; }
			TArray<FOverlapResult> Hit; GetWorld()->OverlapMultiByChannel(Hit, FVector(W.X, W.Y, Z + 190.0), Q9.Quaternion(), ECC_Pawn, FCollisionShape::MakeBox(FVector(250.0, 132.0, 140.0)), Q);
			for (const FOverlapResult& O : Hit) { const UPrimitiveComponent* P9 = O.GetComponent(); if (!O.bBlockingHit || !P9 || !P9->GetOwner() || P9->GetOwner() == Two.Get() || P9->GetOwner() == One.Get() || LaneSaid.Contains(P9->GetUniqueID())) { continue; } LaneSaid.Add(P9->GetUniqueID()); UE_LOG(LogA9Haul, Warning, TEXT("[A9] SERIT engel: %s / %s, yol %.0f m, yer %.1f %.1f %.1f"), *P9->GetOwner()->GetName(), *GetNameSafe(P9->IsA<UStaticMeshComponent>() ? static_cast<const UObject*>(CastChecked<UStaticMeshComponent>(P9)->GetStaticMesh()) : P9), S + D, W.X * 0.01, W.Y * 0.01, Z * 0.01); }
		}
	}
	const FVector2D T = (Aim - At).GetSafeNormal(); double Turn = FMath::Atan2(Nose.X * T.Y - Nose.Y * T.X, FVector2D::DotProduct(Nose, T));
	{ double Y9 = 0.0; const FVector C9 = Point(S, &Y9) * 0.01; const double R9 = FMath::DegreesToRadians(Y9), Out = -(At.X - C9.X) * FMath::Sin(R9) + (At.Y - C9.Y) * FMath::Cos(R9) - Side; if (FMath::Abs(FMath::FindDeltaAngleDegrees(Yaw, Y9)) < 4.0) { Turn -= FMath::Clamp(Out * 0.05, -0.14, 0.14); } }      // düz yolda yana kayıklığı da kapatır: ikinci çekici virajdan 4,5 m geniş çıkıp 150 m bankette gidiyordu (tam2, 29 Aralık)
	const bool bStop = Left < 0.6;
	Hands(FMath::Clamp(Turn * 2.4, -1.0, 1.0), bStop ? 0.0 : FMath::Clamp((Want - V) * 0.25 + 0.25, 0.0, 1.0), bStop ? (V > 0.3 ? 0.5 : 0.0) : V > Want + 0.7 && V > 1.2 ? FMath::Min(0.5, 0.12 + 0.12 * (V - Want)) : 0.0);
	// Sınama şoförü takıldı mı: neden günlüğe yazılır (29 Aralık 01:09: ikinci çekici 69 m kala durdu, pencere odağı mı yol mu bilinmiyor).
	{
		static double Since = -1.0; const double Now = GetWorld()->GetTimeSeconds(); if (bStop || V > 0.4 || Now < Since) { Since = Now; }
		if (Now - Since > 6.0) { Since = Now; UE_LOG(LogA9Haul, Warning, TEXT("[A9] SOFOR TAKILDI: yer %.1f %.1f, yol %.1f, kalan %.1f, istenen %.1f, hiz %.2f, donus %.2f, odak %d | %s"), At.X, At.Y, S, Left, Want, V, Turn, FSlateApplication::Get().IsActive() ? 1 : 0, *Car->Report()); }
	}
	return bStop && FMath::Abs(V) < 0.3;
}
/** Sınama oyuncusu. Vinç kolları konsoldaki aynı komutlarla, yol kumandayla, eller Help ile yapılır. Dorseye de geri geri kendisi yanaşır (kestirme 28 Aralık 18:05'te kalktı). */
void UA9Recovery::Play(float Dt)
{
	if (AutoKmh <= 0.0) { if (bAutoHand) { Hands(0.0, 0.0, 0.0); bAutoHand = false; } return; }
	if (Step != AutoStep) { AutoStep = Step; AutoIn = 0.f; AutoSub = 0; Hands(0.0, 0.0, 0.0); }
	AutoIn += Dt; UWorld* W = GetWorld(); auto Do = [W](const TCHAR* C) { GEngine->Exec(W, C); }; auto Next = [this]() { ++AutoSub; AutoIn = 0.f; };
	const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0);
	switch (Step)
	{
	case EA9Haul::Dawn:
	{
		AA9Farmhouse* H = AA9Farmhouse::Get(W); if (!H || Sub == 0) { return; } auto Press = [H, Me](const TCHAR* N) { H->Use(H->Find(N), Me); };
		if (Sub == 1)
		{
			static const TCHAR* const Jobs[] = { TEXT("Tokmak"), TEXT("Giysi"), TEXT("Botlar"), TEXT("LmbMutfak"), TEXT("Gaz2"), TEXT("KapiKapali"), TEXT("SeferTasi"), TEXT("Kasket"), TEXT("Demlik"), TEXT("Kupa"), TEXT("Gaz2"), TEXT("KapiOn") }; const int32 N = UE_ARRAY_COUNT(Jobs);
			if (AA9Walker* Who = Person(false)) { if (Who->Resting()) { if (AutoIn > 6.f) { Who->Rise(); AutoIn = 0.f; } return; } }
			if (AutoSub < N) { if (AutoIn > (AutoSub == 8 ? 16.f : 4.f)) { Press(Jobs[AutoSub]); Next(); } }
			else if (AutoSub < N + 10) { if (AutoIn > 1.6f) { H->Poke(AutoSub - N); Next(); } }
			else if (AutoIn > 3.f && Bike) { if (AA9Walker* Who = Person(true)) { Who->GetCharacterMovement()->SetMovementMode(MOVE_Walking); Bike->Enter(Who); } AutoIn = 0.f; }
			return;
		}
		if (Me != Bike && bAutoHand) { Hands(0.0, 0.0, 0.0); }      // sanal el, bisikletten inilince çubuğu bırakır
		if (Sub == 2) { if (Me == Bike && Ride(Dt)) { Hands(0.0, 0.0, 0.0); Bike->Leave(); } return; }
		if (Sub == 3 && AutoIn > 4.f) { AutoIn = 0.f; if (Knob.Num() > 0 && !bLocked) { Knob[0]->Take(nullptr); } else if (Knob.Num() > 1) { AA9DockHut* Hut = AA9DockHut::Get(W); if (Hut && !(Hut->Did() & AA9DockHut::Gloved)) { static const TCHAR* const Chore[] = { TEXT("KapiOn"), TEXT("Kart"), TEXT("YukKagidi"), TEXT("Baret"), TEXT("Eldiven") }; Hut->Use(Hut->Find(Chore[FMath::Min(AutoSub, 4)]), Me); Next(); } else { Knob[1]->Take(nullptr); } } } return;
	}
	case EA9Haul::Lift:
	{
		const bool bStill = Crane && !Crane->Busy() && Crane->Sway() < 0.12;
		if (AutoSub == 0 && Sub == 2 && AutoIn > 14.f) { Do(TEXT("a9.Vinc ustune")); Next(); }
		else if (AutoSub == 1 && AutoIn > 3.f && (bStill || AutoIn > 90.f)) { Do(TEXT("a9.Vinc bagla")); Next(); if (!Crane->Load_()) { Do(TEXT("a9.Vinc ustune")); AutoSub = 1; } }
		else if (AutoSub == 2 && AutoIn > 3.f) { Do(TEXT("a9.Vinc dorseye 220")); Next(); }
		else if (AutoSub == 3 && AutoIn > 3.f && (bStill || AutoIn > 150.f)) { Do(TEXT("a9.Vinc dorseye 40")); Next(); }
		else if (AutoSub == 4 && AutoIn > 3.f && (bStill || AutoIn > 60.f)) { Do(TEXT("a9.Vinc dorseye -14")); Next(); }
		else if (AutoSub == 5 && AutoIn > 3.f && (bStill || AutoIn > 40.f)) { Do(TEXT("a9.Vinc birak")); Next(); }
		else if (AutoSub == 6 && AutoIn > 14.f && Sub == 3) { UE_LOG(LogA9Haul, Warning, TEXT("[A9] GOREV oyuncu: yuk oturmadi, yeniden")); AutoSub = 4; AutoIn = 0.f; }
		return;
	}
	case EA9Haul::Tie:
		if (Me != One) { if (AutoIn > 1.6f) { AutoIn = 0.f; if (AutoSub++ == 0) { for (int32 i = 0; i < 3; ++i) { Hose->Take(nullptr); } } Help(); } }
		else if (AutoIn > 4.f) { Drive(One, 1e5, 0.0, AutoKmh); } return;
	case EA9Haul::Road: if (Beast(45.0)) { Hands(0.0, 0.0, 0.85); return; } Drive(One, 1e5, One && Along(One->GetActorLocation()) > 60.0 ? 1.9 : 0.0, AutoKmh); return;
	case EA9Haul::Steam:
		if (FMath::Abs(One->Pace()) > 0.12) { Hands(0.0, 0.0, 0.55); AutoIn = 0.f; return; }
		if (bAutoHand) { Hands(0.0, 0.0, 0.0); One->Work(TEXT("ElFreni")); } if (AutoIn > 2.5f) { AutoIn = 0.f; Help(); } return;
	case EA9Haul::Second:
	{
		if (AA9Garage* Bay = AA9Garage::Get(W); Bay && Sub >= 10)
		{
			if (Sub == 11 && AutoSub == 0 && AutoIn > 9.f) { Bay->Use(Bay->Find(TEXT("Telefon")), Me); Next(); }
			if (Sub == 13 && AutoSub == 1) { if (AA9Walker* L = Person(false)) { if (L->Resting()) { L->Rise(); } } Next(); }
			if (Sub == 13 && AutoSub == 2 && AutoIn > 3.f) { Sit(Two); Next(); }
			if (Sub == 14 && Bay->Rolled(0) > 0.98f)      // göz çizgisi boyunca dışarı, sonra yola
			{
				const FVector At = Two->GetActorLocation() * 0.01, F = Two->GetActorForwardVector(); const FVector2D Way(FRotator(0.0, Bay->TruckAt().Rotator().Yaw, 0.0).Vector()), Mid(Bay->TruckAt().GetLocation() * 0.01); const double Side = (At.X - Mid.X) * -Way.Y + (At.Y - Mid.Y) * Way.X, Off = Way.X * F.Y - Way.Y * F.X;
				Hands(FMath::Clamp(-Side * 0.35 - Off * 1.6, -1.0, 1.0), Two->Pace() < 2.2 ? 0.35 : 0.0, 0.0);
			}
			return;
		}
		if (Me != Two) { return; } const double A = Along(One->GetActorLocation()), S = Along(Two->GetActorLocation());      // dorse 15 m arkada: 60 m kala sola açılır, çekicinin 14 m önünde sağa döner
		Drive(Two, A + 13.5, S > A - 70.0 && S < A + 3.0 ? -2.4 : 1.9, FMath::Min(AutoKmh, S > A - 80.0 ? 22.0 : 60.0)); return;
	}
	case EA9Haul::Clear:
		if (Sub < 10) { if (AutoIn > 2.2f) { AutoIn = 0.f; Help(); } return; }
		if (Me != Two) { if (AutoIn > 1.5f) { Sit(Two); AutoIn = 0.f; } return; }
		if (AutoIn > 3.f) { Drive(Two, Along(Bed->GetActorLocation()) + 90.0, 5.6, 9.0); } return;
	case EA9Haul::Hitch:
		if (AutoSub > 0 && AutoIn > 60.f && !Bed->Coupled()) { UE_LOG(LogA9Haul, Warning, TEXT("[A9] GOREV oyuncu: pim tutmadi, yeniden")); AutoSub = 0; AutoIn = 0.f; }
		if (Me != Two && Bed->Tractor() != Two) { Sit(Two); AutoIn = 0.f; return; }
		if (Bed->Tractor() == Two) { if (Me != Two) { Sit(Two); return; } if (!Bed->Hosed() || Bed->LegsDown()) { Hands(0.0, 0.0, 0.0); if (AutoIn > 2.f) { AutoIn = 0.f; Help(); } return; } Drive(Two, 1e5, Along(Two->GetActorLocation()) < Along(One->GetActorLocation()) + 22.0 ? -1.7 : 1.9, FMath::Min(AutoKmh, 25.0)); return; }
		// Kestirme yok: ileri gidip hizaya girer, sonra geri geri pime yanaşır; oyuncunun yapacağı işin aynısı.
		if (AutoSub == 0) { if (AutoIn < 2.f) { Hands(0.0, 0.0, 0.5); return; } if (Drive(Two, Along(Bed->GetActorLocation()) + (Fails ? 78.0 : 62.0), 1.4, 14.0)) { double F0 = 0.0, O0 = 0.0, L0 = 0.0; Back(F0, O0, L0); if (FMath::Abs(L0) > 14.0) { ++Fails; return; } Next(); UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV oyuncu: hizada, geri basliyor")); } return; }
		if (AutoIn > 2.f) { double Far = 0.0, Off = 0.0, Lean = 0.0; double Turn_ = Back(Far, Off, Lean); if (Far < -0.35) { ++Fails; AutoSub = 0; AutoIn = 0.f; UE_LOG(LogA9Haul, Warning, TEXT("[A9] GOREV oyuncu: pimi gecti, ileri cikip yeniden")); return; }  /* direksiyon olduğu gibi: yumuşatılınca küçük düzeltmeler kayboluyor, çekici pimin 95 cm yanından geçiyordu (tam2, 29 Aralık 11:44) */ Hands(Turn_, 0.0, FMath::Abs(Two->Pace()) < (Far > 14.0 ? 1.8 : 0.7) ? 0.42 : 0.0, true); if (static_cast<int32>(AutoIn) % 5 == 0 && AutoIn - Dt < static_cast<int32>(AutoIn)) { UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV geri: pime %.1f m, yana %.2f m, aci %.1f, istenen %.2f, teker %.1f"), Far, Off, Lean, Turn_, Two->Steered()); } } else { Hands(0.0, 0.0, 0.5); } return;
	case EA9Haul::Wind:
	{
		if (!Post || Sub != 1) { return; } const int32 St = Post->Stage(); AA9Walker* L = Person(false);
		if (AutoSub == 0 && AutoIn > 5.f) { Knob[0]->Take(L); Next(); } if (AutoSub == 1 && Post->LiftGrams() > 123.0) { Knob[0]->Take(L); Next(); } if (AutoSub == 2 && St == 2 && AutoIn > 2.f) { Knob[1]->Take(L); Next(); } if (AutoSub == 3 && AutoIn > 3.f) { Post->Track(true); Knob[2]->Take(L); Next(); } return;
	}
	case EA9Haul::Sky:
		if (Sub != 3 || !Bird) { return; } Bird->Fly(A9Haul::Cradle + FVector(0, 0, 30.0), 22.0, 0.0); return;
	case EA9Haul::Cone:
	{
		if (!Bird || !Shell || Sub == 0) { return; } if (Sub == 1) { const FVector2D Miss = FVector2D(A9Haul::Cradle) - FVector2D(Shell->GetActorLocation() * 0.01); if (!Bird->Rested() && AutoIn > 3.f) { Trim += Miss * 0.12 * Dt; Trim = Trim.GetClampedToMaxSize(4.0); } Bird->Fly(A9Haul::Cradle + FVector(Trim.X, Trim.Y, 30.0), 6.0, 0.0); if (Bird->Rested() && AutoIn > 30.f && FVector::Dist2D(Shell->GetActorLocation() * 0.01, A9Haul::Cradle) > 0.75) { UE_LOG(LogA9Haul, Display, TEXT("[A9] GOREV koni iskaladi %.2f m, yeniden"), FVector::Dist2D(Shell->GetActorLocation() * 0.01, A9Haul::Cradle)); Bird->Reel(12.0); AutoIn = -10.f; } else if (AutoIn > 8.f && Bird->Sway() < 0.35) { Bird->Reel(30.0 + 2.6 - 0.87 - Shell->Ring * 0.01 - A9Haul::Seat + 0.5 + 0.12 * FMath::Max(0.0, AutoIn - 22.0)); } }
		if (Sub == 2 && In > 3.f) { Bird->Free(); Bird->Drop(); } return;
	}
	case EA9Haul::Bay:
	{
		AA9Bay* B = AA9Bay::Get(GetWorld()); if (!B || Sub == 0) { return; } bool bDid = false; auto Press = [B, Me, &bDid](const TCHAR* N) { B->Use(B->Find(N), Me); bDid = true; };
		if (Sub == 1 && AutoSub == 0 && In > 9.f) { Press(TEXT("Kaydedici")); } if (Sub == 2 && In > 6.f && AutoIn > 5.f && !Talking()) { for (int32 k = 0; k < 3; ++k) { if (B->Reading(k) == 2 ? (Told & 8) != 0 : B->Reading(k) == 0) { Press(*FString::Printf(TEXT("Kf%d"), k)); break; } } } if (Sub == 3 && In > 9.f && AutoSub < 90 && !Talking()) { Stand(B->Desk(), B->GetActorRotation().Yaw + 90.0, -34.0); Press(TEXT("FisBeyaz")); }
		if (bDid) { Next(); } return;
	}
	case EA9Haul::Home:
	{
		if (Sub >= 2) { Hands(0.0, 0.0, 0.0); return; } const double Past = Along(Two->GetActorLocation()) - Along(One->GetActorLocation()); if (Drive(Two, Along(FVector(A9Haul::Drop * 100.0, 0.0)) + 7.8, Past < 22.0 ? -1.7 : 0.0, FMath::Min(AutoKmh, 55.0)) && AutoSub == 0) { Two->Work(TEXT("ElFreni")); Next(); } return;
	}
	case EA9Haul::Next:
	{
		// Ertesi sabah: yataktan kalkar, telefon çalınca ahizeyi kaldırır; kapatmak Ruth'a kalır.
		AA9House* H = Own(); AA9Walker* Who = Person(false); if (!H || !Who) { return; }
		if (Sub == 3 && Who->Resting() && AutoIn > 8.f) { Who->Rise(); AutoIn = 0.f; return; }
		if (Sub == 4 && H->Rings() >= 2 && !H->Took()) { H->Use(H->Find(TEXT("Telefon")), Me); }
		return;
	}
	default: return;
	}
}

/** Zincir yalnız çeker: gerilince yay ve sönüm, gevşekken sıfır. Kuvvet iki araca kancaların takıldığı yerden verilir. */
void UA9Recovery::Haul_(float Dt)
{
	if (!bTow || !One || !Two || Dt <= 0.f) { return; }
	const FVector A = Two->Skin->GetComponentTransform().TransformPosition(TowA), B = One->Skin->GetComponentTransform().TransformPosition(TowB), D = A - B; const double Far = FMath::Max(D.Size(), 1.0), Rate = (Far - TowWas) * 0.01 / Dt, Over = (Far - TowLong) * 0.01; TowWas = Far;
	const double Want = Over > 0.0 ? FMath::Clamp(140000.0 * Over + 30000.0 * Rate, 0.0, 60000.0) : 0.0; if (Want > 4000.0 && TowN < 400.0) { A9Haul::Hit(this, TEXT("Zincir"), (A + B) * 0.5, FMath::Clamp(static_cast<float>(Want / 40000.0), 0.25f, 1.f), 0.9f); }
	TowN = FMath::FInterpTo(TowN, Want, static_cast<double>(Dt), 18.0);
	if (TowN > 1.0) { const FVector P = D / Far * TowN * 100.0; if (!One->Body->IsAnyRigidBodyAwake()) { One->Body->WakeAllRigidBodies(); } One->Body->AddForceAtLocation(P, B); Two->Body->AddForceAtLocation(-P, A); }
	const FVector L = One->Skin->GetComponentTransform().InverseTransformVectorNoScale(D); One->Led = FMath::Clamp(static_cast<float>(FMath::Atan2(L.Y, FMath::Max(L.X, 1.0)) * 1.6), -1.f, 1.f);
	if (TowLine) { TowLine->Between(A, B, TowLong - Far); }
}

/** Sınama: araçları yolun buhar yerinde (1817 m) kurar ve o bölümün kaydından uyanır. */
/** Sınama: atlanan adımda arızalı kamyonun yolda duracağı yer, m (a9.Agir adim 6 965). */
static double GJumpAt = 0.0;
void UA9Recovery::Jump(int32 To)
{
	if (To == static_cast<int32>(EA9Haul::Next)) { UA9FloridaSave* M = NewObject<UA9FloridaSave>(); M->Parts.Add(TEXT("Gorev/Agir"), To); Resume(*M); return; }
	UA9FloridaSave* K = NewObject<UA9FloridaSave>(); const EA9Haul S = static_cast<EA9Haul>(FMath::Clamp(To, 2, 13)); double Yaw = 0.0; const FVector P0 = Point(GJumpAt > 0.0 ? GJumpAt : S == EA9Haul::Road ? 780.0 : 1817.0, &Yaw); const FRotator F(0.0, Yaw, 0.0); const FVector X = F.RotateVector(FVector::ForwardVector), Y = F.RotateVector(FVector::RightVector);
	const double Z = Ground(P0.X * 0.01, P0.Y * 0.01), Zg = Z < -9.0e5 ? 300.0 : Z; const FVector Bir = P0 + Y * 190.0 + FVector(0, 0, Zg + 105.0), Dorse = P0 + Y * 190.0 - X * 780.0 + FVector(0, 0, Zg + 85.0), Yuk = Dorse + X * (602.5 - 422.0) + FVector(0, 0, -83.0 + 303.6);
	auto N = [K](const TCHAR* A, int32 V) { K->Parts.Add(FString(TEXT("Gorev/Agir/")) + A, V); }; K->Parts.Add(TEXT("Gorev/Agir"), static_cast<int32>(S));
	N(TEXT("Degis"), 32); N(TEXT("Zincir"), 40); N(TEXT("Kurtuldu"), 1); N(TEXT("Kelepce"), 1); N(TEXT("Su"), S == EA9Haul::Road ? 80 : 96); N(TEXT("Bagli"), S < EA9Haul::Hitch ? 1 : S >= EA9Haul::Home ? 2 : 0); N(TEXT("Hortum"), S != EA9Haul::Hitch); N(TEXT("Ayak"), S == EA9Haul::Hitch); for (int32 i = 0; i < 4; ++i) { N(*FString::Printf(TEXT("Dis%d"), i), 40); }
	const FVector Ileri = S >= EA9Haul::Hitch ? X * 2900.0 + Y * 420.0 : FVector::ZeroVector;
	K->Cars.Add(TEXT("Gorev/Bir"), FTransform(F, Bir + Ileri)); K->Cars.Add(TEXT("Gorev/Iki"), FTransform(F, S == EA9Haul::Second ? Bir - X * 9000.0 + Y * 70.0 : S >= EA9Haul::Home ? Bir : Bir + X * 1350.0)); const FVector Geri = X * (S == EA9Haul::Hitch ? 0.0 : -110.0); K->Cars.Add(TEXT("Gorev/Dorse"), FTransform(F, Dorse + Geri)); K->Cars.Add(TEXT("Gorev/Yuk"), FTransform(F, Yuk + Geri)); Resume(*K);
}

/** Sınama eli. Dünyadaki işi oyuncunun kullandığı aynı işlevlerle yapar; adımı kendisi geçirmez. */
void UA9Recovery::Help()
{
	APawn* P = UGameplayStatics::GetPlayerPawn(this, 0); AA9Walker* W = Cast<AA9Walker>(P);
	switch (Step)
	{
	case EA9Haul::Tie:
		for (AA9TieDown* C : Chain) { if (C->Pull < 4.f) { C->Take(W); return; } }
		if (!Bed->Hosed()) { Bed->Work(TEXT("hortum")); return; } if (Bed->LegsDown()) { Bed->Work(TEXT("ayak")); return; }
		if (W) { Sit(One); } return;
	case EA9Haul::Steam: if (Wedge.Num() == 2 && !Wedge[0]->Count) { if (FMath::Abs(One->Pace()) < 0.15) { Wedge[0]->Take(W); Wedge[1]->Take(W); } return; } One->Work(TEXT("Telsiz_El")); return;
	case EA9Haul::Clear: if (Bed->Coupled()) { if (!Bed->LegsDown()) { Bed->Work(TEXT("ayak")); } else if (Bed->Hosed()) { Bed->Work(TEXT("hortum")); } else { Bed->Work(TEXT("pim")); } return; } if (Sub < 10 && TowEye) { TowEye->Take(W); } return;
	case EA9Haul::Hitch: if (Bed->Coupled()) { if (!Bed->Hosed()) { Bed->Work(TEXT("hortum")); } else if (Bed->LegsDown()) { Bed->Work(TEXT("ayak")); } } return;
	default: return;
	}
}

FString UA9Recovery::State() const
{
	FString S = FString::Printf(TEXT("GOREV %s %d, %.0f sn, degis %.2f, zincir %.1f, kelepce %d, yol %.0f m"), A9Haul::Names[static_cast<int32>(Step)], Sub, In, Knock, Tight, bClamp ? 1 : 0, Farthest);
	if (One) { S += FString::Printf(TEXT(" | cekici1 yer %.1f %.1f su %.1f C hiz %.1f"), One->GetActorLocation().X * 0.01, One->GetActorLocation().Y * 0.01, One->WaterC(), One->Pace()); }
	if (Two) { S += FString::Printf(TEXT(" | cekici2 yer %.1f %.1f z %.2f yalpa %.1f hiz %.1f"), Two->GetActorLocation().X * 0.01, Two->GetActorLocation().Y * 0.01, Two->GetActorLocation().Z * 0.01, Two->GetActorRotation().Roll, Two->Pace()); }
	if (bTow) { S += FString::Printf(TEXT(" | zincir cekisi %.1f kN, acilan %.1f m"), TowN * 0.001, (FVector::Dist2D(One->GetActorLocation(), Bed->GetActorLocation()) - Farthest) * 0.01); }
	if (Bed) { S += FString::Printf(TEXT(" | dorse yer %.1f %.1f bagli %d hortum %d ayak %d"), Bed->GetActorLocation().X * 0.01, Bed->GetActorLocation().Y * 0.01, Bed->Coupled() ? 1 : 0, Bed->Hosed() ? 1 : 0, Bed->LegsDown() ? 1 : 0); }
	return S;
}

static FAutoConsoleCommandWithWorldAndArgs GHaul(TEXT("a9.Agir"), TEXT("Agir Kurtarma: a9.Agir basla | durum | yap | bitir"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	UA9Recovery* G = W ? W->GetSubsystem<UA9Recovery>() : nullptr; if (!G || !A.Num()) { UE_LOG(LogA9Haul, Warning, TEXT("[A9] GOREV bu haritada yok")); return; }
	if (A[0] == TEXT("basla")) { G->Begin(); } else if (A[0] == TEXT("yap")) { G->Help(); } else if (A[0] == TEXT("kayit")) { UA9FloridaSave* B = NewObject<UA9FloridaSave>(); G->Remember(*B); G->Resume(*B); } else if (A[0] == TEXT("adim") && A.Num() > 1) { GJumpAt = A.Num() > 2 ? FCString::Atod(*A[2]) : 0.0; if (FCString::Atoi(*A[1]) == 1) { G->BeginCrane(); } else { G->Jump(FCString::Atoi(*A[1])); } } else if (A[0] == TEXT("bitir")) { G->End(); } else if (A[0] == TEXT("oyna")) { G->AutoKmh = A.Num() > 1 ? FCString::Atod(*A[1]) : 40.0; if (!G->Running() && G->AutoKmh > 0.0) { G->Begin(); } }
	UE_LOG(LogA9Haul, Display, TEXT("[A9] %s"), *G->State());
}));
