#include "Florida/A9CabEffect.h"

void FA9CabEffect::Init(const FSoundEffectSourceInitData& Data)
{
	bIsActive = true; Channels = FMath::Max(Data.NumSourceChannels, 1); Cab.Init(Data.SampleRate);
}

void FA9CabEffect::OnPresetChanged()
{
	GET_EFFECT_SETTINGS(A9CabEffect);
	Cab.Want.Vol = Settings.Vol; Cab.Want.Rpm = Settings.Rpm; Cab.Want.Sag = Settings.Sag; Cab.Want.Cut = Settings.Cut; Cab.Want.Weak = Settings.Weak; Cab.Want.Kind = Settings.Kind;
}

void FA9CabEffect::ProcessAudio(const FSoundEffectSourceInputData& In, float* Out)
{
	const int32 Frames = In.NumSamples / Channels; Mono.SetNumUninitialized(Frames, EAllowShrinking::No);
	for (int32 i = 0; i < Frames; ++i) { float S = 0.f; for (int32 c = 0; c < Channels; ++c) { S += In.InputSourceEffectBufferPtr[i * Channels + c]; } Mono[i] = S / Channels; }
	Cab.Run(Mono.GetData(), Frames);
	for (int32 i = 0; i < Frames; ++i) { for (int32 c = 0; c < Channels; ++c) { Out[i * Channels + c] = Mono[i]; } }
}
