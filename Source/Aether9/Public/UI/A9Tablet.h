// A9Tablet.h
// Görev tableti (sahibin fikri, 2026-12-24): eskimiş metal bir kutu. Tab ya da kısa View ile ele alınır. Uçuş durmaz.
// Gövde sahibin Gemini resmidir. Dönem: ilk sıvı kristal gösterge 1968'dedir (RCA); elde taşınan böyle bir tablet 1969'da yoktu, alternatif tarihtir.
// Sayfalar: MISSION (amaç, şimdiki iş, öncekiler), SHIP (gerçek göstergeler), LOG (telsizde söylenenler).
// Rakam tuşları geri sayım kurar: 430 ENTR = 4 dakika 30 saniye. CLR siler.
// Ekrandaki görev satırları burada kalır, bu yüzden ekranda sönebilirler. Konsol: a9.Tablet ac | kapat | sayfa <0-2> | durum | tus <0-11>
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9Tablet.generated.h"

class UTexture2D;

struct FA9TabletLine { FString Who, Text; double At = 0.0; };

UCLASS()
class AETHER9_API UA9TabletWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** true: elde duran tablet. false: yeni iş gelince köşede beliren tablet simgesi. */
	bool bHeld = false;
	float Open = 0.f, Hint = 0.f, Clock = 0.f, Turned = 0.f, Low = 0.f;
	TWeakObjectPtr<class UA9TabletSubsystem> Owner;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Body;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Glass;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Shine;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Lamps;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Moon;
	void Redraw() { Invalidate(EInvalidateWidgetReason::Paint); }

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
	virtual FReply NativeOnKeyDown(const FGeometry& G, const FKeyEvent& E) override;

private:
	FSlateBrush BodyBrush, GlassBrush, ShineBrush, LampBrush, MoonBrush;
	friend class UA9TabletSubsystem;
};

UCLASS()
class AETHER9_API UA9TabletSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	static constexpr int32 PagesN = 3;
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Şimdiki iş. Aynı iş yeniden gelirse kayıt büyümez. */
	static void Goal(const UObject* Context, const FString& Text, const FString& Why);
	/** Elbisenin ya da istasyonun sayı satırı ("OXYGEN 82%   LANDER 40 M"). */
	static void Status(const UObject* Context, const FString& Text);
	/** Şu an tuşun ne yaptığı ("E: Collect the rock"). */
	static void Here(const UObject* Context, const FString& Prompt);
	/** Telsizde söylenen. */
	static void Heard(const UObject* Context, const FString& Who, const FString& Text);

	void Toggle();
	bool IsOpen() const { return Held && Held->IsInViewport() && !bClosing; }
	void Turn(int32 Direction);
	FString Debug(const TArray<FString>& Args);

	int32 Page = 0;
	/** Yeni iş geldi, tablette okunmadı: NEW TASK lambası. */
	bool bUnread = false;
	FString Now, Why, Numbers, Hand;
	double NowAt = 0.0, NumbersAt = -100.0, HandAt = -100.0;
	TArray<FA9TabletLine> Before, Log;

	/** Geri sayım (rakam tuşları, ENTR, CLR): oyuncu kendi süresini kurar, tablet kaldırılsa da haber verir. */
	void Key(int32 N);                       // 0-9, 10 ENTR, 11 CLR
	void Nudge(int32 Minutes);               // kumanda: dakika ekler ya da çıkarır
	static int32 Parse(const FString& Typed); // "430" = 4 dakika 30 saniye
	int32 Left() const;                      // kalan saniye; kurulu değilse -1
	bool TimerShown() const { return !Typed.IsEmpty() || EndAt > 0.0; }
	FString Typed;
	double EndAt = 0.0, PressedAt = -100.0;
	int32 Pressed = -1, Rang = 0;

private:
	static UA9TabletSubsystem* Get(const UObject* Context);
	UA9TabletWidget* Make(bool bHand);

	UPROPERTY(Transient) TObjectPtr<UA9TabletWidget> Held;
	UPROPERTY(Transient) TObjectPtr<UA9TabletWidget> Tip;
	bool bClosing = false;
	float ViewHeld = 0.f, TipLeft = 0.f;
	double LastReal = 0.0;
};
