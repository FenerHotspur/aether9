// A9FloridaSave.cpp : bkz. A9FloridaSave.h

#include "Florida/A9FloridaSave.h"
#include "Florida/A9Car.h"
#include "Florida/A9Loose.h"
#include "Florida/A9Mailbox.h"
#include "Florida/A9TwoWheel.h"
#include "Florida/A9House.h"
#include "Florida/A9Ready.h"
#include "Florida/A9Recovery.h"
#include "Florida/A9Sky.h"
#include "Florida/A9Walker.h"

#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9FlKayit, Log, All);

bool UA9FloridaSave::bOldTown = false;

namespace
{
	FString Slot(int64 Count)
	{
		static const bool bTest = FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"));
		return FString::Printf(TEXT("Aether9_%s%s_%d"), UA9FloridaSave::bOldTown ? TEXT("EskiSehir") : TEXT("Florida"), bTest ? TEXT("_Test") : TEXT(""), static_cast<int32>(Count % 2));
	}
}

FString UA9FloridaSave::Key(const FVector& B) { return FString::Printf(TEXT("%d_%d_%d"), FMath::RoundToInt(B.X * 0.1), FMath::RoundToInt(B.Y * 0.1), FMath::RoundToInt(B.Z * 0.1)); }

/** Oyuncu havadayken, yüzerken ya da araç hızlıyken yazılmaz: kayıt her zaman ayakta durulan bir yerdir. */
bool UA9FloridaSave::Read(UWorld* W)
{
	const APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr;
	const APawn* P = PC ? PC->GetPawn() : nullptr;
	const AA9Sky* Sky = AA9Sky::Get(W);
	if (!P || !Sky) { return false; }
	const APawn* In = Cast<AA9Car>(P) || Cast<AA9TwoWheel>(P) ? P : nullptr;
	if (const AA9Walker* X = Cast<AA9Walker>(P)) { if (!X->Resting() && !X->GetCharacterMovement()->IsMovingOnGround()) { return false; } }
	else if (!In || In->GetVelocity().Size() > 1500.0 || In->GetActorUpVector().Z < 0.8) { return false; }
	Version = Now; At = P->GetActorLocation(); Yaw = static_cast<float>(PC->GetControlRotation().Yaw);
	Hour = Sky->Hour; Year = Sky->Year; Month = Sky->Month; Day = Sky->Day;
	Parts.Reset(); Doors.Reset(); Cars.Reset(); Driving.Reset();
	for (TActorIterator<AA9House> It(W); It; ++It) { It->Remember(Parts); }
	for (TActorIterator<AA9Door> It(W); It; ++It) { if (It->IsOpen()) { Doors.Add(Key(It->GetActorLocation())); } }
	for (TActorIterator<AA9Car> It(W); It; ++It) { Cars.Add(Key(It->Born), It->GetActorTransform()); if (*It == In) { Driving = Key(It->Born); Yaw = static_cast<float>(It->GetActorRotation().Yaw); } }
	for (TActorIterator<AA9TwoWheel> It(W); It; ++It) { Cars.Add(Key(It->Born), It->GetActorTransform()); if (*It == In) { Driving = Key(It->Born); Yaw = static_cast<float>(It->GetActorRotation().Yaw); } }
	for (TActorIterator<AA9Loose> It(W); It; ++It) { if (It->Moved() && !It->IsHeld()) { Cars.Add(It->Key().ToString(), It->GetActorTransform()); } }
	for (TActorIterator<AA9Mailbox> It(W); It; ++It) { Parts.Add(TEXT("Posta/") + It->Whose.ToString(), It->Pack()); }
	if (const UA9Recovery* Haul = UA9Recovery::Get(W)) { Haul->Remember(*this); }
	if (const UA9Ready* Ready = UA9Ready::Get(W)) { Ready->Remember(*this); }
	return true;
}

