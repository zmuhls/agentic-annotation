"""Keep the README's walkthrough of one poll in step with scripts/poll.py.

The table under "One poll, in order" names the functions a poll runs and the
heartbeat status each stopping point records. Adopters read it to find their
way around poll.py and to decode what doctor.py prints, so a renamed function
or a new status should fail here rather than leave the table quietly wrong.
"""

import ast
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import poll  # noqa: E402

BACKTICKED = re.compile(r"`([^`]+)`")


def walkthrough():
    """The README section, from its heading to the next `## ` heading."""
    readme = (REPO / "README.md").read_text()
    return readme.split("### One poll, in order", 1)[1].split("\n## ", 1)[0]


def table_rows(section):
    """The cells of each body row: (step, functions, status)."""
    rows = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in section.splitlines()
        if line.startswith("|")
    ]
    return rows[2:]  # past the header and its |---| rule


def heartbeat_statuses():
    """Every status poll.py can stamp into data/health.json.

    Most are string literals handed to record_health. A CLI that cannot answer
    reports the `status` of the error raised, so those come from the classes.
    """
    tree = ast.parse((REPO / "scripts" / "poll.py").read_text())
    literal = {
        node.args[0].value
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and getattr(node.func, "id", "") == "record_health"
        and node.args
        and isinstance(node.args[0], ast.Constant)
    }
    raised = {cls.status for cls in poll.ClaudeUnavailableError.__subclasses__()}
    return literal | raised


class TestOnePollInOrder:
    def test_the_code_stamps_the_statuses_the_test_expects_to_find(self):
        # a guard on heartbeat_statuses itself: an empty set would pass the rest
        assert heartbeat_statuses() >= {"ok", "token", "budget", "auth", "no-cli"}

    def test_every_function_the_table_names_is_in_poll(self):
        named = [
            name for _, funcs, _ in table_rows(walkthrough()) for name in BACKTICKED.findall(funcs)
        ]
        assert named, "the walkthrough table has no function column"
        missing = [name for name in named if not callable(getattr(poll, name, None))]
        assert missing == []

    def test_every_heartbeat_status_is_in_the_walkthrough(self):
        documented = set(BACKTICKED.findall(walkthrough()))
        assert heartbeat_statuses() - documented == set()

    def test_the_table_names_no_status_the_code_never_stamps(self):
        listed = {
            name
            for _, _, status in table_rows(walkthrough())
            for name in BACKTICKED.findall(status)
        }
        assert listed - heartbeat_statuses() == set()
