// A9ExpeditionIndoor.cpp : üssün içine girilen binaları. Kapıdan yürüyerek girilir; aynı anda bir oda kuruludur (4 GB kart).
// Oda gerçek yerinde durur: camlardan gerçek üs ve rampadaki gerçek roket görünür. Oyuncu içerideyken binanın dış modeli gizlenir. Işık: Tools/a9_oda_pisir.py.
// 0: ATEŞLEME ODASI 1 (Tools/a9_ao_oda.py), görev kontrolün üst katı. 1: YEMEKHANE (Tools/a9_ym_yemek.py), postane binası.
// 2: YATAKHANE 14-B, 6. ODA (Tools/a9_yk_oda.py): Thomas'ın kalkıştan önceki odası; telefondan evi aranır (Documentation/USSUN_HIKAYESI.md).
// 9: ELEKTRİK ATÖLYESİ (Tools/a9_el_atolye.py), Hangar B'nin batı yüzündeki kapı; cihazlar A9ExpeditionShop.cpp.
// 11: LABORATUVAR (Tools/a9_la_lab.py), kontrol binasının kuzey yüzü; terazi ve musluk A9ExpeditionShop.cpp.
// 12: GÖREV KONTROL MERKEZİ (Tools/a9_gm_merkez.py), kontrol binasının kuzey yüzü; projeksiyon ve koltuk A9ExpeditionMocr.cpp.
// 10: BİLGİSAYAR ODASI (Tools/a9_bi_bilgi.py), kontrol binasının doğu yüzündeki yangın kapısı; makaralar ve saat A9ExpeditionShop.cpp.
// 8: LOKANTA (Tools/a9_ln_oda.py), Port Halcyon'un ana caddesi; dışı SM_KB_Lokanta (A9ExpeditionTown.cpp).
// 7: evin üst katı (Tools/a9_eu_ev_ust.py); yalnız merdivenden.
// 6: THOMAS'IN EVİ, alt kat (Tools/a9_ei_ev_ici.py); dışı A9ExpeditionHome.cpp.
// 5: MÜRETTEBAT BARI (Tools/a9_br_bar.py): lojmanın sokak yanındaki kapısı.
// 4: GİRİŞ HOLÜ (Tools/a9_lb_lobi.py): görev kontrolün cam kapısı buraya açılır; arka duvardaki asansör ateşleme odasına (0) çıkar.
// 3: ARŞİV OFİSİ (Tools/a9_of_arsiv.py), görev kontrol binasının batı kanadı, zemin kat: raflar, dosyalar ve çalışan makaralı teyp (A9TapeDeck).
// Eksen: odanın kendisi, metre, sağ elli; +X pencere, sıfır odanın ortası. Ateşleme odasının baş masasında yoklama başlatılır: dokuz istasyon sırayla cevap verir, lambaları yanar.

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crew/A9CrewBody.h"
#include "Engine/World.h"
#include "Environment/A9Touch.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "Media/A9MediaSet.h"
#include "Media/A9Papers.h"
#include "Media/A9TapeDeck.h"
#include "Misc/Paths.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "UI/A9Subtitle.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Indoor, Log, All);

namespace
{
	/** Oda: modeli, yeri ve dönüklüğü (tünel ekseni), dışarıdaki kapı, dışarı çıkınca bakış, içerideki ilk yer ve bakış, çıkış bölgesi (oda ekseni). */
	struct FIndoor { const TCHAR* Mesh; const TCHAR* Hum; float HumLevel; FVector At; double Yaw; FBox2D DoorBox; FVector OutAt; double OutYaw; FVector2D InAt; double InYaw; FBox2D Leave; A9Acoustics::ERoom Room; };
	const FIndoor Indoor[] = {
		{ TEXT("SM_AO_Oda"), TEXT("SW_AO_Oda"), 0.42f, FVector(75.0, 104.0, 8.0), -22.2, FBox2D(FVector2D(-999.0, -999.0), FVector2D(-998.0, -998.0)), FVector(81.0, 84.1, 0.0), -90.0, FVector2D(-8.9, 0.0), 0.0, FBox2D(FVector2D(-10.5, -0.65), FVector2D(-9.45, 0.65)), A9Acoustics::ERoom::Firing },
		{ TEXT("SM_YM_Oda"), TEXT("SW_YM_Oda"), 0.40f, FVector(29.5, 62.0, 0.14), 0.0, FBox2D(FVector2D(35.6, 65.9), FVector2D(36.95, 68.3)), FVector(38.3, 67.1, 0.0), 0.0, FVector2D(4.6, 5.1), 200.0, FBox2D(FVector2D(5.75, 3.9), FVector2D(7.5, 6.3)), A9Acoustics::ERoom::Mess },
		{ TEXT("SM_YK_Oda"), TEXT("SW_YK_Oda"), 0.34f, FVector(64.5, 140.45, 0.14), 0.0, FBox2D(FVector2D(55.8, 141.85), FVector2D(56.8, 142.80)), FVector(54.6, 142.33, 0.0), 180.0, FVector2D(-1.55, 1.75), -35.0, FBox2D(FVector2D(-2.6, 1.45), FVector2D(-2.02, 2.32)), A9Acoustics::ERoom::Briefing },
		{ TEXT("SM_OF_Oda"), TEXT("SW_OF_Oda"), 0.34f, FVector(58.9, 104.0, 0.14), 180.0, FBox2D(FVector2D(54.9, 106.2), FVector2D(56.0, 107.2)), FVector(54.0, 106.7, 0.0), 180.0, FVector2D(1.75, -2.65), 165.0, FBox2D(FVector2D(2.52, -3.15), FVector2D(3.4, -2.25)), A9Acoustics::ERoom::Briefing },
		{ TEXT("SM_LB_Oda"), TEXT("SW_LB_Oda"), 0.36f, FVector(81.0, 95.0, 0.14), -90.0, FBox2D(FVector2D(79.5, 85.4), FVector2D(82.5, 86.6)), FVector(81.0, 84.1, 0.0), -90.0, FVector2D(6.5, 0.0), 180.0, FBox2D(FVector2D(7.55, -1.95), FVector2D(9.0, 1.95)), A9Acoustics::ERoom::Hall },
		{ TEXT("SM_BA_Oda"), TEXT("SW_BA_Oda"), 0.40f, FVector(62.0, 154.3, 0.14), 0.0, FBox2D(FVector2D(55.8, 156.02), FVector2D(56.8, 156.96)), FVector(54.6, 156.49, 0.0), 180.0, FVector2D(-3.85, 2.10), -28.0, FBox2D(FVector2D(-5.4, 1.72), FVector2D(-4.42, 2.66)), A9Acoustics::ERoom::Briefing },
		{ TEXT("SM_EI_Oda"), TEXT("SW_EI_Oda"), 0.36f, FVector(47.25, 2318.50, 0.90), 90.0, FBox2D(FVector2D(46.70, 2317.50), FVector2D(47.80, 2318.25)), FVector(47.25, 2316.70, 0.0), 270.0, FVector2D(1.0, 0.0), -25.0, FBox2D(FVector2D(-1.0, -0.46), FVector2D(0.42, 0.46)), A9Acoustics::ERoom::Briefing },
		{ TEXT("SM_EU_Oda"), TEXT("SW_EI_Oda"), 0.22f, FVector(47.25, 2318.50, 4.00), 90.0, FBox2D(FVector2D(-999.0, -999.0), FVector2D(-998.0, -998.0)), FVector(47.25, 2316.70, 0.0), 270.0, FVector2D(7.25, -0.25), 180.0, FBox2D(FVector2D(6.55, 0.30), FVector2D(7.5, 1.18)), A9Acoustics::ERoom::Briefing },
		{ TEXT("SM_LN_Oda"), TEXT("SW_YM_Oda"), 0.34f, FVector(29.95, 421.50, 0.14), 90.0, FBox2D(FVector2D(33.30, 422.10), FVector2D(34.20, 423.20)), FVector(34.85, 422.65, 0.0), 0.0, FVector2D(1.15, -2.15), 90.0, FBox2D(FVector2D(0.70, -4.0), FVector2D(1.60, -2.72)), A9Acoustics::ERoom::Mess },
		{ TEXT("SM_EL_Oda"), TEXT("SW_EL_Oda"), 0.36f, FVector(110.4, 45.1, 0.14), 0.0, FBox2D(FVector2D(105.0, 46.45), FVector2D(105.95, 47.55)), FVector(104.1, 47.0, 0.0), 180.0, FVector2D(-3.35, 1.9), -28.0, FBox2D(FVector2D(-5.2, 1.40), FVector2D(-3.98, 2.40)), A9Acoustics::ERoom::Briefing },
		{ TEXT("SM_BI_Oda"), TEXT("SW_BI_Oda"), 0.40f, FVector(88.6, 105.45, 0.14), 180.0, FBox2D(FVector2D(93.0, 103.4), FVector2D(94.1, 104.6)), FVector(95.0, 104.0, 0.0), 0.0, FVector2D(-3.2, 1.45), -20.0, FBox2D(FVector2D(-5.0, 0.95), FVector2D(-3.78, 1.95)), A9Acoustics::ERoom::Briefing },
		{ TEXT("SM_LA_Oda"), TEXT("SW_LA_Oda"), 0.38f, FVector(78.55, 112.1, 0.14), -90.0, FBox2D(FVector2D(79.4, 116.0), FVector2D(80.6, 117.1)), FVector(80.0, 118.0, 0.0), 90.0, FVector2D(-3.2, 1.45), -20.0, FBox2D(FVector2D(-5.0, 0.95), FVector2D(-3.78, 1.95)), A9Acoustics::ERoom::Briefing },
		{ TEXT("SM_GM_Oda"), TEXT("SW_GM_Oda"), 0.40f, FVector(68.0, 110.4, 0.14), -90.0, FBox2D(FVector2D(67.4, 116.0), FVector2D(68.6, 117.1)), FVector(68.0, 118.0, 0.0), 90.0, FVector2D(-4.9, 0.0), 0.0, FBox2D(FVector2D(-6.8, -0.52), FVector2D(-5.48, 0.52)), A9Acoustics::ERoom::Firing },
		// 13: Port Halcyon istasyonunun bekleme salonu (Tools/a9_is_bekleme.py). Yer: hattın S 107, W -12,4 noktası (A9ExpeditionRail.cpp). Buradaki kapı peronunkidir; sokak kapısı aşağıda.
		{ TEXT("SM_IS_Oda"), TEXT("SW_LB_Oda"), 0.26f, FVector(187.6, -3107.0, 1.575), 90.0, FBox2D(FVector2D(191.2, -3106.4), FVector2D(192.3, -3104.8)), FVector(193.0, -3105.6, 0.0), 0.0, FVector2D(1.4, -2.6), 90.0, FBox2D(FVector2D(0.75, -5.0), FVector2D(2.05, -3.62)), A9Acoustics::ERoom::Hall } };
	const FBox2D StreetIn(FVector2D(182.2, -3108.0), FVector2D(183.6, -3106.0)), StreetOut(FVector2D(-0.65, 3.62), FVector2D(0.65, 5.0));      // istasyonun sokak kapısı: dışarıdan, içeriden
	bool bByStreet = false;
	int32 Inside = -1;                                                         // oyuncunun içinde olduğu oda: yer ve yürüme kuralı onunkidir
	constexpr double Tier = 0.54, TierX = -3.6;

	FVector2D ToIndoor(double X, double Y) { const FIndoor& R = Indoor[FMath::Max(Inside, 0)]; return (FVector2D(X, Y) - FVector2D(R.At)).GetRotated(-R.Yaw); }
	FVector FromIndoor(const FVector2D& L) { const FIndoor& R = Indoor[FMath::Max(Inside, 0)]; const FVector2D P = L.GetRotated(R.Yaw) + FVector2D(R.At); return FVector(P.X, P.Y, 0.0); }
	FVector IndoorUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	bool Within(const FBox2D& B, const FVector2D& P) { return P.X > B.Min.X && P.X < B.Max.X && P.Y > B.Min.Y && P.Y < B.Max.Y; }

