#!/usr/bin/env python3
"""Tests for the auth analyzer of project-blueprints."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "project-blueprints" / "scripts"))

from analyzers import auth


class TestAuthAnalyzer(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, rel_path, text):
        path = self.root / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_detect(self):
        self.assertFalse(auth.detect(self.root, {}))
        self.write("package.json", "{ not json")
        self.write("src/index.js", "export {};\n")
        self.assertFalse(auth.detect(self.root, {}))
        self.write("src/login.js", "export {};\n")
        self.assertTrue(auth.detect(self.root, {}))

    def test_detect_by_dependency(self):
        self.write("package.json", json.dumps({"devDependencies": {"lucia": "3.0.0"}}))
        self.assertTrue(auth.detect(self.root, {}))

    def test_extract_and_render(self):
        self.write("package.json", json.dumps({"dependencies": {"firebase": "11.0.0", "react": "19.0.0"}}))
        self.write("src/AuthContext.tsx", "export const AuthContext = null;\n")
        self.write("src/routeGuard.ts", "export function guard() {}\n")
        self.write("src/signin.ts", "await signInWithPopup(provider);\nconst min_password_length = 12;\nconst EMAIL_REGEX = /.+@.+/;\n")
        self.write("src/clean.ts", "export async function logout() {\n  localStorage.clear();\n}\n")
        self.write("src/plain.ts", "export const leave = () => client.signOut();\n")

        data = auth.extract(self.root, {})
        self.assertEqual(data["detected_libs"], ["firebase"])
        self.assertEqual(data["providers"], [{"name": "Provider Call: signInWithPopup", "evidence": "src/signin.ts:1"}])
        self.assertEqual(data["guards"], [{"name": "Route Guard: routeGuard", "evidence": "src/routeGuard.ts:1"}])
        self.assertEqual(
            {p["evidence"]: p["clears_storage"] for p in data["logout_paths"]},
            {"src/clean.ts:1": True, "src/plain.ts:1": False},
        )
        self.assertEqual([c["evidence"] for c in data["candidates"]], ["src/signin.ts:2", "src/signin.ts:3"])
        self.assertIn("package.json", data["sources"])

        text = auth.render(data)
        self.assertIn("- Library: `firebase`", text)
        self.assertIn("- **Auth Context: AuthContext** (`src/AuthContext.tsx:1`)", text)
        self.assertIn("- **Logout Action (cleans storage: True)** (`src/clean.ts:1`)", text)

    def test_empty_project(self):
        data = auth.extract(self.root, {})
        self.assertEqual((data["facts"], data["sources"]), ([], []))
        text = auth.render(data)
        self.assertIn("No explicit authentication libraries found", text)
        self.assertIn("No authentication provider calls or route guards detected", text)


if __name__ == "__main__":
    unittest.main()
