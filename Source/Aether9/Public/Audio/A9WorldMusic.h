// A9WorldMusic.h - Dünya görevlerinin uyarlanır müziği: üç kalıcı tema (Özgürlük, Hayret, İnsanlık), her biri birlikte çalan köklerden (stem) oluşur.
// Kural: müzik oyuncuyu izler, oyuncu müziği değil. Kamera ve kontrol hiç değişmez. Asıl hâl sessizliktir: durunca çekilir, uzun yolda ara verir.
// Hiçbir sistemi bilmez; durum dışarıdan Sense ile gelir. Var olan radyo, imza ve katman müziklerinin yerini almaz; radyo açıkken susar.
// CVar: a9.DunyaMuzik 0|1     Konsol: a9.Tema durum | hayret | insanlik | ikisi | sus
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "A9WorldMusic.generated.h"

class UAudioComponent;
class USoundBase;

namespace A9World
{
	/** Kökler: 0-4 Özgürlük (tel, ritim, bas, gitar, geniş), 5-8 Hayret (gök, yaylı, parıltı, zirve), 9-12 İnsanlık (yol, vurma, yaylı, korno). */
	constexpr int32 StemCount = 13, WonderFirst = 5, HumanFirst = 9;
	constexpr float FreedomLong = 110.769f, PieceLong = 80.f, FreedomBar = 2.3077f;      // s
	enum class ETheme : uint8 { None, Freedom, Wonder, Humanity, Both };

	/** Oyuncunun o anki hâli. */
	struct FSense
	{
		float Speed = 0.f;        // sürüş hızı, m/s; yürürken 0
		float Wide = 0.f;         // manzaranın açıklığı, 0 sık orman ya da kapalı yer, 1 kıyı
		bool bRide = false;       // bisiklet ya da araç
		bool bOutside = false;
		bool bVoice = false;      // biri konuşuyor: müzik kısılır
		bool bBlocked = false;    // radyo açık, alarm var: müzik çalmaz
	};

	/** Saf karar çekirdeği: ses motoru olmadan sınanır. */
	struct AETHER9_API FScore
	{
		float Level[StemCount] = {};
		ETheme Now = ETheme::None;
		float At = 0.f;           // çalan temanın kaçıncı saniyesi
		float Moving = 0.f, Still = 0.f, Rest = 0.f, Drive = 0.f, Duck = 1.f, Played = 0.f;
		bool bEnding = false;
		int32 Starts = 0;
		void Tick(float Dt, const FSense& S);
		/** Bir keşif anı: Hayret, İnsanlık ya da ikisi bir kez baştan sona çalar. Çalan müzik varsa ya da ara yeni başladıysa beklemeden vazgeçer. */
		bool Reveal(ETheme T, const FSense& S);
		void Stop() { bEnding = true; }
		bool IsSilent() const { for (const float L : Level) { if (L > 0.002f) { return false; } } return true; }
	private:
		float Goal[StemCount] = {};
		int32 Bar = -1;
	};
	AETHER9_API bool SelfTest(FString& Out);
}

UCLASS()
class AETHER9_API UA9WorldMusic : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return false; }
	static UA9WorldMusic* Get(const UObject* Context);

	/** Her karede haber verilir; haber kesilirse müzik kendiliğinden çekilir. */
	void Feel(const A9World::FSense& S);
	/** Once: bu oturumda bir kez. Boşsa her seferinde. */
	void Reveal(A9World::ETheme T, FName Once = NAME_None);
	bool IsSounding() const { return !Score.IsSilent(); }
	void Hush() { Score.Stop(); }
	FString Debug() const;

private:
	void Load();
	void StopAll();
	UPROPERTY(Transient) TArray<TObjectPtr<USoundBase>> Kept;
	UPROPERTY(Transient) TArray<TObjectPtr<UAudioComponent>> Voices;
	TSharedPtr<struct FStreamableHandle> Loading;
	A9World::FScore Score;
	A9World::FSense Sense;
	A9World::ETheme Playing = A9World::ETheme::None;
	TSet<FName> Seen;
	float Since = 99.f;
	int32 PlayedStarts = 0;
};