	/** Yemekhane masaları: Tools/a9_ym_yemek.py MASA ile aynı. */
	const FVector2D Board[] = { { -0.9, -6.6 }, { -0.9, -3.6 }, { -0.9, -0.6 }, { 1.9, -6.6 }, { 1.9, -3.6 }, { 1.9, -0.6 }, { 4.6, -6.6 }, { 4.6, -3.6 }, { 4.6, -0.6 }, { -0.9, 6.6 }, { 2.0, 6.9 } };
	/** Konsollar: Tools/a9_ao_oda.py KON ile aynı sıra ve yer. */
	const FVector Desk[] = { { 5.2, -6.4, 0 }, { 5.2, 0, 0 }, { 5.2, 6.4, 0 }, { 0.8, -6.4, 0 }, { 0.8, 0, 0 }, { 0.8, 6.4, 0 }, { -6.3, -6.4, Tier }, { -6.3, 0, Tier }, { -6.3, 6.4, Tier } };
	struct FCall { int32 Station; const TCHAR* Who; const TCHAR* Line; };       // Station < 0: yönetici
	/** Yoklama: ses dosyaları SW_AO_Go_<sıra>. Hava satırının ikinci hali yağmurdadır (SW_AO_Go_Yagmur). */
	const FCall Calls[] = {
		{ 7, TEXT("LAUNCH DIRECTOR"), TEXT("All stations on the loop. Go or no go for crew access.") },
		{ 0, TEXT("PROPELLANT"), TEXT("Propellant, go. The tanks are full and very cold.") },
		{ 1, TEXT("GUIDANCE"), TEXT("Guidance, go. It knows where it is. It is quite proud of that.") },
		{ 2, TEXT("PAD SYSTEMS"), TEXT("Pad systems, go. The arm is out and the light is on.") },
		{ 3, TEXT("LIFE SUPPORT"), TEXT("Life support, go.") },
		{ 4, TEXT("TRACKING"), TEXT("Tracking, go. All the way around.") },
		{ 5, TEXT("TEST CONDUCTOR"), TEXT("Test conductor, go. No open items.") },
		{ 6, TEXT("FLIGHT SURGEON"), TEXT("Surgeon, go. If he ate his breakfast.") },
		{ 8, TEXT("WEATHER"), TEXT("Weather, go. Look out of the window.") },
		{ -1, TEXT("LAUNCH DIRECTOR"), TEXT("Thank you. Crew?") },
		{ -1, TEXT("LAUNCH DIRECTOR"), TEXT("Crew is standing in my firing room. Will somebody please give that man a ride to the pad.") } };
	/** Odadaki görevliler (Tools/a9_ao_kadro.py): oturanın sandalyesi modelde yerindedir. Station: yoklamada konuştuğu yer. */
	struct FIndoorSeat { int32 Room, Person, Station; FVector At; bool bSit; double Yaw = 0.0; bool bMoon = false; };       // bMoon: yalnız 20-21 Temmuz 1969'da, televizyonun başında
	const FIndoorSeat IndoorSeat[] = { { 0, 43, 7, FVector(-6.95, 2.62, Tier), false }, { 0, 44, 1, FVector(4.19, -1.35, 0.0), true }, { 0, 45, 3, FVector(-0.21, -6.45, 0.0), true },
		{ 1, 46, -1, FVector(-4.55, -1.2, 0.0), false, 0.0 }, { 1, 37, -1, FVector(1.27, -3.19, 0.0), true, 0.0 }, { 1, 35, -1, FVector(2.52, -3.98, 0.0), true, 180.0 },
		{ 1, 42, -1, FVector(0.42, 5.55, 0.0), false, 88.0, true }, { 1, 34, -1, FVector(0.95, 4.72, 0.0), false, 96.0, true }, { 1, 33, -1, FVector(-0.05, 4.35, 0.0), false, 78.0, true },
		{ 3, 47, -1, FVector(-0.27, 0.51, 0.0), true, 6.0 },                        // arşivci Joan Hale (Tools/a9_of_kadro.py)
		{ 4, 48, -1, FVector(0.25, 4.48, 0.0), true, -90.0 },
		{ 5, 49, -1, FVector(-0.75, -2.22, 0.0), false, 90.0 },
		{ 8, 59, -1, FVector(-0.62, 1.80, 0.0), false, -90.0 },                    // lokantanın garsonu, tezgâhın arkasında (Tools/a9_kb_halk2.py)
		{ 4, 63, -1, FVector(-2.10, 2.70, 0.0), false, -70.0 } };       // Connie Hale: evrak, santral ve tren saatleri (Documentation/CONNIE_HALE.md)

	/** Odanın sahibinin sözleri: her biri bir kez, yalnız sebebi olunca (TickHost). Sesler SW_OF_Joan_<sıra>, SW_LB_Ruth_<sıra> (Tools/a9_of_joan.py). */
	constexpr int32 JoanSeat = 9, RuthSeat = 10, WaltSeat = 11;
	enum EHost : int32 { JoanFeet, JoanOwnTape, JoanNine, JoanMarlow, JoanStapler, RuthMorning, RuthWater, RuthBack, RuthEgg, RuthBook, WaltShut, WaltMilk, WaltTab, WaltRadio, WaltStool, HostCount };
	struct FHostLine { const TCHAR* Sound; const TCHAR* Line; };
	const FHostLine HostLine[HostCount] = {
		{ TEXT("SW_OF_Joan_0"), TEXT("Please wipe your feet. The paper can tell.") },
		{ TEXT("SW_OF_Joan_1"), TEXT("Oh, no. Not that one. I sound like my mother.") },
		{ TEXT("SW_OF_Joan_2"), TEXT("It isn't broken. It's waiting.") },
		{ TEXT("SW_OF_Joan_3"), TEXT("That was meant to be in the drawer. I'm sorry. It is a good file.") },
		{ TEXT("SW_OF_Joan_4"), TEXT("The stapler has been found, if anyone asks.") },
		{ TEXT("SW_LB_Ruth_0"), TEXT("Good morning, Commander. Third floor. They are all pretending not to wait.") },
		{ TEXT("SW_LB_Ruth_1"), TEXT("It squirts to the left. It has always squirted to the left.") },
		{ TEXT("SW_LB_Ruth_2"), TEXT("I heard them say go. It comes down through the ceiling.") },
		{ TEXT("SW_LB_Ruth_3"), TEXT("There is egg on your collar. I won't tell.") },
		{ TEXT("SW_LB_Ruth_4"), TEXT("Your daughter is on page one. She has better handwriting than you.") },
		{ TEXT("SW_BA_Walt_0"), TEXT("We're closed until four. Sit down.") },
		{ TEXT("SW_BA_Walt_1"), TEXT("Milk. On the house. You always pay for two, so we're ahead.") },
		{ TEXT("SW_BA_Walt_2"), TEXT("That one stays open. Don't ask me why. You know why.") },
		{ TEXT("SW_BA_Walt_3"), TEXT("Not too loud. The ice sulks.") },
		{ TEXT("SW_BA_Walt_4"), TEXT("Nobody has moved the first stool. I dust it.") } };
	uint32 HostSaid = 0;
	/** Asansör: giriş holünün arka duvarı ile ateşleme odasının arka kapısı arasında. */
	const FBox2D LiftBox(FVector2D(-8.4, -1.80), FVector2D(-7.42, 1.80));
	constexpr int32 Lobby = 4, Firing = 0, Bar = 5, House = 6, Upstairs = 7, Diner = 8, Shop = 9, Computer = 10, Lab = 11, Mission = 12, Station = 13;
	const FBox2D StairBox(FVector2D(3.0, 0.22), FVector2D(3.46, 1.08));       // evin merdiveninin dibi
	const FVector2D FountainAt(-6.55, -5.36);
	bool MoonDay() { const int32 D = A9Media::Today(); return D == 19690720 || D == 19690721; }
	const TCHAR* const WetLine = TEXT("Weather. It is wet, and it is inside the limits. Go.");
	const TCHAR* const FedLine = TEXT("Surgeon, go. He ate his breakfast. I checked.");
	const TCHAR* const CookLine = TEXT("Eggs, toast and coffee. Sit anywhere, Commander.");
	constexpr int32 SurgeonCall = 7, WeatherCall = 8;
	/** Kantinde aynı masada oturan iki kişi (IndoorSeat 4 yol işçisi, 5 biletçi). Konuşma odanın o anki hâlinden seçilir, her biri bir kez geçer; bitince susarlar. Sesler SW_YM_Soh_<konuşma>_<satır> (Tools/a9_ym_ses.py). */
	enum class ETableWhen : uint8 { Any, Tv, Day, Rain, Fed };
	struct FTableLine { int32 Seat; const TCHAR* Line; };
	struct FTable { ETableWhen When; TArray<FTableLine> Lines; };
	const TArray<FTable>& Tables()
	{
		static const TArray<FTable> T = {
			{ ETableWhen::Tv, { { 5, TEXT("Is that the whole programme?") }, { 4, TEXT("It's a test card.") }, { 5, TEXT("It was a test card yesterday.") }, { 4, TEXT("That was a different one.") } } },
			{ ETableWhen::Day, { { 4, TEXT("The Russians have one going to the Moon as well. Fifteen, they call it.") }, { 5, TEXT("What is it for?") }, { 4, TEXT("Nobody knows. The man on the radio didn't know for four minutes.") }, { 5, TEXT("Then somebody up there will have to give way.") }, { 4, TEXT("I paint the lines. Ask me.") } } },
			{ ETableWhen::Rain, { { 4, TEXT("It's raining on my road.") }, { 5, TEXT("Is that bad?") }, { 4, TEXT("It's wet paint.") }, { 5, TEXT("Since when?") }, { 4, TEXT("Since ten minutes before the rain.") } } },
			{ ETableWhen::Fed, { { 5, TEXT("He ate all of it. That's a good sign.") }, { 4, TEXT("That's eggs. Eggs aren't a sign.") }, { 5, TEXT("No sandwich in the pocket this time.") }, { 4, TEXT("Look again.") } } },
			{ ETableWhen::Any, { { 5, TEXT("Where were you when that Russian stepped outside? Sixty-five.") }, { 4, TEXT("In a ditch. Working.") }, { 5, TEXT("Twelve minutes, he was out there. On a line.") }, { 4, TEXT("I've had lunches longer than that.") }, { 5, TEXT("Not with that view.") } } },
			{ ETableWhen::Any, { { 4, TEXT("My girl asked me what I do at the space centre.") }, { 5, TEXT("What did you say?") }, { 4, TEXT("I said nobody gets to the Moon without crossing my road.") }, { 5, TEXT("That's true, you know.") }, { 4, TEXT("I know it's true. I was there.") } } } };
		return T;
	}
	uint32 TableSaid = 0;                                                       // bu oturumda geçen konuşmalar
	/** Evi arama: ses dosyaları SW_YK_Ara_<sıra>. Gap: satırdan sonraki sessizlik, saniye. Nora 18 yaşında; "park" ailenin şakasıdır (mektuplar). */
	struct FHome { const TCHAR* Who; const TCHAR* Line; float Gap; };
	const FHome Home[] = {
		{ TEXT("NORA"), TEXT("Hello?"), 0.7f },
		{ TEXT("THOMAS"), TEXT("It's me."), 0.5f },
		{ TEXT("NORA"), TEXT("I know. Nobody else breathes first."), 0.9f },
		{ TEXT("THOMAS"), TEXT("Is your mother there?"), 0.6f },
		{ TEXT("NORA"), TEXT("She's in the chair by the radio. She has her coat on."), 1.5f },
		{ TEXT("THOMAS"), TEXT("Is it cold?"), 0.6f },
		{ TEXT("NORA"), TEXT("No."), 1.6f },
		{ TEXT("THOMAS"), TEXT("Tell her it went well."), 0.7f },
		{ TEXT("NORA"), TEXT("You haven't left yet."), 1.2f },
		{ TEXT("THOMAS"), TEXT("I'm practising."), 1.8f },
		{ TEXT("NORA"), TEXT("Dad. Park it nicely."), 1.1f } };
	/** Çalışan alıcılar (A9MediaSet): oda ekseninde yer, önünün baktığı yön, ölçek, açılışta durduğu yer. bBody 0: odanın modelindeki televizyona yalnız ekran konur. */
	struct FSet { int32 Room; bool bTv, bBody; FVector At; double Yaw; FVector Size; double Dial; int32 Band; bool bOn; int32 Quiet; };
	const FSet SetAt[] = {
		{ 2, false, true, FVector(2.20, 0.215, 0.7625), 180.0, FVector(1.0), 15.17, 1, true, 3 },             // yatakhane: Thomas müziği açık bırakmış
		{ 2, true, false, FVector(1.879, 1.816, 0.84), 186.9, FVector(1.0, 0.96, 0.88), 4.0, 2, false, 0 },
		{ 1, true, true, FVector(0.72, 8.46, 2.02), 270.0, FVector(1.0), 4.0, 2, true, 1 },                   // yemekhane: herkesin gözü kanal 4'te
		{ 1, false, true, FVector(-4.34, 8.50, 0.82), 262.0, FVector(1.0), 880.0, 0, false, 0 },
		{ 0, false, true, FVector(-9.62, 5.95, Tier + 0.76), 8.0, FVector(1.0), 9.58, 1, false, 0 },         // ateşleme odası: kahve masasında
		{ 3, false, true, FVector(-0.55, -3.27, 0.761), 90.0, FVector(1.0), 0.0, 9, false, 0 },
		{ 5, false, true, FVector(-3.35, -2.84, 0.90), 90.0, FVector(1.0), 1240.0, 0, false, 0 },            // bar: arka tezgâhta
		{ 6, false, true, FVector(4.35, -4.97, 0.597), 90.0, FVector(1.0), 1240.0, 0, true, 5 },               // ev: annenin koltuğunun yanında, açık bırakılmış
		{ 6, true, true, FVector(7.13, -1.35, 0.46), 180.0, FVector(1.0), 4.0, 2, false, 0 },
		{ 5, true, true, FVector(1.98, -2.84, 2.02), 80.0, FVector(1.0), 4.0, 2, true, 6 } };              // arşiv: makaralı teyp (bant 9)
	/** Gazeteler: oda, kimlik, yer, üst kenarının baktığı yön. Kitaplıktaki üçü sakladıkları günlerdir; Thomas'ınki Leonov'un sayısıdır (hikâye: kurşun kalemle not). */
	struct FPaperAt { int32 Room; const TCHAR* Id; FVector At; double Yaw; };
	const FPaperAt PaperAt[] = {
		{ 1, TEXT("Courier69"), FVector(1.98, 6.62, 0.748), 90.0 }, { 1, TEXT("Courier69"), FVector(4.60, -0.62, 0.748), 170.0 },
		{ 2, TEXT("Leonov65"), FVector(-0.62, -2.12, 0.662), 250.0 },
		{ 4, TEXT("Courier69"), FVector(1.18, -3.80, 0.420), 20.0 }, { 6, TEXT("F_Home"), FVector(8.86, -2.42, 0.754), 96.0 }, { 6, TEXT("Courier69"), FVector(2.45, -3.30, 0.468), 74.0 }, { 5, TEXT("F_Tab"), FVector(-1.15, -1.30, 1.104), 88.0 }, { 5, TEXT("Courier69"), FVector(0.62, 1.66, 0.755), 74.0 }, { 4, TEXT("F_Visitors"), FVector(0.95, 3.42, 1.082), 268.0 },
		{ 3, TEXT("Apollo68"), FVector(-1.04, -3.20, 0.763), 262.0 },
		{ 3, TEXT("F_Hatch"), FVector(0.31, 0.96, 0.780), 176.0 }, { 3, TEXT("F_Marlow"), FVector(0.57, 1.27, 0.942), 188.0 }, { 3, TEXT("F_Walk"), FVector(-0.06, -3.22, 0.763), 276.0 }, { 3, TEXT("F_Pie"), FVector(-1.61, 3.24, 1.425), 82.0 },
		{ 0, TEXT("Courier69"), FVector(-9.52, 6.55, Tier + 0.762), 184.0 }, { 0, TEXT("Sputnik57"), FVector(-1.30, -12.80, 0.937), 268.0 }, { 0, TEXT("Gagarin61"), FVector(1.55, -12.80, 0.937), 273.0 }, { 0, TEXT("Apollo68"), FVector(3.10, -12.80, 0.937), 266.0 } };
	constexpr double RingFor = 5.2;                                            // iki çalış
}

