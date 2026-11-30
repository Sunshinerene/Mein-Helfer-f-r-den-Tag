#!/usr/bin/env python3
"""Compare actual packaged reference and candidate APKs; 42 named gates (14 per variant).
Reconstructed from the report, not a byte-for-byte reproduction of Codex's unpublished script."""
import pathlib, re, sys, zipfile, subprocess, os
base, new = map(pathlib.Path, sys.argv[1:3])
tools=pathlib.Path(os.environ["ANDROID_HOME"])/"build-tools/35.0.0"
count=0
def gate(name, ok):
    global count
    assert ok, name
    count+=1
    print(f"PASS {count:02d}: {name}",flush=True)
def read(d,v,ext): return (d/f"{v}.{ext}").read_text()
def package(b): return re.search(r"package: name='([^']+)' versionCode='([^']+)' versionName='([^']+)'",b).groups()
def normalized(s,pkg):
    return s.replace(pkg+".fileprovider","APP.fileprovider").replace(pkg+".DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION","APP.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION")
def perms(s,pkg):
    return sorted(normalized(x,pkg) for x in s.splitlines() if not x.startswith("package:"))
def manifest_nodes(s):
    return [x.strip().split(" (line=")[0] for x in s.splitlines() if x.strip().startswith("E: ")]
def res_entries(s, name):
    lines=s.splitlines()
    out=[]
    for i,line in enumerate(lines):
        if re.search(r"\bresource\s+0x[0-9a-fA-F]+\s+(?:[^\s:]+:)?"+re.escape(name)+r"(?:\s|$)",line):
            for row in lines[i+1:]:
                if re.search(r"\bresource\s+0x",row) or re.match(r"\s*type\s+",row): break
                out += re.findall(r"\b(res/[^\s)]+)",row)
    assert out, f"unresolved resource {name}"
    return sorted(set(out))
def blobs(d,v,name):
    paths=res_entries(read(d,v,"resources"),name)
    with zipfile.ZipFile(d/f"{v}.apk") as z:
        return sorted(z.read(p) for p in paths)
def xml(d,v,name):
    paths=res_entries(read(d,v,"resources"),name)
    out=[]
    for p in paths:
        s=subprocess.check_output([str(tools/"aapt"),"dump","xmltree",str(d/f"{v}.apk"),p],text=True)
        out.append(s)
    return "\n".join(out)
def label(b): return re.search(r"application-label:'([^']+)'",b).group(1)
def resource_string(s,name,expected):
    match=re.search(r"(?m)^\s*resource\s+0x[0-9a-fA-F]+\s+(?:[^\s:]+:)?string/"+re.escape(name)+r"(?:\s|$)[\s\S]*?(?=\n\s*resource\s+0x|\n\s*type\s+|\Z)",s)
    return bool(match and expected in match.group())
for v in ("debug","release","lab"):
    b0,b1=read(base,v,"badging"),read(new,v,"badging")
    m0,m1=read(base,v,"manifest"),read(new,v,"manifest")
    p0,p1=package(b0)[0],package(b1)[0]
    expected={"debug":"de.meinhelfer.tag","release":"de.meinhelfer.tag.stable","lab":"de.meinhelfer.tag.lab"}[v]
    gate(v+" package",p1==expected)
    gate(v+" version code unchanged",package(b0)[1]==package(b1)[1]=="102")
    gate(v+" version name unchanged",package(b0)[2]==package(b1)[2])
    gate(v+" launcher unchanged",re.search(r"launchable-activity: name='([^']+)'",b0).group(1)==re.search(r"launchable-activity: name='([^']+)'",b1).group(1))
    gate(v+" label",label(b1)==("MeinHelfer DEV" if v=="debug" else label(b0)))
    gate(v+" permissions preserved",perms(read(base,v,"permissions"),p0)==perms(read(new,v,"permissions"),p1))
    gate(v+" provider identity",p1+".fileprovider" in m1 and p0+".fileprovider" in m0)
    gate(v+" backup disabled",all("0x0" in next(x for x in m.splitlines() if "android:allowBackup" in x) for m in (m0,m1)))
    gate(v+" component structure",manifest_nodes(m0)==manifest_nodes(m1))
    if v=="lab":
        gate(v+" exact manifest",m0==m1)
        gate(v+" lab original icon",blobs(base,v,"drawable/devtools_icon")==blobs(new,v,"drawable/devtools_icon"))
        gate(v+" no production launcher","de.meinhelfer.tag.MainActivity" not in m1)
        gate(v+" no productive receivers",not any(x in m1 for x in ("HelperWidgetProvider","TakenReceiver","BootReceiver","ReminderReceiver","WidgetActionReceiver")))
        gate(v+" no internet/install permissions",not any(x in read(new,v,"permissions") for x in ("android.permission.INTERNET","android.permission.REQUEST_INSTALL_PACKAGES")))
    else:
        gate(v+" original foreground",blobs(base,v,"mipmap/ic_launcher_foreground")==blobs(new,v,"mipmap/ic_launcher_foreground"))
        if v=="debug":
            gate(v+" DEV regular icon","dev_wordmark" in xml(new,v,"mipmap/ic_launcher"))
            gate(v+" DEV round icon","dev_wordmark" in xml(new,v,"mipmap/ic_launcher_round"))
            gate(v+" DEV monochrome","dev_wordmark" in xml(new,v,"drawable/ic_launcher_monochrome"))
            gate(v+" share/widget labels",resource_string(read(new,v,"resources"),"share_label","DEV – Als Dokument ablegen") and resource_string(read(new,v,"resources"),"widget_label","Mein Helfer DEV"))
        else:
            gate(v+" original normal icon",blobs(base,v,"mipmap/ic_launcher")==blobs(new,v,"mipmap/ic_launcher"))
            gate(v+" original round icon",blobs(base,v,"mipmap/ic_launcher_round")==blobs(new,v,"mipmap/ic_launcher_round"))
            gate(v+" original monochrome",blobs(base,v,"drawable/ic_launcher_monochrome")==blobs(new,v,"drawable/ic_launcher_monochrome"))
            gate(v+" original share/widget labels",resource_string(read(new,v,"resources"),"share_label","Als Dokument ablegen") and "Mein Helfer" in m1)
assert count==42,count
assert (base/"schema31.sha256").read_text()==(new/"schema31.sha256").read_text(),"Room schema mismatch"
print("42 reconstructed reference checks and Room schema hash passed")
