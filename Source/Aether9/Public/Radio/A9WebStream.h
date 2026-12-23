// A9WebStream.h
// Oyuncunun kendi listesindeki internet yayını ya da müzik dosyası: Windows'un kendi çözücüsü (Media Foundation) ayrı iş parçacığında açar ve PCM verir.
// Yalnız oyuncu o istasyonu açınca bağlanır; hiçbir şey kaydedilmez ve gönderilmez.
#pragma once

#include "CoreMinimal.h"

class AETHER9_API FA9WebStream
{
public:
	enum class EState : uint8 { Opening, Playing, Ended, Failed };
	/** Kaynak: http(s) adresi ya da dosya yolu. */
	explicit FA9WebStream(const FString& Source);
	~FA9WebStream();
	EState State() const;
	int32 Rate() const;
	int32 Channels() const;
	/** Bekleyen sesin süresi, s. */
	float Buffered() const;
	/** Bekleyen sesi alır (16 bit). */
	bool Take(TArray<uint8>& Out);
	int64 Received() const;
	FString Problem() const;

private:
	struct FShared;
	TSharedPtr<FShared, ESPMode::ThreadSafe> S;
};
