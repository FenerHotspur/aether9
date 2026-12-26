// A9ExpeditionConnie.cpp - Ay'da, gece vardiyasındaki santralden gelen Mors (Documentation/CONNIE_VE_ALP.md).
// Connie görev kontrolünün hattına kısa bir söz vurur; Thomas çözer. Mikrofona vurarak (F / X) cevap verilebilir. Işık gecikmesi gerçektir: gidiş 1,28 sn, dönüş 1,28 sn.
// Cevap gerçekten vurulan harflere göredir (A9MorseCode::Decode). Cevap verilmezse hiçbir şey olmaz: ceza, puan, bekleme yok.
// Konsol: a9.Connie simdi | vur <metin> | durum

#include "Expedition/A9ExpeditionController.h"

#include "Components/AudioComponent.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "Gamepad/A9PadGuide.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Letters/A9MorseCode.h"
#include "Letters/A9Post.h"
#include "Living/A9LunarMemory.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Player/A9Fall.h"
#include "Radio/A9RadioSubsystem.h"
#include "Sound/SoundWaveProcedural.h"
#include "Talk/A9TomVoice.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Connie, Log, All);

namespace
{
	constexpr float MorseLight = 1.28f;        // Dünya-Ay tek yön, sn (384 400 km)
	constexpr float MorseUnit = 0.095f;        // Connie'nin eli: dakikada 12,6 sözcük
	constexpr float MorseListen = 25.f;        // cevap için sessizlik, sn
	constexpr float MorseWalked = 100.f;       // yüzeyde bu kadar geçmeden gelmez, sn
	constexpr int32 MorseRate = 16000;
	const FName MorseTold(TEXT("connie.moon"));

	FAutoConsoleCommandWithWorldAndArgs GConnieCmd(TEXT("a9.Connie"), TEXT("Ay'daki Mors: simdi | vur <metin> | durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		AA9ExpeditionController* C = AA9ExpeditionController::Find(World);
		if (!C) { UE_LOG(LogA9Connie, Display, TEXT("[A9] CONNIE: sefer yok")); return; }
		FString Rest;
		for (int32 i = 1; i < Args.Num(); ++i) { Rest += (i > 1 ? TEXT(" ") : TEXT("")) + Args[i]; }
		UE_LOG(LogA9Connie, Display, TEXT("[A9] CONNIE: %s"), *C->MorseText(Args.Num() ? Args[0] : FString(TEXT("durum")), Rest));
	}));

	/** Hat tonu: 620 Hz, 6 ms yumuşak kenar, arkada telsizin kendi hışırtısı. Steps: artı ses, eksi sessizlik. */
	USoundWaveProcedural* MorseWave(UObject* Outer, const float* Steps, int32 Num, float Hiss, float& Seconds)
	{
		float Total = 0.35f;
		for (int32 i = 0; i < Num; ++i) { Total += FMath::Abs(Steps[i]); }
		Total += 0.35f;
		TArray<int16> Pcm;
		Pcm.SetNumZeroed(FMath::CeilToInt(Total * MorseRate));
		FRandomStream Rnd(1969);
		float Low = 0.f;
		for (int32 i = 0; i < Pcm.Num(); ++i)
		{
			Low += (Rnd.FRandRange(-1.f, 1.f) - Low) * 0.35f;
			const float T = static_cast<float>(i) / MorseRate, Edge = FMath::Clamp(FMath::Min(T, Total - T) / 0.12f, 0.f, 1.f);
			Pcm[i] = static_cast<int16>(Low * Edge * Hiss * 32767.f);
		}
		float At = 0.35f;
		for (int32 k = 0; k < Num; ++k)
		{
			const float Len = FMath::Abs(Steps[k]);
			if (Steps[k] > 0.f)
			{
				const int32 From = FMath::RoundToInt(At * MorseRate), Count = FMath::RoundToInt(Len * MorseRate);
				for (int32 i = 0; i < Count && From + i < Pcm.Num(); ++i)
				{
					const float Edge = FMath::Clamp(FMath::Min(i, Count - i) / (0.006f * MorseRate), 0.f, 1.f);
					Pcm[From + i] = static_cast<int16>(FMath::Clamp(Pcm[From + i] + FMath::Sin(i * UE_TWO_PI * 620.f / MorseRate) * Edge * 0.30f * 32767.f, -32000.f, 32000.f));
				}
			}
			At += Len;
		}
		USoundWaveProcedural* W = NewObject<USoundWaveProcedural>(Outer);
		W->SetSampleRate(MorseRate);
		W->NumChannels = 1;
		W->Duration = Total;
		W->SoundGroup = SOUNDGROUP_Voice;
		W->bLooping = false;
		W->QueueAudio(reinterpret_cast<const uint8*>(Pcm.GetData()), Pcm.Num() * 2);
		Seconds = Total;
		return W;
	}
}

