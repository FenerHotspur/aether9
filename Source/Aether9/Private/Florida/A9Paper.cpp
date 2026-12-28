#include "Florida/A9Paper.h"

#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Walker.h"
#include "Language/A9Language.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundBase.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UI/A9Subtitle.h"
#include "UObject/ConstructorHelpers.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Paper, Log, All);

namespace A9PaperWords
{
	/** Kâğıdın Dancası ve Türkçesi: Content/Data/Language/kagit_sozler.txt. İngilizcesi kâğıdın üstündedir. */
	FString Of(const UMaterialInterface* Face)
	{
		const int32 L = FMath::Clamp(A9Language::Subtitles(), 0, 2); if (L == 0 || !Face) { return FString(); }
		static TMap<FString, TArray<FString>> T; static bool bRead = false;
		if (!bRead) { bRead = true; TArray<FString> Rows; const FString P = FPaths::ProjectContentDir() / TEXT("Data/Language/kagit_sozler.txt"); if (!FFileHelper::LoadFileToStringArray(Rows, *P)) { UE_LOG(LogA9Paper, Error, TEXT("[A9] EKSIK ALTYAZI dosyasi: %s"), *P); } for (const FString& Row : Rows) { TArray<FString> C; if (!Row.StartsWith(TEXT(";")) && Row.ParseIntoArray(C, TEXT("|"), false) >= 3) { T.Add(C[0], { C[1], C[2] }); } } }
		const TArray<FString>* X = T.Find(Face->GetName()); return X ? (*X)[L - 1] : FString();
	}
}

AA9Paper::AA9Paper()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.bStartWithTickEnabled = false;
	Sheet = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Kagit")); RootComponent = Sheet; Sheet->SetMobility(EComponentMobility::Movable);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube")); if (Cube.Succeeded()) { Sheet->SetStaticMesh(Cube.Object); }
	Sheet->SetCollisionProfileName(TEXT("BlockAllDynamic")); Sheet->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore); Sheet->bReceivesDecals = false;
}

void AA9Paper::BeginPlay()
{
	Super::BeginPlay();
	if (Face) { Sheet->SetMaterial(0, Face); }
	Nail = GetActorTransform();
}

void AA9Paper::Rustle(float Volume, float Pitch) const
{
	USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Florida/Espri/Ses/SW_ESP_Kagit_%d"), FMath::RandRange(1, 3)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (UA9Ears* E = UA9Ears::Get(this); E && S) { E->Strike(S, GetActorLocation(), Volume, Pitch, 0.f); }
}

void AA9Paper::Use(AA9Walker* Who)
{
	if (bFixed || !Who) { return; }
	const bool bTake = !Reader.IsValid(); if (bTake) { SetActorHiddenInGame(false); } Reader = bTake ? Who : nullptr; SetActorTickEnabled(true);
	if (const FString Words = A9PaperWords::Of(Face); !Words.IsEmpty()) { if (bTake) { UA9SubtitleSubsystem::Say(this, TEXT("kagit"), A9Subs::EVoice::Narrator, FString(), Words, 2.f + Words.Len() * 0.062f); } else { UA9SubtitleSubsystem::Clear(this, TEXT("kagit")); } }
	Sheet->SetCollisionEnabled(bTake ? ECollisionEnabled::QueryOnly : ECollisionEnabled::QueryAndPhysics); Sheet->SetCastShadow(!bTake); Rustle(bTake ? 0.7f : 0.5f, FMath::FRandRange(0.95f, 1.06f));
}

void AA9Paper::Tick(float Dt)
{
	Super::Tick(Dt);
	const AA9Walker* W = Reader.Get(); const UCameraComponent* Eye = W ? W->FindComponentByClass<UCameraComponent>() : nullptr;
	if (W && FVector::Dist(W->GetActorLocation(), Nail.GetLocation()) > 330.0) { Reader = nullptr; Rustle(0.5f, 1.f); Eye = nullptr; UA9SubtitleSubsystem::Clear(this, TEXT("kagit")); }
	Held = FMath::FInterpConstantTo(Held, Eye ? 1.f : 0.f, Dt, 2.6f); Sway += Dt;
	FTransform To = Nail;
	if (Eye)
	{
		// Kâğıt göz hizasının biraz altında, okunacak uzaklıkta tutulur; el hafifçe oynar.
		const FQuat Q = Eye->GetComponentQuat(); const double Far = 10.0 + Size.Y * 0.95;
		const FVector P = Eye->GetComponentLocation() + Q.RotateVector(FVector(Far, FMath::Sin(Sway * 0.9) * 0.12, -1.2 + FMath::Sin(Sway * 1.4) * 0.10));
		To = FTransform(Q * FRotator(-7.0, 180.0, FMath::Sin(Sway * 0.7) * 0.5).Quaternion(), P, Nail.GetScale3D());
	}
	const float K = FMath::SmoothStep(0.f, 1.f, Held);
	if (Eye) { SetActorLocationAndRotation(FMath::Lerp(Nail.GetLocation(), To.GetLocation(), K), FQuat::Slerp(Nail.GetRotation(), To.GetRotation(), K)); }
	else { SetActorLocationAndRotation(FMath::Lerp(GetActorLocation(), Nail.GetLocation(), 1.f - K), FQuat::Slerp(GetActorQuat(), Nail.GetRotation(), 1.f - K)); if (Held <= 0.f) { SetActorTransform(Nail); SetActorTickEnabled(false); if (bTube) { SetActorHiddenInGame(true); Sheet->SetCollisionEnabled(ECollisionEnabled::NoCollision); } } }
}
