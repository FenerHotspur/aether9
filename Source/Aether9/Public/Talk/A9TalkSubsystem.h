// A9TalkSubsystem.h
// Houston ile konuşma: basılı tut, sor, bırak. Sağ Ctrl ya da LB + RB. Tamamı bu bilgisayarda çalışır.
// Mikrofon ayarlardan açılana kadar kapalıdır ve yalnız düğme basılıyken dinler. Ses saklanmaz; olaylar kariyer kaydına tür ve sayı olarak yazılır.
// Konsol: a9.Konus <cümle> | a9.KonusDurum
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "Talk/A9TalkMind.h"
#include "Talk/A9Voice.h"
#include "A9TalkSubsystem.generated.h"

class UAudioComponent;
class UShipSystemsComponent;

namespace A9Talk
{
	struct FSettings { int32 Mic = 0, Device = -1, Ask = 0, Answer = 0, Text = 1, Voice = 1, Speed = 5; };   // Ask / Answer: 0 kendiliğinden, 1 İngilizce, 2 Danca, 3 Türkçe
	AETHER9_API FSettings& Settings();
	AETHER9_API FString SettingLabel(int32 Row);
	AETHER9_API void SettingStep(int32 Row, int32 Dir);
}

/** Alt ortada küçük satır: dinliyor işareti, seviye, duyulan cümle, yanıt. */
UCLASS()
class AETHER9_API UA9TalkWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	FString Who, Line, Heard;
	float Level = -1.f;                  // <0: dinlemiyor
	void Redraw() { Invalidate(EInvalidateWidgetReason::Paint); }

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
};

UCLASS()
class AETHER9_API UA9TalkSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual void Deinitialize() override;

	/** Cümleyi sorulmuş gibi işler (test, yazıyla sorma). */
	void Ask(const FString& Said, TOptional<EA9Tongue> Heard = TOptional<EA9Tongue>());
	FA9TalkFacts Facts() const;
	FString State() const;
	/** Başvurudan sonraki ilk uçuşta bir kez: adıyla ve geçmişine göre. */
	void Greet();
	bool IsSpeaking() const { return Talking > 0.f || bPending; }
	/** Gemide duyulan söz: yalnız altyazı. */
	void Overhear(const FString& Who, const FString& Line, float Seconds) { if (Talking <= 0.f && !bPending && !Ear.IsOpen()) { Show(Who, Line, FString(), Seconds, true); } }

private:
	struct FJob { TAtomic<bool> bDone{ false }; bool bOk = false; FString Text; TOptional<EA9Tongue> Tongue; float Sure = 0.f; double Seconds = 0.0; FA9Speech Speech; };
	void Press();
	void Release();
	void Reply(const FA9TalkReply& R);
	void Stop();
	void Show(const FString& Who, const FString& Line, const FString& Heard, float Seconds, bool InPerson = false);
	void Watch(float Dt);
	void Note(A9Talk::ENote Kind, float Value);
	/** Yanıtı hazırlar: gecikme, seslendirme. Said boşsa soru satırı çizilmez. */
	void Send(const FA9TalkReply& R, const FA9TalkFacts& F, const FString& Said);
	/** Sorulmadan: yer telemetride aşırı yük ya da zorlanan pompa gördü. */
	void Call(EA9Speaker Who, int32 Help, int32 Sign = 0);
	bool bToldTrip = false, bToldPump = false;
	int32 ToldSign = 0;
	UShipSystemsComponent* Ship() const;

	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Voice;
	UPROPERTY(Transient) TObjectPtr<UA9TalkWidget> Panel;
	FA9TalkMind Mind;
	FA9Ear Ear;
	TSharedPtr<FJob> Hearing, Speaking;
	float Clock = 0.f, HeldFor = 0.f, Talking = 0.f, ShowLeft = 0.f, WatchIn = 0.f, Delay = 0.f;
	FA9TalkReply Pending;
	bool bPending = false, bHeld = false, bWasA = true, bWasB = true, bWasPump = true, bLow = false, bWatching = false;
	int32 WasPieces = -1, Asked = 0;
	float WasDown = 0.f;
	double LastHear = 0.0, LastSpeak = 0.0;
	FString Told;
	FString LastHeard, LastLine, LastProblem;
};
