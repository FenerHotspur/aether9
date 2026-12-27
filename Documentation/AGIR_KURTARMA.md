# AĞIR KURTARMA: oyunun açılış görevi (tasarım, 28 Aralık 2026). Durum: YAPILMADI, sıra eski şehirden sonra
Metin `gorev_agir_kurtarma_2026-12-28.txt`; yükler ve kaynaklar `Kaynak_Varliklar/Florida/AgirKurtarma/sahip/NOT.md`. Kural `ELDEN_ELE.md`: sorumluluk telsizle geçince bakış açısı da geçer.

| Sahne | Oyuncu kim | Yaptığı iş | Sonrakine ne kalır |
|---|---|---|---|
| 0 Hesap | mühendis | ağırlık merkezini bulur, askı açısını ve zincir yerlerini seçer | halata binen yük, dorsedeki denge |
| 1 Yükleme | vinççi | F-1 motorunu alçak dorseye indirir, sallantıyı söndürür | yükün dorsedeki yeri (ağırlık merkezi) |
| 2 Bağlama ve yol | 1. şoför | zincirleri gerer, düz vitesle sürer | zincir gerginliği, motorun ısısı |
| 3 Arıza | 1. şoför | ısı yükselir; yavaşlarsa daha uzağa gider, zorlarsa erken kalır; kenara çeker, takoz koyar, telsiz açar | aracın durduğu yer ve eğim |
| 4 Kurtarma | 2. şoför | arızalı çekiciyi ayırır, dorseyi kendi çekicisine alır | teslim saati |
| 4b Rüzgâr | meteorolog | balon bırakır, açıölçerle izler, yüksekteki rüzgârı hesaplar, uçuş penceresini verir | helikopterin karşılaştığı rüzgâr |
| 5 Ses | yerdeki herkes | helikopter önce duyulur, sonra görünür; kamera ona geçer | |
| 6 Koni | yük sorumlusu | arkaya bakan koltuktan koniyi beşiğe indirir | sallantı ve hizalama |
| 7 Atölye | teknisyen | köprü vinç, muayene, iki teslim fişi | defterde yazan gerçek sonuç |
| 8 Kayıt | mühendis | darbe kaydedicisinin kâğıdını okur: sert fren, sallantı ve iniş çizgide durur | kabul, onarım ya da ret |

## Kurallar
- Arızanın sebebi vardır: su kaçıran hortum. Önceden belirtisi vardır (yerde damla, koku yerine buhar, ibrede yavaş yükselme). Isı, gerçek ısı dengesiyle hesaplanır; zaman sayacı değildir. Oyuncu dikkat ederse arıza daha hafif olur ama kurtarma yine gerekir.
- Görev ancak gerçekten yapılan işle ilerler: zincir gergin mi, yük beşikte mi, takoz kondu mu ölçülür.
- Kolay: yardım; Normal: karar; Zor: ayrıntılı işlem. Fizik üçünde de aynıdır.
- Kayıt her sahnenin içinde: yük, ısı, zincir, araçların yeri.
- Araçlar Motor Pool 08 emeğiyle: her parça ayrı ve çalışır. Ay ve Mars'a dokunulmaz.

## Mühendis ve bilim insanı (sahibin sorusu 28 Aralık 02:09; Ada önerdi, sahnelere eklendi)
- Mühendis: askı halatındaki çekme T = W / (n sin a) ile hesaplanır (a: halatın yatayla açısı); yanlış açı gerçekten daha çok yük bindirir. Yoldaki arızada göstergeleri telsizden dinler, sebebi bulur.
- Meteorolog: pilot balonu bilinen hızla yükselir; dakikada bir okunan yan ve yükseklik açısından rüzgâr çıkar. Aynı rüzgâr `AA9Sky` havasından gelir ve helikopteri ile yükü gerçekten iter.
- Kolay: hesabı oyun gösterir. Normal: seçenekler. Zor: cetvelle kendisi yapar. Fizik aynıdır.
- Yapımdan önce kaynak aranacak: balon yükselme hızı, darbe kaydedicinin dönemi. Bulunmayan bilgi KABUL diye yazılır.

## Yapım sırası (her adım oyunda denenmeden sonrakine geçilmez)
1 çekici  2 alçak dorse ve beşinci teker fiziği  3 F-1 motoru ve taşıma arabası  4 gezer vinç ve askıda yük fiziği  5 yol ve arıza  6 ikinci çekici ve aktarma  7 vinç helikopteri, koni ve kamera  8 BAY 3 atölyesi  9 baştan sona, kayıtlı, paketli deneme
