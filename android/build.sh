#!/usr/bin/env bash
# One dependency-free Android app. Use the Android SDK and JDK 17+.
set -euo pipefail
cd "$(dirname "$0")/.."
sdk="${ANDROID_HOME:-${ANDROID_SDK_ROOT:?Set ANDROID_HOME to your Android SDK}}"
bt="$sdk/build-tools/${BUILD_TOOLS_VERSION:-35.0.0}"
jar="$sdk/platforms/android-35/android.jar"
[ -f "$jar" ] && [ -x "$bt/d8" ] || { echo 'Install platforms;android-35 and build-tools;35.0.0' >&2; exit 1; }
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
mkdir -p "$work"/{assets,classes,dex} android/out
python3 - "$work/assets/controller.html" <<'PY'
from pathlib import Path
from ThumbDeck import PAGE
import sys
assert PAGE.count('const android=false;') == 1
page = PAGE.replace('const android=false;', 'const android=true;')
policy = """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src ws:; img-src data:; base-uri 'none'; form-action 'none'">"""
Path(sys.argv[1]).write_text(page.replace('<head>', '<head>'+policy), encoding='utf-8')
PY
"$bt/aapt2" compile --dir android/res -o "$work/res.zip"
"$bt/aapt2" link -o "$work/app.apk" -I "$jar" --manifest android/AndroidManifest.xml \
  -A "$work/assets" "$work/res.zip"
javac -encoding UTF-8 -source 8 -target 8 -bootclasspath "$jar" -d "$work/classes" android/src/*.java
"$bt/d8" --lib "$jar" --min-api 26 --output "$work/dex" "$work"/classes/io/github/atomicgarou/thumbdeck/*.class
(cd "$work/dex" && zip -q -0 "$work/app.apk" classes.dex)
"$bt/zipalign" -f 4 "$work/app.apk" "$work/aligned.apk"
if [ -z "${THUMBDECK_KEYSTORE:-}" ]; then
  export THUMBDECK_KEYSTORE="$work/preview.jks"
  export THUMBDECK_PASSWORD="$(openssl rand -hex 32)"
  keytool -genkeypair -noprompt -keystore "$THUMBDECK_KEYSTORE" -storepass:env THUMBDECK_PASSWORD \
    -keypass:env THUMBDECK_PASSWORD -alias thumbdeck -keyalg RSA -keysize 3072 -validity 3650 \
    -dname 'CN=ThumbDeck Preview' >/dev/null
fi
"$bt/apksigner" sign --ks "$THUMBDECK_KEYSTORE" --ks-key-alias thumbdeck \
  --ks-pass env:THUMBDECK_PASSWORD --key-pass env:THUMBDECK_PASSWORD \
  --out android/out/ThumbDeck.apk "$work/aligned.apk"
"$bt/apksigner" verify --verbose --print-certs android/out/ThumbDeck.apk
"$bt/aapt2" dump badging android/out/ThumbDeck.apk | sed -n "1,20p"
sha256sum android/out/ThumbDeck.apk