/** Connie'nin eli: söz hemen çalar; ışık gecikmesini çağıran bekler. */
void AA9ExpeditionController::MorseSend(const TCHAR* Text, const TCHAR* Key)
{
	float Steps[512], Seconds = 0.f;
	const int32 Num = A9MorseCode::Encode(TCHAR_TO_ANSI(Text), MorseUnit, Steps, 512);
	// Her insanın bir eli vardır: aralar yüzde dört oynar, aynı söz hep aynı elle gelir.
	FRandomStream Hand(1941);
	for (int32 i = 0; i < Num; ++i) { Steps[i] *= Hand.FRandRange(0.96f, 1.04f); }
	USoundWaveProcedural* W = MorseWave(this, Steps, Num, 0.018f, Seconds);
	UGameplayStatics::SpawnSound2D(this, W, FMath::Max(0.001f, UA9RadioSubsystem::Comm(this)) * 0.55f, 1.f, 0.f, nullptr, false, true);
	Morse.Wait = Seconds;
	Morse.Key = FName(Key);
	UE_LOG(LogA9Connie, Display, TEXT("[A9] CONNIE vuruyor: %s (%.1f sn)"), Text, Seconds);
}

void AA9ExpeditionController::MorseTone(bool bOn)
{
	if (Morse.Tone.IsValid()) { Morse.Tone->FadeOut(0.012f, 0.f); Morse.Tone = nullptr; }
	if (!bOn) { return; }
	const float Long = 6.f;
	float Seconds = 0.f;
	Morse.Tone = UGameplayStatics::SpawnSound2D(this, MorseWave(this, &Long, 1, 0.f, Seconds), FMath::Max(0.001f, UA9RadioSubsystem::Comm(this)) * 0.35f, 1.f, 0.35f, nullptr, false, true);
}

/** Vurulan bitti: oku ve dönüş sözünü seç. */
void AA9ExpeditionController::MorseRead()
{
	char Out[64];
	A9MorseCode::Decode(Morse.Tapped.GetData(), Morse.Tapped.Num(), Out, 64);
	Morse.Heard = FString(ANSI_TO_TCHAR(Out));
	int32 Good = 0, Bad = 0;
	for (const TCHAR C : Morse.Heard) { if (C == TEXT('#')) { ++Bad; } else if (C != TEXT(' ')) { ++Good; } }
	const FString& H = Morse.Heard;
	const bool bKiss = H.Contains(TEXT("88")) || H.Contains(TEXT("LOVE")) || H.Contains(TEXT("KISS"));
	Morse.Answer = bKiss ? 1 : Bad >= Good ? 2 : 3;
	Morse.Step = EMorse::Answer;
	Morse.Wait = MorseLight * 2.f + 1.1f;                                          // sözün gidişi, onun düşünmesi, cevabın gelişi
	UE_LOG(LogA9Connie, Display, TEXT("[A9] CONNIE duydu: '%s' (%d vurus), cevap %d, %.2f sn sonra"), *H, (Morse.Tapped.Num() + 1) / 2, Morse.Answer, Morse.Wait);
}

