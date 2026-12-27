// A9FloridaSave.h : yeni açık dünyanın kaydı. Ne yazılır: oyuncunun yeri ve yönü, saat ve tarih, açık bırakılan kapılar, lambalar, musluklar, araçların yeri. Arka planda yazılır, iki kopya döner: biri bozulursa öteki okunur.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "A9FloridaSave.generated.h"

UCLASS()
class AETHER9_API UA9FloridaSave : public USaveGame
{
	GENERATED_BODY()
public:
	static constexpr int32 Now = 1;
	UPROPERTY() int32 Version = 0;
	/** Her yazışta bir artar: iki kopyadan yenisi budur. */
	UPROPERTY() int64 Count = 0;
	UPROPERTY() FVector At = FVector::ZeroVector;
	UPROPERTY() float Yaw = 0.f;
	UPROPERTY() double Hour = 9.0;
	UPROPERTY() int32 Year = 1969;
	UPROPERTY() int32 Month = 7;
	UPROPERTY() int32 Day = 14;
	/** "Yer/Parça" -> durum (0 kapalı, 1 açık; alıcılarda kanal). */
	UPROPERTY() TMap<FString, int32> Parts;
	/** Doğduğu yere göre: açık duran tek kapılar. */
	UPROPERTY() TSet<FString> Doors;
	/** Doğduğu yere göre: araçların şimdiki yeri. */
	UPROPERTY() TMap<FString, FTransform> Cars;
	/** Oyuncu bir aracın içindeyse o aracın anahtarı. */
	UPROPERTY() FString Driving;

	/** Dünyayı okur; sınama kaydı (-A9TestKayit) ayrı dosyadadır. */
	bool Read(UWorld* World);
	void Write(UWorld* World);
	/** Eski şehir ayrı haritadır: kaydı Florida'nınkinin üstüne yazılmaz. */
	static bool bOldTown;
	static UA9FloridaSave* Load();
	/** Eski sürümün kaydını bugünküne çevirir; oyuncu güncellemeden sonra kaldığı yeri kaybetmez. */
	void Migrate();
	void Store(bool bWait);
	static FString Key(const FVector& Born);
};
