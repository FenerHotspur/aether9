// A9HapticCore.h : dokunma motorunun hesabı (sahip, 28 Aralık 2026 22:20). Motordan bağımsız, yalnız <cmath>; sınama: Tools/a9_titresim_test.cpp.
// Yol: aracın fiziği -> FTelemetry (gerçek birimler) -> FMixer (profil, öncelik, soğuma) -> FOut (iki motor, iki tetik). Burada kumanda tanınmaz, fizik hesaplanmaz.
// İlkeler: (1) Fizikte karşılığı olmayan titreşim yoktur. (2) Değişmeyen motor titreşimi alışılınca söner, değişince geri gelir; elde sürekli vızıltı kalmaz.
//          (3) Bir olay gelince arkadaki sürekli titreşim kısılır. (4) Boşlukta ve teker havadayken yol yoktur.
// Sınır: iki gövde motoru sağ ve sol diye değil, ağır ve hafif diye ayrılır (Xbox ve DualSense'in uyumlu kipinde böyledir). Çarpmanın yönü bu yüzden motorla anlatılamaz.
#pragma once
#include <cmath>
#include <cstdint>
#include <initializer_list>

namespace A9Haptic
{
	enum EMachine : int { Car, Bicycle, Truck, Trailer, Crane, Helicopter, Aircraft, Spacecraft, Rover, Mars, Motorcycle, MachineCount };
	inline float Clamp(float X, float A, float B) { return X < A ? A : X > B ? B : X; }
	inline float Smooth(float A, float B, float X) { const float T = Clamp((X - A) / (B - A), 0.f, 1.f); return T * T * (3.f - 2.f * T); }
	inline float Ease(float Now, float Want, float Dt, float Rate) { return Now + (Want - Now) * (1.f - std::exp(-Dt * Rate)); }

	struct FTelemetry
	{
		float Rpm = 0.f, Torque = 0.f;            // devir/dk; motorun verdiği tork payı (0-1)
		float Gas = 0.f, Brake = 0.f;             // oyuncunun bastığı (0-1)
		float Speed = 0.f;                        // m/s
		float Rough = 0.f;                        // gövdeye gelen düşey sarsıntı, m/s2 (etkin değer)
		float Texture = 0.f;                      // lastiğin altındaki ince pürüz, m/s2
		float Jolt = 0.f;                         // bu karede en hızlı sıkışan yayın hızı, m/s
		float Spin = 0.f, Skid = 0.f;             // çekişte ve frende lastiğin tuttuğundan ne kadar fazlası istendi (0: tutuyor)
		float Impact = 0.f;                       // çarpmada bir anda yitirilen hız, m/s
		float Strain = 0.f;                       // taşıyıcı parçanın ya da halatın yükü, sınırına göre (1 = sınır)
		float Flow = 0.f;                         // hidrolik: basınç x akış (0-1)
		float Air = 1.f;                          // havalı frende basınç (0-1); havası olmayan araçta 1
		float Heat = 0.f;                         // motor suyu, çalışma sıcaklığından kaynamaya (0-1)
		float Thrust = 0.f;                       // roket, rotor: itki payı (0-1)
		float Blade = 0.f;                        // pal geçişi, Hz
		int Gear = 0; bool bShift = false;        // vites değişirken true
		bool bGround = true;                      // en az bir teker yerde
	};

	struct FProfile
	{
		float Engine = 0.f, EngineOrder = 1.f, Road = 0.f, RoadHeavy = 0.3f, RoadFull = 4.f, Bump = 0.f, BumpFrom = 0.35f, BumpFull = 2.2f, Shift = 0.f;
		float Spin = 0.f, Skid = 0.f, SkidHz = 7.f, Impact = 1.f, Strain = 0.f, StrainFrom = 0.7f, Flow = 0.f, Thrust = 0.f, Blade = 0.f, Most = 0.45f;
		float BrakeBase = 0.f, BrakeGain = 0.f, BrakeLag = 0.f, BrakeFrom = 2.f, GasBase = 0.f, GasGain = 0.f, GasFrom = 1.f;      // tetikler: 0-8 sertlik, başladığı yer 0-9
	};

