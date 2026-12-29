// A9Ready.cpp : bkz. A9Ready.h
#include "Florida/A9Ready.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Ears.h"
#include "Florida/A9FloridaSave.h"
#include "Florida/A9House.h"
#include "Florida/A9Loose.h"
#include "Florida/A9Recovery.h"
#include "Florida/A9Siren.h"
#include "Florida/A9Sky.h"
#include "Florida/A9Walker.h"
#include "Florida/A9WindStation.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "Sound/SoundBase.h"
#include "UI/A9Subtitle.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Ready, Log, All);

namespace A9ReadyRows
{
	/** Satır: kaydın adı (boşsa işin yeri daha kurulmadı) ve kâğıtta yazanlar (bekliyor, tamam, yeniden, kapalı). Metinler Tools/a9_hp_pano.py ile aynıdır. */
	struct FRow { const TCHAR* Id; const TCHAR* Name; const TCHAR* Text[4]; };
	const FRow Rows[7] = {
		{ TEXT("Motor"), TEXT("Main engine"), { TEXT("On the road. Ask for Eddie."), TEXT("Received, opened, read."), TEXT("On hold. One more day."), TEXT("") } },
		{ TEXT("Ruzgar"), TEXT("Winds aloft"), { TEXT("No balloon, no wind, no launch."), TEXT("Read all the way up."), TEXT("Two readings is a rumor. Fly another."), TEXT("") } },
		{ TEXT(""), TEXT("Crew medical"), { TEXT(""), TEXT(""), TEXT(""), TEXT("The doctor is hired. His chair is not here yet.") } },
		{ TEXT(""), TEXT("Landing practice"), { TEXT(""), TEXT(""), TEXT(""), TEXT("Simulator on order since March.") } },
		{ TEXT("Koni"), TEXT("Nose cone"), { TEXT("Last seen under a helicopter."), TEXT("In the ring. Nobody felt it."), TEXT("In the ring. The ring felt it."), TEXT("") } },
		{ TEXT("Siren"), TEXT("Warning siren"), { TEXT("Not tested. The dogs are grateful."), TEXT("Heard in three counties."), TEXT(""), TEXT("") } },
		{ TEXT(""), TEXT("Countdown rehearsal"), { TEXT(""), TEXT(""), TEXT(""), TEXT("Needs the six above.") } } };
	const double Lines[7] = { 46.11, 30.6, 14.98, -0.53, -16.15, -31.66, -47.17 }, Bulbs[3] = { -32.3, -19.65, -6.69 }, PaperX = 26.82, PaperUp = 4.04;      // Kaynak_Varliklar/Florida/Hazirlik/pano.json, cm
	const FVector Cradle(69000.0, -77200.0, 233.0);      // koninin halkası (A9Recovery.cpp)
	USoundBase* Sound(const TCHAR* N) { const FString P = FString(TEXT("/Game/Florida/AgirKurtarma/Ses/SW_AK_")) + N; USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%s_%d"), *P, FMath::RandRange(1, 3)), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!S) { S = LoadObject<USoundBase>(nullptr, *P, nullptr, LOAD_NoWarn | LOAD_Quiet); } return S ? S : LoadObject<USoundBase>(nullptr, *(FString(TEXT("/Game/Florida/Kamyonet/Ses/SW_MP_")) + N), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	void Hit(const UObject* C, const TCHAR* N, const FVector& At, float V, float P = 1.f) { UA9Ears* E = UA9Ears::Get(C); USoundBase* S = Sound(N); if (E && S) { E->Strike(S, At, V, P * FMath::FRandRange(0.97f, 1.03f)); } else if (!S) { UE_LOG(LogA9Ready, Error, TEXT("[A9] EKSIK SES: %s"), N); } }
	int32 Day(const UObject* C) { const UWorld* W = C ? C->GetWorld() : nullptr; const AA9Sky* S = AA9Sky::Get(W); return S ? S->Year * 372 + S->Month * 31 + S->Day : 0; }
}

// ---------------------------------------------------------------- kayıt
bool UA9Ready::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer); return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld() && W->GetOutermost()->GetName().Contains(TEXT("Florida"));
}
TStatId UA9Ready::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9Ready, STATGROUP_Tickables); }
UA9Ready* UA9Ready::Get(const UObject* C) { const UWorld* W = C ? C->GetWorld() : nullptr; return W ? W->GetSubsystem<UA9Ready>() : nullptr; }

