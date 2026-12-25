// A9HistoricFlights.h - tarihi uçuşlar: oynanan alternatif tarih. Kural (sahibin kararı, 26 Aralık 2026): 21 kişinin hepsi her zorlukta kurtulur; ölümle biten son yoktur.
// Yanlış plan boş kabinle yapılan provada başarısız olur. Mürettebat ancak provayı geçen planla uçar; uçuşta oyuncu geç kalırsa mürettebat kendi görevini yapar.
// Veri: Content/Data/HistoricFlights.json. Gerçek olay ("real") ile oyunun anlattığı hep ayrı yazılır.
#pragma once

#include "CoreMinimal.h"

namespace A9Historic
{
	struct FPerson { FString Name, Role, Photo; };
	struct FFix { FString Id, Name, Text, Basis; };
	struct FFlight
	{
		FString Id, Archive, Title, Date, Craft, Real, Cause, Task, Trial, Alt;
		TArray<FPerson> Crew;
		TArray<FFix> Fixes;
		TArray<FString> Sources;
		bool bLater = false, bBuilt = false;      // bLater: 1957-1969 hikâyesinin dışında, "sonraki yıllar" arşivi
	};
	AETHER9_API const TArray<FFlight>& Flights();
	AETHER9_API const FFlight* Find(const FString& Id);

	/**
	 * Soyuz 11 iniş aracının kabin havası. Boğulmuş akış: dP/dt = -Cd A k P / V.
	 * Kabin 4,0 m3; delik 35 mm. NASA'nın belgesi 10 ve 35 mm'yi birlikte yazar; kaydedilen 112 saniyelik boşalma yalnız 35 mm ile tutar.
	 * Zamanlar ateşlemeden sayılır: ayrılma 723 s (belge), iniş 22:47:28 ile 23:16:52 arasından. Aradaki yükseklik eğrisi yaklaşıktır.
	 */
	struct FSoyuzAir
	{
		enum EFix : uint8 { HandValve = 1, Hardened = 2, AirSupply = 4, CloseBefore = 8, Suits = 16 };
		static constexpr double SeparationS = 723.0, LandingS = 2487.0, ChuteS = 1290.0, OpenAtM = 4000.0;
		static constexpr double VolumeM3 = 4.0, HoleM = 0.035, FlowCd = 0.8, StartKPa = 101.3, SafeKPa = 55.0, BottleKg = 3.0;
		uint8 Plan = 0;
		bool bCrew = false;                 // uçuş: içeride mürettebat var
		double T = SeparationS - 40.0, KPa = StartKPa, Lowest = StartKPa, Bottle = BottleKg;
		double HandClosed = 0.0;            // elle kapatılan valfin kapanma oranı
		bool bShut = false;                 // ayrılmadan önce elle kapatıldı
		bool bLeak = false, bHeard = false, bDone = false;

		void Begin(uint8 InPlan, bool bInCrew);
		/** Turning: oyuncu valf kolunu çeviriyor. */
		void Step(double Dt, bool bTurning);
		bool Passed() const { return bDone && Lowest >= SafeKPa; }
		static double HeightM(double T);
		static double OutsideKPa(double HeightM);
		/** Planın kâğıt üstündeki kusuru; boşsa denenebilir. */
		static const TCHAR* Objection(uint8 InPlan);
	};
	/** 21 kişi tamam mı; hiçbir uçuş yolunda kabin havası sınırın altına iniyor mu; belgelenen kaza hesapla aynı mı? */
	AETHER9_API bool SelfTest(FString& Out);
}
