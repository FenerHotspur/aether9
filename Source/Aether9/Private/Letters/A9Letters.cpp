// A9Letters.cpp

#include "Letters/A9Letters.h"

#include "HAL/IConsoleManager.h"
#include "Living/A9LunarMemory.h"
#include "Mission/A9FlightLog.h"
#include "Moonbase/A9BaseSim.h"
#include "Save/A9CampaignMeta.h"
#include "Save/A9SaveStore.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Letters, Log, All);

namespace
{
	bool bEveryLetter = false;

	bool Flew(const TCHAR* Id) { return A9FlightLog::GetBest(Id) > 0; }
	UA9CampaignMeta* LetterMeta() { return Cast<UA9CampaignMeta>(A9Save::Get(EA9SaveCat::Meta)); }

	FAutoConsoleCommand CmdLetters(TEXT("a9.Mektup"), TEXT("Mektuplar: durum | hepsi 0|1 | oku <sıra>"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			if (A == TEXT("hepsi") && A9Save::IsTest()) { bEveryLetter = Args.Num() < 2 || Args[1] == TEXT("1"); }
			else if (A == TEXT("oku") && Args.Num() > 1) { A9Letters::MarkRead(FCString::Atoi(*Args[1])); }
			FString S;
			for (int32 i = 0; i < A9Letters::All().Num(); ++i) { S += A9Letters::Here(i) ? (A9Letters::IsRead(i) ? TEXT("o") : TEXT("Y")) : TEXT("-"); }
			UE_LOG(LogA9Letters, Display, TEXT("[A9] MEKTUP: %d / %d geldi, %d okunmadı [%s]"), A9Letters::Count(), A9Letters::All().Num(), A9Letters::Unread(), *S);
		}));
}

