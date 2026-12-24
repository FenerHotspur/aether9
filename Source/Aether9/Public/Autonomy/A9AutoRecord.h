// A9AutoRecord.h
// Otonom çalışmanın kalıcı kaydı: üs kaydının içindedir, ayrı kayıt sistemi yoktur. Alanlar yalnız eklenir.
#pragma once

#include "CoreMinimal.h"
#include "Autonomy/A9MarsSite.h"
#include "A9AutoRecord.generated.h"

USTRUCT()
struct FA9AutoTask
{
	GENERATED_BODY()
	UPROPERTY() int32 Id = 0;
	UPROPERTY() uint8 Job = 0;               // A9Auto::EJob
	UPROPERTY() int32 Arg = 0;
	UPROPERTY() int32 Who = -1;              // A9Auto::EWorker; -1 bekliyor
	UPROPERTY() float Done = 0.f;            // saat
	UPROPERTY() float Need = 1.f;
	UPROPERTY() float Rank = 0.f;
	UPROPERTY() bool bFirst = false;         // oyuncu öne aldı
};

USTRUCT()
struct FA9AutoWorker
{
	GENERATED_BODY()
	UPROPERTY() int32 Task = 0;              // görev no; 0 = yok
	UPROPERTY() int32 Jobs = 0;              // bitirdiği iş
	UPROPERTY() float Hours = 0.f;
	UPROPERTY() bool bStopped = false;
	/** Son biten iş: mürettebat onu bir kez anlatır. 255 = anlatacak bir şey yok. */
	UPROPERTY() uint8 LastJob = 255;
	UPROPERTY() int32 LastArg = 0;
	UPROPERTY() double LastAt = 0.0;
};

USTRUCT()
struct FA9AutoRecord
{
	GENERATED_BODY()
	/** 0: daha ayarlanmadı (kurallar çalışmaz), 1: açık, 2: oyuncu kapattı, 3: acil durdurma. */
	UPROPERTY() uint8 Mode = 0;
	UPROPERTY() uint8 Goal = 0;              // A9Auto::EGoal
	UPROPERTY() uint8 Limits = 0;            // A9Auto::ELimit bitleri
	UPROPERTY() int32 NextId = 1;
	UPROPERTY() TArray<FA9AutoTask> Tasks;
	UPROPERTY() TArray<FA9AutoWorker> Workers;
	/** Oyuncunun iptal ettikleri: iş anahtarı ve yeniden denenebileceği saat. */
	UPROPERTY() TArray<int32> MuteKey;
	UPROPERTY() TArray<double> MuteTill;
	/** Ne, kim, niçin: en yenisi sonda. */
	UPROPERTY() TArray<FString> Log;
	UPROPERTY() int32 Finished = 0;
	/** Günlük özet için önceki günün değerleri. */
	UPROPERTY() double DayAt = 0.0;
	UPROPERTY() int32 DayJobs = 0;
	UPROPERTY() float DayDug = 0.f;
	UPROPERTY() float DayScience = 0.f;
	UPROPERTY() FA9MarsSiteRecord Mars;
	UPROPERTY() int32 ToldStorm = 0;         // anlatılan son Mars fırtınası
	/** Kaydedilmez: üs sahnesi açık mı; sahnenin yer bulması istenen yapı. */
	bool bLive = false;
	int32 PlaceWish = -1;
};
