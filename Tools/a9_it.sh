#!/bin/bash
# GÜVENLİ İTME: önce uzaktaki ucu okur, gidecek dosyalara bakar, yasak bir şey varsa ya da denetim çalışamazsa İTMEZ. Zorla itme yoktur.
#   29 Aralık 2026: denetim satırı hata verdi ama arkasındaki itme yine de çalıştı; giden 37 dosya sonradan bakıldı, temizdi.
set -euo pipefail
cd "$(dirname "$0")/.."; D=feat/cape-halcyon
[ "$(git rev-parse --abbrev-ref HEAD)" = "$D" ] || { echo "DUR: dal $D degil"; exit 1; }
U=$(git ls-remote origin "refs/heads/$D" | cut -f1); [ -n "$U" ] || { echo "DUR: uzaktaki uc okunamadi"; exit 1; }
git cat-file -e "$U^{commit}" 2>/dev/null || { echo "DUR: uzakta bilinmeyen commit var, once al"; exit 1; }
git merge-base --is-ancestor "$U" HEAD || { echo "DUR: dallar ayrilmis"; exit 1; }
F=$(git log --format= --name-only "$U..HEAD" | sort -u); [ -n "$F" ] || { echo "itilecek bir sey yok"; exit 0; }
YASAK='MAY\.md|MAY_GUNLUK|El_Kitaplari|Florida/Radyo/|A9_Hareket|Ekip/Beden/|yalniz_yerel|\.uasset$|\.umap$|\.env|Historic/Apollo|ge_otobus|A9_Klip_(19|20|21)|Kasaba/vitrin'
if grep -E "$YASAK" <<<"$F"; then echo "DUR: yukaridaki dosyalar itilemez"; exit 1; fi
if git log -p --format= "$U..HEAD" -- '*.py' '*.md' '*.cpp' '*.h' '*.txt' '*.json' '*.bat' ':!Tools/a9_it.sh' | grep -aE '^\+.*(ghp_[A-Za-z0-9]{20}|github_pat_|EpicAccountId|LoginId|BEGIN [A-Z ]*PRIVATE KEY)' | cut -c1-80; then echo "DUR: gizli bilgi olabilir"; exit 1; fi
echo "$(wc -l <<<"$F") dosya temiz"; [ "${1:-}" = "bak" ] && exit 0
git push origin "$D"
