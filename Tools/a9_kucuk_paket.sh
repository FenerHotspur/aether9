# küçük paket: yalnız son gönderimden beri değişen Florida dosyaları + senaryolar.  kucuk.sh <eski hash> [A9S dosyaları]
cd /home/claude/aether9; B=$1; shift; python3 Tools/a9_standart.py $B || { echo "PAKET YOK: standart kapisi"; exit 1; }; rm -rf /tmp/kp /tmp/kp.zip /mnt/user-data/outputs/a9/er_p.*; mkdir -p /tmp/kp/Saved
for f in $(git diff --name-only $B HEAD -- Aether9.uproject Source Tools Config Kaynak_Varliklar/Florida Kaynak_Varliklar/Paket/OyuncuEvi Kaynak_Varliklar/08_Ses/Ev Kaynak_Varliklar/AnaMenu Content/Data/Language Content/Florida Content/Data/A9_ES_Zemin.bin Content/Data/Media Content/Data/A9_MeseYolu.bin); do mkdir -p /tmp/kp/$(dirname $f); cp $f /tmp/kp/$f; done
for s in "$@"; do cp /tmp/ek/S/A9S_$s.txt /tmp/kp/Saved/; done
(cd /tmp/kp; zip -qr /tmp/kp.zip .); split -b 20971520 -d -a 3 --numeric-suffixes=1 /tmp/kp.zip /mnt/user-data/outputs/a9/er_p.; unzip -l /tmp/kp.zip; ls -la /mnt/user-data/outputs/a9/er_p.*; git rev-parse --short HEAD > /tmp/son_gonderilen
