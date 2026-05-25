import importlib
import sys
import types
import unittest


def load_plugin_module():
    octoprint = types.ModuleType("octoprint")
    plugin = types.ModuleType("octoprint.plugin")
    util = types.ModuleType("octoprint.util")
    events = types.ModuleType("octoprint.events")

    class EventHandlerPlugin(object):
        pass

    class SettingsPlugin(object):
        pass

    class TemplatePlugin(object):
        pass

    class AssetPlugin(object):
        pass

    class StartupPlugin(object):
        pass

    plugin.EventHandlerPlugin = EventHandlerPlugin
    plugin.SettingsPlugin = SettingsPlugin
    plugin.TemplatePlugin = TemplatePlugin
    plugin.AssetPlugin = AssetPlugin
    plugin.StartupPlugin = StartupPlugin

    class RepeatedTimer(object):
        def __init__(self, interval, callback):
            self.interval = interval
            self.callback = callback
            self.started = False
            self.cancelled = False

        def start(self):
            self.started = True

        def cancel(self):
            self.cancelled = True

    util.RepeatedTimer = RepeatedTimer

    class Events(object):
        PRINT_STARTED = "PrintStarted"
        PRINT_DONE = "PrintDone"
        PRINT_FAILED = "PrintFailed"
        PRINT_CANCELLED = "PrintCancelled"
        CONNECTED = "Connected"
        PRINT_PAUSED = "PrintPaused"
        PRINT_RESUMED = "PrintResumed"

    events.Events = Events
    octoprint.plugin = plugin
    octoprint.util = util

    sys.modules["octoprint"] = octoprint
    sys.modules["octoprint.plugin"] = plugin
    sys.modules["octoprint.util"] = util
    sys.modules["octoprint.events"] = events
    sys.modules.pop("octoprint_detailedprogress", None)
    return importlib.import_module("octoprint_detailedprogress")


class FakeSettings(object):
    def __init__(self, values):
        self.values = values

    def get(self, path):
        return self.values[path[0]]

    def get_int(self, path):
        return int(self.get(path))


class FakePrinter(object):
    def __init__(self, current_data=None):
        self.sent_commands = []
        self.current_data = current_data

    def commands(self, command):
        self.sent_commands.append(command)

    def is_printing(self):
        return True

    def get_current_data(self):
        return self.current_data


class FakeLogger(object):
    def info(self, message):
        pass

    def debug(self, message):
        pass


class DetailedProgressTest(unittest.TestCase):
    def setUp(self):
        self.module = load_plugin_module()
        self.plugin = self.module.DetailedProgress()
        self.plugin._logger = FakeLogger()

    def attach_settings(self, **overrides):
        values = {
            "time_to_change": "10",
            "eta_strftime": "%H:%M",
            "etl_format": "{hours:02d}h{minutes:02d}m{seconds:02d}s",
            "print_done_message": "Print Done",
            "use_M73": True,
            "use_M73_R": False,
            "show_ip_at_startup": True,
            "all_messages": ["{completion:.2f}% complete"],
            "messages": ["{completion:.2f}% complete"],
        }
        values.update(overrides)
        self.plugin._settings = FakeSettings(values)
        return values

    def test_print_done_message_can_include_print_time(self):
        self.attach_settings(
            print_done_message="Print took {printTime}",
            use_M73=False,
        )
        printer = FakePrinter()
        self.plugin._printer = printer

        self.plugin.on_event(
            self.module.Events.PRINT_DONE,
            {"time": 3661.2},
        )

        self.assertEqual(printer.sent_commands, ["M117 Print took 01h01m01s"])

    def test_print_done_respects_disabled_m73_setting(self):
        self.attach_settings(use_M73=False)
        printer = FakePrinter()
        self.plugin._printer = printer

        self.plugin.on_event(self.module.Events.PRINT_DONE, {"time": 12})

        self.assertNotIn("M73 P100", printer.sent_commands)

    def test_print_done_sends_m73_when_enabled(self):
        self.attach_settings(use_M73=True)
        printer = FakePrinter()
        self.plugin._printer = printer

        self.plugin.on_event(self.module.Events.PRINT_DONE, {"time": 12})

        self.assertIn("M73 P100", printer.sent_commands)

    def test_do_work_uses_latest_message_settings(self):
        values = self.attach_settings(messages=["First {completion:.0f}%"])
        printer = FakePrinter(
            {
                "progress": {
                    "completion": 12.3,
                    "printTimeLeft": 60,
                    "filepos": 1,
                    "printTime": 120,
                    "printTimeLeftOrigin": "estimate",
                },
                "job": {"estimatedPrintTime": 180, "file": {"name": "cube.gcode"}},
            }
        )
        self.plugin._printer = printer
        values["messages"] = ["Second {completion:.0f}%"]

        self.plugin.do_work()

        self.assertIn("M117 Second 12%", printer.sent_commands)


if __name__ == "__main__":
    unittest.main()