namespace A9Base
{
	bool Indoors() { return Inside >= 0; }
	bool IndoorNear(double X, double Y) { return Inside >= 0 && FVector2D::Distance(FVector2D(X, Y), FVector2D(Indoor[Inside].At)) < 18.0; }
	A9Acoustics::ERoom IndoorRoom() { return Inside >= 0 ? Indoor[Inside].Room : A9Acoustics::ERoom::None; }
	double IndoorUp(double X, double Y)
	{
		const double Floor = Indoor[FMath::Max(Inside, 0)].At.Z;
		return Inside == 0 ? Floor + Tier * FMath::Clamp((-2.95 - ToIndoor(X, Y).X) / 0.68, 0.0, 1.0) : Floor;
	}
	bool IndoorFree(double X, double Y, double Grow)
	{
		const FVector2D P = ToIndoor(X, Y);
		const double A = FMath::Abs(P.Y);
		auto In = [&](double X0, double X1, double Y0, double Y1) { return P.X > X0 - Grow && P.X < X1 + Grow && P.Y > Y0 - Grow && P.Y < Y1 + Grow; };
		for (const FIndoorSeat& Q : IndoorSeat) { if (Q.Room == Inside && !Q.bSit && (!Q.bMoon || MoonDay()) && FVector2D::Distance(P, FVector2D(Q.At)) < 0.26 + Grow) { return false; } }
		if (Inside == 1)
		{
			if (P.X < -6.25 + Grow || P.X > (FMath::Abs(P.Y - 5.1) < 1.0 ? 6.9 : 6.05 - Grow) || A > 8.75 - Grow) { return false; }
			for (const FVector2D& B : Board) { if (In(B.X - 0.80, B.X + 0.80, B.Y - 0.76, B.Y + 0.76)) { return false; } }
			return !(In(-3.95, -2.88, -7.65, 2.55) || In(-6.3, -5.45, 0.75, 3.05) || In(-6.3, -5.45, -7.4, -1.15) || In(-2.85, -2.35, 8.2, 8.8) || In(-5.2, -4.0, 8.2, 8.8) || In(3.8, 5.8, 8.55, 8.8));      // tezgâh, arka hat, çöp kovası, masa, askılık
		}
		if (Inside == 2)
		{
			if (P.X < -2.36 + Grow && !(FMath::Abs(P.Y - 1.885) < 0.42 && P.X > -2.6)) { return false; }
			return !(P.X > 2.36 - Grow || A > 2.66 - Grow || In(-2.4, -0.28, -2.7, -1.70) || In(-0.32, 0.36, -2.7, -1.82) || In(1.60, 2.4, -0.98, 0.70) || In(1.05, 1.55, -0.36, 0.12) || In(1.70, 2.4, -1.60, -1.22) || In(1.80, 2.4, 1.45, 2.12) || In(-1.60, -1.10, 0.22, 0.70) || In(-2.4, -1.66, -0.95, -0.29));      // daktilo; ranza, dolap, masa, koltuk, çöp, televizyon, ikinci sandalye
		}
		if (Inside == Upstairs)
		{
			auto Zone = [&](double X0, double X1, double Y0, double Y1) { return P.X > X0 + Grow && P.X < X1 - Grow && P.Y > Y0 + Grow && P.Y < Y1 - Grow; };
			const bool bDoors = P.X > 2.60 + 0.14 && P.X < 3.40 - 0.14 && FMath::Abs(P.Y - 0.075) < 1.75;      // kapı 80 cm: 28 cm'lik gövde payıyla 24 cm kalıyordu, sandalye onu 16 cm'ye indiriyordu (sahibin bulduğu hata, 27 Aralık)
			if (!(Zone(0.10, 7.45, -1.05, 1.20) || Zone(0.10, 4.45, -5.28, -1.15) || Zone(0.10, 4.45, 1.30, 5.28) || bDoors)) { return false; }
			return !(In(3.42, 6.45, 0.22, 1.20)                                                                                       // merdiven boşluğu; dar ucundan inilir
				|| In(2.22, 4.45, -4.28, -2.62) || In(3.92, 4.45, -2.66, -2.18) || In(3.56, 3.78, -1.78, -1.38) || In(0.10, 0.70, -2.56, -1.34)      // yatak odası
				|| In(2.32, 4.45, 4.08, 5.18) || In(0.46, 1.74, 4.60, 5.28) || In(0.82, 1.28, 4.12, 4.60) || In(0.40, 1.04, 2.43, 3.07) || In(4.10, 4.45, 1.53, 2.37));      // Nora'nın odası
		}
		if (Inside == House)
		{
			auto Zone = [&](double X0, double X1, double Y0, double Y1) { return P.X > X0 + Grow && P.X < X1 - Grow && P.Y > Y0 + Grow && P.Y < Y1 - Grow; };
			auto Gap = [&](double X0, double X1, double Y0, double Y1, bool bAlongX) { return bAlongX ? P.X > X0 && P.X < X1 && P.Y > Y0 + Grow && P.Y < Y1 - Grow : P.X > X0 + Grow && P.X < X1 - Grow && P.Y > Y0 && P.Y < Y1; };
			if (!(Zone(0.10, 7.45, -5.28, 1.10) || Zone(0.10, 4.30, 1.28, 5.28) || Zone(7.55, 10.45, -5.28, -1.52) || Gap(0.95, 1.90, 0.6, 1.8, false) || Gap(7.0, 8.0, -4.45, -2.55, true) || Gap(-0.6, 0.6, -0.48, 0.48, true))) { return false; }
			return !(In(0.95, 3.25, -5.3, -4.28) || In(0.36, 0.90, -5.1, -4.6) || In(1.57, 2.83, -3.67, -3.03) || In(3.38, 3.66, -5.02, -4.74) || In(4.1, 4.6, -5.2, -4.72) || In(4.88, 5.62, -5.1, -4.35) || In(6.92, 7.45, -1.78, -0.92) || In(3.45, 7.45, 0.20, 1.10)      // oturma odası, merdiven
				|| In(1.2, 3.0, 4.36, 5.3) || In(1.85, 2.45, 3.70, 4.30) || In(4.05, 4.35, 2.6, 5.3) || In(2.13, 4.35, 1.25, 1.52)                                                                                             // çalışma odası
				|| In(7.7, 9.48, -5.3, -4.68) || In(9.84, 10.5, -4.46, -2.55) || In(7.68, 8.42, -2.22, -1.5) || In(8.60, 9.60, -2.92, -2.18) || In(8.90, 9.28, -3.38, -2.92) || In(9.62, 10.05, -2.72, -2.30));      // mutfak
		}
		if (Inside == Shop)
		{
			if (P.X < -4.12 + Grow && !(FMath::Abs(P.Y - 1.9) < 0.42 && P.X > -5.0)) { return false; }
			return !(P.X > 4.12 - Grow || A > 2.72 - Grow || In(-1.96, 2.88, -2.8, -1.90) || In(-0.10, 2.23, 2.10, 2.8) || In(3.50, 4.2, -1.34, 1.94) || In(-4.1, -3.58, -1.51, -0.99)
				|| In(-0.98, -0.60, -1.62, -1.24) || In(1.80, 2.20, -1.55, -1.15));      // tezgâhlar, raflar, dolap, kova, tabureler
		}
		if (Inside == Mission)
		{
			if (P.X < -5.62 + Grow && !(A < 0.42 && P.X > -6.6)) { return false; }
			if (P.X > 5.05 - Grow || A > 4.12 - Grow || (FMath::Abs(P.X + 3.55) < 0.10 + Grow && A > 1.19 - Grow) || In(-5.7, -5.12, -4.2, -3.6)) { return false; }
			for (const double Y : { -3.3, -2.65, -2.0, 2.0, 2.65, 3.3 }) { if (In(-5.02, -4.45, Y - 0.29, Y + 0.29)) { return false; } }
			for (const double X0 : { 1.55, -1.25 }) { for (int32 k = 0; k < 4; ++k) { const double Y = -2.55 + 1.70 * k; if (In(X0, X0 + 0.95, Y - 0.55, Y + 0.55)) { return false; } if (!(X0 < 0.0 && k == 2) && In(X0 - 0.68, X0 - 0.18, Y - 0.27, Y + 0.27)) { return false; } } }
			return true;
		}
		if (Inside == Station)
		{
			const bool bDoor = (P.Y < 0.0 && FMath::Abs(P.X - 1.4) < 0.70 - Grow) || (P.Y > 0.0 && FMath::Abs(P.X) < 0.70 - Grow);
			if (A > 3.7 - Grow && !(bDoor && A < 4.4)) { return false; }
			return !(P.X > 6.0 - Grow || P.X < -6.0 + Grow || In(-6.1, -5.36, -1.45, 1.45) || In(-3.39, -2.01, -1.21, 1.21) || In(2.61, 3.99, -1.21, 1.21) || In(5.55, 6.1, -2.75, -2.15));      // gişe, iki sıra, su çeşmesi
		}
		if (Inside == Lab)
		{
			if (P.X < -3.92 + Grow && !(FMath::Abs(P.Y - 1.45) < 0.42 && P.X > -4.8)) { return false; }
			return !(P.X > 3.92 - Grow || A > 2.52 - Grow || In(-2.16, 1.52, 1.78, 2.6) || In(1.76, 3.34, 1.72, 2.6) || In(-1.44, 2.22, -2.6, -1.78) || In(-2.86, -1.64, -2.6, -1.92) || In(3.32, 4.0, -1.32, -0.10)
				|| In(-0.49, -0.11, -1.44, -1.06) || In(-1.49, -1.11, 0.96, 1.34) || In(1.26, 1.64, -1.39, -1.01) || In(-3.80, -3.40, -1.65, -1.25));      // tezgâhlar, çeker ocak, dolaplar, tabureler
		}
		if (Inside == Computer)
		{
			if (P.X < -3.92 + Grow && !(FMath::Abs(P.Y - 1.45) < 0.42 && P.X > -4.8)) { return false; }
			return !(P.X > 3.92 - Grow || A > 2.52 - Grow || In(-2.02, 1.20, 1.86, 2.6) || In(1.82, 3.42, 1.90, 2.6) || In(-3.00, 1.96, -2.6, -1.70) || In(3.30, 4.0, -2.06, -0.30) || In(0.36, 0.74, -1.60, -1.22) || In(-1.90, -1.50, -1.55, -1.15) || In(-3.76, -3.42, -2.38, -2.02));      // bant dolapları, evrak, tezgâhlar, raflar, tabureler, çöp
		}
		if (Inside == Diner)
		{
			if (P.Y < -2.92 + Grow && !(FMath::Abs(P.X - 1.15) < 0.40 && P.Y > -3.3)) { return false; }
			for (int32 i = 0; i < 7; ++i) { if (FVector2D::Distance(P, FVector2D(-4.0 + 1.02 * i, 0.20)) < 0.19 + Grow * 0.7) { return false; } }
			for (const double B : { -4.05, -1.62, 3.75 }) { if (In(B - 1.12, B + 1.12, -3.0, -1.86)) { return false; } }        // kırmızı bölmeler
			return !(FMath::Abs(P.X) > 5.36 - Grow || P.Y > 2.96 - Grow || In(-4.66, 3.46, 0.60, 1.24) || In(-4.76, 3.76, 2.36, 3.0) || In(3.86, 4.66, 2.24, 3.0) || In(4.74, 5.4, -1.02, -0.08) || In(1.84, 2.20, -2.90, -2.54));      // tezgâh, arka hat, buzdolabı, müzik kutusu, askılık
		}
		if (Inside == Bar)
		{
			if (P.X < -4.62 + Grow && !(FMath::Abs(P.Y - 2.19) < 0.44 && P.X > -5.2)) { return false; }
			for (int32 i = 0; i < 5; ++i) { if (FVector2D::Distance(P, FVector2D(-3.15 + 1.08 * i, -0.62)) < 0.20 + Grow * 0.7) { return false; } }
			return !(P.X > 4.62 - Grow || A > 3.04 - Grow || In(-4.7, 2.12, -3.1, -1.02) || In(-2.68, -0.42, 1.28, 1.98) || In(-0.48, 1.78, 1.28, 1.98) || In(1.82, 4.08, 1.20, 1.92) || In(4.08, 4.7, -2.45, -1.08) || In(4.18, 4.52, -0.90, -0.55) || In(-4.50, -4.10, 0.90, 1.30));      // tezgâh, masalar, kahve köşesi, çöp, askılık
		}
		if (Inside == Lobby)
		{
			if (P.X < -7.86 + Grow && !(A < 1.7 && P.X > -8.5)) { return false; }
			if (P.X > 7.82 - Grow && !(A < 1.85 && P.X < 8.6)) { return false; }
			for (const FVector2D& C : { FVector2D(-3.6, 3.3), FVector2D(-3.6, -3.3), FVector2D(3.4, -3.3) }) { if (FVector2D::Distance(P, C) < 0.33 + Grow) { return false; } }
			if (FVector2D::Distance(P, FVector2D(0.35, 6.15)) < 2.98 + Grow) { return false; }                 // danışma masası ve arkası
			return !(A > 5.52 - Grow || In(0.30, 2.42, -5.6, -4.58) || In(-0.98, -0.12, -4.35, -3.38) || In(2.62, 3.46, -4.12, -3.20) || In(0.66, 1.84, -4.18, -3.52) || In(2.58, 2.92, -5.38, -5.0) || In(-6.78, -6.32, -5.6, -5.14) || In(7.0, 7.52, 4.5, 5.0) || In(7.0, 7.52, -5.0, -4.5) || In(-7.72, -7.18, 4.62, 5.18) || In(7.30, 7.62, 2.38, 2.72) || In(-3.16, -2.94, -5.6, -5.34) || In(4.18, 4.52, 5.1, 5.6));      // koltuklar, sehpa, lamba, sebil, saksılar, şemsiyelik, söndürücü, çöp
		}
		if (Inside == 3)
		{
			if (P.X > 2.86 - Grow && !(FMath::Abs(P.Y + 2.7) < 0.45 && P.X < 3.3)) { return false; }
			// raflar, dolaplar, açık çekmece, askılık, masa, sandalye, sepet, konuk sandalyesi, teyp sehpası
			return !(P.X < -2.86 + Grow || A > 3.56 - Grow || In(-2.9, -2.40, -2.24, 1.84) || In(-2.8, -0.82, 2.86, 3.6) || In(-2.35, -1.80, 2.4, 2.98) || In(-0.70, -0.14, 2.96, 3.6) || In(0.07, 1.03, -0.40, 1.50) || In(-0.58, 0.02, 0.22, 0.80) || In(-0.24, 0.10, 1.44, 1.76) || In(1.68, 2.22, -1.32, -0.78) || In(-1.32, 0.22, -3.6, -2.90));
		}
		if (P.X < -9.95 + Grow || P.X > 9.75 - Grow || A > 12.95 - Grow) { return false; }
		for (const FVector& D : Desk) { if (In(D.X - 0.60, D.X + 0.70, D.Y - 2.16, D.Y + 2.16)) { return false; } }
		if (P.X > TierX - 0.13 - Grow && P.X < TierX + 0.05 + Grow && (A < 2.12 + Grow || A > 4.28 - Grow)) { return false; }        // korkuluk; iki geçitten inilir
		if (P.X > TierX && P.X < -2.95 + Grow && (A < 2.12 + Grow || A > 4.28 - Grow)) { return false; }                             // basamağın yanı
		return !(In(-10.0, -9.35, -7.90, -5.85) || In(-10.0, -9.15, 5.55, 7.85) || In(-2.1, 4.5, -13.0, -12.60) || In(-2.65, 2.65, 12.20, 13.0) || In(9.0, 10.0, -11.0, -10.2));      // dolaplar, kahve masası, kitaplık, sıra, dürbün ayağı
	}
}

