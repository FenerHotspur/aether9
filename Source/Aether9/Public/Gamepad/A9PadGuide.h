// A9PadGuide.h
// Akıllı ipucu (sahibin kararı, 26 Aralık 2026: "sürekli tuş yazısı istemiyorum"). Tuş yalnız işe yaradığı anda ve oyuncu onu daha öğrenmemişken görünür.
// Yapılınca söner ve öğrenilmiş sayılır. Zorlanınca (yanlış tuş, sırası gelen işin başında beklemek, art arda başarısızlık) ya da istenince geri gelir.
// Kolay: aynı anda en çok üç, ikişer kez öğretir. Normal: aynı anda bir, yalnız sırası gelen ya da ilk kez görülen iş. Zor (Simülasyon): kendiliğinden hiç; duraklatma menüsünden istenir.
// Kural: bir tuşu okuyan kod, o tuşu burada kendisi bildirir. Kokpit tuşları etkin Enhanced Input eşlemesinden canlı okunur. Elle yazılmış ortak tuş listesi yoktur.
// Tools/a9_tus_denetim.py: bildirilen her tuşun o dosyada gerçekten okunduğunu denetler.
// CVar: a9.TusRehberi -1 oyun düzeyine göre | 0 yalnız istenince | 1 az | 2 cömert     a9.TusBoyu 60-160 (%)     a9.TusSaydam 20-100 (%)
// Konsol: a9.TusDurum, a9.Ipucu iste | sifirla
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
	/** Ekrandaki "E: Go in      Q: Leave" satırından şu an görünmesi gereken parçalar. Aynı öğrenme kuralı; tuşu zaten rehber gösteriyorsa ikinci kez yazılmaz. Adlar ve sayılar ("Lounge") hep geçer. */
	static FString Gate(const UObject* Context, const FString& Line);
	/** Oyuncu yardım istedi (duraklatma menüsü). Her düzeyde çalışır. */
	static void AskHelp(const UObject* Context, float Seconds = 15.f);
	/** Bir iş başarısız oldu: Kolay'da ilkinde, Normal'de ikincisinde oranın ipuçları geri gelir. */
	static void Trouble(const TCHAR* InPlace);

	/** 0 yalnız istenince (Zor), 1 az (Normal), 2 cömert (Kolay). */
	static int32 Level();
	/** İpucunun durumu: tek yerde karar verilir, sınaması da budur. */
	struct FHint
	{
		float On = 0.f, Alpha = 0.f, Held = 0.f, Gone = 0.f, UsedFor = 0.f;
		bool bUsed = false, bHot = false, bLive = false, bWant = false;
	};
	static bool Wants(int32 Lv, const FHint& Hint, int32 Done, float Waiting, bool bHelp);
	/** Tuşun resimdeki adı; bilinmiyorsa boş. */
	static FString NameOf(const FKey& Key, bool bPlayStation);
	static bool SelfTest(FString& Out);

	const TArray<FA9Tip>& GetTips() const { return Tips; }
	FString Debug() const;

	FString Goal, WayName;
	float WayTurn = 0.f, WayLeft = 0.f, WayShow = 0.f, WayAge = 9.f, WayFresh = 0.f, WayBest = 0.f, WayLost = 0.f, GoalShow = 0.f, GoalAge = 99.f;
	/** Tip'in şu anki görünürlüğü. */
	float SeenOf(int32 I) const;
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
	struct FAsked { TArray<FString, TInlineAllocator<3>> Tokens; FString Key; float Age = 0.f; bool bFirst = false; };
	TArray<FAsked> Asked;                 // Gate ile sorulan satırlar
	TMap<FString, FHint> Hints;
	float LookSum = 0.f;
	FString GoalWas;
	static FString KeyOf(const FString& Do);
	bool Used(const APlayerController* PC, const FA9Tip* Tip, const TArray<FString, TInlineAllocator<3>>& Tokens, FHint& Hint, float Dt);
	void Judge(const APlayerController* PC, float Dt, bool bOther);
	void Learn(const FString& Key);
	UPROPERTY(Transient) TObjectPtr<UA9PadGuideWidget> Panel;
};
