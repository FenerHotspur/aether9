// A9Ears.h : sesin mekândaki hayatı (sahibin iki ses dersi, 28 Aralık 2026). Yalnız Florida haritalarında kurulur; Ay ve Mars'a dokunmaz.
//  Oda: kulağın çevresine atılan 14 ışın, açıklığı ve yankı süresini verir (Sabine/Eyring: RT60 = 0.161 V / -S ln(1-a), ortalama yol L = 4V/S).
//  Yansıma: yüksek sesler (kapı, korna, kapak, çan) çevredeki gerçek duvarlardan, yolun uzunluğu kadar gecikerek döner (343 m/s).
//  Uzaklık: uzaktaki ses geç gelir. Canlılar: gürültüden sonra böcek ve kuş susar, sonra yavaşça geri gelir.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9Ears.generated.h"

class UPrimitiveComponent;
class UReverbEffect;
class USoundAttenuation;
class USoundBase;

UCLASS()
class AETHER9_API UA9Ears : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	static UA9Ears* Get(const UObject* Context);
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	virtual void Deinitialize() override;

	/** Yeri olan ses. Loud 0: yalnız oda; 1: korna kadar yüksek, duvarlardan döner. Reach verilmezse yüksekliğe göre seçilir. */
	void Strike(USoundBase* S, const FVector& At, float Volume = 1.f, float Pitch = 1.f, float Loud = 0.f, USoundAttenuation* Reach = nullptr);
	/** Oyuncunun kendi sesi (adım): yönü yok, odası var. */
	void Self(USoundBase* S, float Volume, float Pitch);
	/** Yalnız duvarlardan dönen pay: sesin kendisini başkası çalıyorsa. */
	void Echo(USoundBase* S, const FVector& At, float Volume, float Pitch, float Loud);
	/** Arazinin o noktası: X toprak, Y çakıl payı (0-1). Göze görünen aşınma haritasının aynısı; haritası olmayan yerde sıfır. */
	FVector2f Soil(const FVector& At);
	bool Mapped() const { return Ground.Num() > 0; }
	/** 0 kapalı yer, 1 açık gökyüzü. */
	float Open() const { return bOff ? 1.f : OpenNow; }
	float Sky01() const { return OpenNow; }
	/** 0 canlılar sustu, 1 her şey olağan. */
	float Calm() const { return bOff ? 1.f : CalmNow; }
	/** Kapalı araçtaysa dışarıdan gelen yansıma boğulur (0 kapalı, 1 açık). */
	float Shell = 1.f;
	FString State() const;
	/** Karşılaştırma için: kapalıyken her ses mekânı bilmeden, eskisi gibi çalar. */
	void Off(bool b);
	/** Kanıt filmi: oyunun kendi sesi ve görüntüsü, aynı saate göre. Boş ad bitirir. */
	void Film(const FString& Name);

private:
	static constexpr int32 Rays = 14;
	struct FRay { float Far = 12000.f, Soak = 1.f; FVector At = FVector::ZeroVector, Normal = FVector::UpVector; bool bHit = false; };
	static FVector Way(int32 i);
	static float SoakOf(const UPrimitiveComponent* C);
	void Room();
	FVector Ear() const;
	void Later(USoundBase* S, const FVector& At, float Volume, float Pitch, float Wait, float Cut, USoundAttenuation* A);
	TArray<uint8> Ground; bool bGround = false;
	FRay Ray[Rays];
	bool bOff = false;
	FString Reel; double ReelAt = 0.0, ReelNext = 0.0; FDelegateHandle Shutter;
	int32 Next = 0;
	float Beat = 0.f, OpenNow = 1.f, CalmNow = 1.f, Quiet = 0.f, Decay = 0.4f, Wet = 0.f, SetDecay = -1.f, SetWet = -1.f, Turn = 0.f;
	int32 Echoes = 0, Told = 0, Side = 0;
	FString Last;
	UPROPERTY(Transient) TObjectPtr<UReverbEffect> Air[2];
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Close;
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Wide;
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Wall;
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Mine;
	void Make();
};
