#include "Florida/A9Mailbox.h"
#include "Florida/A9Car.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Loose.h"
#include "Florida/A9Paper.h"
#include "Florida/A9Recovery.h"
#include "Florida/A9Sky.h"
#include "Florida/A9Walker.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Mail, Log, All);

namespace A9Mail
{
	const TCHAR* const Home = TEXT("/Game/Florida/Posta/");
	/** Mektup, kimin, hangi gün (Temmuz 1969). 2 numara Daniel'in cevabıdır: Earl'ün mektubu yola çıktıktan altı gün sonra gelir (Ohio'ya gidiş geliş, KABUL). */
	struct FLetter { const TCHAR* To; int32 Day; };
	const FLetter Letters[6] = { { TEXT("Earl"), 14 }, { TEXT("Earl"), 15 }, { TEXT("Earl"), -6 }, { TEXT("Ev"), 14 }, { TEXT("Ev"), 15 }, { TEXT("Ev"), 16 } };
	constexpr double Hour[2] = { 10.3, 10.9 };      // postacı önce şehre, sonra köprünün ötesine uğrar
	const FVector Pivot(-6.5, -9.9, 9.2), Inside(-11.0, 0.0, 0.75);
	UStaticMesh* Mesh(const FString& N) { UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(Home) + TEXT("SM_PK_") + N), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9Mail, Error, TEXT("[A9] EKSIK MODEL: SM_PK_%s"), *N); } return M; }
	int32 Serial(const AA9Sky* S) { static const int32 Cum[12] = { 0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334 }; return (S->Year - 1969) * 365 + Cum[FMath::Clamp(S->Month - 1, 0, 11)] + S->Day; }
	constexpr int32 July = 181;
}

AA9Mailbox::AA9Mailbox()
{
	PrimaryActorTick.bCanEverTick = true;
	auto Make = [this](const TCHAR* N) { UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(N); C->SetMobility(EComponentMobility::Movable); C->SetCachedMaxDrawDistance(9000.f); return C; };
	Shell = Make(TEXT("Govde")); RootComponent = Shell; Shell->SetCollisionProfileName(TEXT("BlockAll"));
	Door = Make(TEXT("Kapak")); Arm = Make(TEXT("Bayrak")); Post = Make(TEXT("Mektup")); Stake = Make(TEXT("Direk")); Stake->SetupAttachment(Shell); Stake->SetRelativeLocation(FVector(-24.0, 0.0, -104.0)); Stake->SetCollisionProfileName(TEXT("BlockAll"));
	for (UStaticMeshComponent* C : { Door.Get(), Arm.Get(), Post.Get() }) { C->SetupAttachment(Shell); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
	Arm->SetRelativeLocation(A9Mail::Pivot); Arm->SetRelativeRotation(FRotator(90.0, 0.0, 0.0)); Post->SetVisibility(false);
}

void AA9Mailbox::BeginPlay()
{
	Super::BeginPlay(); Shell->SetStaticMesh(A9Mail::Mesh(TEXT("Govde"))); Door->SetStaticMesh(A9Mail::Mesh(TEXT("Kapak"))); Arm->SetStaticMesh(A9Mail::Mesh(TEXT("Bayrak"))); if (bStake) { Stake->SetStaticMesh(A9Mail::Mesh(TEXT("Direk"))); }
	auto Spot = [this](const FVector& L, const FVector& Half, TFunction<void(AA9Handy*)> Fn) { if (AA9Handy* H = GetWorld()->SpawnActor<AA9Handy>()) { H->Box->SetBoxExtent(Half); H->Do = MoveTemp(Fn); H->SetActorLocationAndRotation(GetActorTransform().TransformPosition(L), GetActorRotation()); Spots.Add(H); } };
	Spot(FVector(4.0, 1.5, 11.0), FVector(9.0, 8.5, 12.5), [this](AA9Handy*) { Work(); });
	Spot(FVector(-12.0, -14.0, 17.0), FVector(11.0, 4.5, 14.0), [this](AA9Handy*) { Flag(); });
}

void AA9Mailbox::Hear(const TCHAR* N, float Volume) const
{
	USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%sSW_PK_%s_%d"), A9Mail::Home, N, FMath::RandRange(1, 3)), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!S) { UE_LOG(LogA9Mail, Error, TEXT("[A9] EKSIK SES: SW_PK_%s"), N); return; }
	if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, GetActorLocation() + FVector(0, 0, 10.0), Volume, FMath::FRandRange(0.96f, 1.05f), 0.1f); }
}

