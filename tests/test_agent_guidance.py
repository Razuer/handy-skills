"""Exercise the installed-style guides in disposable repositories."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"
AUDIT = SKILLS / "agent-instructions/scripts/audit"
TEMPLATES = SKILLS / "project-kickoff/templates"


class GuidanceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)

    def write(self, name, text=""):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def audit(self):
        return subprocess.check_output([sys.executable, AUDIT, self.repo], text=True)

    def test_kickoff_uses_agents_md_alone(self):
        self.assertFalse((TEMPLATES / "CLAUDE.md").exists())
        self.write("AGENTS.md", "# Project")
        self.assertIn("0 errors, 0 warnings", self.audit())

    def test_single_tool_needs_no_optional_guides(self):
        root = (TEMPLATES / "AGENTS.md").read_text().split("## Read before editing")[0]
        self.write("AGENTS.md", root)
        self.write("README.md", "# Export tool")
        self.assertIn("0 errors, 0 warnings", self.audit())

    def test_full_project_routes_every_topic(self):
        self.write("AGENTS.md", (TEMPLATES / "AGENTS.md").read_text())
        for topic in (TEMPLATES / "instructions").glob("*.md"):
            self.write(".agents/instructions/" + topic.name, topic.read_text())
        for name in ("dev/architecture.md", "dev/roadmap.md", "README.md", "docs/index.md"):
            self.write(name)
        self.assertIn("0 errors, 0 warnings", self.audit())

    def test_same_filename_in_user_docs_is_not_an_agent_route(self):
        self.write("AGENTS.md", "[Testing](docs/testing.md)")
        self.write("docs/testing.md")
        self.write(".agents/instructions/testing.md")
        self.assertIn(".agents/instructions/testing.md: not routed", self.audit())

    def test_nested_link_must_resolve_from_the_guide(self):
        self.write("AGENTS.md", "Read nested AGENTS.md files.")
        self.write(".agents/instructions/testing.md")
        self.write("lib/AGENTS.md", "[Testing](.agents/instructions/testing.md)")
        findings = self.audit()
        self.assertIn("lib/AGENTS.md: reference not found", findings)
        self.assertIn("not routed", findings)

    def test_nested_route_with_fragment_and_plain_root_path(self):
        self.write("AGENTS.md", "Read nested AGENTS.md and `.agents/instructions/git.md`.")
        self.write("lib/AGENTS.md", "[Testing](../.agents/instructions/testing.md#checks)")
        self.write(".agents/instructions/testing.md", "## Checks")
        self.write(".agents/instructions/git.md")
        self.assertIn("0 errors, 0 warnings", self.audit())


if __name__ == "__main__":
    unittest.main()
