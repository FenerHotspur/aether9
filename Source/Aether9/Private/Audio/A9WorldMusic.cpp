// A9WorldMusic.cpp

#include "Audio/A9WorldMusic.h"

#include "Components/AudioComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Radio/A9RadioSubsystem.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Music, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarWorldMusic(TEXT("a9.DunyaMuzik"), 1, TEXT("Dünya görevlerinin uyarlanır müziği: 0 kapalı, 1 açık. Ses düzeyi: Mission Music Level."));
	const TCHAR* const MusicStems[A9World::StemCount] = {
		TEXT("OZG_TEL"), TEXT("OZG_RITIM"), TEXT("OZG_BAS"), TEXT("OZG_GITAR"), TEXT("OZG_GENIS"),
		TEXT("HAY_GOK"), TEXT("HAY_YAYLI"), TEXT("HAY_PARLA"), TEXT("HAY_ZIRVE"),
		TEXT("INS_YOL"), TEXT("INS_VURMA"), TEXT("INS_YAYLI"), TEXT("INS_KORNO") };
	FString MusicPath(int32 i) { return FString::Printf(TEXT("/Game/_Project/Audio/A9/Dunya/%s.%s"), MusicStems[i], MusicStems[i]); }
	constexpr float MusicTop = 0.62f;          // 5. düzeyde tepe: tekerlek, kuş ve sesler hep üstte kalır

	FAutoConsoleCommandWithWorldAndArgs CmdTheme(TEXT("a9.Tema"), TEXT("Dünya müziği: a9.Tema durum | hayret | insanlik | ikisi | sus"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* W)
		{
			UA9WorldMusic* M = W ? W->GetSubsystem<UA9WorldMusic>() : nullptr;
			if (!M) { return; }
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			if (A == TEXT("hayret")) { M->Reveal(A9World::ETheme::Wonder); }
			else if (A == TEXT("insanlik")) { M->Reveal(A9World::ETheme::Humanity); }
			else if (A == TEXT("ikisi")) { M->Reveal(A9World::ETheme::Both); }
			else if (A == TEXT("sus")) { M->Hush(); }
			UE_LOG(LogA9Music, Display, TEXT("[A9] TEMA %s"), *M->Debug());
		}));
}

