// A9TalkMind.cpp

#include "Talk/A9TalkMind.h"

#include "Operations/A9OrbitMath.h"

namespace
{
	using L = EA9Tongue;
	const TCHAR* Say(L T, const TCHAR* En, const TCHAR* Da, const TCHAR* Tr) { return T == L::Danish ? Da : (T == L::Turkish ? Tr : En); }

	/** Küçük harf ve ayrık sözcükler. Türkçe büyük İ ve I ayrı ele alınır. */
	FString Clean(const FString& In)
	{
		FString S = TEXT(" ");
		for (TCHAR C : In)
		{
			if (C == 0x0130) { C = TEXT('i'); }
			C = FChar::ToLower(C);
			if (C == 0x0307) { continue; }
			S.AppendChar(FChar::IsAlnum(C) || C > 0x7f ? C : TEXT(' '));
		}
		S += TEXT(" ");
		while (S.ReplaceInline(TEXT("  "), TEXT(" ")) > 0) {}
		return S;
	}
	/** "a|b c" listesinden kaç tanesi geçiyor; baştaki boşluk sözcük başını, sondaki boşluk sözcük sonunu ister. */
	int32 Hits(const FString& S, const TCHAR* List)
	{
		TArray<FString> W;
		FString(List).ParseIntoArray(W, TEXT("|"));
		int32 N = 0;
		for (const FString& X : W) { N += S.Contains(X, ESearchCase::CaseSensitive) ? 1 + X.Len() / 7 : 0; }
		return N;
	}
	/** Ondalık ayracı dile göre. */
	FString Num(double V, int32 Dec, L T)
	{
		FString S = Dec == 0 ? FString::Printf(TEXT("%.0f"), V) : (Dec == 1 ? FString::Printf(TEXT("%.1f"), V) : FString::Printf(TEXT("%.2f"), V));
		if (T != L::English) { S.ReplaceInline(TEXT("."), TEXT(",")); }
		return S;
	}
	FString Pct(float V, L T) { const FString N = Num(V * 100.f, 0, T); return T == L::Turkish ? FString(TEXT("yüzde ")) + N : N + Say(T, TEXT(" percent"), TEXT(" procent"), TEXT("")); }
	FString Put(const TCHAR* Text, std::initializer_list<FString> V)
	{
		FString S(Text);
		int32 i = 1;
		for (const FString& X : V) { S.ReplaceInline(*FString::Printf(TEXT("{%d}"), i++), *X); }
		return S;
	}

	struct FWords { EA9Topic T; const TCHAR* W[3]; };
	const FWords Words[] = {
		{ EA9Topic::LoseA, { TEXT(" lose bus a | lost bus a | without bus a | bus a fail| bus a die| bus a go"), TEXT(" mister bus a | taber bus a | uden bus a | bus a svigt| bus a fejl| bus a dør"), TEXT(" bus a yı kaybed| bus a kaybol| bus a gider| bus a arıza| a barasını kaybed| a barası gider| bus a olmadan| a barası olmadan| bus a yı kaybet") } },
		{ EA9Topic::LoseB, { TEXT(" lose bus b | lost bus b | without bus b | bus b fail| bus b die| bus b go"), TEXT(" mister bus b | taber bus b | uden bus b | bus b svigt| bus b fejl| bus b dør"), TEXT(" bus b yi kaybed| bus b kaybol| bus b gider| bus b arıza| b barasını kaybed| b barası gider| bus b olmadan| b barası olmadan| bus b yi kaybet") } },
		{ EA9Topic::ReachMars, { TEXT(" reach mars| get to mars| fly to mars| go to mars| trip to mars"), TEXT(" nå mars| til mars| nå til mars"), TEXT(" mars a ulaş| mars a gid| marsa ulaş| marsa gid| mars a var| marsa var| mars yolculu") } },
		{ EA9Topic::Meteorite, { TEXT(" meteorite| meteor | nickel| extract| ore | minerals| valuable"), TEXT(" meteorit| nikkel| udvind| malm| mineral| værdifuld"), TEXT(" göktaş| gök taş| nikel| cevher| mineral| değerli maden| çıkarabilir") } },
		{ EA9Topic::Simple, { TEXT(" simpler| simple | easier| in plain| don t understand"), TEXT(" enklere| simplere| lettere at forstå| forstår ikke| nemmere"), TEXT(" daha basit| basitçe| basit anlat| anlamadım| sadeleştir| daha kolay") } },
		{ EA9Topic::Again, { TEXT(" say again| repeat| once more"), TEXT(" gentag| sig det igen| en gang til"), TEXT(" tekrar et| tekrarla| bir daha söyle| tekrar söyle") } },
		{ EA9Topic::Wait, { TEXT(" wait | hold on| another question"), TEXT(" vent | øjeblik| et spørgsmål mere| endnu et spørgsmål"), TEXT(" bekle| bir dakika| bir sorum daha| başka bir soru") } },
		{ EA9Topic::Memory, { TEXT(" remember| yesterday| what happened| last time| history| failure we had| happened before"), TEXT(" husker| i går| hvad skete| sidste gang| historie| fejlen vi havde"), TEXT(" hatırl| dün | ne oldu| ne olmuştu| geçen sefer| geçmiş| yaşadığımız") } },
		{ EA9Topic::Act, { TEXT(" switch on| switch off| turn on| turn off| shut down| fire the| open the valve| start the engine"), TEXT(" tænd | sluk | start motoren| luk ned| åbn ventil"), TEXT(" kapat | kapatır| aç | motoru çalıştır| ateşle| vanayı") } },
		{ EA9Topic::Fuel, { TEXT(" fuel| propellant| how long can we burn| tank level"), TEXT(" brændstof| drivmiddel| brænde| tankene"), TEXT(" yakıt| yakıd| itici madde") } },
		{ EA9Topic::Oxygen, { TEXT(" oxygen| o2 | air left| breathe| breathing| cabin air"), TEXT(" ilt| oxygen| o2 | luft| trække vejret"), TEXT(" oksijen| o2 | hava kal| solu| nefes| kabin hava") } },
		{ EA9Topic::Power, { TEXT(" power| electric| battery| batteries| bus a | bus b | volt| amps| anomaly"), TEXT(" strøm| elektri| batteri| bus a | bus b | volt| anomali"), TEXT(" elektri| güç | gücü| akü| batarya| pil | bus a | bus b | a barası| b barası| volt") } },
		{ EA9Topic::Heat, { TEXT(" temperature| hot | heat| cooling| thermal| cold "), TEXT(" temperatur| varm| køling| kold| termisk"), TEXT(" sıcaklı| ısı| soğut| sıcak | soğuk| derece") } },
		{ EA9Topic::Link, { TEXT(" radio| signal| antenna| delay| communication| hear us| hear me"), TEXT(" radio| signal| antenne| forsinkelse| kommunikation| høre os| høre mig"), TEXT(" telsiz| sinyal| anten| gecikme| iletişim| duyuyor| haberleşme") } },
		{ EA9Topic::Flight, { TEXT(" altitude| how high| speed| velocity| how fast| descent rate| sink rate| orbit"), TEXT(" højde| hvor højt| fart| hastighed| hvor hurtigt| synkehastighed| kredsløb| bane "), TEXT(" irtifa| yüksekli| ne kadar yüksek| hız| alçalma| yörünge") } },
		{ EA9Topic::Ship, { TEXT(" itv| mars ship| mars vessel| shipyard| spaceship in orbit"), TEXT(" itv| marsskib| mars skib| værft"), TEXT(" itv| mars gemisi| mars mekiği| tersane") } },
		{ EA9Topic::Base, { TEXT(" base | moonbase| buildings| habitat"), TEXT(" base | basen| månebase| bygninger| habitat"), TEXT(" üs | üssü| üste | binalar| yapılar") } },
		{ EA9Topic::Objective, { TEXT(" next| objective| supposed to do| what do we do| what should| tomorrow| task| plan "), TEXT(" næste| opgave| skal vi| skal jeg| hvad nu| i morgen| plan"), TEXT(" sırada| görev| ne yapma| ne yapaca| yarın| şimdi ne| plan") } },
		{ EA9Topic::Time, { TEXT(" what time| date | what day| mission time| clock"), TEXT(" klokken| dato| hvilken dag| missionstid"), TEXT(" saat kaç| tarih| hangi gün| günlerden| görev zamanı") } },
		{ EA9Topic::Health, { TEXT(" health| feel sick| tired| heart rate| medical| dizzy"), TEXT(" helbred| syg | træt| puls| svimmel"), TEXT(" sağlı| hasta | yorgun| nabız| başım dön| tıbbi") } },
		{ EA9Topic::Status, { TEXT(" status| how are we| everything ok| are we ok| report| how is the ship| how do we look"), TEXT(" status| hvordan går| alt i orden| er vi okay| rapport| hvordan ser det ud"), TEXT(" durum| nasıl gidiyor| her şey yolunda| rapor| nasıl görünüyor") } },
		{ EA9Topic::Who, { TEXT(" who are you| who is this| your name| your job"), TEXT(" hvem er du| hvem taler| hvad hedder du| dit job"), TEXT(" sen kimsin| kimsin| kim konuşuyor| adın ne| adınız ne| görevin ne") } },
		{ EA9Topic::Thanks, { TEXT(" thank| thanks| good work"), TEXT(" tak | tak| godt arbejde"), TEXT(" teşekkür| sağ ol| sağol| iyi iş") } },
		{ EA9Topic::Greeting, { TEXT(" hello| hi | good morning| good evening| do you read| come in"), TEXT(" hej| goddag| godmorgen| godaften| kan i høre| hører i"), TEXT(" merhaba| selam| günaydın| iyi akşamlar| beni duyuyor") } } };

