// A9CrewVoice.h
// Mürettebatın önceden seslendirilmiş sohbetleri (Tools/a9_sohbet_ses.py): iki erkek, iki kadın sesi. İnternetsiz; dosya yoksa eski yol çalışır.
// Yalnız İngilizcedir: öbür dillerde altyazı çevirisi gösterilir, ses çevrilmiş gibi yapılmaz. Kapatma: a9.SohbetSes 0
#pragma once

#include "CoreMinimal.h"
#include "Talk/A9Voice.h"

namespace A9CrewVoice
{
	constexpr int32 Voices = 4;              // 0-1 erkek, 2-3 kadın
	constexpr int32 Tom = 4;                 // Thomas Marlow ve telsizdeki Pete: Data/Voice/tom.bin (Tools/a9_tom_ses.py)
	constexpr int32 Staff = 5;               // Cape Halcyon görevlileri: Data/Voice/kadro.bin (Tools/a9_kadro_ses.py)
	AETHER9_API int32 VoiceOf(bool bFemale, int32 Person);
	/** Bu cümle bu sesle kayıtlı mı. Line: adlar doldurulmadan önceki İngilizce metin. */
	AETHER9_API bool Has(const FString& Line, int32 Voice);
	/** Diskten okur ve açar; iş parçacığında çağrılabilir. */
	AETHER9_API bool Load(const FString& Line, int32 Voice, FA9Speech& Out);
	AETHER9_API int32 Count(int32 Voice);
	AETHER9_API uint64 Key(const FString& Line);
	AETHER9_API bool SelfTest(FString& Out);
}