// ---------------------------------------------------------------- karar çekirdeği
void A9World::FScore::Tick(float Dt, const FSense& S)
{
	const bool bGoing = S.bRide && S.bOutside && S.Speed > 1.6f;
	Moving = bGoing ? Moving + Dt : 0.f;
	Still = bGoing ? 0.f : Still + Dt;
	Drive = FMath::FInterpTo(Drive, bGoing ? FMath::Clamp((S.Speed - 1.2f) / 5.0f, 0.f, 1.f) : 0.f, Dt, 0.35f);
	Duck = FMath::FInterpTo(Duck, S.bVoice ? 0.30f : 1.f, Dt, S.bVoice ? 5.f : 0.8f);
	Rest = FMath::Max(0.f, Rest - Dt);
	if (S.bBlocked) { bEnding = true; }

	// Yola çıkınca tema baştan başlar: önce ritim ve tel, melodi kendiliğinden gelir.
	if (Now == ETheme::None && !S.bBlocked && Rest <= 0.f && Moving > 5.f)
	{
		Now = ETheme::Freedom; At = 0.f; Played = 0.f; Bar = -1; bEnding = false; ++Starts;
	}
	if (Now == ETheme::None) { bEnding = false; }
	else { At += Dt; Played += Dt; }

	float Want[StemCount] = {};
	if (Now == ETheme::Freedom)
	{
		// Bir turdan biraz uzun çalar, sonra kuşlara bırakır. Duran oyuncu müziği üç saniyede soyar, on iki saniyede susturur.
		if (Still > 12.f || Played > FreedomLong * 1.42f) { bEnding = true; }
		if (!bEnding)
		{
			const bool bPause = Still > 1.2f;
			Want[0] = bPause ? 0.55f : 1.f;
			Want[1] = bPause ? 0.f : FMath::GetMappedRangeValueClamped(FVector2f(0.10f, 0.45f), FVector2f(0.45f, 1.f), Drive);
			Want[2] = bPause ? 0.35f : 0.95f;
			Want[3] = bPause ? 0.f : FMath::GetMappedRangeValueClamped(FVector2f(0.12f, 0.40f), FVector2f(0.f, 1.f), Drive);
			Want[4] = bPause ? 0.25f : FMath::Clamp(FMath::GetMappedRangeValueClamped(FVector2f(0.40f, 0.85f), FVector2f(0.35f, 0.9f), Drive) + 0.6f * S.Wide, 0.f, 1.f);
		}
		// Yeni katman iki ölçüde bir, vuruşun başında girer; çekilme beklemez.
		const int32 B = FMath::FloorToInt(At / (FreedomBar * 2.f));
		for (int32 i = 0; i < WonderFirst; ++i) { if (B != Bar || Want[i] < Goal[i]) { Goal[i] = Want[i]; } }
		Bar = B;
	}
	else
	{
		const bool bW = Now == ETheme::Wonder || Now == ETheme::Both, bH = Now == ETheme::Humanity || Now == ETheme::Both;
		if (At > PieceLong - 3.5f) { bEnding = true; }                 // parça bir kez çalar, döngüye girmez
		for (int32 i = 0; i < WonderFirst; ++i) { Goal[i] = 0.f; }
		for (int32 i = WonderFirst; i < HumanFirst; ++i) { Goal[i] = bW && !bEnding ? (bH && i == WonderFirst + 3 ? 0.55f : 0.9f) : 0.f; }
		// İkisi birlikteyken yaylı ve vurma yer açar: iki melodi üst üste binmez, tek parça duyulur.
		for (int32 i = HumanFirst; i < StemCount; ++i) { Goal[i] = bH && !bEnding ? (bW ? (i == HumanFirst + 2 ? 0.f : i == HumanFirst + 3 ? 0.45f : 0.6f) : 0.9f) : 0.f; }
	}
	if (bEnding) { for (float& G : Goal) { G = 0.f; } }
	for (int32 i = 0; i < StemCount; ++i)
	{
		const float To = Goal[i] * Duck, Rate = To > Level[i] ? (Now == ETheme::Freedom ? 0.9f : 2.2f) : (S.bVoice ? 4.f : S.bBlocked ? 2.5f : 0.85f);
		Level[i] = FMath::FInterpTo(Level[i], To, Dt, Rate);
		if (To <= 0.f && Level[i] < 0.004f) { Level[i] = 0.f; }
	}
	if (bEnding && Now != ETheme::None && IsSilent())
	{
		// Ara: uzun süre çaldıysa uzun, kısa kesildiyse kısa. Sessizlik parçanın bir bölümüdür.
		Rest = FMath::Max(Rest, FMath::GetMappedRangeValueClamped(FVector2f(10.f, 120.f), FVector2f(12.f, Now == ETheme::Freedom ? 130.f : 25.f), Played));      // keşiften sonra yola çıkan oyuncu uzun beklemez
		Now = ETheme::None; bEnding = false; Moving = 0.f;
	}
}

bool A9World::FScore::Reveal(ETheme T, const FSense& S)
{
	if (S.bBlocked || T == ETheme::None || T == ETheme::Freedom || (Now != ETheme::None && Now != ETheme::Freedom)) { return false; }
	Now = T; At = 0.f; Played = 0.f; bEnding = false; ++Starts;
	return true;
}