	const TCHAR* const Common[3] = {
		TEXT(" the | is | are | what | how | we | you | do | can | our | much | please | why | and | if | in | long | many | need | this | that | have | your | happens "),
		TEXT(" er | og | det | den | hvad | hvor | hvordan | vi | jeg | du | ikke | har | kan | vores | meget | med | til | på | af | en | et | hvis | skal | lang | mange | så | denne | igen "),
		TEXT(" ne | nasıl | mı | mi | mu | mü | bir | ve | bu | var | yok | kadar | neden | biz | ben | sen | için | olur | kaç | nedir | şu | anda | bizim | misin | mısın | daha | eğer | kaldı | değil ") };
	int32 CommonHits(const FString& S, int32 k)
	{
		TArray<FString> W, Mine;
		S.ParseIntoArray(W, TEXT(" "));
		const FString All(Common[k]);
		int32 N = 0;
		for (const FString& X : W) { N += All.Contains(FString::Printf(TEXT(" %s "), *X), ESearchCase::CaseSensitive) ? 1 : 0; }
		return N;
	}
}

const TCHAR* A9Talk::Name(EA9Speaker S, EA9Tongue T)
{
	switch (S)
	{
	case EA9Speaker::Engineer: return Say(T, TEXT("Chief Engineer"), TEXT("Chefingeniør"), TEXT("Baş Mühendis"));
	case EA9Speaker::Dynamics: return Say(T, TEXT("Flight Dynamics"), TEXT("Baneberegning"), TEXT("Uçuş Dinamiği"));
	case EA9Speaker::Science: return Say(T, TEXT("Science"), TEXT("Videnskab"), TEXT("Bilim"));
	case EA9Speaker::Doctor: return Say(T, TEXT("Flight Surgeon"), TEXT("Flyvelæge"), TEXT("Uçuş Doktoru"));
	case EA9Speaker::Radio: return Say(T, TEXT("Communications"), TEXT("Kommunikation"), TEXT("Haberleşme"));
	default: return TEXT("Houston");
	}
}

EA9Tongue A9Talk::Guess(const FString& Said, EA9Tongue Fallback)
{
	const FString S = Clean(Said);
	int32 N[3] = { CommonHits(S, 0), CommonHits(S, 1), CommonHits(S, 2) };
	for (const TCHAR C : S)
	{
		N[1] += C == 0x00e6 || C == 0x00f8 || C == 0x00e5 ? 2 : 0;                                      // æ ø å
		N[2] += C == 0x0131 || C == 0x015f || C == 0x011f || C == 0x00e7 || C == 0x00fc || C == 0x00f6 ? 1 : 0;   // ı ş ğ ç ü ö
	}
	for (const FWords& W : Words) { for (int32 k = 0; k < 3; ++k) { N[k] += FMath::Min(2, Hits(S, W.W[k])); } }
	const int32 F = static_cast<int32>(Fallback);
	int32 Best = F;
	for (int32 k = 0; k < 3; ++k) { if (N[k] > N[Best]) { Best = k; } }
	return static_cast<EA9Tongue>(Best);
}

