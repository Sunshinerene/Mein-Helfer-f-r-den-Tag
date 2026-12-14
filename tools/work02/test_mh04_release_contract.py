#!/usr/bin/env python3
"""Read-only MH04 source checks and an offline release-policy model."""

import argparse
from dataclasses import dataclass, replace
from hashlib import sha256
from pathlib import Path
import re
from urllib.parse import urlsplit
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[2]
KOTLIN = "app/src/main/java/de/meinhelfer/tag"
ANDROID = "{http://schemas.android.com/apk/res/android}"
TOOLS = "{http://schemas.android.com/tools}"


def read_source(path):
    return (ROOT / path).read_text(encoding="utf-8")


def removed_names(manifest, tag):
    return {
        node.attrib[ANDROID + "name"]
        for node in manifest.iter(tag)
        if node.get(TOOLS + "node") == "remove"
    }


class SourceContract(unittest.TestCase):
    """Characterize the integration sources, including present deficiencies."""

    def test_dev_keeps_current_default_identity_and_version_baseline(self):
        gradle = read_source("app/build.gradle.kts")
        default = gradle.split("defaultConfig {", 1)[1].split("}", 1)[0]
        self.assertRegex(default, r'(?m)^\s*applicationId = "de\.meinhelfer\.tag"$')
        self.assertRegex(default, r"(?m)^\s*versionCode = 102$")
        self.assertIn('versionName = "0.97.0-dev.1"', default)

    def test_stable_has_no_separate_identity_in_current_gradle(self):
        gradle = read_source("app/build.gradle.kts")
        release = gradle.split("release {", 1)[1].split("}", 1)[0]
        self.assertNotIn("applicationIdSuffix", release)
        self.assertNotIn("signingConfig", release)
        self.assertNotIn('".stable"', gradle)
        self.assertNotRegex(gradle, r"\bproductFlavors\s*\{")

    def test_lab_has_existing_suffix_and_exclusive_launcher(self):
        gradle = read_source("app/build.gradle.kts")
        lab = gradle.split('create("lab") {', 1)[1].split("}", 1)[0]
        self.assertIn('initWith(getByName("debug"))', lab)
        self.assertIn('applicationIdSuffix = ".lab"', lab)
        manifest = ET.fromstring(read_source("app/src/lab/AndroidManifest.xml"))
        app = manifest.find("application")
        self.assertEqual(app.get(ANDROID + "name"), ".lab.LabApplication")
        launchers = [
            activity.get(ANDROID + "name")
            for activity in app.findall("activity")
            if any(
                category.get(ANDROID + "name") == "android.intent.category.LAUNCHER"
                for category in activity.findall("intent-filter/category")
            )
        ]
        self.assertEqual(launchers, [".lab.LabActivity"])

    def test_lab_removes_main_permissions_and_entry_points(self):
        main = ET.fromstring(read_source("app/src/main/AndroidManifest.xml"))
        lab = ET.fromstring(read_source("app/src/lab/AndroidManifest.xml"))
        permissions = {
            node.attrib[ANDROID + "name"] for node in main.findall("uses-permission")
        }
        self.assertIn("android.permission.REQUEST_INSTALL_PACKAGES", permissions)
        self.assertIn("android.permission.health.READ_BLOOD_PRESSURE", permissions)
        self.assertEqual(removed_names(lab, "uses-permission"), permissions)
        self.assertEqual(removed_names(lab, "activity"), {".MainActivity", ".health.HealthPrivacyActivity"})
        self.assertEqual(removed_names(lab, "activity-alias"), {"ViewPermissionUsageActivity"})
        self.assertEqual(removed_names(lab, "receiver"), {
            ".widget.WidgetActionReceiver", ".widget.HelperWidgetProvider",
            ".reminder.ReminderReceiver", ".reminder.TakenReceiver", ".reminder.BootReceiver",
        })

    def test_provider_authority_is_bound_to_app_identity_and_private_cache(self):
        manifest = ET.fromstring(read_source("app/src/main/AndroidManifest.xml"))
        app = manifest.find("application")
        self.assertEqual(app.get(ANDROID + "allowBackup"), "false")
        provider = app.find("provider")
        self.assertEqual(provider.get(ANDROID + "authorities"), "${applicationId}.fileprovider")
        self.assertEqual(provider.get(ANDROID + "exported"), "false")
        paths = ET.fromstring(read_source("app/src/main/res/xml/file_paths.xml"))
        self.assertIn({"name": "updates", "path": "updates/"}, [
            node.attrib for node in paths.findall("cache-path")
        ])
        checker = read_source(f"{KOTLIN}/update/UpdateChecker.kt")
        self.assertIn('"${context.packageName}.fileprovider"', checker)

    def test_current_check_uses_mutable_channel_version_name_and_first_apk(self):
        checker = read_source(f"{KOTLIN}/update/UpdateChecker.kt")
        self.assertIn('getSharedPreferences("update_channel", Context.MODE_PRIVATE)', checker)
        self.assertIn(".versionName", checker)
        self.assertIn("/releases/latest", checker)
        self.assertRegex(checker, r'endsWith\("\.apk"\)\) \{\s*apkUrl = .*\n\s*break')
        worker = read_source(f"{KOTLIN}/update/UpdateWorker.kt")
        self.assertIn("UpdateChecker.fetchLatest(context)", worker)
        self.assertIn("UpdateChecker.isNewer(info.version, UpdateChecker.installedVersion(context))", worker)

    def test_both_ui_paths_hand_apk_to_current_installer_boundary(self):
        settings = read_source(f"{KOTLIN}/ui/SettingsScreen.kt")
        sunny = read_source(f"{KOTLIN}/ui/AssistantUi.kt")
        view_model = read_source(f"{KOTLIN}/ui/MainViewModel.kt")
        checker = read_source(f"{KOTLIN}/update/UpdateChecker.kt")
        self.assertIn("UpdateChecker.install(context, state.file)", settings)
        self.assertIn("UpdateChecker.install(context, u.file)", sunny)
        self.assertIn("UpdateState.Ready(info, file)", view_model)
        download_and_install = checker.split("suspend fun download(context:", 1)[1].split("suspend fun fetchRates", 1)[0]
        self.assertIn("partial.length()", download_and_install)
        self.assertIn("context.startActivity(intent)", download_and_install.split("fun install(", 1)[1])
        self.assertNotRegex(download_and_install, r"(?i)getPackageArchiveInfo|SigningInfo|sha-?256|longVersionCode")

    def test_existing_workflows_keep_debug_release_and_lab_gates_distinct(self):
        apk = read_source(".github/workflows/build-apk.yml")
        self.assertIn("gradle assembleDebug", apk)
        self.assertIn("github.event_name == 'push' && github.ref == 'refs/heads/main'", apk)
        self.assertIn("github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/entwicklung/sunny-2'", apk)
        self.assertIn("--prerelease --latest=false", apk)
        for path in (".github/workflows/build-lab.yml", ".github/workflows/sunny-android-runtime-tests.yml"):
            workflow = read_source(path)
            self.assertIn(":app:assembleDebug :app:assembleLab", workflow)
            self.assertIn("package: name='de.meinhelfer.tag.lab'", workflow)
            self.assertIn("package: name='de.meinhelfer.tag'", workflow)

    def test_backup_format_has_schema_gate_without_origin_identity(self):
        backup = read_source(f"{KOTLIN}/backup/Backup.kt")
        meta = backup.split("val meta = JSONObject()", 1)[1].split('entry("meta.json")', 1)[0]
        self.assertIn('.put("dbVersion", dbVersion)', meta)
        self.assertNotRegex(meta, r"(?i)packageName|applicationId|channel|variant")
        self.assertIn("if (version > current) throw NewerBackupException()", backup)
        self.assertIn('File(staging, "APPLYING")', backup)

    def test_current_db_plaintext_fallback_is_a_characterization(self):
        crypto = read_source(f"{KOTLIN}/data/DbCrypto.kt")
        database = read_source(f"{KOTLIN}/data/AppDatabase.kt")
        self.assertIn("if (!load()) return Prepared(false, false)", crypto)
        self.assertIn("val db = build(context, prepared.encrypted)", database)
        self.assertIn("return build(context, false)", database)


