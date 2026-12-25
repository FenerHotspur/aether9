// A9OpsTerminal.h
// Seyir bilgisayarının ekranı: sayfalar, girdi, haritalar. Dünyayı bilmez; oda (A9OpsRoom) tuşları verir ve çizimi tüpe aktarır.
#pragma once

#include "CoreMinimal.h"
#include "Operations/A9Calendar.h"
#include "Operations/A9Operations.h"

#include "Async/Future.h"
#include "Transit/A9Transit.h"

class FA9VectorPen;
struct FA9BaseRecord;

enum class EA9OpsKey : uint8 { Up, Down, Left, Right, Enter, Back, Tab, Mode, Idea, Erase, FastLeft, FastRight };

class FA9OpsTerminal
{
public:
	static constexpr float W = 1024.f, H = 768.f;
	enum class EPage : uint8 { Missions, Sky, Book, Calc, Time, Travel, Brief, Plan, Ask, Result, Play };

	void Start(const FA9BaseRecord& B);
	/** true: tuş işlendi. false + Back: oyuncu ekrandan kalkar. */
	bool Key(EA9OpsKey K, FA9BaseRecord& B);
	void Type(TCHAR C);
	/** Yazı kutusu açık mı (harfler kısayol değil, yazıdır). */
	bool HasEntry() const { return Entry.Len() > 0; }
	bool Typing() const { return Page == EPage::Ask || Page == EPage::Calc; }
	void Tick(float Dt);
	void Draw(FA9VectorPen& P, const FA9BaseRecord& B) const;
	/** Bir kez okunur: bu karedeki olay (0 yok, 1 tuş, 2 onay, 3 ret, 4 plan kabul: yazıcı). */
	int32 TakeSound() { const int32 S = Noise; Noise = 0; return S; }
	bool Playing() const { return Page == EPage::Play; }
	/** Test: doğru an geldi mi. */
	bool RightNow() const { return Playing() && Phase == 0 && A9Ops::GameWon(Mission, Out.Grade); }
	/** Test: bu görevin zamanlama oyununu açar. */
	void DebugPlay(const FA9BaseRecord& B, int32 M) { Mode = 0; Load(FMath::Clamp(M, 0, A9Ops::N - 1), B); StartPlay(); }
	/** Bir kez okunur: oyuncu yola çıktı. */
	bool TakeTravel(A9Transit::FAsk& OutAsk, A9Transit::FQuote& OutFare, int32& OutWay) { const bool b = bGo; bGo = false; if (b) { OutAsk = Trip; OutFare = Fare; OutWay = WayPick; } return b; }
	/** Test: TRAVEL sayfasını bu hedef ve şekille açar. */
	void DebugTravel(const FA9BaseRecord& B, int32 To, int32 Way) { Open(EPage::Travel); ToPick = To; WayPick = Way; AskWay(B); }
	/** Yola çıkılamadı: nedeni sayfanın altında yazar, sonraki tuşta silinir. */
	void Refuse(const TCHAR* Text) { Refusal = Text; }
	bool TakeFiled() { const bool b = bFiled; bFiled = false; return b; }
	/** Test: görevi açar ve girdileri yazar. */
	void DebugPlan(const FA9BaseRecord& B, int32 M, double A, double C, double D);
	FString State() const;
	EPage GetPage() const { return Page; }
	/** TIME sayfasının olaylarını gerektiğinde yeniler; sayfa kapalıyken hiçbir şey yapmaz. */
	void TimeRefresh(const FA9BaseRecord& B);
	/** Test: TIME sayfasını bu görünümde açar. */
	void DebugTime(int32 View) { Open(EPage::Time); TimeView = View; }
	/** Yazıcıdan çıkan son şerit. */
	const TArray<FString>& Tape() const { return Paper; }

private:
	void Open(EPage P) { Page = P; Row = 0; Age = 0.f; }
	void Load(int32 M, const FA9BaseRecord& B);
	void Compute();
	void FillAsk();
	void StartPlay();
	void DrawPlay(FA9VectorPen& P, const FA9BaseRecord& B) const;
	void File(FA9BaseRecord& B);
	bool Hidden(int32 In) const;
	FString AskText(int32 I) const;

	void DrawFrame(FA9VectorPen& P, const FA9BaseRecord& B, const TCHAR* Title, const TCHAR* Foot) const;
	void DrawPlanMap(FA9VectorPen& P) const;
	void DrawSky(FA9VectorPen& P, const FVector2D& O, float Px, double Day, bool bTrip) const;
	void DrawSkyPage(FA9VectorPen& P, const FA9BaseRecord& B) const;
	bool TimeKey(EA9OpsKey K, const FA9BaseRecord& B);
	void DrawTimePage(FA9VectorPen& P, const FA9BaseRecord& B) const;

	EPage Page = EPage::Missions;
	int32 Row = 0, Mission = 0, Mode = 0, Noise = 0;
	float Age = 0.f, Blink = 0.f, Hold = 0.f;
	bool bIdea = false, bFiled = false, bWrong = false;
	double X[3] = {};
	A9Nav::FWorld World;
	A9Nav::FOut Out;
	TArray<FA9NavLine> Lines;
	double Right[3] = {};
	int32 AskCount = 0, AskDone = 0, Misses = 0;
	FString Entry, Hint, CalcOut;
	TArray<FString> CalcLog, Paper;
	double SkyDay = 0.0;
	float SkyZoom = 0.f;
	int32 SkyPick = 3;
	bool bSkyRun = false;
	float Paid = 0.f;
	/** Zamanlama oyunu: 0 akıyor, 1 uçuyor, 2 olmadı. */
	int32 Phase = 0, Trials = 0;
	double Flow = 0.0, ZoneLo = 0.0, ZoneHi = 0.0, FlowFrom = 0.0, FlowTo = 0.0, Good = 0.0;
	float GoodAge = 9.f, PhaseT = 0.f;
	int32 TimeView = 0;
	double TimeShift = 0.0, EventsAt = -1.0, SkyAt = -1.0;
	TArray<A9Calendar::FEvent> Events, SkyEvents;
	TArray<A9Orbit::FMarsTrip> Trips;

	// TRAVEL: ulaşım ağı
	bool TravelKey(EA9OpsKey K, FA9BaseRecord& B);
	void DrawTravel(FA9VectorPen& P, const FA9BaseRecord& B) const;
	void AskWay(const FA9BaseRecord& B);
	int32 ToPick = 0, WayPick = 0;
	double TripCargo = 0.0, TripDays = 3.0;
	A9Transit::FAsk Trip;
	A9Transit::FQuote Fare;
	/** Mars yolu saniyeler sürer: arka planda hesaplanır, bitince buradan alınır. */
	TSharedPtr<TFuture<A9Transit::FQuote>, ESPMode::ThreadSafe> Working;
	bool bGo = false;
	FString Refusal;
};
