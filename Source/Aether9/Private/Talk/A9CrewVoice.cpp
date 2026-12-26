// A9CrewVoice.cpp

#include "Talk/A9CrewVoice.h"

#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Misc/Paths.h"
#include "Misc/ScopeLock.h"
#include "Serialization/Archive.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9CrewVoice, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarOn(TEXT("a9.SohbetSes"), 1, TEXT("Gemi sohbetinde kayıtlı sesler: 0 eski yol (Windows sesi), 1 kayıtlı."));

	struct FPlace { uint32 At = 0, Samples = 0; };
	struct FBook { bool bRead = false; int64 Base = 0; TMap<uint64, FPlace> Lines; };
	FBook GBooks[A9CrewVoice::Voices + 2];
	FCriticalSection GBookLock;

	FString PathOf(int32 Voice) { if (Voice == A9CrewVoice::Staff) { return FPaths::ProjectContentDir() / TEXT("Data/Voice/kadro.bin"); } if (Voice == A9CrewVoice::Tom) { return FPaths::ProjectContentDir() / TEXT("Data/Voice/tom.bin"); } return FPaths::ProjectContentDir() / FString::Printf(TEXT("Data/Voice/crew_%d.bin"), Voice); }

	FBook& Book(int32 Voice)
	{
		FBook& B = GBooks[FMath::Clamp(Voice, 0, A9CrewVoice::Voices + 1)];
		FScopeLock Guard(&GBookLock);
		if (B.bRead) { return B; }
		B.bRead = true;
		TUniquePtr<FArchive> F(IFileManager::Get().CreateFileReader(*PathOf(Voice), FILEREAD_Silent));
		if (!F) { return B; }
		uint8 Head[4] = {};
		uint32 Num = 0;
		F->Serialize(Head, 4);
		*F << Num;
		if (FMemory::Memcmp(Head, "A9V1", 4) != 0 || Num > 20000 || F->TotalSize() < 8 + static_cast<int64>(Num) * 16) { UE_LOG(LogA9CrewVoice, Warning, TEXT("[A9] Ses defteri bozuk: %d"), Voice); return B; }
		B.Lines.Reserve(Num);
		for (uint32 i = 0; i < Num; ++i) { uint64 K = 0; FPlace P; *F << K; *F << P.At; *F << P.Samples; B.Lines.Add(K, P); }
		B.Base = F->Tell();
		UE_LOG(LogA9CrewVoice, Display, TEXT("[A9] Mürettebat sesi %d: %d cümle"), Voice, B.Lines.Num());
		return B;
	}

	const int8 Turn[8] = { -1, -1, -1, -1, 2, 4, 6, 8 };
	const int16 Stride[89] = { 7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767 };

	/** IMA ADPCM: örnek başına dört bit. */
	void Unpack(const TArray<uint8>& In, int32 Samples, TArray<int16>& Pcm)
	{
		int32 Now = 0, Index = 0;
		Pcm.SetNumUninitialized(Samples);
		for (int32 i = 0; i < Samples; ++i)
		{
			const uint8 C = (i & 1) ? In[i >> 1] >> 4 : In[i >> 1] & 15;
			const int32 S = Stride[Index];
			int32 D = S >> 3;
			if (C & 4) { D += S; }
			if (C & 2) { D += S >> 1; }
			if (C & 1) { D += S >> 2; }
			Now = FMath::Clamp((C & 8) ? Now - D : Now + D, -32768, 32767);
			Index = FMath::Clamp(Index + Turn[C & 7], 0, 88);
			Pcm[i] = static_cast<int16>(Now);
		}
	}
}

uint64 A9CrewVoice::Key(const FString& Line)
{
	uint64 H = 0xcbf29ce484222325ull;
	const FTCHARToUTF8 U(*Line);
	for (int32 i = 0; i < U.Length(); ++i) { H = (H ^ static_cast<uint8>(U.Get()[i])) * 0x100000001b3ull; }
	return H;
}

int32 A9CrewVoice::VoiceOf(bool bFemale, int32 Person) { return (bFemale ? 2 : 0) + (FMath::Abs(Person) / 2) % 2; }

int32 A9CrewVoice::Count(int32 Voice) { return Book(Voice).Lines.Num(); }

bool A9CrewVoice::Has(const FString& Line, int32 Voice) { return CVarOn.GetValueOnAnyThread() > 0 && Book(Voice).Lines.Contains(Key(Line)); }

bool A9CrewVoice::Load(const FString& Line, int32 Voice, FA9Speech& Out)
{
	const FBook& B = Book(Voice);
	const FPlace* P = B.Lines.Find(Key(Line));
	if (!P || P->Samples == 0 || P->Samples > static_cast<uint32>(A9Voice::SpeechRate) * 90) { return false; }
	TUniquePtr<FArchive> F(IFileManager::Get().CreateFileReader(*PathOf(Voice), FILEREAD_Silent));
	const int32 Bytes = static_cast<int32>((P->Samples + 1) / 2);
	if (!F || B.Base + P->At + Bytes > F->TotalSize()) { return false; }
	TArray<uint8> Raw;
	Raw.SetNumUninitialized(Bytes);
	F->Seek(B.Base + P->At);
	F->Serialize(Raw.GetData(), Bytes);
	Unpack(Raw, static_cast<int32>(P->Samples), Out.Pcm);
	Out.Seconds = static_cast<double>(P->Samples) / A9Voice::SpeechRate;
	Out.bOk = true;
	return true;
}

bool A9CrewVoice::SelfTest(FString& Out)
{
	// Anahtar, dosyayı yazan Python ile aynı olmalı.
	const bool bKey = Key(TEXT("Coffee.")) == 0xef209c478f9bbb7dull;
	bool bOk = bKey;
	int32 Checked = 0;
	for (int32 v = 0; v < Voices; ++v)
	{
		FA9Speech S;
		Out += FString::Printf(TEXT("%d: %d cümle  "), v, Count(v));
		if (Count(v) == 0) { continue; }
		const bool bLine = Load(TEXT("Coffee."), v, S);
		int32 Top = 0;
		for (const int16 X : S.Pcm) { Top = FMath::Max(Top, FMath::Abs(static_cast<int32>(X))); }
		bOk &= bLine && S.Seconds > 0.2 && S.Seconds < 2.5 && Top > 3000 && Top < 32767;
		++Checked;
	}
	Out += FString::Printf(TEXT("anahtar %d, açılan ses %d"), bKey, Checked);
	return bOk && Checked > 0;
}
