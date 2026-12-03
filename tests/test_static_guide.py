"""Offline structural checks for the standalone guide, not browser/E2E tests."""

from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit

from tools.yaml_subset import loads


ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs/guide/index.html"
SOURCE_PREFIX = "https://github.com/vguillermo-developer/product-coach/blob/main/"


class GuideParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text.append(data)


def document_issues(html):
    """Check that the document has valid fragments and no active dependencies."""
    page = GuideParser()
    page.feed(html)
    ids = [attrs["id"] for _, attrs in page.elements if "id" in attrs]
    issues = []
    if len(ids) != len(set(ids)):
        issues.append("duplicate-id")
    for tag, attrs in page.elements:
        href = attrs.get("href", "")
        if href.startswith("#") and unquote(href[1:]) not in ids:
            issues.append("missing-fragment")
        if tag in {"script", "iframe", "object", "embed"}:
            issues.append("active-resource")
        if tag in {"img", "link", "audio", "video", "source"}:
            issues.append("resource-dependency")
        if any(name.startswith("on") for name in attrs):
            issues.append("inline-handler")
    if re.search(r"@import|url\s*\(", html, re.IGNORECASE):
        issues.append("css-dependency")
    return issues


def workflow_issues(workflow):
    """Verify the upload boundary and the main-only deployment contract."""
    issues = []
    triggers = workflow.get("on", {})
    if set(triggers) != {"push", "workflow_dispatch"}:
        issues.append("unsafe-trigger")
    if triggers.get("push", {}).get("branches") != ["main"]:
        issues.append("unsafe-branch")
    if workflow.get("permissions") != {
        "contents": "read", "pages": "write", "id-token": "write"
    }:
        issues.append("permissions")
    jobs = workflow.get("jobs", {})
    deploy = jobs.get("deploy", {})
    if set(jobs) != {"deploy"} or deploy.get("if") != "github.ref == 'refs/heads/main'":
        issues.append("unsafe-deployment")
    if deploy.get("environment", {}).get("name") != "github-pages":
        issues.append("environment")
    steps = deploy.get("steps", [])
    expected_actions = [
        "actions/checkout@v6",
        "actions/configure-pages@v5",
        "actions/upload-pages-artifact@v4",
        "actions/deploy-pages@v4",
    ]
    if [step.get("uses") for step in steps] != expected_actions:
        issues.append("unexpected-step")
    uploads = [step for step in steps if step.get("uses") == expected_actions[2]]
    if len(uploads) != 1 or uploads[0].get("with") != {"path": "docs/guide"}:
        issues.append("upload-boundary")
    return issues


class StaticGuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = GUIDE.read_text(encoding="utf-8")
        cls.page = GuideParser()
        cls.page.feed(cls.html)
        cls.css = cls.html.split("<style>", 1)[1].split("</style>", 1)[0]
        cls.workflow_text = (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
        cls.workflow = loads(cls.workflow_text)

    def test_standalone_document_and_valid_fragments(self):
        self.assertEqual(document_issues(self.html), [])
        self.assertIn(("html", {"lang": "es"}), self.page.elements)
        tags = [tag for tag, _ in self.page.elements]
        for tag in ("h1", "main", "header", "nav", "footer", "title", "style"):
            self.assertEqual(tags.count(tag), 1, tag)
        self.assertIn(
            ("meta", {"name": "viewport", "content": "width=device-width, initial-scale=1"}),
            self.page.elements,
        )
        self.assertIn(":focus-visible", self.html)
        self.assertIn('href="#contenido"', self.html)

    def test_sections_and_product_coverage(self):
        ids = {attrs.get("id") for _, attrs in self.page.elements}
        self.assertTrue({"inicio", "flujo", "roles", "documentos", "ejemplo", "fuentes"} <= ids)
        text = " ".join(self.page.text)
        for code in [*(f"A{i}" for i in range(1, 9)), *(f"W{i}" for i in range(9))]:
            self.assertRegex(text, rf"\b{code}\b")
        for term in ("PID", "PRD", "DRAFT", "TO REFINE", "READY", "QA", "DONE"):
            self.assertIn(term, text)
        self.assertIn("lista de tareas", text)

    def test_motion_is_opt_in_without_reduced_motion(self):
        # Check declarations, not observed scrolling or browser preference handling.
        base_css = self.css.split("@media", 1)[0]
        self.assertRegex(base_css, r"html\s*\{[^}]*scroll-behavior:\s*auto;")
        motion = re.search(
            r"@media\s*\(prefers-reduced-motion:\s*no-preference\)\s*"
            r"\{\s*html\s*\{([^}]+)\}\s*\}",
            self.css,
        )
        self.assertIsNotNone(motion)
        self.assertRegex(motion.group(1), r"scroll-behavior:\s*smooth;")
        self.assertEqual(len(re.findall(r"scroll-behavior:\s*smooth", self.css)), 1)

    def test_back_to_top_is_one_native_floating_link(self):
        links = [
            attrs for tag, attrs in self.page.elements
            if tag == "a" and "back-to-top" in attrs.get("class", "").split()
        ]
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0]["href"], "#inicio")
        self.assertEqual(self.html.count("Volver arriba"), 1)
        self.assertIn(
            ("header", {"class": "header wrap", "id": "inicio", "tabindex": "-1"}),
            self.page.elements,
        )
        floating = re.search(r"\.back-to-top\s*\{([^}]+)\}", self.css).group(1)
        for declaration in (
            r"position:\s*fixed;", r"min-width:\s*44px;", r"min-height:\s*44px;",
            r"bottom:\s*max\([^;]+safe-area-inset-bottom",
            r"right:\s*max\([^;]+safe-area-inset-right",
        ):
            self.assertRegex(floating, declaration)
        base_css = self.css.split("@media", 1)[0]
        self.assertIn("scroll-padding-bottom:", base_css)
        self.assertRegex(base_css, r"body\s*\{[^}]*padding-bottom:")
        self.assertRegex(
            self.css.split("@media print", 1)[1],
            r"\.back-to-top[^{}]*\{\s*display:\s*none;",
        )

    def test_each_workflow_explains_its_handoff(self):
        steps = re.findall(r'<div class="step-copy">(.*?)</div>', self.html, re.DOTALL)
        self.assertEqual(len(steps), 7)
        for index, step in enumerate(steps, 1):
            page = GuideParser()
            page.feed(step)
            text = " ".join(page.text)
            for label in ("Salida:", "Control:", "Si no pasa:"):
                self.assertIn(label, text, f"W{index}: {label}")
        self.assertIn("preautorización", steps[3])
        self.assertIn("evidencia manual", steps[5])
        self.assertIn("conservando el código", steps[6])

    def test_role_labels_match_the_actual_product_mapping(self):
        text = " ".join(self.page.text)
        for slug, name, expected in (
            ("frontend-engineer", "Frontend Engineer", "A6"),
            ("qa-engineer", "QA Engineer", "A7"),
        ):
            metadata = loads((ROOT / "agents" / f"{slug}.md").read_text().split("---", 2)[1])
            self.assertEqual(metadata["id"], expected)
            self.assertIn(f"{name} ({metadata['id']})", text)
        self.assertNotRegex(text, r"(?:Frontend Engineer\s*\(A7\)|QA Engineer\s*\(A6\))")
        cards = re.findall(r"<dt>[^<]+\((A\d+)\)</dt>", self.html)
        self.assertEqual(cards, [f"A{i}" for i in range(1, 9)])

    def test_reference_status_paragraph_is_removed_not_relocated(self):
        text = " ".join(self.page.text)
        for removed_copy in (
            "Estado de referencia:", "El PID v4 tiene baseline", "21 casos de ejecución nativa",
        ):
            self.assertNotIn(removed_copy, text)

    def test_details_are_native_and_optional(self):
        tags = [tag for tag, _ in self.page.elements]
        self.assertGreaterEqual(tags.count("details"), 1)
        self.assertEqual(tags.count("details"), tags.count("summary"))
        self.assertNotIn("hidden", [attr for _, attrs in self.page.elements for attr in attrs])

    def test_github_sources_point_to_existing_repository_files(self):
        sources = [
            attrs["href"] for tag, attrs in self.page.elements
            if tag == "a" and attrs.get("href", "").startswith(SOURCE_PREFIX)
        ]
        required = {
            "docs/product/v4/PID.md", "agents/INDEX.md", "workflows/README.md",
            "docs/product/v4/PRDs/PRD-product-coach-v4-harness-adapters-01.md",
            "dist/LIMITATIONS.md",
        }
        paths = {unquote(urlsplit(url).path.split("/blob/main/", 1)[1]) for url in sources}
        self.assertTrue(required <= paths)
        for path in paths:
            self.assertTrue((ROOT / path).is_file(), path)

    def test_readme_explains_local_and_future_published_access(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for value in ("docs/guide/index.html", "https://vguillermo-developer.github.io/product-coach/",
                      "Settings", "Pages", "GitHub Actions", "main"):
            self.assertIn(value, readme)
        self.assertIn("GitHub muestra el código", readme)
        self.assertIn("cuando se active", readme)

    def test_pages_only_uploads_the_public_guide(self):
        self.assertEqual(workflow_issues(self.workflow), [])
        self.assertEqual(
            self.workflow["on"]["push"]["paths"],
            ["docs/guide/**", ".github/workflows/pages.yml"],
        )
        deploy = self.workflow["jobs"]["deploy"]
        self.assertEqual(deploy["steps"][-1]["id"], "deployment")
        self.assertEqual(
            deploy["environment"]["url"], "${{ steps.deployment.outputs.page_url }}"
        )

    def test_rejects_missing_fragment(self):
        changed = self.html.replace("</body>", '<a href="#does-not-exist">Link</a></body>')
        self.assertIn("missing-fragment", document_issues(changed))

    def test_rejects_remote_active_resource(self):
        changed = self.html.replace("</head>", '<script src="https://example.com/app.js"></script></head>')
        self.assertIn("active-resource", document_issues(changed))

    def test_rejects_upload_outside_public_guide(self):
        changed = loads(self.workflow_text.replace("path: docs/guide", "path: ."))
        self.assertIn("upload-boundary", workflow_issues(changed))


if __name__ == "__main__":
    unittest.main()