void AA9ExpeditionController::BuildIndoor()
{
	if (IndoorParts.Num() || !Tunnel || Inside < 0) { return; }
	const FIndoor& R = Indoor[Inside];
	const FTransform Frame(FRotator(0.0, -R.Yaw, 0.0), IndoorUe(R.At));
	auto Add = [&](const TCHAR* Name, const FVector& At, double Yaw)
	{
		UStaticMeshComponent* C = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/")) + Name, Tunnel, FTransform(FRotator(0.0, -Yaw, 0.0), IndoorUe(At)) * Frame, false);
		if (C) { C->SetLightingChannels(false, true, false); C->SetCastShadow(false); }
		IndoorParts.Add(C);
		return C;
	};
	if (!Add(R.Mesh, FVector::ZeroVector, 0.0)) { UE_LOG(LogA9Indoor, Error, TEXT("[A9] EKSIK MODEL: %s"), R.Mesh); }
	if (Inside == 0)
	{
		// Gerçek geri sayım saati (basın yerindekiyle aynı sayaç), pencerelerin üstünde. Modeli basın yerinin eksenindedir: ortası (85,99, -19,93, 2,98), yüzü -X'e bakar.
		FiringClock = Add(TEXT("SM_DV_Saat"), FVector(10.28, 0.0, 4.20) - FVector(85.988, -19.9345, 2.975), 0.0);
		for (const FVector& D : Desk) { FiringLamp.Add(Add(TEXT("SM_SL_Pilot"), D + FVector(0.215, 0.56, 1.345), -90.0)); }
	}
	for (const FIndoorSeat& Q : IndoorSeat)
	{
		if (Q.Room != Inside || (Q.bMoon && !MoonDay())) { IndoorCrew.Add(nullptr); continue; }
		AA9CrewBody* B = AA9CrewBody::Has(Q.Person) ? GetWorld()->SpawnActor<AA9CrewBody>() : nullptr;
		if (B && !B->Init(Q.Person)) { B->Destroy(); B = nullptr; }
		if (!B) { UE_LOG(LogA9Indoor, Error, TEXT("[A9] EKSIK MODEL: gorevli %d"), Q.Person); }
		IndoorCrew.Add(B);
	}
	for (const FSet& Q : SetAt)
	{
		if (Q.Room != Inside) { continue; }
		UA9MediaSet* S = Q.Band == 9 ? NewObject<UA9TapeDeck>(this) : NewObject<UA9MediaSet>(this);
		S->SetupAttachment(Tunnel);
		S->SetRelativeTransform(FTransform(FRotator(0.0, -Q.Yaw, 0.0), IndoorUe(Q.At), Q.Size) * Frame);
		S->RegisterComponent();
		S->Build(Q.bTv, Q.bBody, Q.Dial, Q.Band, FMath::Lerp(1.f, 0.72f, Dawn));
		S->Louder(-Q.Quiet);
		S->SetOn(Q.bOn);
		Sets.Add(S);
	}
	for (const FPaperAt& Q : PaperAt)
	{
		int32 N = A9Papers::Find(Q.Id);
		if (Q.Room != Inside || N < 0) { continue; }
		// Açılış 8 Kasım 1968'dedir: 1969'un gazetesi yerine o sabahınki durur (evde mutfak masasında), daha yazılmamış not ve dosya masada olmaz.
		if (InOpening() && A9Papers::All()[N].Date > 19681108) { N = FCString::Strcmp(Q.Id, Inside == House ? TEXT("F_Home") : TEXT("Courier69")) == 0 ? A9Papers::Find(TEXT("Courier68")) : -1; if (N < 0) { continue; } }
		UStaticMeshComponent* C = Add(*FPaths::GetBaseFilename(A9Papers::MeshPath(A9Papers::All()[N])), Q.At, Q.Yaw);
		if (!C) { UE_LOG(LogA9Indoor, Error, TEXT("[A9] EKSIK MODEL: gazete %s"), Q.Id); continue; }
		C->SetCustomPrimitiveDataFloat(0, FMath::Lerp(1.05f, 0.75f, Dawn));
		Papers.Add(C); PaperIs.Add(N);
	}
	if (Inside == Lobby) { Fountain = Add(TEXT("SM_LB_Su"), FVector(-6.435, -5.445, 1.045), 0.0); if (Fountain) { Fountain->SetVisibility(false); } }
	CountShown = MAX_int32;
	if (!IndoorHum) { IndoorHum = AddLoop(*(FString(TEXT("/Game/Aether9/Expedition/Audio/")) + R.Hum)); if (IndoorHum) { IndoorHum->SetVolumeMultiplier(R.HumLevel); } }
	ShowPoll();
	UE_LOG(LogA9Indoor, Display, TEXT("[A9] ODA %s kuruldu, %d parca"), R.Mesh, IndoorParts.Num());
}

void AA9ExpeditionController::ClearIndoor()
{
	if (FiringVoice) { FiringVoice->Stop(); FiringVoice->DestroyComponent(); FiringVoice = nullptr; }
	if (IndoorHum) { IndoorHum->Stop(); IndoorHum->DestroyComponent(); IndoorHum = nullptr; }
	for (UStaticMeshComponent* C : IndoorParts) { if (C) { C->DestroyComponent(); } }
	IndoorParts.Reset();
	bMilk = false;
	if (HomePart.IsValidIndex(5) && HomePart[5]) { HomePart[5]->SetVisibility(true); }
	for (AA9CrewBody* B : IndoorCrew) { if (B) { B->Destroy(); } }
	IndoorCrew.Reset();
	FiringLamp.Reset();
	FiringClock = nullptr;
	HomeAt = -1; HomeLeft = 0.f;
	for (UA9MediaSet* S : Sets) { if (S) { S->DestroyComponent(); } }
	Sets.Reset(); GarageSet = nullptr;
	Tuning = -1;
	if (PaperReader) { PaperReader->Close(); }
	Papers.Reset(); PaperIs.Reset();
	PollAt = -1; PollLeft = 0.f; IndoorMove = 0.f; CountShown = MAX_int32;
	if (TableVoice) { TableVoice->Stop(); TableVoice->DestroyComponent(); TableVoice = nullptr; }
	TableNow = -1; TableRest = 4.f;
	Inside = -1;
	IndoorTurn.Reset(); IndoorWant = -1;
	if (DinerShell) { DinerShell->SetVisibility(true); }
	for (UStaticMeshComponent* H : { ControlHouse.Get(), ArchiveFront.Get(), MessHouse.Get(), DormHouse.Get() }) { if (H) { H->SetVisibility(true); } }
}

/** Which: girilen oda; -1 dışarı. */
void AA9ExpeditionController::PassIndoor(int32 Which)
{
	const int32 Was = Inside;
	ClearIndoor();
	if (Which >= 0 && Which < UE_ARRAY_COUNT(Indoor)) { Inside = Which; BuildIndoor(); }
	if (Inside >= 0)
	{
		if (Inside == Diner) { if (!AtTown()) { BuildTown(); } if (DinerShell) { DinerShell->SetVisibility(false); } }
		else if (UStaticMeshComponent* H = Inside == 0 || Inside == 3 || Inside == Lobby || Inside == Computer || Inside == Lab || Inside == Mission ? ControlHouse.Get() : Inside == 1 ? MessHouse.Get() : Inside == Shop || Inside == Station ? nullptr : DormHouse.Get()) { H->SetVisibility(false); }
		if (ArchiveFront && Inside == 3) { ArchiveFront->SetVisibility(false); }
		if (Inside == House || Inside == Upstairs) { if (!AtHome()) { BuildHome(); } if (HomePart.IsValidIndex(5) && HomePart[5]) { HomePart[5]->SetVisibility(false); } }      // pencereden evin kendi tarlası görünür
		const bool bLift = Was == Firing && Inside == Lobby, bDown = Was == Upstairs && Inside == House;
		PutWalker(FromIndoor(bLift ? FVector2D(-6.7, 1.15) : bDown ? FVector2D(2.6, 0.62) : Inside == Station && bByStreet ? FVector2D(0.0, 2.6) : Indoor[Inside].InAt));
		WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - Indoor[Inside].Yaw - (bLift ? 0.0 : bDown ? 200.0 : Inside == Station && bByStreet ? -90.0 : Indoor[Inside].InYaw)));
		if (bLift || (Was == Lobby && Inside == Firing)) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BH_Zil"), 0.5f); }
	}
	else if (Was == Station && bByStreet) { PutWalker(FVector(180.3, -3107.0, 0.0)); WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - 180.0)); }
	else if (Was >= 0) { PutWalker(Indoor[Was].OutAt); WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - Indoor[Was].OutYaw)); }
	WalkPitch = 0.f;
	WalkSpeed = FVector::ZeroVector;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.40f, 1.1f);
	UE_LOG(LogA9Indoor, Display, TEXT("[A9] ODA %d -> %d, yer uygun %d"), Was, Inside, WalkerFits() ? 1 : 0);
}

bool AA9ExpeditionController::IsIndoors() const { return ::Inside >= 0; }
int32 AA9ExpeditionController::WhichRoom() const { return ::Inside; }

/** Servis hattının önünde: kahvaltı istenir. */
bool AA9ExpeditionController::NearFood() const
{
	if (Inside != 1 || bFed) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	const FVector2D P = ToIndoor(L.X, L.Y);
	return P.X > -2.9 && P.X < -1.7 && P.Y > -7.6 && P.Y < 0.9;
}

/** Aşçı konuşur, tepsi hazırlanır. Yenen kahvaltı kayıp bir ayrıntı değildir: yoklamada doktor bunu bilir. */
void AA9ExpeditionController::AskFood()
{
	if (!NearFood()) { return; }
	bFed = true;
	IndoorSay(TEXT("SW_YM_Asci"), TEXT("COOK"), CookLine, false);
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_YM_Tepsi"), 0.7f);
	UE_LOG(LogA9Indoor, Display, TEXT("[A9] KAHVALTI alindi"));
}