EA9Topic A9Talk::TopicOf(const FString& Said, EA9Tongue T)
{
	const FString S = Clean(Said);
	int32 Best = 0;
	EA9Topic R = EA9Topic::None;
	for (const FWords& W : Words) { const int32 N = Hits(S, W.W[static_cast<int32>(T)]); if (N > Best) { Best = N; R = W.T; } }
	return R;
}

EA9Speaker A9Talk::Addressed(const FString& Said)
{
	const FString S = Clean(Said);
	static const TPair<EA9Speaker, const TCHAR*> Calls[] = {
		{ EA9Speaker::Engineer, TEXT(" engineer| ingeniør| mühendis") }, { EA9Speaker::Dynamics, TEXT(" flight dynamics| dynamics| baneberegning| uçuş dinami") }, { EA9Speaker::Science, TEXT(" science| videnskab| bilim") },
		{ EA9Speaker::Doctor, TEXT(" doctor| surgeon| medical officer| læge| doktor") }, { EA9Speaker::Radio, TEXT(" communications| kommunikation | haberleşme") }, { EA9Speaker::Houston, TEXT(" houston| mission control| kontrol merkezi") } };
	for (const TPair<EA9Speaker, const TCHAR*>& C : Calls) { if (Hits(S, C.Value) > 0) { return C.Key; } }
	return EA9Speaker::Count;
}

EA9Speaker A9Talk::Expert(EA9Topic T)
{
	switch (T)
	{
	case EA9Topic::Power: case EA9Topic::LoseA: case EA9Topic::LoseB: case EA9Topic::Heat: case EA9Topic::Fuel: case EA9Topic::Ship: return EA9Speaker::Engineer;
	case EA9Topic::Flight: case EA9Topic::ReachMars: return EA9Speaker::Dynamics;
	case EA9Topic::Meteorite: return EA9Speaker::Science;
	case EA9Topic::Health: case EA9Topic::Oxygen: return EA9Speaker::Doctor;
	case EA9Topic::Link: return EA9Speaker::Radio;
	default: return EA9Speaker::Houston;
	}
}

