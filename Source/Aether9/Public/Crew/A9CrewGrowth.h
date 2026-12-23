// A9CrewGrowth.h
// Mürettebatın gelişimi: program günü, kurslar, usta-çırak eğitimi, deneyim defteri, beceri tazeliği, uçuş sertifikası.
// Deneyim yalnız gerçek olaydan gelir (iniş, kenetlenme, örnek, arıza, kurs); geçen süre deneyim vermez.
// Süreler ve eşikler oyun soyutlamasıdır; gerçek bir eğitim programının ölçüsü değildir (Documentation/CREW_CENTER.md).
#pragma once

#include "CoreMinimal.h"
#include "Crew/A9CrewCenter.h"

enum class EA9CrewDeed : uint8 { Course, Refresher, Taught, Launch, Docking, Landing, Return, Samples, Fault, HealthWatch, AirWatch, Command, Count };
enum class EA9Ready : uint8 { Current, Due, Lapsed };

/** Görevde yapılan bir iş; hangi görev yerinin hangi becerisini geliştirdiği kural tablosundadır. */
struct FA9CrewTask { EA9CrewDeed Deed; int32 Result = 1; };

struct FA9CoursePlan
{
	FString Refused;         // boşsa kurs açılabilir
	float Days = 0.f;
	int32 To = 0;            // bitince ulaşılacak düzey
	bool bRefresher = false;
};

namespace A9Crew
{
	constexpr int32 SubjectBasic = 10, SubjectMission = 11, Seats = 4, EventCap = 800, FlightCap = 200;

	AETHER9_API double Day(const FA9CrewFile& F);
	/** Biten kursları işler. */
	AETHER9_API void Sync(FA9CrewFile& F);
	/** Üs yokken bir hafta geçirir. */
	AETHER9_API bool Pass(FA9CrewFile& F, double Days);
	/** Kaydın içindeki üs saati: kurulduysa program saatini o ilerletir. */
	AETHER9_API bool BaseRuns();

	/** Başlangıç düzeyi + öğrenilen. Deneyim hiç azalmaz. */
	AETHER9_API int32 Level(const FA9CrewFile& F, int32 Person, int32 Skill);
	/** Bir sonraki düzeye kadar olan yolun oranı. */
	AETHER9_API float Progress(const FA9CrewFile& F, int32 Person, int32 Skill);
	AETHER9_API EA9Ready Ready(const FA9CrewFile& F, int32 Person, int32 Skill);
	/** Şu an işte kullanılabilecek düzey: tazeliği geçmişse bir alt düzey. */
	AETHER9_API int32 Working(const FA9CrewFile& F, int32 Person, int32 Skill);
	AETHER9_API const TCHAR* ReadyName(EA9Ready R);
	AETHER9_API const TCHAR* DeedName(EA9CrewDeed D);

	AETHER9_API const FA9CrewCourse* CourseOf(const FA9CrewFile& F, int32 Person);
	/** Kursta ya da birine ders veriyor. */
	AETHER9_API bool Busy(const FA9CrewFile& F, int32 Person);
	AETHER9_API TArray<int32> Mentors(const FA9CrewFile& F, int32 Person, int32 Skill);
	AETHER9_API FA9CoursePlan Plan(const FA9CrewFile& F, int32 Person, int32 Subject, int32 Mentor);
	AETHER9_API bool Enrol(FA9CrewFile& F, int32 Person, int32 Subject, int32 Mentor);
	/** İki ekibin ortak eğitimi: sıradaki aşama; -1 hepsi tamam. */
	AETHER9_API int32 NextStage(const FA9CrewFile& F);
	AETHER9_API int32 EnrolAll(FA9CrewFile& F);
	/** Sertifika için eksikler; boşsa imzalanabilir. */
	AETHER9_API TArray<FString> CertifyNeeds(const FA9CrewFile& F);
	AETHER9_API bool Certify(FA9CrewFile& F);

	/** Bu görev yerinde uçacak kişi: asıl kişi kurstaysa yedeği; yoksa -1. Sertifikasız ekip uçmaz. */
	AETHER9_API int32 Flying(const FA9CrewFile& F, int32 Post);
	/** Uçuş bitti: kayıt ve deneyim. Dönüş: uçuş numarası, ekip uçmadıysa 0. */
	AETHER9_API int32 FlightDone(FA9CrewFile& F, const FString& Title, int32 Points, bool bPassed, float Hours, const TArray<FA9CrewTask>& Tasks);
	/** Etkin kayıt için, görev puanlamasından. */
	AETHER9_API FString Report(const FString& Title, int32 Points, bool bPassed, float Hours, const TArray<FA9CrewTask>& Tasks);
	AETHER9_API FString Lesson(const FA9CrewFile& F, const FA9CrewFlight& Flight, int32 Person);
	/** Görevine göre önerilen eğitim: tazeliği geçen ya da en düşük gerekli beceri. */
	AETHER9_API int32 Advice(const FA9CrewFile& F, int32 Person);

	AETHER9_API int32 FlightsOf(const FA9CrewFile& F, int32 Person, bool bPassedOnly);
	AETHER9_API const TCHAR* StageName(const FA9CrewFile& F, int32 Person);
	/** Uçuş geçmişinden çıkan meslek unvanı; yoksa boş. */
	AETHER9_API const TCHAR* RankName(const FA9CrewFile& F, int32 Person);
	/** Adlı sertifikalar: kayıttan çıkar, ayrıca saklanmaz. Süre değil, eğitim + yapılmış iş ister. */
	struct FPaper { const TCHAR* Name; bool bHeld; const TCHAR* Need; };
	AETHER9_API TArray<FPaper> Papers(const FA9CrewFile& F, int32 Person);
	/** Kolay düzeyde yardımcı pilotun sigortayı kapatma süresi, sn. */
	AETHER9_API float BreakerSeconds();
	/** Görev başındaki kişinin soyadı; sertifikalı ekip yoksa boş. */
	AETHER9_API FString OnDuty(EA9CrewPost Post);
	/** Görev başındaki kişinin bu işteki düzeyi; kimse yoksa Else. */
	AETHER9_API int32 DutyLevel(EA9CrewPost Post, EA9Skill Skill, int32 Else);
	/** Mühendis belirtiyi ne kadar erken görür: oyuncunun karar süresi, sn (25-45). */
	AETHER9_API float NoticeSeconds();
	/** Üste yapılan iş deneyim defterine girer (uçuş dışı). */
	AETHER9_API void BaseWork(EA9CrewDeed Deed, int32 Result);
	AETHER9_API bool GrowthTest(FString& Out);
}