@dataclass(frozen=True)
class Identity:
    channel: str
    package: str
    signer: str


# Only symbolic identities and inert bytes. The model does no I/O or APK parsing.
DEV = Identity("dev", "de.meinhelfer.tag", "fixture-dev-cert")
STABLE = Identity("stable", "de.meinhelfer.tag.stable", "fixture-stable-cert")
LAB = Identity("lab", "de.meinhelfer.tag.lab", "fixture-lab-cert")
SOURCE = "a" * 40
ORIGIN = "https://releases.example.invalid"
CDN = "https://cdn.example.invalid"
PAYLOAD = b"synthetic metadata test payload, not an APK"


@dataclass(frozen=True)
class Asset:
    name: str
    asset_id: str = "fixture-1"


@dataclass(frozen=True)
class Candidate:
    identity: Identity
    code: int
    tag: str
    source: str
    assets: tuple
    selected_asset_id: str
    digest: str
    metadata_authenticated: bool
    prerelease: bool
    draft: bool = False


@dataclass(frozen=True)
class Download:
    archive_package: str
    archive_signer: str
    archive_code: int
    asset_id: str = "fixture-1"
    urls: tuple = (ORIGIN + "/asset/fixture-1", CDN + "/asset/fixture-1")
    valid_apk_signature: bool = True
    complete: bool = True
    payload: bytes = PAYLOAD


