#!/usr/bin/env bash
set -euo pipefail
test ! -e app/debug.keystore
# Use a fresh private workspace for each invocation.
export MH04_WORK="$(mktemp -d)"
export ANDROID_USER_HOME="$MH04_WORK/android-home"
mkdir -p "$ANDROID_USER_HOME" "$MH04_WORK/app-test-working"
ln -s "$PWD/docs" "$MH04_WORK/app-test-working/docs"
ln -s "$PWD/daten" "$MH04_WORK/app-test-working/daten"
# Select the known contract by actual source state, not user preference.
if grep -q 'buildConfigField("String", "UPDATE_CHANNEL"' app/build.gradle.kts; then
  test -f app/src/test/java/de/meinhelfer/tag/update/BuildIdentityContractTest.kt
  export MH04_BASELINE=0
else
  test ! -f app/src/test/java/de/meinhelfer/tag/update/BuildIdentityContractTest.kt
  export MH04_BASELINE=1
fi
echo "MH04_BASELINE=$MH04_BASELINE"

GUARD="${MH04_GUARD:-$PWD/.github/scripts/mh04-unsigned.init.gradle}"
g=(gradle --no-daemon --no-build-cache --no-configuration-cache --no-parallel --max-workers=2 -I "$GUARD")
"${g[@]}" :app:assembleDebug :app:assembleRelease :app:assembleLab --dry-run | tee /tmp/dry.log
for v in Debug Release Lab; do grep -F "no package signing inputs for :app:package$v" /tmp/dry.log; done
if "${g[@]}" :app:signingReport --dry-run >/tmp/negative.log 2>&1; then exit 1; fi
grep -F 'Signing task forbidden' /tmp/negative.log
if "${g[@]}" -Pandroid.injected.signing.key.alias=mh04-synthetic :app:assembleDebug --dry-run >/tmp/negative2.log 2>&1; then exit 1; fi
grep -F 'Injected Android signing options are forbidden' /tmp/negative2.log
# Serialize variant invocations: Room schema export is shared within a checkout.
"${g[@]}" :sunny-core:test :sunny-runtime-android:testDebugUnitTest :sunny-runtime-android:testReleaseUnitTest
for v in Debug Release Lab; do
  "${g[@]}" ":app:test${v}UnitTest" ":app:assemble${v}"
  python3 - <<'PY'
import os,pathlib,json
root=pathlib.Path(os.environ["MH04_WORK"])/"app-test-working/schemas"
files=list(root.rglob("31.json"))
assert files, "Missing exported schema"
for f in files:
    json.loads(f.read_text())
print("Schema JSON valid after variant")
PY
done
set -euo pipefail
python3 - <<'PY'
import pathlib, xml.etree.ElementTree as ET
import os
baseline=os.environ.get('MH04_BASELINE')=='1'
suites=[('sunny-core/build/test-results/test',208),('sunny-runtime-android/build/test-results/testDebugUnitTest',14),('sunny-runtime-android/build/test-results/testReleaseUnitTest',14)]+[('app/build/test-results/test'+v+'UnitTest',(93 if baseline else 97)) for v in ('Debug','Release','Lab')]
for directory,n in suites:
    files=list(pathlib.Path(directory).glob('TEST-*.xml'))
    assert files
    roots=[ET.parse(f).getroot() for f in files]
    counts={k:sum(int(r.get(k,0)) for r in roots) for k in ('tests','errors','failures','skipped')}
    print(directory,counts)
    assert counts==dict(tests=n,errors=0,failures=0,skipped=0)
