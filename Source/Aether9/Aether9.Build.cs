// Aether9.Build.cs
// Proje sihirbazının ürettiği dosyanın yerine geçer (modül adı: Aether9).
//
// Derleme hızı (Ryzen 5 2500U, 4 çekirdek / 8 iş parçacığı, 16 GB):
//   - Paylaşımlı PCH: motorun hazır önderlenmiş başlıkları kullanılır; modül kendi PCH'sini
//     derlemez (kendi PCH'miz her başlık değişiminde ~50 dosyanın tamamını yeniden derletirdi).
//   - Unity build kapalı (23.12.2026): adsız alanlardaki eş adlar (Root, Ease, Red) birleşik derlemede çakışıyor;
//   - IWYU: her dosya yalnızca gerekeni içerir; artımlı derlemede daha az dosya etkilenir.
// Makine genelindeki ayarlar (aynı anda kaç derleme işi, adaptif unity) BuildConfiguration.xml
// dosyasındadır; PART6_KURULUM.md bölüm 8.7'ye bak.

using System.IO;
using UnrealBuildTool;

public class Aether9 : ModuleRules
{
	public Aether9(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		IWYUSupport = IWYUSupport.Full;

		// Tam derlemede en hızlısı. Bir "başlık eksik" hatasını ayıklarken geçici olarak
		// false yap: unity build eksik #include'ları gizleyebilir.
		bUseUnity = false;   // dosyalar arası ad çakışması: her .cpp kendi başına derlenir (artımlı derleme yine hızlı)

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core",
			"ImageCore",
			"CoreUObject",
			"Engine",
			"InputCore",
			"ApplicationCore",   // kumanda: düğme adları, bağlantı olayı
			"EnhancedInput",
			// Part 2: fizik iş parçacığı (async physics tick) erişimi
			"PhysicsCore",
			"Chaos",
			// Part 4: kokpit ekranları (widget -> render target)
			"UMG",
			"Slate",
			"SlateCore",
			"RenderCore",
			// Tarih arşivi: Content/Data/HistoricalMissions.json
			"Json",
			// Dünya'ya dönüş: plazma, RCS, sıçrama parçacıkları
			"Niagara",
			"LevelSequence",
			"MovieScene",
			"CinematicCamera",
			// Content/Movies: filmler, brifing klipleri, açılış filmi
			"MediaAssets",
			"AudioMixer",
			// a9.Bench: GPU zamanı ve video belleği istatistikleri
			"RHI",
			// Ay üssünün toprak setleri: araziye oturan ağ oyunda kurulur
			"MeshDescription",
			"StaticMeshDescription",
			// Yeni açık dünya haritası (27 Aralık 2026): gerçek arazi
			"Landscape"
		});
		if (Target.bBuildEditor) { PrivateDependencyModuleNames.AddRange(new string[] { "UnrealEd" }); }      // harita kurucu ve envanter resimleri; oyuna girmez

		// Çevrimdışı konuşma tanıma (whisper.cpp, MIT). Başlık her zaman var; program ve model bilgisayarda varsa pakete girer.
		PrivateIncludePaths.Add(Path.Combine(ModuleDirectory, "..", "ThirdParty", "Whisper", "include"));
		string Whisper = Path.GetFullPath(Path.Combine(ModuleDirectory, "..", "..", "ThirdParty", "Whisper"));
		if (Target.Platform == UnrealTargetPlatform.Win64 && Directory.Exists(Whisper))
		{
			foreach (string One in Directory.GetFiles(Whisper)) { if (!One.EndsWith("ggml-base-q5_1.bin")) RuntimeDependencies.Add(One, StagedFileType.NonUFS); }
		}
	}
}
