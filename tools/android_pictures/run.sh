#!/usr/bin/env bash
# Compiles the Android app and draws its pages as PNG files, in about one minute.
#
#   tools/android_pictures/run.sh [LIST] [FOLDER]      LIST: see list.txt, with "text1.5" for larger letters. FOLDER: where the pictures go (build/android_pictures)
#   tools/android_pictures/run.sh --check [--quick]    measures every page at all sizes and text sizes (Layout.kt) and draws nothing
#
# Needs Java 17 or newer, Python 3 and the network on the first run. It uses open-source parts only: AOSP classes and
# drawing code from Robolectric, libraries from Google's Maven repository and aapt2 (Apache License 2.0). The Android SDK
# with its license is not needed. The first run downloads about 900 MB into build/robo.
# It shows layout, text and glass. It does not test ADB, Python on the device or speed: tools/android_test.py does, on an emulator.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../.." && pwd); WORK=${MOLT_ROBO:-$ROOT/build/robo}
CHECK=""; [ "${1:-}" = --check ] && { CHECK=1; QUICK=$([ "${2:-}" = --quick ] && echo 1 || echo 0); set --; }
LIST=$(realpath "${1:-$HERE/list.txt}"); mkdir -p "$WORK" "${2:-$ROOT/build/android_pictures}"; OUT=$(realpath "${2:-$ROOT/build/android_pictures}")
cd "$WORK"
KOTLIN=2.5.0; COMPOSE=1.13.1; ROBOLECTRIC=4.18.1; AAPT=9.5.3-16666295; ANDROID=16-robolectric-13921718
if [ ! -f ready ]; then
  python3 "$HERE/maven.py" app.cp androidx.compose.{ui:ui,foundation:foundation,animation:animation}-android:$COMPOSE androidx.activity:activity-compose:1.13.1 androidx.core:core-ktx:1.20.0 com.github.MuntashirAkon:libadb-android:3.1.1
  python3 "$HERE/maven.py" kotlin.cp org.jetbrains.kotlin:kotlin-compiler-embeddable:$KOTLIN org.jetbrains.kotlin:kotlin-compose-compiler-plugin-embeddable:$KOTLIN
  python3 "$HERE/maven.py" std.cp org.jetbrains.kotlin:kotlin-stdlib:$KOTLIN
  python3 "$HERE/maven.py" test.cp org.robolectric:robolectric:$ROBOLECTRIC junit:junit:4.13.2
  python3 -c "import sys; sys.path.insert(0, '$HERE'); import maven; assert maven.get(maven.path('org.robolectric', 'android-all', '$ANDROID', 'jar'))"
  python3 -c "import urllib.request; urllib.request.urlretrieve('https://dl.google.com/dl/android/maven2/com/android/tools/build/aapt2/$AAPT/aapt2-$AAPT-linux.jar', 'aapt2.jar')"
  python3 -m zipfile -e aapt2.jar aapt && chmod +x aapt/aapt2 && touch ready
fi
A=$(ls "$WORK"/cache/org/robolectric/android-all/$ANDROID/*.jar); P=$(ls "$WORK"/cache/org/jetbrains/kotlin/kotlin-compose-compiler-plugin-embeddable/$KOTLIN/*.jar)
MAIN=$ROOT/android/app/src/main
# ---- resources
rm -rf rc gen rout out; mkdir -p rc gen rout/com/android/tools assets; NAMES=""; n=0
for d in $(tr ':' '\n' < app.cp | grep classes.jar | xargs -n1 dirname) "$MAIN"; do
  [ -d "$d/res" ] || continue
  n=$((n + 1)); aapt/aapt2 compile --dir "$d/res" -o rc/$(printf %03d $n).zip
  name=$(grep -o 'package="[^"]*"' "$d/AndroidManifest.xml" | cut -d'"' -f2 || true); [ -n "$name" ] && NAMES="$NAMES:$name"
done
sed 's#<application #<uses-sdk android:minSdkVersion="30" android:targetSdkVersion="36"/><application #; s#android:name="\.\([A-Z]\)#android:name="com.vinceretutal.molt.\1#g; s#<manifest #<manifest package="com.vinceretutal.molt" #' "$MAIN/AndroidManifest.xml" > Manifest.xml
aapt/aapt2 link --auto-add-overlay -I "$A" --manifest Manifest.xml -o res.apk --java gen --extra-packages "${NAMES#:}" $(for z in rc/*.zip; do echo -R $z; done) 2>&1 | grep -v warn || true
rm -f gen/R.java; javac -nowarn -d rout $(find gen -name R.java) 2>&1 | grep error || true
printf 'android_merged_manifest=%s\nandroid_resource_apk=%s\nandroid_merged_assets=%s\nandroid_custom_package=com.vinceretutal.molt\n' "$WORK/Manifest.xml" "$WORK/res.apk" "$WORK/assets" > rout/com/android/tools/test_config.properties
# ---- code
java -Xmx3g -cp "$(cat kotlin.cp)" org.jetbrains.kotlin.cli.jvm.K2JVMCompiler -no-stdlib -no-reflect -jvm-target 17 -Xplugin="$P" -cp "$(cat std.cp):rout:$A:$(cat app.cp):$(cat test.cp)" -d out "$HERE"/stub/*.kt "$HERE/Shots.kt" "$HERE/Layout.kt" $(find "$MAIN/kotlin" -name "*.kt") 2>&1 | { grep -E "error:|exception:" || true; } | sed "s#$MAIN/kotlin/##"
[ -d out ] || { echo "The code does not compile."; exit 1; }
python3 "$HERE/data.py" "$WORK/answers" > /dev/null
start() { java -Xmx$1 --add-opens java.base/java.io=ALL-UNNAMED --add-opens java.base/java.lang=ALL-UNNAMED -Drobolectric.pixelCopyRenderMode=hardware -Dmolt.data="$ROOT/src/molt/data" -Dmolt.answers="$WORK/answers" -Dmolt.list="$LIST" -Dmolt.out="$OUT" "${@:3}" \
  -cp "$(cat std.cp):out:rout:$(cat app.cp):$(cat test.cp):$A" org.junit.runner.JUnitCore com.vinceretutal.molt.$2 2>&1 | grep -vE '^Picked|^\s+at (java|jdk|org.junit|org.robolectric)'; }
if [ -z "$CHECK" ]; then start 5g Shots; exit; fi
rm -f "$OUT"/layout-*.json; PARTS=${MOLT_PARTS:-3}
for i in $(seq 0 $((PARTS - 1))); do start 2500m Layout -Dmolt.part=$i/$PARTS -Dmolt.quick=$QUICK & done; wait
python3 - "$OUT" "$PARTS" <<'END'
import glob, json, sys
got = [json.load(open(f)) for f in glob.glob(sys.argv[1] + "/layout-?.json")]
bad = {}
for g in got:
    for what, where in g["problems"].items():
        bad.setdefault(what, []).extend(where)
for what in sorted(bad):
    print("%s   %d times: %s" % (what, len(bad[what]), ", ".join(bad[what][:4])))
print("%d views, %d problems" % (sum(g["looked_at"] for g in got), len(bad)))
sys.exit(1 if bad or len(got) != int(sys.argv[2]) else 0)
END
