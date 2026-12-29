// A9Mailbox.h : çalışan yol posta kutusu (sahibin resmi, 29 Aralık 2026 00:55). E: kapak açılır; içindeki mektup alınır, okunur, yerine konur; boşsa kapak kapanır. Kırmızı bayrak ayrı dokunulur.
// Kural gerçektir: bayrak "alınacak mektup var" demektir; onu evin sahibi kaldırır, mektubu alan postacı indirir. Postacı bedenini beklediği için yalnız oyuncu bakmazken uğrar; ardında bıraktığı iz görülür.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Mailbox.generated.h"

class AA9Handy;
class AA9Paper;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9Mailbox : public AActor
{
	GENERATED_BODY()
public:
	AA9Mailbox();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Kimin kutusu: Earl ya da Ev. Gelen mektuplar buna göredir. */
	FName Whose = TEXT("Earl");
	/** Kendi direği var (Earl'ünkü çitin direğindedir). */
	bool bStake = false;
	void Work();
	void Flag();
	FString Report() const;
	/** Kayıt: tek sayı. bit 0 bayrak, 1 giden mektup içeride, 2 mektup yola çıktı, 3-8 gelen mektuplar (geldi), 9-14 (okundu), 15+ yola çıktığı gün. */
	int32 Pack() const;
	void Unpack(int32 V);

	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Shell;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Door;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Arm;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Post;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Stake;

private:
	void Hear(const TCHAR* Name, float Volume) const;
	void Lay();
	bool Seen() const;
	void Carrier();
	void Struck(float Dt);
	TMap<TWeakObjectPtr<APawn>, FVector> Last; FTransform Stood; FVector Over = FVector::ForwardVector; float Fall = -1.f; int32 FellOn = 0;      // devrilme: 0-1; dik dururken -1
	int32 Top() const;
	UPROPERTY(Transient) TObjectPtr<AA9Paper> Page;
	UPROPERTY(Transient) TArray<TObjectPtr<AA9Handy>> Spots;
	bool bOpen = false, bFlag = false, bOut = false, bSent = false; uint32 Came = 0, Read = 0; int32 SentOn = 0, LastDay = 0, Shown = -1;
	float DoorAt = 0.f, ArmAt = 0.f, LookIn = 2.f, Slide = 1.f;
};
