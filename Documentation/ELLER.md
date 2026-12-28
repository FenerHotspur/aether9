# Motosiklet ve bisiklet: sürücünün elleri ve kolları (sahip, 2026-12-28 05:27: "oyuncu buna ikna olmaz")

Hatalar: (1) elin yaw işareti ters: bilek sürücüye değil dışa bakıyor, avuç gidonu çapraz kesiyordu; (2) kol yoktu, eldiven bilekte bitiyordu ve uzay eldiveninin manşeti görünüyordu.
Yeni: el gidonun kendi eksenine oturur (model dosyasından ölçüldü), parmak açıları elciğin kalınlığına göre hesaplandı (`Tools/a9_el_tutus.py`), kol iki kemikli hesapla omuzdan bileğe iner, dirsek aşağı ve dışa düşer. Gaz açılınca sağ bilek düşer; frende ve debriyajda iki parmak kola uzanır.
Ceket kolu kendi modelimiz: `Tools/blender/a9_moto_kol.py`. Eldivenin manşeti `M_FL_Eldiven` ile kesilir.
Durum: burada çizilip bakıldı; oyunda henüz denenmedi. Uzay eldiveni, Ay ve Mars'taki eller değişmedi.
