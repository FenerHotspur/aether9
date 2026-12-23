// A9CrewCenter.h
// Astronot personel ve mürettebat seçimi: 24 kurgusal aday, altı görev yeri, asıl ve yedek ekip.
// Uyum için tek bir puan YOKTUR: gizli özellikler yalnız gözlem raporu cümlelerine dönüşür.
// Kişiler Kaynak_Varliklar/Ekip/adaylar.txt'den üretilir (Tools/a9_ekip.py). Konsol: a9.Aday durum | doldur | bosalt | imzala
#pragma once

#include "CoreMinimal.h"
#include "Crew/A9CrewFile.h"

enum class EA9Skill : uint8 { Pilot, Navigation, Electrical, Mechanical, Computer, LifeSupport, Science, Repair, Medical, Robotics, Count };
enum class EA9CrewPost : uint8 { Commander, Pilot, Engineer, Medical, Science, LifeSupport, Count };

struct FA9Candidate
{
	const TCHAR* Name;
	int32 Age;
	const TCHAR* Nation;
	const char* Skill;       // EA9Skill sırası, '0'..'4'
	const char* Trait;       // denge, dayanma, ekip, dar yer, çözüm, önderlik, izleme, iletişim; ekranda sayı olarak gösterilmez
	int32 JetHours, OrbitDays, Command, English;
	const TCHAR* Languages;
	int32 Medical;           // ön tarama: 0 kabul, 1 gözlükle kabul, 2 kısa görev, 3 karar bekliyor
	int32 Unit;              // birlikte çalışmış olanlar aynı numarayı taşır
	const TCHAR *Job, *School, *Past, *Good, *Limit, *Seen;
};

struct FA9CrewNote { FString Who, Text; bool bGood = false; };

/** Bir ekibin uçuşa uygunluğu: eksikler ve yalnız bir kişinin bildiği işler. */
struct FA9CrewCheck
{
	TArray<FString> Missing;
	TArray<EA9Skill> None, Single;
	int32 People = 0;
	bool Ready() const { return Missing.Num() == 0; }
};

namespace A9Crew
{
	constexpr int32 Posts = static_cast<int32>(EA9CrewPost::Count), Skills = static_cast<int32>(EA9Skill::Count), MinCrew = 4, MaxPosts = 2;

	AETHER9_API const TArray<FA9Candidate>& People();
	/** Kütüğe girdiği günkü düzey; güncel düzey Level() (A9CrewGrowth.h). */
	AETHER9_API int32 SkillOf(int32 Person, EA9Skill S);
	AETHER9_API const TCHAR* SkillName(int32 S);
	AETHER9_API const TCHAR* LevelName(int32 Level);
	AETHER9_API const TCHAR* PostName(int32 Post);
	/** Görev yerinin istediği. */
	AETHER9_API const TCHAR* PostNeed(int32 Post);
	AETHER9_API const TCHAR* MedicalName(int32 Status);
	/** 2 yeterli, 1 çapraz eğitimle yardımcı olabilir (o göreve atanamaz), 0 uygun değil. */
	AETHER9_API int32 Fit(const FA9CrewFile& F, int32 Person, int32 Post);

	AETHER9_API FA9CrewFile* File();
	AETHER9_API int32 At(const FA9CrewFile& F, bool bBackup, int32 Post);
	/** Kurala uyuyorsa atar (Person -1 = boşalt) ve imzayı siler. */
	AETHER9_API bool Assign(FA9CrewFile& F, bool bBackup, int32 Post, int32 Person);
	AETHER9_API bool MayTake(const FA9CrewFile& F, bool bBackup, int32 Post, int32 Person);
	AETHER9_API TArray<int32> Members(const FA9CrewFile& F, bool bBackup);
	AETHER9_API FA9CrewCheck Check(const FA9CrewFile& F, bool bBackup);
	AETHER9_API TArray<FA9CrewNote> Notes(const TArray<int32>& Crew);
	AETHER9_API bool Sign(FA9CrewFile& F);
	AETHER9_API bool IsSigned(const FA9CrewFile& F);
	AETHER9_API const TCHAR* StatusOf(const FA9CrewFile& F, int32 Person);
	/** Menü satırının açıklaması. */
	AETHER9_API FString Summary();
	AETHER9_API void Changed();
	AETHER9_API bool SelfTest(FString& Out);
}
