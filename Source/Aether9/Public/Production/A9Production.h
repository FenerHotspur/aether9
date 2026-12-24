// A9Production.h - üretim makinelerinin kuralları: tarif, stok, aşınma, arıza, tamir. Dünyadan bağımsız, sınanabilir.
// Sayılar DT_A9_* tablolarından gelir (Kaynak_Varliklar/Paket/Belge). Arıza rastgele değildir: aşınma tablodaki eşiğe inince çıkar.
#pragma once

#include "CoreMinimal.h"
#include "Production/A9CoreTypes.h"
#include "A9Production.generated.h"

/** Bir makinenin kalıcı durumu: üs kaydının içinde saklanır. */
USTRUCT()
struct AETHER9_API FA9MachineSave
{
	GENERATED_BODY()
	UPROPERTY() FName Machine;               // DT_A9_Machines satırı
	UPROPERTY() float Condition = 100.f;     // yüzde
	UPROPERTY() uint8 State = 0;             // EA9MachineState
	UPROPERTY() FName Recipe;                // çalışan tarif; boş = yok
	UPROPERTY() float Minutes = 0.f;         // tarifte geçen süre
	UPROPERTY() int32 Made = 0;
	UPROPERTY() int32 Repairs = 0;
	UPROPERTY() bool bTold = false;          // denetçi robot aşınmayı haber verdi
};

USTRUCT()
struct AETHER9_API FA9StockItem
{
	GENERATED_BODY()
	UPROPERTY() FName Tag;
	UPROPERTY() float Amount = 0.f;
};

/** Seradaki bir raf katı. */
USTRUCT()
struct AETHER9_API FA9BedSave
{
	GENERATED_BODY()
	UPROPERTY() FName Crop;                  // boş = ekilmemiş
	UPROPERTY() float Hours = 0.f;           // büyümüş saat
	UPROPERTY() float Health = 1.f;          // 0..1; su, besin ya da ışık kesilince düşer
	UPROPERTY() bool bTold = false;          // denetçi robot haber verdi
};

/** Üsteki üretim katı: atölye, su ve hava, sera. Üs kaydının içinde saklanır. */
USTRUCT()
struct AETHER9_API FA9FloorRecord
{
	GENERATED_BODY()
	UPROPERTY() bool bOpen = false;
	UPROPERTY() TArray<FA9MachineSave> Machines;
	UPROPERTY() TArray<FA9StockItem> Stock;
	UPROPERTY() TArray<FA9BedSave> Beds;
	/** Dört devre: ışık, atölye, su ve hava, sera. EA9Fuse; boş dizi = hepsi sağlam (eski kayıt). */
	UPROPERTY() TArray<uint8> Fuses;
	/** Telin ısısı: 1'de erir. */
	UPROPERTY() TArray<float> FuseHeat;
	/** Duvardaki delik, mm (0 yok); hangi noktada; önünü ne kadar kapattık (0-1) ve o kapak kaç saat dayanır. */
	UPROPERTY() float HoleMm = 0.f;
	UPROPERTY() uint8 HoleSpot = 0;
	UPROPERTY() float Plug = 0.f;
	UPROPERTY() float PlugHours = 0.f;
	UPROPERTY() float HoleHours = 0.f;
	UPROPERTY() float AirKpa = 34.5f;
	/** Kalıcı yamalar: duvarda kalır. */
	UPROPERTY() TArray<uint8> Patches;
};

/** Yuvada ne var. Köprü teli her yükü taşır, hiçbir şeyi korumaz. */
enum class EA9Fuse : uint8 { Empty, Good, Blown, Wire };

struct FA9BaseRecord;

namespace A9Floor
{
	constexpr int32 Beds = 12;
	/** Bir kişinin bir günlük yemeği, kg (ambalajıyla; ISS'te yaklaşık bu kadar). */
	constexpr float MealKg = 1.8f;

	AETHER9_API const FA9MachineData* Machine(FName Id);
	AETHER9_API const FA9RecipeData* Recipe(FName Id);
	AETHER9_API const FA9CropData* Crop(FName Id);
	/** Bu makinede bugünkü çağda yapılabilen tarifler. */
	AETHER9_API TArray<FName> Recipes(FName Machine, int32 Tier);
	AETHER9_API TArray<FName> Crops(int32 Tier);

