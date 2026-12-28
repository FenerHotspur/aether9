// A9FloridaCard.cpp
#include "Florida/A9FloridaCard.h"

#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Presentation/A9MomentWidget.h"
#include "Sound/SoundBase.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Card, Log, All);

bool UA9FloridaCard::ShouldCreateSubsystem(UObject* Outer) const { const UWorld* W = Cast<UWorld>(Outer); return W && W->IsGameWorld() && W->GetOutermost()->GetName().Contains(TEXT("/Game/Florida/")) && Super::ShouldCreateSubsystem(Outer); }
TStatId UA9FloridaCard::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9FloridaCard, STATGROUP_Tickables); }
void UA9FloridaCard::Deinitialize() { if (Page) { Page->RemoveFromParent(); Page = nullptr; } Super::Deinitialize(); }

void UA9FloridaCard::Tell(const UObject* Context, EA9Moment Kind, const FString& Key, const FString& Title, const FString& Meta, const FString& Under, const TArray<FString>& Rows)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr; UA9FloridaCard* P = W ? W->GetSubsystem<UA9FloridaCard>() : nullptr;
	if (!P) { UE_LOG(LogA9Card, Error, TEXT("[A9] YAZI sistemi yok: %s"), *Title); return; }
	FA9MomentCard C; C.Kind = Kind; C.Key = Key; C.Title = Title; C.Meta = Meta; C.Under = Under; C.Rows = Rows;
	const bool b = P->Queue.Push(C, P->Now); UE_LOG(LogA9Card, Display, TEXT("[A9] YAZI %s: %s"), *Title, b ? TEXT("sirada") : TEXT("atlandi"));
}

void UA9FloridaCard::Tick(float Dt)
{
	Super::Tick(Dt); Now += Dt; APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->IsLocalController()) { return; }
	const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Sunum")); const int32 Mode = V ? V->GetInt() : 2; if (Mode <= 0) { Queue.Clear(); }
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>(); const bool bOpen = Mode > 0 && !(Menu && Menu->IsMenuOpen());
	if (Queue.Tick(Now, bOpen) && Queue.Current())
	{
		const FA9MomentCard& C = *Queue.Current(); const TCHAR* N = A9Moments::Spec(C.Kind).Sound; UE_LOG(LogA9Card, Display, TEXT("[A9] YAZI ekranda: %s"), *C.Title);
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Presentation/Audio/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, 0.38f); }
	}
	const FA9MomentCard* C = Queue.Current(); const bool bPaint = C && bOpen && A9Moments::Spec(C->Kind).Style != EA9MomentStyle::Sound;
	if (bPaint && !Page) { Page = CreateWidget<UA9MomentWidget>(PC, UA9MomentWidget::StaticClass()); if (Page) { Page->SetVisibility(ESlateVisibility::HitTestInvisible); Page->AddToViewport(12); } }
	if (Page) { Page->Set(bPaint ? C : nullptr, C ? Queue.Age(Now) : 0.0, Mode == 1, 0.f); if (!C && Queue.Waiting() == 0) { Page->RemoveFromParent(); Page = nullptr; } }
}