FString FA9TalkMind::Tell(EA9Topic T, EA9Tongue G, const FA9TalkFacts& F, bool bSimple, bool& bKnown) const
{
	bKnown = true;
	const FString NoCraft = Say(G, TEXT("I have no data from your ship right now, so I will not guess."), TEXT("Jeg får ingen data fra jeres fartøj lige nu, så jeg vil ikke gætte."), TEXT("Şu anda aracınızdan veri alamıyorum, tahmin yürütmek istemem."));
	const FString OnOffA = F.bBusA ? Say(G, TEXT("on"), TEXT("tændt"), TEXT("açık")) : Say(G, TEXT("off"), TEXT("slukket"), TEXT("kapalı"));
	const FString OnOffB = F.bBusB ? Say(G, TEXT("on"), TEXT("tændt"), TEXT("açık")) : Say(G, TEXT("off"), TEXT("slukket"), TEXT("kapalı"));
	switch (T)
	{
	case EA9Topic::Greeting: return Say(G, TEXT("We read you loud and clear. Go ahead."), TEXT("Vi hører jer højt og tydeligt. Værsgo."), TEXT("Sizi net duyuyoruz. Dinliyoruz."));
	case EA9Topic::Thanks: return Say(G, TEXT("Any time. We are here."), TEXT("Det var så lidt. Vi er her."), TEXT("Rica ederiz. Buradayız."));
	case EA9Topic::Wait: return Say(G, TEXT("Go ahead, we are listening."), TEXT("Værsgo, vi lytter."), TEXT("Buyurun, dinliyoruz."));
	case EA9Topic::Who: return Say(G, TEXT("This is mission control. The engineer, flight dynamics, science, the flight surgeon and communications are in the room with me."), TEXT("Det er kontrolcentret. Ingeniøren, baneberegning, videnskab, flyvelægen og kommunikation sidder her sammen med mig."), TEXT("Burası görev kontrol. Mühendis, uçuş dinamiği, bilim, uçuş doktoru ve haberleşme yanımda."));
	case EA9Topic::Fuel:
		if (!F.bCraft) { bKnown = false; return NoCraft; }
		if (bSimple) { return Put(Say(G, TEXT("About {1} of the main fuel is left. Slow, gentle engine work makes it last."), TEXT("Der er omkring {1} af hovedbrændstoffet tilbage. Rolig brug af motoren får det til at vare."), TEXT("Ana yakıtın yaklaşık {1} kadarı kaldı. Motoru sakin kullanırsanız yeter.")), { Pct(F.FuelPart, G) }); }
		return Put(Say(G, TEXT("Main fuel {1}, {2} kilograms. That is about {3} seconds of hovering. Small thrusters {4}."), TEXT("Hovedbrændstof {1}, {2} kilo. Det rækker til omkring {3} sekunders svæveflyvning. Styredyserne har {4}."), TEXT("Ana yakıt {1}, {2} kilogram. Bu, yaklaşık {3} saniye havada asılı kalmaya yeter. Küçük iticilerde {4} var.")), { Pct(F.FuelPart, G), Num(F.FuelKg, 0, G), Num(F.FuelSeconds, 0, G), Pct(F.RcsPart, G) });
	case EA9Topic::Oxygen:
		if (!F.bCraft) { bKnown = false; return NoCraft; }
		return Put(Say(G, TEXT("Oxygen tank {1}, cabin air at {2} of normal. The pump is {3}."), TEXT("Ilttanken er på {1}, kabineluften på {2} af det normale. Pumpen {3}."), TEXT("Oksijen tankı {1}, kabin havası normalin {2} seviyesinde. Pompa {3}.")), { Pct(F.TankO2, G), Pct(F.CabinO2, G), F.bPump ? Say(G, TEXT("running"), TEXT("kører"), TEXT("çalışıyor")) : Say(G, TEXT("stopped"), TEXT("står stille"), TEXT("durdu")) })
			+ (F.bPump && F.O2Hours > 0.f ? Put(Say(G, TEXT(" At this rate the tank lasts about {1} hours."), TEXT(" Med det forbrug rækker tanken til cirka {1} timer."), TEXT(" Bu tüketimle tank yaklaşık {1} saat yeter.")), { Num(F.O2Hours, 0, G) }) : FString())
			+ (!F.bPump && !F.bBusB ? Say(G, TEXT(" The pump runs from bus B, and bus B is off."), TEXT(" Pumpen får strøm fra bus B, og bus B er slukket."), TEXT(" Pompa B barasından beslenir ve B barası kapalı.")) : TEXT(""));
	case EA9Topic::Power:
		if (!F.bCraft) { bKnown = false; return NoCraft; }
		if (F.bOverload || F.PumpWatts > 270.f) { return A9Talk::PumpAdvice(F, G, 1); }
		if (bSimple) { return Put(Say(G, TEXT("Two lines carry the power. Line A feeds the screens and the computer and is {1}. Line B feeds the engine and the air pump and is {2}."), TEXT("To ledninger fører strømmen. A driver skærme og computer og er {1}. B driver motor og luftpumpe og er {2}."), TEXT("Elektriği iki hat taşır. A hattı ekranları ve bilgisayarı besler, şu an {1}. B hattı motoru ve hava pompasını besler, şu an {2}.")), { OnOffA, OnOffB }); }
		return Put(Say(G, TEXT("Bus A is {1}, bus B is {2}. Battery {3}, load {4} watts."), TEXT("Bus A er {1}, bus B er {2}. Batteri {3}, belastning {4} watt."), TEXT("A barası {1}, B barası {2}. Akü {3}, yük {4} vat.")), { OnOffA, OnOffB, Pct(F.Battery, G), Num(F.Watts, 0, G) });
	case EA9Topic::LoseA: return Say(G, TEXT("Without bus A you lose the screens, the gauges, the computer and the radar. The engine, the thrusters and the oxygen pump keep running from bus B. Fly by the window and close the breaker again."), TEXT("Uden bus A mister I skærmene, instrumenterne, computeren og radaren. Motor, styredyser og iltpumpe kører videre på bus B. Flyv efter vinduet, og slå afbryderen til igen."), TEXT("A barası giderse ekranları, göstergeleri, bilgisayarı ve radarı kaybedersiniz. Motor, iticiler ve oksijen pompası B barasından çalışmaya devam eder. Pencereye bakarak uçun ve şalteri yeniden kapatın."));
	case EA9Topic::LoseB: if (F.bOverload) { return A9Talk::PumpAdvice(F, G, 1); } return Say(G, TEXT("Without bus B the engine, the small thrusters and the oxygen pump stop. The computer and the screens stay alive on bus A. The air in the cabin lasts for a while, but get bus B back first."), TEXT("Uden bus B stopper motoren, styredyserne og iltpumpen. Computer og skærme lever videre på bus A. Luften i kabinen holder et stykke tid, men få bus B tilbage først."), TEXT("B barası giderse motor, küçük iticiler ve oksijen pompası durur. Bilgisayar ve ekranlar A barasında yaşamaya devam eder. Kabindeki hava bir süre yeter, ama önce B barasını geri getirin."));
	case EA9Topic::Heat:
		if (!F.bCraft) { bKnown = false; return NoCraft; }
		return Put(Say(G, TEXT("The hull is at {1} degrees Celsius. {2}"), TEXT("Skroget er {1} grader celsius. {2}"), TEXT("Gövde {1} santigrat derece. {2}")), { Num(F.HullC, 0, G), F.HullC > 90.f ? Say(G, TEXT("That is high. Give the engine a rest."), TEXT("Det er højt. Giv motoren en pause."), TEXT("Bu yüksek. Motoru dinlendirin.")) : Say(G, TEXT("Nothing to worry about."), TEXT("Intet at bekymre sig om."), TEXT("Endişelenecek bir şey yok.")) });
	case EA9Topic::Flight:
		if (!F.bCraft) { bKnown = false; return NoCraft; }
		if (F.bLanded) { return Say(G, TEXT("You are on the ground. Not moving."), TEXT("I står på jorden. Ingen bevægelse."), TEXT("Yerdesiniz. Hareket yok.")); }
		if (!F.bAltitude) { return Put(Say(G, TEXT("Speed {1} meters per second. The radar has no ground yet, so I cannot give you a height."), TEXT("Fart {1} meter i sekundet. Radaren har ikke jorden endnu, så højden kan jeg ikke give jer."), TEXT("Hız saniyede {1} metre. Radar henüz yeri görmüyor, o yüzden yükseklik veremem.")), { Num(F.SpeedMs, 0, G) }); }
		return Put(Say(G, TEXT("Height {1} meters, going {2} at {3} meters per second."), TEXT("Højde {1} meter, på vej {2} med {3} meter i sekundet."), TEXT("Yükseklik {1} metre, saniyede {3} metre hızla {2}.")), { Num(F.AltitudeM, 0, G), F.SinkMs >= 0.f ? Say(G, TEXT("down"), TEXT("ned"), TEXT("alçalıyorsunuz")) : Say(G, TEXT("up"), TEXT("op"), TEXT("yükseliyorsunuz")), Num(FMath::Abs(F.SinkMs), 1, G) });
	case EA9Topic::Objective:
		if (F.Objective.IsEmpty()) { bKnown = false; return Say(G, TEXT("There is no open task on my list right now."), TEXT("Jeg har ingen åben opgave på listen lige nu."), TEXT("Şu anda listemde açık bir görev yok.")); }
		return Put(Say(G, TEXT("Next on the list: {1}."), TEXT("Næste punkt på listen, på engelsk som i flyveplanen: {1}."), TEXT("Listede sıradaki, uçuş planındaki İngilizce adıyla: {1}.")), { F.Objective });
	case EA9Topic::Time:
	{
		int32 Y = 0, M = 0, D = 0;
		A9Orbit::DateFromDays(F.Date, Y, M, D);
		static const TCHAR* const Months[3][12] = {
			{ TEXT("January"), TEXT("February"), TEXT("March"), TEXT("April"), TEXT("May"), TEXT("June"), TEXT("July"), TEXT("August"), TEXT("September"), TEXT("October"), TEXT("November"), TEXT("December") },
			{ TEXT("januar"), TEXT("februar"), TEXT("marts"), TEXT("april"), TEXT("maj"), TEXT("juni"), TEXT("juli"), TEXT("august"), TEXT("september"), TEXT("oktober"), TEXT("november"), TEXT("december") },
			{ TEXT("Ocak"), TEXT("Şubat"), TEXT("Mart"), TEXT("Nisan"), TEXT("Mayıs"), TEXT("Haziran"), TEXT("Temmuz"), TEXT("Ağustos"), TEXT("Eylül"), TEXT("Ekim"), TEXT("Kasım"), TEXT("Aralık") } };
		const FString Mo = Months[static_cast<int32>(G)][FMath::Clamp(M - 1, 0, 11)];
		return Put(Say(G, TEXT("It is {1} {2} {3}, mission day {4}."), TEXT("Det er den {1}. {2} {3}, missionsdag {4}."), TEXT("Bugün {1} {2} {3}, görevin {4}. günü.")), { FString::FromInt(D), Mo, FString::FromInt(Y), FString::FromInt(1 + FMath::FloorToInt32(F.Hours / 24.0)) });
	}
	case EA9Topic::Link:
		if (!F.bLink) { return Say(G, TEXT("There is no direct line to the Earth from there. The recorder keeps everything until you come around."), TEXT("Der er ingen direkte linje til Jorden derfra. Optageren gemmer alt, til I er rundt igen."), TEXT("Oradan Dünya'ya doğrudan hat yok. Siz dönene kadar kayıt cihazı her şeyi saklar.")); }
		return Put(Say(G, TEXT("The line is good. One way takes {1} seconds, so give us a moment before you expect an answer."), TEXT("Linjen er god. Signalet er {1} sekunder om at nå frem, så giv os et øjeblik, før I venter svar."), TEXT("Hat iyi. Sinyal tek yönde {1} saniye sürüyor, yanıt için biraz bekleyin.")), { Num(F.LinkDelaySec, 1, G) });
	case EA9Topic::Base:
		if (!F.bBase) { return Say(G, TEXT("There is no base yet. It starts with the first cargo lander."), TEXT("Der er ingen base endnu. Den begynder med det første fragtskib."), TEXT("Henüz bir üs yok. İlk kargo aracıyla başlayacak.")); }
		return Put(Say(G, TEXT("{1} of 10 buildings are running. They make {2} kilowatts and use {3}. Oxygen {4} kilograms, food for {5} days, open faults: {6}."), TEXT("{1} ud af 10 bygninger kører. De laver {2} kilowatt og bruger {3}. Ilt {4} kilo, mad til {5} dage, åbne fejl: {6}."), TEXT("10 yapının {1} tanesi çalışıyor. {2} kilovat üretip {3} kilovat harcıyorlar. Oksijen {4} kilogram, yiyecek {5} günlük, açık arıza: {6}.")), { FString::FromInt(F.Buildings), Num(F.BaseKw, 0, G), Num(F.BaseUse, 0, G), Num(F.BaseO2, 0, G), Num(F.BaseFood, 0, G), FString::FromInt(F.Faults) });
	case EA9Topic::Ship:
		return Put(Say(G, TEXT("ITV-01 has {1} of 8 pieces joined, {2} of 3 propellant loads and {3} of 6 tests passed."), TEXT("ITV-01 har {1} ud af 8 dele samlet, {2} ud af 3 brændstofladninger og {3} ud af 6 prøver bestået."), TEXT("ITV-01'in 8 parçasından {1} tanesi birleşti, 3 yakıt yükünden {2} tanesi alındı, 6 denemeden {3} tanesi geçildi.")), { FString::FromInt(F.ShipPieces), FString::FromInt(F.ShipLoads), FString::FromInt(F.ShipTests) });
	case EA9Topic::ReachMars:
		if (F.ShipPieces >= 8 && F.ShipLoads >= 3) { return Say(G, TEXT("Yes, on paper. In the spring of 2033 the trip takes about 200 days, and the tanks of ITV-01 cover the way there."), TEXT("Ja, på papiret. I foråret 2033 tager rejsen omkring 200 dage, og tankene på ITV-01 rækker til udturen."), TEXT("Evet, kâğıt üzerinde. 2033 baharında yolculuk yaklaşık 200 gün sürer ve ITV-01'in tankları gidişe yeter.")); }
		return Put(Say(G, TEXT("Not with this craft. A lunar lander cannot make that trip. It needs ITV-01, and that ship has {1} of 8 pieces. The next good window is in the spring of 2033."), TEXT("Ikke med det her fartøj. En månelander kan ikke klare den tur. Det kræver ITV-01, og det skib har {1} ud af 8 dele. Næste gode vindue er i foråret 2033."), TEXT("Bu araçla olmaz. Bir Ay iniş aracı o yolculuğu yapamaz. ITV-01 gerekir ve o geminin 8 parçasından {1} tanesi hazır. Sıradaki iyi pencere 2033 baharında.")), { FString::FromInt(F.ShipPieces) });
	case EA9Topic::Meteorite:
		if (bSimple) { return Say(G, TEXT("Some meteorites are mostly iron with a little nickel. You can pick the grains out with a magnet and melt them into parts."), TEXT("Nogle meteoritter er mest jern med lidt nikkel. Kornene kan samles op med en magnet og smeltes til dele."), TEXT("Bazı göktaşları çoğunlukla demirdir, içinde biraz nikel vardır. Taneleri mıknatısla ayırıp eriterek parça yapabilirsiniz.")); }
		return Say(G, TEXT("Iron meteorites carry iron with roughly five to thirty percent nickel and a little cobalt. Platinum metals are there too, but only in parts per million. In lunar soil you find small iron and nickel grains. What your sample holds, only the laboratory can tell."), TEXT("Jernmeteoritter består af jern med cirka fem til tredive procent nikkel og lidt kobolt. Platinmetaller findes også, men kun i milliontedele. I månestøvet ligger der små korn af jern og nikkel. Hvad jeres prøve indeholder, kan kun laboratoriet svare på."), TEXT("Demir göktaşları, kabaca yüzde beş ile otuz arası nikel ve biraz kobalt içeren demirdir. Platin grubu metaller de vardır ama yalnızca milyonda birkaç birim. Ay toprağında küçük demir-nikel taneleri bulunur. Sizin örneğinizde ne olduğunu ancak laboratuvar söyler."));
	case EA9Topic::Health:
		if (!F.bCraft) { bKnown = false; return NoCraft; }
		return F.CabinO2 < 0.7f ? Say(G, TEXT("The cabin air is thin. Slow thinking and a headache come first. Fix the oxygen, then rest."), TEXT("Luften i kabinen er tynd. Hovedpine og langsomme tanker kommer først. Få styr på ilten, og hvil jer så."), TEXT("Kabin havası seyrek. Önce baş ağrısı ve yavaş düşünme gelir. Oksijeni düzeltin, sonra dinlenin."))
			: Say(G, TEXT("The cabin air is good. I have no sensor on your body in this game, so tell me yourself how you feel, and drink something."), TEXT("Luften i kabinen er god. Jeg har ingen måler på jeres krop, så sig selv, hvordan I har det, og drik noget."), TEXT("Kabin havası iyi. Bedeninizi ölçen bir alıcım yok, nasıl hissettiğinizi siz söyleyin ve bir şeyler için."));
	case EA9Topic::Act: return Say(G, TEXT("I can tell you what a switch does, but I will not touch it from here. It is your hand on the panel."), TEXT("Jeg kan fortælle, hvad en kontakt gør, men jeg rører den ikke herfra. Det er jeres hånd på panelet."), TEXT("Bir şalterin ne yaptığını anlatırım ama buradan dokunmam. Paneldeki el sizin eliniz."));
	case EA9Topic::Memory:
	{
		if (F.Notes.Num() == 0) { bKnown = false; return Say(G, TEXT("Nothing special in the log so far."), TEXT("Der er ikke noget særligt i loggen endnu."), TEXT("Kayıtta henüz özel bir şey yok.")); }
		FString Out;
		for (int32 i = FMath::Max(0, F.Notes.Num() - 2); i < F.Notes.Num(); ++i)
		{
			const FA9TalkNote& N = F.Notes[i];
			const int32 Ago = FMath::Max(0, FMath::FloorToInt32(F.Hours / 24.0) - FMath::FloorToInt32(N.Hours / 24.0));
			const FString When = Ago == 0 ? FString(Say(G, TEXT("Today"), TEXT("I dag"), TEXT("Bugün"))) : (Ago == 1 ? FString(Say(G, TEXT("Yesterday"), TEXT("I går"), TEXT("Dün"))) : Put(Say(G, TEXT("{1} days ago"), TEXT("For {1} dage siden"), TEXT("{1} gün önce")), { FString::FromInt(Ago) }));
			FString What;
			switch (static_cast<A9Talk::ENote>(N.Kind))
			{
			case A9Talk::ENote::BusALost: What = Say(G, TEXT("bus A went down."), TEXT("faldt bus A ud."), TEXT("A barası gitti.")); break;
			case A9Talk::ENote::BusBLost: What = Say(G, TEXT("bus B went down."), TEXT("faldt bus B ud."), TEXT("B barası gitti.")); break;
			case A9Talk::ENote::PumpStopped: What = Say(G, TEXT("the oxygen pump stopped."), TEXT("stoppede iltpumpen."), TEXT("oksijen pompası durdu.")); break;
			case A9Talk::ENote::LowFuel: What = Put(Say(G, TEXT("the main fuel was down to {1}."), TEXT("var hovedbrændstoffet nede på {1}."), TEXT("ana yakıt {1} seviyesine indi.")), { Pct(N.Value, G) }); break;
			case A9Talk::ENote::Landing: What = Put(Say(G, TEXT("you touched down at {1} meters per second."), TEXT("landede I med {1} meter i sekundet."), TEXT("saniyede {1} metre hızla yere kondunuz.")), { Num(N.Value, 1, G) }); break;
			case A9Talk::ENote::PieceJoined: What = Put(Say(G, TEXT("piece {1} of ITV-01 was joined."), TEXT("blev del {1} af ITV-01 sat på."), TEXT("ITV-01'in {1}. parçası birleşti.")), { FString::FromInt(FMath::RoundToInt32(N.Value)) }); break;
			default: continue;
			}
			Out += (Out.IsEmpty() ? TEXT("") : TEXT(" ")) + When + TEXT(" ") + What;
		}
		return Out;
	}
	case EA9Topic::Status:
	{
		if (!F.bCraft) { bool bB = false; return F.bBase ? Tell(EA9Topic::Base, G, F, bSimple, bB) : NoCraft; }
		TArray<FString> Bad;
		if (!F.bBusA) { Bad.Add(Say(G, TEXT("bus A is off"), TEXT("bus A er slukket"), TEXT("A barası kapalı"))); }
		if (!F.bBusB) { Bad.Add(Say(G, TEXT("bus B is off"), TEXT("bus B er slukket"), TEXT("B barası kapalı"))); }
		if (F.CabinO2 < 0.8f) { Bad.Add(Say(G, TEXT("the cabin air is getting thin"), TEXT("luften i kabinen bliver tynd"), TEXT("kabin havası seyreliyor"))); }
		if (!F.bLanded && F.FuelPart < 0.12f) { Bad.Add(Say(G, TEXT("the main fuel is low"), TEXT("hovedbrændstoffet er lavt"), TEXT("ana yakıt az"))); }
		if (F.Battery < 0.15f) { Bad.Add(Say(G, TEXT("the battery is low"), TEXT("batteriet er lavt"), TEXT("akü zayıf"))); }
		if (Bad.Num()) { return Put(Say(G, TEXT("Not perfect: {1}. Ask the engineer if you want the details."), TEXT("Ikke perfekt: {1}. Spørg ingeniøren, hvis I vil have detaljerne."), TEXT("Tam değil: {1}. Ayrıntı isterseniz mühendise sorun.")), { FString::Join(Bad, TEXT(", ")) }); }
		return Put(Say(G, TEXT("You look good from here. Fuel {1}, oxygen {2}, both buses on."), TEXT("Det ser godt ud herfra. Brændstof {1}, ilt {2}, begge busser tændt."), TEXT("Buradan her şey iyi görünüyor. Yakıt {1}, oksijen {2}, iki bara da açık.")), { Pct(F.FuelPart, G), Pct(F.TankO2, G) });
	}
	default:
		bKnown = false;
		return Say(G, TEXT("I do not have an answer to that. Ask me about the ship, the fuel, the air, the power, the flight, the base or the plan."), TEXT("Det har jeg ikke noget svar på. Spørg om skibet, brændstoffet, luften, strømmen, flyvningen, basen eller planen."), TEXT("Buna verecek bir yanıtım yok. Aracı, yakıtı, havayı, elektriği, uçuşu, üssü ya da planı sorun."));
	}
}