void UA9Ready::Note(const TCHAR* Id, int32 V)
{
	int32& Now = Fact.FindOrAdd(Id); if (Now == Done || V == Now) { return; } Now = V; Since.Add(Id, A9ReadyRows::Day(this)); UE_LOG(LogA9Ready, Display, TEXT("[A9] HAZIRLIK %s"), *Report());
}

int32 UA9Ready::State(int32 Row) const
{
	if (Row < 0 || Row >= Rows) { return Closed; } const TCHAR* Id = A9ReadyRows::Rows[Row].Id; if (!*Id) { return Closed; } const int32* V = Fact.Find(Id); return V ? *V : Waiting;
}
int32 UA9Ready::Percent() const { int32 N = 0; for (int32 i = 0; i < Rows; ++i) { N += State(i) == Done ? 1 : 0; } return FMath::RoundToInt(100.f * N / static_cast<int32>(Rows)); }
bool UA9Ready::Go() const { for (int32 i = 0; i < Rows; ++i) { if (State(i) != Done) { return false; } } return true; }

FText UA9Ready::Words(int32 Row, int32 St)
{
	if (Row < 0 || Row >= Rows || St < 0 || St > 3) { return FText::GetEmpty(); } const A9ReadyRows::FRow& R = A9ReadyRows::Rows[Row];
	return FText::FromString(A9Language::T(R.Name) + TEXT(". ") + A9Language::T(R.Text[St]));
}

FString UA9Ready::Report() const
{
	FString S = FString::Printf(TEXT("yuzde %d:"), Percent()); for (int32 i = 0; i < Rows; ++i) { S += FString::Printf(TEXT(" %s=%d"), A9ReadyRows::Rows[i].Name, State(i)); } return S;
}

void UA9Ready::Remember(UA9FloridaSave& B) const { for (const TPair<FString, int32>& F : Fact) { B.Parts.Add(TEXT("Hazir/") + F.Key, F.Value); B.Parts.Add(TEXT("HazirGun/") + F.Key, Since.FindRef(F.Key)); } }
void UA9Ready::Restore(const UA9FloridaSave& B)
{
	Fact.Reset(); Since.Reset(); for (const A9ReadyRows::FRow& R : A9ReadyRows::Rows) { if (const int32* V = *R.Id ? B.Parts.Find(FString(TEXT("Hazir/")) + R.Id) : nullptr) { Fact.Add(R.Id, *V); Since.Add(R.Id, B.Parts.FindRef(FString(TEXT("HazirGun/")) + R.Id)); } }
	UE_LOG(LogA9Ready, Display, TEXT("[A9] HAZIRLIK kayittan, %s"), *Report());
}

void UA9Ready::Tick(float Dt)
{
	Super::Tick(Dt); const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0); if (!Me) { return; }
	// Uyarı sireni: oyuncu duyacak yerdeyken on saniye döndüyse sınanmıştır.
	if (State(5) != Done) { bool bOn = false; for (TActorIterator<AA9Siren> It(GetWorld()); It; ++It) { bOn |= It->Running() && FVector::Dist2D(It->GetActorLocation(), Me->GetActorLocation()) < 40000.0; } Heard = bOn ? Heard + Dt : FMath::Max(Heard - Dt, 0.f); if (Heard > 10.f) { Note(TEXT("Siren"), Done); } }
	if ((LookIn -= Dt) > 0.f) { return; } LookIn = 1.f;
	// Bekletilen motor: Evi bir gün istedi. Gün dönünce fişi beyaza çevirir.
	if (State(0) == Again && A9ReadyRows::Day(this) > Since.FindRef(TEXT("Motor"))) { Fact.Add(TEXT("Motor"), Done); UE_LOG(LogA9Ready, Display, TEXT("[A9] HAZIRLIK motorun bekleme gunu doldu, %s"), *Report()); }
	const UA9Recovery* Haul = UA9Recovery::Get(this); if (Haul && Haul->Running()) { return; }      // yeniden yapılacak işler görev bitince açılır
	if (State(1) == Again) { Balloon(); }
	if (State(4) == Again) { Ring(); }
}