@dataclass(frozen=True)
class Install:
    status: str
    installed_identity: Identity | None = None
    installed_code: int | None = None


@dataclass(frozen=True)
class AppState:
    identity: Identity
    code: int
    data: tuple = ()


def apk_name(channel, code):
    return f"MeinHelfer-{channel}-{code}.apk"


def fixture(identity, code):
    return (
        Candidate(identity, code, f"mh-{identity.channel}-{code}", SOURCE,
                  (Asset(apk_name(identity.channel, code)),), "fixture-1",
                  sha256(PAYLOAD).hexdigest(), True, identity == DEV),
        Download(identity.package, identity.signer, code),
    )


def allowed_url(url, hosts):
    parsed = urlsplit(url)
    return (
        parsed.scheme == "https" and parsed.netloc in hosts
        and bool(parsed.path) and not parsed.fragment
    )


def rejection(expected, installed, candidate, download):
    """Model the order of authorization. Values from parsing are supplied by fixtures."""
    if expected not in (DEV, STABLE):
        return "disabled"
    if installed is not None and installed.identity != expected:
        return "installed-identity"
    if not candidate.metadata_authenticated or not re.fullmatch(r"[0-9a-f]{40}", candidate.source):
        return "metadata"
    if candidate.identity.channel != expected.channel:
        return "channel"
    if candidate.identity.package != expected.package:
        return "package"
    if candidate.identity.signer != expected.signer:
        return "signer"
    if candidate.draft or candidate.prerelease != (expected == DEV):
        return "release-state"
    minimum = installed.code if installed is not None else 0
    if type(candidate.code) is not int or not minimum < candidate.code <= 2_100_000_000:
        return "version"
    if candidate.tag != f"mh-{expected.channel}-{candidate.code}":
        return "tag"
    apk_assets = [asset for asset in candidate.assets if asset.name.casefold().endswith(".apk")]
    if apk_assets != [Asset(apk_name(expected.channel, candidate.code), candidate.selected_asset_id)]:
        return "asset"
    if not re.fullmatch(r"[0-9a-f]{64}", candidate.digest):
        return "digest-format"
    if (
        not 1 <= len(download.urls) <= 4
        or download.urls[0] != ORIGIN + f"/asset/{candidate.selected_asset_id}"
        or not all(allowed_url(url, {"releases.example.invalid", "cdn.example.invalid"}) for url in download.urls)
    ):
        return "redirect"
    if download.asset_id != candidate.selected_asset_id:
        return "asset"
    if not download.complete or not download.payload:
        return "download"
    if sha256(download.payload).hexdigest() != candidate.digest:
        return "digest"
    if download.archive_package != expected.package:
        return "archive-package"
    if not download.valid_apk_signature or download.archive_signer != expected.signer:
        return "archive-signer"
    if download.archive_code != candidate.code:
        return "archive-version"
    return None


def project_install(device, expected, candidate, download, result):
    """Project only the app state after an explicitly confirmed synthetic outcome."""
    installed = next((app for app in device if app.identity.package == expected.package), None)
    if rejection(expected, installed, candidate, download) is not None:
        return device
    if result != Install("confirmed", expected, candidate.code):
        return device
    if installed is None:
        return (*device, AppState(expected, candidate.code))
    return tuple(replace(app, code=candidate.code) if app == installed else app for app in device)