FA9TalkReply FA9TalkMind::Answer(const FString& Said, const FA9TalkFacts& F, TOptional<EA9Tongue> Heard)
{
	FA9TalkReply R;
	Tongue = Heard.IsSet() ? Heard.GetValue() : A9Talk::Guess(Said, Tongue);
	R.Tongue = Tongue;
	R.Topic = A9Talk::TopicOf(Said, Tongue);
	const EA9Speaker Called = A9Talk::Addressed(Said);
	bool bSimple = false;
	if (R.Topic == EA9Topic::Again && !LastText.IsEmpty())
	{
		// Dil değiştiyse aynı olguyu yeni dilde kurar.
		R.Topic = Last;
	}
	else if (R.Topic == EA9Topic::Simple) { bSimple = true; R.Topic = Last; }
	R.Text = Tell(R.Topic, Tongue, F, bSimple, R.bKnown);
	const EA9Speaker Knows = A9Talk::Expert(R.Topic);
	// Houston kendisine sorulanı uzmana danışır; başka uzmana sorulan da doğru kişiye gider.
	R.Who = Called == EA9Speaker::Count ? (R.Topic == EA9Topic::None || R.Topic == Last ? LastWho : Knows) : Called;
	if (R.bKnown && R.Who == EA9Speaker::Houston && Knows != EA9Speaker::Houston && Called == EA9Speaker::Houston)
	{
		R.Text = Put(Say(Tongue, TEXT("I asked {1}. {2}"), TEXT("Jeg har spurgt: {1}. {2}"), TEXT("{1} ile konuştum. {2}")), { FString(A9Talk::Name(Knows, Tongue)), R.Text });
	}
	else if (R.bKnown && Called != EA9Speaker::Count && Called != EA9Speaker::Houston && Knows != Called && Knows != EA9Speaker::Houston) { R.Who = Knows; }
	if (R.Topic != EA9Topic::None && R.Topic != EA9Topic::Thanks && R.Topic != EA9Topic::Wait && R.Topic != EA9Topic::Greeting) { Last = R.Topic; }
	LastWho = R.Who;
	LastText = R.Text;
	return R;
}

