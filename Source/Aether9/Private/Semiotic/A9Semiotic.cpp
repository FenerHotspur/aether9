// A9Semiotic.cpp

#include "Semiotic/A9Semiotic.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/PackageName.h"
#include "Sound/SoundBase.h"

namespace
{
	struct FA9StateRow { EA9State State; FColor Color; const TCHAR* Mark; const TCHAR* Name; };
	// Kokpit ekranının ilk günkü renkleri korunur; öteki ekranlar buna uyar.
	// Fonksiyon içinde: öteki dosyaların genel sabitleri açılışta buradan okur, sıra sorunu olmaz.
	const FA9StateRow (&StateTable())[6]
	{
		static const FA9StateRow Rows[6] = {
		{ EA9State::Off,      FColor(120, 120, 114), TEXT(""),    TEXT("OFF") },
		{ EA9State::Neutral,  FColor(225, 221, 206), TEXT(""),    TEXT("SYSTEM") },
		{ EA9State::Info,     FColor(112, 178, 255), TEXT(""),    TEXT("INFORMATION") },
		{ EA9State::Normal,   FColor(110, 255, 140), TEXT(""),    TEXT("NORMAL") },
		{ EA9State::Caution,  FColor(255, 170, 40),  TEXT("!"),   TEXT("CAUTION") },
		{ EA9State::Critical, FColor(255, 74, 50),   TEXT("!!!"), TEXT("WARNING") } };
		return Rows;
	}
	struct FA9ToneRow { EA9Tone Tone; const TCHAR* Path; };
	const FA9ToneRow ToneRows[] = {
		{ EA9Tone::Warning, TEXT("/Game/_Project/Audio/A9/SW_A9_MasterAlarm") },
		{ EA9Tone::Caution, TEXT("/Game/_Project/Audio/A9/SW_A9_UyariTonu") },
		{ EA9Tone::Done,    TEXT("/Game/_Project/Audio/A9/SW_A9_BasariTonu") },
		{ EA9Tone::Refused, TEXT("/Game/_Project/Audio/A9/SW_A9_Olmaz") },
		{ EA9Tone::Radio,   TEXT("/Game/_Project/Audio/A9/SW_A9_QuindarAc") },
		{ EA9Tone::Click,   TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik") } };
	float Luma(const FColor& C) { const FLinearColor L = FLinearColor::FromSRGBColor(C); return 0.2126f * L.R + 0.7152f * L.G + 0.0722f * L.B; }
}

FColor A9Semiotic::Color(EA9State S) { return StateTable()[static_cast<int32>(S)].Color; }
FLinearColor A9Semiotic::Linear(EA9State S, float Alpha) { FLinearColor L = FLinearColor::FromSRGBColor(Color(S)); L.A = Alpha; return L; }
const TCHAR* A9Semiotic::Mark(EA9State S) { return StateTable()[static_cast<int32>(S)].Mark; }
FString A9Semiotic::Say(EA9State S, const FString& Text) { const TCHAR* M = Mark(S); return Text.IsEmpty() || !*M ? Text : FString::Printf(TEXT("%s %s"), M, *Text); }
const TCHAR* A9Semiotic::Name(EA9State S) { return StateTable()[static_cast<int32>(S)].Name; }

const TCHAR* A9Semiotic::Name(EA9Control C)
{
	switch (C)
	{
	case EA9Control::Active: return TEXT("ON");
	case EA9Control::Inactive: return TEXT("OFF");
	case EA9Control::Locked: return TEXT("LOCKED");
	case EA9Control::Damaged: return TEXT("BROKEN");
	default: return TEXT("NOT AVAILABLE");
	}
}

EA9State A9Semiotic::State(EA9Control C)
{
	switch (C)
	{
	case EA9Control::Active: return EA9State::Normal;
	case EA9Control::Inactive: return EA9State::Neutral;
	case EA9Control::Locked: return EA9State::Caution;
	case EA9Control::Damaged: return EA9State::Critical;
	default: return EA9State::Off;
	}
}

TArray<FVector2D> A9Semiotic::Shape(EA9State S)
{
	auto Poly = [](int32 N, double Start, double R) { TArray<FVector2D> P; for (int32 i = 0; i <= N; ++i) { const double A = FMath::DegreesToRadians(Start + 360.0 * i / N); P.Add(FVector2D(FMath::Cos(A), FMath::Sin(A)) * R); } return P; };
	switch (S)
	{
	case EA9State::Critical: return Poly(8, 22.5, 1.0);          // sekizgen: dur
	case EA9State::Caution:  return Poly(3, -90.0, 1.1);         // üçgen: dikkat
	case EA9State::Normal:   return Poly(24, 0.0, 0.85);         // daire: çalışıyor
	case EA9State::Info:     return Poly(4, -90.0, 1.0);         // eşkenar dörtgen: yol işareti
	case EA9State::Neutral:  return Poly(4, 45.0, 1.05);         // kare: kimlik
	default: return { FVector2D(-0.9, 0), FVector2D(0.9, 0) };   // çizgi: yok
	}
}

const TCHAR* A9Semiotic::TonePath(EA9Tone T) { return ToneRows[static_cast<int32>(T)].Path; }

void A9Semiotic::Play(const UObject* Context, EA9Tone T, float Volume)
{
	const FString P = FString::Printf(TEXT("%s.%s"), TonePath(T), *FPackageName::GetShortName(TonePath(T)));
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *P, nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(Context, S, Volume); }
}

bool A9Semiotic::SelfTest(FString& Out)
{
	const FA9StateRow (&StateRows)[6] = StateTable();
	bool bOk = true;
	TSet<int32> Corners;
	for (int32 i = 0; i < UE_ARRAY_COUNT(StateRows); ++i)
	{
		bOk &= static_cast<int32>(StateRows[i].State) == i;
		const TArray<FVector2D> P = Shape(StateRows[i].State);
		Corners.Add(P.Num() * 100 + FMath::RoundToInt((P[0].Y + 2.0) * 10.0));
		for (int32 k = 0; k < i; ++k)
		{
			const FColor A = StateRows[i].Color, B = StateRows[k].Color;
			bOk &= FMath::Abs(A.R - B.R) + FMath::Abs(A.G - B.G) + FMath::Abs(A.B - B.B) > 90;
		}
	}
	bOk &= Corners.Num() == UE_ARRAY_COUNT(StateRows);
	TSet<FString> Paths;
	for (int32 i = 0; i < UE_ARRAY_COUNT(ToneRows); ++i) { bOk &= static_cast<int32>(ToneRows[i].Tone) == i; Paths.Add(ToneRows[i].Path); bOk &= FPackageName::DoesPackageExist(ToneRows[i].Path); }
	bOk &= Paths.Num() == UE_ARRAY_COUNT(ToneRows) && Paths.Num() < 10;
	// Siyah zeminde en az 6:1 karşıtlık (NASA ekran kuralı); gri "kapalı" bilerek daha sönüktür. Kırmızı 6:1'e yakın olmalı.
	float Worst = 100.f;
	for (const FA9StateRow& R : StateRows) { if (R.State != EA9State::Off) { Worst = FMath::Min(Worst, (Luma(R.Color) + 0.05f) / 0.05f); } }
	bOk &= Worst >= 6.f;
	Out = FString::Printf(TEXT("%d durum, %d sekil, %d ses, en dusuk karsitlik %.1f:1"), UE_ARRAY_COUNT(StateRows), Corners.Num(), Paths.Num(), Worst);
	return bOk;
}
