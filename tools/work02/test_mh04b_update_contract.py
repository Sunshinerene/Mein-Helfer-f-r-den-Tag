#!/usr/bin/env python3
"""Offline B0 source characterization and synthetic contract checks (Python 3.10+)."""

import argparse
from dataclasses import dataclass, replace
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import unittest
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET


BASE = "5db0b034d9aa5804c39fef995a07f50498e57528"
IDENTITIES = "b3d85f42cd877009814a33762da914209f2868ee"
MAIN = "app/src/main"
KOTLIN = f"{MAIN}/java/de/meinhelfer/tag"
ANDROID = "{http://schemas.android.com/apk/res/android}"
TOOLS = "{http://schemas.android.com/tools}"

# Match strings before discarding comments. Strings stay single tokens, so Kotlin
# fragments inside log messages or documentation cannot satisfy an executable pattern.
LEXEME = re.compile(
    r'"""[\s\S]*?"""|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|'
    r'//[^\n]*|/\*|\*/|\w+|[^\s]'
)


def tokens(source):
    code = []
    depth = 0
    for match in LEXEME.finditer(source):
        token = match.group()
        if token == "/*":
            depth += 1
        elif token == "*/" and depth:
            depth -= 1
        elif depth == 0 and not token.startswith("//"):
            code.append(token)
    return tuple(code)


def find_sequence(code, pattern, start=0):
    wanted = tokens(pattern)
    return next(
        (i for i in range(start, len(code) - len(wanted) + 1)
         if code[i:i + len(wanted)] == wanted),
        -1,
    )


