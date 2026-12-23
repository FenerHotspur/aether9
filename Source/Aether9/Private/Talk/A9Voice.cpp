// A9Voice.cpp

#include "Talk/A9Voice.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Voice, Log, All);

#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
THIRD_PARTY_INCLUDES_START
#include <windows.h>
#include <mmsystem.h>
#include <objbase.h>
#include <sapi.h>
THIRD_PARTY_INCLUDES_END
#pragma comment(lib, "winmm.lib")
#pragma comment(lib, "sapi.lib")
#pragma comment(lib, "ole32.lib")
#endif

int32 A9Voice::CodeOf(EA9Tongue T) { return T == EA9Tongue::Danish ? 0x406 : (T == EA9Tongue::Turkish ? 0x41f : 0x409); }

#if PLATFORM_WINDOWS
namespace
{
	struct FCom { HRESULT H; FCom() { H = CoInitializeEx(nullptr, COINIT_MULTITHREADED); } ~FCom() { if (SUCCEEDED(H)) { CoUninitialize(); } } };
	template <class T> struct TPtrOf { T* P = nullptr; ~TPtrOf() { if (P) { P->Release(); } } T* operator->() const { return P; } T** Out() { return &P; } };

	FString Text(ISpDataKey* K, const TCHAR* Name)
	{
		LPWSTR W = nullptr;
		FString S;
		if (K && SUCCEEDED(K->GetStringValue(Name, &W)) && W) { S = W; CoTaskMemFree(W); }
		return S;
	}

	void List(const TCHAR* Category, bool bNew, TArray<FA9VoiceToken>& Out)
	{
		TPtrOf<ISpObjectTokenCategory> C;
		if (FAILED(CoCreateInstance(CLSID_SpObjectTokenCategory, nullptr, CLSCTX_ALL, IID_ISpObjectTokenCategory, reinterpret_cast<void**>(C.Out()))) || FAILED(C->SetId(Category, 0))) { return; }
		TPtrOf<IEnumSpObjectTokens> E;
		if (FAILED(C->EnumTokens(nullptr, nullptr, E.Out())) || !E.P) { return; }
		for (;;)
		{
			TPtrOf<ISpObjectToken> T;
			ULONG Got = 0;
			if (E->Next(1, T.Out(), &Got) != S_OK || !Got) { break; }
			TPtrOf<ISpDataKey> A;
			T->OpenKey(TEXT("Attributes"), A.Out());
			LPWSTR Id = nullptr;
			T->GetId(&Id);
			FA9VoiceToken V;
			if (Id) { V.Id = Id; CoTaskMemFree(Id); }
			V.Name = Text(T.P, nullptr);
			FString Lang = Text(A.P, TEXT("Language")), First;
			if (!Lang.Split(TEXT(";"), &First, nullptr)) { First = Lang; }
			V.Language = FParse::HexNumber(*First);
			V.bFemale = Text(A.P, TEXT("Gender")) == TEXT("Female");
			V.bNew = bNew;
			Out.Add(V);
		}
	}

	bool Token(const FString& Id, ISpObjectToken** Out)
	{
		TPtrOf<ISpObjectToken> T;
		if (FAILED(CoCreateInstance(CLSID_SpObjectToken, nullptr, CLSCTX_ALL, IID_ISpObjectToken, reinterpret_cast<void**>(T.Out()))) || FAILED(T->SetId(nullptr, *Id, 0))) { return false; }
		*Out = T.P; T.P = nullptr;
		return true;
	}

	WAVEFORMATEX Format(int32 Rate) { WAVEFORMATEX F = {}; F.wFormatTag = WAVE_FORMAT_PCM; F.nChannels = 1; F.nSamplesPerSec = Rate; F.wBitsPerSample = 16; F.nBlockAlign = 2; F.nAvgBytesPerSec = Rate * 2; return F; }

	FString Xml(const FString& S) { FString R = S; R.ReplaceInline(TEXT("&"), TEXT("&amp;")); R.ReplaceInline(TEXT("<"), TEXT("&lt;")); R.ReplaceInline(TEXT(">"), TEXT("&gt;")); return R; }