	struct FGains { float Master = 1.f, Engine = 1.f, Road = 1.f, Trigger = 1.f; };
	enum ETrigger : uint8_t { Free, Resist, Shake };
	struct FTrigger { uint8_t Mode = Free, From = 0, Level = 0, Hz = 0; bool operator==(const FTrigger& O) const { return Mode == O.Mode && From == O.From && Level == O.Level && Hz == O.Hz; } };
	struct FOut { float Heavy = 0.f, Light = 0.f; FTrigger L, R; };

	/** Tek vuruş. Öncelik: 0 dokunma, 1 yol ve vites, 2 çarpma. */
	struct FEvent { float Strength = 0.f, Left = 0.f, Long = 1.f; bool bHeavy = true; int Rank = 0; };

	class FMixer
	{
	public:
		void Strike(float Strength, float Seconds, bool bHeavy, int Rank = 0)
		{
			if (Strength <= 0.01f) { return; } FEvent* To = nullptr;
			for (FEvent& E : Events) { if (E.Left <= 0.f) { To = &E; break; } }
			if (!To) { for (FEvent& E : Events) { if (E.Rank <= Rank && (!To || E.Strength * E.Left < To->Strength * To->Left)) { To = &E; } } }
			if (To) { To->Strength = Clamp(Strength, 0.f, 1.f); To->Left = To->Long = Seconds > 0.03f ? Seconds : 0.03f; To->bHeavy = bHeavy; To->Rank = Rank; }
		}
		/** Eski çağrıların sürekli titreşimi (0-1): aynı karıştırıcıdan geçer. */
		void Hum(float Level) { HumWant = Clamp(Level, 0.f, 1.f); }
		void Clear() { for (FEvent& E : Events) { E = FEvent(); } HumNow = HumWant = Fresh = HoldBrake = 0.f; bWasSkid = false; bFed = false; }

