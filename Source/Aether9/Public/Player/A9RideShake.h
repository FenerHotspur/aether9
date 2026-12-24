// A9RideShake.h : roketin sarsıntısı, titreyen gözün bulanıklığı ve bilinç kaybı. Kamera değiştiricisidir: hangi kameradan bakılırsa bakılsın uygulanır, kameranın kendisine yazmaz.
// Değerleri uçuş benzetimi verir (itki, dinamik basınç, G); burada olay uydurulmaz. Ayar: a9.Sarsinti 0-100.

#pragma once

#include "CoreMinimal.h"
#include "Camera/CameraModifier.h"
#include "A9RideShake.generated.h"

class APlayerController;
class UMaterialInstanceDynamic;

UCLASS()
class AETHER9_API UA9RideShake : public UCameraModifier
{
	GENERATED_BODY()

public:
	static UA9RideShake* Get(APlayerController* PC);

	/** Sürücünün her kare verdiği değerler (0-1): motor gürlemesi, hava dövmesi, yaylanma, yana silkeleme. */
	void Drive(float InRumble, float InBuffet, float InPogo, float InWhip, float InG);
	/** Tek vuruş (kademe ayrılması, kenetlenme). */
	void Kick(float Amount) { HeadV += Amount * 55.f; }
	/** Sürdürülen aşırı G bilinci götürür. Oturuş sırtüstüdür (göğüsten sırta): 9 G altında süresiz dayanılır. 1 olunca bayılır. */
	void Strain(float G, float Dt);
	/** Benzetim aracın dağıldığını söylediğinde: savrulma birkaç saniyede bilinci alır. */
	void Tumble() { Spin = 1.f; }
	bool IsOut() const { return OutFor > 0.f; }
	float GetAwake() const;

	/** Kabin lambalarının o anki çarpanı: sert sarsıntıda gevşek değme, saniyede en çok üç kısa kararma. */
	static float Lamps;

	virtual bool ModifyCamera(float DeltaTime, FMinimalViewInfo& InOutPOV) override;

private:
	float Rumble = 0.f, Buffet = 0.f, Pogo = 0.f, Whip = 0.f, Load = 0.f;
	float SeenRumble = 0.f, SeenBuffet = 0.f, SeenPogo = 0.f, SeenWhip = 0.f;
	float T = 0.f, Head = 0.f, HeadV = 0.f, Idle = 0.f;
	float Tired = 0.f, OutFor = 0.f, Spin = 0.f, Dark = 0.f;
	float DipIn = 0.6f, Dip = 0.f;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> EyeMID;
	bool bLooked = false;
};