bool A9World::SelfTest(FString& Out)
{
	TArray<FString> Bad;
	auto Need = [&](bool b, const TCHAR* What) { if (!b) { Bad.Add(What); } };
	auto Run = [](FScore& M, const FSense& S, float Sec) { for (float t = 0.f; t < Sec; t += 0.05f) { M.Tick(0.05f, S); } };
	FSense Stop; Stop.bOutside = true;
	FSense Go = Stop; Go.bRide = true; Go.Speed = 5.5f;
	FScore M;
	Run(M, Stop, 120.f); Need(M.IsSilent() && M.Starts == 0, TEXT("dururken müzik başladı"));
	Run(M, Go, 4.f); Need(M.IsSilent(), TEXT("hemen başladı"));
	Run(M, Go, 26.f); Need(M.Now == ETheme::Freedom && M.Level[0] > 0.7f && M.Level[3] > 0.5f, TEXT("yolda büyümedi"));
	Run(M, Stop, 4.f); Need(M.Level[3] < 0.2f && M.Level[0] > 0.2f, TEXT("durunca soyunmadı"));
	Run(M, Stop, 24.f); Need(M.IsSilent(), TEXT("durunca susmadı"));
	FScore L; float Heard = 0.f;
	for (int32 i = 0; i < 16000; ++i) { L.Tick(0.05f, Go); Heard += L.IsSilent() ? 0.f : 0.05f; }      // 800 s, ormanın boyu
	Need(Heard > 280.f && Heard < 600.f, TEXT("uzun yolda sessizlik payı yanlış"));
	FScore V; Run(V, Go, 40.f); const float Before = V.Level[3]; FSense Talk = Go; Talk.bVoice = true; Run(V, Talk, 2.f); Need(V.Level[3] < 0.45f * Before, TEXT("konuşmada kısılmadı"));
	FSense Radio = Go; Radio.bBlocked = true; Run(V, Radio, 6.f); Need(V.IsSilent(), TEXT("radyo açıkken susmadı"));
	Need(!V.Reveal(ETheme::Wonder, Radio), TEXT("radyo açıkken keşif çaldı"));
	FScore W; Need(W.Reveal(ETheme::Both, Stop), TEXT("keşif başlamadı")); Need(!W.Reveal(ETheme::Wonder, Stop), TEXT("keşifler üst üste bindi"));
	Run(W, Stop, 20.f); Need(W.Level[WonderFirst] > 0.7f && W.Level[HumanFirst] > 0.4f && W.Level[0] == 0.f, TEXT("iki tema birlikte çalmadı"));
	Run(W, Stop, 75.f); Need(W.IsSilent() && W.Now == ETheme::None, TEXT("keşif bitmedi"));
	Out = Bad.Num() ? FString::Join(Bad, TEXT("; ")) : FString::Printf(TEXT("800 s yolda %.0f s müzik, %.0f s kuşlar"), Heard, 800.f - Heard);
	return Bad.Num() == 0;
}

