CN-ROM Safe Debloat & Drift Auditor - toolkit folder

Extract this folder so that this file is at C:\AndroidDebloat\README_FIRST.txt
Then follow the main manual: CN_ROM_DEBLOAT_MANUAL.md (or the PDF copy).
Network profile B, Claude Desktop and profile switching are in the secondary manual:
CN_ROM_DEBLOAT_MANUAL_SECONDARY.md (or its PDF copy).

tool\cndebloat.py      the executor (Python 3, standard library only)
tool\selftest.py       full simulated test: py -3 tool\cndebloat.py selftest
tool\mock_adb.py       the simulated device used only by the self-test
config\protect_rules.json   the local hard denylist (edit only to ALLOW a package on purpose)
claude_project\        files for the Claude Project (instructions, knowledge files, prompts)
Doctor.bat / SelfTest.bat / Reconcile_Check.bat   double-click shortcuts (read-only)
