// A9Paper.h : duvarda asılı kâğıt. E ile ele alınır, gözün önünde okunur; yine E ile (ya da uzaklaşınca) yerine asılır. Tabela gibi sabit olanı yalnız okunur.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Paper.generated.h"

class AA9Walker;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9Paper : public AActor
{
	GENERATED_BODY()
public:
	AA9Paper();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	void Use(AA9Walker* Who);
	/** Genişlik ve yükseklik, cm. Aktörün +X ekseni okuyana bakar. */
	UPROPERTY(EditAnywhere) FVector2D Size = FVector2D(20.0, 28.0);
	UPROPERTY(EditAnywhere) TObjectPtr<UMaterialInterface> Face;
	UPROPERTY(EditAnywhere) bool bFixed = false;
	/** Borudan çekilen gazete: okunmazken borunun içindedir, görünmez. */
	bool bTube = false;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Sheet;
private:
	void Rustle(float Volume, float Pitch) const;
	TWeakObjectPtr<AA9Walker> Reader;
	FTransform Nail;
	float Held = 0.f, Sway = 0.f;
};
