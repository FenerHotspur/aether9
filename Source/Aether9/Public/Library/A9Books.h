// A9Books.h
// Üssün kitaplığı: telif süresi dolmuş 19 kitabın künyesi ve metni. Metinler Content/Data/Books/NN.txt (Tools/a9_kitap_indir.py); dosyası olmayan kitap rafta durur ama açılmaz.
#pragma once

#include "CoreMinimal.h"

struct FA9Book
{
	const TCHAR* Title;
	const TCHAR* Author;
	const TCHAR* Edition;
};

namespace A9Books
{
	constexpr int32 Count = 19;
	AETHER9_API const FA9Book& Book(int32 I);
	AETHER9_API bool Exists(int32 I);
	/** Metin ilk açılışta okunur; aynı anda yalnız bir kitap bellekte tutulur. */
	AETHER9_API const FString& Text(int32 I);
	AETHER9_API int32 Length(int32 I);
	/** From'dan başlayan sayfayı satırlara böler. Wide: sözcük dizisinin genişliği. Dönüş: sonraki sayfanın başı. */
	AETHER9_API int32 Lay(const FString& T, int32 From, double Width, int32 Rows, TFunctionRef<double(const FString&)> Wide, TArray<FString>& Out);
	AETHER9_API bool SelfTest(FString& Out);
}
