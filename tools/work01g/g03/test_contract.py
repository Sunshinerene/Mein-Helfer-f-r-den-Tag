"""Read-only characterization of the G03 Kotlin source at the checked-out revision."""

import argparse
from pathlib import Path
import re
import time
import unittest
import xml.etree.ElementTree as ET


SOURCE_ROOT = Path(__file__).resolve().parents[3] / "app/src/main/java/de/meinhelfer/tag"
KOTLIN_PART = re.compile(
    r'(?P<comment>//[^\n]*|/\*[\s\S]*?\*/)'
    r'|"""[\s\S]*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\''
    r'|(?P<brace>[{}])'
)
SAVE = r"onSave\s*=\s*\{\s*doc\s*->"
COMMIT = r'DocumentStore\.commit\(\s*context,\s*pending\s*\)'
INSERT = r'vm\.addDocumentNow\(\s*saved\s*\)'
VM_INSERT = (
    r"suspend\s+fun\s+addDocumentNow\(item:\s*Document\):\s*Long\s*=\s*"
    r"db\.documentDao\(\)\.insert\(item\.copy\(personId\s*=\s*_personId\.value\)\)"
)
DISCARD = r"DocumentStore\.discard\(\s*pending\s*\)"


def without_comments(text):
    return KOTLIN_PART.sub(
        lambda match: re.sub(r"[^\n]", " ", match[0]) if match["comment"] else match[0],
        text,
    )


