// A9Type.h
// Ekranda görünen bütün kısa yazıların tek dili (sahibin kararı, 2026-12-24): istasyon levhalarının dar yazısı, saç teli çizgi, kutu yok.
// Kurallar: bir satır bir iş söyler; görev satırı görünür, söner, tablette kalır; düğme ince çerçeveli tuştur; tehlike rengi ve şekli A9Semiotic'ten gelir.
#pragma once

#include "CoreMinimal.h"
#include "Fonts/SlateFontInfo.h"

struct FGeometry;
class FSlateWindowElementList;

namespace A9Type
{
	enum class EFace : uint8 { Light, Regular, Medium, Mono, Serif, Typed };      // Serif: arşiv belgesinin başlıkları; Typed: daktilo (Courier Prime, OFL)
	/** Size: 1080 satırlık ekranda punto (çağıran ölçekler). Spacing: harf arası, binde em. */
	AETHER9_API FSlateFontInfo Font(EFace Face, double Size, int32 Spacing = 0);
	/** FCoreStyle::GetDefaultFontStyle yerine: aynı adlar ve aynı görünen boy, dar yazıyla. */
	AETHER9_API FSlateFontInfo Style(const FString& Face, int32 Size);
	/** Sahibin kararı (2026-12-24): oyun sırasında ekranda yazı yoktur; yalnız işaret ve tuş. Sözler görev tabletindedir. a9.EkranYazi 1 yazıları geri getirir. */
	AETHER9_API bool Words();
	/** Yazı tipi dosyaları yerinde mi (öz-test). */
	AETHER9_API bool Ready();
	/** Tuş işaretleri atlası pakette mi; bir tuş adı kaç işaretle çizilir (0 = boş tuşun üstüne yazılır). Öz-test. */
	AETHER9_API bool KeyAtlas();
	AETHER9_API int32 KeyPictures(const FString& Name, bool bPad, bool bPlayStation);
}

/** NativePaint içinde kurulur; bütün ölçüler 1080 satırlık ekrana göre verilir. */
struct AETHER9_API FA9Pen
{
	FA9Pen(FSlateWindowElementList& InOut, const FGeometry& InG, int32 InLayer);
	FSlateWindowElementList& Out;
	const FGeometry& G;
	int32 Layer;
	FVector2D S;
	double K = 1.0;
	float Alpha = 1.f;
	/** Sıvı kristal ekran (tablet): açık zemine koyu yazı, arkasında kayık gölgesi. */
	bool bLcd = false;

	FVector2D Size(const FString& T, const FSlateFontInfo& F) const;
	/** Align 0 sol, 0.5 orta, 1 sağ. Y üst kenar. Parlak zeminde okunsun diye harfin çevresinde ince koyu hale vardır. Genişliği döndürür. */
	double Text(const FString& T, const FSlateFontInfo& F, double X, double Y, const FLinearColor& C, double Align = 0.0, bool bHalo = true) const;
	void Box(double X, double Y, double W, double H, const FLinearColor& C, int32 Up = 0) const;
	void Line(const TArray<FVector2D>& P, const FLinearColor& C, double W = 1.0) const;
	/** Sözcükten böler. */
	TArray<FString> Wrap(const FString& T, const FSlateFontInfo& F, double Width) const;
	/** "E: Collect the rock      Q: Leave": tuşlar ince çerçeve, yanında iş. Ortalanır; yazı zaten çevrilmiş olmalı. */
	void Prompt(const FString& T, double X, double Y, double Pt, const FLinearColor& C, const FLinearColor& Key) const;
	double PromptWidth(const FString& T, double Pt) const;
	/** Yazısız kip: "E: Collect the rock      Q: Leave" -> "E:" (yalnız ilk tuş). Tuş yoksa boş. */
	static FString KeyOnly(const FString& T);

	static const FLinearColor Ivory;
	static const FLinearColor Dim;
	static const FLinearColor Amber;

private:
	double Keys(const FString& T, double X, double Y, double Pt, const FLinearColor& C, const FLinearColor& Key, bool bDraw) const;
};
