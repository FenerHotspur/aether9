// A9Notebook.h : cep defteri (sahip, 29 Aralık 2026 11:38: "çok gerçekçi olmak zorunda, oyunda her oynanabilir karakter için"). İşin ne olduğunu ve nerede beklediğini kişinin kendi el yazısı söyler; dünyada yüzen işaret yoktur.
// M / aşağı yön: defter cepten çıkar. Bir daha: harita masası. Q / B: cebe girer. Defter açıkken yürünür ve sürülür. El görünmez (sahip, 12:11).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Notebook.generated.h"

class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9Notebook : public AActor
{
	GENERATED_BODY()
public:
	AA9Notebook();
	static AA9Notebook* Get(UWorld* World, bool bMake);
	virtual void Tick(float Dt) override;
	/** Şu an oynanan kişinin defteri var mı (modeli ve sayfası). */
	bool Ready();
	void Open();
	void Close();
	bool IsOpen() const { return bUp; }
	bool Shown() const { return Lift > 0.01f; }
	FString Report() const;
	/** Sınama: kişi ve yazılmış satır sayısı elle verilir; boş ad oyunun kendi durumuna döner. */
	void Force(const FString& Who, int32 Lines, int32 Struck) { Forced = Who; ForcedLines = Lines; ForcedStruck = Struck; }

private:
	/** Görevin adımı: kimin defteri, kaç satır yazılı, hangi satırların üstü çizili (bit bit). */
	void Ask(FString& Who, int32& Lines, int32& Struck) const;
	bool Wear(const FString& Who);
	void Sound(const TCHAR* Name, float Volume, float Pitch) const;
	UPROPERTY() TObjectPtr<USceneComponent> Base;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Right;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Left;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Spine;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Leaf;      // kapak dönerken ardından çevrilen yapraklar
	/** Takılı parçalar: Wrap kapalıyı saran (lastik, bağ), Cord ipte sallanan, Lead yanda duran kalem. */
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Wrap;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Cord;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Lead;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Bits;
	/** Pilotun diz tahtasındaki kırmızı lamba: gece yanar, kâğıdı aydınlatır. */
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Glass;
	UPROPERTY() TObjectPtr<class UPointLightComponent> Red;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Glow;
	float Burn = 0.f;
	float Free = 0.f; FVector2D Sway = FVector2D::ZeroVector, SwayV = FVector2D::ZeroVector; FVector HungAt = FVector::ZeroVector, HungV = FVector::ZeroVector; double Board = 0.22;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Skins;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Thin;
	/** Bir olayın sesi: üç çekimden biri, defterin yerinden. */
	void Foley(const FString& What, float Volume, float Pitch = 1.f) const;
	float Turned = 0.f, Settle = 9.f; int32 Heard = 0; FString Stuff;
	FString Worn, Forced; int32 Tongue = -1, ForcedLines = 0, ForcedStruck = 0;
	/** Kişi başına en son görülen yazı: yeni satır, defter açılınca gözün önünde yazılır. */
	TMap<FString, FIntPoint> Seen;
	float Lift = 0.f, Fold = 1.f, Roof = 0.f, RoofNow = 0.f, Pen = 0.f, Line = -1.f, Strike = 1.f, RoofIn = 0.f, Shrink = 1.f; int32 Striking = -1, Marks = 0; bool bUp = false, bPen = false;
	FQuat Lag = FQuat::Identity; FVector EyeWas = FVector::ZeroVector, Drift = FVector::ZeroVector; float Walk = 0.f; double Wide = 10.0, Tall = 15.5, Thick = 1.8;
};
