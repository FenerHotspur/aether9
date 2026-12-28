// A9Ready.h : Ay görevi hazırlığı (sahip, 28 Aralık 2026 20:44-21:01; Documentation/AY_HAZIRLIK.md). Yedi alan, yedi satır.
// Hiçbir satır tıklanarak tamamlanmaz: her biri oynanan işin ölçtüğü sonuçtan yanar. Kötü sonuç yeni bir iş doğurur (balon yeniden uçar, halka çekiçle doğrultulur, motor bir gün bekler).
#pragma once

#include "CoreMinimal.h"
#include "Florida/A9FloridaSystem.h"
#include "GameFramework/Actor.h"
#include "A9Ready.generated.h"

class AA9Handy;
class AA9House;
class AA9WindStation;
class UA9FloridaSave;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API UA9Ready : public UA9FloridaSystem
{
	GENERATED_BODY()
public:
	enum : int32 { Waiting = 0, Done = 1, Again = 2, Closed = 3, Rows = 7 };
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	static UA9Ready* Get(const UObject* Context);
	/** İşin sonucu: 1 iyi, 2 yeniden. İyi sonuç sonradan kötüye dönmez. */
	void Note(const TCHAR* Id, int32 Value);
	int32 State(int32 Row) const;
	int32 Percent() const;
	/** Satırın kâğıdındaki söz, oyuncunun dilinde. */
	static FText Words(int32 Row, int32 State);
	/** Bütün zorunlu satırlar tamam mı: kalkış kapısı bunu sorar (a9.AyKilidi). */
	bool Go() const;
	void Remember(UA9FloridaSave& B) const;
	void Restore(const UA9FloridaSave& B);
	FString Report() const;

private:
	void Balloon();
	void Ring();
	TMap<FString, int32> Fact, Since;      // sonuç ve kaydedildiği gün
	float Heard = 0.f, LookIn = 1.f;
	UPROPERTY(Transient) TObjectPtr<AA9WindStation> Post;
	UPROPERTY(Transient) TArray<TObjectPtr<AA9Handy>> Hand;
	UPROPERTY(Transient) TArray<TObjectPtr<AA9Handy>> Dent;
};

/** Duvardaki pano (Tools/a9_hp_pano.py): üç lamba, isim levhası, klipste kâğıt. Kâğıda dokununca göze kalkar. */
UCLASS()
class AETHER9_API AA9ReadyBoard : public AActor
{
	GENERATED_BODY()
public:
	AA9ReadyBoard();
	virtual void Tick(float Dt) override;
	/** Odaya asılır; ışığını odadan alır. */
	static AA9ReadyBoard* Hang(AA9House* In, const FVector& Local, double Yaw);
	void Read(int32 Row);

private:
	UPROPERTY() TObjectPtr<USceneComponent> Root;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Lamp;      // satır x 3: yeşil, sarı, kırmızı
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Sheet;
	UPROPERTY() TArray<TObjectPtr<AA9Handy>> Hand;
	int32 Shown[7] = { -1, -1, -1, -1, -1, -1, -1 }, Held = -1;
	float Glow[21] = {}, Up = 0.f, Long = 0.f, Clock = 0.f; bool bDown = false;
};
