// A9Upscale.cpp

#include "Rendering/A9Upscale.h"

#include "DynamicRHI.h"
#include "HAL/IConsoleManager.h"
#include "Modules/ModuleManager.h"
#include "RHI.h"
#include "RHIStats.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Upscale, Log, All);

namespace
{
	A9Upscale::EMode GWanted = A9Upscale::EMode::TAA;
	int32 GStep = 1;
	float GForced = 0.f;

	TAutoConsoleVariable<int32> CVarAdaptive(TEXT("a9.Uyarlanir"), 0, TEXT("Uyarlanır çözünürlük: 1 = ağır sahnede iç çözünürlük düşer (hedef 50 kare), 0 = sabit."));

	IConsoleVariable* Find(const TCHAR* Key) { return IConsoleManager::Get().FindConsoleVariable(Key, false); }

	void Put(const TCHAR* Key, float Value)
	{
		IConsoleVariable* V = Find(Key);
		if (V && !FMath::IsNearlyEqual(V->GetFloat(), Value)) { V->SetWithCurrentPriority(Value); }
	}

	void PutInt(const TCHAR* Key, int32 Value)
	{
		IConsoleVariable* V = Find(Key);
		if (V && V->GetInt() != Value) { V->SetWithCurrentPriority(Value); }
	}
}

bool A9Upscale::IsFsrAvailable()
{
#if PLATFORM_WINDOWS
	if (!GDynamicRHI || RHIGetInterfaceType() != ERHIInterfaceType::D3D12) { return false; }
	if (!FModuleManager::Get().IsModuleLoaded(TEXT("FFXFSRTemporalUpscaling"))) { return false; }
	const IConsoleVariable* V = Find(TEXT("r.FidelityFX.FSR.Enabled"));
	if (!V) { return false; }
	// Kart FSR'ı açamazsa eklenti ayarı bu öncelikle 0 yapar ve öyle bırakır.
	return !(V->GetInt() == 0 && (V->GetFlags() & ECVF_SetByMask) == ECVF_SetByGameOverride);
#else
	return false;
#endif
}

A9Upscale::EMode A9Upscale::Wanted() { return GWanted; }

A9Upscale::EMode A9Upscale::Active() { return GWanted == EMode::FSR && !IsFsrAvailable() ? EMode::TAA : GWanted; }

void A9Upscale::SetWanted(EMode Mode) { GWanted = Mode; }

A9Upscale::EMode A9Upscale::Next(EMode From, int32 Direction)
{
	const int32 Count = IsFsrAvailable() ? 3 : 2;
	const int32 At = FMath::Min(static_cast<int32>(From), Count - 1);
	return static_cast<EMode>((At + (Direction >= 0 ? 1 : -1) + Count) % Count);
}

const TCHAR* A9Upscale::Name(EMode Mode)
{
	switch (Mode)
	{
	case EMode::TSR: return TEXT("Unreal TSR");
	case EMode::FSR: return TEXT("AMD FSR");
	default: return TEXT("TAA");
	}
}

float A9Upscale::PercentFor(EMode Mode, int32 QualityStep)
{
	// TAA yüzdeleri menünün eski değerleri: Medium = ölçülen ve yayınlanan ayar (RX 560X, 1080p).
	// TSR ve FSR daha düşük çözünürlükten toplar. FSR'ın kendi basamakları: Balanced 1/1.7, Quality 1/1.5, Native 1.
	static const float Table[3][4] = {
		{ 60.f, 80.f, 100.f, 125.f },
		{ 59.f, 67.f, 80.f, 100.f },
		{ 59.f, 67.f, 100.f, 100.f } };
	return Table[static_cast<int32>(Mode)][FMath::Clamp(QualityStep, 0, 3)];
}

void A9Upscale::Apply(int32 QualityStep)
{
	GStep = FMath::Clamp(QualityStep, 0, 3);
	const EMode Mode = Active();

	// Kare üretimi: hedefimiz 47-60 kare, AMD en az 60 gerçek kare istiyor. Her koşulda kapalı.
	PutInt(TEXT("r.FidelityFX.FI.Enabled"), 0);

	// Yöntem 2 = TAA, 4 = TSR. FSR, TAA yolunun yerine geçer; kapanınca aynı yol geri gelir.
	PutInt(TEXT("r.AntiAliasingMethod"), Mode == EMode::TSR ? 4 : 2);
	if (IsFsrAvailable())
	{
		if (Mode == EMode::FSR) { PutInt(TEXT("r.FidelityFX.FSR.QualityMode"), GStep == 0 ? 2 : (GStep == 1 ? 1 : 0)); }
		PutInt(TEXT("r.FidelityFX.FSR.Enabled"), Mode == EMode::FSR ? 1 : 0);
	}
	// En son: eklenti açılıp kapanırken bu değeri kendisi de yazar.
	Put(TEXT("r.ScreenPercentage"), GForced > 0.f ? GForced : PercentFor(Mode, GStep));
	Refresh();
	UE_LOG(LogA9Upscale, Display, TEXT("[A9] %s"), *Describe());
}