void AA9ExpeditionController::TickConnie(float Dt)
{
	const bool bOut = Phase == EA9ExPhase::Surface && IsValid(Astronaut) && Astronaut->IsActive() && !Astronaut->IsAboard();
	if (!bOut)
	{
		if (Morse.Tone.IsValid()) { MorseTone(false); }
		if (Phase != EA9ExPhase::Surface) { Morse = FMorse(); } else if (Morse.Step != EMorse::Idle) { Morse.Step = EMorse::Done; }
		return;
	}
	const UA9TomVoice* Tom = GetWorld()->GetSubsystem<UA9TomVoice>();
	const UA9LandingGuideSubsystem* Voices = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>();
	const bool bBusy = (Tom && Tom->IsSpeaking()) || (Voices && Voices->IsRadioTalking());
	Morse.Wait -= Dt;
	switch (Morse.Step)
	{
	case EMorse::Idle:
		Morse.Out += Dt;
		if ((Morse.Out < MorseWalked && !Morse.bNow) || bBusy || GetEarthSignal() <= 0.0) { return; }
		{
			FA9Reply R;
			uint8& Told = A9LunarMemory::Get().Tom.FindOrAdd(MorseTold);
			const bool bMail = Told % 2 == 1 && A9Post::Latest(R, 0.0);                // mektup sözü yalnız gerçekten mektup yazıldıysa
			Told = static_cast<uint8>(FMath::Min(250, Told + 1));
			A9LunarMemory::Save();
			MorseSend(bMail ? TEXT("LETTER IS POSTED.") : TEXT("LAMP IS ON."), bMail ? TEXT("conniemail") : TEXT("connielamp"));
			Morse.Step = EMorse::Hers;
		}
		return;
	case EMorse::Hers:
		if (Morse.Wait > 0.f) { return; }
		UA9TomVoice::Say(this, Morse.Key);
		Morse.Step = EMorse::Listen; Morse.Wait = MorseListen; Morse.Tapped.Reset(); Morse.Since = 0.f; Morse.bDown = false;
		return;
	case EMorse::Listen:
	{
		if (bBusy && !Morse.Tapped.Num() && !Morse.bDown) { Morse.Wait = MorseListen; }
		const UA9Fall* F = Astronaut->GetFall();
		const APlayerController* PC = GetWorld()->GetFirstPlayerController();
		const bool bFree = PC && !(F && F->Hull.CanPatch());                          // yırtık elbise önce gelir
		if (bFree && UA9PadGuide::Wants(this)) { UA9PadGuide::Offer(this, TEXT("Morse"), { { { EKeys::Gamepad_FaceButton_Left }, TEXT("F"), TEXT("Tap on the microphone"), true } }, 1); }
		const bool bKey = bFree && (PC->IsInputKeyDown(EKeys::F) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Left));
		Morse.Since += Dt;
		if (bKey != Morse.bDown)
		{
			if (bKey) { if (Morse.Tapped.Num()) { Morse.Tapped.Add(-Morse.Since); } }
			else { Morse.Tapped.Add(FMath::Max(0.02f, Morse.Since)); }
			Morse.bDown = bKey; Morse.Since = 0.f;
			MorseTone(bKey);
		}
		if (Morse.Tapped.Num() && !Morse.bDown && (Morse.Since > 2.2f || Morse.Tapped.Num() > 200)) { MorseRead(); return; }
		if (Morse.bDown && Morse.Since > 5.f) { MorseTone(false); }                   // basılı unutulan tuş kulakta çalmaz
		if (Morse.Wait <= 0.f && !Morse.Tapped.Num() && !Morse.bDown) { Morse.Step = EMorse::Done; UE_LOG(LogA9Connie, Display, TEXT("[A9] CONNIE: cevap yok, hat kapandi")); }
		return;
	}
	case EMorse::Answer:
		if (Morse.Wait > 0.f) { return; }
		MorseSend(Morse.Answer == 1 ? TEXT("88") : Morse.Answer == 2 ? TEXT("YOUR HAND IS TERRIBLE") : TEXT("I KNOW. NOW WORK."), Morse.Answer == 1 ? TEXT("connie88") : Morse.Answer == 2 ? TEXT("conniehand") : TEXT("conniework"));
		Morse.Step = EMorse::Closing;
		return;
	case EMorse::Closing:
		if (Morse.Wait > 0.f) { return; }
		UA9TomVoice::Say(this, Morse.Key);
		Morse.Step = EMorse::Done;
		return;
	default: return;
	}
}

FString AA9ExpeditionController::MorseText(const FString& Ask, const FString& Rest)
{
	if (Ask == TEXT("simdi")) { MorseTone(false); Morse = FMorse(); Morse.bNow = true; }
	else if (Ask == TEXT("vur") && Morse.Step == EMorse::Listen)
	{
		// Sınama: metni oyuncunun tuşu gibi verir; okuma ve cevap oyundakiyle aynı yoldan geçer.
		float Steps[512];
		const int32 Num = A9MorseCode::Encode(TCHAR_TO_ANSI(*Rest), 0.13f, Steps, 512);
		Morse.Tapped.Reset(); Morse.Tapped.Append(Steps, Num);
		MorseRead();
	}
	static const TCHAR* const Names[] = { TEXT("bekliyor"), TEXT("vuruyor"), TEXT("dinliyor"), TEXT("cevap yolda"), TEXT("son soz"), TEXT("bitti") };
	return FString::Printf(TEXT("%s, yuzeyde %.0f sn, kalan %.1f, vurus %d, duyulan '%s', sinyal %.2f"), Names[static_cast<int32>(Morse.Step)], Morse.Out, Morse.Wait, Morse.Tapped.Num(), *Morse.Heard, GetEarthSignal());
}
