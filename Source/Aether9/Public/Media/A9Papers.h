// A9Papers.h
// Üste duran gazeteler: metin Content/Data/Media/gazete.txt (İngilizce, Türkçe, Danca), resimler gz_*.img. Masadaki kâğıt SM_MD_Gazete_<sıra>; ele alınınca UA9PaperWidget sayfaları çizer.
// Gazeteler canlandırmadır ve her sayfanın altında bu yazar: adlar uydurma, olaylar ve sayılar gerçektir. Kimlik "Courier69" oyunun kendi tarihidir.
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "A9Papers.generated.h"

class UTexture2D;

namespace A9Papers
{
	struct FRow { TCHAR Kind = TEXT('P'); FString Said[3]; };                  // dil sırası A9Language ile aynı: İngilizce, Danca, Türkçe
	struct FPaper { FString Id, Day, Name, Place, Photo; TArray<TArray<FRow>> Pages; int32 Date = 0, Mesh = 0; bool bFile = false, bFacts = false; };      // bFile: arşiv dosyası (dosya.txt), daktilo yazısı; bFacts: gerçek uçuş bilgisi içerir
	/** Masada duran modelinin yolu. */
	AETHER9_API FString MeshPath(const FPaper& P);
	AETHER9_API const TArray<FPaper>& All();
	/** Elde açık gazete var: o sırada yayının altyazısı sayfanın üstüne yazılmaz (ses sürer). */
	AETHER9_API bool Reading();
	AETHER9_API int32 Find(const FString& Id);
	/** Oyun sürerken yazılan defter: kimliği varsa yenilenir, yoksa sona eklenir. */
	AETHER9_API int32 Rewrite(FPaper&& P);
	/** Sınama: hata listesi, boşsa her şey yerinde. */
	AETHER9_API TArray<FString> Check();
}

UCLASS()
class AETHER9_API UA9PaperWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void Open(int32 InPaper);
	void Close();
	bool IsOpen() const { return Paper >= 0; }
	int32 GetPaper() const { return Paper; }
	int32 GetPage() const { return Page; }
	/** +1 sonraki, -1 önceki sayfa. false: son sayfa. */
	bool Turn(int32 Way);

protected:
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& MyCullingRect, FSlateWindowElementList& Out, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;

private:
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Photo;
	FSlateBrush PhotoBrush;
	int32 Paper = -1, Page = 0;
	float Shown = 0.f, Turned = 1.f;
};