/** Oyuncu dışında her şeyi yerine koyar; oyuncuyu oyun kipi, ayağının altı yüklenince koyar. */
void UA9FloridaSave::Write(UWorld* W)
{
	if (AA9Sky* Sky = AA9Sky::Get(W)) { Sky->Year = Year; Sky->Month = Month; Sky->Day = Day; Sky->Hour = Hour; Sky->Pass(0.0); }
	for (TActorIterator<AA9House> It(W); It; ++It) { It->Restore(Parts); }
	if (UA9Ready* Ready = UA9Ready::Get(W)) { Ready->Restore(*this); }
	for (TActorIterator<AA9Door> It(W); It; ++It) { if (Doors.Contains(Key(It->GetActorLocation())) != It->IsOpen()) { It->Use(nullptr); } }
	for (TActorIterator<AA9Car> It(W); It; ++It)
	{
		if (const FTransform* T = Cars.Find(Key(It->Born))) { It->SetActorLocationAndRotation(T->GetLocation() + FVector(0.0, 0.0, 8.0), T->GetRotation(), false, nullptr, ETeleportType::ResetPhysics); }
	}
	for (TActorIterator<AA9TwoWheel> It(W); It; ++It) { if (const FTransform* T = Cars.Find(Key(It->Born))) { It->Put(*T); } }
	for (TActorIterator<AA9Loose> It(W); It; ++It) { if (const FTransform* T = Cars.Find(It->Key().ToString())) { It->Place(*T); } }
	for (TActorIterator<AA9Mailbox> It(W); It; ++It) { if (const int32* V = Parts.Find(TEXT("Posta/") + It->Whose.ToString())) { It->Unpack(*V); } }
}

UA9FloridaSave* UA9FloridaSave::Load()
{
	UA9FloridaSave* Best = nullptr;
	for (int32 i = 0; i < 2; ++i)
	{
		if (!UGameplayStatics::DoesSaveGameExist(Slot(i), 0)) { continue; }
		UA9FloridaSave* S = Cast<UA9FloridaSave>(UGameplayStatics::LoadGameFromSlot(Slot(i), 0));
		if (!S || S->Version < 1 || S->Version > Now) { UE_LOG(LogA9FlKayit, Warning, TEXT("[A9] FL KAYIT %d okunamadi, oteki kopya kullanilir"), i); continue; }
		if (!Best || S->Count > Best->Count) { Best = S; }
	}
	if (Best && Best->Version < Now) { Best->Migrate(); }
	return Best;
}

// Eski sürümle yazılmış kayıt atılmaz: her sürüm bir sonrakine burada çevrilir. Sürüm yükselince buraya bir satır eklenir.
void UA9FloridaSave::Migrate()
{
	const int32 Was = Version;
	// if (Version < 2) { yeni alanın eski kayıttaki değeri; Version = 2; }
	Version = Now;
	UE_LOG(LogA9FlKayit, Display, TEXT("[A9] FL KAYIT surum %d -> %d"), Was, Version);
}

void UA9FloridaSave::Store(bool bWait)
{
	++Count;
	const FString Name = Slot(Count);
	if (bWait) { const bool bDone = UGameplayStatics::SaveGameToSlot(this, Name, 0); UE_LOG(LogA9FlKayit, Display, TEXT("[A9] FL KAYIT %s sayi %lld yazildi %d"), *Name, Count, bDone ? 1 : 0); return; }
	UGameplayStatics::AsyncSaveGameToSlot(this, Name, 0, FAsyncSaveGameToSlotDelegate::CreateLambda([N = Count](const FString& S, int32, bool bDone) { if (bDone) { UE_LOG(LogA9FlKayit, Display, TEXT("[A9] FL KAYIT %s sayi %lld yazildi"), *S, N); } else { UE_LOG(LogA9FlKayit, Error, TEXT("[A9] FL KAYIT %s YAZILAMADI"), *S); } }));
}
