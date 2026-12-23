// A9CrewFile.h
// Mürettebatın kalıcı kaydı: atama, eğitim, deneyim ve uçuş geçmişi. FA9CareerFile'ın içindedir (uçuş günlüğü kaydı);
// ayrı kayıt sistemi yoktur. Alanlar yalnız eklenir, aday sırası değişmez.
#pragma once

#include "CoreMinimal.h"
#include "A9CrewFile.generated.h"

/** Bir kişinin öğrendikleri; başlangıç düzeyi aday tablosundadır. Diziler EA9Skill sırasındadır. */
USTRUCT()
struct AETHER9_API FA9CrewGrowth
{
	GENERATED_BODY()
	UPROPERTY() TArray<float> Learned;
	/** Becerinin son kullanıldığı program günü. */
	UPROPERTY() TArray<float> Used;
	/** Gerçek görevde başarıyla yapılan işler. */
	UPROPERTY() TArray<int32> Done;
	/** 0 yok, 1 temel eğitim, 2 görev eğitimi. */
	UPROPERTY() uint8 Stage = 0;
	UPROPERTY() float TrainingDays = 0.f;
};

/** Süren kurs. */
USTRUCT()
struct AETHER9_API FA9CrewCourse
{
	GENERATED_BODY()
	UPROPERTY() uint8 Person = 0;
	/** 0-9 beceri, 10 temel eğitim, 11 görev eğitimi. */
	UPROPERTY() uint8 Subject = 0;
	/** Öğreten ekip arkadaşı; -1 merkez eğitmeni. */
	UPROPERTY() int32 Mentor = -1;
	UPROPERTY() float Start = 0.f;
	UPROPERTY() float Days = 0.f;
	UPROPERTY() bool bRefresher = false;
};

/** Deneyim defterinin bir satırı. */
USTRUCT()
struct AETHER9_API FA9CrewEvent
{
	GENERATED_BODY()
	UPROPERTY() float Day = 0.f;
	UPROPERTY() uint8 Person = 0;
	UPROPERTY() uint8 Skill = 0;
	/** EA9CrewDeed. */
	UPROPERTY() uint8 Deed = 0;
	/** 0 başarısız, 1 tamam, 2 temiz iş. */
	UPROPERTY() uint8 Result = 1;
	UPROPERTY() float Gain = 0.f;
	/** Uçuş numarası; kurslarda 0. */
	UPROPERTY() int32 Flight = 0;
};

USTRUCT()
struct AETHER9_API FA9CrewFlight
{
	GENERATED_BODY()
	UPROPERTY() int32 Number = 0;
	UPROPERTY() float Day = 0.f;
	UPROPERTY() float Hours = 0.f;
	UPROPERTY() FString Title;
	UPROPERTY() int32 Points = 0;
	UPROPERTY() bool bPassed = false;
	/** Görev yerine göre uçan kişiler (yedek girdiyse o); -1 yok. */
	UPROPERTY() TArray<int32> Crew;
};

/** Gemide geçen bir konuşma: kimler, hangi gün, oyuncu ne dedi. Her konuşmanın yalnız sonuncusu saklanır. */
USTRUCT()
struct AETHER9_API FA9ShipMoment
{
	GENERATED_BODY()
	UPROPERTY() FString Scene;
	UPROPERTY() FString Topic;
	UPROPERTY() FString Roles;
	UPROPERTY() TArray<int32> Cast;
	UPROPERTY() float Day = 0.f;
	UPROPERTY() uint8 Choice = 0;
};

/** İki kişi arasındaki yakınlık, -10..10; -1 oyuncu. Ekranda sayı olarak gösterilmez. */
USTRUCT()
struct AETHER9_API FA9ShipBond
{
	GENERATED_BODY()
	UPROPERTY() int32 A = -1;
	UPROPERTY() int32 B = -1;
	UPROPERTY() float Value = 0.f;
};

USTRUCT()
struct AETHER9_API FA9ShipLife
{
	GENERATED_BODY()
	UPROPERTY() TArray<FA9ShipMoment> Moments;
	UPROPERTY() TArray<FA9ShipBond> Bonds;
};

USTRUCT()
struct AETHER9_API FA9CrewFile
{
	GENERATED_BODY()
	/** Altı görev yeri: A9Crew::People() sırası, boşsa -1. Bir kişi en çok iki görevi üstlenir. */
	UPROPERTY() TArray<int32> Prime;
	UPROPERTY() TArray<int32> Backup;
	/** Oyuncunun imzaladığı gün; ekip değişince silinir. */
	UPROPERTY() FDateTime Signed = FDateTime(0);
	/** Uçuş sertifikası; ekip değişince silinir. */
	UPROPERTY() bool bCertified = false;

	/** Program günü = Extra + BaseDay. Üs kurulduysa zamanı yalnız üs ilerletir. */
	UPROPERTY() double Extra = 0.0;
	UPROPERTY() double BaseDay = 0.0;
	UPROPERTY() TArray<FA9CrewGrowth> Growth;
	UPROPERTY() TArray<FA9CrewCourse> Courses;
	UPROPERTY() TArray<FA9CrewEvent> Events;
	UPROPERTY() TArray<FA9CrewFlight> Flights;
	UPROPERTY() int32 FlightCount = 0;
	UPROPERTY() FA9ShipLife Life;
};
