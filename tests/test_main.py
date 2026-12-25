import unittest
from unittest.mock import Mock, call, patch

import main


class MainTests(unittest.TestCase):
    def setUp(self):
        self.stages = Mock()
        stages = {name: getattr(self.stages, name) for name in main.STAGES}
        self.enterContext(patch.object(main, "STAGES", stages))

    @patch.dict("os.environ", DEV="false")
    @patch("sys.argv", ["main.py"])
    def test_all_stages_in_order(self):
        main.main()
        self.assertEqual(self.stages.mock_calls, [
            call.search(), call.search().run(),
            call.compile(), call.compile().run(),
            call.cluster(), call.cluster().run(),
        ])

    @patch.dict("os.environ", DEV="true")
    @patch("sys.argv", ["main.py", "compile"])
    def test_only_selected_stage(self):
        main.main()
        self.assertEqual(self.stages.mock_calls, [call.compile(), call.compile().run()])

    @patch.dict("os.environ", DEV="true")
    def test_search_commands(self):
        with patch("sys.argv", ["main.py", "search"]):
            main.main()
        self.assertEqual(self.stages.mock_calls, [call.search(), call.search().run()])

        steps = {"metadata": Mock(), "fulltext": Mock()}
        with patch.object(main.Search, "steps", steps):
            for name in steps:
                with patch("sys.argv", ["main.py", name]):
                    main.main()
        for step in steps.values():
            step.return_value.run.assert_called_once_with()

    @patch.dict("os.environ", DEV="true")
    @patch("sys.argv", ["main.py"])
    def test_stage_required(self):
        with patch("sys.stderr"), self.assertRaises(SystemExit) as error:
            main.main()
        self.assertEqual(error.exception.code, 2)