class G03SourceContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.screen = without_comments((SOURCE_ROOT / "ui/DocumentScreen.kt").read_text(encoding="utf-8"))
        cls.store = without_comments((SOURCE_ROOT / "media/DocumentStore.kt").read_text(encoding="utf-8"))
        cls.vm = without_comments((SOURCE_ROOT / "ui/MainViewModel.kt").read_text(encoding="utf-8"))
        cls.dao = without_comments((SOURCE_ROOT / "data/Daos.kt").read_text(encoding="utf-8"))
        cls.entity = without_comments((SOURCE_ROOT / "data/Entities.kt").read_text(encoding="utf-8"))
        cls.host = without_comments((SOURCE_ROOT / "ui/HelferApp.kt").read_text(encoding="utf-8"))
        cls.person_bar = without_comments((SOURCE_ROOT / "ui/PersonBar.kt").read_text(encoding="utf-8"))

    def region(self, source, start, end):
        match = re.search(start, source)
        self.assertIsNotNone(match, f"Missing region start: {start}")
        body = source[match.end():]
        match = re.search(end, body)
        self.assertIsNotNone(match, f"Missing region end: {end}")
        return body[:match.start()]

    def block(self, source, start):
        match = re.search(start, source)
        self.assertIsNotNone(match, f"Missing block start: {start}")
        tail = source[match.end():]
        depth = 1
        for token in KOTLIN_PART.finditer(tail):
            if token["brace"] == "{":
                depth += 1
            elif token["brace"] == "}":
                depth -= 1
                if depth == 0:
                    return tail[:token.start()]
        self.fail(f"Unclosed source block: {start}")

    def assert_in_order(self, source, *patterns):
        for pattern in patterns:
            match = re.search(pattern, source)
            self.assertIsNotNone(match, f"Missing or out of order: {pattern}")
            source = source[match.end():]

    def save_block(self, screen):
        draft = self.block(screen, r"draft\?\.let\s*\{\s*pending\s*->")
        return self.block(draft, SAVE)

    def assert_late_person_read(self, screen, view_model):
        save = self.save_block(without_comments(screen))
        self.assert_in_order(save, COMMIT, INSERT)
        self.assertRegex(without_comments(view_model), VM_INSERT)

    def assert_toast_only_catch(self, save):
        catch = self.block(without_comments(save), r"catch\s*\(_:\s*Exception\)\s*\{")
        self.assertRegex(catch.strip(), (
            r'^Toast\.makeText\(\s*context,\s*"Speichern hat nicht geklappt\.",'
            r'\s*Toast\.LENGTH_LONG\s*\)\.show\(\)\s*$'
        ))

    def test_single_image_flows_from_camera_or_picker_to_one_file(self):
        camera = self.block(self.screen, r"ActivityResultContracts\.TakePicture\(\)\)\s*\{")
        picked = self.block(self.store, r"suspend fun fromUri\([^\n]*\)\s*:\s*PendingDoc\s*\{")
        images = self.block(self.store, r"suspend fun fromImages\([^\n]*\)\s*:\s*PendingDoc\s*\{")
        handle = self.block(self.screen, r"fun handleUris\([^\n]*\)\s*\{")
        self.assertRegex(camera, r"startDraft\s*\{\s*DocumentReader\.fromImages\(listOf\(file\)\)\s*\}")
        self.assert_in_order(handle, r"DocumentReader\.fromUris\(context, uris, base\)", r"setDraft\(pending\)")
        self.assertRegex(self.store, r"if \(base == null && uris\.size == 1\) return fromUri\(context, uris\.first\(\)\) to 0")
        self.assertRegex(picked, r'mime\.startsWith\("image/"\)\s*->\s*fromImages\(listOf\(temp\)\)')
        self.assertRegex(images, r'return PendingDoc\(files, DocKind\.IMAGES, "image/jpeg", "jpg",')
        self.assertRegex(self.store, r"else\s*->\s*store\(context, pending\.files\.first\(\)\)\s*to\s*pending\.mime")

    def test_single_pdf_preserves_pdf_input_and_mime(self):
        reader = self.block(self.store, r"suspend fun fromUri\([^\n]*\)\s*:\s*PendingDoc\s*\{")
        self.assert_in_order(
            reader,
            r"val temp = DocumentStore\.newTempFile\(context, ext\)",
            r"input\.copyTo\(it\)",
            r'mime == "application/pdf" \|\| ext == "pdf"\s*->\s*\{',
            r"readPdf\(temp\)",
            r'PendingDoc\(listOf\(temp\), DocKind\.PDF, "application/pdf", "pdf",',
        )
        commit = self.block(self.store, r"suspend fun commit\([^\n]*\)\s*\{")
        self.assertRegex(commit, r"else\s*->\s*store\(context, pending\.files\.first\(\)\)\s*to\s*pending\.mime")

    def test_grouped_images_commit_as_one_pdf(self):
        next_draft = self.block(self.screen, r"fun nextFromQueue\(\)\s*\{")
        self.assert_in_order(next_draft, r"queue = q\.drop\(1\)", r"DocumentReader\.merge\(context, group, name\)", r"setDraft\(merged\)")
        merge = self.block(self.store, r"suspend fun merge\([^\n]*\)\s*:\s*PendingDoc\?\s*\{")
        self.assert_in_order(merge, r"images\.addAll\(part\.files\)", r"files = images\.take\(MAX_PAGES\)", r"kind = DocKind\.IMAGES")
        append = self.block(self.store, r"suspend fun appendFiles\([^\n]*\)\s*:\s*PendingDoc\s*\{")
        self.assert_in_order(append, r"DocKind\.PDF\s*->\s*\{", r"baseImages = pdfToImages", r"files = baseImages \+ accepted")
        commit = self.block(self.store, r"suspend fun commit\([^\n]*\)\s*\{")
        stack = self.block(commit, r"pending\.kind == DocKind\.IMAGES && pending\.files\.size > 1\s*->\s*\{")
        self.assert_in_order(stack, r'newTempFile\(context, "pdf"\)', r"imagesToPdf\(pending\.files, pdf\)",
                             r"val name = store\(context, pdf\)", r"pdf\.delete\(\)", r'name to "application/pdf"')
        self.assertEqual(len(re.findall(r"\bstore\(", stack)), 1)

    def test_success_orders_encrypted_write_discard_insert_and_ui(self):
        store = self.block(self.store, r"suspend fun store\([^\n]*\)\s*\{")
        commit = self.block(self.store, r"suspend fun commit\([^\n]*\)\s*\{")
        save = self.save_block(self.screen)
        dao = self.block(self.dao, r"interface DocumentDao\s*\{")
        self.assertRegex(self.store, r'File\(context\.filesDir, "docs_enc"\)')
        self.assert_in_order(store, r"val target = File\(dir\(context\), name\)",
                             r"encrypted\(context, target\)\.openFileOutput\(\)", r"it\.copyTo\(out\)", r"\n\s*name\s*$")
        self.assert_in_order(commit, r"\bstore\(", r"discard\(pending\)", r"\n\s*result\s*$")
        self.assert_in_order(save, COMMIT, r"val saved = doc\.copy\(fileName = name, mimeType = mime\)",
                             INSERT, r"batchSaved \+= 1", r"draft = null")
        self.assertEqual(len(re.findall(INSERT, save)), 1)
        self.assertRegex(dao, r"@Insert\s+suspend fun insert\(item:\s*Document\):\s*Long")

    def test_precommit_dismiss_and_batch_stop_only_discard_temp_inputs(self):
        draft = self.block(self.screen, r"draft\?\.let\s*\{\s*pending\s*->")
        dismiss = self.block(draft, r"onDismiss\s*=\s*\{")
        stop = self.block(self.screen, r"fun cancelBatch\(\)\s*\{")
        batch_plan = self.block(self.screen, r"batchPlan\?\.let\s*\{\s*plan\s*->")
        cancel = self.block(batch_plan, r"onCancel\s*=\s*\{")
        discard = self.block(self.store, r"fun discard\(pending:\s*PendingDoc\)\s*\{")
        self.assert_in_order(dismiss, DISCARD, r"nextFromQueue\(\)", r"draft = null")
        self.assert_in_order(stop, r"draft\?\.let\s*\{\s*DocumentStore\.discard\(it\)",
                             r"queue\.flatten\(\)\.forEach\s*\{\s*DocumentStore\.discard\(it\)", r"setDraft\(null\)")
        self.assertRegex(cancel, r"batchDocs\.forEach\s*\{\s*DocumentStore\.discard\(it\)")
        self.assertRegex(discard.strip(), r"^pending\.files\.forEach\s*\{\s*it\.delete\(\)\s*\}$")
        for path in (dismiss, stop, cancel):
            self.assertNotRegex(path, r"DocumentStore\.(?:commit|delete)\(|vm\.addDocumentNow\(")

    def test_draft_and_dialog_have_no_fixed_target_profile(self):
        pending = self.region(self.store, r"data class PendingDoc\(", r"(?m)^\)")
        self.assertNotRegex(pending, r"\b(?:person\w*|profile\w*)\s*:")
        self.assertRegex(self.screen, r"var draft by remember\s*\{\s*mutableStateOf<PendingDoc\?>\(null\)")
        self.assertRegex(self.screen, r"var queue by remember\s*\{\s*mutableStateOf<List<List<PendingDoc>>>")
        self.assertRegex(self.screen, r"draft\?\.let\s*\{\s*pending\s*->\s*key\(draftSerial\)")
        dialog = self.block(self.screen, r"private fun DocumentDialog\([\s\S]*?\n\)\s*\{")
        confirm = self.block(dialog, r"confirmButton\s*=\s*\{")
        saved_document = self.region(
            confirm, r"\bonSave\s*\(\s*\(initial\s*\?:\s*Document", r"\),\s*\n\s*\)",
        )
        self.assertNotRegex(saved_document, r"\bpersonId\s*=")

    def test_profile_switch_can_change_state_used_by_insert(self):
        select = self.block(self.vm, r"fun selectPerson\(id:\s*Long\)\s*\{")
        self.assertRegex(self.host, r"val personId by vm\.personId\.collectAsStateWithLifecycle\(\)")
        self.assertRegex(self.host, r"Tab\.Dokumente\s*->\s*DocumentScreen\(documents, doctors, persons\.firstOrNull\s*\{\s*it\.id == personId")
        self.assertRegex(self.person_bar, r"onClick\s*=\s*\{\s*vm\.selectPerson\(p\.id\)")
        self.assert_in_order(select, r"_personId\.value = id", r"AppPrefs\.setCurrentPerson")
        self.assertRegex(self.vm, r"combine\(db\.documentDao\(\)\.all\(\), _personId\)\s*\{\s*list, id\s*->\s*list\.filter\s*\{\s*it\.personId == id")

    def test_person_id_is_read_after_file_commit_at_dao_call(self):
        self.assert_late_person_read(self.screen, self.vm)

    def test_save_catch_has_no_file_compensation(self):
        self.assert_toast_only_catch(self.save_block(self.screen))

    def test_cache_cleanup_and_persistent_files_are_distinct(self):
        cache = self.block(self.store, r"fun clearTemp\(context:\s*Context\)\s*\{")
        self.assertRegex(self.store, r'File\(context\.cacheDir, "docs"\)')
        self.assertRegex(self.store, r'File\(context\.filesDir, "docs_enc"\)')
        self.assertRegex(cache.strip(), r"^tmpDir\(context\)\.listFiles\(\)\?\.forEach\s*\{\s*it\.delete\(\)\s*\}$")
        self.assertRegex(self.host, r"LaunchedEffect\(Unit\)\s*\{\s*withContext\(Dispatchers\.IO\)\s*\{\s*DocumentStore\.clearTemp\(appContext\)")

    def test_save_confirmation_lacks_single_flight_and_insert_lacks_retry_key(self):
        draft = self.block(self.screen, r"draft\?\.let\s*\{\s*pending\s*->")
        save = self.block(draft, SAVE)
        dialog = self.block(self.screen, r"private fun DocumentDialog\([\s\S]*?\n\)\s*\{")
        button = self.block(dialog, r"confirmButton\s*=\s*\{")
        self.assertRegex(button, r"enabled\s*=\s*title\.isNotBlank\(\)\s*,")
        self.assertRegex(save, r"^\s*scope\.launch\s*\{\s*try\s*\{\s*val \(name, mime\) = DocumentStore\.commit")
        self.assertNotRegex(save, r"\bworking\s*=")
        self.assertRegex(self.entity, r"@Entity\s+data class Document\(\s*@PrimaryKey\(autoGenerate = true\) val id: Long = 0,")
        self.assertRegex(button, r'Document\(title = title, fileName = ""\)')

    def test_negative_early_dao_call_is_rejected(self):
        original = self.save_block(self.screen)
        self.assert_in_order(original, COMMIT, INSERT)
        changed = re.sub(COMMIT, "vm.addDocumentNow(saved)", self.screen, count=1)
        changed = re.sub(r"val newId = " + INSERT, "val newId = DocumentStore.commit(context, pending)", changed, count=1)
        self.assertNotEqual(changed, self.screen)
        with self.assertRaisesRegex(AssertionError, "Missing or out of order"):
            self.assert_late_person_read(changed, self.vm)

    def test_negative_explicit_target_with_late_read_only_in_comment_is_rejected(self):
        changed, count = re.subn(
            f"({VM_INSERT})",
            r"suspend fun addDocumentNow(item: Document, targetId: Long): Long = "
            r"db.documentDao().insert(item.copy(personId = targetId))\n// \1",
            self.vm,
        )
        self.assertEqual(count, 1)
        with self.assertRaises(AssertionError):
            self.assert_late_person_read(self.screen, changed)

    def test_negative_cleanup_inside_catch_is_rejected(self):
        save = self.save_block(self.screen)
        changed, count = re.subn(
            r"(catch\s*\(_:\s*Exception\)\s*\{)",
            r"\1\nDocumentStore.delete(context, syntheticName)\n",
            save,
        )
        self.assertEqual(count, 1)
        with self.assertRaises(AssertionError):
            self.assert_toast_only_catch(changed)

    def test_negative_missing_save_catch_cannot_use_catch_elsewhere(self):
        save = self.save_block(self.screen)
        catch = self.block(save, r"catch\s*\(_:\s*Exception\)\s*\{")
        changed = self.screen.replace(save, save.replace(catch, "\n"), 1)
        changed += f"\nfun unrelated() {{ try {{ Unit }} catch (_: Exception) {{{catch}}} }}"
        self.assertNotEqual(self.save_block(changed), save)
        with self.assertRaises(AssertionError):
            self.assert_toast_only_catch(self.save_block(changed))


class JUnitResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cases = {}

    def startTest(self, test):
        super().startTest(test)
        self.case(test)

    def case(self, test):
        if test not in self.cases:
            classname, _, name = test.id().rpartition(".")
            self.cases[test] = ET.Element("testcase", classname=classname, name=name)
        return self.cases[test]

    def addFailure(self, test, err):
        super().addFailure(test, err)
        ET.SubElement(self.case(test), "failure").text = self.failures[-1][1]

    def addError(self, test, err):
        super().addError(test, err)
        ET.SubElement(self.case(test), "error").text = self.errors[-1][1]

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        ET.SubElement(self.case(test), "skipped", message=reason)

    def write_junit(self, path, seconds):
        suite = ET.Element(
            "testsuite", name="G03SourceContract", tests=str(len(self.cases)),
            errors=str(len(self.errors)), failures=str(len(self.failures)),
            skipped=str(len(self.skipped)), time=f"{seconds:.6f}",
        )
        suite.extend(self.cases.values())
        ET.indent(suite)
        ET.ElementTree(suite).write(path, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--junit", type=Path, required=True)
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(G03SourceContract)
    start = time.perf_counter()
    result = unittest.TextTestRunner(verbosity=2, resultclass=JUnitResult).run(suite)
    result.write_junit(args.junit, time.perf_counter() - start)
    return 0 if result.wasSuccessful() and not result.skipped else 1


if __name__ == "__main__":
    raise SystemExit(main())
