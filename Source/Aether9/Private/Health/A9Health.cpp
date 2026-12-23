// A9Health.cpp

#include "Health/A9Health.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Health, Log, All);

namespace
{
	constexpr float Month = 30.4f * 24.f;
	/** Üstel yaklaşma: Tau saat. */
	float Toward(float Now, float Goal, float Hours, float Tau) { return Goal + (Now - Goal) * FMath::Exp(-Hours / Tau); }
	double Hash01(int64 N) { const double X = FMath::Sin(static_cast<double>(N) * 12.9898 + 78.233) * 43758.5453; return X - FMath::FloorToDouble(X); }
}

const A9Health::FPlace& A9Health::Place(EA9Place P)
{
	static const FPlace T[] = {
		{ 1.f, 0.f, 0.f, 1000.f },              // Dünya: doğal fon sayılmaz
		{ 0.f, 0.30f, 0.53f, 1000.f },          // alçak yörünge: ISS kişisel dozimetreleri; manyetik alan fırtınanın çoğunu keser
		{ 0.f, 0.48f, 1.84f, 5.f },             // MSL/RAD, 2011-2012 yolculuğu
		{ 0.165f, 0.32f, 1.37f, 1.f },          // Chang'E 4 LND; giysi
		{ 0.165f, 0.32f, 1.37f, 2.f },          // ince duvarlı iniş aracı
		{ 0.165f, 0.16f, 0.70f, 100.f },        // basılmış regolit duvarın ardı: galaktik ışınlarda yarıya iniş TAHMİNDİR
		{ 0.378f, 0.21f, 0.64f, 18.f } };       // Curiosity RAD, Gale krateri; atmosferin kalınlığı
	return T[FMath::Min<int32>(static_cast<int32>(P), static_cast<int32>(EA9Place::Count) - 1)];
}

float A9Health::Storm1972(float G)
{
	// İki dayanak: yaklaşık 1 g/cm2 ardında 1300 mGy-Eq (NCRP 98), 10 g/cm2 ardında yaklaşık 100 mGy. Arası üstel; ötesi ikincil parçacıklar yüzünden daha yavaş azalır.
	if (G <= 10.f) { return 1300.f * FMath::Exp(-(FMath::Max(G, 1.f) - 1.f) / 3.51f); }
	return 100.f * FMath::Exp(-(G - 10.f) / 18.f);
}

namespace { A9Health::FStorm Forced; }
void A9Health::ForceStorm(double Start, float Size) { Forced = FStorm(); if (Size > 0.f) { Forced.Id = 9000001; Forced.Start = Start; Forced.Size = Size; } }
float A9Health::StormTotal(const FStorm& S, float G) { return S.Id < 0 ? 0.f : S.Size * Storm1972(G); }

A9Health::FStorm A9Health::StormAt(double Days)
{
	if (Forced.Id > 0 && Days < Forced.Start + StormHours / 24.0) { return Forced; }
	// 22. ve 23. çevrimde 7639 günde 169 olay kaydedildi: ortalama 45 günde bir. Çevrimin tepesi 2025 başı, uzunluğu 11 yıl alındı.
	constexpr double Slot = 24.0;
	const int64 First = static_cast<int64>(FMath::FloorToDouble(Days / Slot)) - 1;
	for (int64 k = First; k < First + 400; ++k)
	{
		const double At = (static_cast<double>(k) + Hash01(k * 3 + 1)) * Slot;
		if (At + StormHours / 24.0 < Days) { continue; }
		const double Phase = FMath::Cos(2.0 * UE_DOUBLE_PI * (At - 9131.0) / 4018.0);
		if (Hash01(k * 3 + 2) > Slot / 45.2 * (1.0 + 0.85 * Phase)) { continue; }
		// Büyüklük: log-normal; ortanca binde dört, yaklaşık 160 olaydan biri Ağustos 1972 kadar (tahmin).
		const double U = FMath::Clamp(Hash01(k * 3 + 3), 1.0e-4, 0.9999), V = Hash01(k * 7 + 5);
		const double N = FMath::Sqrt(-2.0 * FMath::Loge(U)) * FMath::Cos(2.0 * UE_DOUBLE_PI * V);
		FStorm S;
		S.Id = static_cast<int32>(k);
		S.Start = At;
		S.Size = static_cast<float>(FMath::Min(FMath::Exp(-5.5 + 2.2 * N), 2.0));
		return S;
	}
	return FStorm();
}

float A9Health::StormShare(float H)
{
	// Parlamadan yarım saat sonra ilk parçacıklar; dozun çoğu ilk 15 saatte.
	const float T = H - 0.5f;
	return T <= 0.f ? 0.f : 1.f - FMath::Exp(-T / 5.f) * (1.f + T / 5.f);
}

