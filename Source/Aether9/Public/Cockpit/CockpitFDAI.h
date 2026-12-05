// CockpitFDAI.h
// FDAI ("8-Ball"): yapay ufuk küresi. Küre uzayda sabit bir referans yönelimini korur;
// araç onun çevresinde döner. Böylece pitch, roll ve yaw sıfır gecikmeyle okunur.
// Güç kesilince küre son konumunda donar (araçla birlikte dönmeye başlar).

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "CockpitFDAI.generated.h"

class ASpacecraftActor;
class USceneComponent;
class UStaticMeshComponent;

UCLASS(Blueprintable)
class AETHER9_API ACockpitFDAI : public AActor
{
	GENERATED_BODY()

public:
	ACockpitFDAI();

	virtual void Tick(float DeltaSeconds) override;

	/** Referans yönelimini aracın o anki yönelimine hizalar (platform hizalama). */
	UFUNCTION(BlueprintCallable, Category = "Cockpit|FDAI")
	void AlignToCurrentAttitude();

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> FDAIRoot;

	/** Çerçeve, cam, sabit nişan işareti. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> HousingMesh;

	/** Üzerinde pitch/roll çizgileri olan küre. Pivot merkezde olmalı. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> BallMesh;

	/**
	 * Kürenin dünya uzayındaki referans yönelimi. Kürenin "ufuk çizgisi" dünya yatayına,
	 * "sıfır yaw" işareti iniş doğrultusuna bakacak şekilde ayarlayın.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|FDAI")
	FRotator ReferenceRotation = FRotator::ZeroRotator;

	/**
	 * Doğru: ReferenceRotation aracın oyun başındaki YAW'ına göre yorumlanır (pitch/roll dünyaya
	 * göre kalır). Böylece araç hangi yöne bakarak doğarsa doğsun küre panele dönük başlar.
	 * ReferenceRotation'ın pitch'i kürenin panel eğimine göre "yüz" açısıdır (ör. -40).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|FDAI")
	bool bReferenceFollowsCraftYaw = true;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|FDAI")
	bool bRequiresPower = true;

	/** Türetilmiş göstergeler (ör. yer izi küresi) için: Bara A enerjili mi? */
	bool IsInstrumentPowered() const;

	UPROPERTY(Transient)
	TObjectPtr<ASpacecraftActor> Spacecraft;

	FQuat ReferenceQuat = FQuat::Identity;
};
