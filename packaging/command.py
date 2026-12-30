"""Start of molt-cli.exe: the command line, the self-test, and the simulated adb that the self-test needs."""
import sys

if sys.argv[1:2] == ["--mock-adb"]:
    from molt import mock_adb
    sys.exit(mock_adb.main(["mock_adb"] + sys.argv[2:]))
if sys.argv[1:2] == ["--self-test"]:
    from molt import selftest
    sys.exit(selftest.main())

from molt.core import main  # noqa: E402

sys.exit(main())
