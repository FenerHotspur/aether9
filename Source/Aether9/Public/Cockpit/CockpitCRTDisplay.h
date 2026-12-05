// CockpitCRTDisplay.h
// Kokpit içi fiziksel ekran: bir UMG widget'ını Render Target'a çizer ve o dokuyu ekran
// mesh'inin CRT materyaline verir. Widget HİÇBİR ZAMAN oyuncunun ekranına eklenmez;
// görüntü yalnızca kokpitteki tüpün içinde, CRT shader'ından geçerek görünür.
//
// Neden Widget Component değil: Widget Component kendi dörtgenini de sahneye çizer ve
// gizlendiğinde çizimi durdurur. Burada onun içeride kullandığı aynı çizici
// (FWidgetRenderer) doğrudan kullanılır: tek çıktı Render Target'tır.
//
// DSKY, radar ve sistem ekranlarının hepsi bu sınıftan türeyen Blueprint'lerdir;
// yalnızca Screen Widget Class ve materyal örneği değişir.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "CockpitCRTDisplay.generated.h"

class ASpacecraftActor;
class FWidgetRenderer;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;
class UTextureRenderTarget2D;
class UUserWidget;

UCLASS(Blueprintable)
class AETHER9_API ACockpitCRTDisplay : public AActor
{
	GENERATED_BODY()

public:
	ACockpitCRTDisplay();

	virtual void Tick(float DeltaSeconds) override;

	UFUNCTION(BlueprintPure, Category = "Cockpit|CRT")
	UUserWidget* GetScreenWidget() const { return ScreenWidget; }

	UFUNCTION(BlueprintPure, Category = "Cockpit|CRT")
	UTextureRenderTarget2D* GetRenderTarget() const { return RenderTarget; }

	UFUNCTION(BlueprintPure, Category = "Cockpit|CRT")
	UMaterialInstanceDynamic* GetScreenMaterial() const { return ScreenMaterial; }

	UFUNCTION(BlueprintPure, Category = "Cockpit|CRT")
	ASpacecraftActor* GetSpacecraft() const { return Spacecraft; }

	/** İçerik değişti: bir sonraki yenilemede yeniden çiz (Redraw Only When Dirty açıkken). */
	UFUNCTION(BlueprintCallable, Category = "Cockpit|CRT")
	void MarkDirty() { bDirty = true; }

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	/**
	 * Widget oluşturuldu. Burada widget'a aracı verin ve delegelere bağlayın
	 * (ör. Guidance Computer → On Display Changed).
	 */
	UFUNCTION(BlueprintImplementableEvent, Category = "Cockpit|CRT", meta = (DisplayName = "On Screen Widget Created"))
	void K2_OnScreenWidgetCreated(UUserWidget* Widget, ASpacecraftActor* OwningSpacecraft);

	/** Tüp gövdesi + ekran yüzeyi. Ekran yüzeyi ayrı bir materyal yuvası olmalı. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> ScreenMesh;

	/** Ekran içeriği. Siyah zemin üzerine BEYAZ çizin; rengi CRT materyali verir. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|CRT")
	TSubclassOf<UUserWidget> ScreenWidgetClass;

	/** Render Target çözünürlüğü. Dönemin tüpleri için düşük tutun. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|CRT")
	FIntPoint Resolution = FIntPoint(512, 384);

	/** İçeriğin yeniden çizilme hızı (Hz). Titreme ve tarama shader'da; bu yalnızca veri. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|CRT", meta = (ClampMin = "1.0", ClampMax = "60.0"))
	float RefreshHz = 15.f;

	/**
	 * Doğru: ekran yalnızca Mark Dirty çağrıldığında yeniden çizilir (DSKY gibi olay
	 * güdümlü ekranlar için; çoğu karede maliyet sıfır). Yanlış: Refresh Hz hızında sürekli.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|CRT")
	bool bRedrawOnlyWhenDirty = false;

	/** ScreenMesh üzerinde CRT materyalinin bulunduğu yuva. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|CRT", meta = (ClampMin = "0"))
	int32 ScreenMaterialSlot = 0;

	/** CRT materyalindeki doku parametresi. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|CRT")
	FName TextureParameterName = TEXT("ScreenTexture");

	/** Bara A enerjisizken içerik yeniden çizilmez (sönme efekti materyalde). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|CRT")
	bool bRequiresPower = true;

private:
	void DrawScreen(float DeltaSeconds);

	UPROPERTY(Transient)
	TObjectPtr<UUserWidget> ScreenWidget;

	UPROPERTY(Transient)
	TObjectPtr<UTextureRenderTarget2D> RenderTarget;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> ScreenMaterial;

	UPROPERTY(Transient)
	TObjectPtr<ASpacecraftActor> Spacecraft;

	/** Slate çizici; render iş parçacığında temizlenir (EndPlay). */
	FWidgetRenderer* WidgetRenderer = nullptr;

	float RedrawAccumulator = 0.f;
	bool bDirty = true;
};
