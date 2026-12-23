// A9Letters.h
// Evden mektuplar. Marlow ailesi kurgudur: Thomas uçar (1957-1969), kızı Nora yazar; yıllar sonra Nora torunu Ida'ya yazar (2029).
// Mektup, oyuncunun gerçekten yaptığı bir uçuştan sonra gelir. Okundu bilgisi kariyer kaydındadır.
//
// Konsol: a9.Mektup durum | hepsi 0|1 (yalnız test) | oku <sıra>
#pragma once

#include "CoreMinimal.h"

struct FA9Letter
{
	const TCHAR* Date;
	const TCHAR* Title;      // menü satırı
	const TCHAR* From;
	const TCHAR* Open;       // hitap
	const TCHAR* Body;       // paragraflar '\n' ile ayrılır
	const TCHAR* Close;
	const TCHAR* Sign;
	const TCHAR* Needs;      // gelmediyse menüde görünen koşul
	bool (*Arrived)();
};

namespace A9Letters
{
	AETHER9_API const TArray<FA9Letter>& All();
	AETHER9_API bool Here(int32 Index);
	AETHER9_API bool IsRead(int32 Index);
	AETHER9_API void MarkRead(int32 Index);
	AETHER9_API int32 Count();
	AETHER9_API int32 Unread();
}