	AETHER9_API void Open(FA9BaseRecord& B);
	AETHER9_API FA9MachineSave* Find(FA9BaseRecord& B, FName Machine);
	AETHER9_API bool Unlocked(FName Machine, int32 Tier);
	AETHER9_API bool Start(FA9BaseRecord& B, FName Machine, FName RecipeId, FString& Why);
	AETHER9_API bool Repair(FA9BaseRecord& B, FName Machine, FString& Why);
	AETHER9_API bool Sow(FA9BaseRecord& B, int32 Bed, FName CropId, FString& Why);
	AETHER9_API float Harvest(FA9BaseRecord& B, int32 Bed);
	AETHER9_API float Growth(const FA9BedSave& Bed);              // 0..1
	/** Şu an çektiği güç, kW. */
	AETHER9_API float Draw(const FA9BaseRecord& B);
	AETHER9_API void Tick(FA9BaseRecord& B, float Hours, bool bPower, TArray<FString>& News);
	/** Dört robot: bitki denetçisi, sızıntı denetçisi, yük taşıyıcı, bakım kolu. İşleri gerçek kayıtta sonuç verir; bozulunca iş insana kalır. */
	AETHER9_API void Robots(FA9BaseRecord& B, float Hours, bool bPower, TArray<FString>& News);
	AETHER9_API bool RobotsTest(FString& Out);

	// ---- sigorta panosu. 16 A, 230 V: 3,7 kW. Ana mekanik sigortanın genel davranışı: 1,25 katın altında erimez, üstünde ısı yükün karesiyle artar.
	constexpr int32 Circuits = 4;
	constexpr float FuseKw = 3.7f, FuseHold = 1.25f, FuseHours = 0.5f, LightKw = 0.6f;
	/** 0 ışık, 1 atölye, 2 su ve hava, 3 sera ve yemek (robotların şarjı da). */
	AETHER9_API int32 CircuitOf(FName Machine);
	AETHER9_API EA9Fuse Fuse(const FA9BaseRecord& B, int32 Circuit);
	AETHER9_API void SetFuse(FA9BaseRecord& B, int32 Circuit, EA9Fuse State);
	AETHER9_API bool Live(const FA9BaseRecord& B, int32 Circuit);
	AETHER9_API float Load(const FA9BaseRecord& B, int32 Circuit);
	AETHER9_API float Heat(const FA9BaseRecord& B, int32 Circuit);
	AETHER9_API void Fuses(FA9BaseRecord& B, float Hours, bool bPower, TArray<FString>& News);
	AETHER9_API bool FuseTest(FString& Out);

	// ---- hava kaçağı. Oda 365 m3, 34,5 kPa saf oksijen. Boğulmuş akış: P'nin saatte azalan payı = 0,8 A 0,685 kök(RT) / V.
	constexpr float RoomM3 = 365.f, RoomKpa = 34.5f, OutKpa = 16.f, RoomKg = 18.f;
	constexpr int32 HoleSpots = 6;
	/** Delikten geçen hacim, m3/s (kapak hesaba katılır). */
	AETHER9_API float LeakFlow(const FA9BaseRecord& B);
	/** Deliğe Cm uzaktaki kağıda etkiyen ivme, cm/s2. */
	AETHER9_API float LeakPull(const FA9BaseRecord& B, float Cm);
	AETHER9_API bool Puncture(FA9BaseRecord& B, float Mm);
	AETHER9_API bool Patch(FA9BaseRecord& B, FString& Why);
	/** Üssün saati hızlı akar (gerçek dakikada bir saat). Oyuncu odadayken hava gerçek saniyeyle akar; o sırada üs saati bunu işletmez. */
	inline bool bInRoom = false;
	AETHER9_API void Air(FA9BaseRecord& B, float Hours, TArray<FString>& News);
	AETHER9_API bool AirTest(FString& Out);
}

namespace A9Prod
{
	using FList = TArray<TPair<FName, float>>;
	/** "A:1;B:0.5" -> liste. */
	AETHER9_API FList Parse(const FString& S);
	AETHER9_API float Have(const TArray<FA9StockItem>& Stock, FName Tag);
	AETHER9_API void Add(TArray<FA9StockItem>& Stock, FName Tag, float Amount);
	/** Eksik olan ilk girdi; hepsi varsa None. */
	AETHER9_API FName Missing(const TArray<FA9StockItem>& Stock, const FList& Need);
	/** Tarif bu makinede yapılır mı: tablodaki StationTag (WS_MetalFab) satır adıyla (MCH_WS_MetalFab) eşlenir. */
	AETHER9_API bool Fits(FName Machine, const FA9RecipeData& Recipe);
	/** Çağ basamağı (T1-T5) yılın karşılığı. */
	AETHER9_API int32 TierOfYear(int32 Year);

	AETHER9_API bool Start(FA9MachineSave& M, const FA9MachineData& D, FName RecipeId, const FA9RecipeData& R, TArray<FA9StockItem>& Stock, FString& Why);
	/** Saat ilerler. bPower: şebeke bu makineyi besliyor. Dönüş: bu adımda ne oldu (boş = kayda değer bir şey yok). */
	AETHER9_API FString Tick(FA9MachineSave& M, const FA9MachineData& D, const FA9RecipeData* R, TArray<FA9StockItem>& Stock, float Hours, bool bPower);
	AETHER9_API bool Repair(FA9MachineSave& M, const FA9MachineData& D, TArray<FA9StockItem>& Stock, FString& Why);
	AETHER9_API bool SelfTest(FString& Out);
}