		/** T boşsa araç yoktur: yalnız vuruşlar ve eski sürekli titreşim. */
		FOut Step(float Dt, const FTelemetry* T, const FProfile& P, const FGains& G)
		{
			Clock += Dt; FOut Out; float H2 = 0.f, L2 = 0.f; auto Add = [&](float H, float L) { H2 += H * H; L2 += L * L; };
			if (T)
			{
				if (!bFed) { bFed = true; WasGear = T->Gear; WasRpm = T->Rpm; WasTorque = T->Torque; Fresh = 1.f; }
				for (float* C : { &BumpIn, &SkidIn, &HitIn }) { *C = *C > Dt ? *C - Dt : 0.f; }
				// ---- motor: devir ve yük değişirken duyulur, sabit gidişte söner
				const float Change = std::fabs(T->Rpm - WasRpm) / 260.f + std::fabs(T->Torque - WasTorque) * 2.2f; WasRpm = Ease(WasRpm, T->Rpm, Dt, 1.6f); WasTorque = Ease(WasTorque, T->Torque, Dt, 1.6f);
				Fresh = Clamp(Change, 0.f, 1.f) > Fresh ? Ease(Fresh, Clamp(Change, 0.f, 1.f), Dt, 12.f) : Ease(Fresh, 0.f, Dt, 0.7f);
				if (T->Rpm > 60.f)
				{
					const float Hz = T->Rpm / 60.f * P.EngineOrder, Beat = Hz < 16.f ? 0.45f * (1.f - Smooth(11.f, 16.f, Hz)) * std::sin(6.2831853f * Turn) : 0.f; Turn += Hz * Dt; Turn -= std::floor(Turn);
					const float Sick = Smooth(0.80f, 1.f, T->Heat) * (std::sin(Clock * 23.f) * std::sin(Clock * 7.3f) > 0.35f ? -0.8f : 0.15f);      // kaynayan motor tekler: düzensiz düşüş
					const float A = P.Engine * G.Engine * (0.22f + 0.78f * T->Torque) * (0.30f + 0.70f * Fresh) * (1.f + Beat + Sick); Add(A, 0.35f * A);
				}
				// ---- yol: yalnız teker yerdeyken
				if (T->bGround)
				{
					const float R = P.Road * G.Road * (1.f - std::exp(-(T->Rough + T->Texture) / P.RoadFull)); Add(P.RoadHeavy * R, R);
					if (T->Jolt > P.BumpFrom && BumpIn <= 0.f) { const float K = Clamp((T->Jolt - P.BumpFrom) / (P.BumpFull - P.BumpFrom), 0.f, 1.f); Strike(P.Bump * G.Road * (0.18f + 0.82f * K), 0.06f + 0.10f * K, K > 0.25f, 1); BumpIn = 0.09f; }
					const float Sp = Smooth(0.04f, 0.6f, T->Spin), Sk = Smooth(0.04f, 0.6f, T->Skid);
					if (Sp > 0.f) { const float A = P.Spin * Sp * (0.65f + 0.35f * std::sin(Clock * 69.f)); Add(0.2f * A, A); }
					if (Sk > 0.f) { const float A = P.Skid * Sk * (0.6f + 0.4f * std::sin(Clock * 6.2831853f * P.SkidHz)); Add(0.55f * A, A); }
					if (T->Skid > 0.08f && !bWasSkid && SkidIn <= 0.f) { Strike(0.6f * P.Skid, 0.07f, false, 1); SkidIn = 0.5f; }
					bWasSkid = T->Skid > 0.04f;
				}
				if (T->Gear != WasGear) { if (T->Rpm > 60.f) { Strike(P.Shift * (0.45f + 0.55f * WasTorque), 0.07f, true, 1); } WasGear = T->Gear; }
				if (T->Impact > 0.25f && HitIn <= 0.f) { const float K = Clamp(T->Impact / 6.f, 0.f, 1.f); Strike(P.Impact * (0.25f + 0.75f * std::sqrt(K)), 0.10f + 0.22f * K, true, 2); HitIn = 0.15f; }
				// ---- yük, hidrolik, itki, pal
				{ const float A = P.Strain * Smooth(P.StrainFrom, 1.05f, T->Strain) * (0.75f + 0.25f * std::sin(Clock * 19.f)); Add(A, 0.25f * A); }
				{ const float A = P.Flow * T->Flow; Add(0.35f * A, A); }
				{ const float A = P.Thrust * T->Thrust; Add(A, 0.6f * A); }
				if (P.Blade > 0.f && T->Blade > 0.5f) { const float A = P.Blade * (0.35f + 0.65f * T->Strain); BladeAt += T->Blade * Dt; BladeAt -= std::floor(BladeAt); Add(A * (BladeAt < 0.35f ? 1.f : 0.25f), 0.2f * A); }
				// ---- tetikler: elin ittiği şeyin karşı koyması
				HoldBrake = P.BrakeLag > 0.f ? Ease(HoldBrake, T->Brake, Dt, 1.f / P.BrakeLag) : T->Brake;
				if (G.Trigger > 0.f)
				{
					auto Level = [&](float X) { const int N = static_cast<int>(X * G.Trigger + 0.5f); return static_cast<uint8_t>(N < 0 ? 0 : N > 8 ? 8 : N); };
					const float Back = P.BrakeBase + P.BrakeGain * HoldBrake; FTrigger L, R;
					if (T->bGround && T->Skid > 0.10f && P.BrakeBase > 0.f) { L = { Shake, static_cast<uint8_t>(P.BrakeFrom), Level(4.f), static_cast<uint8_t>(P.SkidHz * 2.f) }; }
					else if (Back > 0.f) { L = { Resist, static_cast<uint8_t>(P.BrakeFrom), Level(Back * (0.25f + 0.75f * Smooth(0.2f, 0.5f, T->Air))), 0 }; }
					const float Push = T->bShift ? 0.f : P.GasBase + P.GasGain * T->Torque;
					if (T->bGround && T->Spin > 0.12f && P.GasBase > 0.f) { R = { Shake, static_cast<uint8_t>(P.GasFrom), Level(3.f), 24 }; } else if (Push > 0.f) { R = { Resist, static_cast<uint8_t>(P.GasFrom), Level(Push), 0 }; }
					for (FTrigger* X : { &L, &R }) { if (X->Level == 0) { *X = FTrigger(); } }
					Settle(L, KeepL, WaitL, SinceL, Dt); Settle(R, KeepR, WaitR, SinceR, Dt); Out.L = KeepL; Out.R = KeepR;
				}
				else { KeepL = KeepR = FTrigger(); }
			}
			else { bFed = false; KeepL = KeepR = WaitL = WaitR = FTrigger(); HoldBrake = 0.f; }
			HumNow = Ease(HumNow, HumWant, Dt, HumWant > HumNow ? 14.f : 9.f); if (HumNow > 0.03f) { Add(0.42f * (HumNow > 0.22f ? HumNow - 0.22f : 0.f), 0.03f + 0.34f * HumNow); }

			// ---- toplama: sürekli olanlar karekökle toplanır ve tavanı vardır; vuruş gelince kısılır
			float Eh = 0.f, El = 0.f;
			for (FEvent& E : Events) { if (E.Left <= 0.f) { continue; } const float X = 1.6f * E.Left / E.Long, A = E.Strength * (X < 1.f ? X : 1.f); if (E.bHeavy) { Eh = A > Eh ? A : Eh; El = 0.45f * A > El ? 0.45f * A : El; } else { El = A > El ? A : El; } E.Left -= Dt; }
			const float Duck = 1.f - 0.65f * Clamp((Eh > El ? Eh : El) * 1.6f, 0.f, 1.f), Top = T ? P.Most : 0.45f; auto Lid = [Top](float X) { return Top * (1.f - std::exp(-X / Top)); };
			const float Ch = Lid(std::sqrt(H2)) * Duck, Cl = Lid(std::sqrt(L2)) * Duck;
			auto End = [&G](float X) { X = Clamp(X * G.Master, 0.f, 1.f); return X < 0.03f ? 0.f : X; };      // motorun dönmediği kadar küçük değer yollanmaz
			Out.Heavy = End(Eh > Ch ? Eh : Ch); Out.Light = End(El > Cl ? El : Cl);
			return Out;
		}
		float GetFresh() const { return Fresh; }