/** Koridorun pirinç plakaları: önünde durup bakınca yazısı altyazı olarak da okunur (oyuncunun dilinde). Altıncısı boştur; açıklaması yoktur. */
void AA9ExpeditionController::TickPlaques(float Dt)
{
	struct FPlaque { double X; const TCHAR* Date; const TCHAR* Text; };
	static const FPlaque Plaques[] = {
		{ -42.55, TEXT("4 OCTOBER 1957"), TEXT("Sputnik 1. The first artificial satellite. 83.6 kilograms, one orbit in 96 minutes.") },
		{ -41.87, TEXT("12 APRIL 1961"), TEXT("Vostok 1. Yuri Gagarin, the first human in space. 108 minutes.") },
		{ -41.19, TEXT("16 JUNE 1963"), TEXT("Vostok 6. Valentina Tereshkova, the first woman in space. 48 orbits.") },
		{ -40.51, TEXT("18 MARCH 1965"), TEXT("Voskhod 2. Alexei Leonov, the first walk in space. 12 minutes.") },
		{ -39.83, TEXT("24 DECEMBER 1968"), TEXT("Apollo 8. Borman, Lovell and Anders, the first people to orbit the Moon.") },
		{ -37.35, TEXT("NO DATE"), TEXT("A blank plaque. Somebody has written on it in pencil: 16 July 1969?") } };
	const FVector L = InTunnelFrame(WalkAt);
	int32 At = -1;
	if (Inside < 0 && Camera && L.X > -44.0 && L.X < -36.0 && L.Y < 1.35)
	{
		double Dot = 0.93;
		const FVector Eye = Camera->GetComponentLocation(), Look = Camera->GetForwardVector();
		for (int32 i = 0; i < UE_ARRAY_COUNT(Plaques); ++i)
		{
			const FVector To = Tunnel->GetComponentTransform().TransformPosition(IndoorUe(FVector(Plaques[i].X, -0.49, 1.52))) - Eye;
			const double D = FVector::DotProduct(To.GetSafeNormal(), Look);
			if (To.Size() < 190.0 && D > Dot) { Dot = D; At = i; }
		}
	}
	if (At != PlaqueAt) { PlaqueAt = At; PlaqueFor = 0.f; return; }
	if (At < 0) { return; }
	const float Was = PlaqueFor; PlaqueFor += Dt;
	if (Was < 0.6f && PlaqueFor >= 0.6f)
	{
		const int32 G = A9Language::Subtitles();
		UA9SubtitleSubsystem::Say(this, TEXT("plaka"), A9Subs::EVoice::Tape, A9Language::In(Plaques[At].Date, G), A9Language::In(Plaques[At].Text, G), 5.f);
		UE_LOG(LogA9Indoor, Display, TEXT("[A9] PLAKA %d okundu"), At);
	}
}

void AA9ExpeditionController::TickGarage()
{
	const FVector L = InTunnelFrame(WalkAt);
	const double Far = FVector2D::Distance(FVector2D(L.X, L.Y), FVector2D(A9Base::GarageX, A9Base::GarageY));
	const bool bWant = Tunnel && Inside < 0 && bWalk && LiftSide < -1 && Far < (GarageSet ? 45.0 : 38.0);
	if (bWant == (GarageSet != nullptr)) { return; }
	if (!bWant)
	{
		if (Tuning >= 0) { Tuning = -1; }
		Sets.Remove(GarageSet); GarageSet->DestroyComponent(); GarageSet = nullptr;
		return;
	}
	GarageSet = NewObject<UA9MediaSet>(this);
	GarageSet->SetupAttachment(Tunnel);
	GarageSet->SetRelativeTransform(FTransform(FRotator(0.0, -264.0, 0.0), IndoorUe(FVector(A9Base::GarageX - 5.55, A9Base::GarageY + 5.33, 0.95))));
	GarageSet->RegisterComponent();
	GarageSet->Build(false, true, 880.0, 0, FMath::Lerp(1.f, 0.72f, Dawn));     // orta dalga, New York
	GarageSet->SetOn(true);
	Sets.Add(GarageSet);
	UE_LOG(LogA9Indoor, Display, TEXT("[A9] GARAJ radyosu kuruldu, %.0f m"), Far);
}

int32 AA9ExpeditionController::NearSet() const
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if ((Inside < 0 && !GarageSet) || bDriving || !PC || !PC->PlayerCameraManager) { return -1; }
	const FVector Eye = PC->PlayerCameraManager->GetCameraLocation(), Look = PC->PlayerCameraManager->GetCameraRotation().Vector();
	int32 Best = -1; double Dot = 0.90;
	for (int32 i = 0; i < Sets.Num(); ++i)
	{
		if (!Sets[i]) { continue; }
		const FVector To = Sets[i]->GetComponentLocation() + FVector(0.0, 0.0, 10.0) - Eye;
		const double D = FVector::DotProduct(To.GetSafeNormal(), Look);
		if (To.Size2D() < 165.0 && D > Dot) { Dot = D; Best = i; }
	}
	return Best;
}

int32 AA9ExpeditionController::NearPaper() const
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if ((Inside < 0 && !SiloBook) || !PC || !PC->PlayerCameraManager) { return -1; }
	const FVector Eye = PC->PlayerCameraManager->GetCameraLocation(), Look = PC->PlayerCameraManager->GetCameraRotation().Vector();
	int32 Best = -1; double Dot = 0.95;
	for (int32 i = 0; i < Papers.Num(); ++i)
	{
		if (!Papers[i]) { continue; }
		const FVector To = Papers[i]->GetComponentLocation() - Eye;
		const double D = FVector::DotProduct(To.GetSafeNormal(), Look);
		if (To.Size2D() < 150.0 && D > Dot) { Dot = D; Best = i; }
	}
	return Best;
}

bool AA9ExpeditionController::IsPaperOpen() const { return PaperReader && PaperReader->IsOpen(); }

