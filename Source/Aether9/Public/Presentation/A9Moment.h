// A9Moment.h - önemli anların dili: tür, müzik imzası, süre, öncelik, sıra. Dünyadan bağımsız, sınanabilir.
// Menüler bu sistemin dışındadır. Küçük olaylar yazısızdır (sahibin kuralı, a9.EkranYazi); yazı yalnız Word = true olan anlarda, birkaç saniye görünür.
#pragma once

#include "CoreMinimal.h"

enum class EA9Moment : uint8
{
	Enter, Accepted, Started, GoalNew, GoalChanged, GoalDone, Complete, Failed, Checkpoint, Place, Milestone,
	TechFound, TechReady, Research, BaseGrown, MarsLanding, Docking, AllClear, CrewDeed, Story, Count
};

/** Hareketin karakteri; her ailenin girişi, duruşu ve çıkışı ayrıdır. */
enum class EA9MomentStyle : uint8 { Sound, Dossier, Ceremony, Still, Mark, Map, Teleprinter, Survey, Letter };

struct FA9MomentSpec
{
	const TCHAR* Name;
	EA9MomentStyle Style;
	const TCHAR* Sound;        // /Game/Aether9/Presentation/Audio
	float Seconds;             // ekranda; yazısızda işaretin süresi
	uint8 Priority;            // büyük olan önce; en az 8 olan sıradakini keser
	float Gap;                 // aynı türün iki örneği arasında en az, s
	float Patience;            // sırada bu kadar bekler, sonra düşer (geç kalmış haber verilmez)
	bool bWord;                // yazı gösterir
};

struct FA9MomentCard
{
	EA9Moment Kind = EA9Moment::Enter;
	FString Key;                       // aynı anahtar oturumda bir kez
	FString Meta, Title, Under;        // belge satırı, ad, açıklama (İngilizce; ekranda çevrilir)
	TArray<FString> Rows;              // görev sonu: tamamlananlar
	double At = 0.0;                   // istendiği an
};

namespace A9Moments
{
	AETHER9_API const FA9MomentSpec& Spec(EA9Moment K);
	/** Çıkış ne zaman başlar, s. */
	AETHER9_API float ExitAt(EA9Moment K);

	/** Tek sıra: iki imza asla üst üste binmez, aynı olay iki kez duyurulmaz. */
	class AETHER9_API FQueue
	{
	public:
		/** false = tekrar ya da çok sık; yok sayıldı. */
		bool Push(const FA9MomentCard& C, double Now);
		/** bOpen: şimdi gösterilebilir (menü, film, fotoğraf kipi yok). Yeni kart başladıysa true. */
		bool Tick(double Now, bool bOpen);
		const FA9MomentCard* Current() const { return bShowing ? &Card : nullptr; }
		double Age(double Now) const { return Now - Began; }
		/** Daha önemli bir an gelince çıkış öne alınır. */
		bool IsLeaving() const { return bRush; }
		int32 Waiting() const { return Line.Num(); }
		void Clear() { Line.Reset(); bShowing = false; }
		int32 Shown = 0, Dropped = 0;
	private:
		TArray<FA9MomentCard> Line;
		TSet<FString> Seen;
		double Last[static_cast<int32>(EA9Moment::Count)] = {};
		bool bEver[static_cast<int32>(EA9Moment::Count)] = {};
		FA9MomentCard Card;
		double Began = 0.0, Ends = 0.0, Rest = 0.0;
		bool bShowing = false, bRush = false;
	};

	/** Uyarlanır müzik: tehlike ve sakinlikten dört katmanın sesi. Sessizlik asıl hâldir. */
	struct AETHER9_API FScore
	{
		float Danger = 0.f;            // yumuşatılmış 0..1
		float Level[4] = {};           // Sakin, Merak, Gerilim1, Gerilim2
		float Quiet = 0.f;             // olaysız geçen süre, s
		float Breath = 0.f;            // sakin parçanın kalan süresi
		float Next = 140.f;            // bir sonraki sakin parçaya kadar gereken sessizlik
		int32 Played = 0;
		void Tick(float Dt, float RawDanger, bool bExploring, bool bHush);
		bool IsSilent() const { return Level[0] + Level[1] + Level[2] + Level[3] < 0.004f; }
	};

	AETHER9_API bool SelfTest(FString& Out);
}
