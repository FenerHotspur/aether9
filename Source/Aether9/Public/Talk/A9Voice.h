// A9Voice.h
// Konuşmanın sese bakan iki modülü: mikrofon (yalnız düğme basılıyken) ve Windows'un kurulu sesleriyle seslendirme. İkisi de internetsizdir.
// Ses tanıma ayrı bir arayüzdür: A9Voice::IRecogniser. Ham ses diske yazılmaz.
#pragma once

#include "CoreMinimal.h"
#include "Talk/A9TalkMind.h"

struct AETHER9_API FA9VoiceToken { FString Id; FString Name; int32 Language = 0; bool bFemale = false; bool bNew = false; };   // Language: Windows dil kodu (0x409, 0x406, 0x41f)

/** Örnekler: tek kanal, 16 bit, 22 050 Hz. */
struct AETHER9_API FA9Speech { TArray<int16> Pcm; bool bOk = false; FString Problem; double Seconds = 0.0; };

namespace A9Voice
{
	constexpr int32 SpeechRate = 22050, EarRate = 16000;
	AETHER9_API int32 CodeOf(EA9Tongue T);
	/** Kurulu sesler; ilk çağrıda listelenir. */
	AETHER9_API const TArray<FA9VoiceToken>& Installed();
	/** Bu dilde kişi için ses; dil kurulu değilse nullptr. */
	AETHER9_API const FA9VoiceToken* Pick(EA9Tongue T, EA9Speaker S);
	/** Herhangi bir iş parçacığından çağrılır; bitene kadar döner. Rate -10..10. */
	AETHER9_API FA9Speech Speak(const FString& Text, const FA9VoiceToken& V, int32 Rate, float Pitch);
	/** Telsiz: bant, hafif sıkıştırma, çok az cızırtı, başta ve sonda kısa ton. */
	AETHER9_API void Radio(TArray<int16>& Pcm, float Quality);

	/** Metne çeviren sağlayıcı. Çevrimdışı olan varsayılandır; ileride başkası bağlanabilir. */
	class IRecogniser
	{
	public:
		virtual ~IRecogniser() = default;
		virtual FString Name() const = 0;
		virtual bool Knows(EA9Tongue T) const = 0;
		/** İsteğe bağlı: mikrofon açılırken iş parçacığında çağrılır, bekleme kısalır. */
		virtual void Warm() {}
		/** İş parçacığında çağrılır. Pcm: 16 kHz, tek kanal. */
		virtual bool Hear(const TArray<int16>& Pcm, EA9Tongue Prefer, FString& OutText, TOptional<EA9Tongue>& OutTongue, float& OutSure) = 0;
	};
	/** Windows konuşma tanıma; yalnız kurulu diller için. */
	AETHER9_API TSharedPtr<IRecogniser> Windows();
	/** whisper.cpp: üç dilde, internetsiz; dosyaları bilgisayarda varsa. */
	AETHER9_API TSharedPtr<IRecogniser> Whisper();
	/** Bu dil için en iyisi: önce Whisper, yoksa Windows. */
	AETHER9_API TSharedPtr<IRecogniser> Best(EA9Tongue T);
}

/** Mikrofon: Open ile kayıt başlar, Close ile biter ve cihaz bırakılır. */
class AETHER9_API FA9Ear
{
public:
	~FA9Ear();
	static TArray<FString> Devices();
	bool Open(int32 Device, FString& Problem);
	void Close(TArray<int16>& Out);
	bool IsOpen() const { return Handle != nullptr; }
	/** Son 50 ms'nin seviyesi, 0..1. */
	float Level() const;

private:
	void* Handle = nullptr;
	void* Header = nullptr;
	TArray<int16> Buffer;
};
