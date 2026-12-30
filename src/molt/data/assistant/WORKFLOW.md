# Workflow contract, plan.json, review page mapping, state and drift

## 1. The toolkit (molt-cli.py, Python 3, standard library only)
Commands the user runs, always as `py -3 molt-cli.py <command>`:

| Command | Changes the device? | What it does |
|---|---|---|
| `init` / `doctor` | no | checks Python, adb, rules; doctor also checks the device (managed?, app-ops readable?, Play Store, Shizuku, chain3) |
| `snapshot --profile A|B` | no | refreshes the UAD-ng list (earlier copy kept); reads the device; writes `devices\<id>\runs\<run_id>\review_bundle\` (files 00..08 and 13 on a first run; 09..11 in addition on re-runs) |
| `inspect --packages a,b` | no | uid, shared user, path, flags, enabled/suspended state, notification permission, launcher activity, UAD-ng entry, its manifest queries (`queriesPackages=` / `queriesIntents=` lines of `dumpsys package <pkg>`), lines of `dumpsys package queries` that mention it, granted permissions. Writes 12_inspect_*.md into the upload folder |
| `save-plan --clipboard` or `--file plan.json` | no | validates the plan against the snapshot and the local denylist; saves plan.json or writes plan_errors.txt |
| `apply` | no (dry run) | shows exactly what would happen |
| `apply --execute` | YES | applies the plan: undo line first, then the change, then read-back, then removal_log.csv; refusal ladder; app stores muted automatically when removal is refused |
| `finish [--health-minutes 10]` | restart once | reboot, wait for boot, re-apply once any uninstall/disable/suspend the system undid at boot (already approved), wait until 3 minutes after boot, after-measurements, crash buffer, optional CPU/heat watch, optional bg-dexopt, report.md, desired_state.json, run_history.json, ROLLBACK_ALL.bat, review_bundle_after\ |
| `reconcile` / `reconcile --execute` | dry / YES | drift check, then re-applies only REGRESSED items |
| `set-keep --package x` | no | never touch x again on this device |
| `restore --package x [--keep]`, `restore --setting key` | YES | runs every recorded undo line for x (newest first); a failed line stops the state change |
| `owners` | no | names the device owner and profile owners, and says whether Molt can work here |
| `adb-setup` | no | downloads and checks Google's Platform-Tools |
| `status`, `selftest` | no | list runs; full simulated test |

Local hard rules the toolkit enforces (a plan breaking them is rejected or the item is BLOCKED): package must be on the device; `the shipped protect_rules.json plus config\protect_user.json` (exact names, prefixes, name-part tokens, roles from the snapshot, per-device protected_overrides); Expert never uninstalled; restrict_overlay only for A3 and never for caller-ID apps; disable_only and never_suspend lists; UAD-ng dependency rule in both directions on the approved set; settings allowlist; network_block only in profile B; plan must match the snapshot (run_id, snapshot_sha256, device_id, profile); exactly one device connected; model checked before rollback files run.

## 2. plan.json schema (molt-plan/1)
```json
{
  "plan_schema": "molt-plan/1",
  "device_id": "<from 00_README_FIRST.md>",
  "run_id": "<from 00_README_FIRST.md>",
  "snapshot_sha256": "<from 00_README_FIRST.md>",
  "network_profile": "A",
  "if_refused": "restrict",
  "approval_text": "Remove: A1-A4, R1-R9 | Restrict: C1-C3 | Settings: S1 | If refused: restrict",
  "items": [
    {"id": "A1", "package": "com.vivo.magazine", "action": "disable", "group": "A1", "name": "Lock-screen poster", "evidence": "PROVEN-CN (upstream OriginOS 6 test; TC)", "reason": "lock-screen ads feed", "network_block": false}
  ],
  "settings": [{"id": "S1", "namespace": "global", "key": "wifi_scan_always_enabled", "value": "0"}],
  "optimize": {"bg_dexopt": false}
}
```
- `action`: uninstall | disable | suspend | mute | restrict_overlay | bg_restrict | keep.
- `group`: A1 (lock-screen feeds), A2 (ad services), A3 (display-over-apps pop-ups: only `restrict_overlay`), A4 (non-Google app stores), R (Recommended), V (Advanced), E (Expert: disable/suspend/bg_restrict only), C (keep but stop in background: `bg_restrict`), X (extra round).
- `if_refused`: strongest (the strongest change that the ROM accepts: off, then suspended with a limit, then limited. Both apps use it), restrict (background-restrict anything that refuses removal/disable), disable (try disable first, then restrict), suspend (restrict, and if app-ops are refused, suspend), leave (log only), ask (log only; list them so the user can approve a follow-up round). App stores (A4) are always muted when removal is refused.
- `network_block: true` only when profile is B and packages.csv says chain3_blockable = yes. The toolkit adds it to shizuwall_targets.txt only if the app is still runnable after the pass.
- Settings allowlist: global wifi_scan_always_enabled 0; global ble_scan_always_enabled 0; secure switch_quick_app_service 0 (vivo).
- `optimize.bg_dexopt: true` runs `cmd package bg-dexopt-job` after the restart (5-20 min, phone warm). Launch-time benchmarks are not run by the toolkit; say so.
- Approval mapping: every id in the user's code -> one item with the proposed action from your review. The review page's "Restrict" section uses ids C1..Cn (not v2's B ids). Settings S1.., Optimize O1 (-> optimize.bg_dexopt). "If refused: restrict|ask|leave" -> if_refused; if the user types "if refused: disable" or "suspend", use that.

## 3. Snapshot bundle files
00_README_FIRST.md (ids, hashes, platform notes, schema); 01_device_summary.json (props summary, counts, protected_roles, measurements, platform_notes, google_play_installed); 02_packages.csv (package, state, downloaded_type, system, path, uid, shared_user, chain3_blockable, local_protect, uad_list, uad_removal, uad_description, uad_needed_by, uad_dependencies, pss_before_mb, bucket_before, run_any_bg_before); 03_appops_display_over_apps.txt; 04_top_before.txt; 05_thermal_before.txt; 06_PLANNER_PROMPT.md; 07_KNOWLEDGE_PACKAGES.md; 08_WORKFLOW.md; 13_KNOWLEDGE_NETWORK.md; re-runs also 09_drift_report.md, 10_desired_state.json, 11_run_history.json; optional 12_inspect_*.md.
- downloaded_type = yes means † (uninstall deletes it completely; only an app store reinstalls it). It includes /system/custom/app on vivo.
- state: enabled / disabled (already off before the session) / removed_for_user0 (already removed).

## 4. Review page: filling the v2 template DATA object
Use the REVIEW PAGE TEMPLATE from 06_PLANNER_PROMPT.md unchanged except the DATA object:
- `title`: "Review: <device label>"; `phone`: "<label>, <skin>, Android <n> (SDK <n>), network profile <A|B>".
- sections in order: remove (code "Remove", refusePolicy true), restrict (code "Restrict"), settings (code "Settings"), optimize (code "Optimize"), manual (no code).
- groups inside remove: "Lock-screen feeds (A1)", "Ads and promo installers (A2)", "Pop-ups over other apps (A3)", "App stores (A4)", "Recommended", "Advanced", "Expert (disable / suspend / restrict only)", "Apps you may use". A3 items go in remove with their A ids.
- item fields: `id`; `name`; `summary` (<= 12 words); `does`; `lose`; `affects` (side effects incl. heat/battery); `pkg` = the package name; `risk` = safe | use | data (data for every † app); `refuse` = true when this ROM usually refuses (KNOWLEDGE_PACKAGES section 1); `level` = 1 for Group A items, 2 for Recommended items that are safe, 0 for everything else (Advanced, Expert, Apps you may use, Restrict, Settings, Optimize unless you are confident); `action` = a short string shown under the summary, ALWAYS in this form: "<action> · Evidence: <PROVEN-CN|PROVEN-GLOBAL|UNVERIFIED> · Heat risk: <low|medium|high>" (example "disable · Evidence: PROVEN-CN · Heat risk: low"). Put already-done items in the section's `done` list.
- manual section: the "Do it yourself" switches from KNOWLEDGE_PACKAGES section 6 for this ROM, plus the optional Private DNS item (`13_KNOWLEDGE_NETWORK.md` section 2), each `{id: "M1", name, path}`.
- The page's Copy button produces e.g. `Remove: A1-A4, R1-R9 | Restrict: C1-C3 | Settings: S1 | Optimize: O1 | If refused: restrict`.
- When the page cannot reach the clipboard, the user selects the code line at the bottom and copies it by hand.

## 5. desired_state.json (per device, written by `finish`)
`schema`, `device_id`, `model`, `label`, `skin`, `sdk`, `last_verified_os_build`, `network_profile`, `if_refused`, `updated_at`, `last_run_id`, `protected_overrides` (set-keep), `packages` {pkg: {desired_action (what was really achieved: uninstall/disable/suspend/mute/bg_restrict/restrict_overlay/keep), requested_action, id, group, name, evidence, approved_on, run_id, downloaded_type, network_block, prior (recorded modes), notes}}, `refused` {pkg: why}, `settings` {key: {namespace, value, prior}}, `network_targets` []. known_packages.txt next to it lists every package seen after the last run (used for NEW_SINCE_LAST_RUN).

## 6. Drift classes (reconcile and re-run snapshots)
- REGRESSED: an approved state was undone (uninstalled app installed again; disabled app enabled; suspension reset; an app-op that was really set is back to allow; notification permission granted again; overlay allowed again) or an approved setting changed. Only the parts that were really achieved are checked (desired_state `achieved`), so ROMs that refuse app-op writes do not show permanent drift. A standby bucket lifted because the user opened the app is reported as a note, not as drift.
- ROLLED_BACK_BY_USER: the rollback of any run that holds undo lines for the entry was run (it leaves ROLLED_BACK.txt or ROLLED_BACK_PARTLY.txt in the run folder); never re-applied automatically. `restore` without `--keep` also removes the package from the approved state.
- NEW_SINCE_LAST_RUN: installed now, not in known_packages.txt, not in desired_state. Never auto-applied; needs a review.
- REMOVED_BY_OTA: an approved package no longer exists on the device. Nothing to do.
- COMPLIANT: as approved.
- OS change: MINOR_UPDATE (build changed) or MAJOR_UPGRADE (SDK changed or the skin's major version changed). After MAJOR_UPGRADE `reconcile --execute` refuses to run; take a new snapshot and plan again.
- Profile B: live chain3 state of each ShizuWall target (blocked / NOT blocked). reconcile never prints COMPLIANT while a target is NOT blocked.

## 7. Run history
run_history.json appends per finished run: run_id, mode (initial / rerun / reconcile), profile, os_build, sdk, skin, planner prompt and UAD-ng sha256, item counts by result, run folder, tool version. Every run folder keeps snapshot\, plan.json, results.json, removal_log.csv, rollback.bat, rollback.sh, rollback.json, after\, report.md.

## 8. When something goes wrong
- Plan rejected: read plan_errors.txt; fix only those items.
- A feature broke after finish: `restore --package <pkg> --keep` for the suspect (newest group first), then `adb reboot`; or run the run folder's rollback.bat (whole run) / devices\<id>\ROLLBACK_ALL.bat (every run, newest first).
- Boot problems: if `adb devices` still lists the phone (even on the logo), run rollback.bat, then `adb reboot`. If ADB cannot reach it, a factory reset from recovery restores all system apps (data is lost).