	/** Windows SAPI tanıyıcı: serbest söyleyiş (dictation), kayıtlı parçadan. */
	class FWindowsEar final : public A9Voice::IRecogniser
	{
	public:
		FWindowsEar() { FCom Com; List(SPCAT_RECOGNIZERS, false, Engines); }
		virtual FString Name() const override { return TEXT("Windows"); }
		virtual bool Knows(EA9Tongue T) const override { return Find(T) != nullptr; }
		virtual bool Hear(const TArray<int16>& Pcm, EA9Tongue Prefer, FString& OutText, TOptional<EA9Tongue>& OutTongue, float& OutSure) override
		{
			const FA9VoiceToken* E = Find(Prefer);
			if (!E || Pcm.Num() < A9Voice::EarRate / 5) { return false; }
			FCom Com;
			TPtrOf<ISpRecognizer> R; TPtrOf<ISpObjectToken> Tk; TPtrOf<ISpRecoContext> C; TPtrOf<ISpRecoGrammar> G; TPtrOf<ISpStream> S; TPtrOf<IStream> M;
			if (FAILED(CoCreateInstance(CLSID_SpInprocRecognizer, nullptr, CLSCTX_ALL, IID_ISpRecognizer, reinterpret_cast<void**>(R.Out()))) || !Token(E->Id, Tk.Out()) || FAILED(R->SetRecognizer(Tk.P))) { return false; }
			if (FAILED(CreateStreamOnHGlobal(nullptr, 1, M.Out()))) { return false; }
			ULONG Wrote = 0;
			M->Write(Pcm.GetData(), Pcm.Num() * 2, &Wrote);
			const TArray<int16> Quiet = [] { TArray<int16> Q; Q.SetNumZeroed(A9Voice::EarRate / 2); return Q; }();
			M->Write(Quiet.GetData(), Quiet.Num() * 2, &Wrote);
			LARGE_INTEGER Zero = {};
			M->Seek(Zero, STREAM_SEEK_SET, nullptr);
			const WAVEFORMATEX F = Format(A9Voice::EarRate);
			if (FAILED(CoCreateInstance(CLSID_SpStream, nullptr, CLSCTX_ALL, IID_ISpStream, reinterpret_cast<void**>(S.Out()))) || FAILED(S->SetBaseStream(M.P, SPDFID_WaveFormatEx, &F)) || FAILED(R->SetInput(S.P, 1))) { return false; }
			if (FAILED(R->CreateRecoContext(C.Out())) || FAILED(C->SetNotifyWin32Event())) { return false; }
			const ULONGLONG Want = SPFEI(SPEI_RECOGNITION) | SPFEI(SPEI_END_SR_STREAM) | SPFEI(SPEI_FALSE_RECOGNITION);
			C->SetInterest(Want, Want);
			if (FAILED(C->CreateGrammar(1, G.Out())) || FAILED(G->LoadDictation(nullptr, SPLO_STATIC)) || FAILED(G->SetDictationState(SPRS_ACTIVE))) { return false; }
			float Sum = 0.f;
			int32 Parts = 0;
			bool bEnd = false;
			const double Until = FPlatformTime::Seconds() + 12.0;
			while (!bEnd && FPlatformTime::Seconds() < Until)
			{
				C->WaitForNotifyEvent(400);
				SPEVENT Ev = {};
				ULONG Got = 0;
				while (C->GetEvents(1, &Ev, &Got) == S_OK && Got)
				{
					if (Ev.eEventId == SPEI_RECOGNITION && Ev.elParamType == SPET_LPARAM_IS_OBJECT && Ev.lParam)
					{
						ISpRecoResult* Res = reinterpret_cast<ISpRecoResult*>(Ev.lParam);
						LPWSTR W = nullptr;
						if (SUCCEEDED(Res->GetText(static_cast<ULONG>(SP_GETWHOLEPHRASE), static_cast<ULONG>(SP_GETWHOLEPHRASE), 1, &W, nullptr)) && W) { OutText += (OutText.IsEmpty() ? TEXT("") : TEXT(" ")) + FString(W); CoTaskMemFree(W); }
						SPPHRASE* Ph = nullptr;
						if (SUCCEEDED(Res->GetPhrase(&Ph)) && Ph) { Sum += Ph->Rule.SREngineConfidence; ++Parts; CoTaskMemFree(Ph); }
					}
					else if (Ev.eEventId == SPEI_END_SR_STREAM) { bEnd = true; }
					if (Ev.elParamType == SPET_LPARAM_IS_OBJECT && Ev.lParam) { reinterpret_cast<IUnknown*>(Ev.lParam)->Release(); }
					else if (Ev.elParamType == SPET_LPARAM_IS_POINTER && Ev.lParam) { CoTaskMemFree(reinterpret_cast<void*>(Ev.lParam)); }
					Ev = SPEVENT();
				}
			}
			G->SetDictationState(SPRS_INACTIVE);
			OutTongue = Prefer;
			OutSure = Parts ? Sum / Parts : 0.f;
			return !OutText.IsEmpty();
		}

