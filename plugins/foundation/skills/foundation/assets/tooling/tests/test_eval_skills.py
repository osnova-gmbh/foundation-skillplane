import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval_skills  # noqa: E402


def assistant_event(*blocks: dict) -> dict:
    return {"type": "assistant", "message": {"role": "assistant", "content": list(blocks)}}


def text(value: str) -> dict:
    return {"type": "text", "text": value}


def skill_use(**inputs) -> dict:
    return {"type": "tool_use", "id": "toolu_1", "name": "Skill", "input": inputs}


def result_event(is_error: bool = False, subtype: str = "success") -> dict:
    return {"type": "result", "subtype": subtype, "is_error": is_error, "result": "done"}


def stream(*events: dict) -> str:
    return "\n".join(json.dumps(event) for event in events) + "\n"


class FallbackYamlTests(unittest.TestCase):
    def test_quoted_strings_are_strings(self):
        data = eval_skills.parse_yaml_simple(
            'triggers:\n  - "review this PR"\n  - \'second\'\ndistractors:\n  - plain text\n'
        )
        self.assertEqual(data["triggers"], ["review this PR", "second"])
        self.assertEqual(data["distractors"], ["plain text"])

    def test_bare_scalars_keep_yaml_types(self):
        data = eval_skills.parse_yaml_simple(
            "triggers:\n  - null\n  - false\n  - 42\n  - ~\ndistractors:\n  - ok\n"
        )
        self.assertEqual(data["triggers"], [None, False, 42, None])
        errors = eval_skills.validate_eval_data(data, "alpha")
        self.assertEqual(len(errors), 1)
        self.assertIn("non-empty strings", errors[0])

    def test_validation_requires_both_lists(self):
        self.assertEqual(
            eval_skills.validate_eval_data({"triggers": ["a"]}, "alpha"),
            ["alpha: distractors must be a non-empty list"],
        )
        self.assertEqual(
            eval_skills.validate_eval_data(["not", "a", "mapping"], "alpha"),
            ["alpha: evals.yaml must contain a mapping"],
        )


class SkillInvocationDetectionTests(unittest.TestCase):
    def test_text_mentioning_the_skill_is_not_an_invocation(self):
        events = [
            assistant_event(text("I did not load assess-repo for this request.")),
            result_event(),
        ]
        self.assertFalse(eval_skills.skill_invoked(events, "assess-repo"))

    def test_skill_tool_use_by_bare_name(self):
        events = [assistant_event(skill_use(skill="assess-repo")), result_event()]
        self.assertTrue(eval_skills.skill_invoked(events, "assess-repo"))

    def test_skill_tool_use_by_namespaced_or_slash_name(self):
        for value in ("example:assess-repo", "/assess-repo", "/example:assess-repo run"):
            events = [assistant_event(skill_use(command=value)), result_event()]
            self.assertTrue(eval_skills.skill_invoked(events, "assess-repo"), value)

    def test_other_skill_or_other_tool_does_not_count(self):
        events = [
            assistant_event(skill_use(skill="assess-sprint")),
            assistant_event({"type": "tool_use", "name": "Read", "input": {"file_path": "assess-repo"}}),
            result_event(),
        ]
        self.assertFalse(eval_skills.skill_invoked(events, "assess-repo"))

    def test_prefix_names_do_not_match(self):
        events = [assistant_event(skill_use(skill="assess-repo-extended")), result_event()]
        self.assertFalse(eval_skills.skill_invoked(events, "assess-repo"))


class RunClassificationTests(unittest.TestCase):
    def test_successful_run(self):
        run = eval_skills.classify_run(stream(result_event()), 0)
        self.assertTrue(run.ok)
        self.assertEqual(len(run.events), 1)

    def test_nonzero_exit_is_an_error(self):
        run = eval_skills.classify_run(stream(result_event()), 1)
        self.assertFalse(run.ok)
        self.assertIn("status 1", run.error)

    def test_error_result_is_an_error_even_with_zero_exit(self):
        not_logged_in = stream(
            {"type": "system", "subtype": "init"},
            assistant_event(text("Not logged in · Please run /login")),
            {"type": "result", "subtype": "success", "is_error": True, "result": "Not logged in"},
        )
        run = eval_skills.classify_run(not_logged_in, 0)
        self.assertFalse(run.ok)
        self.assertIn("Not logged in", run.error)

    def test_empty_or_garbage_output_is_an_error(self):
        self.assertFalse(eval_skills.classify_run("", 0).ok)
        self.assertFalse(eval_skills.classify_run("plain text, no json\n", 0).ok)

    def test_non_success_subtype_is_an_error(self):
        run = eval_skills.classify_run(
            stream(result_event(subtype="error_max_turns")), 0
        )
        self.assertFalse(run.ok)


class RunCommandTests(unittest.TestCase):
    def test_routing_runs_expose_only_the_skill_tool(self):
        from unittest.mock import patch
        import subprocess

        completed = subprocess.CompletedProcess([], 0, stdout="", stderr="")
        with patch.object(eval_skills.subprocess, "run", return_value=completed) as run:
            eval_skills.run_claude("query", Path("."))
        command = run.call_args.args[0]
        self.assertEqual(command[command.index("--tools") + 1], "Skill")


class MainTests(unittest.TestCase):
    def test_usage_errors(self):
        self.assertEqual(eval_skills.main([]), 2)
        self.assertEqual(eval_skills.main(["/definitely/not/a/dir"]), 2)


if __name__ == "__main__":
    unittest.main()