int32 AA9Mailbox::Top() const { for (int32 k = 0; k < 6; ++k) { if ((Came & (1u << k)) && !(Read & (1u << k))) { return k; } } return -1; }

void AA9Mailbox::Lay()
{
	int32 Want = bOut ? 6 : Top(); if (Want < 0) { for (int32 k = 5; k >= 0; --k) { if (Came & (1u << k)) { Want = k; break; } } }      // okunmuş mektup da kutuda durur
	if (Want == Shown) { return; } Shown = Want; Post->SetVisibility(Want >= 0); if (Want >= 0) { Post->SetStaticMesh(A9Mail::Mesh(FString::Printf(TEXT("Zarf%d"), Want))); }
}

void AA9Mailbox::Work()
{
	if (Page && Page->IsActorTickEnabled()) { Page->Use(Cast<AA9Walker>(UGameplayStatics::GetPlayerPawn(this, 0))); Hear(TEXT("Zarf"), 0.7f); return; }
	if (!bOpen) { bOpen = true; Hear(TEXT("Ac"), 0.9f); return; }
	const int32 k = bOut ? -1 : Top(); AA9Walker* W = Cast<AA9Walker>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (k < 0 || !W) { bOpen = false; Hear(TEXT("Kapa"), 0.95f); return; }
	UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("%sM_PK_M%d.M_PK_M%d"), A9Mail::Home, k, k), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9Mail, Error, TEXT("[A9] EKSIK MALZEME: M_PK_M%d"), k); return; }
	if (Page) { Page->Destroy(); } const FVector2D Size(15.0, 21.0); const FTransform At(GetActorRotation(), GetActorTransform().TransformPosition(FVector(2.0, 0.0, 9.0)), FVector(0.002, Size.X * 0.01, Size.Y * 0.01));
	Page = GetWorld()->SpawnActorDeferred<AA9Paper>(AA9Paper::StaticClass(), At); if (!Page) { return; } Page->Size = Size; Page->Face = M; Page->bTube = true; Page->FinishSpawning(At); Page->Use(W); Hear(TEXT("Zarf"), 0.9f);
	Read |= 1u << k; UE_LOG(LogA9Mail, Display, TEXT("[A9] POSTA %s: mektup %d okundu"), *Whose.ToString(), k);
}

void AA9Mailbox::Flag() { bFlag = !bFlag; Hear(TEXT("Bayrak"), 0.85f); UE_LOG(LogA9Mail, Display, TEXT("[A9] POSTA %s: bayrak %s"), *Whose.ToString(), bFlag ? TEXT("kalkti") : TEXT("indi")); }

bool AA9Mailbox::Seen() const
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager) { return false; }
	const FVector E = PC->PlayerCameraManager->GetCameraLocation(), D = GetActorLocation() - E; if (D.Size() < 1500.0) { return true; } return D.Size() < 14000.0 && FVector::DotProduct(D.GetSafeNormal(), PC->PlayerCameraManager->GetCameraRotation().Vector()) > 0.4;
}

void AA9Mailbox::Carrier()
{
	const AA9Sky* S = AA9Sky::Get(GetWorld()); if (!S) { return; } const int32 Today = A9Mail::Serial(S); if (Today == LastDay || S->Hour < A9Mail::Hour[Whose == TEXT("Earl") ? 1 : 0] || Seen()) { return; }
	LastDay = Today; int32 New = 0;
	if (bFlag && bOut) { bOut = bFlag = false; bSent = true; SentOn = Today; UE_LOG(LogA9Mail, Display, TEXT("[A9] POSTA %s: postaci mektubu aldi, bayragi indirdi"), *Whose.ToString()); }
	for (int32 k = 0; k < 6; ++k)
	{
		const A9Mail::FLetter& L = A9Mail::Letters[k]; if (Whose != L.To || (Came & (1u << k))) { continue; }
		if (L.Day > 0 ? Today == A9Mail::July + L.Day : bSent && Today >= SentOn - L.Day) { Came |= 1u << k; ++New; }
	}
	if (New) { bOpen = false; } UE_LOG(LogA9Mail, Display, TEXT("[A9] POSTA %s: postaci ugradi, saat %.2f, yeni mektup %d"), *Whose.ToString(), S->Hour, New);
}

