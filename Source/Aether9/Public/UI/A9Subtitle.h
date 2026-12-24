// A9Subtitle.h
// Bütün konuşmaların tek altyazısı: telsiz, gemi ekibi, Houston ile sohbet, bant kaydı, açılış anlatıcısı.
// Araştırma ve kararlar: Documentation/SUBTITLES.md. En çok iki satır; uzun söz cümle sonundan bölünür ve sesle birlikte ilerler.
// Kapalıyken hiçbir şey çizilmez (sahibin kararı: ekranda yazı istenmez; a9.Altyazi). Açılış filminin yazısı eskisi gibi hep görünür.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9Subtitle.generated.h"

namespace A9Subs
{
	/** Ses nereden geliyor. Radio: adın iki yanında ince çizgi. Tape: iki nokta. Narrator: adsız. */
	enum class EVoice : uint8 { Person, Radio, Tape, Narrator };

	struct FPage { TArray<FString> Rows; float At = 0.f, Long = 0.f; };
	struct FCue
	{
		FName Channel;
		EVoice Voice = EVoice::Person;
		FString Name, Key;                    // Key: çevrilmemiş ad, renk için
		TArray<FPage> Pages;
		float Age = 0.f, End = 0.f, Rise = 0.f, Side = 0.f;
		TOptional<FVector> Place;
		bool bOld = false;
	};
	struct FStyle { int32 Size = 1, Back = 1, Color = 0, Contrast = 0, Names = 1, Hues = 1, Arrow = 0; };

	AETHER9_API bool On();
	AETHER9_API FStyle& Style();
	constexpr int32 Settings = 7;           // Size, Back, Color, Contrast, Names, Hues, Arrow
	AETHER9_API FString SettingLabel(int32 Row);
	AETHER9_API void SettingStep(int32 Row, int32 Dir);

	/** Bir satırdaki en çok harf (yazı büyüdükçe azalır). */
	AETHER9_API int32 Limit(int32 Size);
	/** Bir ya da iki dengeli satır: noktalamadan böler, tanımlığı ve edatı satır sonunda bırakmaz. */
	AETHER9_API TArray<FString> Break(const FString& Text, int32 MaxChars);
	/** Sayfalar ve zamanları. Speech: sesin süresi. */
	AETHER9_API TArray<FPage> Pages(const FString& Text, float Speech, int32 MaxChars, float& OutEnd);
	AETHER9_API int32 PageAt(const FCue& C);
	/** Ekranın altında bir şey çizen her karede bildirir (üst kenarı, 0-1): altyazı onun üstüne çıkar. */
	AETHER9_API void Occupy(double Top);
	/** Çizer. Bottom: alt kenar, yerel ölçü. Dönüş: kapladığı yükseklik, 1080 satırlık ölçü. */
	AETHER9_API double Paint(FSlateWindowElementList& Out, const FGeometry& G, int32 Layer, const FCue& C, float Alpha, double Bottom, double Across = 0.5);
	AETHER9_API double Height(const FCue& C);
	AETHER9_API bool SelfTest(FString& Out);
}

UCLASS()
class AETHER9_API UA9SubtitleWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	bool bSample = false;

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& InStyle, bool bEnabled) const override;
};

UCLASS()
class AETHER9_API UA9SubtitleSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual TStatId GetStatId() const override;

	/** Ses başlarken çağrılır. Aynı kanaldaki söz yerini yenisine bırakır; okunmamış olan kısa bir süre üstte kalır. */
	static void Say(const UObject* World, FName Channel, A9Subs::EVoice Voice, const FString& Name, const FString& Text, float Speech, const FString& Key = FString());
	static void Clear(const UObject* World, FName Channel);
	/** Konuşanın yeri (dünya): görüş dışındaysa yön oku. */
	static void At(const UObject* World, FName Channel, const FVector& Where);
	/** Ayar sayfası açıkken her karede: örnek satır. */
	void Preview() { SampleLeft = 0.25f; }
	const TArray<A9Subs::FCue>& Shown() const { return Cues; }
	const A9Subs::FCue& Sample() const { return SampleCue; }
	double Floor() const { return Low; }
	FString Debug() const;
	UA9SubtitleWidget* GetPanel() const { return Panel; }

private:
	TArray<A9Subs::FCue> Cues;
	A9Subs::FCue SampleCue;
	int32 SampleKey = -1;
	float SampleLeft = 0.f;
	double Low = 0.93, Hold = 0.0;
	UPROPERTY(Transient) TObjectPtr<UA9SubtitleWidget> Panel;
	UPROPERTY(Transient) TObjectPtr<UA9SubtitleWidget> SamplePanel;
};