class SyntheticContract(unittest.TestCase):
    def setUp(self):
        self.candidate, self.download = fixture(DEV, 103)
        self.dev = AppState(DEV, 102, (
            "db:a", "keystore:a", "preferences:a", "model:a", "documents:a",
            "health-import:a", "widget:a", "notification:a", "restore-state:a",
        ))
        self.lab = AppState(LAB, 102, ("fixtures:b", "restore-checkpoints:b"))
        self.device = (self.dev, self.lab)

    def test_valid_dev_candidate_preserves_existing_data_and_lab(self):
        self.assertIsNone(rejection(DEV, self.dev, self.candidate, self.download))
        result = project_install(self.device, DEV, self.candidate, self.download,
                                 Install("confirmed", DEV, 103))
        self.assertEqual(result, (AppState(DEV, 103, self.dev.data), self.lab))

    def test_stable_first_install_has_distinct_package_signer_and_fresh_data(self):
        candidate, download = fixture(STABLE, 1)
        self.assertEqual(len({identity.package for identity in (DEV, STABLE, LAB)}), 3)
        self.assertNotEqual(DEV.signer, STABLE.signer)
        self.assertIsNone(rejection(STABLE, None, candidate, download))
        result = project_install(self.device, STABLE, candidate, download, Install("confirmed", STABLE, 1))
        self.assertEqual(result, (*self.device, AppState(STABLE, 1, ())))

    def test_lab_cannot_enter_either_release_channel(self):
        candidate, download = fixture(LAB, 103)
        self.assertEqual(rejection(LAB, self.lab, candidate, download), "disabled")
        self.assertEqual(project_install(self.device, LAB, candidate, download, Install("confirmed", LAB, 103)),
                         self.device)

    def test_wrong_channel_is_rejected(self):
        bad = replace(self.candidate, identity=replace(DEV, channel="stable"))
        self.assertEqual(rejection(DEV, self.dev, bad, self.download), "channel")

    def test_wrong_metadata_package_is_rejected(self):
        bad = replace(self.candidate, identity=replace(DEV, package=STABLE.package))
        self.assertEqual(rejection(DEV, self.dev, bad, self.download), "package")

    def test_wrong_archive_package_is_rejected(self):
        bad = replace(self.download, archive_package=STABLE.package)
        self.assertEqual(rejection(DEV, self.dev, self.candidate, bad), "archive-package")

    def test_wrong_metadata_signer_is_rejected(self):
        bad = replace(self.candidate, identity=replace(DEV, signer=STABLE.signer))
        self.assertEqual(rejection(DEV, self.dev, bad, self.download), "signer")

    def test_wrong_archive_signer_is_rejected(self):
        bad = replace(self.download, archive_signer=STABLE.signer)
        self.assertEqual(rejection(DEV, self.dev, self.candidate, bad), "archive-signer")

    def test_unverified_archive_signature_is_rejected_even_with_matching_identity(self):
        bad = replace(self.download, valid_apk_signature=False)
        self.assertEqual(rejection(DEV, self.dev, self.candidate, bad), "archive-signer")

    def test_missing_digest_is_rejected(self):
        bad = replace(self.candidate, digest="")
        self.assertEqual(rejection(DEV, self.dev, bad, self.download), "digest-format")

    def test_wrong_digest_is_rejected(self):
        bad = replace(self.candidate, digest=sha256(b"other synthetic bytes").hexdigest())
        self.assertEqual(rejection(DEV, self.dev, bad, self.download), "digest")

    def test_unauthenticated_metadata_is_rejected_even_with_matching_digest(self):
        bad = replace(self.candidate, metadata_authenticated=False)
        self.assertEqual(rejection(DEV, self.dev, bad, self.download), "metadata")

    def test_missing_source_identity_is_rejected(self):
        bad = replace(self.candidate, source="")
        self.assertEqual(rejection(DEV, self.dev, bad, self.download), "metadata")

    def test_wrong_tag_is_rejected(self):
        bad = replace(self.candidate, tag="mh-dev-104")
        self.assertEqual(rejection(DEV, self.dev, bad, self.download), "tag")

    def test_older_code_is_rejected(self):
        candidate, download = fixture(DEV, 101)
        self.assertEqual(rejection(DEV, self.dev, candidate, download), "version")

    def test_equal_code_is_rejected(self):
        candidate, download = fixture(DEV, 102)
        self.assertEqual(rejection(DEV, self.dev, candidate, download), "version")

    def test_archive_code_must_match_metadata_even_if_newer(self):
        bad = replace(self.download, archive_code=104)
        self.assertEqual(rejection(DEV, self.dev, self.candidate, bad), "archive-version")

    def test_wrong_apk_asset_is_rejected(self):
        bad = replace(self.candidate, assets=(Asset(apk_name("stable", 103)),))
        self.assertEqual(rejection(DEV, self.dev, bad, self.download), "asset")

    def test_same_named_apk_with_other_asset_id_is_rejected(self):
        bad = replace(self.candidate, assets=(Asset(apk_name("dev", 103), "fixture-2"),))
        self.assertEqual(rejection(DEV, self.dev, bad, self.download), "asset")

    def test_ambiguous_apk_assets_are_rejected(self):
        bad = replace(self.candidate, assets=(*self.candidate.assets, Asset("other.APK", "fixture-2")))
        self.assertEqual(rejection(DEV, self.dev, bad, self.download), "asset")

    def test_stable_draft_is_rejected(self):
        candidate, download = fixture(STABLE, 1)
        self.assertEqual(rejection(STABLE, None, replace(candidate, draft=True), download), "release-state")

    def test_stable_prerelease_is_rejected(self):
        candidate, download = fixture(STABLE, 1)
        self.assertEqual(rejection(STABLE, None, replace(candidate, prerelease=True), download), "release-state")

    def test_redirect_with_unapproved_intermediate_hop_is_rejected(self):
        bad = replace(self.download, urls=(
            self.download.urls[0], "https://other.example.invalid/asset", self.download.urls[-1],
        ))
        self.assertEqual(rejection(DEV, self.dev, self.candidate, bad), "redirect")

    def test_redirect_to_plain_http_is_rejected(self):
        bad = replace(self.download, urls=(self.download.urls[0], "http://cdn.example.invalid/asset"))
        self.assertEqual(rejection(DEV, self.dev, self.candidate, bad), "redirect")

    def test_incomplete_download_cannot_change_dev_data(self):
        bad = replace(self.download, complete=False)
        self.assertEqual(rejection(DEV, self.dev, self.candidate, bad), "download")
        self.assertEqual(project_install(self.device, DEV, self.candidate, bad, Install("confirmed", DEV, 103)),
                         self.device)

    def test_cancelled_install_leaves_dev_and_lab_unchanged(self):
        result = project_install(self.device, DEV, self.candidate, self.download, Install("cancelled"))
        self.assertEqual(result, self.device)

    def test_installer_handoff_is_not_install_confirmation(self):
        result = project_install(self.device, DEV, self.candidate, self.download, Install("pending"))
        self.assertEqual(result, self.device)

    def test_mismatched_post_install_observation_is_not_success(self):
        result = project_install(self.device, DEV, self.candidate, self.download,
                                 Install("confirmed", DEV, 102))
        self.assertEqual(result, self.device)