void A9Health::Init(FA9HealthRecord& H)
{
	while (H.Crew.Num() < People) { H.Crew.AddDefaulted(); }
	H.ExerciseHalfHours = FMath::Min<uint8>(H.ExerciseHalfHours, 5);
	H.SleepHours = FMath::Clamp<uint8>(H.SleepHours, 4, 9);
}

void A9Health::Live(FA9Body& B, EA9Place P, float Hours, float ExerciseH, float SleepH)
{
	if (Hours <= 0.f) { return; }
	const FPlace& L = Place(P);
	B.AbsorbedMGy += L.MGyDay * Hours / 24.f;
	B.EquivalentMSv += L.MSvDay * Hours / 24.f;
	const bool bHome = P == EA9Place::Earth;
	if (!bHome) { B.SpaceDays += Hours / 24.f; }
	// Egzersizin payı: istasyonda haftada yaklaşık 600 dakika (günde 1,4 saat) ağır direnç ve koşu; fazlası az şey ekler.
	const float Ex = 1.f - FMath::Exp(-FMath::Max(0.f, ExerciseH) / 0.8f);
	// Kısmi çekimin koruması bilinmiyor: yükün çekimle orantılı olduğu varsayılır.
	const float Unload = 1.f - L.Gravity;
	if (bHome)
	{
		B.Bone = Toward(B.Bone, 0.f, Hours, 9.f * Month / 0.693f);       // yarısı yaklaşık dokuz ayda döner
		B.Muscle = Toward(B.Muscle, 0.f, Hours, 45.f * 24.f);
		B.Fitness = Toward(B.Fitness, 0.f, Hours, 21.f * 24.f);
	}
	else
	{
		B.Bone = FMath::Min(60.f, B.Bone + 1.5f * Unload * (1.f - 0.75f * Ex) * Hours / Month);
		B.Muscle = Toward(B.Muscle, 30.f * Unload * (1.f - 0.65f * Ex), Hours, 60.f * 24.f);
		B.Fitness = Toward(B.Fitness, 31.f * Unload * (1.f - 0.55f * Ex), Hours, 20.f * 24.f);
	}
	B.Plasma = Toward(B.Plasma, 13.f * Unload, Hours, bHome ? 48.f : 24.f);
	// Uyku: ayrılan sürenin yaklaşık %75'i uykudur (8,5 saatte 6). Gereken 7 saat alınır; açık yavaş kapanır.
	const float Slept = FMath::Max(0.f, SleepH) * (bHome ? 0.88f : 0.75f);
	B.SleepDebt = FMath::Clamp(B.SleepDebt + (7.f - Slept) * Hours / 24.f - (B.SleepDebt > 0.f ? 0.12f * B.SleepDebt * Hours / 24.f : 0.f), 0.f, 40.f);
}

void A9Health::Belts(FA9Body& B) { B.AbsorbedMGy += 1.5f; B.EquivalentMSv += 1.5f; }      // Apollo görev ortalamaları 1,6-11,4 mGy; proton ve elektron için kalite katsayısı 1 alındı

void A9Health::Storm(FA9Body& B, const FStorm& S, float FromH, float ToH, float Shield)
{
	if (S.Id < 0 || ToH <= FromH) { return; }
	const float Dose = S.Size * Storm1972(Shield) * (StormShare(ToH) - StormShare(FromH));
	B.StormMGyEq += Dose;
	B.LastStormMGyEq += Dose;
}

float A9Health::WorkRate(const FA9Body& B) { return FMath::Clamp(1.f - B.SleepDebt * 0.007f - B.Fitness * 0.004f, 0.6f, 1.f); }
bool A9Health::FaintRisk(const FA9Body& B) { return B.Plasma > 8.f; }

const TCHAR* A9Health::Advice(const FA9Body& B, float ExerciseH, float SleepH)
{
	if (B.LastStormMGyEq > StormLimitMSv) { return TEXT("Above the limit for one storm. Blood tests now, no work outside"); }
	if (B.EquivalentMSv > CareerMSv) { return TEXT("Career radiation limit reached. No new flights"); }
	if (B.SleepDebt > 15.f) { return TEXT("Tired. Reactions are slower. Plan more sleep"); }
	if (ExerciseH < 1.f && B.SpaceDays > 5.f) { return TEXT("Bones and muscles need load. Plan at least one and a half hours a day"); }
	if (B.EquivalentMSv > CareerMSv * 0.5f) { return TEXT("Half of the career radiation limit is used"); }
	if (SleepH < 7.f) { return TEXT("Short nights add up. Nobody gets used to them"); }
	return TEXT("Fit for duty");
}

