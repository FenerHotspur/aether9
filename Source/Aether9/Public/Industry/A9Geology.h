// A9Geology.h
// Jeoloji kuralları (dünyadan bağımsız): yer türleri, ölçümler, laboratuvar, görevler. Bileşimler gerçek Apollo 15
// örneklerinin analizleridir; yerlerin kendisi kurgudur. Kaynaklar: Documentation/LUNAR_INDUSTRY.md
#pragma once

#include "CoreMinimal.h"

struct FA9BaseRecord;
struct FA9GeoSite;

/** Bilginin sağlamlığı. Oyunda bu sözcüklerle görünür. */
enum class EA9Proof : uint8 { Confirmed, Plausible, Experimental, Speculative };

struct FA9GeoType
{
	const TCHAR* Hint;           // yörüngeden görünen
	const TCHAR* Name;           // mineral incelemesinden sonra
	const TCHAR* Why;            // jeolojik açıklama
	const TCHAR* Minerals;
	const TCHAR* Trace;          // kütle spektrometresi
	const TCHAR* Use;            // sanayi için anlamı
	const TCHAR* Sample;         // bileşimin alındığı gerçek örnek
	EA9Proof Proof;
	float Ox[6];                 // SiO2 TiO2 Al2O3 FeO MgO CaO, ağırlık %; 0 = kaynakta yok
	float Nt;                    // çevreye göre manyetik fark, nanotesla (oyun değeri)
	float Metres;                // iniş aracından yaklaşık uzaklık
	float Bowl;                  // yer seçimi: + çukur, - sırt, 0 düz
	float Science;
};

struct FA9GeoMission { const TCHAR* Name; const TCHAR* Order; float Reward; float Science; int32 Needs; };   // Needs: önce bitmesi gereken görev, yoksa -1

namespace A9Geo
{
	enum EStep : int32 { Spectrum = 1, Magnet = 2, Core = 4, InLab = 8, Xrf = 16, Xrd = 32, Mass = 64 };
	constexpr int32 SiteCount = 8, MissionCount = 4, CarryMax = 3, TubesPerPart = 3;
	constexpr float SurveyHours = 6.f, LabKw = 3.f;

	AETHER9_API const TArray<FA9GeoType>& Types();
	AETHER9_API const TArray<FA9GeoMission>& Missions();
	AETHER9_API const TCHAR* ProofText(EA9Proof P);

	/** Boş = başlatılabilir; dolu = sebep. */
	AETHER9_API FString CanSurvey(const FA9BaseRecord& B);
	AETHER9_API bool StartSurvey(FA9BaseRecord& B);
	/** Eldeki karotlar (alındı, laboratuvara verilmedi). */
	AETHER9_API int32 Carried(const FA9BaseRecord& B);
	/** Sahadaki bir adımı işler (Spectrum, Magnet, Core). */
	AETHER9_API bool Measure(FA9BaseRecord& B, int32 Site, int32 Step);
	/** Karotları laboratuvara bırakır; dönüş: kaç tane. */
	AETHER9_API int32 HandOver(FA9BaseRecord& B);
	/** Sıradaki laboratuvar cihazı: Xrf, Xrd, Mass; hepsi bittiyse 0. */
	AETHER9_API int32 NextTest(const FA9GeoSite& S);
	AETHER9_API float TestHours(int32 Step);
	AETHER9_API const TCHAR* TestName(int32 Step);
	AETHER9_API FString CanAnalyse(const FA9BaseRecord& B, int32 Site);
	AETHER9_API bool Analyse(FA9BaseRecord& B, int32 Site);
	AETHER9_API bool MakeTubes(FA9BaseRecord& B);
	AETHER9_API float PowerUsed(const FA9BaseRecord& B);
	/** Üs saatiyle ilerler; elektrik yoksa durur. */
	AETHER9_API void Tick(FA9BaseRecord& B, float Hours, bool bPower, TArray<FString>& OutLog);

	/** Yerin şimdiki adı: bilinen kadarı. */
	AETHER9_API FString Title(const FA9GeoSite& S);
	AETHER9_API FString StateText(const FA9BaseRecord& B, int32 Site);
	/** Bilinen her şey, satır satır ("#" başlık). */
	AETHER9_API void Report(const FA9GeoSite& S, TArray<FString>& Out);
	AETHER9_API FString MissionState(const FA9BaseRecord& B, int32 M, float& OutPart);
	AETHER9_API bool SelfTest(FString& OutText);
}