/** Ahşap direk ağır bir aracı durduramaz: yaslanan araç kutuyu devirir. Dibi toprakta kalır, kendi sahibi ertesi gün kimse bakmazken doğrultur. */
void AA9Mailbox::Struck(float Dt)
{
	if (Fall < 0.f)
	{
		const FVector Me = GetActorLocation(); const APawn* Hot = nullptr; FVector Go = FVector::ZeroVector;
		for (TActorIterator<APawn> It(GetWorld()); It; ++It)
		{
			if (!It->IsA<AA9Car>() || FVector::DistSquared2D(It->GetActorLocation(), Me) > FMath::Square(1400.0)) { if (Last.Contains(*It)) { Last.Remove(*It); } continue; }
			const FVector Now = It->GetActorLocation(); const FVector* Was = Last.Find(*It); const FVector V = Was && Dt > 1e-4f ? (Now - *Was) / Dt : FVector::ZeroVector; Last.Add(*It, Now); if (V.Size2D() < 60.0 || V.Size2D() > 6000.0) { continue; }
			// Aracın kendi ekseninde kutunun yeri: önündeki 45 cm ve bu karede gideceği yol sayılır, tekerin yetişmesi beklenmez.
			const FBox B = It->CalculateComponentsBoundingBoxInLocalSpace(false); const FVector L = It->GetActorTransform().InverseTransformPosition(Me + FVector(0, 0, -50.0)), D = It->GetActorTransform().InverseTransformVector(V.GetSafeNormal2D()); const double Ahead = 45.0 + V.Size2D() * 0.08;
			if (L.Y > B.Min.Y - 12.0 && L.Y < B.Max.Y + 12.0 && L.X > B.Min.X - (D.X < 0.0 ? Ahead : 0.0) && L.X < B.Max.X + (D.X > 0.0 ? Ahead : 0.0)) { Hot = *It; Go = V; break; }
		}
		if (!Hot) { return; }
		Fall = 0.f; FellOn = LastDay; Stood = GetActorTransform(); Over = FVector::CrossProduct(FVector::UpVector, Go.GetSafeNormal2D()); Shell->SetCollisionEnabled(ECollisionEnabled::NoCollision); Stake->SetCollisionEnabled(ECollisionEnabled::NoCollision); for (AA9Handy* H : Spots) { if (H) { H->SetActorEnableCollision(false); } }
		if (UA9Ears* E = UA9Ears::Get(this))      // direk çatlar: iki odun vuruşu ve sac kutunun kendi sesi
		{
			float Low = 0.55f; for (const TCHAR* N : { TEXT("/Game/Florida/Ses/SW_FL_VurOdun_1"), TEXT("/Game/Florida/Ses/SW_FL_VurOdun_3") }) { if (USoundBase* S = LoadObject<USoundBase>(nullptr, N, nullptr, LOAD_NoWarn | LOAD_Quiet)) { E->Strike(S, Me, 1.f, Low, 0.2f); } else { UE_LOG(LogA9Mail, Error, TEXT("[A9] EKSIK SES: %s"), N); } Low += 0.2f; }
		}
		Hear(TEXT("Kapa"), 1.f);
		bOpen = true; UE_LOG(LogA9Mail, Display, TEXT("[A9] POSTA %s: %s kutuyu devirdi, hiz %.1f m/sn"), *Whose.ToString(), *Hot->GetName(), Go.Size2D() * 0.01);
	}
	if (Fall < 1.f)
	{
		Fall = FMath::Min(1.f, Fall + Dt * 1.9f); const double A = 82.0 * (Fall < 0.72f ? FMath::Square(Fall / 0.72f) : 1.0 - 0.07 * FMath::Sin((Fall - 0.72f) / 0.28f * UE_PI));      // ağırlığıyla düşer, yerde bir kez seker
		const FVector Foot = Stood.TransformPosition(FVector(-24.0, 0.0, -104.0)); const FQuat Q(Over, FMath::DegreesToRadians(A)); SetActorLocationAndRotation(Foot + Q.RotateVector(Stood.GetLocation() - Foot), Q * Stood.GetRotation());
	}
	else if (LastDay != FellOn && !Seen())
	{
		SetActorTransform(Stood); Shell->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); Stake->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); for (AA9Handy* H : Spots) { if (H) { H->SetActorEnableCollision(true); } } Fall = -1.f; bOpen = false; UE_LOG(LogA9Mail, Display, TEXT("[A9] POSTA %s: sahibi kutuyu dogrultu"), *Whose.ToString());
	}
}