// ---------------------------------------------------------------- oyundaki ses
bool UA9WorldMusic::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return W && W->IsGameWorld() && Super::ShouldCreateSubsystem(Outer);
}
TStatId UA9WorldMusic::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9WorldMusic, STATGROUP_Tickables); }
UA9WorldMusic* UA9WorldMusic::Get(const UObject* Context) { const UWorld* W = Context ? Context->GetWorld() : nullptr; return W ? W->GetSubsystem<UA9WorldMusic>() : nullptr; }
void UA9WorldMusic::Deinitialize()
{
	StopAll();
	if (Loading.IsValid()) { Loading->CancelHandle(); Loading.Reset(); }
	Super::Deinitialize();
}
void UA9WorldMusic::StopAll()
{
	for (UAudioComponent* C : Voices) { if (IsValid(C)) { C->Stop(); C->DestroyComponent(); } }
	Voices.Reset();
	Playing = A9World::ETheme::None;
}
void UA9WorldMusic::Load()
{
	if (Loading.IsValid() || Kept.Num()) { return; }
	TArray<FSoftObjectPath> P;
	for (int32 i = 0; i < A9World::StemCount; ++i) { P.Add(FSoftObjectPath(MusicPath(i))); }
	Kept.SetNum(A9World::StemCount);
	Loading = UAssetManager::GetStreamableManager().RequestAsyncLoad(P, FStreamableDelegate::CreateWeakLambda(this, [this]()
	{
		int32 N = 0;
		for (int32 i = 0; i < A9World::StemCount; ++i)
		{
			Kept[i] = Cast<USoundBase>(FSoftObjectPath(MusicPath(i)).ResolveObject());
			if (USoundWave* W = Cast<USoundWave>(Kept[i])) { W->VirtualizationMode = EVirtualizationMode::PlayWhenSilent; W->bLooping = true; ++N; }      // sesi kısılan kök zamanı kaybetmez
		}
		UE_LOG(LogA9Music, Display, TEXT("[A9] TEMA kökleri yüklendi: %d/%d"), N, A9World::StemCount);
	}));
}
void UA9WorldMusic::Feel(const A9World::FSense& S) { Sense = S; Since = 0.f; Load(); }
void UA9WorldMusic::Reveal(A9World::ETheme T, FName Once)
{
	if (CVarWorldMusic.GetValueOnGameThread() <= 0 || (!Once.IsNone() && Seen.Contains(Once))) { return; }
	const UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this);
	A9World::FSense S = Sense;
	S.bBlocked |= R && R->IsOn();
	if (!Score.Reveal(T, S)) { return; }
	if (!Once.IsNone()) { Seen.Add(Once); }
	UE_LOG(LogA9Music, Display, TEXT("[A9] TEMA keşif: %d %s"), static_cast<int32>(T), *Once.ToString());
}
void UA9WorldMusic::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const float Dt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);
	Since += Dt;
	if (Since > 1.5f && Score.IsSilent() && !Voices.Num()) { return; }
	const UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this);
	const float Gain = FMath::Min(FMath::Square(FMath::Clamp((R ? R->GetLevel(1) : 5) / 10.f, 0.f, 1.f)) * 2.4f / 0.6f, 1.5f) * MusicTop;
	A9World::FSense S = Since > 1.5f ? A9World::FSense() : Sense;
	S.bBlocked |= (R && R->IsOn()) || CVarWorldMusic.GetValueOnGameThread() <= 0 || Gain < 0.001f || (Since > 1.5f && Score.Now == A9World::ETheme::Freedom);
	Score.Tick(Dt, S);
	if (Score.IsSilent() && Score.Now == A9World::ETheme::None) { if (Voices.Num()) { StopAll(); UE_LOG(LogA9Music, Display, TEXT("[A9] TEMA sustu, ara %.0f s"), Score.Rest); } PlayedStarts = Score.Starts; return; }
	if (PlayedStarts != Score.Starts)
	{
		// Aynı karede başlayan kökler tek parça duyulur. Keşif Özgürlük'ün üstüne gelirse eski kökler kendi hızında söner.
		if (!Kept.Num() || !Kept[0]) { Score.At = 0.f; return; }
		PlayedStarts = Score.Starts;
		Playing = Score.Now;
		if (Voices.Num() != A9World::StemCount) { StopAll(); Voices.SetNum(A9World::StemCount); Playing = Score.Now; }
		const int32 From = Playing == A9World::ETheme::Freedom ? 0 : Playing == A9World::ETheme::Humanity ? A9World::HumanFirst : A9World::WonderFirst;
		const int32 To = Playing == A9World::ETheme::Freedom || Playing == A9World::ETheme::Wonder ? (From ? A9World::HumanFirst : A9World::WonderFirst) : A9World::StemCount;
		for (int32 i = From; i < To; ++i)
		{
			if (IsValid(Voices[i])) { Voices[i]->Stop(); Voices[i]->DestroyComponent(); }
			Voices[i] = Kept[i] ? UGameplayStatics::CreateSound2D(this, Kept[i], 1.f, 1.f, 0.f, nullptr, false, false) : nullptr;
			if (Voices[i]) { Voices[i]->SetVolumeMultiplier(0.0001f); }
		}
		for (int32 i = From; i < To; ++i) { if (Voices[i]) { Voices[i]->Play(); } }
		UE_LOG(LogA9Music, Display, TEXT("[A9] TEMA başladı: %d"), static_cast<int32>(Playing));
	}
	for (int32 i = 0; i < Voices.Num(); ++i) { if (IsValid(Voices[i])) { Voices[i]->SetVolumeMultiplier(FMath::Max(Score.Level[i] * Gain, 0.0001f)); } }
}
FString UA9WorldMusic::Debug() const
{
	FString L; for (const float V : Score.Level) { L += FString::Printf(TEXT("%.2f "), V); }
	int32 N = 0; for (const UAudioComponent* C : Voices) { N += IsValid(C) && C->IsPlaying() ? 1 : 0; }
	return FString::Printf(TEXT("tema %d, %.1f s, sürüş %.2f, dinlenme %.0f s, çalan kök %d, yüklü %d | %s"), static_cast<int32>(Score.Now), Score.At, Score.Drive, Score.Rest, N, Kept.Num() && Kept[0] ? 1 : 0, *L);
}