/** Which: masadaki gazete; -1 elindekini bırakır. */
void AA9ExpeditionController::ReadPaper(int32 Which)
{
	if (Which < 0)
	{
		if (IsPaperOpen()) { PaperReader->Close(); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kayit"), 0.12f, 0.8f); }
		return;
	}
	if (!PaperIs.IsValidIndex(Which)) { return; }
	if (!PaperReader)
	{
		if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { PaperReader = CreateWidget<UA9PaperWidget>(PC, UA9PaperWidget::StaticClass()); }
		if (!PaperReader) { UE_LOG(LogA9Indoor, Error, TEXT("[A9] GAZETE ekranı kurulamadı")); return; }
		PaperReader->AddToViewport(12);
	}
	PaperReader->Open(PaperIs[Which]);
	UA9SubtitleSubsystem::Clear(this, TEXT("yayin"));
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kayit"), 0.2f);
}

bool AA9ExpeditionController::SetTalking() const { return Sets.ContainsByPredicate([](const UA9MediaSet* S) { return S && S->IsOn() && S->IsTv() && S->Heard() >= 0; }); }

/** Masadaki telefon. */
bool AA9ExpeditionController::NearPhone() const
{
	if (Inside != 2 || HomeAt >= 0 || bCalled) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	return FVector2D::Distance(ToIndoor(L.X, L.Y), FVector2D(1.45, 0.55)) < 1.05;
}

void AA9ExpeditionController::CallHome()
{
	if (!NearPhone()) { return; }
	HomeAt = 0; HomeLeft = RingFor;
	bCalled = true;
	USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_YK_Cal.SW_YK_Cal"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (S) { FiringVoice = UGameplayStatics::SpawnSound2D(this, S, 0.8f, 1.f, 0.f, nullptr, false, true); }
	else { UE_LOG(LogA9Indoor, Error, TEXT("[A9] EKSIK SES: SW_YK_Cal")); }
	UE_LOG(LogA9Indoor, Display, TEXT("[A9] TELEFON eve"));
}

float AA9ExpeditionController::IndoorSay(const FString& Name, const FString& Who, const FString& Line, bool bRadio)
{
	const FString Path = TEXT("/Game/Aether9/Expedition/Audio/") + Name + TEXT(".") + Name;
	USoundBase* S = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (S) { FiringVoice = UGameplayStatics::SpawnSound2D(this, S, 0.95f, 1.f, 0.f, nullptr, false, true); }
	else { UE_LOG(LogA9Indoor, Error, TEXT("[A9] EKSIK SES: %s"), *Path); }
	const float Long = S ? S->GetDuration() : 1.2f + 0.06f * Line.Len();
	const int32 T = A9Language::Subtitles();
	UA9SubtitleSubsystem::Say(this, TEXT("yoklama"), bRadio ? A9Subs::EVoice::Radio : A9Subs::EVoice::Person, A9Language::In(Who, T), A9Language::In(Line, T), Long);
	return Long;
}

/** Baş masanın önünde, camlara dönük. */
bool AA9ExpeditionController::NearPoll() const
{
	if (Inside != 0 || PollAt >= 0) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	const FVector2D P = ToIndoor(L.X, L.Y);
	return P.X > -8.6 && P.X < -6.8 && FMath::Abs(P.Y) < 2.1;
}

void AA9ExpeditionController::CallPoll()
{
	if (!NearPoll()) { return; }
	PollAt = 0; PollLeft = 0.f; PollDone = 0;
	PlayOne(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.5f);
	UE_LOG(LogA9Indoor, Display, TEXT("[A9] YOKLAMA basladi"));
}

/** Lambalar: bekleyen istasyon kehribar, cevap veren yeşil. */
void AA9ExpeditionController::ShowPoll()
{
	for (int32 i = 0; i < FiringLamp.Num(); ++i)
	{
		if (!FiringLamp[i]) { continue; }
		const bool bGo = (PollDone & (1 << i)) != 0;
		const float V[] = { 1.f, bGo ? 0.12f : 2.2f, bGo ? 2.0f : 0.95f, bGo ? 0.30f : 0.08f };
		for (int32 k = 0; k < 4; ++k) { FiringLamp[i]->SetCustomPrimitiveDataFloat(k, V[k]); }
	}
}

/** Görevliler: oturan masasında çalışır, ayaktaki yönetmen camlara bakar; yaklaşana döner, yoklamada sırası gelince konuşur. */
void AA9ExpeditionController::TickIndoorCrew(float Dt)
{
	if (!Tunnel || Inside < 0 || IndoorCrew.Num() != UE_ARRAY_COUNT(IndoorSeat)) { return; }
	const FTransform Frame = FTransform(FRotator(0.0, -Indoor[Inside].Yaw, 0.0), IndoorUe(Indoor[Inside].At)) * Tunnel->GetComponentTransform();
	const FVector W = InTunnelFrame(WalkAt);
	const FVector2D You = ToIndoor(W.X, W.Y);
	const FVector Eye(You.X * 100.0, -You.Y * 100.0, (A9Base::IndoorUp(W.X, W.Y) - Indoor[Inside].At.Z) * 100.0 + 160.0);
	const int32 Now = PollAt > 0 && FiringVoice && FiringVoice->IsPlaying() ? (Calls[PollAt - 1].Station < 0 ? 7 : Calls[PollAt - 1].Station) : -9;
	const bool bCook = Inside == 1 && FiringVoice && FiringVoice->IsPlaying();
	const bool bMoonNow = Inside == 1 && MoonDay() && SetTalking();            // herkes işini bırakır, ekrana bakar
	const FVector Screen = IndoorUe(FVector(0.72, 8.3, 2.2));
	if (IndoorTurn.Num() != IndoorCrew.Num()) { IndoorTurn.Reset(); for (const FIndoorSeat& Q : IndoorSeat) { IndoorTurn.Add(static_cast<float>(-Q.Yaw)); } }
	for (int32 i = 0; i < IndoorCrew.Num(); ++i)
	{
		AA9CrewBody* B = IndoorCrew[i];
		if (!B) { continue; }
		const FIndoorSeat& Q = IndoorSeat[i];
		const double T = GetWorld()->GetTimeSeconds() + i * 7.3, Far = FVector2D::Distance(You, FVector2D(Q.At));
		const FVector At = IndoorUe(Q.At);
		FA9BodyAct Act;
		Act.Still = 1.f;
		const bool bMine = TableNow >= 0 && TableSeat == i && TableVoice && TableVoice->IsPlaying();
		const bool bTalk = Now == Q.Station || (bCook && i == 3) || bMine || ((i == JoanSeat || i == RuthSeat || i == WaltSeat) && Q.Room == Inside && FiringVoice && FiringVoice->IsPlaying());
		double Turn = 0.0;
		FVector Hips = At, Look = At + FVector(900.0, 200.0 * FMath::Sin(T * 0.13), Q.bSit ? 105.0 : 175.0);
		if (Q.bSit)
		{
			Turn = -Q.Yaw;
			const FVector F = FRotator(0.0, Turn, 0.0).Vector(), Rt(-F.Y, F.X, 0.0);
			auto On = [&](double X, double Y, double Z) { return At + F * X + Rt * Y + FVector(0.0, 0.0, Z); };
			Hips.Z += 58.0;
			Act.Sit = 1.f; Act.Bend = 6.f;
			Look = On(900.0, 200.0 * FMath::Sin(T * 0.13), 105.0);
			if (Q.Room == 1 && i == 4)
			{
				// Gazete önünde, iki eli kâğıdın yanında; ara sıra yaprağın köşesini tutar, karşısındaki konuşunca başını kaldırır.
				const double Leaf = FMath::Frac(T / 14.0), Up = FMath::SmoothStep(0.80, 0.86, Leaf) * (1.0 - FMath::SmoothStep(0.94, 0.99, Leaf));
				Act.Bend = 13.f;
				Act.Hand[0] = On(40.0, -20.0, 77.0); Act.Use[0] = 1.f; Act.Curl[0] = 0.35f;
				Act.Hand[1] = FMath::Lerp(On(42.0, 17.0, 77.0), On(46.0, 6.0, 84.0), Up); Act.Use[1] = 1.f; Act.Curl[1] = 0.45f;
				Look = On(46.0, 3.0 + 5.0 * FMath::Sin(T * 0.7), 74.0);
			}
			else if (Q.Room == 1)
			{
				// Yemek: çatal tabaktan ağza gider, arada kahveye uzanır, karşısındakine bakar.
				const double Bite = FMath::Frac(T / 6.2), Up = FMath::SmoothStep(0.30, 0.44, Bite) * (1.0 - FMath::SmoothStep(0.52, 0.66, Bite));
				Act.Bend = 9.f + 5.f * static_cast<float>(Up);
				Act.Hand[1] = FMath::Lerp(On(44.0, 6.0 + 3.0 * FMath::Sin(T * 5.0), 80.0), On(24.0, 3.0, 116.0), Up); Act.Use[1] = 1.f; Act.Curl[1] = 0.8f;
				Act.Hand[0] = On(42.0, -21.0, 77.0); Act.Use[0] = 1.f; Act.Curl[0] = 0.4f;
				Look = FMath::Fmod(T, 13.0) < 6.0 ? On(60.0, 0.0, 80.0) : On(150.0, 10.0 * FMath::Sin(T * 0.5), 112.0);
				if (SetTalking() && FMath::Fmod(T, 19.0) > 9.0) { Look = IndoorUe(FVector(0.72, 8.3, 2.2)); }      // çatal havada, gözü televizyonda
			}
			if (Q.Room == 1 && TableNow >= 0 && (bMine || i == 4 || FMath::Fmod(T, 5.0) > 2.0)) { Look = On(118.0, 0.0, 112.0); }      // konuşurken karşısındakine bakar
			if (Q.Room == 3 || Q.Room == 4 || Q.Room == 5)
			{
				// Yazı: sağ eli satır boyunca gider, başa döner; sol eli kâğıdı tutar. Ara sıra camdan caddeye bakar.
				const double Row = FMath::Frac(T / 4.2), Pen = Row < 0.86 ? Row / 0.86 : 1.0 - (Row - 0.86) / 0.14;
				Act.Bend = 12.f;
				Act.Hand[0] = On(47.0, -15.0, 80.0); Act.Use[0] = 1.f; Act.Curl[0] = 0.3f;
				Act.Hand[1] = On(49.0 + 0.5 * FMath::Sin(T * 19.0), -4.0 + 17.0 * Pen, 81.5 + 0.4 * FMath::Sin(T * 23.0)); Act.Use[1] = 1.f; Act.Curl[1] = 0.85f;
				Look = FMath::Fmod(T, 21.0) < 16.0 ? On(52.0, 4.0, 79.0) : On(400.0, 90.0, 150.0);
			}
			else if (Q.Room != 1)
			{
				// Sol el kâğıtta, sağ el düğmeler arasında gezer; ara sıra camdan rampaya bakar.
				const double Hop = FMath::Floor(T / 3.1), Pick = FMath::Frac(FMath::Sin(Hop * 12.9898) * 43758.5453), Go = FMath::SmoothStep(0.0, 0.35, FMath::Frac(T / 3.1));
				const double PickWas = FMath::Frac(FMath::Sin((Hop - 1.0) * 12.9898) * 43758.5453), Y = FMath::Lerp(PickWas, Pick, Go) * 24.0;
				Act.Hand[0] = On(56.0, -17.0, 77.5); Act.Use[0] = 1.f; Act.Curl[0] = 0.35f;
				Act.Hand[1] = On(61.0, 9.0 + Y, 78.5 + 1.6 * FMath::Max(0.0, FMath::Sin(T * 8.0)) * (Pick > 0.4 ? 1.0 : 0.0)); Act.Use[1] = 1.f; Act.Curl[1] = 0.45f;
				if (FMath::Fmod(T, 17.0) < 11.0) { Look = On(92.0, 20.0 * FMath::Sin(T * 0.4), 101.0); }
			}
		}
		else
		{
			Hips.Z += B->HipUp() - 1.0;
			Act.Stand = 1.f;
			Turn = -Q.Yaw;
			if (bMoonNow) { Turn = FMath::RadiansToDegrees(FMath::Atan2(Screen.Y - At.Y, Screen.X - At.X)); }
			else if (Far < 3.2) { Turn = FMath::RadiansToDegrees(FMath::Atan2(Eye.Y - At.Y, Eye.X - At.X)); }
			IndoorTurn[i] += static_cast<float>(FMath::Clamp(FMath::FindDeltaAngleDegrees(static_cast<double>(IndoorTurn[i]), Turn) * 2.6, -80.0, 80.0) * Dt);
			Turn = IndoorTurn[i];
			const FVector R = FRotator(0.0, Turn + 90.0, 0.0).Vector();
			for (int32 s = 0; s < 2; ++s) { Act.Foot[s] = At + R * (s ? 10.5 : -10.5); }
			Hips += R * (1.6 * FMath::Sin(T * 0.31));
			if (i == 3 && !bMoonNow)
			{
				// Aşçı: iki eli kapların üstünde, biri karıştırır.
				const FVector F = FRotator(0.0, Turn, 0.0).Vector();
				Act.Hand[1] = At + F * (46.0 + 5.0 * FMath::Cos(T * 2.1)) + R * (14.0 + 5.0 * FMath::Sin(T * 2.1)) + FVector(0.0, 0.0, 108.0); Act.Use[1] = Far < 1.6 ? 0.f : 1.f; Act.Curl[1] = 0.8f;
				Act.Hand[0] = At + F * 40.0 - R * 18.0 + FVector(0.0, 0.0, 102.0); Act.Use[0] = Act.Use[1]; Act.Curl[0] = 0.5f; Act.Bend = 7.f;
				if (Far > 3.4) { Look = At + F * 60.0 + FVector(0.0, 0.0, 95.0); }
			}
		}
		if ((Far < 3.4 && !(Q.Room == 1 && Q.bSit && FMath::Fmod(T, 11.0) > 4.0)) || (bTalk && Q.Station != 1 && Q.Station != 3)) { Look = Eye; Act.Brow = 0.25f; Act.Smile = Far < 2.2 ? 0.35f : 0.f; }
		if (bMoonNow)
		{
			// Kimse konuşmaz. Kaşlar kalkık, ağızlar kapalı; yemek yiyenin çatalı tabakta kalır.
			Look = Screen + FVector(6.0 * FMath::Sin(T * 0.21), 0.0, 4.0 * FMath::Sin(T * 0.17));
			Act.Brow = 0.45f; Act.Smile = 0.12f + 0.10f * static_cast<float>(FMath::Sin(T * 0.09));
			if (Q.bSit) { Act.Use[1] = 0.f; Act.Bend = 4.f; }
			else
			{
				// Kollar yanda ve kıpırtısız; mutfaktaki elini tezgâhtan çekmez.
				const FVector F = FRotator(0.0, Turn, 0.0).Vector(), Rt(-F.Y, F.X, 0.0);
				for (int32 s = 0; s < 2; ++s) { Act.Hand[s] = At + F * 6.0 + Rt * (s ? 27.0 : -27.0) + FVector(0.0, 0.0, 82.0); Act.Use[s] = 1.f; Act.Curl[s] = 0.45f; }
			}
		}
		B->SetPower(FMath::Lerp(1.05f, 0.80f, Dawn));
		B->Place(Frame, Hips, static_cast<float>(Turn));
		if (!Q.bSit) { B->Ground(Frame, At, static_cast<float>(Turn)); }
		const FVector2D Mouth = bTalk ? FVector2D(FMath::Clamp(0.12 + 0.55 * FMath::Abs(FMath::Sin(T * 10.3)) * (0.55 + 0.45 * FMath::Sin(T * 3.7)), 0.0, 0.7), 0.5 + 0.3 * FMath::Sin(T * 5.9)) : FVector2D::ZeroVector;
		B->Step(Dt, Frame.TransformPosition(Look), bTalk, Mouth, Act);
	}
}

/** Odanın sahibi: Joan (arşiv) ve Ruth (danışma). Sözün her biri oyuncunun yaptığı bir şeye bağlıdır; hiçbiri tekrar etmez. */
void AA9ExpeditionController::TickHost(float Dt)
{
	if (InOpening()) { HostFor = 0.f; return; }      // açılışta herkes kendi sahnesinin sözünü söyler
	const int32 Seat = Inside == 3 ? JoanSeat : Inside == Lobby ? RuthSeat : Inside == Bar ? WaltSeat : -1;
	if (Seat < 0 || !IndoorCrew.IsValidIndex(Seat) || !IndoorCrew[Seat]) { HostFor = 0.f; return; }
	HostFor += Dt;
	HostRest = FMath::Max(HostRest - Dt, 0.f);
	if (HostRest > 0.f || (FiringVoice && FiringVoice->IsPlaying())) { return; }
	auto New = [](int32 L) { return !(HostSaid & (1u << L)); };
	const FString Book = IsPaperOpen() && PaperReader ? A9Papers::All()[PaperReader->GetPaper()].Id : FString();
	int32 Say = -1;
	if (Seat == JoanSeat)
	{
		const UA9TapeDeck* Deck = nullptr;
		for (const UA9MediaSet* S : Sets) { if (S && S->IsTape()) { Deck = Cast<UA9TapeDeck>(S); } }
		const FString Tape = Deck && Deck->IsOn() ? Deck->Playing() : FString();
		if (HostFor > 1.6f && New(JoanFeet)) { Say = JoanFeet; }
		else if (Tape == TEXT("Joan") && Deck->Where() > 3.0 && New(JoanOwnTape)) { Say = JoanOwnTape; }
		else if (Tape == TEXT("Nine") && Deck->Where() > 5.0 && New(JoanNine)) { Say = JoanNine; }
		else if (Book == TEXT("F_Marlow") && New(JoanMarlow)) { Say = JoanMarlow; }
		else if (HostFor > 75.f && Tape.IsEmpty() && Book.IsEmpty() && New(JoanStapler)) { Say = JoanStapler; }
	}
	else if (Seat == WaltSeat)
	{
		bool bRadio = false;
		for (const UA9MediaSet* S : Sets) { bRadio |= S && S->IsOn(); }
		if (HostFor > 1.6f && New(WaltShut)) { Say = WaltShut; }
		else if (bMilk && New(WaltMilk)) { Say = WaltMilk; }
		else if (Book == TEXT("F_Tab") && New(WaltTab)) { Say = WaltTab; }
		else if (bRadio && New(WaltRadio)) { Say = WaltRadio; }
		else if (HostFor > 40.f && Book.IsEmpty() && New(WaltStool)) { Say = WaltStool; }
	}
	else
	{
		if (HostFor > 2.0f && New(RuthMorning)) { Say = RuthMorning; }
		else if (Drink > 1.2f && New(RuthWater)) { Say = RuthWater; }
		else if (Book == TEXT("F_Visitors") && New(RuthBook)) { Say = RuthBook; }
		else if (HostFor > 2.0f && bPolled && New(RuthBack)) { Say = RuthBack; }
		else if (HostFor > 14.f && bFed && New(RuthEgg)) { Say = RuthEgg; }
	}
	if (Say < 0) { return; }
	HostSaid |= 1u << Say;
	HostRest = 6.f + IndoorSay(HostLine[Say].Sound, Seat == JoanSeat ? TEXT("JOAN HALE") : Seat == WaltSeat ? TEXT("WALT, THE LONG HOLD") : TEXT("RUTH, FRONT DESK"), HostLine[Say].Line, false);
	UE_LOG(LogA9Indoor, Display, TEXT("[A9] SOZ %d"), Say);
}

/** Bar: tezgâhın önünde, ikinci taburede durup sorunca Walt süt koyar (bardak tezgâhtadır; hep aynı içki, hep iki kişilik ödenir). */
bool AA9ExpeditionController::NearBar() const
{
	if (Inside != Bar || bMilk) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	const FVector2D P = ToIndoor(L.X, L.Y);
	return P.X > -3.6 && P.X < 2.0 && P.Y > -0.9 && P.Y < 0.35 && FVector2D::Distance(P, FVector2D(-1.15, -1.30)) > 1.0;
}

void AA9ExpeditionController::AskMilk()
{
	if (!NearBar()) { return; }
	bMilk = true;
	if (UStaticMeshComponent* C = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_BA_Sut"), Tunnel, FTransform(FRotator(0.0, -Indoor[Bar].Yaw, 0.0), (IndoorUe(FVector(-2.07, -1.27, 1.102)) + FVector(Indoor[Bar].At.X, -Indoor[Bar].At.Y, Indoor[Bar].At.Z) * 100.0)), false))
	{
		C->SetLightingChannels(false, true, false); C->SetCastShadow(false); C->SetCustomPrimitiveDataFloat(0, 1.0f); IndoorParts.Add(C);
	}
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BA_Bardak"), 0.8f);
	UE_LOG(LogA9Indoor, Display, TEXT("[A9] SUT kondu"));
}

namespace A9Rooms
{
	bool InShop() { return Inside == Shop; }
	bool InComputer() { return Inside == Computer; }
	bool InLab() { return Inside == Lab; }
	bool InStation() { return Inside == Station; }
	bool InQuarters() { return Inside == 2; }
	bool InMission() { return Inside == Mission; }
	FVector RoomUe(const FVector& Local) { const FIndoor& R = Indoor[FMath::Max(Inside, 0)]; return (FTransform(IndoorUe(Local)) * FTransform(FRotator(0.0, -R.Yaw, 0.0), IndoorUe(R.At))).GetLocation(); }
	FVector ToTunnelOf(const FVector2D& Local) { return FromIndoor(Local); }
	FVector2D ToRoom(double X, double Y) { return ToIndoor(X, Y); }
}

UStaticMeshComponent* AA9ExpeditionController::AddRoomPart(const TCHAR* Name, const FVector& At, double Yaw)
{
	if (Inside < 0) { return nullptr; }
	const FIndoor& R = Indoor[Inside];
	UStaticMeshComponent* C = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/")) + Name, Tunnel, FTransform(FRotator(0.0, -Yaw, 0.0), IndoorUe(At)) * FTransform(FRotator(0.0, -R.Yaw, 0.0), IndoorUe(R.At)), false);
	if (C) { C->SetLightingChannels(false, true, false); C->SetCastShadow(false); IndoorParts.Add(C); }
	return C && C->GetStaticMesh() ? C : nullptr;
}

bool AA9ExpeditionController::NearJuke() const
{
	if (Inside != Diner) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	const FVector2D P = ToIndoor(L.X, L.Y);
	return P.X > 3.55 && FMath::Abs(P.Y + 0.55) < 0.75;
}

void AA9ExpeditionController::AskJuke()
{
	if (!NearJuke() || JukeIn > 0.f) { return; }
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_LN_Kol"), 0.55f);
	if (JukeVoice) { JukeVoice->FadeOut(0.25f, 0.f); JukeVoice = nullptr; JukeLeft = 0.f; return; }
	JukeDisc = (JukeDisc + 1) % 3;
	JukeIn = 3.05f;                                                            // kol plağı bulur, yatırır, iğne iner
	UE_LOG(LogA9Indoor, Display, TEXT("[A9] PLAK %d secildi"), JukeDisc);
}

void AA9ExpeditionController::TickJuke(float Dt)
{
	if (Inside != Diner)
	{
		if (JukeVoice) { JukeVoice->FadeOut(0.5f, 0.f); JukeVoice = nullptr; }
		JukeIn = JukeLeft = 0.f;
		return;
	}
	if (JukeLeft > 0.f && (JukeLeft -= Dt) <= 0.f) { JukeLeft = 0.f; JukeVoice = nullptr; }
	if (JukeIn <= 0.f || (JukeIn -= Dt) > 0.f) { return; }
	JukeIn = 0.f;
	const FString Path = FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_LN_Plak%d.SW_LN_Plak%d"), JukeDisc, JukeDisc);
	USoundBase* S = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!S) { UE_LOG(LogA9Indoor, Error, TEXT("[A9] EKSIK SES: %s"), *Path); return; }
	UAudioComponent* V = NewObject<UAudioComponent>(this);
	V->SetupAttachment(Tunnel);
	V->SetRelativeLocation(IndoorUe(Indoor[Diner].At + FVector(0.55, 5.0, 0.55)));      // hoparlör ızgarası (oda ekseni 5,0, -0,55; dönüklük 90)
	V->bAllowSpatialization = true;
	V->bOverrideAttenuation = true;
	V->AttenuationOverrides.bAttenuate = true;
	V->AttenuationOverrides.bSpatialize = true;
	V->AttenuationOverrides.AttenuationShapeExtents = FVector(160.0);
	V->AttenuationOverrides.FalloffDistance = 2600.f;
	V->bAutoDestroy = true;
	V->SetSound(S);
	V->RegisterComponent();
	V->SetVolumeMultiplier(0.62f);
	V->Play();
	JukeVoice = V;
	JukeLeft = S->GetDuration();
	UE_LOG(LogA9Indoor, Display, TEXT("[A9] PLAK %d caliyor, %.0f sn"), JukeDisc, JukeLeft);
}

/** Su sebili: basılı tutunca su sola fışkırır; içilir. */
bool AA9ExpeditionController::NearFountain() const
{
	if (Inside != Lobby) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	return FVector2D::Distance(ToIndoor(L.X, L.Y), FountainAt) < 1.0;
}

void AA9ExpeditionController::TickFountain(float Dt)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const bool bRun = NearFountain() && (DrinkTest || (PC && !IsMenuUp() && !IsPaperOpen() && (PC->IsInputKeyDown(EKeys::E) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Left) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom))));
	Drink = bRun ? Drink + Dt : 0.f;
	if (Inside != Lobby) { Fountain = nullptr; if (FountainSound) { FountainSound->Stop(); FountainSound->DestroyComponent(); FountainSound = nullptr; } return; }
	if (Fountain)
	{
		Fountain->SetVisibility(bRun);
		const float Up = FMath::Min(Drink * 5.f, 1.f) * (1.f + 0.03f * FMath::Sin(Drink * 31.f));      // su basınçla yükselir, hafifçe titrer
		Fountain->SetRelativeScale3D(FVector(1.0, 1.0, FMath::Max(Up, 0.05f)));
	}
	if (bRun && !FountainSound) { FountainSound = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_LB_Su")); if (FountainSound) { FountainSound->SetVolumeMultiplier(0.55f); } }
	else if (!bRun && FountainSound) { FountainSound->Stop(); FountainSound->DestroyComponent(); FountainSound = nullptr; }
}