class RecordedResult(unittest.TextTestResult):
    def startTest(self, test):
        super().startTest(test)
        self.cases.append(test)

    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.cases = []


def write_junit(path, result):
    suite = ET.Element("testsuite", {
        "name": "CODEX-MH-04",
        "tests": str(result.testsRun),
        "failures": str(len(result.failures)),
        "errors": str(len(result.errors)),
        "skipped": str(len(result.skipped)),
    })
    outcomes = {
        test: (kind, message)
        for kind, entries in (("failure", result.failures), ("error", result.errors), ("skipped", result.skipped))
        for test, message in entries
    }
    for test in result.cases:
        test_class, _, name = test.id().rpartition(".")
        node = ET.SubElement(suite, "testcase", classname=test_class, name=name)
        if test in outcomes:
            kind, message = outcomes[test]
            ET.SubElement(node, kind).text = message
    ET.ElementTree(suite).write(path, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="Run the synthetic model only")
    parser.add_argument("--junit", type=Path, metavar="DATEI", help="Write JUnit XML")
    args = parser.parse_args()
    groups = (SyntheticContract,) if args.self_test else (SourceContract, SyntheticContract)
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(group) for group in groups)
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordedResult).run(suite)
    if args.junit:
        write_junit(args.junit, result)
    return int(not result.wasSuccessful() or bool(result.skipped))


if __name__ == "__main__":
    raise SystemExit(main())
