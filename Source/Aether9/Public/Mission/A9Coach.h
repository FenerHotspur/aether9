// A9Coach.h
// Easy Drive ve uçuş okulu. Kural: sol çubuk "git", A "ekranda ne yazıyorsa yap". Denge, gaz ve iniş bilgisayardadır; fizik ve çekim değişmez.
// Kart ekranın üstünde durur: tek cümle, tek düğme resmi. Metinler üç dillidir (Kaynak_Varliklar/Dil/okul.txt).
// Konsol: a9.Okul durum | adim <n>
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9Coach.generated.h"

class ASpacecraftActor;

namespace A9Drive
{
	struct FIn
	{
		float Alt = 100.f, VS = 0.f, Fwd = 0.f, Lat = 0.f, Tilt = 0.f;       // m, m/s, derece
		float Gravity = 1.62f, FullAccel = 5.f;                               // m/s2
		FVector2D Stick = FVector2D::ZeroVector;                              // X sağ, Y ileri
		float Up = 0.f, Down = 0.f;
		bool bHover = false, bSite = false;
		FVector2D Site = FVector2D::ZeroVector;                               // düz yere uzaklık, m: X sağ, Y ileri
	};
	struct FOut { FVector2D Tilt = FVector2D::ZeroVector; float Lever = 0.f; float WantVS = 0.f; FVector2D WantV = FVector2D::ZeroVector; };
	/** Saf hesap; öz-testte benzetimle denenir. */
	AETHER9_API FOut Step(const FIn& In);
	AETHER9_API bool SelfTest(FString& Out);
}

enum class EA9Glyph : uint8 { None, A, LeftStick, RightStick, LeftRight, Hands };

UCLASS()
class AETHER9_API UA9CoachWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	FString Head, Body, Done;
	EA9Glyph Glyph = EA9Glyph::None;
	int32 Step = 0, Steps = 0;
	float Hold = 0.f, Alpha = 0.f, Clock = 0.f, Age = 0.f;
	FString SeenHead;
	bool bSchool = false;
	void Redraw() { Invalidate(EInvalidateWidgetReason::Paint); }

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
};

UCLASS()
class AETHER9_API UA9CoachSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Bilgisayar uçuruyorsa true; çubuk eğimi ve gaz kolu buradan gelir. */
	bool Drive(ASpacecraftActor* Craft, float Dt, const FVector2D& Stick, float Up, float Down, FVector2D& OutTilt, float& OutLever);
	/** Easy Drive'da A (klavyede E ya da Enter) bu karede basıldı mı? */
	static bool Use(const UObject* Context);
	bool InSchool() const;
	FString Debug(const TArray<FString>& Args);

private:
	void Lesson(float Dt, ASpacecraftActor* Craft, class AAstronautPawn* Pilot);
	void Flight(float Dt, ASpacecraftActor* Craft, class AAstronautPawn* Pilot);
	void Show(const FString& Head, const FString& Body, EA9Glyph Glyph, float Seconds = 1000.f);
	void NextLesson();

	UPROPERTY(Transient) TObjectPtr<UA9CoachWidget> Card;
	TWeakObjectPtr<ASpacecraftActor> Ship;
	int32 LessonNo = -1;
	float LessonTime = 0.f, Good = 0.f, ShowLeft = 0.f, DoneLeft = 0.f, SteerIdle = 100.f, Tail = 0.f, Cooldown = 0.f;
	FVector2D LookFrom = FVector2D::ZeroVector;
	bool bTouched = false, bFlew = false;
	FString LastKey;
	uint8 LastPhase = 255;
};