/** Eksik rüzgâr okuması: direğin dibinde yeni bir balon bekler. */
void UA9Ready::Balloon()
{
	if (IsValid(Post))
	{
		if (Post->Stage() != 4) { return; } const bool bGood = Post->Marks() >= 3; Post->Look(false); if (bGood) { Note(TEXT("Ruzgar"), Done); return; }
		for (AA9Handy* A : Hand) { if (IsValid(A)) { A->Destroy(); } } Hand.Reset(); Post->Destroy(); Post = nullptr; LookIn = 6.f; return;      // yine kaçtı: bir balon daha
	}
	const FVector2D At(70600.0, -75400.0); const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0); if (!Me || FVector2D::Distance(FVector2D(Me->GetActorLocation()), At) > 20000.0) { return; }
	FHitResult H; if (!GetWorld()->LineTraceSingleByChannel(H, FVector(At, 6000.0), FVector(At, -3000.0), ECC_Visibility)) { return; }
	FActorSpawnParameters Q; Q.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; Post = GetWorld()->SpawnActor<AA9WindStation>(H.ImpactPoint, FRotator(0.0, 200.0, 0.0), Q); if (!Post) { return; }
	auto Spot = [this](const FVector& L, const FVector& Half, TFunction<void(AA9Handy*)> Do) { AA9Handy* A = GetWorld()->SpawnActor<AA9Handy>(); A->Box->SetBoxExtent(Half); A->Do = MoveTemp(Do); A->SetActorLocation(Post->GetActorTransform().TransformPosition(L)); Hand.Add(A); };
	Spot(FVector(-115, -75, 160), FVector(20, 20, 26), [this](AA9Handy*) { if (Post) { Post->Valve(); } }); Spot(FVector(-68, -53, 125), FVector(22, 22, 30), [this](AA9Handy*) { if (Post) { Post->Release(); } }); Spot(FVector(-4, 0, 150), FVector(16, 16, 20), [this](AA9Handy*) { if (Post) { Post->Look(!Post->Looking()); } });
	UE_LOG(LogA9Ready, Display, TEXT("[A9] HAZIRLIK yeni balon hazir"));
}

/** Sert inen koninin eğdiği halka: üç eziği elinde çekiç olan doğrultur, her biri üç vuruş. */
void UA9Ready::Ring()
{
	if (Dent.Num()) { int32 Flat = 0; for (AA9Handy* A : Dent) { Flat += !IsValid(A) || A->Count >= 3 ? 1 : 0; } if (Flat == Dent.Num()) { for (AA9Handy* A : Dent) { if (IsValid(A)) { A->Destroy(); } } Dent.Reset(); Note(TEXT("Koni"), Done); } return; }
	const APawn* Me = UGameplayStatics::GetPlayerPawn(this, 0); if (!Me || FVector::Dist2D(Me->GetActorLocation(), A9ReadyRows::Cradle) > 15000.0) { return; }
	for (int32 k = 0; k < 3; ++k)
	{
		const double T = UE_DOUBLE_TWO_PI * (k / 3.0 + 0.11); AA9Handy* A = GetWorld()->SpawnActor<AA9Handy>(); A->Box->SetBoxExtent(FVector(34.0)); A->SetActorLocation(A9ReadyRows::Cradle + FVector(205.0 * FMath::Cos(T), 205.0 * FMath::Sin(T), 70.0));
		A->Do = [](AA9Handy* D)
		{
			const AA9Walker* W = Cast<AA9Walker>(UGameplayStatics::GetPlayerPawn(D, 0)); const AA9Loose* L = W ? W->Holding() : nullptr; const bool bHammer = L && L->Key().ToString().Contains(TEXT("Cekic")); if (D->Count >= 3) { return; }
			if (!bHammer) { A9ReadyRows::Hit(D, TEXT("Tik"), D->GetActorLocation(), 0.5f, 0.7f); return; } ++D->Count; A9ReadyRows::Hit(D, TEXT("Zincir"), D->GetActorLocation(), 1.f, 0.72f + 0.10f * D->Count);
		};
		Dent.Add(A);
	}
}