void AA9Mailbox::Tick(float Dt)
{
	Super::Tick(Dt); Struck(Dt);
	if ((LookIn -= Dt) <= 0.f)
	{
		LookIn = 0.35f; Carrier(); Lay();
		// Eldeki mektup kutunun ağzında bırakılınca içeri girer; kapak kapalıysa açılır.
		if (!bOut) { for (TActorIterator<AA9Loose> It(GetWorld()); It; ++It)
		{
			if (!It->Key().ToString().Contains(TEXT("Mektup")) || It->IsHeld() || !It->Moved() || FVector::Dist2D(It->GetActorLocation(), GetActorTransform().TransformPosition(FVector(6.0, 0, 0))) > 75.0 || It->GetActorLocation().Z < GetActorLocation().Z - 140.0) { continue; }
			It->Destroy(); bOut = true; if (!bOpen) { bOpen = true; Hear(TEXT("Ac"), 0.9f); } Slide = 0.f; Hear(TEXT("Zarf"), 0.9f); Lay(); UE_LOG(LogA9Mail, Display, TEXT("[A9] POSTA %s: giden mektup kutuda"), *Whose.ToString()); break;
		} }
	}
	const float D0 = DoorAt, A0 = ArmAt; DoorAt = FMath::FInterpConstantTo(DoorAt, bOpen ? 1.f : 0.f, Dt, bOpen ? 3.6f : 5.5f); ArmAt = FMath::FInterpConstantTo(ArmAt, bFlag ? 1.f : 0.f, Dt, 5.f);
	if (DoorAt != D0) { const double E = bOpen ? DoorAt * DoorAt : DoorAt; Door->SetRelativeRotation(FRotator(-112.0 * E, 0.0, 0.0)); }      // açılırken ağırlığıyla düşer
	if (ArmAt != A0) { Arm->SetRelativeRotation(FRotator(90.0 * (1.0 - ArmAt), 0.0, 0.0)); }
	Slide = FMath::Min(1.f, Slide + Dt * 2.2f); const bool bHeld = Page && Page->IsActorTickEnabled(); Post->SetVisibility(Shown >= 0 && !(bHeld && !bOut)); Post->SetRelativeLocationAndRotation(A9Mail::Inside + FVector(24.0 * (1.0 - Slide), 0.0, 0.0), FRotator(0.0, 180.0 + 6.0 * (Shown % 3 - 1), 0.0));
}

int32 AA9Mailbox::Pack() const { return (bFlag ? 1 : 0) | (bOut ? 2 : 0) | (bSent ? 4 : 0) | static_cast<int32>(Came << 3) | static_cast<int32>(Read << 9) | (SentOn << 15); }
void AA9Mailbox::Unpack(int32 V)
{
	bFlag = (V & 1) != 0; bOut = (V & 2) != 0; bSent = (V & 4) != 0; Came = (V >> 3) & 63; Read = (V >> 9) & 63; SentOn = V >> 15; Shown = -2; Lay();
	if (bOut || bSent) { for (TActorIterator<AA9Loose> It(GetWorld()); It; ++It) { if (Whose == TEXT("Earl") && It->Key().ToString().Contains(TEXT("Mektup"))) { It->Destroy(); break; } } }      // mektup hem masada hem yolda olmaz
}
FString AA9Mailbox::Report() const { return FString::Printf(TEXT("POSTA %s: kapak %.2f, bayrak %.2f, giden %d, gitti %d, gelen %u, okunan %u, yer %.2f %.2f %.2f yon %.0f"), *Whose.ToString(), DoorAt, ArmAt, bOut ? 1 : 0, bSent ? 1 : 0, Came, Read, GetActorLocation().X * 0.01, GetActorLocation().Y * 0.01, GetActorLocation().Z * 0.01, GetActorRotation().Yaw); }

static FAutoConsoleCommandWithWorldAndArgs GA9Mail(TEXT("a9.Posta"), TEXT("Posta kutulari: a9.Posta durum | yanina Earl"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	int32 N = 0; if (W) { for (TActorIterator<AA9Mailbox> It(W); It; ++It) { ++N; UE_LOG(LogA9Mail, Display, TEXT("[A9] %s"), *It->Report()); } } if (!N) { UE_LOG(LogA9Mail, Display, TEXT("[A9] POSTA kutusu yok")); }
}));