class SourceContract(unittest.TestCase):
    """Pinned source observations, including current security gaps."""

    @classmethod
    def setUpClass(cls):
        cls.sources = {}
        paths = (
            "update/UpdateChecker.kt", "update/UpdateWorker.kt", "update/UpdateState.kt",
            "update/AppPrefs.kt", "ui/MainViewModel.kt", "ui/SettingsScreen.kt",
            "ui/AssistantUi.kt", "ui/TodayScreen.kt", "ui/HelferApp.kt", "MainActivity.kt",
        )
        env = dict(os.environ, GIT_NO_LAZY_FETCH="1")
        files = [(BASE, f"{KOTLIN}/{path}") for path in paths] + [
            (BASE, f"{MAIN}/res/xml/{name}.xml") for name in ("network_security_config", "file_paths")
        ] + [
            (BASE, f"{MAIN}/AndroidManifest.xml"), (BASE, "app/src/lab/AndroidManifest.xml"),
            (BASE, "app/build.gradle.kts"), (IDENTITIES, "app/build.gradle.kts"),
            (IDENTITIES, "app/src/test/java/de/meinhelfer/tag/update/BuildIdentityContractTest.kt"),
        ]
        for ref, path in files:
            cls.sources[ref, path] = subprocess.check_output(
                ["git", "--no-replace-objects", "-c", "protocol.allow=never", "-C",
                 str(cls.repo), "show", f"{ref}:{path}"], env=env, encoding="utf-8",
            )

    def kotlin(self, path):
        return tokens(self.sources[BASE, f"{KOTLIN}/{path}.kt"])

    def xml(self, path):
        return ET.fromstring(self.sources[BASE, path])

    def ordered(self, code, *patterns):
        start = 0
        for pattern in patterns:
            position = find_sequence(code, pattern, start)
            self.assertNotEqual(position, -1, pattern)
            start = position + len(tokens(pattern))

    def between(self, code, first, last):
        start = find_sequence(code, first)
        self.assertNotEqual(start, -1, first)
        end = find_sequence(code, last, start + len(tokens(first)))
        self.assertNotEqual(end, -1, last)
        return code[start:end]

    def test_comment_and_string_decoys_do_not_satisfy_call_sequence(self):
        pattern = "UpdateChecker.install(context, file)"
        decoys = (
            '// UpdateChecker.install(context, file)\n'
            '/* nested /* text */ UpdateChecker.install(context, file) */\n'
            'val text = "UpdateChecker.install(context, file)"'
        )
        self.assertEqual(-1, find_sequence(tokens(decoys), pattern))
        self.ordered(tokens(decoys + "\n" + pattern), pattern)

    def test_current_fetch_uses_mutable_preference_latest_and_first_apk(self):
        code = self.kotlin("update/UpdateChecker")
        self.ordered(code, 'const val RELEASES_API = "https://api.github.com/repos/$REPO/releases/latest"',
                     'fun developmentChannel(context: Context): Boolean =',
                     '.getBoolean("dev", false)')
        fetch = self.between(code, "suspend fun fetchLatest(", "suspend fun download(")
        self.ordered(fetch, "val dev = developmentChannel(context)",
                     'optBoolean("prerelease")', 'if (asset.optString("name").endsWith(".apk"))',
                     'apkUrl = asset.optString("browser_download_url")', "break")
        self.assertNotIn("UPDATE_CHANNEL", fetch)

    def test_current_apk_transfer_uses_shared_staging_and_response_length(self):
        code = self.between(self.kotlin("update/UpdateChecker"),
                            "suspend fun download(context:", "fun canInstall(")
        self.ordered(code, 'File(context.cacheDir, "updates")', "dir.listFiles()?.forEach { it.delete() }",
                     'File(dir, "download.part")', "URL(info.apkUrl).openConnection()",
                     "val total = connection.contentLengthLong", "partial.length() != total",
                     "partial.renameTo(target)", "partial.delete()")
        for marker in ("instanceFollowRedirects", "MessageDigest", "ensureActive"):
            self.assertNotIn(marker, code)

    def test_current_installer_handoff_has_no_result(self):
        code = self.between(self.kotlin("update/UpdateChecker"),
                            "fun install(context:", "suspend fun fetchRates(")
        self.ordered(code, "FileProvider.getUriForFile(", "Intent(Intent.ACTION_VIEW)",
                     "Intent.FLAG_GRANT_READ_URI_PERMISSION", "context.startActivity(intent)")
        for marker in ("PackageInstaller", "getPackageArchiveInfo", "longVersionCode", "MessageDigest"):
            self.assertNotIn(marker, code)

    def test_settings_owns_channel_switch_and_direct_install_effect(self):
        code = self.kotlin("ui/SettingsScreen")
        self.ordered(code, "onCheck = { vm.checkForUpdate() }",
                     "onDownload = { vm.downloadUpdate() }", "private fun UpdateCard(",
                     "UpdateChecker.setDevelopmentChannel(context, it)",
                     "UpdateChecker.install(context, state.file)",
                     "UpdateChecker.openInstallPermissionSettings(context)")

    def test_sunny_resume_and_handoff_follow_boolean_pending_intent(self):
        self.ordered(self.kotlin("ui/HelferApp"), "SunnyUpdateAgent(vm)")
        code = self.between(self.kotlin("ui/AssistantUi"), "fun SunnyUpdateAgent(",
                            "private fun SunnyReportBox(")
        self.ordered(code, "LifecycleResumeEffect(Unit)", "resumeTick++", "vm.downloadUpdate()",
                     "LaunchedEffect(upd, mine, resumeTick)", "if (!mine) return@LaunchedEffect",
                     "UpdateChecker.canInstall(context)", "vm.clearSunnyInstall()",
                     "runCatching { de.meinhelfer.tag.update.UpdateChecker.install(context, u.file) }",
                     "UpdateChecker.openInstallPermissionSettings(context)")

    def test_view_model_compares_version_name_and_carries_ready_file(self):
        code = self.kotlin("ui/MainViewModel")
        self.ordered(code, "ProposalAction.StartUpdate -> startUpdateBySunny()",
                     "if (AppPrefs.autoUpdateCheck(app)) { checkForUpdate() refreshRates() }",
                     "fun checkForUpdate()", "UpdateChecker.installedVersion(getApplication())",
                     "UpdateChecker.isNewer(info.version, installed)", "fun startUpdateBySunny()",
                     "_sunnyInstall.value = true", "fun downloadUpdate()",
                     "UpdateChecker.download(getApplication(), info)", "UpdateState.Ready(info, file)")
        state = self.kotlin("update/UpdateState")
        self.ordered(state, "data class Ready(val info: UpdateInfo, val file: File)")
        self.assertNotIn("InstalledConfirmed", state)

    def test_worker_checks_and_notifies_using_version_preference(self):
        self.ordered(self.kotlin("MainActivity"), "if (AppPrefs.autoUpdateCheck(this)) UpdateWorker.schedule(this)")
        self.ordered(self.kotlin("update/UpdateWorker"), "HelferApplication.startupReady",
                     "if (!AppPrefs.autoUpdateCheck(context)) return Result.success()",
                     "UpdateChecker.fetchLatest(context)",
                     "UpdateChecker.isNewer(info.version, UpdateChecker.installedVersion(context))",
                     "AppPrefs.lastNotifiedVersion(context) != info.version",
                     "Notifications.show(", "AppPrefs.setLastNotifiedVersion(context, info.version)")
        self.ordered(self.kotlin("update/AppPrefs"),
                     'const val KEY_AUTO_UPDATE = "auto_update_check"',
                     'const val KEY_LAST_NOTIFIED = "last_notified_version"',
                     "getBoolean(KEY_AUTO_UPDATE, true)", "getString(KEY_LAST_NOTIFIED, null)")

    def test_today_routes_the_shared_status_to_settings(self):
        code = self.kotlin("ui/TodayScreen")
        self.ordered(code, "val newVersion = when (updateState)",
                     "is UpdateState.Ready -> updateState.info.version",
                     "if (newVersion != null)", "onClick = onOpenSettings")
        self.assertNotIn("UpdateChecker", code)

    def test_effective_xml_cleartext_and_lab_permission_removals(self):
        config = self.xml(f"{MAIN}/res/xml/network_security_config.xml")
        self.assertEqual("true", config.find("base-config").get("cleartextTrafficPermitted"))
        self.assertEqual([], config.findall("domain-config"))
        manifest = self.xml(f"{MAIN}/AndroidManifest.xml")
        self.assertEqual("@xml/network_security_config", manifest.find("application").get(
            ANDROID + "networkSecurityConfig"))
        provider = manifest.find("application/provider")
        self.assertEqual("${applicationId}.fileprovider", provider.get(ANDROID + "authorities"))
        self.assertEqual("false", provider.get(ANDROID + "exported"))
        self.assertEqual("true", provider.get(ANDROID + "grantUriPermissions"))
        self.assertEqual("updates/", self.xml(f"{MAIN}/res/xml/file_paths.xml")
                         .find("cache-path[@name='updates']").get("path"))
        lab = self.xml("app/src/lab/AndroidManifest.xml")
        for name in ("INTERNET", "REQUEST_INSTALL_PACKAGES"):
            permission = lab.find(f"uses-permission[@{ANDROID}name='android.permission.{name}']")
            self.assertEqual("remove", permission.get(TOOLS + "node"))

    def test_pr28_configures_all_three_channels_separately_from_base(self):
        self.assertNotIn('"UPDATE_CHANNEL"', tokens(self.sources[BASE, "app/build.gradle.kts"]))
        gradle = tokens(self.sources[IDENTITIES, "app/build.gradle.kts"])
        self.ordered(
            gradle,
            'applicationId = "de.meinhelfer.tag"',
            'debug { buildConfigField("String", "UPDATE_CHANNEL", "\\"dev\\"")',
            'create("lab") { initWith(getByName("debug")) applicationIdSuffix = ".lab"',
            'buildConfigField("String", "UPDATE_CHANNEL", "\\"disabled\\"")',
            'release { applicationIdSuffix = ".stable"',
            'buildConfigField("String", "UPDATE_CHANNEL", "\\"stable\\"")',
            "buildConfig = true",
        )
        test = self.sources[IDENTITIES, "app/src/test/java/de/meinhelfer/tag/update/BuildIdentityContractTest.kt"]
        self.ordered(tokens(test), 'BuildConfig::class.java.getField("UPDATE_CHANNEL")',
                     "Modifier.isStatic(channel.modifiers)", "Modifier.isFinal(channel.modifiers)")


