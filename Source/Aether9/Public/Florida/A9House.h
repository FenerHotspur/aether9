// A9House.h : içinde yaşanan ev. Gövde ve bütün hareketli parçaları (kapı, dolap, çekmece, musluk, ocak, lamba, televizyon ...) tek aktördür.
// Her parça tek tuşla (E / X) tek iş yapar; işin görüntüsü, sesi ve odanın ışığı birlikte değişir. Parça listesi: Kaynak_Varliklar/Paket/<ev>/parca.json.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "A9House.generated.h"

class UA9MediaSet;
class UAudioComponent;
class UMaterialInstanceDynamic;
class USoundAttenuation;
class USoundBase;
class UStaticMesh;
class UStaticMeshComponent;
class UPointLightComponent;
class AStaticMeshActor;

USTRUCT(BlueprintType)
struct FA9Part
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") FName Name;
	/** Kapi, Kapak, Firin: döner. Kayan, Cekmece: kayar. Musluk, Su, Sifon, Goz, Lamba, Klima, TV, Radyo, Telefon: kendi işini yapar. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") FName Kind;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") TObjectPtr<UStaticMesh> Mesh;
	/** Menteşe ya da ray başlangıcı, evin kendi ekseninde, cm. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") FVector At = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") FVector Axis = FVector::UpVector;
	/** Dönme derecesi ya da kayma, cm. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") float Amount = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") int32 Room = -1;
	/** Musluğun akan suyu: öteki parçanın adı. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") FName Stream;
};

UCLASS()
class AETHER9_API AA9House : public AActor
{
	GENERATED_BODY()
public:
	AA9House();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Bakılan parça; işi olmayan yüzey için -1. */
	int32 PartOf(const UPrimitiveComponent* C) const;
	virtual void Use(int32 Part, const APawn* Who);
	/** Bakılan parça hafifçe aydınlanır. */
	void Focus(int32 Part);
	/** Bu noktayı içine alan oda: 0 salon, 1 mutfak, 2 yatak, 3 banyo, 4 giysi odası; dışarısı -1. */
	virtual int32 RoomAt(const FVector& World) const;
	/** Dinleyen evin içindeyse 0, dışında 1: açık havanın sesi buna göre kısılır ve boğulur. */
	virtual float Openness(const FVector& World) const;
	/** Ayağın altındaki döşeme: Hali, Tahta, Fayans. */
	virtual const TCHAR* FloorAt(const FVector& World) const;
	virtual FString Report() const;
	int32 Find(FName Name) const;
	/** Evin telefonu çalar (2 sn zil, 4 sn sus). Ahize kalkınca susar ve Took() doğru olur. */
	void Call(bool bOn);
	bool Took() const { return bTook; }
	int32 Rings() const { return CallBells; }
	/** Hat kapanınca: ahize yerine konur. */
	void PutDown();
	/** Kayıt: açık duran her şey "Yer/Parça" adıyla. */
	void Remember(TMap<FString, int32>& Out) const;
	/** Kayıttan geri: sessizce, hareketsiz. */
	void Restore(const TMap<FString, int32>& In);

	/** Elde tutulan eşya odanın lambasını ve gününü okur (A9Loose). */
	void Dress(UStaticMeshComponent* C, bool bOwn = false);      // bOwn: modelin kendi malzemesi kalır, yalnız odanın yerini ve lambalarını öğrenir

	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> SkinLoose;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> SkinOwn;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") TArray<FA9Part> Parts;
	/** Hangi yer: Ev (oyuncunun evi) ya da Lokanta (Countdown Diner). Odaların sınırı, sesi ve dış lambası buna göredir. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") FName Place = TEXT("Ev");
	/** Evin dış kabuğu: veranda lambasının camı onun üstündedir. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "A9") TObjectPtr<AStaticMeshActor> Shell;

protected:
	/** Bu yerin kendi modellerinin adı bununla başlar; veranda lambasının yeri; kaydedilen parça türleri. */
	virtual FString Ours() const { return Diner() ? TEXT("SM_LL_") : TEXT("SM_YE_"); }
	virtual FVector PorchSpot() const { return Diner() ? FVector(0.0, 430.0, 330.0) : FVector(-170.0, -35.0, 214.0); }
	virtual float PorchPower() const { return Diner() ? 15000.f : 66000.f; }
	virtual bool Keeps(FName Kind) const;
	struct FMove { float Want = 0.f, At = 0.f, Speed = 0.f, Hold = 0.f; bool bOn = false, bLive = false; int32 Press = 0; };
	void Play(const TCHAR* Name, const FVector& At, float Level, float Pitch = 1.f) const;
	UAudioComponent* Loop(int32 Part, const TCHAR* Name, float Level);
	void Hush(int32 Part, float Fade);
	void Pose(int32 Part);
	bool Blocked(int32 Part, float Next) const;
	void Lamps(float Dt);
	void Air();
	void Disc(int32 Part);
	bool Diner() const { return Place == TEXT("Lokanta"); }

	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Comps;
	UPROPERTY(Transient) TMap<int32, TObjectPtr<UAudioComponent>> Loops;
	UPROPERTY(Transient) TMap<int32, TObjectPtr<UA9MediaSet>> Sets;
	/** Sahibin resimlerinden radyo (Tools/a9_radyo_yap.py): kasa, ibre, ayar düğmesi, yanan kadran. */
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Dial;
	int32 DialOf = -1; bool bDialPlain = false; double DialWas = -1.0; float DialGlow = 0.f;
	bool Radio(int32 i);
	/** Telsiz kutusu: kendi modeli, masa mikrofonu ve hazır lambası; eski kutu yalnız dokunulan yer olarak kalır. */
	void Wireless(int32 i);
	/** Masadaki sabit eşyanın altındaki yumuşak temas gölgesi. */
	void Under(UStaticMeshComponent* C);
	void RadioTick(float Dt);
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Skin;
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Near;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Tone;
	TArray<FMove> Moves;
	float Lamp[5] = { 0.f, 0.f, 0.f, 0.f, 0.f }, LampWant[5] = { 0.f, 0.f, 0.f, 0.f, 0.f };
	float Inner[3] = { -1.f, -1.f, -1.f };
	int32 Lit = -1, Heard = -2;
	bool bLampDirty = true, bQuiet = false;
	float ReliefNow = -1.f;
	/** Veranda lambası: "ışığı açık bırak". Açık başlar; gündüz güneşin yanında sönük kalır. */
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> Porch;
	bool bPorch = true;
	float PorchNow = 0.f, PorchShown = -1.f;
	/** Müzik kutusu: seçilen plak, iğnenin inmesine ve plağın bitmesine kalan süre. */
	int32 Record = -1;
	float DropIn = 0.f, RecordLeft = 0.f;
	bool bCalling = false, bTook = false; float CallIn = 0.f; int32 CallBells = 0;
};
