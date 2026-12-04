"""Inspect the Kotlin source for G02. No production code or transport is executed."""

import argparse
from pathlib import Path
import re
from time import perf_counter
import unittest
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[3]
KOTLIN = ROOT / "app/src/main/java/de/meinhelfer/tag"
TOKENS = re.compile(r'"""[\s\S]*?"""|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|'
                    r'//[^\n]*|/\*[\s\S]*?\*/|\w+|[^\s]')


def code(text):
    tokens = (match.group() for match in TOKENS.finditer(text))
    return " " + " ".join(token for token in tokens if not token.startswith(("//", "/*"))) + " "


class SourceContract(unittest.TestCase):
    def source(self, path):
        return (KOTLIN / (path + ".kt")).read_text(encoding="utf-8")

    def region(self, source, start, end):
        start_token = code(start)
        _, found, after = source.partition(start_token)
        self.assertTrue(found, f"missing start: {start}")
        self.assertNotIn(start_token, " " + after, f"ambiguous start: {start}")
        if end is None:
            return start_token + after
        window, found, _ = (" " + after).partition(code(end))
        self.assertTrue(found, f"missing end: {end}")
        return start_token + window.strip() + " "

    def in_order(self, source, *snippets):
        for snippet in snippets:
            _, found, rest = source.partition(code(snippet))
            self.assertTrue(found, f"missing or out of order: {snippet}")
            source = " " + rest

    def absent(self, source, *snippets):
        for snippet in snippets:
            self.assertNotIn(code(snippet), source)

    def ask(self, raw=None):
        if raw is None:
            raw = self.source("ai/AiClient")
        return self.region(code(raw), "suspend fun ask(", "private fun askOnce(")

    def check_task_route(self, raw):
        self.in_order(self.ask(raw),
                      "val chosen = AiTask.provider(context, task)?.takeIf { AiConfig.isReady(context, it) } ?: AiConfig.provider(context)",
                      "val order = buildList { add(chosen)",
                      "for (provider in order) { last = askOnce(context, provider, system, user, maxTokens, image)")

    def check_med_share(self, raw):
        branch = self.region(code(raw), "if (meds.size < 1)", "meds.forEachIndexed { index, m ->")
        self.in_order(branch,
                      "} else { if (!configured && !otherReady)",
                      "if (de.meinhelfer.tag.ai.AiMode.isOff(context)) de.meinhelfer.tag.ai.AiMode.OFF_TEXT",
                      "} else if (configured) { Button(shape = buttonShape(), onClick = { confirm = true })",
                      "} } if (!loading) AiShareButton(MedCheck.SYSTEM_PROMPT) { MedCheck.prompt(meds, if (withAge) age else null) }")

    def changed(self, raw, original, replacement):
        self.assertEqual(raw.count(original), 1, original)
        return raw.replace(original, replacement, 1)

    def test_01_global_preview_label_and_attribution(self):
        ui = self.region(code(self.source("ui/AiAction")), "fun AiActionButton(", "internal fun shareToAiApp(")
        self.in_order(ui, "var provider by remember { mutableStateOf(AiConfig.provider(context)) }",
                      "AiProviderSwitch(selected = provider) { provider = it AiConfig.setProvider(context, it)",
                      "val used = provider", "AiClient.ask(context, system, text, maxTokens, task)",
                      'onAnswer(answer, used.label.substringBefore(" ("))',
                      'Text("An ${provider.label.substringBefore(" (")} senden?")')
        self.absent(ui, "AiTask.provider(")

    def test_02_ready_task_override_selects_actual_route(self):
        self.check_task_route(self.source("ai/AiClient"))
        self.in_order(code(self.source("ai/AiTasks")),
                      'fun provider(context: Context, t: AiTask): AiProvider? = prefs(context).getString("dienst_${t.key}", null)',
                      'fun setProvider(context: Context, t: AiTask, p: AiProvider?) = prefs(context).edit().putString("dienst_${t.key}", p?.name)')
        once = self.region(code(self.source("ai/AiClient")), "private fun askOnce(", "private val NO_CHAT")
        self.in_order(once, "if (!AiConfig.isReady(context, provider))", "val model = AiConfig.model(context, provider)",
                      "call(AiConfig.baseUrl(context, provider), provider, key, model, system, user, maxTokens, image)")
        self.in_order(code(self.source("ai/AiProvider")), "if (provider == AiProvider.LOCAL) customUrl(context) else provider.baseUrl",
                      "fun isConfigured(context: Context): Boolean = isReady(context, provider(context))")

    def test_03_limit_is_classified_after_write_and_can_fall_back(self):
        client = code(self.source("ai/AiClient"))
        self.in_order(self.ask(),
                      "if (AiTask.fallback(context)) { addAll(AiProvider.entries.filter { it != chosen && AiConfig.isReady(context, it) }.sortedBy { AiUsage.limited(context, it) }) }",
                      "last = askOnce(context, provider, system, user, maxTokens, image)",
                      "if (e is AiLimitException) { AiUsage.limitHit(context, provider) continue } break",
                      "if (cache) last.onSuccess { AiCache.put(context, cacheKey, it) }")
        self.in_order(self.region(client, "private fun call(", "private fun errorMessage("),
                      "connection.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }",
                      "val code = connection.responseCode", "if (code !in 200..299)",
                      "if (code == 429 || code == 402 || code == 503) throw AiLimitException(message) throw IllegalStateException(message)")
        self.in_order(code(self.source("ai/AiTasks")), 'getBoolean("ausweichen", true)')
        ui = self.region(code(self.source("ui/AiAction")), "fun AiActionButton(", "internal fun shareToAiApp(")
        self.in_order(ui, ".onFailure { error = it.message", "limitHit = it is AiLimitException")

    def test_04_user_preview_and_send_time_scrub_use_different_name_inputs(self):
        ui = self.region(code(self.source("ui/AiAction")), "fun AiActionButton(", "internal fun shareToAiApp(")
        self.in_order(ui, "confirmText = prompt()", "AiClient.ask(context, system, text, maxTokens, task)",
                      "Anonymizer.scrub(text), style = MaterialTheme.typography.bodyMedium")
        self.in_order(code(self.source("summary/Anonymizer")),
                      "var known: Set<String> = emptySet()", "fun scrub(text: String, names: Collection<String> = known)")
        names = self.region(code(self.source("ai/AiClient")), "suspend fun knownNames(", "suspend fun ask(")
        self.in_order(names, "db.personDao().all().first()", "db.doctorDao().all().first()", "AppPrefs.caregiver(context).name")
        self.in_order(self.ask(), "val user = de.meinhelfer.tag.summary.Anonymizer.scrub(user, knownNames(context))",
                      "last = askOnce(context, provider, system, user, maxTokens, image)")

    def test_05_api_serializes_system_user_and_image_for_each_wire_format(self):
        call = self.region(code(self.source("ai/AiClient")), "private fun call(", "private fun errorMessage(")
        self.in_order(call, 'put("url", "data:image/jpeg;base64,$image")',
                      'put("media_type", "image/jpeg").put("data", image)',
                      'put("mime_type", "image/jpeg").put("data", image)',
                      'put("role", "system").put("content", system)',
                      'put("role", "user").put("content", openAiContent)',
                      'put("system", system)', 'put("role", "user").put("content", anthropicContent)',
                      'put("systemInstruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text", system))))',
                      'put("role", "user").put("parts", geminiParts)',
                      "connection.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }")
        self.absent(call, "Anonymizer.scrub(")

    def test_06_helper_photo_uses_live_image_separate_from_preview_text(self):
        ui = self.region(code(self.source("ui/HelperTools")), "fun ToolDialog(", "fun ShoppingListDialog")
        self.in_order(ui, "if (file != null && ok) image = runCatching { photoBase64(file) }.getOrNull()", "file?.delete()",
                      'val v = values.toMap() + (if (image != null) mapOf("foto" to "1") else emptyMap())',
                      "AiClient.ask(context, HelperTool.SYSTEM, text, 1800, AiTask.Helfer, image = image)",
                      "confirm?.let { p ->", 'Text("An ${AiConfig.provider(context).label.substringBefore(" (")} senden?")',
                      'if (image != null) " Dazu das Foto." else ""', "Anonymizer.scrub(p)",
                      "confirm = null; send(p)")
        self.in_order(code(self.source("ui/HelperTools")), "val scale = 1024f / maxOf(bmp.width, bmp.height)",
                      "scaled.compress(android.graphics.Bitmap.CompressFormat.JPEG, 80, out)", "android.util.Base64.NO_WRAP")

    def test_07_plan_import_uses_masked_ocr_and_local_barcode(self):
        ui = self.region(code(self.source("ui/MedPlanImport")), "fun MedPlanImportBox(", "fun MedPlanSuggestion(")
        self.in_order(ui, "PhotoStore.decodeSampled(file, 2000)", "BarcodeReader.scanAll(b)",
                      "finally { withContext(Dispatchers.IO) { file.delete() } }",
                      "if (doc != null) AiActionButton(", "system = MedPlanAi.SYSTEM_PROMPT",
                      "prompt = { MedPlanAi.prompt(maskPersonal(doc.text, person)) }",
                      "task = de.meinhelfer.tag.ai.AiTask.Plan", "val parsed = MedPlanAi.parse(answer)", "review = true")
        self.absent(ui, "image =", "AiClient.ask(")
        self.in_order(code(self.source("ai/MedPlanAi")), "fun prompt(maskedText: String)", "appendLine(maskedText.take(10_000))")

    def test_08_med_overview_ki_off_still_exposes_manual_ai_share(self):
        raw = self.source("ui/MedOverviewScreen")
        self.in_order(code(raw),
                      "val configured = !de.meinhelfer.tag.ai.AiMode.isOff(context) && AiConfig.isConfigured(context)",
                      "val otherReady = !de.meinhelfer.tag.ai.AiMode.isOff(context) && AiProvider.entries.any")
        self.check_med_share(raw)
        self.in_order(code(self.source("ui/HelferApp")), "} else if (showMedOverview) { MedOverviewScreen( meds = meds,",
                      "onOverview = { showMedOverview = true }")

    def test_09_ai_share_requires_manual_confirmation_and_builds_other_text(self):
        action = code(self.source("ui/AiAction"))
        button = self.region(action, "fun AiShareButton(", None)
        self.in_order(button, "TextButton(onClick = { preview = text() })", "preview?.let { t -> AlertDialog(",
                      "onDismissRequest = { preview = null }", "Text(t, style = MaterialTheme.typography.bodyMedium)",
                      'confirmButton = { TextButton(onClick = { preview = null shareToAiApp(context, system, t) }) { Text("Teilen") }',
                      'dismissButton = { TextButton(onClick = { preview = null }) { Text("Abbrechen") } }')
        handoff = self.region(action, "internal fun shareToAiApp(", "fun AiShareButton(")
        self.in_order(handoff, 'filterNot { it.contains("JSON", ignoreCase = true) }',
                      "appendLine(rules)", "appendLine(text.trim())",
                      'append("Bitte antworte in einfachem, gut lesbarem Deutsch mit kurzen Abschnitten oder Stichpunkten, nicht als JSON. Ignoriere dafür die Formatvorgaben oben.")',
                      'Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, body)',
                      'context.startActivity(Intent.createChooser(send, "An KI-App teilen"))')
        self.absent(button + handoff, "AiMode.isOff(", "skipConfirm(", "Anonymizer.scrub(", "setPackage(", "EXTRA_STREAM", "AiClient.ask(")

    def test_10_same_session_cache_hit_precedes_route_and_omits_profile_provider(self):
        self.in_order(self.ask(), "cache: Boolean = task != AiTask.Allgemein",
                      r'val cacheKey = AiCache.key(task, system, user + (image?.let { "\nBild:" + it.hashCode() + ":" + it.length } ?: ""))',
                      "if (cache) { AiCache.get(context, cacheKey)?.let { AiUsage.saved(context) return@withContext Result.success(it) } }",
                      "val chosen = AiTask.provider(context, task)")
        cache = code(self.source("ai/AiCache"))
        self.in_order(cache, 'private fun prefs(context: Context) = context.getSharedPreferences("ki_zwischenspeicher", Context.MODE_PRIVATE)',
                      "fun key(task: AiTask, system: String, user: String): String",
                      r'digest((system + "\n" + user).toByteArray())', 'return task.key + "_" + d.take(12)',
                      'if (o.getInt("s") != session(context)) null else o.getString("a")',
                      'JSONObject().put("s", session(context)).put("t", System.currentTimeMillis()).put("a", answer)')
        self.in_order(code(self.source("MainActivity")), "if (savedInstanceState == null) de.meinhelfer.tag.ai.AiCache.newSession(this)")

    def test_11_med_check_ui_attribution_is_local_and_storage_is_per_person(self):
        ui = code(self.source("ui/MedOverviewScreen"))
        self.in_order(ui, "var stored by remember(personId) { mutableStateOf(AppPrefs.medCheck(context, personId)) }",
                      "val used = provider", "AiClient.ask(context, MedCheck.SYSTEM_PROMPT, promptText, 3000, de.meinhelfer.tag.ai.AiTask.Medikamente)",
                      'val label = used.label.substringBefore(" (")', "MedCheck.parse(answer, today, label, planKey)",
                      "AppPrefs.setMedCheck(context, personId, json)")
        self.in_order(code(self.source("update/AppPrefs")), 'getString("medcheck_$personId", "")',
                      'putString("medcheck_$personId", json)')
        self.in_order(code(self.source("ai/MedCheck")), "fun prompt(meds: List<Medication>, age: Int?)",
                      "m.dosage.takeIf", "m.timeList().takeIf", "m.doseSummary()", 'if (age != null) appendLine("Alter: etwa $age Jahre")')

    def test_12_api_off_and_task_off_precede_cache_and_cancellation_has_no_second_gate(self):
        self.in_order(self.ask(), "if (AiMode.isOff(context)) return@withContext Result.failure",
                      "if (!AiTask.enabled(context, task)) { return@withContext Result.failure", "AiCache.get(context, cacheKey)")
        attempts = self.region(self.ask(), "for (provider in order)", "if (cache) last.onSuccess")
        self.in_order(attempts, "last = askOnce(context, provider, system, user, maxTokens, image)",
                      "if (e is AiLimitException) { AiUsage.limitHit(context, provider) continue } break")
        self.absent(attempts, "AiMode.isOff(", "AiTask.enabled(", "AiTask.fallback(", "ensureActive(", "isActive")
        self.in_order(code(self.source("ai/AiMode")), "fun set(context: Context, mode: AiMode)",
                      'prefs(context).edit().putInt("modus", mode.key).apply()')

    def test_13_api_confirm_auto_and_dismiss_have_distinct_callbacks(self):
        for path, pending, dismissed in (("ui/AiAction", "confirmText?.let { text ->", "confirmText = null"),
                                         ("ui/MedOverviewScreen", "if (confirm) {", "confirm = false")):
            with self.subTest(path=path):
                dialog = self.region(code(self.source(path)), pending,
                                     "internal fun shareToAiApp(" if path.endswith("AiAction") else "private fun shareText(")
                self.in_order(dialog, "val send0: () -> Unit = {", "scope.launch { AiClient.ask(",
                              "if (de.meinhelfer.tag.ai.AiMode.skipConfirm(context)) { androidx.compose.runtime.LaunchedEffect(Unit) { send0() } } else AlertDialog(",
                              "onDismissRequest = { " + dismissed + " }", 'TextButton(onClick = send0) { Text("Senden") }',
                              'dismissButton = { TextButton(onClick = { ' + dismissed + ' }) { Text("Abbrechen") } }')
        self.in_order(code(self.source("ai/AiMode")), "fun skipConfirm(context: Context) = of(context) == Auto")

    def test_14_helper_topic_uses_direct_api_even_in_confirm_mode(self):
        ui = code(self.source("ui/HelperTools"))
        create = self.region(ui, "suspend fun createFromTopic(", "fun HelperChips(")
        self.in_order(create, 'AiClient.ask(context, system, "Thema: " + topic.trim().take(200), 900, AiTask.Helfer, cache = false)',
                      "?: HelperTool.basic(id, topic)")
        hub = self.region(ui, "fun HelperHub(", "fun ToolDialog(")
        self.in_order(hub, "val aiReady = !AiMode.isOff(context) && AiConfig.isConfigured(context)",
                      "scope.launch { val t = if (aiReady) HelperStore.createFromTopic(context, topic)")
        self.absent(hub, "skipConfirm(", "confirmButton")

    def test_15_negative_route_rejects_global_only_even_with_comment_decoy(self):
        raw = self.source("ai/AiClient")
        original = "val chosen = AiTask.provider(context, task)?.takeIf { AiConfig.isReady(context, it) } ?: AiConfig.provider(context)"
        mutated = self.changed(raw, original, "// " + original + "\n        val chosen = AiConfig.provider(context)")
        with self.assertRaisesRegex(AssertionError, "val chosen"):
            self.check_task_route(mutated)

    def test_16_negative_share_rejects_off_guard_with_same_prompt_and_button(self):
        raw = self.source("ui/MedOverviewScreen")
        mutated = self.changed(raw, "if (!loading) AiShareButton(MedCheck.SYSTEM_PROMPT)",
                               "if (!loading && !de.meinhelfer.tag.ai.AiMode.isOff(context)) AiShareButton(MedCheck.SYSTEM_PROMPT)")
        with self.assertRaisesRegex(AssertionError, "AiShareButton"):
            self.check_med_share(mutated)

    def test_17_negative_tokens_reject_snippet_in_string_or_comment(self):
        snippet = "shareToAiApp(context, system, t)"
        decorated = code('Text("' + snippet + '") /* ' + snippet + ' */ // ' + snippet)
        with self.assertRaisesRegex(AssertionError, "shareToAiApp"):
            self.in_order(decorated, snippet)


class JUnitResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cases = []

    def startTest(self, test):
        super().startTest(test)
        self.started = perf_counter()

    def stopTest(self, test):
        self.cases.append((test, perf_counter() - self.started))
        super().stopTest(test)

    def write_xml(self, path):
        suite = ET.Element("testsuite", name="work01g.g02")
        elements = {}
        for test, elapsed in self.cases:
            name = test.id().rsplit(".", 1)[-1]
            elements[test] = ET.SubElement(suite, "testcase", classname="SourceContract", name=name, time=f"{elapsed:.6f}")
        for tag, entries in (("failure", self.failures), ("error", self.errors), ("skipped", self.skipped)):
            for test, detail in entries:
                parent = elements[getattr(test, "test_case", test)]
                ET.SubElement(parent, tag).text = detail
        for attribute, tag in (("failures", "failure"), ("errors", "error"), ("skipped", "skipped")):
            suite.set(attribute, str(sum(case.find(tag) is not None for case in suite)))
        suite.set("tests", str(len(self.cases)))
        ET.indent(suite)
        ET.ElementTree(suite).write(path, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--junit", required=True, type=Path, help="Path for the JUnit XML report")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SourceContract)
    result = unittest.TextTestRunner(verbosity=2, resultclass=JUnitResult).run(suite)
    result.write_xml(args.junit)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