/** Masadaki konuşma: oyuncu yakındaysa ve odada başka söz yoksa başlar; uzaklaşınca yarıda kalır, sonra baştan sayılmaz. */
void AA9ExpeditionController::TickTable(float Dt)
{
	if (Inside != 1 || IndoorCrew.Num() != UE_ARRAY_COUNT(IndoorSeat) || !IndoorCrew[4] || !IndoorCrew[5]) { return; }
	const FVector W = InTunnelFrame(WalkAt);
	const double Far = FVector2D::Distance(ToIndoor(W.X, W.Y), FVector2D(1.9, -3.6));
	if (TableNow >= 0)
	{
		TableLeft -= Dt;
		if (Far > 9.0 || (FiringVoice && FiringVoice->IsPlaying())) { TableLeft = 0.f; TableRow = MAX_int32; if (TableVoice) { TableVoice->FadeOut(0.3f, 0.f); TableVoice = nullptr; } }
		if (TableLeft > 0.f) { return; }
		const TArray<FTableLine>& L = Tables()[TableNow].Lines;
		if (!L.IsValidIndex(TableRow)) { TableNow = -1; TableRest = 22.f; return; }
		TableSeat = L[TableRow].Seat;
		const FString Name = FString::Printf(TEXT("SW_YM_Soh_%d_%d"), TableNow, TableRow), Path = TEXT("/Game/Aether9/Expedition/Audio/") + Name + TEXT(".") + Name;
		USoundBase* S = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!S) { UE_LOG(LogA9Indoor, Error, TEXT("[A9] EKSIK SES: %s"), *Path); }
		if (TableVoice) { TableVoice->Stop(); TableVoice->DestroyComponent(); TableVoice = nullptr; }
		if (S)
		{
			TableVoice = NewObject<UAudioComponent>(this);
			TableVoice->bAutoDestroy = false; TableVoice->bAllowSpatialization = true; TableVoice->bOverrideAttenuation = true;
			FSoundAttenuationSettings& A = TableVoice->AttenuationOverrides;
			A.bAttenuate = true; A.bSpatialize = true; A.AttenuationShapeExtents = FVector(130.f); A.FalloffDistance = 1000.f;
			A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.dBAttenuationAtMax = -32.f;
			TableVoice->SetupAttachment(Tunnel);
			const FIndoorSeat& Q = IndoorSeat[TableSeat];
			TableVoice->SetRelativeLocation((FTransform(FRotator(0.0, -Indoor[1].Yaw, 0.0), IndoorUe(Indoor[1].At))).TransformPosition(IndoorUe(Q.At + FVector(0.0, 0.0, 1.18))));
			TableVoice->SetSound(S);
			TableVoice->RegisterComponent();
			TableVoice->Play();
		}
		const float Long = S ? S->GetDuration() : 1.5f;
		if (Far < 5.0) { const int32 G = A9Language::Subtitles(); UA9SubtitleSubsystem::Say(this, TEXT("masa"), A9Subs::EVoice::Person, A9Language::In(TableSeat == 4 ? TEXT("ROAD CREW") : TEXT("TICKET CLERK"), G), A9Language::In(L[TableRow].Line, G), Long); }
		TableLeft = Long + (TableRow % 2 ? 0.55f : 0.30f) + 0.25f;
		++TableRow;
		return;
	}
	TableRest -= Dt;
	if (TableRest > 0.f || Far > 4.6 || IsPaperOpen() || Tuning >= 0 || (FiringVoice && FiringVoice->IsPlaying()) || (MoonDay() && SetTalking())) { return; }
	const bool bWet = RainLoop && RainLoop->VolumeMultiplier > 0.03f, bTvOn = SetTalking();
	const int32 Day = A9Media::Today();
	for (int32 i = 0; i < Tables().Num(); ++i)
	{
		const ETableWhen H = Tables()[i].When;
		if ((TableSaid & (1u << i)) || (H == ETableWhen::Tv && !bTvOn) || (H == ETableWhen::Rain && !bWet) || (H == ETableWhen::Fed && !bFed) || (H == ETableWhen::Day && (Day < 19690713 || Day > 19690721))) { continue; }
		TableSaid |= 1u << i;
		TableNow = i; TableRow = 0; TableLeft = 0.f;
		UE_LOG(LogA9Indoor, Display, TEXT("[A9] MASA konusma %d"), i);
		return;
	}
	TableRest = 5.f;
}

