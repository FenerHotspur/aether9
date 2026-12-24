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
};

USTRUCT()
struct AETHER9_API FA9StockItem
{
	GENERATED_BODY()
	UPROPERTY() FName Tag;
	UPROPERTY() float Amount = 0.f;
};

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
