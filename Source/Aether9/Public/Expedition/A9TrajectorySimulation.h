// A9TrajectorySimulation.h
// Seferin yörünge benzetimi: fırlatma, Dünya yörüngesi, Ay'a gidiş, Ay yörüngesine giriş, Ay'dan kalkış ve eve dönüş.
// Düzlemsel, Dünya merkezli eylemsiz çerçeve; Dünya ve Ay'ın kütle çekimi birlikte (kısıtlı üç cisim), RK4 ve uzaklığa göre adım.
// Görselden bağımsızdır ve motor dışında da derlenir (Tools/sefer_testi). SI birimleri.

#pragma once

#include "CoreMinimal.h"

struct FA9Vec2
{
	double X = 0.0, Y = 0.0;
	FA9Vec2() {}
	FA9Vec2(double InX, double InY) : X(InX), Y(InY) {}
	FA9Vec2 operator+(const FA9Vec2& B) const { return FA9Vec2(X + B.X, Y + B.Y); }
	FA9Vec2 operator-(const FA9Vec2& B) const { return FA9Vec2(X - B.X, Y - B.Y); }
	FA9Vec2 operator*(double K) const { return FA9Vec2(X * K, Y * K); }
	double Dot(const FA9Vec2& B) const { return X * B.X + Y * B.Y; }
	double Cross(const FA9Vec2& B) const { return X * B.Y - Y * B.X; }
	double Len() const;
	FA9Vec2 Unit() const;
	/** 90 derece saat yönü tersine. */
	FA9Vec2 Perp() const { return FA9Vec2(-Y, X); }
};

/** Bir gök cismine göre yörünge öğeleri (iki cisim). */
struct FA9Orbit
{
	double AltitudeM = 0.0, Speed = 0.0, VerticalSpeed = 0.0, HorizontalSpeed = 0.0;
	double ApoapsisM = 0.0;   // yüzeyden; kaçışta -1
	double PeriapsisM = 0.0;
	double PeriodS = 0.0;
	double Eccentricity = 0.0;
	bool bClosed = false;
};

/** İleri tahminin sonucu. */
struct FA9Prediction
{
	double PeriluneM = -1.0;        // Ay yüzeyinden en yakın geçiş; -1 = Ay'a varmıyor
	double PeriluneTime = 0.0;      // s, şimdiden
	double EntryAngleDeg = 0.0;     // 122 km'de uçuş yolu açısı (negatif = aşağı); 0 = atmosfere girmiyor
	double PerigeeM = 0.0;
	double EntryTime = 0.0;
};

struct AETHER9_API FA9TrajectorySimulation
{
	static constexpr double EarthMu = 3.986004e14;
	static constexpr double MoonMu = 4.902800e12;
	static constexpr double EarthR = 6.371e6;
	static constexpr double MoonR = 1.7374e6;
	static constexpr double MoonDistance = 3.844e8;
	static constexpr double MoonRate = 2.6617e-6;   // rad/s
	static constexpr double G0 = 9.80665;
	static constexpr double EntryInterfaceM = 121920.0;
	static constexpr double ParkingM = 185000.0;
	static constexpr double LunarOrbitM = 110000.0;

	struct FStage { double DryKg, PropKg, ThrustSL, ThrustVac, Isp; };
	static const FStage Launch[3];
	static constexpr double PayloadKg = 45700.0;       // komuta gemisi + iniş aracı
	static constexpr double CruiseEngineN = 91200.0;
	static constexpr double CruiseIsp = 314.0;
	static constexpr double CruisePropKg = 18400.0;
	static constexpr double LanderKg = 15100.0;        // iniş aracı (yörüngede ayrılır)

	// ---- durum ----
	double Time = 0.0;          // s
	FA9Vec2 P, V;
	double MoonAngle0 = 0.0;
	double Mass = 0.0, Prop = 0.0;
	double ShipProp = CruisePropKg;   // roket üstündeyken komuta gemisinin deposu
	int32 Stage = 0;            // 0-2 roket, 3 komuta gemisi
	double Throttle = 0.0;      // 0 ya da 1
	/** İtki yönü: yerel yataydan (doğuya) yukarı açı, rad. Seyirde: hız yönünden sapma. */
	double Pitch = 1.5707963;
	bool bPitchFromVelocity = false;
	/** Ay yörüngesine giriş: Pitch, Ay'ın yerel yatayından yukarı; itki harekete karşı. */
	bool bMoonRetro = false;
	double GLoad = 0.0, DynamicQ = 0.0, MaxQ = 0.0;
	bool bImpact = false;
	int32 ImpactBody = 0;       // 1 Dünya, 2 Ay