// ---------------------------------------------------------------- pano
AA9ReadyBoard::AA9ReadyBoard()
{
	PrimaryActorTick.bCanEverTick = true; Root = CreateDefaultSubobject<USceneComponent>(TEXT("Kok")); RootComponent = Root;
}

AA9ReadyBoard* AA9ReadyBoard::Hang(AA9House* In, const FVector& Local, double Yaw)
{
	if (!In) { return nullptr; } const FTransform T = FTransform(FRotator(0.0, Yaw, 0.0), Local) * In->GetActorTransform(); AA9ReadyBoard* B = In->GetWorld()->SpawnActor<AA9ReadyBoard>(T.GetLocation(), T.Rotator()); if (!B) { return nullptr; }
	int32 Lost = 0; auto Part = [B, In, &Lost](const FString& N, const FVector& At, bool bHard, bool bRoom)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Florida/Kasaba/Hazirlik/SM_HP_%s.SM_HP_%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { ++Lost; UE_LOG(LogA9Ready, Error, TEXT("[A9] EKSIK MODEL: SM_HP_%s"), *N); }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(B); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(B->Root); C->SetStaticMesh(M); C->SetRelativeLocation(At); C->SetCollisionProfileName(bHard ? TEXT("BlockAll") : TEXT("NoCollision")); C->SetCastShadow(false); C->SetCachedMaxDrawDistance(5000.f); C->RegisterComponent(); if (M && bRoom) { In->Dress(C, true); } return C;
	};
	Part(TEXT("Pano"), FVector::ZeroVector, true, true); const FLinearColor Glass[3] = { FLinearColor(0.02f, 0.42f, 0.10f), FLinearColor(0.80f, 0.27f, 0.02f), FLinearColor(0.52f, 0.015f, 0.015f) };
	for (int32 r = 0; r < 7; ++r)
	{
		for (int32 k = 0; k < 3; ++k) { UStaticMeshComponent* C = Part(TEXT("Lamba"), FVector(A9ReadyRows::Bulbs[k], 1.2, A9ReadyRows::Lines[r]), false, false); C->SetCustomPrimitiveDataFloat(0, Glass[k].R); C->SetCustomPrimitiveDataFloat(1, Glass[k].G); C->SetCustomPrimitiveDataFloat(2, Glass[k].B); C->SetCustomPrimitiveDataFloat(3, 0.f); B->Lamp.Add(C); }
		const FVector At(A9ReadyRows::PaperX, 0.0, A9ReadyRows::Lines[r] + A9ReadyRows::PaperUp); Part(TEXT("Klips"), At, false, true); UStaticMeshComponent* S = Part(FString::Printf(TEXT("K%d%d"), r, *A9ReadyRows::Rows[r].Id ? 0 : 3), At, false, true); B->Sheet.Add(S);
		AA9Handy* H = In->GetWorld()->SpawnActor<AA9Handy>(); H->Box->SetBoxExtent(FVector(13.0, 5.0, 7.0)); H->SetActorLocationAndRotation(B->GetActorTransform().TransformPosition(At + FVector(0.0, 3.0, -5.0)), B->GetActorRotation()); H->Do = [B, r](AA9Handy*) { if (IsValid(B)) { B->Read(r); } }; B->Hand.Add(H);
	}
	UE_LOG(LogA9Ready, Display, TEXT("[A9] HAZIRLIK panosu asildi, %d modeli yok"), Lost); return B;
}

void AA9ReadyBoard::Read(int32 Row)
{
	if (Held >= 0) { bDown = true; A9ReadyRows::Hit(this, TEXT("CvKagit"), GetActorLocation(), 0.5f, 1.05f); return; } const UA9Ready* R = UA9Ready::Get(this); if (!R || !Sheet.IsValidIndex(Row)) { return; }
	Held = Row; Up = 0.f; Long = 0.f; bDown = false; A9ReadyRows::Hit(this, TEXT("CvKagit"), GetActorLocation(), 0.6f); const FString W = UA9Ready::Words(Row, R->State(Row)).ToString(); UA9SubtitleSubsystem::Say(this, TEXT("pano"), A9Subs::EVoice::Narrator, FString(), W, 2.4f + W.Len() * 0.05f); UE_LOG(LogA9Ready, Display, TEXT("[A9] HAZIRLIK kagidi okundu: %s"), *W);
}

