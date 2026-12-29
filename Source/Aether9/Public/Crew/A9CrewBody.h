// A9CrewBody.h
// Gemide görünen mürettebat: tek iskeletli model (Tools/a9_mh_yap.py). Ayakta ve otururken gövde, kol ve parmaklar gerçek insan kaydından gelir (Tools/a9_hareket_uret.py); ellerin işi, süzülme, nefes, bakış, göz kırpma ve ağız her karede hesaplanır.
// Ağırlıksız duruş: kollar önde ve bükük, kalça ve dizler yarı kapalı (NASA'nın Skylab'da ölçtüğü doğal gövde duruşu).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9CrewBody.generated.h"

class UPoseableMeshComponent;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;

/** Bedenin o anki işi. El hedefleri odanın ekseninde (cm); 0 sol, 1 sağ. Bütün değerler yumuşatılarak uygulanır. */
struct FA9BodyAct
{
	FVector Hand[2] = { FVector::ZeroVector, FVector::ZeroVector };
	float Use[2] = { 0.f, 0.f };
	float Curl[2] = { 0.25f, 0.25f };       // parmaklar: 0 açık, 1 kavramış
	float Sit = 0.f;
	float Long = 0.f;                        // bacaklar uzanır: uçarken ve yatarken
	float Bend = 0.f;                        // öne eğilme, derece
	float Still = 0.f;                       // 1: bağlı ya da tutunuyor, süzülmez
	float Stand = 0.f;                       // 1: ağırlık var, ayaklar yerde; bacaklar Foot hedefine çözülür
	FVector Foot[2] = { FVector::ZeroVector, FVector::ZeroVector };      // tabanın yeri, odanın ekseninde
	float Heel[2] = { 0.f, 0.f };            // topuk kalkıklığı, derece
	float Swing[2] = { 0.f, 0.f };           // yürürken kolun salınımı, -1..1
	float Phase = 0.f;                       // insan yürüyüşünün evresi, 0-1 (sol topuk yere değdiğinde 0)
	float Gait = 0.f;                        // 1: kalça, gövde ve kollar insan yürüyüşünden gelir
	float Smile = 0.f;
	float Brow = 0.f;                        // artı: kalkık, eksi: çatık
	bool bShut = false;
};

/** Gerçek insan yürüyüşünün ayak ve kalça eğrileri (Tools/a9_yuruyus_uret.py; dosyada A9YR bölümü). Uzunluklar cm, Leg boyundaki bacak için. */
struct FA9Gait
{
	struct FAt { float On = 0.f, Tilt = 0.f, Lift = 0.f, HipUp = 0.f, HipLeft = 0.f, HipOn = 0.f; };      // On: parmak kökü kalçanın ne kadar önünde
	float Stride = 0.f, Off = 0.6f, Leg = 85.f;
	TArray<FAt> Curve;
	bool Ok() const { return Curve.Num() > 2 && Stride > 10.f; }
	AETHER9_API FAt Sample(double Phase) const;
};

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
	void Place(const FTransform& Room, const FVector& Pelvis, const FQuat& Turn);
	/** Pişmiş ışıklı odada ayakta duranın altındaki yumuşak temas gölgesi. Yer: iki ayağın ortası, odanın ekseninde. */
	void Ground(const FTransform& Room, const FVector& Feet, float FacingYaw);
	void Step(float Dt, const FVector& LookAt, bool bTalking, const FVector2D& Mouth, const FA9BodyAct& Act = FA9BodyAct());
	/** Avucun ortası, dünya. */
	FVector Palm(int32 Side) const { return PalmAt[Side]; }
	/** El ile hedefi arasında kalan en son uzaklık, cm (ölçüm). */
	float Miss(int32 Side) const { return Missed[Side]; }
	FString Report() const;
	/** Bulunduğu yerin parlaklığı: oda 1, açık hava sahnenin birimiyle. */
	void SetPower(float Power);
	/** Ayakta kalçanın yerden yüksekliği, cm. */
	double HipUp() const;
	/** Uyluk ve baldır, cm; bilekten parmak köküne yatay uzaklık, cm. */
	double LegCm() const;
	double FootCm() const;
	static const FA9Gait& Gait();
	/** Bu kişinin kendi yürüyüşü. */
	const FA9Gait& MyGait() const;

private:
	struct FNode { int32 Parent = -1; FVector Joint = FVector::ZeroVector; FTransform Ref; };
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Under;
	int32 Bone(const TCHAR* Name) const { const int32* I = Index.Find(Name); return I ? *I : -1; }

	UPROPERTY() TObjectPtr<UPoseableMeshComponent> Body;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Skins;
	TArray<FNode> Nodes;
	TMap<FString, int32> Index;
	FTransform Home;
	FTransform RoomNow;
	FA9BodyAct Now;
	bool bFirst = true;
	// ---- insan kaydı: her kemiğin T duruşuna göre dönüşü; kişinin kendi kemiklerine Fit ile oturur
	void FitTake();
	void TickTake(float Dt, bool bTalking);
	/** Kemiğin kayıttaki dönüşü (model ekseni). Kayıtta yoksa false. */
	bool TakeAt(int32 I, FQuat& Out) const;
	TArray<int32> TakeBone;      // kemik -> kayıttaki sırası
	TArray<FQuat> Fit;
	int32 Take = -1, OldTake = -1;
	float TakeT = 0.f, OldT = 0.f, TakeMix = 1.f, TakeW = 0.f, Walking = 0.f;
	FVector PalmAt[2] = { FVector::ZeroVector, FVector::ZeroVector };
	float Missed[2] = { 0.f, 0.f };
	int32 Person = -1;
	float Clock = 0.f, Seed = 0.f, BlinkIn = 2.f, Blink = 0.f, Talk = 0.f, GlanceIn = 1.f, Nod = 0.f;
	FVector2D Lips = FVector2D::ZeroVector, HeadAim = FVector2D::ZeroVector, EyeAim = FVector2D::ZeroVector, Glance = FVector2D::ZeroVector;
};