	private:
		/** Tetiğin ayarı titremesin: yeni değer 60 ms aynı kalırsa geçer. */
		static void Settle(const FTrigger& Want, FTrigger& Keep, FTrigger& Wait, float& Since, float Dt) { if (Want == Keep) { Wait = Want; Since = 0.f; return; } if (!(Want == Wait)) { Wait = Want; Since = 0.f; } Since += Dt; if (Since > 0.06f) { Keep = Want; Since = 0.f; } }
		FEvent Events[8];
		FTrigger KeepL, KeepR, WaitL, WaitR; float SinceL = 0.f, SinceR = 0.f;
		float Clock = 0.f, Turn = 0.f, BladeAt = 0.f, Fresh = 0.f, WasRpm = 0.f, WasTorque = 0.f, HoldBrake = 0.f, HumNow = 0.f, HumWant = 0.f, BumpIn = 0.f, SkidIn = 0.f, HitIn = 0.f; int WasGear = 0; bool bWasSkid = false, bFed = false;
	};

	/** DualSense tetik bloğu, 11 bayt. Düzen: Microsoft GameInput'un yayımladığı DualSense yardımcısı (kapalı 0x05, direnç 0x21, titreşim 0x26; on bölge, bölge başına üç bit). */
	inline void Encode(const FTrigger& T, uint8_t* B)
	{
		for (int i = 0; i < 11; ++i) { B[i] = 0; }
		if (T.Mode == Free || T.Level == 0) { B[0] = 0x05; return; }
		uint32_t Force = 0; uint16_t Zones = 0; const int From = T.From > 9 ? 9 : T.From, Level = (T.Level > 8 ? 8 : T.Level) - 1;
		for (int i = From; i < 10; ++i) { Zones = static_cast<uint16_t>(Zones | (1u << i)); Force |= static_cast<uint32_t>(Level) << (3 * i); }
		B[0] = T.Mode == Shake ? 0x26 : 0x21; B[1] = static_cast<uint8_t>(Zones & 0xFF); B[2] = static_cast<uint8_t>(Zones >> 8);
		for (int i = 0; i < 4; ++i) { B[3 + i] = static_cast<uint8_t>((Force >> (8 * i)) & 0xFF); }
		if (T.Mode == Shake) { B[9] = T.Hz; }
	}
}
