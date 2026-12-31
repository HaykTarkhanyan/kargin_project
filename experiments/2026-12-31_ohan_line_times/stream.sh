#!/bin/bash
# stream.sh <name> <part>...: one Colab CPU machine per part; a part with a result is skipped, so it can be run again
D="$(cd "$(dirname "$0")" && pwd)"; name=$1; shift
for k in "$@"; do
  P="$D/all/part$k"; [ -s "$P/words.zip" ] && { echo "part$k: have it"; continue; }
  for try in 1 2; do
    s="$name$k$try"; echo "### part$k try $try $(date +%H:%M:%S)"
    if colab new -s $s < /dev/null > "$P/log$try.txt" 2>&1 && colab upload -s $s "$P/clips.zip" /content/clips.zip < /dev/null >> "$P/log$try.txt" 2>&1 && colab upload -s $s "$D/tinyasr.mjs" /content/tinyasr.mjs < /dev/null >> "$P/log$try.txt" 2>&1; then
      colab exec -s $s --timeout 3300 -f "$D/run_ohan.py" < /dev/null >> "$P/log$try.txt" 2>&1
      grep -q "^DONE" "$P/log$try.txt" && colab download -s $s /content/words.zip "$P/words.zip" < /dev/null >> "$P/log$try.txt" 2>&1
    fi
    colab stop -s $s < /dev/null >> "$P/log$try.txt" 2>&1
    [ -s "$P/words.zip" ] && { echo "part$k ok $(date +%H:%M:%S)"; break; }
    echo "part$k FAILED try $try"; sleep 60
  done
done
echo "stream $name finished $(date +%H:%M:%S)"
