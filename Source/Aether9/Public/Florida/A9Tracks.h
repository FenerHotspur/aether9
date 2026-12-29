// A9Tracks.h : kumda ve toprakta ayak ve lastik izi (sahip, 29 Aralık 2026 03:49). Dünya'da, yalnız arazide; Ay ve Mars'a dokunulmaz.
// İzler oyuncunun çevresindeki 61 m'lik yükseklik resmine basılır (4096 x 4096, 8 bit, 16 MB; 1,5 cm/nokta). Resim kaydırılmaz: dünya yeri mod 61,44 m; yeni giren şerit düzlenir. Arazinin malzemesi okur (M_FL_Zemin, Tools/a9_iz_kur.py).
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9FloridaSystem.h"
#include "A9Tracks.generated.h"

class UTexture2D;
class UTextureRenderTarget2D;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API UA9Tracks : public UA9FloridaSystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	static UA9Tracks* Get(const UObject* Context);
	/** Basılan adım: ayak bileğinin altındaki yer, gövdenin yönü, zeminin yumuşaklığı (0-1). */
	void Foot(const FVector& At, float Yaw, float Soft, bool bFast);
	FString State() const;
	void Wipe();

private:
	struct FStamp { FVector2D At; FVector2D Size; float Yaw; float Force; int32 Kind; bool bMirror; };
	struct FWheel { TWeakObjectPtr<UStaticMeshComponent> Part; FVector2D Last = FVector2D::ZeroVector; double Wide = 15.0; bool bStarted = false; };
	void Seek();
	void Press();
	double Softness(const FVector& P) const;

	UPROPERTY(Transient) TObjectPtr<UTextureRenderTarget2D> Map;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Kinds[3];      // ayak, lastik, bisiklet
	TArray<FStamp> Due; TArray<FWheel> Wheels;
	int32 Col[12] = {}, Row[12] = {}; bool bOwned = false, bLeft = false, bTried = false;
	float SeekIn = 0.f, FadeIn = 20.f; int32 Feet = 0, Tyres = 0;
};
