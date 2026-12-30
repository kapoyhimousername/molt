"""Start of Molt-device-test.exe."""
import sys

if sys.argv[1:2] == ["--mock-adb"]:
    from molt import mock_adb
    sys.exit(mock_adb.main(["mock_adb"] + sys.argv[2:]))
if sys.argv[1:2] == ["--simulated"]:  # the build server tries the program with a simulated tablet
    import tempfile

    from molt import engine, probe, selftest
    from molt.gui import demo
    selftest.MOCK[:] = [sys.executable, "--mock-adb"]
    path, data = probe.run(engine.Engine(lambda *_a: None, root=demo.workspace().root, watch=False), ask=lambda q: print(q) or True, folder=tempfile.mkdtemp())
    print(path)
    sys.exit(0 if path and all(s["ok"] for s in data["steps"]) else 1)

from molt.probe import main  # noqa: E402

sys.exit(main())
