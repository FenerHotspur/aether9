# Koruma denetimi: Florida dışındaki Content dosyalarından korumadan (27 Aralık 2026 14:25) sonra yazılanlar. Yalnız okur.   Çıktı: Saved\A9_Koruma.txt (zaman | bayt | sha256 | yol)
$k=Split-Path -Parent $PSScriptRoot; $s=[datetime]'2026-12-27T14:25:00'
$t=Get-ChildItem (Join-Path $k 'Content') -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.FullName -notlike '*\Florida\*' }
$n=$t | Where-Object { $_.LastWriteTime -gt $s } | Sort-Object LastWriteTime | ForEach-Object { '{0:yyyy-MM-dd HH:mm} | {1} | {2} | {3}' -f $_.LastWriteTime,$_.Length,(Get-FileHash $_.FullName -Algorithm SHA256).Hash.Substring(0,16),$_.FullName.Substring($k.Length+1) }
@("toplam $($t.Count) dosya, sonradan yazilan $(@($n).Count)")+$n | Set-Content (Join-Path $k 'Saved\A9_Koruma.txt') -Encoding UTF8
