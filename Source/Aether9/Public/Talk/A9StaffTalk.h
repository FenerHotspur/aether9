// A9StaffTalk.h
// Cape Halcyon'da kaldırımda buluşan iki görevlinin konuşması. Metin Content/Data/Talk/kadro.txt, ses Content/Data/Voice/kadro.bin (Tools/a9_kadro_ses.py).
// Sırayla anlatılır, rastgele seçilmez; hangi konuşmada kalındığı kariyer hafızasındadır. İnternetsiz. Konsol: a9.KadroKonus durum
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "Talk/A9Voice.h"
#include "A9StaffTalk.generated.h"

class UAudioComponent;
class USoundAttenuation;

namespace A9StaffTalk
{
	struct FLine { int32 Who = 0; FString Voice, Text[3]; };      // Who: 0 mühendis, 1 rehber
	struct FScript { TArray<TArray<FLine>> Talks, Hellos; int32 Marlow = -1; };      // Marlow: Thomas hakkındaki konuşma
	AETHER9_API const FScript& Script();
	AETHER9_API bool SelfTest(FString& Out);
}

UCLASS()
class AETHER9_API UA9StaffTalk : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual void Deinitialize() override;

	/** Her karede: ikisinin ağzı (dünya), oyuncunun uzaklığı (m), yan yana durup durmadıkları. Çağrılmazsa konuşma biter. */
	void Feed(const FVector& Engineer, const FVector& Guide, double Far, bool bTogether);
	/** Şu an konuşan: 0, 1 ya da -1. */
	int32 Speaker() const { return Left > 0.f && !bGap ? Who : -1; }
	bool IsTalking() const { return Lines != nullptr; }
	FVector2D Mouth() const;
	FString Debug() const;

private:
	struct FJob { TAtomic<bool> bDone{ false }; FA9Speech Speech; };
	void Begin(bool bHello);
	void Next();
	void End(bool bFinished);
	bool Quiet() const;
	const TArray<A9StaffTalk::FLine>* Lines = nullptr;
	TSharedPtr<FJob, ESPMode::ThreadSafe> Job;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Sound;
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Field;
	TArray<float> Shape;
	FVector At[2] = { FVector::ZeroVector, FVector::ZeroVector };
	double Away = 1000.0;
	float Left = 0.f, Into = 0.f, Rest = 0.f, Fed = 9.f, Greeted = 0.f;
	int32 Row = 0, Who = 0, Said = 0;
	bool bGap = false, bHelloNow = false, bPair = false;
};