	private:
		const FA9VoiceToken* Find(EA9Tongue T) const
		{
			const int32 Code = A9Voice::CodeOf(T);
			const FA9VoiceToken* E = Engines.FindByPredicate([Code](const FA9VoiceToken& X) { return X.Language == Code; });
			return E ? E : (T == EA9Tongue::English ? Engines.FindByPredicate([](const FA9VoiceToken& X) { return (X.Language & 0x3ff) == 0x09; }) : nullptr);
		}
		TArray<FA9VoiceToken> Engines;
	};
}

const TArray<FA9VoiceToken>& A9Voice::Installed()
{
	static TArray<FA9VoiceToken> V;
	static bool bRead = false;
	if (!bRead)
	{
		bRead = true;
		FCom Com;
		List(SPCAT_VOICES, false, V);
		List(TEXT("HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech_OneCore\\Voices"), true, V);
		for (const FA9VoiceToken& X : V) { UE_LOG(LogA9Voice, Display, TEXT("[A9] Kurulu ses: %s (0x%x%s)"), *X.Name, X.Language, X.bNew ? TEXT(", yeni") : TEXT("")); }
	}
	return V;
}

FA9Speech A9Voice::Speak(const FString& Text, const FA9VoiceToken& V, int32 Rate, float Pitch)
{
	FA9Speech R;
	const double Start = FPlatformTime::Seconds();
	FCom Com;
	TPtrOf<ISpVoice> Voice; TPtrOf<ISpObjectToken> Tk; TPtrOf<ISpStream> S; TPtrOf<IStream> M;
	if (FAILED(CoCreateInstance(CLSID_SpVoice, nullptr, CLSCTX_ALL, IID_ISpVoice, reinterpret_cast<void**>(Voice.Out())))) { R.Problem = TEXT("no speech service"); return R; }
	if (!Token(V.Id, Tk.Out()) || FAILED(Voice->SetVoice(Tk.P))) { R.Problem = TEXT("voice cannot be opened"); return R; }
	const WAVEFORMATEX F = Format(SpeechRate);
	if (FAILED(CreateStreamOnHGlobal(nullptr, 1, M.Out())) || FAILED(CoCreateInstance(CLSID_SpStream, nullptr, CLSCTX_ALL, IID_ISpStream, reinterpret_cast<void**>(S.Out()))) || FAILED(S->SetBaseStream(M.P, SPDFID_WaveFormatEx, &F)) || FAILED(Voice->SetOutput(S.P, 1))) { R.Problem = TEXT("no stream"); return R; }
	Voice->SetRate(FMath::Clamp(Rate, -10, 10));
	const FString Say = FString::Printf(TEXT("<pitch absmiddle=\"%d\"/>%s"), FMath::RoundToInt32(FMath::Clamp(Pitch, -10.f, 10.f)), *Xml(Text));
	if (FAILED(Voice->Speak(*Say, SPF_IS_XML, nullptr))) { R.Problem = TEXT("speaking failed"); return R; }
	STATSTG St = {};
	M->Stat(&St, STATFLAG_NONAME);
	const int32 N = static_cast<int32>(St.cbSize.QuadPart / 2);
	LARGE_INTEGER Zero = {};
	M->Seek(Zero, STREAM_SEEK_SET, nullptr);
	R.Pcm.SetNumZeroed(N);
	ULONG Got = 0;
	if (N) { M->Read(R.Pcm.GetData(), N * 2, &Got); }
	R.bOk = Got > 2000;
	R.Problem = R.bOk ? FString() : FString(TEXT("empty voice"));
	R.Seconds = FPlatformTime::Seconds() - Start;
	return R;
}