FA9TalkReply FA9TalkMind::Repeat(const FA9TalkReply& R, const FA9TalkFacts& F, EA9Tongue T)
{
	FA9TalkReply N = R;
	N.Tongue = T;
	N.Text = Tell(R.Topic, T, F, false, N.bKnown);
	return N;
}

FString A9Talk::PumpAdvice(const FA9TalkFacts& F, EA9Tongue G, int32 Help)
{
	const FString W = Num(F.PumpWatts, 0, G);
	if (!F.bOverload)
	{
		return Help > 0 ? Put(Say(G, TEXT("Your oxygen pump draws {1} watts. Normal is 180. The motor is working too hard."), TEXT("Iltpumpen trækker {1} watt. Normalt er 180. Motoren arbejder for hårdt."), TEXT("Oksijen pompası {1} watt çekiyor. Normali 180. Motor zorlanıyor.")), { W }) : FString();
	}
	if (Help > 1) { return Say(G, TEXT("Bus B tripped from overload. The pump motor is failing. Turn CABIN O2 RECIRC off, then switch bus B off and on. The cabin air lasts more than an hour."), TEXT("Bus B faldt ud på grund af overbelastning. Pumpens motor er ved at gå i stykker. Slå CABIN O2 RECIRC fra, og slå så bus B fra og til. Luften i kabinen rækker i over en time."), TEXT("B barası aşırı yükten attı. Pompanın motoru bozuluyor. CABIN O2 RECIRC şalterini kapat, sonra B barasını kapatıp aç. Kabin havası bir saatten uzun yeter.")); }
	if (Help > 0) { return Say(G, TEXT("Bus B tripped from overload. Take some load off before you reset it. The pump motor drew three times its normal current."), TEXT("Bus B faldt ud på grund af overbelastning. Sluk for noget, før du slår den til igen. Pumpens motor trak tre gange så meget strøm som normalt."), TEXT("B barası aşırı yükten attı. Yeniden açmadan önce yükü azalt. Pompa motoru normalin üç katı akım çekiyordu.")); }
	return Say(G, TEXT("We see bus B off line."), TEXT("Vi kan se, at bus B er ude."), TEXT("B barasının düştüğünü görüyoruz."));
}

