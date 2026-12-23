// A9PhotoSubsystem.h
// Fotoğraf modu: oyun durur, kamera serbest dolaşır, mercek / film görünümü / netlik seçilir, kare dosyaya yazılır.
//
//  - Uçuşa, göreve ve kayda hiçbir şey yazmaz: yalnız duraklatma, geçici bir kamera ve görüş hedefi. Çıkınca üçü de geri verilir.
//  - Açılış: F9 ya da duraklatma menüsü > Photo Mode. Çıkış: Esc, F9, B.
//  - Kareler: Belgeler/Aether9/Photos (testte Saved/Screenshots).
//
// Konsol: a9.Foto ac | kapat | cek | satir <0-5> <yön> | git <ileri> <sağ> <yukarı> (m) | bak <yaw> <pitch> | durum
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "Engine/Scene.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9PhotoSubsystem.generated.h"

class ACameraActor;
class APlayerController;

/** Sol altta küçük ayar listesi. Fotoğrafa girmez. */
UCLASS()
class AETHER9_API UA9PhotoWidget : public UUserWidget
{
	GENERATED_BODY()

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
};

UCLASS()
class AETHER9_API UA9PhotoSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return true; }

	bool IsActive() const { return bActive; }
	/** Yalnız uçuş sürerken; menü, film ya da sekans açıkken false. */
	bool CanOpen() const;
	bool Open();
	void Close();
	bool Take();
	void Change(int32 InRow, int32 Direction);
	void Move(const FVector& LocalCm);
	void Turn(float Yaw, float Pitch, float Roll);

	static constexpr int32 RowCount = 6;
	FString RowName(int32 Row) const;
	FString RowValue(int32 Row) const;
	int32 GetRow() const { return Row; }
	bool IsPanelShown() const { return bPanel; }
	const FString& GetNotice() const { return Notice; }
	bool IsPad() const { return bPad; }
	static FString Folder();
	FString DebugState() const;

private:
	void Apply();
	void ReadInput(APlayerController* PC, float Dt);

	UPROPERTY(Transient) TObjectPtr<ACameraActor> Rig;
	UPROPERTY(Transient) TObjectPtr<UA9PhotoWidget> Widget;
	UPROPERTY(Transient) TArray<TObjectPtr<UUserWidget>> Hidden;
	TArray<ESlateVisibility> HiddenWas;
	TWeakObjectPtr<AActor> Before;
	FPostProcessSettings Base;
	FVector Origin = FVector::ZeroVector;
	FString Notice;
	FString PendingFile;
	float PendingTime = 0.f;
	float NoticeTime = 0.f;
	int32 Row = 0;
	int32 Lens = 2, Look = 0, Light = 0, Focus = 0, Frame = 0;
	int32 Taken = 0;
	bool bActive = false, bPanel = true, bPad = false, bWasPaused = false;
};
