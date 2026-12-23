// A9Whisper.cpp
// Çevrimdışı konuşma tanıma: whisper.cpp (MIT). DLL yalnız mikrofon kullanılınca yüklenir; ses bellekte kalır, diske yazılmaz, internete çıkmaz.
// Dosyalar yoksa (ThirdParty/Whisper) bu tanıyıcı "bilmiyorum" der ve oyun eskisi gibi çalışır.

#include "Talk/A9Voice.h"

#include <atomic>

#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformProcess.h"
#include "HAL/PlatformTime.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Misc/ScopeLock.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Whisper, Log, All);

#if PLATFORM_WINDOWS
THIRD_PARTY_INCLUDES_START
#include "whisper.h"
THIRD_PARTY_INCLUDES_END

namespace
{
	/** DLL'den alınan işlevler. */
	struct FWhisperApi
	{
		decltype(&whisper_context_default_params_by_ref) ContextParams = nullptr;
		decltype(&whisper_full_default_params_by_ref) FullParams = nullptr;
		decltype(&whisper_init_from_file_with_params) Open = nullptr;
		decltype(&whisper_full) Full = nullptr;
		decltype(&whisper_full_n_segments) Segments = nullptr;
		decltype(&whisper_full_get_segment_text) SegmentText = nullptr;
		decltype(&whisper_full_n_tokens) Tokens = nullptr;
		decltype(&whisper_full_get_token_p) TokenP = nullptr;
		decltype(&whisper_log_set) LogSet = nullptr;
		decltype(&ggml_backend_dev_count) DevCount = nullptr;
		decltype(&ggml_backend_load_all_from_path) LoadAll = nullptr;
	};

	int32 GThreads = 0, GWindow = 128;
	FAutoConsoleVariableRef CVarThreads(TEXT("a9.DuyCekirdek"), GThreads, TEXT("Konuşma tanıma iş parçacığı, 0 = kendisi seçer"));
	FAutoConsoleVariableRef CVarWindow(TEXT("a9.DuyPencere"), GWindow, TEXT("Konuşma tanıma penceresine eklenen pay (50 = 1 sn)"));

	void Hush(ggml_log_level, const char*, void*) {}

	class FWhisperEar final : public A9Voice::IRecogniser
	{
	public:
		FWhisperEar()
		{
			Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("ThirdParty/Whisper"));
			// Küçük model daha hızlıdır; -A9Duy=base ile denenir.
			FString Pick;
			Model = Folder / (FParse::Value(FCommandLine::Get(), TEXT("A9Duy="), Pick) ? FString::Printf(TEXT("ggml-%s-q5_1.bin"), *Pick) : FString(TEXT("ggml-small-q5_1.bin")));
			bHere = FPaths::FileExists(Folder / TEXT("whisper.dll")) && FPaths::FileExists(Model);
		}
		virtual FString Name() const override { return TEXT("Whisper"); }
		virtual bool Knows(EA9Tongue) const override { return bHere && !bBroken; }
		virtual void Warm() override { FScopeLock Lock(&Guard); Load(); }

		virtual bool Hear(const TArray<int16>& Pcm, EA9Tongue Prefer, FString& OutText, TOptional<EA9Tongue>& OutTongue, float& OutSure) override
		{
			FScopeLock Lock(&Guard);
			if (!Load() || Pcm.Num() < A9Voice::EarRate / 5) { return false; }
			// Whisper bir saniyeden kısa parçayı işlemez; sona yarım saniye sessizlik eklenir.
			TArray<float> Wave;
			Wave.SetNumZeroed(FMath::Max(Pcm.Num() + A9Voice::EarRate / 2, A9Voice::EarRate * 3 / 2));
			int32 Peak = 1;
			for (const int16 X : Pcm) { Peak = FMath::Max(Peak, FMath::Abs(static_cast<int32>(X))); }
			const float Gain = FMath::Min(0.7f * 32768.f / Peak, 12.f) / 32768.f;
			for (int32 i = 0; i < Pcm.Num(); ++i) { Wave[i] = Pcm[i] * Gain; }

			static const char* const Codes[] = { "en", "da", "tr" };
			static const char* const Hints[] = {
				"Houston, how much fuel do we have left? Check main bus B, the oxygen pump, our altitude and speed.",
				"Houston, hvor meget br\xC3\xA6ndstof har vi tilbage? Tjek bus B, iltpumpen, h\xC3\xB8jde og fart.",
				"Houston, ne kadar yak\xC4\xB1t\xC4\xB1m\xC4\xB1z kald\xC4\xB1? Ana bara B, oksijen pompas\xC4\xB1, y\xC3\xBCkseklik ve h\xC4\xB1z." };
			const int32 L = FMath::Clamp(static_cast<int32>(Prefer), 0, 2);
			whisper_full_params P = *Defaults;
			P.n_threads = GThreads > 0 ? GThreads : FMath::Clamp(FPlatformMisc::NumberOfCores(), 2, 6);
			P.language = Codes[L];
			P.initial_prompt = Hints[L];
			P.carry_initial_prompt = true; P.translate = false; P.no_context = true; P.no_timestamps = true; P.single_segment = true; P.suppress_nst = true;
			P.print_progress = false; P.print_realtime = false; P.print_timestamps = false; P.print_special = false;
			P.max_tokens = 64;
			P.temperature_inc = 0.f; P.greedy.best_of = 1;      // yeniden deneme yok: süre kestirilebilir kalır
			// Model 30 saniyelik pencereye göre çalışır. Kısa soruda pencere daraltılır; hesap o oranda azalır.
			P.audio_ctx = FMath::Clamp(FMath::CeilToInt32(Wave.Num() * 50.f / A9Voice::EarRate) + GWindow, 256, 1500);
			if (Api.Full(Context, P, Wave.GetData(), Wave.Num()) != 0) { return false; }
			double Sum = 0.0;
			int32 Count = 0;
			for (int32 s = 0; s < Api.Segments(Context); ++s)
			{
				OutText += FString(UTF8_TO_TCHAR(Api.SegmentText(Context, s)));
				for (int32 t = 0; t < Api.Tokens(Context, s); ++t) { Sum += Api.TokenP(Context, s, t); ++Count; }
			}
			OutText.TrimStartAndEndInline();
			OutTongue = Prefer;
			OutSure = Count ? static_cast<float>(Sum / Count) : 0.f;
			return !OutText.IsEmpty();
		}