FString A9Talk::CraftAdvice(int32 Sign, EA9Tongue G, int32 Help)
{
	switch (Sign)
	{
	case 1:
		if (Help <= 0) { return Say(G, TEXT("Your radar heights are jumping."), TEXT("Jeres radarhøjder hopper."), TEXT("Radar yükseklikleriniz zıplıyor.")); }
		return Help > 1 ? Say(G, TEXT("The radar transmitter is running hot. Turn LANDING RADAR off for half a minute, then on again. Use the window meanwhile."), TEXT("Radarens sender er for varm. Sluk LANDING RADAR i et halvt minut, og tænd den igen. Brug vinduet imens."), TEXT("Radar vericisi ısınıyor. LANDING RADAR şalterini yarım dakika kapatın, sonra açın. Bu sırada pencereye bakın."))
			: Say(G, TEXT("The radar transmitter is running hot. It needs a rest, or it will switch itself off."), TEXT("Radarens sender er for varm. Den skal have en pause, ellers slukker den selv."), TEXT("Radar vericisi ısınıyor. Dinlenmezse kendini kapatacak."));
	case 2:
		return Help > 0 ? Say(G, TEXT("The radar has switched itself off to cool. It comes back by itself. Fly by the window and the clock."), TEXT("Radaren har slukket sig selv for at køle af. Den kommer selv tilbage. Flyv efter vinduet og uret."), TEXT("Radar soğumak için kendini kapattı. Kendiliğinden dönecek. Pencereye ve saate bakarak uçun."))
			: Say(G, TEXT("We have lost your radar."), TEXT("Vi har mistet jeres radar."), TEXT("Radarınızı göremiyoruz."));
	default:
		return Help > 0 ? Say(G, TEXT("The computer has more work than time. Close the extra display, noun 66 or 68. The landing program itself is still running."), TEXT("Computeren har mere arbejde end tid. Luk den ekstra visning, noun 66 eller 68. Selve landingsprogrammet kører stadig."), TEXT("Bilgisayarın işi zamanından çok. Ek ekranı kapatın: noun 66 ya da 68. İniş programı çalışmayı sürdürüyor."))
			: Say(G, TEXT("We see the program alarm. Stand by."), TEXT("Vi kan se programalarmen. Vent."), TEXT("Program alarmını görüyoruz. Bekleyin."));
	}
}