TSharedPtr<A9Voice::IRecogniser> A9Voice::Windows() { static TSharedPtr<IRecogniser> W = MakeShared<FWindowsEar>(); return W; }

// ---------------------------------------------------------------------------
// Mikrofon
// ---------------------------------------------------------------------------

TArray<FString> FA9Ear::Devices()
{
	TArray<FString> R;
	for (UINT i = 0; i < waveInGetNumDevs(); ++i) { WAVEINCAPSW C = {}; if (waveInGetDevCapsW(i, &C, sizeof(C)) == MMSYSERR_NOERROR) { R.Add(C.szPname); } }
	return R;
}

bool FA9Ear::Open(int32 Device, FString& Problem)
{
	if (Handle) { return true; }
	if (waveInGetNumDevs() == 0) { Problem = TEXT("No microphone found"); return false; }
	const WAVEFORMATEX F = Format(A9Voice::EarRate);
	HWAVEIN H = nullptr;
	const MMRESULT E = waveInOpen(&H, Device < 0 ? WAVE_MAPPER : static_cast<UINT>(Device), &F, 0, 0, CALLBACK_NULL);
	if (E != MMSYSERR_NOERROR) { Problem = E == MMSYSERR_ALLOCATED ? TEXT("Another program is using the microphone") : TEXT("Windows does not allow the microphone"); return false; }
	Buffer.SetNumZeroed(A9Voice::EarRate * 15);      // en uzun soru 15 sn
	WAVEHDR* D = new WAVEHDR();
	FMemory::Memzero(D, sizeof(WAVEHDR));
	D->lpData = reinterpret_cast<LPSTR>(Buffer.GetData());
	D->dwBufferLength = Buffer.Num() * 2;
	waveInPrepareHeader(H, D, sizeof(WAVEHDR));
	waveInAddBuffer(H, D, sizeof(WAVEHDR));
	waveInStart(H);
	Handle = H;
	Header = D;
	return true;
}

float FA9Ear::Level() const
{
	if (!Handle) { return 0.f; }
	MMTIME T = {};
	T.wType = TIME_SAMPLES;
	waveInGetPosition(static_cast<HWAVEIN>(Handle), &T, sizeof(T));
	const int32 At = FMath::Clamp(static_cast<int32>(T.wType == TIME_BYTES ? T.u.cb / 2 : T.u.sample), 0, Buffer.Num());
	double Sum = 0.0;
	const int32 From = FMath::Max(0, At - A9Voice::EarRate / 20);
	for (int32 i = From; i < At; ++i) { Sum += FMath::Square(Buffer[i] / 32768.0); }
	return At > From ? FMath::Clamp(static_cast<float>(FMath::Sqrt(Sum / (At - From)) * 6.0), 0.f, 1.f) : 0.f;
}

void FA9Ear::Close(TArray<int16>& Out)
{
	Out.Reset();
	if (!Handle) { return; }
	HWAVEIN H = static_cast<HWAVEIN>(Handle);
	WAVEHDR* D = static_cast<WAVEHDR*>(Header);
	waveInStop(H);
	waveInReset(H);
	const int32 N = FMath::Clamp(static_cast<int32>(D->dwBytesRecorded / 2), 0, Buffer.Num());
	waveInUnprepareHeader(H, D, sizeof(WAVEHDR));
	waveInClose(H);
	delete D;
	Handle = Header = nullptr;
	Out.Append(Buffer.GetData(), N);
	Buffer.Empty();
}
#else
const TArray<FA9VoiceToken>& A9Voice::Installed() { static TArray<FA9VoiceToken> V; return V; }
FA9Speech A9Voice::Speak(const FString&, const FA9VoiceToken&, int32, float) { return FA9Speech(); }
TSharedPtr<A9Voice::IRecogniser> A9Voice::Windows() { return nullptr; }
TArray<FString> FA9Ear::Devices() { return TArray<FString>(); }
bool FA9Ear::Open(int32, FString& Problem) { Problem = TEXT("No microphone support"); return false; }
float FA9Ear::Level() const { return 0.f; }
void FA9Ear::Close(TArray<int16>& Out) { Out.Reset(); }
#endif

