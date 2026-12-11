import os
import sys
import unittest
from unittest import mock

for _name in ("torch", "torch.profiler", "torch.nn", "transformers"):
    try:
        __import__(_name)
    except ImportError:
        sys.modules[_name] = mock.MagicMock()

from rocket.agents.planner import DEFAULT_TIMEOUT_S, Planner


class PlannerTimeoutTest(unittest.TestCase):
    def _planner(self, env=None, **kwargs):
        with mock.patch.dict(os.environ, env or {}, clear=False):
            if env is None:
                os.environ.pop("ROCKET_PLANNER_TIMEOUT", None)
            return Planner(**kwargs)

    def test_default_timeout(self):
        self.assertEqual(self._planner().timeout, DEFAULT_TIMEOUT_S)

    def test_env_timeout(self):
        self.assertEqual(self._planner({"ROCKET_PLANNER_TIMEOUT": "12.5"}).timeout, 12.5)

    def test_constructor_overrides_env(self):
        p = self._planner({"ROCKET_PLANNER_TIMEOUT": "5"}, timeout=9)
        self.assertEqual(p.timeout, 9)

    def test_invalid_env_values_raise(self):
        for bad in ("abc", "0", "-3"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self._planner({"ROCKET_PLANNER_TIMEOUT": bad})

    def test_client_receives_timeout(self):
        fake = mock.MagicMock()
        with mock.patch.dict(sys.modules, {"openai": fake}):
            self._planner(timeout=7)._client()
        kwargs = fake.OpenAI.call_args.kwargs
        self.assertEqual(kwargs["timeout"], 7)
        self.assertEqual(kwargs["max_retries"], 1)


if __name__ == "__main__":
    unittest.main()