	private:
		template <class T> bool Take(T& Out, void* Dll, const TCHAR* Export) { Out = reinterpret_cast<T>(FPlatformProcess::GetDllExport(Dll, Export)); return Out != nullptr; }

		bool Load()
		{
			if (Context) { return true; }
			if (!bHere || bBroken) { return false; }
			bBroken = true;      // başarılı biterse geri alınır: bozuk dosya her soruda yeniden denenmez
			const double Start = FPlatformTime::Seconds();
			FPlatformProcess::PushDllDirectory(*Folder);
			void* Dll = FPlatformProcess::GetDllHandle(*(Folder / TEXT("whisper.dll")));
			void* Ggml = Dll ? FPlatformProcess::GetDllHandle(*(Folder / TEXT("ggml.dll"))) : nullptr;
			FPlatformProcess::PopDllDirectory(*Folder);
			if (!Dll) { UE_LOG(LogA9Whisper, Warning, TEXT("[A9] Whisper: whisper.dll yüklenemedi")); return false; }
			bool bOk = Take(Api.ContextParams, Dll, TEXT("whisper_context_default_params_by_ref"));
			bOk &= Take(Api.FullParams, Dll, TEXT("whisper_full_default_params_by_ref"));
			bOk &= Take(Api.Open, Dll, TEXT("whisper_init_from_file_with_params"));
			bOk &= Take(Api.Full, Dll, TEXT("whisper_full"));
			bOk &= Take(Api.Segments, Dll, TEXT("whisper_full_n_segments"));
			bOk &= Take(Api.SegmentText, Dll, TEXT("whisper_full_get_segment_text"));
			bOk &= Take(Api.Tokens, Dll, TEXT("whisper_full_n_tokens"));
			bOk &= Take(Api.TokenP, Dll, TEXT("whisper_full_get_token_p"));
			bOk &= Take(Api.LogSet, Dll, TEXT("whisper_log_set"));
			if (!bOk) { UE_LOG(LogA9Whisper, Warning, TEXT("[A9] Whisper: beklenen işlevler bu sürümde yok")); return false; }
			Api.LogSet(&Hush, nullptr);
			if (Ggml && Take(Api.DevCount, Ggml, TEXT("ggml_backend_dev_count")) && Take(Api.LoadAll, Ggml, TEXT("ggml_backend_load_all_from_path")) && Api.DevCount() == 0) { Api.LoadAll(TCHAR_TO_UTF8(*Folder)); }
			whisper_context_params C = *Api.ContextParams();
			C.flash_attn = true;
			C.use_gpu = false;      // ekran kartının belleği oyunundur
			Context = Api.Open(TCHAR_TO_UTF8(*Model), C);
			Defaults = Api.FullParams(WHISPER_SAMPLING_GREEDY);
			if (!Context || !Defaults) { UE_LOG(LogA9Whisper, Warning, TEXT("[A9] Whisper: model açılamadı")); Context = nullptr; return false; }
			bBroken = false;
			UE_LOG(LogA9Whisper, Display, TEXT("[A9] Whisper hazır: %.2f sn"), FPlatformTime::Seconds() - Start);
			return true;
		}

		FCriticalSection Guard;
		FWhisperApi Api;
		FString Folder, Model;
		whisper_context* Context = nullptr;
		whisper_full_params* Defaults = nullptr;
		bool bHere = false;
		std::atomic<bool> bBroken{ false };
	};
}

TSharedPtr<A9Voice::IRecogniser> A9Voice::Whisper() { static TSharedPtr<IRecogniser> W = MakeShared<FWhisperEar>(); return W; }
#else
TSharedPtr<A9Voice::IRecogniser> A9Voice::Whisper() { return nullptr; }
#endif

TSharedPtr<A9Voice::IRecogniser> A9Voice::Best(EA9Tongue T)
{
	const TSharedPtr<IRecogniser> W = Whisper();
	return W && W->Knows(T) ? W : Windows();
}
