// A9CascadeWatch.h
// CASCADE-09, "37 dakika": Meridian istasyonundaki enkaz nöbeti. Kurallar A9Cascade'dedir; burada saat, kararlar, isabet ve pencereden görünen çizgiler var.
// İstasyon saati dört kat hızlı akar: 37 dakika oyuncu için dokuz dakikadır. Zar atılmaz: aynı kararlar hep aynı sonucu verir. Belge: Documentation/CASCADE_09.md
// Konsol: a9.Kaskad basla | saat <dakika> | ufuk | radar | yan | it <m/s> | vana | durum
#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "A9CascadeWatch.generated.h"

class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;
struct FA9BoardRow;

namespace A9Cascade
{
	/** Nöbetin bütün durumu; dünyasız sınanabilir. */
	struct AETHER9_API FWatch
	{
		double Left = 37.0 * 60.0;            // buluta kalan süre, s
		double Density = 2.0e-3, CloudKm = 2.0;
		FVector2D Moved = FVector2D::ZeroVector, Rate = FVector2D::ZeroVector;   // bulut anında yörüngeden sapma, km
		double Cells = 1.0;                   // akü: panel yan dönünce 30 dakikada biter
		double Radar = 0.0;                   // kendi radarımız kaç saniyedir bakıyor
		int32 Pass = 1;
		bool bSight = false, bEdge = false, bRadar = false, bWrong = false;
		void Step(double Dt);
		/** Ufuk görülmeden yapılan itki yanlış yöne gider. Verilen m/s. */
		void Burn(double Dv);
		double Chance() const;
		/** Yerin tahmini: hava kalınlaştığı için geç ve iyimser; son on dakikada gerçeğe yaklaşır. */
		double Ground() const;
		bool Hits() const { return Chance() > 0.30; }
		void Again();
	};
	AETHER9_API bool WatchTest(FString& Out);
}

UCLASS()
class AETHER9_API UA9CascadeWatch : public UActorComponent
{
	GENERATED_BODY()

public:
	UA9CascadeWatch();
	virtual void TickComponent(float Dt, ELevelTick Type, FActorComponentTickFunction* Fn) override;
	bool IsOn() const { return bOn; }
	bool IsLeaking() const { return bLeak; }
	bool IsEdge() const { return bOn && W.bEdge; }
	/** Lambalar: panel yan dönükken ve isabette kısılır. */
	float Light() const { return LightNow; }
	double Minutes() const { return W.Left / 60.0; }
	void Begin();
	/** Oyuncu gemisine dönünce kalan geçiş onsuz yaşanır. */
	void Abandon();
	void Sighted();
	/** Oyuncu depolara ne kadar yakın, 0..1: fırtına siperi. */
	void SetBehind(double Share) { Behind = Share; }
	void CloseValves();
	/** Nöbet panosu. */
	void Fill(TArray<FA9BoardRow>& Rows, TArray<FString>& Side, FString& Sub) const;
	bool Choose(int32 Row, bool bPumping);
	FString Debug(const TArray<FString>& Args);

private:
	void WriteDose();
	void PassNow(float Dt);
	void Strike();
	void Lines(float Dt);
	void Say(const TCHAR* Line) const;
	void Sound(const TCHAR* File, float Volume, float InPitch) const;
	void Close(bool bWhole);

	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Line;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Shard;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> LineMID;
	A9Cascade::FWatch W;
	TArray<FVector> ShardAt, ShardGo;
	TArray<float> LineLeft;
	float LightNow = 1.f, Passing = -1.f, NextLine = 0.f, Thrust = 0.f, Since = 0.f;
	double LostKg = 0.0, Dose = 0.0, Behind = 0.0;
	bool bOn = false, bLeak = false, bStruck = false, bFive = false, bUpset = false;
};