REPO = "synthetic/repo"
PACKAGE = "de.meinhelfer.tag"
BYTES = b"synthetic fixture bytes"
DIGEST = sha256(BYTES).hexdigest()
ORIGIN = "origin.invalid"
CDN = "cdn.invalid"
PACKAGES = {"dev": PACKAGE, "stable": PACKAGE + ".stable"}
LINEAGES = {
    "dev": {("signer-a",), ("signer-b",), ("signer-a", "signer-b")},
    "stable": {("signer-stable",)},
}


@dataclass(frozen=True)
class Asset:
    asset_id: int = 17
    name: str = "MeinHelfer-dev-103.apk"


@dataclass(frozen=True)
class Metadata:
    channel: str = "dev"
    package: str = PACKAGE
    code: int = 103
    name: str = "synthetic"
    signer: str = "signer-a"
    lineage: tuple = ("signer-a",)
    repo: str = REPO
    source: str = "a" * 40
    tag: str = "mh-dev-103"
    schema: int = 1
    revision: int = 8
    valid_from: int = 5
    expires: int = 20
    draft: bool = False
    prerelease: bool = True
    digest: str = DIGEST
    length: int = len(BYTES)
    asset: Asset = Asset()


@dataclass(frozen=True)
class Installed:
    package: str = PACKAGE
    code: int = 102
    signer: str = "signer-a"


