// A9WebStream.cpp

#include "Radio/A9WebStream.h"

#include "Async/Async.h"
#include "HAL/PlatformProcess.h"
#include "Misc/ScopeLock.h"
#include "Templates/Atomic.h"

#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
THIRD_PARTY_INCLUDES_START
#include <windows.h>
#include <objbase.h>
#include <mfapi.h>
#include <mfidl.h>
#include <mfreadwrite.h>
#include <mferror.h>
THIRD_PARTY_INCLUDES_END
#pragma comment(lib, "mfplat.lib")
#pragma comment(lib, "mfreadwrite.lib")
#pragma comment(lib, "mfuuid.lib")
#pragma comment(lib, "ole32.lib")
#endif

struct FA9WebStream::FShared
{
	FString Source, Problem;
	TAtomic<bool> bStop{ false };
	TAtomic<uint8> State{ static_cast<uint8>(EState::Opening) };
	TAtomic<int32> Rate{ 44100 }, Channels{ 2 };
	mutable FCriticalSection Lock;
	TArray<uint8> Pcm;
	int64 Total = 0;

	float Seconds() const { FScopeLock L(&Lock); return static_cast<float>(Pcm.Num()) / FMath::Max(1, Rate.Load() * Channels.Load() * 2); }
	void Fail(const FString& Why) { { FScopeLock L(&Lock); Problem = Why; } State = static_cast<uint8>(EState::Failed); }
	void Run();
};

#if PLATFORM_WINDOWS
namespace
{
	template <class T> struct TMf { T* P = nullptr; ~TMf() { if (P) { P->Release(); } } T* operator->() const { return P; } T** Out() { return &P; } };
	struct FMf
	{
		HRESULT Com, Mf;
		FMf() { Com = CoInitializeEx(nullptr, COINIT_MULTITHREADED); Mf = MFStartup(MF_VERSION, MFSTARTUP_FULL); }
		~FMf() { if (SUCCEEDED(Mf)) { MFShutdown(); } if (SUCCEEDED(Com)) { CoUninitialize(); } }
	};
}

void FA9WebStream::FShared::Run()
{
	const FMf Scope;
	if (FAILED(Scope.Mf)) { Fail(TEXT("Media Foundation yok")); return; }
	constexpr DWORD Audio = static_cast<DWORD>(MF_SOURCE_READER_FIRST_AUDIO_STREAM), All = static_cast<DWORD>(MF_SOURCE_READER_ALL_STREAMS);
	TMf<IMFSourceReader> R;
	HRESULT H = MFCreateSourceReaderFromURL(*Source, nullptr, R.Out());
	if (FAILED(H)) { Fail(FString::Printf(TEXT("acilmadi 0x%08x"), static_cast<uint32>(H))); return; }
	if (bStop) { return; }
	R->SetStreamSelection(All, 0);
	R->SetStreamSelection(Audio, 1);
	TMf<IMFMediaType> Want, Got;
	MFCreateMediaType(Want.Out());
	Want->SetGUID(MF_MT_MAJOR_TYPE, MFMediaType_Audio);
	Want->SetGUID(MF_MT_SUBTYPE, MFAudioFormat_PCM);
	Want->SetUINT32(MF_MT_AUDIO_BITS_PER_SAMPLE, 16);
	H = R->SetCurrentMediaType(Audio, nullptr, Want.P);
	if (SUCCEEDED(H)) { H = R->GetCurrentMediaType(Audio, Got.Out()); }
	if (FAILED(H)) { Fail(FString::Printf(TEXT("cozulmedi 0x%08x"), static_cast<uint32>(H))); return; }
	auto Read = [&] { UINT32 A = 0, B = 0; Got->GetUINT32(MF_MT_AUDIO_SAMPLES_PER_SECOND, &A); Got->GetUINT32(MF_MT_AUDIO_NUM_CHANNELS, &B); Rate = A ? static_cast<int32>(A) : 44100; Channels = B ? static_cast<int32>(B) : 2; };
	Read();
	while (!bStop)
	{
		if (Seconds() > 6.f) { FPlatformProcess::Sleep(0.05f); continue; }
		DWORD Flags = 0;
		TMf<IMFSample> Sample;
		H = R->ReadSample(Audio, 0, nullptr, &Flags, nullptr, Sample.Out());
		if (FAILED(H) || (Flags & MF_SOURCE_READERF_ERROR)) { Fail(FString::Printf(TEXT("koptu 0x%08x"), static_cast<uint32>(H))); return; }
		if (Flags & MF_SOURCE_READERF_CURRENTMEDIATYPECHANGED) { TMf<IMFMediaType> New; if (SUCCEEDED(R->GetCurrentMediaType(Audio, New.Out()))) { Swap(New.P, Got.P); Read(); } }
		if (Sample.P)
		{
			TMf<IMFMediaBuffer> Buf;
			BYTE* Data = nullptr;
			DWORD Len = 0;
			if (SUCCEEDED(Sample->ConvertToContiguousBuffer(Buf.Out())) && SUCCEEDED(Buf->Lock(&Data, nullptr, &Len)))
			{
				{ FScopeLock L(&Lock); Pcm.Append(Data, static_cast<int32>(Len)); Total += Len; }
				Buf->Unlock();
				State = static_cast<uint8>(EState::Playing);
			}
		}
		if (Flags & MF_SOURCE_READERF_ENDOFSTREAM) { State = static_cast<uint8>(EState::Ended); return; }
	}
}
#include "Windows/HideWindowsPlatformTypes.h"
#else
void FA9WebStream::FShared::Run() { Fail(TEXT("bu bilgisayarda yok")); }
#endif

// Açılış uzun sürebilir: iş parçacığı kendi verisini tutar, oyun onu hiç beklemez.
FA9WebStream::FA9WebStream(const FString& Source) : S(MakeShared<FShared, ESPMode::ThreadSafe>())
{
	S->Source = Source;
	Async(EAsyncExecution::Thread, [Mine = S]() { Mine->Run(); });
}

FA9WebStream::~FA9WebStream() { S->bStop = true; }
FA9WebStream::EState FA9WebStream::State() const { return static_cast<EState>(S->State.Load()); }
int32 FA9WebStream::Rate() const { return S->Rate; }
int32 FA9WebStream::Channels() const { return S->Channels; }
float FA9WebStream::Buffered() const { return S->Seconds(); }
int64 FA9WebStream::Received() const { FScopeLock L(&S->Lock); return S->Total; }
FString FA9WebStream::Problem() const { FScopeLock L(&S->Lock); return S->Problem; }
bool FA9WebStream::Take(TArray<uint8>& Out) { FScopeLock L(&S->Lock); if (S->Pcm.Num() == 0) { return false; } Out = MoveTemp(S->Pcm); S->Pcm.Reset(); return true; }
