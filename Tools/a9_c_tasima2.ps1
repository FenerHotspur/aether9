# C'den D'ye taşıma: kopyala, her dosyayı ad+boy+tarihle doğrula, eski klasörü yana al, yerine bağlantı kur, en son yana alınanı kaldır.
# Doğrulanmayan hiçbir şey yerinden oynamaz. Geri alma: C_Tasima_Geri.ps1. Kayıt: C_Tasima.csv, C_Tasima.txt
$ErrorActionPreference = 'Stop'
$o = Join-Path $PSScriptRoot 'C_Tasima2.txt'; $csv = Join-Path $PSScriptRoot 'C_Tasima2.csv'
function Yaz($t) { "$(Get-Date -Format HH:mm:ss) $t" | Out-File $o -Append -Encoding utf8 }
"TASIMA $(Get-Date -Format s) C bos $([math]::Round((Get-PSDrive C).Free/1GB,1)) D bos $([math]::Round((Get-PSDrive D).Free/1GB,1))" | Out-File $o -Encoding utf8
$u = $env:USERPROFILE; $d = "$u\Documents"; $a = "$d\Projelerim\Oyunlarim\Aether9"
$k2 = 'D:\Spilbibliotek\Flyttet fra C'; $sv = "$a\Saved"; $kd = 'D:\Oyunlarim\Aether9_Kayitlar\Saved'
$P = @()   # kaynak, hedef, baglanti kurulsun mu
foreach ($v in 34..40) { $P += ,@("$a\Aether9_Windows_Demo_v$v", "D:\Oyunlarim\Aether9_Demolar\Aether9_Windows_Demo_v$v") }
# Eski deneme kayitlari; calisan isin kullandiklari (ge_tunel, ge_oztest, Screenshots, Eski_Asil, Logs, SaveGames) yerinde kalir
Get-ChildItem -LiteralPath $sv -Directory -Force | Where-Object { ($_.Name -match '^(er_|ge_|Eski_tasindi$|fsrx$|StagedBuilds$)') -and ($_.Name -notmatch '^ge_(tunel|oztest)$') -and -not ($_.Attributes -band [IO.FileAttributes]::ReparsePoint) } | ForEach-Object { $P += ,@($_.FullName, "$kd\$($_.Name)") }
$P += ,@("$d\Projelerim\Oyunlarim\Forge-X", 'D:\Oyunlarim\Forge-X')
$P += ,@("$d\Projelerim\Danish-AntTube", "$k2\Documents\Projelerim\Danish-AntTube")
$P += ,@("$u\Setup Guide In-Editor Tutorial", "$k2\Setup Guide In-Editor Tutorial")
$P += ,@("$u\.ses-studyosu", "$k2\.ses-studyosu")
$P += ,@('C:\Android', "$k2\Android")
$P += ,@("$u\.android", "$k2\.android")
function Liste($k) { $h = @{}; $n = (Get-Item -LiteralPath $k -Force).FullName.Length; Get-ChildItem -LiteralPath $k -Recurse -Force -File | ForEach-Object { $h[$_.FullName.Substring($n)] = "$($_.Length)|$([math]::Floor($_.LastWriteTimeUtc.Ticks/20000000))" }; return $h }
foreach ($x in $P) {
  $k = $x[0]; $h = $x[1]; $ad = Split-Path $k -Leaf
  try {
    if (-not (Test-Path -LiteralPath $k)) { Yaz "ATLANDI yok: $ad"; continue }
    $g = Get-Item -LiteralPath $k -Force
    if ($g.Attributes -band [IO.FileAttributes]::ReparsePoint) { Yaz "ATLANDI zaten baglanti: $ad"; continue }
    if (Get-ChildItem -LiteralPath $k -Recurse -Force -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint } | Select-Object -First 1) { Yaz "ATLANDI icinde baglanti var: $ad"; continue }
    if ((Test-Path -LiteralPath $h) -and $ad -ne 'Forge-X') { Yaz "ATLANDI hedef dolu: $h"; continue }      # Forge-X'in dun geceki kopyasi tamamlanir
    if ((Get-PSDrive D).Free -lt 40GB) { Yaz "DURDU: D'de 40 GB'tan az bos yer"; break }
    New-Item -ItemType Directory -Force (Split-Path $h) | Out-Null
    robocopy $k $h /E /COPY:DAT /DCOPY:DAT /R:1 /W:1 /MT:4 /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { Yaz "HATA kopya $ad kod $LASTEXITCODE, yerinde birakildi"; continue }
    $A1 = Liste $k; $B1 = Liste $h; $fark = 0
    foreach ($f in $A1.Keys) { if ($B1[$f] -ne $A1[$f]) { if (-not $B1[$f] -or (Get-FileHash -LiteralPath "$k$f").Hash -ne (Get-FileHash -LiteralPath "$h$f").Hash) { $fark++ } } }
    if ($fark -gt 0 -or $A1.Count -ne $B1.Count) { Yaz "HATA dogrulama $ad fark $fark, $($A1.Count)/$($B1.Count), yerinde birakildi"; continue }
    $e = "$k.__tasindi"
    try { Rename-Item -LiteralPath $k -NewName (Split-Path $e -Leaf) } catch { Yaz "ACIK dosya var, yerinde birakildi: $ad"; continue }
    cmd /c mklink /J "$k" "$h" | Out-Null
    if (-not (Test-Path -LiteralPath $k) -or (Get-ChildItem -LiteralPath $k -Force | Measure-Object).Count -ne (Get-ChildItem -LiteralPath $h -Force | Measure-Object).Count) { if (Test-Path -LiteralPath $k) { cmd /c rmdir "$k" }; Rename-Item -LiteralPath $e -NewName $ad; Yaz "HATA baglanti $ad, geri alindi"; continue }
    [pscustomobject]@{ Zaman = (Get-Date -Format s); Kaynak = $k; Hedef = $h; Dosya = $A1.Count } | Export-Csv $csv -Append -NoTypeInformation -Encoding utf8
    cmd /c rd /s /q "$e"
    Yaz "TAMAM $ad  $($A1.Count) dosya  C bos $([math]::Round((Get-PSDrive C).Free/1GB,1))$(if (Test-Path -LiteralPath $e) { '  (eski kopyanin bir bolumu kaldi)' })"
  } catch { Yaz "HATA $ad : $($_.Exception.Message)" }
}
# Tek dosyalik eski arsivler: kopyala, ozetini karsilastir, sonra eskisini kaldir
New-Item -ItemType Directory -Force $kd | Out-Null
Get-ChildItem -LiteralPath $sv -File -Force | Where-Object { $_.Length -gt 5MB -and $_.Extension -in '.tar','.zip' -and $_.Name -notmatch '^(ge_(tunel|oztest)\.tar|er_p)' } | ForEach-Object {
  try { $h = Join-Path $kd $_.Name; if (Test-Path -LiteralPath $h) { Yaz "ATLANDI hedefte var: $($_.Name)"; return }
    Copy-Item -LiteralPath $_.FullName -Destination $h
    if ((Get-FileHash -LiteralPath $_.FullName).Hash -eq (Get-FileHash -LiteralPath $h).Hash) { $n = $_.FullName; $b = $_.Length; Remove-Item -LiteralPath $n -Force; [pscustomobject]@{ Zaman = (Get-Date -Format s); Kaynak = $n; Hedef = $h; Dosya = 1 } | Export-Csv $csv -Append -NoTypeInformation -Encoding utf8; Yaz "TAMAM $($_.Name)  $([math]::Round($b/1MB)) MB" } else { Yaz "HATA ozet $($_.Name), yerinde birakildi" }
  } catch { Yaz "HATA $($_.Name) : $($_.Exception.Message)" }
}
"BITTI $(Get-Date -Format s) C bos $([math]::Round((Get-PSDrive C).Free/1GB,1)) D bos $([math]::Round((Get-PSDrive D).Free/1GB,1))" | Out-File $o -Append -Encoding utf8
"DISK $((Get-PhysicalDisk | ForEach-Object { "$($_.FriendlyName) $($_.MediaType)" }) -join ' | ')" | Out-File $o -Append -Encoding utf8
"SON" | Out-File $o -Append -Encoding utf8