@dataclass(frozen=True)
class Archive:
    package: str = PACKAGE
    code: int = 103
    name: str = "synthetic"
    signer: str = "signer-a"
    lineage: tuple = ("signer-a",)
    verified: bool = True


def candidate_result(metadata, installed, *, channel="dev", anchor="dev", feed=True,
                     now=10, revision_floor=8, revoked=False, assets=(Asset(),)):
    """Anchor and revocation inputs represent observations by a trusted fake verifier."""
    if channel not in PACKAGES or not feed:
        return "disabled"
    if anchor != channel:
        return "unauthenticated"
    if metadata.schema != 1 or not metadata.valid_from <= now < metadata.expires:
        return "stale"
    if revoked or metadata.revision < revision_floor:
        return "revoked_or_replay"
    if metadata.channel != channel:
        return "wrong_channel"
    if installed.package != PACKAGES[channel] or metadata.package != installed.package:
        return "wrong_package"
    if (metadata.lineage not in LINEAGES[channel] or metadata.signer != metadata.lineage[-1]
            or installed.signer not in metadata.lineage):
        return "wrong_signer_policy"
    if metadata.repo != REPO or not re.fullmatch("[a-f0-9]{40}", metadata.source):
        return "wrong_source"
    if type(metadata.code) is not int or not installed.code < metadata.code <= 2**63 - 1:
        return "wrong_code"
    if metadata.tag != f"mh-{channel}-{metadata.code}" or metadata.draft or metadata.prerelease != (channel == "dev"):
        return "wrong_release"
    expected_name = f"MeinHelfer-{channel}-{metadata.code}.apk"
    apk_assets = tuple(asset for asset in assets if asset.name.lower().endswith(".apk"))
    if apk_assets != (metadata.asset,) or metadata.asset.name != expected_name or metadata.asset.asset_id <= 0:
        return "wrong_asset"
    if not re.fullmatch("[a-f0-9]{64}", metadata.digest) or not 0 < metadata.length <= 1024:
        return "wrong_integrity_metadata"
    return "available"


def artifact_result(metadata, installed, payload, archive):
    if len(payload) != metadata.length or sha256(payload).hexdigest() != metadata.digest:
        return "bad_bytes"
    if (archive.package, archive.code, archive.name) != (metadata.package, metadata.code, metadata.name):
        return "bad_archive_identity"
    lineage = archive.lineage
    if (not archive.verified or lineage not in LINEAGES[metadata.channel] or installed.signer not in lineage
            or archive.signer != lineage[-1] or (archive.signer, lineage) != (metadata.signer, metadata.lineage)):
        return "bad_signer"
    return "verified"


