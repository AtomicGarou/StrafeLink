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
from StrafeLink import PAGE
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
"$bt/d8" --lib "$jar" --min-api 26 --output "$work/dex" "$work"/classes/io/github/atomicgarou/strafelink/*.class
(cd "$work/dex" && zip -q -0 "$work/app.apk" classes.dex)
"$bt/zipalign" -f 4 "$work/app.apk" "$work/aligned.apk"
if [ -z "${STRAFELINK_KEYSTORE:-}" ]; then
  export STRAFELINK_KEYSTORE="$work/preview.jks"
  export STRAFELINK_PASSWORD="$(openssl rand -hex 32)"
  keytool -genkeypair -noprompt -keystore "$STRAFELINK_KEYSTORE" -storepass:env STRAFELINK_PASSWORD \
    -keypass:env STRAFELINK_PASSWORD -alias strafelink -keyalg RSA -keysize 3072 -validity 3650 \
    -dname 'CN=StrafeLink Preview' >/dev/null
fi
"$bt/apksigner" sign --ks "$STRAFELINK_KEYSTORE" --ks-key-alias strafelink \
  --ks-pass env:STRAFELINK_PASSWORD --key-pass env:STRAFELINK_PASSWORD \
  --out android/out/StrafeLink.apk "$work/aligned.apk"
"$bt/apksigner" verify --verbose --print-certs android/out/StrafeLink.apk
"$bt/aapt2" dump badging android/out/StrafeLink.apk | sed -n "1,20p"
sha256sum android/out/StrafeLink.apk
