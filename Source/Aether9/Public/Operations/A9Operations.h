// A9Operations.h
// Görev merkezinin kuralları: sekiz görev, kilitler, ödüller, oda aşaması, uçuş defteri. Sayılar A9NavProblem ve A9OrbitMath içindedir.
#pragma once

#include "CoreMinimal.h"
#include "Operations/A9NavProblem.h"

struct FA9BaseRecord;

struct FA9NavInput { const TCHAR* Name; const TCHAR* Unit; double Min, Max, Step, Start; int32 Dec; };

struct FA9NavAsk { const TCHAR* Ask; const TCHAR* Formula; const TCHAR* Unit; double TolPct; int32 Sets; };   // Sets: yanıt bu girdiyi doldurur, yoksa -1

struct FA9NavMission
{
	const TCHAR* Code;
	const TCHAR* Title;
	const TCHAR* Order;          // ne yapılacak
	const TCHAR* History;        // gerçek tarih
	const TCHAR* Model;          // hesabın ne kadarı gerçek
	const TCHAR* Idea;
	const TCHAR* IdeaText;
	float Reward;
	TArray<FA9NavInput> In;
	TArray<FA9NavAsk> Ask;
};

struct FA9NavLine { FString Name, Value; int32 Mood = 0; };   // 0 düz, 1 iyi, 2 kötü

namespace A9Ops
{
	constexpr int32 N = A9Nav::ProblemCount, LastStage = 2;   // LastStage: modeli yapılmış son aşama
	AETHER9_API const TArray<FA9NavMission>& Missions();
	/** Kolay Sürüş: hesap yerine zamanlama. Bir değer kendi kendine akar, oyuncu doğru anda tek tuşa basar; sonucu yine aynı hesap verir. */
	struct FGame { int32 Axis; bool bDown; const TCHAR* Goal; const TCHAR* Verb; };
	AETHER9_API const FGame& Game(int32 Mission);
	/** Bu not oyunu kazandırır mı (iki görevde "yeter" yetmez: pencerenin bir ucu olmalı). */
	AETHER9_API bool GameWon(int32 Mission, int32 Grade);
	AETHER9_API FString GameTrouble(int32 Mission, const A9Nav::FOut& R);
	/** Öteki değerleri en geniş pencereyi verecek biçimde seçer. Dönüş: pencere var. [Lo, Hi] planın yürüdüğü aralık, [From, To] akış aralığı. */
	AETHER9_API bool SetUpGame(int32 Mission, const A9Nav::FWorld& W, double* X, double& Lo, double& Hi, double& From, double& To);
	/** Oyunun takvimi: üs 1 Mart 2029'da kuruldu. */
	AETHER9_API double Today(const FA9BaseRecord& B);
	AETHER9_API FString DateText(double Days);
	AETHER9_API A9Nav::FWorld World(const FA9BaseRecord& B);

	/** Boş = açık; dolu = eksik koşul. */
	AETHER9_API FString Locked(const FA9BaseRecord& B, int32 Mission);
	AETHER9_API int32 Best(const FA9BaseRecord& B, int32 Mission);
	AETHER9_API int32 DoneCount(const FA9BaseRecord& B);
	/** Koşulları tamam olan aşama (en çok LastStage). */
	AETHER9_API int32 StageReady(const FA9BaseRecord& B);
	AETHER9_API const TCHAR* StageName(int32 Stage);
	AETHER9_API FString NextStage(const FA9BaseRecord& B);

	AETHER9_API FString Trouble(int32 Mission, const A9Nav::FOut& R);
	AETHER9_API void Readout(int32 Mission, const double* X, const A9Nav::FOut& R, const A9Nav::FWorld& W, TArray<FA9NavLine>& Out);
	/** Sonucu işler: defter, not, ödül, kavram. Dönüş: verilen ödül. */
	AETHER9_API float Commit(FA9BaseRecord& B, int32 Mission, int32 Mode, const double* X, const A9Nav::FOut& R);
	/** Kargo uçuşu bu rotayla kaç saat sürer, standart rotaya göre kaç M fazla tutar. */
	AETHER9_API float CargoHours(const FA9BaseRecord& B);
	AETHER9_API float CargoExtra(const FA9BaseRecord& B);
	AETHER9_API bool SelfTest(FString& OutText);
	/** Oyuncu tüpün başında yazıyor: tek harfli genel kısayollar (menü M, radyo J ve U) susar. */
	AETHER9_API extern bool bKeyboardBusy;
}
