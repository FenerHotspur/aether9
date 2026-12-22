// A9ReentrySimulation.h
// Dünya'ya dönüş uçuş benzetimi (saf hesap, dünya nesnesi yok): ABD 1976 standart atmosferi, kaldırmalı kapsül (L/D 0.30),
// Sutton-Graves durma noktası ısı akısı, frenleme ve ana paraşüt açılma (reef) modeli. Sahne yalnızca bu sonucu gösterir.

#pragma once

#include "CoreMinimal.h"

/** Uçuşun fizikle belirlenen sonucu. */
enum class EA9ReentryFate : uint8
{
	Flying,
	Splashed,
	SkippedOut,       // atmosferden sekip çıktı
	Overload,         // yapısal / mürettebat g sınırı
	BurnedThrough,    // ısı kalkanı öne dönük değilken ısındı
	ChutesTorn        // paraşüt sınırın üstünde hızda açıldı
};

struct AETHER9_API FA9ReentrySimulation
{
	// Durum
	double AltitudeM = 0.0;
	double Speed = 0.0;            // m/s
	double Gamma = 0.0;            // rad, uçuş yolu açısı (aşağı eksi)
	double RangeM = 0.0;
	double SimTime = 0.0;
	double BankDeg = 0.0;          // 0 = kaldırma yukarı, 180 = aşağı
	double AttitudeErrorDeg = 0.0; // ısı kalkanının uçuş yönünden sapması
	double DrogueTime = -1.0;      // açılmadan bu yana geçen süre (s), -1 = açılmadı
	double MainTime = -1.0;
	int32 GoodMains = 3;
	bool bDrogueTorn = false;

	// Sonuçlar
	double GLoad = 0.0;
	double HeatRate = 0.0;         // W/cm2
	double HeatLoad = 0.0;         // J/cm2
	double PeakG = 0.0;
	double PeakHeat = 0.0;
	double OverloadTime = 0.0;
	double BurnTime = 0.0;
	double SplashSpeed = 0.0;
	EA9ReentryFate Fate = EA9ReentryFate::Flying;

	// Girdi
	bool bAutoBank = true;
	double BankCommandDeg = 0.0;
	double EntryAngleDeg = -6.5;

	/** Giriş koşulundan (121.92 km, 11 030 m/s) geriye hesaplanıp StartAltitudeM'den başlatır. */
	void Reset(double StartAltitudeM);
	void Advance(double Seconds);
	void DeployDrogue();
	void DeployMains();

	/** Otomatik uçuşun istediği yatış (derece); rehber oku da bunu gösterir. */
	double AutoBankTarget() const;

	bool IsReefed() const { return MainTime >= 0.0 && MainTime < ReefSeconds; }
	/** 0..1 gerçek açılma oranları (görsel de bunu kullanır). */
	double DrogueFill() const { return DrogueTime < 0.0 ? 0.0 : FMath::Clamp(DrogueTime / 2.0, 0.0, 1.0); }
	double MainFill() const;
	double VerticalSpeed() const { return Speed * FMath::Sin(Gamma); }

	static double Density(double AltitudeM);

	static constexpr double EntryInterfaceM = 121920.0;
	static constexpr double DrogueAltitudeM = 7300.0;
	static constexpr double MainAltitudeM = 3260.0;
	static constexpr double ReefSeconds = 10.0;
	static constexpr double DrogueMaxSpeed = 220.0;
	static constexpr double MainMaxSpeed = 95.0;
	static constexpr double MaxG = 12.0;

private:
	double Pending = 0.0;
	void Step(double Dt);
};
