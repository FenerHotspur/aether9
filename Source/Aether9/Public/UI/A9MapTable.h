// A9MapTable.h
// Beyaz maket harita: oyuncu gideceği yeri ve görevi kendisi seçer (sahibin isteği, 27 Aralık 2026). Resim Content/Data/Media/harita.img, yuvalar ve yazılar harita.txt.
// Girdiyi yürüyüş denetleyicisi verir (A9ExpeditionMap.cpp); bu sınıf yalnız çizer ve en yakın yuvayı bulur.
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "A9MapTable.generated.h"

class UTexture2D;

UCLASS()
class AETHER9_API UA9MapTable : public UUserWidget
{
	GENERATED_BODY()

public:
	struct FPin { FString Id, Name[3], Text[3]; FVector2f At = FVector2f::ZeroVector; bool bMission = false; TCHAR Kind = TEXT('Y'); int32 Art = -1; };      // dil sırası A9Language: İngilizce, Danca, Türkçe
	/** false: eski dünyanın maketi. true: yeni Dünya'nın beyaz haritası (harita_fl, Tools/a9_bh_masa.py). */
	static const TArray<FPin>& Pins(bool bNew = false);
	void Sheet(bool bNew) { bSheet = bNew; }
	/** Oyuncunun gerçek yeri (dünya, cm) ve yönü: kurşun kalem ucuyla kâğıtta. */
	void Me(const FVector& World, double Yaw);
	/** Süren görevin iğnesi işin beklediği yere taşınır; iş yoksa kendi yerindedir. */
	void Job(const FVector* World);
	/** Seçilen yerin çevresine kalemle halka çizer ya da siler; dünyada hiçbir işaret belirmez. */
	void Ring();
	void Open(int32 InPin, bool bInPad);
	void Close();
	bool IsOpen() const { return bOpen; }
	int32 GetPin() const { return Pin; }
	/** Yön tuşu: o yöndeki en yakın yuva. true: seçim değişti. */
	bool Step(float X, float Y);
	/** Fare: kurşun kalemin ucu kayar, yakınındaki yuva seçilir. true: seçim değişti. */
	bool Slide(float X, float Y);
	void SetPad(bool bIn) { bPad = bIn; }
	/** true: kâğıt ve iğneler gerçek modeldir (AA9PaperMap); burada yalnız mürekkep, kalem izi ve gölge çizilir. */
	void Real(bool bIn) { bReal = bIn; }
	/** Kâğıt haritanın saati: yazı, kâğıt açıldıktan sonra belirir. */
	void Beat(float D);
	/** Kalem kâğıtta mı, ucu nerede. */
	bool Writing(FVector2f& At) const { At = Tip; return TipFor > 0.f; }

protected:
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& MyCullingRect, FSlateWindowElementList& Out, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;

private:
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Board;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Brass;
	FSlateBrush PinBrush[12];
	bool bSheet = false; FVector2f MeAt = FVector2f(-1.f, -1.f), MeWay = FVector2f(0.f, -1.f); static TSet<FString> Rings; bool bJob = false;
	FSlateBrush BoardBrush;
	FVector2f Tip = FVector2f::ZeroVector;
	int32 Pin = 0;
	float Shown = 0.f, Since = 0.f, TipFor = 0.f;
	bool bOpen = false, bPad = false, bReal = false;
};
