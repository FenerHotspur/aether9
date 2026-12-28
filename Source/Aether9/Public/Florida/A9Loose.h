// A9Loose.h : Dünya'da elde tutulan eşya (sahip, 28 Aralık 2026 20:38). Ay üssünün elindeki yay ve kütle kuralı (UA9Touch) örnek alınmıştır; o koda dokunulmaz.
// Tek tuş (E / X): bak ve bas: alınır; bir daha bas: bırakılır, el savruluyorsa fırlar; basılı tut: göze yaklaşır, bakış eşyayı çevirir. Düşen eşya kendi malzemesinin ve çarptığı yüzeyin sesini verir.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9Loose.generated.h"

class AA9House;
class UStaticMeshComponent;

UCLASS()
class AETHER9_API AA9Loose : public AActor
{
	GENERATED_BODY()
public:
	AA9Loose();
	/** Mesh: model adı (/Game/Florida/<Klasor>/<Ad>), Ses: SW_FL_Vur<Ses>_1..3. Kütleler türünün tipik değeridir, tartılmadı. */
	struct FKind { const TCHAR* Mesh; float Kg; const TCHAR* Sound; float Pitch; float Bounce; float Rub; float Roll; };
	/** Odanın eşyası: yer ve yön evin kendi ekseninde, cm. Model ya da tür yoksa nullptr. */
	static AA9Loose* Put(AA9House* In, const FString& Folder, const TCHAR* Mesh, const FVector& Local, const FRotator& Turn);

	/** Content/Data/Florida/esya_<Code>.json: odanın bütün eşyası. */
	static void Lay(AA9House* In, const FString& Code);

	virtual void Tick(float Dt) override;
	void Grab(const FVector& Eye, const FRotator& View);
	/** El her karede burayı ister. bClose: inceleme, göze yakın. */
	void Follow(const FVector& Eye, const FRotator& View, bool bClose, float Dt);
	/** İncelerken bakış eşyayı çevirir (derece). */
	void Spin(double Yaw, double Pitch, const FRotator& View);
	void Drop();
	bool IsHeld() const { return bHeld; }
	/** El çok uzaklaştı ya da eşya bir yere sıkıştı: el bırakır. */
	bool Slipped() const { return bSlipped; }
	FName Key() const { return Name_; }
	bool Moved() const { return bMoved; }
	/** Kayıttan: yerine sessizce konur. */
	void Place(const FTransform& At);
	FString Report() const;

	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Mesh;

private:
	UFUNCTION() void OnHit(UPrimitiveComponent* Mine, AActor* OtherActor, UPrimitiveComponent* Other, FVector Impulse, const FHitResult& Hit);
	void Awake();
	void Say(const FString& What, const FVector& At, float Volume, float Pitch) const;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Shade;
	const FKind* Kind = nullptr;
	FName Name_;
	TWeakObjectPtr<AA9House> Home;
	FTransform Born = FTransform::Identity;
	FVector HandAt = FVector::ZeroVector, HandV = FVector::ZeroVector;
	FQuat Held = FQuat::Identity;      // bakışın yönüne göre eldeki duruş
	bool bHeld = false, bMoved = false, bSlipped = false;
	float Quiet = 0.f, Still = 0.f, Far = 0.f; int32 Hits = 0; double Hardest = 0.0;
};
