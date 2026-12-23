// A9Career.h
// Astronot kariyeri: lisanslar, nitelikler, madalyalar ve görev armaları. Kendi ilerlemesini tutmaz; her koşul oyunun
// gerçek kayıtlarından (uçuş dereceleri, istatistikler, üs, istasyon, görev merkezi, sanayi) okunur.
//
// Konsol: a9.Kariyer durum | doldur (yalnız test kaydı) | ad <metin> | imzala | kagit <n>
#pragma once

#include "Career/A9CareerFile.h"
#include "CoreMinimal.h"

enum class EA9CareerKind : uint8 { Certificate, Medal, Patch };
enum class EA9Branch : uint8 { Flight, Astronaut, Lunar, Engineering, Mars, Count };

struct FA9CareerNeed
{
	FString Text;
	float Have = 0.f, Need = 1.f;
	const TCHAR* Unit = TEXT("");
	int32 Paper = -1;            // yazılı sınavsa sırası
	bool Met() const { return Have >= Need - 0.0001f; }
};

/** Oyunun kayıtlarından toplanan gerçekler. Sınanabilsin diye kurallardan ayrıdır. */
struct AETHER9_API FA9CareerFacts
{
	TMap<FString, uint8> Best;
	TSet<FString> Quals, Held;
	TMap<FString, float> Stats;
	int32 Papers = 0;
	int32 Buildings = 0, Deliveries = 0, Repairs = 0, Cores = 0, GeoMissions = 0, WorksMissions = 0, Frames = 0, Plans = 0, HardPlans = 0, MarsPlans = 0, Finds = 0, FindCount = 1;
	float LoxKg = 0.f, PumpedKg = 0.f;
	float Stat(const TCHAR* N) const { const float* V = Stats.Find(N); return V ? *V : 0.f; }
	static FA9CareerFacts Gather();
};

struct FA9CareerItem
{
	const TCHAR* Id;
	EA9CareerKind Kind;
	EA9Branch Branch;
	int32 Cell;                  // T_KR_Arma ya da T_KR_Rozet içindeki kare
	const TCHAR* Name;
	const TCHAR* Text;           // belgenin cümlesi
	const TCHAR* Real;           // gerçek dünyadaki karşılığı; boş = kurgu
	void (*Needs)(const FA9CareerFacts&, TArray<FA9CareerNeed>&);
};

struct FA9PaperQuestion { const TCHAR* Ask; const TCHAR* Right; const TCHAR* Wrong1; const TCHAR* Wrong2; const TCHAR* Why; };
struct FA9Paper { const TCHAR* Name; const TCHAR* For; TArray<FA9PaperQuestion> Q; };

namespace A9Career
{
	constexpr int32 PaperCount = 5, PaperPass = 5, Slots = 5, CustomMax = 3, ShapeCount = 6, SymbolCount = 12, ColorCount = 10, SuitCount = 4;

	AETHER9_API const TArray<FA9CareerItem>& Items();
	AETHER9_API int32 Find(const FString& Id);
	AETHER9_API const TCHAR* BranchName(EA9Branch B);
	AETHER9_API const TArray<FA9Paper>& Papers();
	AETHER9_API const TCHAR* SlotName(int32 Slot);
	AETHER9_API FLinearColor PatchColor(int32 I);
	AETHER9_API const TCHAR* PatchColorName(int32 I);
	AETHER9_API FLinearColor SuitTint(int32 I);
	AETHER9_API const TCHAR* SuitName(int32 I);

	/** Etkin kariyerin dosyası; kayıt yoksa null. */
	AETHER9_API FA9CareerFile* File();
	AETHER9_API void Changed();
	AETHER9_API const FA9CareerStamp* Stamp(const FString& Id);
	/** Geçerli mi: arma kazanıldı ya da belge imzalandı. */
	AETHER9_API bool Holds(const FString& Id);
	AETHER9_API bool WaitsForSignature(const FString& Id);
	/** Koşulları yeni tamamlananları dosyaya koyar; adlarını döndürür. */
	AETHER9_API TArray<FString> Refresh();
	AETHER9_API int32 Unsigned();
	AETHER9_API bool Sign(const FString& Id);
	AETHER9_API int32 CountHeld(EA9CareerKind Kind);
	/** Kariyerin şu anki unvanı: en yüksek astronot belgesi. */
	AETHER9_API FString Title();
	AETHER9_API FString PlayerName();
	/** Hiç uçuşu ve adı olmayan yeni kariyer: önce başvuru formu. */
	AETHER9_API bool NeedsForm();
	/** Formu imzalar: geçmişin karşılığı olan yazılı sınav sayılmış olur. */
	AETHER9_API bool Join(const FString& Country, int32 Past);
	AETHER9_API const TCHAR* PastName(int32 Past);
	AETHER9_API int32 PastPaper(int32 Past);
	AETHER9_API void PassPaper(int32 Paper);
	/** Takılabilir mi: 4. yer metal rozet, ötekiler arma. */
	AETHER9_API bool Fits(int32 Slot, const FString& Id);
	AETHER9_API void Wear(int32 Slot, const FString& Id);
	AETHER9_API FString WornAt(int32 Slot);
	/** Uçuş ve yüzey süresi (sn) sayacı; diske on saniyede bir yazılır. */
	AETHER9_API void AddTime(bool bSurface, float Seconds);
	AETHER9_API void CountResult(bool bSafe);
	AETHER9_API bool SelfTest(FString& OutText);
}