PY
TOOLS="$ANDROID_HOME/build-tools/35.0.0"
for v in debug release lab; do
  APK="app/build/outputs/apk/$v/app-$v-unsigned.apk"
  test -f "$APK"
  test ! -f "app/build/outputs/apk/$v/app-$v.apk"
  "$TOOLS/aapt" dump badging "$APK" > "$MH04_WORK/$v.badging"
  "$TOOLS/aapt" dump xmltree "$APK" AndroidManifest.xml > "$MH04_WORK/$v.manifest"
  "$TOOLS/aapt" dump permissions "$APK" > "$MH04_WORK/$v.permissions"
  "$TOOLS/aapt2" dump resources "$APK" > "$MH04_WORK/$v.resources"
  if "$TOOLS/apksigner" verify "$APK"; then exit 1; fi
  "$TOOLS/zipalign" -c -P 16 4 "$APK"
  test ! -e "$APK.idsig"
done
python3 - <<'PY'
import pathlib,zipfile,struct,os
baseline=os.environ.get('MH04_BASELINE')=='1'
for v,pkg,label in [('debug','de.meinhelfer.tag',('Mein Helfer für den Tag' if baseline else 'MeinHelfer DEV')),('release',('de.meinhelfer.tag' if baseline else 'de.meinhelfer.tag.stable'),'Mein Helfer für den Tag'),('lab','de.meinhelfer.tag.lab','MeinHelfer DevTools')]:
    b=pathlib.Path(os.environ['MH04_WORK']+'/'+v+'.badging').read_text()
    m=pathlib.Path(os.environ['MH04_WORK']+'/'+v+'.manifest').read_text()
    p=pathlib.Path(os.environ['MH04_WORK']+'/'+v+'.permissions').read_text()
    assert f"package: name='{pkg}' versionCode='102'" in b
    assert f"application-label:'{label}'" in b
    assert pkg+'.fileprovider' in m
    assert 'android:allowBackup' in m and '0x0' in next(x for x in m.splitlines() if 'android:allowBackup' in x)
    assert ("de.meinhelfer.tag.lab.LabActivity" if v=='lab' else "de.meinhelfer.tag.MainActivity") in b
    if v=='lab':
        for s in ('de.meinhelfer.tag.MainActivity','de.meinhelfer.tag.widget.HelperWidgetProvider','de.meinhelfer.tag.reminder.TakenReceiver','de.meinhelfer.tag.reminder.BootReceiver'): assert s not in m
        for s in ('android.permission.INTERNET','android.permission.REQUEST_INSTALL_PACKAGES','android.permission.POST_NOTIFICATIONS','android.permission.health.','android.permission.USE_EXACT_ALARM','android.permission.SCHEDULE_EXACT_ALARM'): assert s not in p
    a=pathlib.Path('app/build/outputs/apk/'+v+'/app-'+v+'-unsigned.apk')
    with zipfile.ZipFile(a) as z:
        assert not any(n.upper().startswith('META-INF/') and n.upper().endswith(('.SF','.RSA','.DSA','.EC')) for n in z.namelist())
    raw=a.read_bytes(); e=raw.rfind(b'PK\x05\x06'); assert e>=0
    cd=struct.unpack_from('<I',raw,e+16)[0]; assert raw[cd-16:cd]!=b'APK Sig Block 42'
    print(v,'identity, label, provider, isolation and unsigned structure passed')
PY

if [[ -n "${MH04_EVIDENCE_DIR:-}" ]]; then
  mkdir -p "$MH04_EVIDENCE_DIR"
  for v in debug release lab; do
    for ext in badging manifest permissions resources; do cp "$MH04_WORK/$v.$ext" "$MH04_EVIDENCE_DIR/$v.$ext"; done
    cp "app/build/outputs/apk/$v/app-$v-unsigned.apk" "$MH04_EVIDENCE_DIR/$v.apk"
  done
  find "$MH04_WORK/app-test-working/schemas" -name '31.json' -type f -print0 | xargs -0 -r sha256sum | awk '{print $1}' | sort -u > "$MH04_EVIDENCE_DIR/schema31.sha256"
  test -s "$MH04_EVIDENCE_DIR/schema31.sha256"
fi
rm -rf "$MH04_WORK"
