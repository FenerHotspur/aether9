// A9AcousticsSubsystem.h
// Oda yankısı: oyuncunun bulunduğu yerin hacmi, yüzeyi ve yutuculuğundan hesaplanır (Sabine: RT60 = 0.161 V / (S a)).
// Yalnız yeri olan sesler (makine, şalter, eşya, robot) yankılanır; telsiz, müzik ve kask içi nefes kuru kalır.
// Boşlukta ve açık havada oda yoktur, yankı da yoktur. Konsol: a9.Yanki 0|1, a9.YankiDurum
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9AcousticsSubsystem.generated.h"

class UReverbEffect;
class USoundAttenuation;
struct FSoundAttenuationSettings;

namespace A9Acoustics
{
	enum class ERoom : uint8 { None, Cabin, Lounge, Works, Itv, Station, Ares, Briefing, Hall, Tunnel, Hangar, Silo, WhiteRoom, Firing, Mess, Count };
	struct FRoom { const TCHAR* Name; float Volume, Surface, Absorb, Bright; };      // m3, m2, ortalama yutma 0..1, tizlerin sönme oranı
	AETHER9_API const FRoom& Room(ERoom R);
	/** Yankılanma süresi, sn. */
	AETHER9_API float Decay(const FRoom& R);
	/** Yankının doğrudan sese göre gücü: kritik uzaklıktan. */
	AETHER9_API float Wet(const FRoom& R);
	/** Bu zayıflama ayarını kullanan sesler odanın yankısına gider. */
	AETHER9_API void Send(FSoundAttenuationSettings& S);
	/** Kendi ayarı olmayan yakın sesler için ortak ayar. */
	AETHER9_API USoundAttenuation* Near(const UObject* Context);
	/** Oyuncunun kendi yaptığı ses (adım, kapı kolu): uzaklığı ve yönü yoktur, yalnız odaya gider. */
	AETHER9_API USoundAttenuation* Around(const UObject* Context);
	/** Bayılırken kulağın payı (0 açık, 1 uzak): görme önce, işitme en son gider. */
	AETHER9_API float Faint(float Dark);
	AETHER9_API FString SelfTest();
}

UCLASS()
class AETHER9_API UA9AcousticsSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual void Deinitialize() override;
	USoundAttenuation* GetNear();
	USoundAttenuation* GetAround();
	FString State() const;

private:
	A9Acoustics::ERoom Where() const;
	UPROPERTY(Transient) TArray<TObjectPtr<UReverbEffect>> Effects;
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Shared;
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Own;
	A9Acoustics::ERoom Now = A9Acoustics::ERoom::None;
	float Poll = 0.f;
	/** Bilinç giderken bütün ses boğulur: ana karışımda tek süzgeç, ses başına ek yük yok. */
	void Ears(float DeltaTime);
	UPROPERTY(Transient) TObjectPtr<class USubmixEffectSubmixEQPreset> Ear;
	float EarNow = 0.f, EarSet = -1.f;
	bool bEar = false;
};
