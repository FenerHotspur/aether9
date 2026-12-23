// A9CrewBody.h
// Gemide görünen mürettebat: tek iskeletli model (Tools/a9_mh_yap.py), hazır animasyon yok. Duruş, süzülme, nefes, bakış, göz kırpma ve ağız her karede hesaplanır.
// Ağırlıksız duruş: kollar önde ve bükük, kalça ve dizler yarı kapalı (NASA'nın Skylab'da ölçtüğü doğal gövde duruşu).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9CrewBody.generated.h"

class UPoseableMeshComponent;
class UMaterialInstanceDynamic;

UCLASS()
class AETHER9_API AA9CrewBody : public AActor
{
	GENERATED_BODY()

public:
	AA9CrewBody();
	/** Bu kişinin modeli var mı (kişi: aday sırası)? */
	static bool Has(int32 Person);
	bool Init(int32 InPerson);
	int32 Who() const { return Person; }
	/** Yer: gövdenin kalçası, odanın ekseninde. Bakış: dünya noktası. Söz: ağız açıklığı ve yayılması, 0-1. */
	void Place(const FTransform& Room, const FVector& Pelvis, float FacingYaw);
	void Step(float Dt, const FVector& LookAt, bool bTalking, const FVector2D& Mouth);
	FString Report() const;

private:
	struct FNode { int32 Parent = -1; FVector Joint = FVector::ZeroVector; FTransform Ref; };
	int32 Bone(const TCHAR* Name) const { const int32* I = Index.Find(Name); return I ? *I : -1; }

	UPROPERTY() TObjectPtr<UPoseableMeshComponent> Body;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Skins;
	TArray<FNode> Nodes;
	TMap<FString, int32> Index;
	FTransform Home;
	int32 Person = -1;
	float Clock = 0.f, Seed = 0.f, BlinkIn = 2.f, Blink = 0.f, Talk = 0.f, GlanceIn = 1.f, Nod = 0.f;
	FVector2D Lips = FVector2D::ZeroVector, HeadAim = FVector2D::ZeroVector, EyeAim = FVector2D::ZeroVector, Glance = FVector2D::ZeroVector;
};
