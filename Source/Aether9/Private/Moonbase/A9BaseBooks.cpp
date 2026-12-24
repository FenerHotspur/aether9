// A9BaseBooks.cpp
// HAB-01'in kitaplığı (sahibin resmi, Tools/a9_kitap_mesh.py): raf, kitap listesi ve okuma. Kalınan yer kitap başına kayda yazılır.

#include "Moonbase/A9BaseSite.h"

#include "Blueprint/UserWidget.h"
#include "Components/StaticMeshComponent.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Library/A9Books.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Save/A9SaveStore.h"
#include "UI/A9BaseBoardWidget.h"
#include "UI/A9BookWidget.h"

namespace
{
	constexpr int32 BookHab = static_cast<int32>(EA9Building::Habitat), RowBook = 900;
	constexpr double BookYaw = 101.0, BookR = 442.0, BookFloor = 30.0;      // cm, yapı ekseni; duvarın iç yüzü 475

	FAutoConsoleCommandWithWorldAndArgs CmdBooks(TEXT("a9.Kitap"), TEXT("Kitaplık: bak | ac <0-18> | cevir <1|-1> | kapat | durum"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			AA9BaseSite* S = AA9BaseSite::Find(World);
			if (S && A9Save::IsTest()) { S->BookTest(Args); }
		}));
}

void AA9BaseSite::TickBooks()
{
	const FA9BaseRecord& B = Rec();
	if (Shelf || B.Buildings[BookHab].Unpacked < 1.f) { return; }
	const FRotator R(0.0, BookYaw, 0.0);
	const FTransform W = FTransform(R, R.Vector() * BookR + FVector(0, 0, BookFloor)) * Place(BookHab);
	Shelf = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_LB_Kitaplik.SM_LB_Kitaplik"));
	Shelf->SetWorldTransform(W);
	Shelf->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	UStaticMeshComponent* G = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_LB_KitaplikCam.SM_LB_KitaplikCam"));
	G->SetWorldTransform(W);
	G->SetCastShadow(false);
}

bool AA9BaseSite::AtBooks(const FVector& P) const
{
	if (!Shelf || !A9Base::Running(Rec(), EA9Building::Habitat)) { return false; }
	const FVector L = Local(BookHab, P);
	return FVector::Dist2D(L, FRotator(0.0, BookYaw, 0.0).Vector() * (BookR - 78.0)) < 95.0;
}

void AA9BaseSite::FillBooks()
{
	const FA9BaseRecord& B = Rec();
	Board->Title = TEXT("Library");
	Board->Foot = TEXT("Up / Down: choose      E or Enter: read      Q or Backspace: back");
	for (int32 i = 0; i < A9Books::Count; ++i)
	{
		const int32 Long = A9Books::Length(i), At = B.BookAt.IsValidIndex(i) ? B.BookAt[i] : 0;
		FA9BoardRow& X = Board->Rows.AddDefaulted_GetRef();
		X.Text = A9Books::Book(i).Title;
		X.Value = Long < 1000 ? FString(TEXT("Not on board")) : At > 0 ? FString::Printf(TEXT("%.0f%%"), FMath::Max(1.f, 100.f * At / Long)) : FString();
		X.bEnabled = Long >= 1000;
		RowParam.Add(RowBook + i);
	}
	const int32 I = RowParam.IsValidIndex(Pick) ? RowParam[Pick] - RowBook : 0;
	const FA9Book& K = A9Books::Book(I);
	TArray<FString>& S = Board->Side;
	S.Add(FString(TEXT("#")) + K.Title);
	S.Add(K.Author);
	S.Add(K.Edition);
	S.Add(TEXT(""));
	S.Add(TEXT("The books are in English. Your place is kept."));
}

void AA9BaseSite::OpenBook(int32 I)
{
	if (!A9Books::Exists(I)) { return; }
	if (!Reader)
	{
		if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { Reader = CreateWidget<UA9BookWidget>(PC, UA9BookWidget::StaticClass()); }
		if (!Reader) { return; }
		Reader->AddToViewport(12);
	}
	FA9BaseRecord& B = Rec();
	B.BookAt.SetNumZeroed(FMath::Max(B.BookAt.Num(), A9Books::Count));
	OpenPanel(EPanel::Closed);
	Reader->Open(I, B.BookAt[I]);
	Sound(TEXT("SW_EX_Kayit"), 0.2f);
}

bool AA9BaseSite::IsReading() const { return Reader && Reader->IsOpen(); }

void AA9BaseSite::BookKey(int32 Way)
{
	if (!IsReading()) { return; }
	FA9BaseRecord& B = Rec();
	if (Way) { if (Reader->Turn(Way)) { B.BookAt[Reader->GetBook()] = Reader->GetAt(); Sound(TEXT("SW_EX_Kayit"), 0.12f); } return; }
	Reader->Close();
	Save(true);
	OpenPanel(EPanel::Books);
}

void AA9BaseSite::BookTest(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	const int32 N = Args.Num() > 1 ? FCString::Atoi(*Args[1]) : 0;
	if (A == TEXT("bak"))
	{
		const FTransform T = Place(BookHab);
		const FVector D = FRotator(0.0, BookYaw, 0.0).Vector(), Side(-D.Y, D.X, 0.0);
		const double Far = N ? 95.0 : 235.0;
		ShowView(true, T.TransformPosition(D * (BookR - 18.0 - Far) + Side * (N ? 34.0 : -60.0) + FVector(0, 0, BookFloor + (N ? 142.0 : 158.0))), T.TransformPosition(D * BookR + Side * (N ? 28.0 : 0.0) + FVector(0, 0, BookFloor + (N ? 138.0 : 112.0))), N ? 58.f : 62.f);
		ViewHold = 6.f;
	}
	else if (A == TEXT("liste")) { OpenPanel(EPanel::Books); }
	else if (A == TEXT("ac")) { OpenBook(N); }
	else if (A == TEXT("cevir")) { BookKey(N < 0 ? -1 : 1); }
	else if (A == TEXT("kapat")) { BookKey(0); }
	int32 Have = 0;
	for (int32 i = 0; i < A9Books::Count; ++i) { Have += A9Books::Exists(i) ? 1 : 0; }
	UE_LOG(LogTemp, Display, TEXT("[A9] KITAP raf %d, metin %d/%d, açık %d, yer %d / %d"), Shelf ? 1 : 0, Have, A9Books::Count, IsReading() ? Reader->GetBook() : -1, IsReading() ? Reader->GetAt() : 0, IsReading() ? A9Books::Text(Reader->GetBook()).Len() : 0);
}