void AA9ExpeditionController::TickIndoor(float Dt)
{
	const FVector Me = InTunnelFrame(WalkAt);
	TickGarage(); TickPlaques(Dt);
	if (Inside >= 0) { TickIndoorCrew(Dt); }
	TickTable(Dt);
	TickHost(Dt);
	TickFountain(Dt);
	TickJuke(Dt);
	TickShop(Dt);
	TickComputer(Dt);
	if (!bTyping) { TickTypewriter(Dt); }
	TickMission(Dt);
	TickLab(Dt);
	if (IndoorMove > 0.f)
	{
		IndoorMove -= Dt;
		if (IndoorMove <= 0.f) { IndoorMove = 0.f; PassIndoor(IndoorWant); Fade(1.f, 0.f, 0.35f); }
		return;
	}
	if (Inside == 0 && PollAt >= 0)
	{
		PollLeft -= Dt;
		if (PollLeft <= 0.f)
		{
			if (PollAt > 0 && Calls[PollAt - 1].Station >= 0) { PollDone |= 1 << Calls[PollAt - 1].Station; ShowPoll(); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Lamba_1"), 0.16f, 1.8f); }
			if (PollAt >= UE_ARRAY_COUNT(Calls)) { bPolled = true; }
			if (PollAt >= UE_ARRAY_COUNT(Calls)) { PollAt = -1; UE_LOG(LogA9Indoor, Display, TEXT("[A9] YOKLAMA bitti, lambalar %x"), PollDone); }
			else
			{
				const FCall& C = Calls[PollAt];
				const bool bWet = PollAt == WeatherCall && RainLoop && RainLoop->VolumeMultiplier > 0.03f;
				const bool bAte = PollAt == SurgeonCall && bFed;
				const float Long = IndoorSay(bWet ? FString(TEXT("SW_AO_Go_Yagmur")) : bAte ? FString(TEXT("SW_AO_Go_Yedi")) : FString::Printf(TEXT("SW_AO_Go_%d"), PollAt), C.Who, bWet ? WetLine : bAte ? FedLine : C.Line, true);
				PollLeft = Long + (PollAt == 9 ? 1.7f : 0.45f);                          // "Mürettebat?" sorusundan sonra oda bir an susar
				++PollAt;
			}
		}
	}
	if (Inside == 2 && HomeAt >= 0)
	{
		HomeLeft -= Dt;
		if (HomeLeft <= 0.f)
		{
			if (HomeAt >= UE_ARRAY_COUNT(Home)) { HomeAt = -1; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_YK_Kapa"), 0.6f); UE_LOG(LogA9Indoor, Display, TEXT("[A9] TELEFON bitti")); }
			else { const FHome& H = Home[HomeAt]; HomeLeft = IndoorSay(FString::Printf(TEXT("SW_YK_Ara_%d"), HomeAt), H.Who, H.Line, false) + H.Gap; ++HomeAt; }
		}
	}
	if (bDriving || bCrane || bBike || bSeated || !bWalk || LiftSide >= -1) { return; }
	int32 To = Inside;
	if (Inside >= 0) { const FVector2D P = ToIndoor(Me.X, Me.Y); if (Inside == Station && Within(StreetOut, P)) { To = -1; bByStreet = true; } else if (Within(Indoor[Inside].Leave, P)) { bByStreet = false; To = Inside == Firing ? Lobby : Inside == Upstairs ? House : -1; } else if (Inside == House && Within(StairBox, P)) { To = Upstairs; } else if (Inside == Lobby && Within(LiftBox, P)) { To = Firing; } }
	else if (!Silo.Num()) { for (int32 i = 0; i < UE_ARRAY_COUNT(Indoor); ++i) { if (Within(Indoor[i].DoorBox, FVector2D(Me))) { To = i; bByStreet = false; } } if (Within(StreetIn, FVector2D(Me))) { To = Station; bByStreet = true; } }
	if (To != Inside) { IndoorWant = To; IndoorMove = 0.20f; Fade(0.f, 1.f, 0.16f); }
}

/** Dokunulan eşya: baş masanın kupası, vardiya kupası, baret, unutulmuş fener. Yerler Tools/a9_ao_oda.py ile aynıdır. */
void AA9ExpeditionController::LayIndoor()
{
	RoomTouch = NewObject<UA9Touch>(this);
	RoomTouch->Gravity = 981.f;
	RoomTouch->Range = 3200.0;
	RoomTouch->Throw = 520.0;
	RoomTouch->SetupAttachment(Tunnel);
	RoomTouch->SetRelativeLocationAndRotation(IndoorUe(Indoor[Inside].At), FRotator(0.0, -Indoor[Inside].Yaw, 0.0));
	RoomTouch->RegisterComponent();
	auto Box = [this](double X0, double X1, double Y0, double Y1, double Z0, double Z1) { RoomTouch->Solid(FBox(FVector(X0, -Y1, Z0) * 100.0, FVector(X1, -Y0, Z1) * 100.0)); };
	struct FLay { const TCHAR* Name; FVector At; double Yaw; };
	TArray<FLay> Lay;
	if (Inside == 0)
	{
		Box(TierX, 10.3, -13.0, 13.0, -0.4, 0.0); Box(-10.0, TierX, -13.0, 13.0, 0.1, Tier);
		Box(-10.3, -10.0, -13.0, 13.0, 0.0, 5.2); Box(10.0, 10.6, -13.0, 13.0, 0.0, 5.2); Box(-10.0, 10.5, 13.0, 13.3, 0.0, 5.2); Box(-10.0, 10.5, -13.3, -13.0, 0.0, 5.2);
		for (const FVector& D : Desk) { Box(D.X - 0.58, D.X + 0.0, D.Y - 2.12, D.Y + 2.12, D.Z + 0.69, D.Z + 0.7385); Box(D.X + 0.08, D.X + 0.66, D.Y - 2.12, D.Y + 2.12, D.Z, D.Z + 1.27); }
		Box(-9.93, -9.17, 5.6, 7.8, Tier + 0.70, Tier + 0.76); Box(-10.0, -9.35, -7.9, -5.85, Tier, Tier + 1.34); Box(-2.05, 4.45, -13.0, -12.6, 0.0, 0.935); Box(-2.6, 2.6, 12.24, 12.66, 0.38, 0.47);
		Lay = { { TEXT("SM_SL_Kupa"), FVector(-6.52, 0.62, Tier + 0.785), 40.0 }, { TEXT("SM_SL_Kupa"), FVector(-9.42, 7.0, Tier + 0.805), 200.0 }, { TEXT("SM_SL_Kupa"), FVector(4.98, -0.62, 0.785), 110.0 }, { TEXT("SM_SL_Baret"), FVector(0.6, -12.8, 1.01), 15.0 },
			{ TEXT("SM_SL_Fener"), FVector(-1.1, 12.42, 0.57), 70.0 }, { TEXT("SM_SL_Tornavida"), FVector(0.58, 5.1, 0.76), 30.0 } };
	}
	else if (Inside == 1)
	{
		Box(-6.3, 6.3, -8.8, 8.8, -0.4, 0.0); Box(-6.6, -6.3, -8.8, 8.8, 0.0, 3.3); Box(6.3, 6.6, -8.8, 8.8, 0.0, 3.3); Box(-6.3, 6.3, 8.8, 9.1, 0.0, 3.3); Box(-6.3, 6.3, -9.1, -8.8, 0.0, 3.3);
		for (const FVector2D& B : Board) { Box(B.X - 0.39, B.X + 0.39, B.Y - 0.75, B.Y + 0.75, 0.70, 0.7465); }
		Box(-3.93, -3.17, -7.6, 2.5, 0.0, 0.90); Box(-6.3, -5.5, 0.8, 3.0, 0.0, 0.90); Box(-6.3, -5.5, -5.6, -1.2, 0.0, 0.924); Box(-5.15, -4.05, 8.25, 8.71, 0.76, 0.82);
		Lay = { { TEXT("SM_SL_Kupa"), FVector(-0.72, 6.30, 0.79), 60.0 }, { TEXT("SM_SL_Kupa"), FVector(1.72, -0.95, 0.79), 200.0 }, { TEXT("SM_SL_Kupa"), FVector(-5.62, 2.72, 0.945), 20.0 }, { TEXT("SM_SL_Kupa"), FVector(-5.62, 2.84, 0.945), 80.0 }, { TEXT("SM_SL_Baret"), FVector(2.18, -3.30, 0.82), 25.0 }, { TEXT("SM_SL_Fener"), FVector(-4.85, 8.45, 0.92), 100.0 } };
	}
	else if (Inside == Upstairs)
	{
		Box(0.0, 3.45, -5.4, 5.4, -0.3, 0.0); Box(3.45, 7.6, -5.4, 0.25, -0.3, 0.0); Box(3.45, 7.6, 1.2, 5.4, -0.3, 0.0); Box(2.30, 4.40, -4.20, -2.70, 0.0, 0.57); Box(2.40, 4.40, 4.12, 5.12, 0.0, 0.57); Box(0.48, 1.72, 4.61, 5.23, 0.70, 0.753);
		Lay = { { TEXT("SM_SL_Kupa"), FVector(1.55, 4.80, 0.80), 200.0 } };
	}
	else if (Inside == House)
	{
		Box(0.0, 7.6, -5.4, 5.4, -0.4, 0.0); Box(7.6, 10.6, -5.4, -1.4, -0.4, 0.0); Box(-0.2, 0.1, -5.4, 5.4, 0.0, 2.9); Box(0.0, 10.6, -5.6, -5.3, 0.0, 2.9); Box(1.90, 7.5, 1.15, 1.25, 0.0, 2.9);
		Box(1.57, 2.83, -3.67, -3.03, 0.40, 0.465); Box(1.22, 2.98, 4.37, 5.19, 0.70, 0.778); Box(8.60, 9.60, -2.92, -2.18, 0.70, 0.753); Box(7.7, 9.48, -5.3, -4.68, 0.80, 0.905);
		Lay = { { TEXT("SM_SL_Kupa"), FVector(9.28, -2.36, 0.80), 40.0 }, { TEXT("SM_SL_Kupa"), FVector(1.72, -3.20, 0.515), 120.0 } };
	}
	else if (Inside == Diner)
	{
		Box(-5.4, 5.4, -3.0, 3.0, -0.4, 0.0); Box(-5.7, -5.4, -3.0, 3.0, 0.0, 2.7); Box(5.4, 5.7, -3.0, 3.0, 0.0, 2.7); Box(-5.4, 5.4, 3.0, 3.3, 0.0, 2.7); Box(-5.4, 5.4, -3.3, -3.0, 0.0, 2.7);
		Box(-4.62, 3.42, 0.62, 1.22, 0.0, 1.03); Box(-4.7, 3.7, 2.38, 3.0, 0.0, 0.935);
		for (const double B : { -4.05, -1.62, 3.75 }) { Box(B - 0.37, B + 0.37, -2.95, -1.86, 0.70, 0.7515); }
		Lay = { { TEXT("SM_SL_Kupa"), FVector(-2.35, 0.84, 1.076), 70.0 }, { TEXT("SM_SL_Kupa"), FVector(-0.42, 0.80, 1.076), 200.0 }, { TEXT("SM_SL_Kupa"), FVector(3.62, -2.18, 0.798), 30.0 }, { TEXT("SM_SL_Kupa"), FVector(-1.75, -2.10, 0.798), 140.0 } };
	}
	else if (Inside == Bar)
	{
		Box(-4.7, 4.7, -3.1, 3.1, -0.4, 0.0); Box(-5.0, -4.7, -3.1, 3.1, 0.0, 2.9); Box(4.7, 5.0, -3.1, 3.1, 0.0, 2.9); Box(-4.7, 4.7, 3.1, 3.4, 0.0, 2.9); Box(-4.7, 4.7, -3.4, -3.1, 0.0, 2.9);
		Box(-3.72, 2.08, -1.78, -1.02, 0.0, 1.10); Box(-3.9, 1.2, -3.1, -2.54, 0.0, 0.90); Box(4.1, 4.7, -2.42, -1.08, 0.0, 0.88);
		for (const FVector2D& T : { FVector2D(-1.55, 1.62), FVector2D(0.65, 1.62), FVector2D(2.95, 1.55) }) { Box(T.X - 0.55, T.X + 0.55, T.Y - 0.36, T.Y + 0.36, 0.70, 0.7525); }
		Lay = { { TEXT("SM_SL_Kupa"), FVector(0.95, -1.30, 1.148), 60.0 }, { TEXT("SM_SL_Kupa"), FVector(3.10, 1.72, 0.80), 200.0 } };
	}
	else if (Inside == Lobby)
	{
		Box(-8.0, 8.0, -5.6, 5.6, -0.4, 0.0); Box(-8.3, -8.0, -5.6, 5.6, 0.0, 3.9); Box(8.0, 8.3, -5.6, 5.6, 0.0, 3.9); Box(-8.0, 8.0, 5.6, 5.9, 0.0, 3.9); Box(-8.0, 8.0, -5.9, -5.6, 0.0, 3.9);
		Box(0.68, 1.82, -4.16, -3.54, 0.36, 0.4175); Box(-0.9, 1.6, 3.18, 3.60, 0.0, 1.08); Box(0.40, 2.32, -5.55, -4.70, 0.0, 0.49); Box(-0.92, -0.18, -4.25, -3.45, 0.0, 0.49);
		Lay = { { TEXT("SM_SL_Kupa"), FVector(0.98, -3.72, 0.462), 20.0 }, { TEXT("SM_SL_Baret"), FVector(-0.52, -3.86, 0.57), 60.0 } };
	}
	else if (Inside == 3)
	{
		Box(-2.9, 2.9, -3.6, 3.6, -0.4, 0.0); Box(-3.2, -2.9, -3.6, 3.6, 0.0, 2.9); Box(2.9, 3.2, -3.6, 3.6, 0.0, 2.9); Box(-2.9, 2.9, 3.6, 3.9, 0.0, 2.9); Box(-2.9, 2.9, -3.9, -3.6, 0.0, 2.9);
		Box(0.09, 1.01, -0.375, 1.475, 0.70, 0.7785); Box(-1.30, 0.20, -3.55, -2.93, 0.70, 0.76); Box(-2.8, -0.82, 3.03, 3.6, 0.0, 1.33); Box(-2.86, -2.44, -2.2, 1.8, 0.0, 2.24); Box(-0.77, -0.33, -3.40, -3.14, 0.76, 1.24); Box(1.72, 2.18, -1.28, -0.82, 0.0, 0.50);
		Lay = { { TEXT("SM_SL_Kupa"), FVector(0.42, 1.02, 0.825), 130.0 }, { TEXT("SM_SL_Fener"), FVector(1.95, -1.05, 0.58), 200.0 } };
	}
	else
	{
		Box(-2.4, 2.4, -2.7, 2.7, -0.4, 0.0); Box(-2.7, -2.4, -2.7, 2.7, 0.0, 2.7); Box(2.4, 2.7, -2.7, 2.7, 0.0, 2.7); Box(-2.4, 2.4, 2.7, 3.0, 0.0, 2.7); Box(-2.4, 2.4, -3.0, -2.7, 0.0, 2.7);
		Box(1.63, 2.37, -0.96, 0.66, 0.70, 0.7625); Box(1.0, 1.5, -0.36, 0.12, 0.38, 0.50); Box(-2.34, -0.32, -2.65, -1.75, 0.0, 0.59); Box(1.87, 2.29, 1.48, 2.08, 0.0, 1.04); Box(-1.55, -1.15, 0.25, 0.65, 0.0, 0.51);
		Lay = { { TEXT("SM_SL_Kupa"), FVector(1.80, -0.42, 0.806), 70.0 }, { TEXT("SM_SL_Fener"), FVector(2.08, 1.62, 1.10), 10.0 } };
	}
	for (const FLay& L : Lay)
	{
		const int32 I = RoomTouch->Put(*FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/%s.%s"), L.Name, L.Name), IndoorUe(L.At), FRotator(0.0, -L.Yaw, 0.0));
		if (I == INDEX_NONE) { UE_LOG(LogA9Indoor, Error, TEXT("[A9] EKSIK MODEL: %s"), L.Name); continue; }
		RoomTouch->Body(I)->SetCustomPrimitiveDataFloat(0, 0.9f);
		RoomTouch->Body(I)->SetCustomPrimitiveDataFloat(1, 0.f);
	}
	RoomEye = GetWorld()->SpawnActor<ACameraActor>();
}

FString AA9ExpeditionController::IndoorText() const
{
	const FVector L = InTunnelFrame(WalkAt);
	const FVector2D P = ToIndoor(L.X, L.Y);
	return FString::Printf(TEXT("ODA %d yer %.2f %.2f yukseklik %.2f uygun %d parca %d yoklama %d lamba %x yakin %d"), Inside, P.X, P.Y, WalkAt.Z, WalkerFits() ? 1 : 0, IndoorParts.Num(), PollAt, PollDone, NearPoll() ? 1 : 0);
}

/** Sınama: 10 + oda içeri (13: arşiv, 14: hol; 5 0 <sn> teybi sarar; 8 1 sebil), 2 dışarı, 3 yoklama, kahvaltı ya da telefon, 4 x y oda ekseninde yer. */
FString AA9ExpeditionController::IndoorTest(int32 What, double X, double Y)
{
	if (What >= 10) { PassIndoor(What - 10); }
	else if (What == 2) { PassIndoor(-1); }
	else if (What == 3) { CallPoll(); AskFood(); CallHome(); }
	else if (What == 5 && Sets.IsValidIndex(FMath::RoundToInt32(X)))                            // 5 <alıcı> <0 aç kapa | 1 bant | kadran yeri>
	{
		UA9MediaSet* S = Sets[FMath::RoundToInt32(X)];
		if (Y == 0.0) { S->Toggle(); } else if (Y == 1.0) { S->NextBand(); } else { S->TuneTo(Y); }
		return S->State();
	}
	else if (What == 7) { if (X < 0.0) { ReadPaper(-1); } else if (IsPaperOpen() && Y != 0.0) { PaperReader->Turn(Y > 0.0 ? 1 : -1); } else { ReadPaper(FMath::RoundToInt32(X)); } return FString::Printf(TEXT("GAZETE acik %d no %d sayfa %d masada %d"), IsPaperOpen() ? 1 : 0, PaperReader ? PaperReader->GetPaper() : -1, PaperReader ? PaperReader->GetPage() : -1, Papers.Num()); }      // 7 <gazete | -1 bırak> [sayfa yönü]
	else if (What == 9) { AskMilk(); AskJuke(); MoveProbe(); PushToTalk(); UseLab(); }
	else if (What == 8) { DrinkTest = X > 0.0; }
	else if (What == 6) { FString L; for (const UA9MediaSet* S : Sets) { L += S->State() + TEXT(" ; "); } return L; }
	else if (What == 4 && Inside >= 0) { PutWalker(FromIndoor(FVector2D(X, Y))); }
	return IndoorText();
}
