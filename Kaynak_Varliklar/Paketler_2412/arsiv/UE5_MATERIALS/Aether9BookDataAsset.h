#pragma once
#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "Aether9BookDataAsset.generated.h"

USTRUCT(BlueprintType)
struct FAether9Chapter
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 ChapterIndex = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FText ChapterTitle;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FString TextContentPath; // Relative path to verified PD JSON/TXT chunk
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 StartPage = 1;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 PageCount = 1;
};

UCLASS(BlueprintType)
class AETHER9_API UAether9BookDataAsset : public UPrimaryDataAsset
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Identity") FString ArchiveCode;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Identity") FText Title;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Identity") FText OriginalTitle;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Identity") FText Author;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="History") FString OriginalPublicationYear;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="History") FString OriginalLanguage;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="History") FString TranslationAttribution;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="History") FString HistoricalPublisher;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="History") FText HistoricalSignificanceNote;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Legal") FString PublicDomainStatus;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Legal") int32 ProjectGutenbergId = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Assets") TSoftObjectPtr<UStaticMesh> ClosedMesh;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Assets") TSoftObjectPtr<UStaticMesh> OpenMesh;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Assets") TSoftObjectPtr<UTexture2D> BaseColorTexture;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Content") TArray<FAether9Chapter> Chapters;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Content") int32 TotalPages = 0;
};