int32 A9Upscale::StepForMemory(double DedicatedGB, bool bIntegrated)
{
	// Yalnız Medium (4 GB, RX 560X) ölçüldü. Diğer basamaklar bellek sığmasına göre temkinli başlangıçtır, hız sözü değildir.
	if (bIntegrated || DedicatedGB < 3.5) { return 0; }
	return DedicatedGB < 7.5 ? 1 : (DedicatedGB < 11.5 ? 2 : 3);
}

int32 A9Upscale::SuggestStep()
{
	FTextureMemoryStats M;
	RHIGetTextureMemoryStats(M);
	if (M.DedicatedVideoMemory <= 0) { return 1; }      // bilinmiyor: ölçülmüş ayar
	const double GB = static_cast<double>(M.DedicatedVideoMemory) / (1024.0 * 1024.0 * 1024.0);
	const int32 Step = StepForMemory(GB, GRHIDeviceIsIntegrated);
	UE_LOG(LogA9Upscale, Display, TEXT("[A9] Kart tanındı: %s, %.1f GB, tümleşik %d -> düzey %d"), *GRHIAdapterName, GB, GRHIDeviceIsIntegrated ? 1 : 0, Step);
	return Step;
}

void A9Upscale::Refresh()
{
	// FSR kendi oranını ister; ölçümde yüzde elle verilmiştir. İkisinde de sabit kalır.
	const bool bOn = CVarAdaptive.GetValueOnGameThread() != 0 && Active() != EMode::FSR && GForced <= 0.f;
	const float Top = PercentFor(Active(), GStep);
	if (bOn)
	{
		Put(TEXT("r.DynamicRes.MaxScreenPercentage"), Top);
		Put(TEXT("r.DynamicRes.MinScreenPercentage"), FMath::Max(Top * 0.7f, 50.f));
		Put(TEXT("r.DynamicRes.FrameTimeBudget"), 20.f);
	}
	PutInt(TEXT("r.DynamicRes.OperationMode"), bOn ? 2 : 0);
}

void A9Upscale::ForcePercent(float Percent) { GForced = Percent <= 0.f ? 0.f : FMath::Clamp(Percent, 33.f, 200.f); }

FString A9Upscale::Describe()
{
	const IConsoleVariable* P = Find(TEXT("r.ScreenPercentage"));
	const IConsoleVariable* F = Find(TEXT("r.FidelityFX.FSR.Enabled"));
	const IConsoleVariable* G = Find(TEXT("r.FidelityFX.FI.Enabled"));
	const IConsoleVariable* M = Find(TEXT("r.AntiAliasingMethod"));
	return FString::Printf(TEXT("ölçekleyici: seçilen %s, çalışan %s, iç çözünürlük %%%.0f | yöntem %d | FSR eklentisi %s, ayarı %d | kare üretimi %d | kart %s (%04X:%04X), sürücü %s | uyarlanır %d (motor destekliyor %d)"),
		Name(GWanted), Name(Active()), P ? P->GetFloat() : 0.f, M ? M->GetInt() : -1, IsFsrAvailable() ? TEXT("var") : TEXT("yok"),
		F ? F->GetInt() : -1, G ? G->GetInt() : -1, *GRHIAdapterName, GRHIVendorId, GRHIDeviceId, *GRHIAdapterUserDriverVersion, CVarAdaptive.GetValueOnGameThread(), GRHISupportsDynamicResolution ? 1 : 0);
}

static FAutoConsoleCommand GA9UpscaleCmd(
	TEXT("a9.Olcekle"), TEXT("Görüntü büyütme: a9.Olcekle taa|tsr|fsr [iç çözünürlük yüzdesi] ; boş = durum"),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
	{
		if (Args.Num() > 0)
		{
			const FString& A = Args[0];
			A9Upscale::SetWanted(A.Equals(TEXT("fsr"), ESearchCase::IgnoreCase) ? A9Upscale::EMode::FSR
				: (A.Equals(TEXT("tsr"), ESearchCase::IgnoreCase) ? A9Upscale::EMode::TSR : A9Upscale::EMode::TAA));
			A9Upscale::ForcePercent(Args.Num() > 1 ? FCString::Atof(*Args[1]) : 0.f);
			A9Upscale::Apply(GStep);
		}
		else { UE_LOG(LogA9Upscale, Display, TEXT("[A9] %s"), *A9Upscale::Describe()); }
	}));