bool A9Talk::SelfTest(FString& Out)
{
	struct FCase { const TCHAR* Said; EA9Tongue T; EA9Topic P; EA9Speaker W; };
	static const FCase Cases[] = {
		{ TEXT("Houston, what happens if we lose Bus B?"), L::English, EA9Topic::LoseB, EA9Speaker::Houston },
		{ TEXT("Houston, hvad sker der, hvis vi mister bus B?"), L::Danish, EA9Topic::LoseB, EA9Speaker::Houston },
		{ TEXT("Houston, B barasını kaybedersek ne olur?"), L::Turkish, EA9Topic::LoseB, EA9Speaker::Houston },
		{ TEXT("How much fuel do we have left?"), L::English, EA9Topic::Fuel, EA9Speaker::Engineer },
		{ TEXT("Hvor meget brændstof har vi tilbage?"), L::Danish, EA9Topic::Fuel, EA9Speaker::Engineer },
		{ TEXT("Ne kadar yakıtımız kaldı?"), L::Turkish, EA9Topic::Fuel, EA9Speaker::Engineer },
		{ TEXT("Chief Engineer, explain the electrical anomaly"), L::English, EA9Topic::Power, EA9Speaker::Engineer },
		{ TEXT("Ingeniør, hvordan har batteriet det?"), L::Danish, EA9Topic::Power, EA9Speaker::Engineer },
		{ TEXT("Mühendis, akü ne durumda?"), L::Turkish, EA9Topic::Power, EA9Speaker::Engineer },
		{ TEXT("Flight Dynamics, can we still reach Mars with our remaining fuel?"), L::English, EA9Topic::ReachMars, EA9Speaker::Dynamics },
		{ TEXT("Baneberegning, kan vi nå Mars?"), L::Danish, EA9Topic::ReachMars, EA9Speaker::Dynamics },
		{ TEXT("Uçuş dinamiği, Mars'a gidebilir miyiz?"), L::Turkish, EA9Topic::ReachMars, EA9Speaker::Dynamics },
		{ TEXT("Science Officer, what valuable materials could we extract from this meteorite?"), L::English, EA9Topic::Meteorite, EA9Speaker::Science },
		{ TEXT("Hvad kan vi udvinde af meteoritten?"), L::Danish, EA9Topic::Meteorite, EA9Speaker::Science },
		{ TEXT("Bu göktaşından ne çıkarabiliriz?"), L::Turkish, EA9Topic::Meteorite, EA9Speaker::Science },
		{ TEXT("Houston, what are we supposed to do tomorrow?"), L::English, EA9Topic::Objective, EA9Speaker::Houston },
		{ TEXT("Houston, hvad skal vi lave i morgen?"), L::Danish, EA9Topic::Objective, EA9Speaker::Houston },
		{ TEXT("Houston, yarın ne yapacağız?"), L::Turkish, EA9Topic::Objective, EA9Speaker::Houston },
		{ TEXT("Er der ilt nok i kabinen?"), L::Danish, EA9Topic::Oxygen, EA9Speaker::Doctor },
		{ TEXT("Oksijen seviyesi nedir?"), L::Turkish, EA9Topic::Oxygen, EA9Speaker::Doctor },
		{ TEXT("Kan I høre os? Hvordan er signalet?"), L::Danish, EA9Topic::Link, EA9Speaker::Radio },
		{ TEXT("Hvor højt er vi, og hvad er vores fart?"), L::Danish, EA9Topic::Flight, EA9Speaker::Dynamics },
		{ TEXT("Yüksekliğimiz ve hızımız nedir?"), L::Turkish, EA9Topic::Flight, EA9Speaker::Dynamics },
		{ TEXT("Please switch off bus A for me"), L::English, EA9Topic::Act, EA9Speaker::Houston } };
	FA9TalkFacts F;
	F.bCraft = F.bBusA = F.bBusB = F.bPump = F.bAltitude = true;
	F.FuelPart = 0.41f; F.FuelKg = 812.f; F.FuelSeconds = 96.f; F.RcsPart = 0.7f; F.Battery = 0.83f; F.Watts = 1240.f; F.TankO2 = 0.9f; F.AltitudeM = 412.f; F.SinkMs = 6.5f; F.Objective = TEXT("Land inside the marked field");
	F.Hours = 50.0; F.Notes.Add({ 20.0, static_cast<uint8>(ENote::BusBLost), 0.f });
	int32 Good = 0;
	FString Miss;
	for (const FCase& C : Cases)
	{
		FA9TalkMind M;
		const FA9TalkReply R = M.Answer(C.Said, F);
		const bool bOk = R.Tongue == C.T && R.Topic == C.P && R.Who == C.W && !R.Text.IsEmpty() && !R.Text.Contains(TEXT("{"));
		Good += bOk ? 1 : 0;
		if (!bOk) { Miss += FString::Printf(TEXT(" [%s -> dil %d konu %d kişi %d]"), C.Said, static_cast<int32>(R.Tongue), static_cast<int32>(R.Topic), static_cast<int32>(R.Who)); }
	}
	// Bir konuşmada dil değişimi: olay Türkçe sorulur, sonra Danca; olgu aynıdır, cümle değişir.
	FA9TalkMind M;
	const FA9TalkReply A = M.Answer(TEXT("Houston, elektrik arızasını hatırlıyor musun?"), F), B = M.Answer(TEXT("Houston, husker I, hvad der skete?"), F), C = M.Answer(TEXT("How much fuel is left?"), F), D = M.Answer(TEXT("Can you explain that in simpler language?"), F);
	const bool bMemory = A.Topic == EA9Topic::Memory && B.Topic == EA9Topic::Memory && A.Text.Contains(TEXT("B barası")) && B.Text.Contains(TEXT("bus B")) && B.Tongue == L::Danish;
	const bool bFollow = C.Text.Contains(TEXT("812")) && D.Topic == EA9Topic::Fuel && D.Text != C.Text;
	// Veri yoksa uydurmaz.
	FA9TalkMind E;
	const FA9TalkReply X = E.Answer(TEXT("How much fuel do we have?"), FA9TalkFacts()), Y = E.Answer(TEXT("Who won the football match?"), F);
	const bool bHonest = !X.bKnown && !Y.bKnown;
	Out = FString::Printf(TEXT("%d / %d soru, dil değişimi ve hafıza %d, devam sorusu %d, bilmediğini söyler %d%s"), Good, static_cast<int32>(UE_ARRAY_COUNT(Cases)), bMemory, bFollow, bHonest, *Miss);
	return Good == UE_ARRAY_COUNT(Cases) && bMemory && bFollow && bHonest;
}