FA9Ear::~FA9Ear() { TArray<int16> Drop; Close(Drop); }

const FA9VoiceToken* A9Voice::Pick(EA9Tongue T, EA9Speaker S)
{
	TArray<const FA9VoiceToken*> Mine;
	const int32 Code = CodeOf(T);
	for (const FA9VoiceToken& V : Installed()) { if (V.Language == Code || (T == EA9Tongue::English && (V.Language & 0x3ff) == 0x09)) { Mine.Add(&V); } }
	if (Mine.Num() == 0) { return nullptr; }
	// Houston erkek ses; kişiler kurulu seslere sırayla dağılır.
	Mine.StableSort([](const FA9VoiceToken& A, const FA9VoiceToken& B) { return !A.bFemale && B.bFemale; });
	return Mine[static_cast<int32>(S) % Mine.Num()];
}

void A9Voice::Radio(TArray<int16>& Pcm, float Quality)
{
	if (Pcm.Num() == 0) { return; }
	const float Rate = SpeechRate;
	// 350 Hz - 2,9 kHz: iki ikinci derece süzgeç
	struct FBiquad { float B0, B1, B2, A1, A2, X1 = 0, X2 = 0, Y1 = 0, Y2 = 0; float Run(float X) { const float Y = B0 * X + B1 * X1 + B2 * X2 - A1 * Y1 - A2 * Y2; X2 = X1; X1 = X; Y2 = Y1; Y1 = Y; return Y; } };
	auto Make = [Rate](float Hz, bool bLow)
	{
		const float W = UE_TWO_PI * Hz / Rate, C = FMath::Cos(W), A = FMath::Sin(W) / 1.414f, N = 1.f + A;
		FBiquad B;
		B.B0 = (bLow ? 1.f - C : 1.f + C) * 0.5f / N; B.B1 = (bLow ? 1.f - C : -(1.f + C)) / N; B.B2 = B.B0; B.A1 = -2.f * C / N; B.A2 = (1.f - A) / N;
		return B;
	};
	FBiquad High = Make(350.f, false), Low = Make(2900.f, true), HissCut = Make(1900.f, true);
	const int32 Lead = FMath::RoundToInt32(Rate * 0.30f), Tail = FMath::RoundToInt32(Rate * 0.28f), ToneN = FMath::RoundToInt32(Rate * 0.16f);
	TArray<int16> Out;
	Out.SetNumUninitialized(Lead + Pcm.Num() + Tail);
	FRandomStream Rng(1969);
	float Env = 0.f;
	const float Noise = FMath::Lerp(0.055f, 0.010f, FMath::Clamp(Quality, 0.f, 1.f));
	for (int32 i = 0; i < Out.Num(); ++i)
	{
		const int32 k = i - Lead;
		float X = k >= 0 && k < Pcm.Num() ? Pcm[k] / 32768.f : 0.f;
		X = Low.Run(High.Run(X));
		Env = FMath::Max(FMath::Abs(X), Env * 0.9996f);
		X *= 0.42f / FMath::Max(Env, 0.10f);                       // seviye eşitleme
		X = FMath::Tanh(X * 1.5f) * 0.62f;
		X += HissCut.Run(Rng.FRandRange(-1.f, 1.f)) * Noise;
		// Quindar tonları: açılış 2 525 Hz, kapanış 2 475 Hz
		if (i < ToneN) { X += 0.10f * FMath::Sin(UE_TWO_PI * 2525.f * i / Rate); }
		if (i >= Out.Num() - ToneN) { X += 0.10f * FMath::Sin(UE_TWO_PI * 2475.f * i / Rate); }
		Out[i] = static_cast<int16>(FMath::Clamp(X, -0.98f, 0.98f) * 32767.f);
	}
	Pcm = MoveTemp(Out);
}