void AA9ReadyBoard::Tick(float Dt)
{
	Super::Tick(Dt); Dt = FMath::Min(Dt, 0.05f); Clock += Dt; const UA9Ready* R = UA9Ready::Get(this); if (!R) { return; }
	for (int32 r = 0; r < 7 && r < Sheet.Num(); ++r)
	{
		const int32 S = R->State(r);
		if (S != Shown[r])      // yeni kâğıt klipse girer
		{
			const bool bFirst = Shown[r] < 0; Shown[r] = S; if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Florida/Kasaba/Hazirlik/SM_HP_K%d%d.SM_HP_K%d%d"), r, S, r, S), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UMaterialInterface* Was = Sheet[r]->GetMaterial(0); Sheet[r]->SetStaticMesh(M); Sheet[r]->SetMaterial(0, Was); }
			if (!bFirst) { A9ReadyRows::Hit(this, TEXT("CvKagit"), Sheet[r]->GetComponentLocation(), 0.7f); A9ReadyRows::Hit(this, TEXT("Tik"), Sheet[r]->GetComponentLocation(), 0.5f, 1.4f); }
		}
		// Lamba telinin ısınması ve soğuması; yeniden yapılacak iş ağır ağır yanıp söner.
		for (int32 k = 0; k < 3; ++k) { const bool bOn = (k == 0 && S == UA9Ready::Done) || (k == 1 && S == UA9Ready::Waiting) || (k == 2 && S == UA9Ready::Again && FMath::Fmod(Clock, 1.6f) < 0.9f); float& G = Glow[r * 3 + k]; G = FMath::FInterpTo(G, bOn ? 1.f : 0.f, Dt, bOn ? 14.f : 8.f); if (Lamp.IsValidIndex(r * 3 + k)) { Lamp[r * 3 + k]->SetCustomPrimitiveDataFloat(3, G); } }
	}
	if (Held < 0) { return; } const APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager) { return; }
	Long += Dt; const FVector E = PC->PlayerCameraManager->GetCameraLocation(); if (Long > 7.f || FVector::Dist(E, GetActorLocation()) > 320.0) { bDown = true; }
	Up = FMath::Clamp(Up + (bDown ? -Dt : Dt) / 0.45f, 0.f, 1.f); const FRotator Q = PC->PlayerCameraManager->GetCameraRotation(); const FVector F = Q.Vector(), Z = FRotationMatrix(Q).GetUnitAxis(EAxis::Z);
	const FTransform Eye(FRotationMatrix::MakeFromYZ(-F, Z).ToQuat(), E + F * 27.0 + Z * 5.4), Home = FTransform(FVector(A9ReadyRows::PaperX, 0.0, A9ReadyRows::Lines[Held] + A9ReadyRows::PaperUp)) * GetActorTransform(); FTransform Now; Now.Blend(Home, Eye, FMath::SmoothStep(0.f, 1.f, Up)); Sheet[Held]->SetWorldTransform(Now);
	if (bDown && Up <= 0.f) { Held = -1; }
}

static FAutoConsoleCommandWithWorldAndArgs GReady(TEXT("a9.Hazirlik"), TEXT("Ay hazirligi: a9.Hazirlik durum | yaz <Motor|Ruzgar|Koni|Siren> <1|2> | oku <satir>"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	UA9Ready* R = W ? W->GetSubsystem<UA9Ready>() : nullptr; if (!R) { return; }
	if (A.Num() > 2 && A[0] == TEXT("yaz")) { R->Note(*A[1], FCString::Atoi(*A[2])); } else if (A.Num() > 1 && A[0] == TEXT("oku")) { for (TActorIterator<AA9ReadyBoard> It(W); It; ++It) { It->Read(FCString::Atoi(*A[1])); } }
	UE_LOG(LogA9Ready, Display, TEXT("[A9] HAZIRLIK %s"), *R->Report());
}));
