// A9Touch.h - dokunulan küçük eşya: her odada aynı el, aynı ağırlık, aynı malzeme sesi. Yerçekimi yere göre verilir.
// Beş kuralın birincisi ve ikincisi (Documentation/DOKUNUS_KURALLARI.md). Seyir odasının eli (A9Lounge) bu kurallarla aynı yayı kullanır.
#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "Environment/A9Slosh.h"
#include "A9Touch.generated.h"

class ACameraActor;
class UPrimitiveComponent;
class USoundAttenuation;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API UA9Touch : public USceneComponent
{
	GENERATED_BODY()

public:
	/** cm/s²: Ay 162, Mars 372, ağırlıksız 0. */
	float Gravity = 162.f;
	/** Eşya ilk yerinden bu kadar uzaklaşırsa geri döner, cm. */
	double Range = 900.0;
	/** Bu yüksekliğin (yerel, cm) altına düşen eşya kaybolmaz, yerine döner. */
	double Bottom = -1.0e9;
	/** Bırakılan eşyanın en yüksek hızı, cm/s: Ay'da yavaş, Dünya'da kol gücüyle. */
	double Throw = 180.0;

	/** Çarpılan görünmez katı: masa, zemin, duvar (bileşenin yerel ekseninde, cm). */
	void Solid(const FBox& Local, double Yaw = 0.0);
	/** Eşya koyar. Dönüş: sıra, model yoksa -1. */
	int32 Put(const TCHAR* Path, const FVector& Local, const FRotator& Turn = FRotator::ZeroRotator);
	/** Altı yönün pişmiş ışığı: malzemesi destekliyorsa kullanılır (ilkel veri 0-17). */
	void Light(int32 Item, const FVector3f (&Six)[6]);
	/** Odanın elektriği (0-1): lamba sönünce eldeki ve raftaki eşya da kararır. */
	void Power(float Level);
	void Work(float Dt, const ACameraActor* Eye);
	/** Bakılanı alır; elde varsa bırakır, elin hızıyla gider. */
	bool Grab(const ACameraActor* Eye);
	void Release(const FVector& Push = FVector::ZeroVector, const ACameraActor* Eye = nullptr);
	bool IsHolding() const { return Held != INDEX_NONE; }
	int32 HeldItem() const { return Held; }
	/** Oda silinirken görünmez katıları kaldırır. */
	void ClearSolids();
	int32 Aim(const ACameraActor* Eye) const;
	FString State() const;

	/** Yuva: uyan eşya yakınında bırakılınca yerine oturur, çekilince boşalır. Dönüş: sıra. */
	int32 Socket(const FVector& Local, const FRotator& Turn, const TCHAR* Kind);
	void Seat(int32 Item, int32 Which);
	int32 InSocket(int32 Which) const;
	/** Yuva doldu (eşya) ya da boşaldı (-1). */
	TFunction<void(int32, int32)> OnSocket;
	/** Kapalı yuva eşya almaz. Boş ad: her eşya. */
	void Shut(int32 Which, bool bShut) { if (Sockets.IsValidIndex(Which)) { Sockets[Which].bShut = bShut; } }
	void MoveSocket(int32 Which, const FVector& Local, const FRotator& Turn) { if (Sockets.IsValidIndex(Which)) { Sockets[Which].At = Local; Sockets[Which].Turn = Turn; } }
	/** Yalnız sınama: eşyayı doğrudan ele verir. */
	void Hand(int32 Item, const ACameraActor* Eye);
	/** Yuvadakini serbest bırakır: düşer. */
	void Drop(int32 Which);
	/** Hava akımı: eşyaya etkiyen ivme, cm/s2 (dünya). Hafif eşya elde de akıma doğru salınır. */
	TFunction<FVector(int32 Item, const FVector& At)> Wind;
	FString Name(int32 Item) const { return Items.IsValidIndex(Item) ? FString(Items[Item].Kind->Mesh) : FString(); }
	int32 Num() const { return Items.Num(); }
	UStaticMeshComponent* Body(int32 Item) const { return Items.IsValidIndex(Item) ? Items[Item].C : nullptr; }
	uint8 Mark(int32 Item) const { return Items.IsValidIndex(Item) ? Items[Item].Mark : 0; }
	void SetMark(int32 Item, uint8 NewMark, const TCHAR* Mesh);
	FVector Where(int32 Item) const { return Items.IsValidIndex(Item) ? Items[Item].C->GetComponentLocation() : FVector::ZeroVector; }

	/** Oda adı verilirse yeri değişen eşyalar kampanya kaydına yazılır ve geri gelir. */
	FName Room;
	void Recall();
	void Remember();

	/** Kütlesi ve sesi bilinen eşyalar; tabloda olmayan eşya konulmaz. */
	struct FKind { const TCHAR* Mesh; float Kg; const TCHAR* Hit; const TCHAR* Shake; bool bStand = false; bool bLook = false; };      // bLook: yüzü bakışı izler ama bırakılınca düşer (el feneri)
	static const FKind* KindOf(const FString& Mesh);
	/** Elin yayı: kütle arttıkça yumuşar (rad/s). */
	static double Grip(double Kg) { return 18.0 / (1.0 + 0.7 * FMath::Sqrt(FMath::Max(Kg, 0.0))); }
	static bool SelfTest(FString& Out);

private:
	struct FItem
	{
		UStaticMeshComponent* C = nullptr;
		const FKind* Kind = nullptr;
		FVector Home = FVector::ZeroVector, LastV = FVector::ZeroVector, Accel = FVector::ZeroVector;
		FRotator Turn = FRotator::ZeroRotator;
		float Quiet = 0.f, Still = 0.f, Shake = 0.f;
		int32 Socket = INDEX_NONE;
		uint8 Mark = 0;
		bool bSliding = false, bMoved = false;
	};
	struct FSocket { FVector At = FVector::ZeroVector; FRotator Turn = FRotator::ZeroRotator; FString Kind; bool bShut = false; };
	int32 FreeSocket(const FItem& I, const ACameraActor* Eye) const;
	void Wake(FItem& I);
	void Voice(const TCHAR* Material, const FVector& At, float Volume, float Pitch);
	UFUNCTION() void OnHit(UPrimitiveComponent* Mine, AActor* OtherActor, UPrimitiveComponent* Other, FVector Impulse, const FHitResult& Hit);

	UPROPERTY(Transient) TArray<TObjectPtr<UPrimitiveComponent>> Kept;
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Near;
	TArray<FItem> Items;
	TArray<FSocket> Sockets;
	int32 Held = INDEX_NONE, Hits = 0, Shakes = 0;
	float HoldAt = 60.f;
	FVector HandAt = FVector::ZeroVector, HandV = FVector::ZeroVector;
	FQuat HeldTurn = FQuat::Identity;
};
