// A9EditorPropertyTools.h
// Yalnız editör betikleri için: Python'a açılmamış özellikleri (ör. hafif Niagara modülleri) metin olarak okur / yazar.
// Paketli oyunda işlevler boştur.

#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "A9EditorPropertyTools.generated.h"

UCLASS()
class AETHER9_API UA9EditorPropertyTools : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Nesnenin tüm özellikleri "ad=değer" satırları; bOnlyChanged ise varsayılandan farklı olanlar. */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Editor") static TArray<FString> DescribeObject(UObject* Object, bool bOnlyChanged);
	/** Altındaki tüm nesneler (iç içe). */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Editor") static TArray<UObject*> GetSubObjects(UObject* Object);
	UFUNCTION(BlueprintCallable, Category = "Aether9|Editor") static FString GetPropertyText(UObject* Object, const FString& PropertyName);
	/** Değeri metinden yazar; ayrıştırılamazsa false. */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Editor") static bool SetPropertyText(UObject* Object, const FString& PropertyName, const FString& Value);
	/** Niagara sistemini yeniden derletir ve biter bitmez döner; hatasızsa true. */
	UFUNCTION(BlueprintCallable, Category = "Aether9|Editor") static bool CompileNiagara(UObject* System);
};