def approved_hops(urls):
    if not 1 <= len(urls) <= 4:
        return False
    seen = set()
    for index, url in enumerate(urls):
        if any(ord(character) <= 32 or ord(character) >= 127 for character in url) or "\\" in url:
            return False
        try:
            parsed = urlsplit(url)
            allowed = {ORIGIN} if index == 0 else {ORIGIN, CDN}
            if (parsed.scheme != "https" or parsed.hostname not in allowed
                    or parsed.port not in (None, 443) or parsed.username is not None
                    or parsed.password is not None or parsed.fragment or url in seen):
                return False
        except ValueError:
            return False
        seen.add(url)
    return True


class SyntheticFlow:
    """One sequential model of the proposed coordinator, with no real effects."""

    def __init__(self):
        self.metadata = Metadata()
        self.installed = Installed()
        self.archive = Archive()
        self.state = "idle"
        self.stage = None
        self.bound_metadata = None
        self.payload = b""
        self.session = None
        self.consent_epoch = 0

    def check(self, **current_policy):
        return candidate_result(self.metadata, self.installed, **current_policy)

    def user_confirmation(self):
        return self.stage, self.metadata, self.consent_epoch

    def begin(self, caller):
        if caller not in ("settings", "sunny"):
            return "check_only"
        if self.state in ("downloading", "verified", "permission", "handed_off"):
            return "busy"
        result = self.check()
        if result != "available":
            return result
        self.stage = object()
        self.bound_metadata = self.metadata
        self.payload = b""
        self.state = "downloading"
        return self.state

    def cancel(self):
        if self.state not in ("downloading", "verified", "permission"):
            return self.state
        self.stage = None
        self.bound_metadata = None
        self.payload = b""
        self.state = "cancelled"
        return self.state

    def finish(self, stage, payload):
        if stage != self.stage or self.state != "downloading":
            return "stale_operation"
        result = artifact_result(self.bound_metadata, self.installed, payload, self.archive)
        if result != "verified":
            self.cancel()
            return result
        self.payload = payload
        self.state = result
        return result

    def install(self, stage, *, consent=None, permitted=False, **current_policy):
        if stage != self.stage or self.state not in ("verified", "permission"):
            return "stale_operation"
        result = self.check(**current_policy)
        if result != "available":
            self.cancel()
            return result
        if self.metadata != self.bound_metadata:
            self.cancel()
            return "candidate_changed"
        if artifact_result(self.metadata, self.installed, self.payload, self.archive) != "verified":
            self.cancel()
            return "stage_changed"
        if consent != self.user_confirmation():
            return "needs_consent"
        if not permitted:
            self.consent_epoch += 1
            self.state = "permission"
            return self.state
        self.session = (self.stage, self.metadata)
        self.state = "handed_off"
        return self.state

    def completion(self, session, outcome, observed):
        if self.state != "handed_off" or session != self.session:
            return "unmatched"
        if outcome in ("pending", "unknown"):
            return self.state
        metadata = self.session[1]
        expected = Installed(metadata.package, metadata.code, metadata.signer)
        self.state = "confirmed" if outcome == "success" and observed == expected else "unconfirmed"
        self.payload = b""
        self.stage = None
        self.bound_metadata = None
        self.session = None
        return self.state


