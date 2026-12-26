// A9Post.h
// Thomas'ın daktiloda yazdığı mektuplar ve Nora'nın cevapları. Metin Saved/A9Letters'ta düz dosyadır; oyun kaydına dokunmaz.
// Cevap, mektupta gerçekten geçen sözcüklere göre Content/Data/Talk/nora.txt'ten kurulur; rastgele değildir: aynı mektup aynı cevabı alır.
#pragma once

#include "CoreMinimal.h"

struct FA9Reply
{
	FString Date, Open, Body, Close, Sign, File;
	bool bRead = false;
};

namespace A9Post
{
	/** Mektubu saklar ve cevabını yola çıkarır. Yazılamazsa false. */
	AETHER9_API bool Send(const FString& Text);
	/** Gelmiş en yeni cevap (yola çıkalı WaitMinutes dakika geçmiş); yoksa false. */
	AETHER9_API bool Latest(FA9Reply& Out, double WaitMinutes);
	AETHER9_API void MarkRead(const FA9Reply& Reply);
	AETHER9_API FA9Reply Answer(const FString& Text, int32 Order);
}