	void ResetOnPad();
	void SetCruise(double PropKg, bool bWithLander);
	/** Gerçek süre ilerletir; adımı kendi seçer. */
	void Advance(double Dt);
	/** Kademe ayrılır; sonraki kademe hazır. */
	bool DropStage();
	double ThrustNow() const;
	double Accel() const { return Mass > 1.0 ? ThrustNow() * Throttle / Mass : 0.0; }

	FA9Vec2 MoonPos(double T) const;
	FA9Vec2 MoonVel(double T) const;
	FA9Orbit EarthOrbit() const;
	FA9Orbit MoonOrbit() const;
	double EarthAltitude() const { return P.Len() - EarthR; }
	double MoonAltitude() const { return (P - MoonPos(Time)).Len() - MoonR; }
	double MoonRange() const { return (P - MoonPos(Time)).Len(); }

	/** Fırlatma kılavuzu: yataydan yukarı itki açısı (rad). */
	double LaunchGuidance() const;
	/** Ay yörüngesine giriş kılavuzu: 110 km'de yatay uçuşa indirir (rad). */
	double InsertionGuidance() const;
	/** Hız ekle (küçük düzeltme yanmaları), m/s; yakıtı da düşer. */
	void Impulse(const FA9Vec2& Dir, double Dv);

	FA9Prediction PredictMoon(double MaxS = 4.6e5) const;
	FA9Prediction PredictEarth(double MaxS = 4.6e5) const;

	/** Ay'ın yerini, şimdi başlayan anma yanması 110 km'den geçecek biçimde ayarlar (fırlatma penceresi seçimi). */
	bool AimMoon(double TargetPeriluneM);
	/** Ay yörüngesinde: eve dönüş yanmasının başlayacağı ana kadar geçecek süre (s) ve anma hız artışı. */
	bool PlanReturn(double TargetEntryDeg, double& OutWaitS, double& OutDv) const;
	/** Ay çevresinde dairesel yörüngeye koyar (kayıttan devam ve kontrol noktaları). */
	void PlaceInLunarOrbit(double AltitudeM, double PhaseRad);
	/** Dünya çevresinde park yörüngesine koyar. */
	void PlaceInParkingOrbit(double AltitudeM = ParkingM);
	/** Bulunduğu yörüngeyi yeni yükseklikte daireye çevirir (kademe ve yakıt aynı kalır). */
	void RaiseOrbit(double AltitudeM);

	static double Density(double AltM);

private:
	FA9Vec2 Gravity(const FA9Vec2& Pos, double T) const;
	void Step(double H);
	double PickStep() const;
	static void Coast(FA9TrajectorySimulation& S, double H);
};

/** Ay yüzeyinden kalkış ve kenetlenme (Ay merkezli yerel düzlem). */
struct AETHER9_API FA9AscentSimulation
{
	static constexpr double ThrustN = 15600.0;
	static constexpr double Isp = 311.0;
	static constexpr double DryKg = 2200.0;
	static constexpr double FullPropKg = 2370.0;
	static constexpr double TargetAltM = 17000.0;
	static constexpr double TargetSpeed = 1687.0;

	double Time = 0.0, AltitudeM = 0.0, VerticalSpeed = 0.0, HorizontalSpeed = 0.0, DownrangeM = 0.0;
	double Prop = FullPropKg;
	double Pitch = 1.5707963;   // yataydan yukarı
	double Throttle = 0.0;
	bool bCrashed = false;

	void Reset() { *this = FA9AscentSimulation(); }
	void Advance(double Dt);
	double Guidance() const;
	bool IsInOrbit() const;
	double PeriluneM() const;
	double ApoluneM() const;
};

struct AETHER9_API FA9DockingSimulation
{
	// Hedefin (komuta gemisi) yerel çerçevesi, m: X ileri (aramızdaki eksen), Y sağ, Z yukarı. Değerler hedefe göre konumdur.
	double X = -420.0, Y = 26.0, Z = -14.0;
	double VX = 1.1, VY = 0.0, VZ = 0.0;
	double PropKg = 280.0;
	bool bDocked = false, bCollision = false;
	double ContactSpeed = 0.0, ContactOffset = 0.0;

	/** Girdi -1..1: ileri, sağ, yukarı. */
	void Advance(double Dt, double Fwd, double Right, double Up);
	void AutoInput(double& Fwd, double& Right, double& Up) const;
	double Range() const { return X < 0.0 ? -X : 0.0; }
	static constexpr double MaxContactSpeed = 0.45;
	static constexpr double MaxOffset = 0.45;
};