class SyntheticContract(unittest.TestCase):
    def test_fixed_dev_and_stable_routes(self):
        self.assertEqual("available", candidate_result(Metadata(), Installed()))
        stable = replace(Metadata(), channel="stable", package=PACKAGE + ".stable",
                         signer="signer-stable", lineage=("signer-stable",), tag="mh-stable-103",
                         prerelease=False, asset=Asset(name="MeinHelfer-stable-103.apk"))
        policy = dict(channel="stable", anchor="stable", assets=(stable.asset,))
        installed = Installed(package=stable.package, signer="signer-stable")
        self.assertEqual("available", candidate_result(stable, installed, **policy))
        self.assertEqual("wrong_release", candidate_result(replace(stable, prerelease=True), installed, **policy))
        self.assertEqual("wrong_release", candidate_result(replace(stable, draft=True), installed, **policy))

    def test_lab_and_unconfigured_stable_fail_closed(self):
        self.assertEqual("disabled", candidate_result(Metadata(), Installed(), channel="disabled"))
        self.assertEqual("disabled", candidate_result(Metadata(), Installed(), channel="stable", feed=False))

    def test_wrong_channel_or_package_is_rejected(self):
        self.assertEqual("wrong_channel", candidate_result(replace(Metadata(), channel="stable"), Installed()))
        self.assertEqual("wrong_package", candidate_result(replace(Metadata(), package=PACKAGE + ".lab"), Installed()))
        self.assertEqual("wrong_package", candidate_result(Metadata(), Installed(package=PACKAGE + ".stable")))

    def test_metadata_signer_policy_requires_approved_lineage_and_installed_signer(self):
        for metadata, installed in (
            (replace(Metadata(), signer="signer-b"), Installed()),
            (replace(Metadata(), lineage=("signer-x", "signer-a")), Installed()),
            (Metadata(), Installed(signer="signer-b")),
        ):
            with self.subTest(metadata=metadata, installed=installed):
                self.assertEqual("wrong_signer_policy", candidate_result(metadata, installed))

    def test_missing_or_cross_channel_authenticity_even_with_matching_digest(self):
        for anchor in (None, "stable"):
            with self.subTest(anchor=anchor):
                self.assertEqual("unauthenticated", candidate_result(Metadata(), Installed(), anchor=anchor))

    def test_unknown_schema_expired_not_yet_valid_replayed_or_revoked(self):
        for metadata, policy, reason in (
            (replace(Metadata(), schema=2), {}, "stale"),
            (Metadata(), {"now": 20}, "stale"),
            (Metadata(), {"now": 4}, "stale"),
            (Metadata(), {"revision_floor": 9}, "revoked_or_replay"),
            (Metadata(), {"revoked": True}, "revoked_or_replay"),
        ):
            with self.subTest(policy=policy, schema=metadata.schema):
                self.assertEqual(reason, candidate_result(metadata, Installed(), **policy))

    def test_tag_repository_and_source_binding(self):
        for field, value, reason in (
            ("tag", "mh-stable-103", "wrong_release"), ("repo", "synthetic/other", "wrong_source"),
            ("source", "", "wrong_source"),
        ):
            with self.subTest(field=field):
                self.assertEqual(reason, candidate_result(replace(Metadata(), **{field: value}), Installed()))

    def test_only_strictly_newer_integer_codes_pass(self):
        for code in (101, 102, "103", True, 2**63):
            with self.subTest(code=code):
                self.assertEqual("wrong_code", candidate_result(replace(Metadata(), code=code), Installed()))

    def test_asset_selection_is_unique_and_binds_id_and_name(self):
        self.assertEqual("available", candidate_result(Metadata(), Installed(), assets=(Asset(), Asset(20, "notes.txt"))))
        for assets in ((), (Asset(18),), (Asset(name="other.apk"),),
                       (Asset(), Asset()), (Asset(), Asset(18, "other.APK"))):
            with self.subTest(assets=assets):
                self.assertEqual("wrong_asset", candidate_result(Metadata(), Installed(), assets=assets))

    def test_missing_digest_and_invalid_metadata_length(self):
        for metadata in (replace(Metadata(), digest=""), replace(Metadata(), length=0),
                         replace(Metadata(), length=1025)):
            with self.subTest(metadata=metadata):
                self.assertEqual("wrong_integrity_metadata", candidate_result(metadata, Installed()))

    def test_stream_must_match_authenticated_length_and_sha256(self):
        self.assertEqual("verified", artifact_result(Metadata(), Installed(), BYTES, Archive()))
        for payload in (BYTES[:-1], b"x" * len(BYTES), BYTES + b"x"):
            with self.subTest(payload=payload):
                self.assertEqual("bad_bytes", artifact_result(Metadata(), Installed(), payload, Archive()))

    def test_archive_identity_is_checked_independently(self):
        for archive in (replace(Archive(), package=PACKAGE + ".lab"), replace(Archive(), code=104),
                        replace(Archive(), name="other")):
            with self.subTest(archive=archive):
                self.assertEqual("bad_archive_identity", artifact_result(Metadata(), Installed(), BYTES, archive))

    def test_archive_signer_and_verified_lineage_are_required(self):
        for archive in (replace(Archive(), verified=False), replace(Archive(), signer="signer-b"),
                        replace(Archive(), lineage=("signer-x", "signer-a"))):
            with self.subTest(archive=archive):
                self.assertEqual("bad_signer", artifact_result(Metadata(), Installed(), BYTES, archive))
        lineage = ("signer-a", "signer-b")
        metadata = replace(Metadata(), signer="signer-b", lineage=lineage)
        archive = replace(Archive(), signer="signer-b", lineage=lineage)
        self.assertEqual("verified", artifact_result(metadata, Installed(), BYTES, archive))
        self.assertEqual("bad_signer", artifact_result(
            metadata, Installed(), BYTES, replace(archive, lineage=("signer-b",))))

    def test_only_approved_https_origins_at_each_hop(self):
        origin, cdn = f"https://{ORIGIN}/asset", f"https://{CDN}/artifact"
        self.assertTrue(approved_hops([origin, cdn]))
        for hops in (
            [cdn], [origin, f"http://{CDN}/artifact"], [origin, "https://other.invalid/a", cdn],
            [origin, f"https://{CDN}:444/a"], [origin, f"https://user@{CDN}/a"],
            [origin, f"https://{CDN}.other.invalid/a"], [origin, cdn, origin],
            [origin, cdn, cdn + "2", cdn + "3", cdn + "4"],
        ):
            with self.subTest(hops=hops):
                self.assertFalse(approved_hops(hops))

    def verified_flow(self):
        flow = SyntheticFlow()
        self.assertEqual("available", flow.check())
        self.assertEqual("revoked_or_replay", flow.check(revoked=True))
        self.assertEqual("downloading", flow.begin("settings"))
        self.assertEqual("verified", flow.finish(flow.stage, BYTES))
        return flow

    def test_one_coordinator_and_worker_is_check_only(self):
        flow = SyntheticFlow()
        self.assertEqual("check_only", flow.begin("worker"))
        self.assertEqual("idle", flow.state)
        self.assertEqual("downloading", flow.begin("sunny"))
        stage = flow.stage
        self.assertEqual("busy", flow.begin("settings"))
        self.assertEqual(stage, flow.stage)

    def test_cancel_then_restart_from_zero_rejects_late_completion(self):
        flow = SyntheticFlow()
        flow.begin("sunny")
        old_stage = flow.stage
        flow.payload = BYTES[:3]
        self.assertEqual("cancelled", flow.cancel())
        self.assertEqual(b"", flow.payload)
        self.assertEqual("downloading", flow.begin("settings"))
        self.assertNotEqual(old_stage, flow.stage)
        self.assertEqual("stale_operation", flow.finish(old_stage, BYTES))
        self.assertEqual("verified", flow.finish(flow.stage, BYTES))

    def test_changed_bytes_after_verification_prevent_install(self):
        flow = self.verified_flow()
        stage, consent = flow.stage, flow.user_confirmation()
        flow.payload = b"x" * len(BYTES)
        self.assertEqual("stage_changed", flow.install(stage, consent=consent, permitted=True))
        self.assertIsNone(flow.session)

    def test_new_metadata_revision_cannot_reuse_previous_verification(self):
        flow = self.verified_flow()
        stage = flow.stage
        flow.metadata = replace(flow.metadata, revision=9)
        self.assertEqual("candidate_changed", flow.install(
            stage, consent=flow.user_confirmation(), permitted=True))
        self.assertIsNone(flow.session)

    def test_process_restart_cannot_reuse_pending_stage_or_consent(self):
        previous = self.verified_flow()
        old_stage = previous.stage
        consent = previous.user_confirmation()
        self.assertEqual("permission", previous.install(old_stage, consent=consent))
        restored = self.verified_flow()
        self.assertEqual("stale_operation", restored.install(old_stage, consent=consent, permitted=True))
        self.assertEqual("needs_consent", restored.install(restored.stage, consent=consent, permitted=True))

    def test_permission_return_revalidates_policy_and_requires_bound_consent(self):
        flow = self.verified_flow()
        stage = flow.stage
        consent = flow.user_confirmation()
        self.assertEqual("permission", flow.install(stage, consent=consent))
        self.assertEqual("needs_consent", flow.install(stage, consent=consent, permitted=True))
        self.assertEqual("revoked_or_replay", flow.install(
            stage, consent=flow.user_confirmation(), permitted=True, revoked=True))
        self.assertIsNone(flow.session)

    def test_dialog_return_after_intervening_install_rechecks_version(self):
        flow = self.verified_flow()
        stage, consent = flow.stage, flow.user_confirmation()
        self.assertEqual("permission", flow.install(stage, consent=consent))
        flow.installed = replace(flow.installed, code=103)
        self.assertEqual("wrong_code", flow.install(stage, consent=consent, permitted=True))

    def test_dialog_return_with_current_bound_confirmation_can_handoff(self):
        flow = self.verified_flow()
        stage = flow.stage
        self.assertEqual("permission", flow.install(stage, consent=flow.user_confirmation()))
        self.assertEqual("handed_off", flow.install(stage, consent=flow.user_confirmation(), permitted=True))

    def test_handoff_pending_and_unmatched_result_never_confirm(self):
        flow = self.verified_flow()
        stage = flow.stage
        self.assertEqual("handed_off", flow.install(stage, consent=flow.user_confirmation(), permitted=True))
        self.assertEqual("unmatched", flow.completion(None, "success", Installed(code=103)))
        self.assertEqual("handed_off", flow.completion(flow.session, "pending", Installed(code=103)))
        self.assertEqual("handed_off", flow.completion(flow.session, "unknown", Installed(code=103)))

    def test_only_session_success_and_exact_installed_identity_confirm(self):
        for outcome, installed, expected in (
            ("success", Installed(code=103), "confirmed"),
            ("success", Installed(code=102), "unconfirmed"),
            ("success", Installed(code=103, signer="signer-b"), "unconfirmed"),
            ("success", Installed(package=PACKAGE + ".lab", code=103), "unconfirmed"),
            ("cancelled", Installed(code=103), "unconfirmed"),
            ("failure", Installed(code=103), "unconfirmed"),
        ):
            with self.subTest(outcome=outcome, installed=installed):
                flow = self.verified_flow()
                stage = flow.stage
                flow.install(stage, consent=flow.user_confirmation(), permitted=True)
                self.assertEqual(expected, flow.completion(flow.session, outcome, installed))


class JUnitResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cases = {}

    def record(self, test, kind=None, detail=None):
        classname, name = test.id().rsplit(".", 1)
        key = (classname, name)
        case = self.cases.setdefault(key, ET.Element("testcase", classname=classname, name=name))
        if kind:
            ET.SubElement(case, kind).text = detail

    def addSuccess(self, test):
        super().addSuccess(test)
        self.record(test)

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.record(test, "failure", self._exc_info_to_string(err, test))

    def addError(self, test, err):
        super().addError(test, err)
        self.record(test, "error", self._exc_info_to_string(err, test))

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.record(test, "skipped", reason)

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err:
            kind = "failure" if issubclass(err[0], test.failureException) else "error"
            self.record(test, kind, self._exc_info_to_string(err, subtest))

    def write_xml(self, path):
        root = ET.Element("testsuite", name="MH04-B-G08", tests=str(len(self.cases)),
                          failures=str(len(self.failures)), errors=str(len(self.errors)),
                          skipped=str(len(self.skipped)))
        root.extend(self.cases.values())
        ET.indent(root)
        ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2],
                        help="local Git repository containing both pinned commits and source blobs")
    parser.add_argument("--self-test", action="store_true", help="run only the synthetic cases")
    parser.add_argument("--junit", type=Path, metavar="DATEI", help="write JUnit XML")
    args = parser.parse_args()
    SourceContract.repo = args.repo
    classes = (SyntheticContract,) if args.self_test else (SourceContract, SyntheticContract)
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(cls) for cls in classes)
    required = suite.countTestCases()
    result = unittest.TextTestRunner(verbosity=2, resultclass=JUnitResult).run(suite)
    if args.junit:
        result.write_xml(args.junit)
    return 0 if result.wasSuccessful() and not result.skipped and len(result.cases) == required else 1


if __name__ == "__main__":
    raise SystemExit(main())
