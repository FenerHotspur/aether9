// A9PadGuide.h
// Sürekli tuş rehberi: ekranın altında, şu an gerçekten çalışan tuşlar ve ne yaptıkları; üstünde sıradaki iş.
// Kural: bir tuşu okuyan kod, o tuşu burada kendisi bildirir. Kokpit tuşları etkin Enhanced Input eşlemesinden canlı okunur. Elle yazılmış ortak tuş listesi yoktur.
// Kolay: hep açık (sahibin isteği, 25 Aralık 2026). Normal: yalnız gerektiğinde ve yer değişince. Simülasyon: kapalı.
// Tools/a9_tus_denetim.py: bildirilen her tuşun o dosyada gerçekten okunduğunu denetler.
// CVar: a9.TusRehberi -1 oyun düzeyine göre | 0 kapalı | 1 gerektiğinde | 2 hep     a9.TusBoyu 60-160 (%)     a9.TusSaydam 20-100 (%)
// Konsol: a9.TusDurum
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "InputCoreTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9PadGuide.generated.h"

/** Bir satır yardım. Pad: kumanda tuşları, Board: klavye karşılığının yazısı. Do: İngilizce; çevirisi Kaynak_Varliklar/Dil/tus.txt */
struct FA9Tip
{
	TArray<FKey, TInlineAllocator<2>> Pad;
	const TCHAR* Board = TEXT("");
	FString Do;
	bool bHot = false;      // şimdi basılması beklenen tuş
};

UCLASS()
class AETHER9_API UA9PadGuideWidget : public UUserWidget
{
	GENERATED_BODY()
protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
};

UCLASS()
class AETHER9_API UA9PadGuide : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Bu karede liste isteniyor mu? Saniyede en çok on kez doğru döner; çağıran listeyi yalnız o zaman kurar. */
	static bool Wants(const UObject* Context);
	/** Place: durumun kısa adı ("Van", "Drone"). Rank büyük olan kazanır; bildirilmeyen liste çeyrek saniyede düşer. */
	static void Offer(const UObject* Context, const TCHAR* Place, TArray<FA9Tip>&& Tips, int32 Rank = 1);

	/** Sıradaki yerin yönü: Turn bakışa göre derece (sağ artı), Metres yol uzunluğu. Her karede yenilenir; bildirilmezse söner. Yalnız düzey 2'de çizilir. */
	static void Point(const UObject* Context, float Turn, float Metres, const TCHAR* What);
	/** 0 kapalı, 1 gerektiğinde, 2 hep. */
	static int32 Level();
	/** Tuşun resimdeki adı; bilinmiyorsa boş. */
	static FString NameOf(const FKey& Key, bool bPlayStation);
	static bool SelfTest(FString& Out);

	const TArray<FA9Tip>& GetTips() const { return Tips; }
	FString Debug() const;

	FString Goal, WayName;
	float WayTurn = 0.f, WayLeft = 0.f, WayShow = 0.f, WayAge = 9.f;
	float Show = 0.f, PlaceAge = 0.f, Idle = 0.f, Help = 0.f, Clock = 0.f;
	/** Yeni beliren tuş bir süre vurgulanır. */
	float FreshOf(int32 I) const { return Fresh.IsValidIndex(I) ? Fresh[I] : 0.f; }

private:
	TArray<FA9Tip> Tips;
	TArray<float> Fresh;
	TSet<FString> Known;
	FString Place;
	int32 Rank = 0;
	float Since = 10.f, Ask = 0.f, Wrong = 0.f;
	bool bAsk = false;
	UPROPERTY(Transient) TObjectPtr<UA9PadGuideWidget> Panel;
};