const TArray<FA9Letter>& A9Letters::All()
{
	static const TArray<FA9Letter> L = {
		{ TEXT("9 October 1957"), TEXT("I Can Type Now"), TEXT("Nora Marlow, age 6"), TEXT("Dear Daddy,"),
			TEXT("Mummy is letting me use the typewriter. She says I hit it too hard.\nThe man on the radio said something is flying around the world and it says beep. I went outside to hear it. I heard the dog next door.\nDid you go higher than the beep? Tommy Reed says you did not go anywhere and you work in a shop. I told him you went all the way around and he had to give me his marble.\nIt is a green one. You can hold it when you come home but you can not keep it."),
			TEXT("Love from"), TEXT("NORA"), TEXT("Arrives after First Climb"), [] { return Flew(TEXT("CFirstOrbit")); } },
		{ TEXT("16 April 1961"), TEXT("What Falling Feels Like"), TEXT("Nora Marlow, age 9"), TEXT("Dear Dad,"),
			TEXT("Miss Harlow asked us to write about our fathers' jobs. I wrote that yours is falling. She gave it back and said to write what you really do.\nSo what do you really do? When you phoned you said it went well, and Mum said that is what you always say.\nI tried it off the shed roof with an umbrella. It does not work with an umbrella. I am fine and so is the shed.\nPlease write back with the correct answer. I need it by Friday."),
			TEXT("Your daughter,"), TEXT("Nora"), TEXT("Arrives after The Long Fall"), [] { return Flew(TEXT("CReturn")); } },
		{ TEXT("25 February 1962"), TEXT("The Chair by the Radio"), TEXT("Nora Marlow, age 10"), TEXT("Dear Dad,"),
			TEXT("Nobody told us it was going badly. We worked it out because Uncle Pete came round with a cake, and it was a Tuesday.\nMum sat in the chair by the radio with her coat on for three hours. She did not go anywhere. She just had it on.\nWhen they said you were in the water she stood up, took off the coat, and asked who wanted cake.\nIt was a very good cake. I think next time you should just come down the normal way."),
			TEXT("Love,"), TEXT("Nora"), TEXT("Arrives after Heavy Air"), [] { return Flew(TEXT("CSteep")); } },
		{ TEXT("20 December 1965"), TEXT("Seventeen Thousand Miles an Hour"), TEXT("Nora Marlow, age 14"), TEXT("Dad,"),
			TEXT("I did the sum. Two ships, each at more than seventeen thousand miles an hour, and you brought them together more gently than you park the car.\nI showed it to Mr. Osei and he let me do it on the board. A boy at the back asked who helped me. I said the car did.\nI have been thinking that I am good at this. I have not told anyone else, so please do not make a face on the phone.\nThe tree is up. It leans. We left it for you."),
			TEXT("Love,"), TEXT("N."), TEXT("Arrives after Close Company"), [] { return Flew(TEXT("CDocking")); } },
		{ TEXT("19 March 1966"), TEXT("Forty Minutes"), TEXT("Nora Marlow, age 14"), TEXT("Dad,"),
			TEXT("They rang to say they had lost your radio. Then nobody rang for forty minutes.\nI want you to know what we did, because you always ask and Mum always says nothing much. She washed every plate in the house. The clean ones too. I dried them. We did not talk, and it was all right.\nI was angry with you for about ten of the minutes. I thought you should know that as well.\nThen the phone rang and Mum dropped a plate, and we both laughed until we could not stand up.\nYou owe us one plate."),
			TEXT("Come home,"), TEXT("Nora"), TEXT("Arrives after Dark Bus"), [] { return Flew(TEXT("CEmergency")); } },
		{ TEXT("26 December 1968"), TEXT("The Side Nobody Sees"), TEXT("Nora Marlow, age 17"), TEXT("Dear Dad,"),
			TEXT("While you were behind it I went out to the field and looked at the front. It seemed rude not to.\nIt is strange to look at a thing and know your father is on the other side of it, with no way to call him. I stayed until my watch said you must be out. Then I stayed a bit longer in case my watch was wrong.\nWhat was it like? Not the report. I will read the report. What was it like when it was quiet?\nI got the place at the university. I was going to wait and tell you at the table, but I could not wait."),
			TEXT("Love,"), TEXT("Nora"), TEXT("Arrives after Behind the Moon"), [] { return Flew(TEXT("CFarSide")); } },
		{ TEXT("24 July 1969"), TEXT("The Green Marble"), TEXT("Nora Marlow, age 18"), TEXT("Dear Dad,"),
			TEXT("The whole street was in our front room. Tommy Reed cried, and I will be reminding him of it for the rest of his life.\nWhen the dust came up and nobody spoke, Mum took my hand under the blanket so no one would see. She had her coat on.\nI know you had the marble in your pocket. Mum told me. You are not allowed to keep it, that was the agreement, but you may have it a little longer.\nI start in September. Orbital mechanics. I would like to be the person on the other end of the radio."),
			TEXT("Your very proud daughter,"), TEXT("Nora"), TEXT("Arrives after Down to the Plain"), [] { return Flew(TEXT("CLanding")); } },
		{ TEXT("2 March 2029"), TEXT("A House With a Bad View of the Sea"), TEXT("Nora Marlow, age 77"), TEXT("Dear Ida,"),
			TEXT("Your mother sent me the picture of the first building. It looks like a stack of pancakes. I have put it on the fridge.\nYour great-grandfather had one hundred and fifty square feet, two windows and a sandwich he was not supposed to have. You are printing walls out of the ground. He would have asked how thick, and then he would have knocked on one.\nPlease eat something that is not from a tube. Please sleep. I know that you do neither.\nI found the old typewriter. I still hit it too hard."),
			TEXT("All my love,"), TEXT("Grandma Nora"), TEXT("Arrives when the first building of the Moonbase stands"), [] { return A9Base::Stage(A9LunarMemory::Get().Base) >= 1; } },
		{ TEXT("18 June 2029"), TEXT("More Gently Than the Car"), TEXT("Nora Marlow, age 78"), TEXT("Dear Ida,"),
			TEXT("I watched you dock. I had the numbers on a second screen, because I cannot help it.\nIn my day I sat on the other end of the radio for eleven of those, and I never once breathed out until the latches closed. It turns out that it is worse when it is your granddaughter. Nobody warns you.\nYou came in more gently than my father parked the car. That is a family joke. Ask your mother. If she does not know it, I have failed.\nThe tomatoes are up."),
			TEXT("Love,"), TEXT("Grandma"), TEXT("Arrives after a visit to Meridian Station"), [] { return Flew(TEXT("Station")); } },
		{ TEXT("5 October 2029"), TEXT("One Good Window"), TEXT("Nora Marlow, age 78"), TEXT("My dear Ida,"),
			TEXT("You wrote that the lounge is finished and that there are two chairs. I have thought about those two chairs all week.\nI asked my father once what it was like when it was quiet. He did not answer for so long that I thought the line was dead. Then he said: you can see everyone from there, and no one is shouting.\nSit down in one of them for me. Leave the other one empty for a minute. He would have liked it.\nThere is something small in the envelope. It is green. You can hold it, but you cannot keep it."),
			TEXT("Always,"), TEXT("Nora"), TEXT("Arrives when the Observation Lounge is finished"), [] { return A9LunarMemory::Get().Base.bLoungeHere; } },
		{ TEXT("19 November 2029"), TEXT("What He Wrote"), TEXT("Nora Marlow, age 78"), TEXT("My dear Ida,"),
			TEXT("I have read your message so many times that I know where the commas are.\nI always believed he found those words on the telephone, that minute, because I had asked. He had found them in July 1969. He scratched them into a landing leg with a hammer, came home, and never mentioned it. That is so like him that I laughed, and then for a while I did not.\nHe wrote my name first. I would like you to know that I noticed.\nTonight I went out to the field and looked at the front of it. It seemed rude not to.\nThank you for going to look."),
			TEXT("Always,"), TEXT("Nora"), TEXT("Arrives after you read what is written at an old landing site"), [] { return A9LunarMemory::Get().bLegRead; } },
		// Sona eklenir: okundu bilgisi sıraya bağlıdır.
		{ TEXT("1 December 2029"), TEXT("It Was Green"), TEXT("Nora Marlow, age 78"), TEXT("My dear Ida,"),
			TEXT("There is one thing I never told anybody, because it sounds made up. The morning he left I was on the beach with ten thousand people. When the rocket was small enough to cover with a thumb, a star fell behind it. Green, and then white. Nobody near me said a word about it.\nI can tell you how many of those burn up in a day, and that one of them had to be somewhere. I made a wish anyway, and I was cross with myself all the way home.\nWhen he was old I asked him if he had seen it. He said no, he had been busy. Half an hour later, over the washing up, he said: it was green.\nI have no lesson for you. I only wanted somebody to have it."),
			TEXT("Always,"), TEXT("Nora"), TEXT("Arrives after a star falls behind your rocket"), [] { return A9LunarMemory::Get().bLaunchStar; } },
	};
	return L;
}

bool A9Letters::Here(int32 I) { return All().IsValidIndex(I) && ((bEveryLetter && A9Save::IsTest()) || All()[I].Arrived()); }
bool A9Letters::IsRead(int32 I) { const UA9CampaignMeta* M = LetterMeta(); return M && I >= 0 && I < 31 && (M->LettersRead & (1 << I)); }

void A9Letters::MarkRead(int32 I)
{
	UA9CampaignMeta* M = LetterMeta();
	if (!M || !Here(I) || I >= 31 || IsRead(I)) { return; }
	M->LettersRead |= 1 << I;
	A9Save::Touch(EA9SaveCat::Meta);
	UE_LOG(LogA9Letters, Display, TEXT("[A9] Mektup okundu: %s"), All()[I].Title);
}

int32 A9Letters::Count() { int32 N = 0; for (int32 i = 0; i < All().Num(); ++i) { N += Here(i) ? 1 : 0; } return N; }
int32 A9Letters::Unread() { int32 N = 0; for (int32 i = 0; i < All().Num(); ++i) { N += Here(i) && !IsRead(i) ? 1 : 0; } return N; }
