# GeoNet video pitch and demonstration

Public repository: https://github.com/dylanacegit/geonet-devasc

Copy [VIDEO_DESCRIPTION.md](VIDEO_DESCRIPTION.md) into the video upload description.

## Before recording

Run `./scripts/setup.ps1`. For rehearsal, run `./scripts/start.ps1 -Demo` and open http://127.0.0.1:8080. The amber banner must remain visible when describing synthetic data. For live integration evidence, stop the server and run `./scripts/start.ps1` after completing [SETUP.md](SETUP.md). Do not switch modes halfway through an explanation without saying so.

## Suggested 6–8 minute sequence

| Segment | Show | Explain |
|---|---|---|
| 0:00–0:45 Problem and objective | Dashboard and project title | Public-IP information, approximate map, read-only lab device inspection and user-triggered notifications in one Python dashboard. |
| 0:45–1:30 Architecture | docs/ARCHITECTURE.md | HTTPS/JSON for ipapi.co and Webex; NETCONF/YANG for authorized lab information; no topology discovery or configuration writes. |
| 1:30–2:30 Lookup | IPv4 `8.8.8.8`, IPv6 `2606:4700:4700::1111` | Show results, source and approximate map. Identify rehearsal data if using demo mode. Download JSON to show mode/version/source metadata. |
| 2:30–3:00 Error handling | `192.168.1.1`, malformed input; demo `8.8.4.4` | Invalid/private addresses are rejected; stale results are cleared; missing coordinates do not produce a marker. |
| 3:00–4:00 NETCONF and Webex | Interface table and summary | In live mode, show the actual authorized retrieval and Webex message. In demo mode, say “sample XML” and “preview only”; this does not prove the external integrations. |
| 4:00–5:30 Version control | GitHub commits, merged PRs, tags and comparison | Show the real development milestones described below, test checks and merge commits. |
| 5:30–6:30 Testing and Jenkins | Actions test jobs and Jenkins build #1 | Python unit/route tests and browser tests are separate. Show Jenkins build #1 with its tested commit and 56-test report; identify later runs separately. Explain that CI tests rather than deploys. |
| 6:30–7:30 Reflection | Backlog and limitations | Account setup, sandbox availability, API limits and incomplete evidence. Describe assigned roles and recorded development milestones. |

## Actual version history

| Version | Milestone | Evidence |
|---|---|---|
| v0.1.0 | Initial dashboard and integrations | Snapshot branch `milestone/v0.1.0`, baseline `7e71acc`; 32 tests passed on Python 3.12 and 3.14. Snapshot labeled retrospectively. |
| v0.2.0 | Readiness and setup | Snapshot branch `milestone/v0.2.0`, development branch `feature/readiness-and-setup`, [PR #1](https://github.com/dylanacegit/geonet-devasc/pull/1), merge `2e7b86c`; 39 tests passed in its PR checks. |
| v0.3.0 | Rehearsal mode, exports and browser verification | Branch `feature/presentation-demo`, merged PR #2. |
| v0.3.1 | NETCONF filter namespace correction | PR #5; 57 Python tests including the serializer regression. |
| v0.3.2 | Submission documentation and source cleanup | README, video description, and updated validation records. |

Open [pull requests](https://github.com/dylanacegit/geonet-devasc/pulls?q=is%3Apr), [releases](https://github.com/dylanacegit/geonet-devasc/releases) and [Actions](https://github.com/dylanacegit/geonet-devasc/actions). The release workflow tags the current main version only after required checks pass. GitHub rejected historical tagging with its workflow token, so v0.1.0 and v0.2.0 are retained as named snapshot branches. Do not develop on those snapshots. Tags are immutable; subsequent corrections require a new version. These are academic prereleases, not enterprise production releases.

## Commands to show the graph and differences

On a normal Git-authenticated checkout with internet access:

```powershell
git fetch origin --tags
git log --graph --decorate --oneline --all
git diff origin/milestone/v0.1.0..origin/milestone/v0.2.0 --stat
git diff origin/milestone/v0.2.0..v0.3.0 --stat
git show v0.3.0:VERSION
```

To demonstrate an older version without overwriting your current checkout or `.env`, open it in a separate worktree:

```powershell
git worktree add --detach ../geonet-v0.1.0 origin/milestone/v0.1.0
```

The original version has no setup helper: use its README commands in that separate directory. Stop the current server before starting another on port 8080. Never change a release tag to point to different code.

## Future team workflow

1. Pull current `main`, create `feature/<short-description>`, and implement one backlog item.
2. Commit meaningful changes and push the branch. Open a PR explaining the problem, change and verification.
3. Have an actual teammate inspect the diff and record their review. Resolve conflicts and rerun checks before merging. Record reviewer feedback in the pull request.
4. Use a merge commit to retain the visible branch history. Update VERSION and CHANGELOG when making the next release.

Use the repository history and test reports to support the development walkthrough.