bool A9Health::SelfTest(FString& Out)
{
	auto Trip = [](EA9Place P, float Days, float Ex, float Sleep) { FA9Body B; for (float D = 0.f; D < Days; D += 0.5f) { Live(B, P, 12.f, Ex, Sleep); } return B; };
	const FA9Body Lazy = Trip(EA9Place::DeepSpace, 182.f, 0.f, 8.5f), Fit = Trip(EA9Place::DeepSpace, 182.f, 2.f, 8.5f), Moon = Trip(EA9Place::MoonBase, 182.f, 2.f, 8.5f);
	bool bOk = Lazy.Bone > 8.f && Lazy.Bone < 10.f && Fit.Bone > 1.f && Fit.Bone < 4.f && Moon.Bone < Fit.Bone;       // altı ayda %9; istasyonun ağır direnç aletiyle birkaç puan
	bOk &= Lazy.Fitness > 27.f && Fit.Fitness < 18.f && Lazy.Muscle > 25.f && Fit.Muscle < 14.f;
	bOk &= FMath::Abs(Fit.EquivalentMSv - 335.f) < 5.f && FMath::Abs(Fit.AbsorbedMGy - 87.f) < 3.f && Moon.EquivalentMSv < Fit.EquivalentMSv * 0.5f;
	// adım boyu sonucu değiştirmez
	FA9Body One, Many; Live(One, EA9Place::DeepSpace, 2400.f, 1.f, 9.f); for (int32 i = 0; i < 4800; ++i) { Live(Many, EA9Place::DeepSpace, 0.5f, 1.f, 9.f); }
	bOk &= FMath::Abs(One.Bone - Many.Bone) < 0.05f && FMath::Abs(One.Muscle - Many.Muscle) < 0.05f && FMath::Abs(One.EquivalentMSv - Many.EquivalentMSv) < 0.2f;
	// plazma iki günde yerleşir, Dünya'da bir haftada döner
	FA9Body Pl; Live(Pl, EA9Place::DeepSpace, 72.f, 1.f, 8.f); const bool bFaint = FaintRisk(Pl); Live(Pl, EA9Place::Earth, 168.f, 1.f, 8.f);
	bOk &= bFaint && !FaintRisk(Pl);
	// kısa uyku iş hızını düşürür
	const FA9Body Short = Trip(EA9Place::MoonBase, 20.f, 1.5f, 5.f), Long = Trip(EA9Place::MoonBase, 20.f, 1.5f, 9.f);
	bOk &= WorkRate(Short) < WorkRate(Long) - 0.1f && Long.SleepDebt < 8.f;
	// fırtına: dayanaklar, sığınak, birleşebilirlik
	FStorm Big; Big.Id = 1; Big.Size = 1.f;
	auto Hit = [&Big](float G) { FA9Body B; for (int32 h = 0; h < 48; ++h) { Storm(B, Big, static_cast<float>(h), h + 1.f, G); } return B.StormMGyEq; };
	const float Out0 = Hit(1.f), Ten = Hit(10.f), Base = Hit(Place(EA9Place::MoonBase).Shield);
	bOk &= FMath::Abs(Out0 - 1300.f) < 10.f && FMath::Abs(Ten - 100.f) < 3.f && Base < 5.f && Out0 > StormLimitMSv && Ten < StormLimitMSv;
	bOk &= StormShare(0.4f) == 0.f && StormShare(15.f) > 0.75f && StormShare(48.f) > 0.99f;
	// takvim: 20 yılda olay sayısı ve büyüklük makul; aynı gün aynı olay
	int32 N = 0, Large = 0; double T = 9131.0 - 3650.0; const double End = T + 7639.0; FStorm Was;
	while (T < End && N < 2000) { const FStorm S = StormAt(T); if (S.Id < 0) { break; } if (S.Id != Was.Id) { ++N; Large += S.Size > 0.2f ? 1 : 0; Was = S; } T = S.Start + StormHours / 24.0 + 0.01; }
	bOk &= N > 110 && N < 230 && Large < 16 && StormAt(10700.0).Id == StormAt(10700.0).Id;
	Out = FString::Printf(TEXT("6 ay: kemik %.1f / %.1f, kas %.0f / %.0f, kondisyon %.0f / %.0f, %.0f mSv %.0f mGy | fırtına %.0f, %.0f, %.1f mGy-Eq | 21 yılda %d olay, %d büyük"),
		Lazy.Bone, Fit.Bone, Lazy.Muscle, Fit.Muscle, Lazy.Fitness, Fit.Fitness, Fit.EquivalentMSv, Fit.AbsorbedMGy, Out0, Ten, Base, N, Large);
	if (!bOk) { UE_LOG(LogA9Health, Warning, TEXT("[A9] SAĞLIK sınaması kaldı: %s | uyku %.2f %.2f açık %.1f"), *Out, WorkRate(Short), WorkRate(Long), Long.SleepDebt); }
	return bOk;
}
