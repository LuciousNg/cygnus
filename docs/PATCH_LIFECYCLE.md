# Patch lifecycle and candidate identity

This document records the accepted M0 patch lifecycle. M3 converts a model-proposed unified diff into a checked candidate and validates a read-only snapshot of its result tree. If validation, cleanup and durable storage succeed, M4 can preview the exact candidate and, after approval, reconstruct the same tree for publication. [ADR 0004](adr/0004-disposable-sandbox.md) and [ADR 0003](adr/0003-human-approved-pr.md) govern execution and publication.

## State transitions

```mermaid
stateDiagram-v2
    [*] --> Proposed
    Proposed --> Preflight
    Preflight --> ApplyAndVerify: Checks passed
    ApplyAndVerify --> Frozen: Actual changes match
    Frozen --> Validating: Snapshot and plan verified
    Preflight --> Stopped: Refused
    ApplyAndVerify --> Cleanup: Rejected
    Frozen --> Cleanup: Handoff refused
    Validating --> Cleanup: Any outcome
    Cleanup --> Proposed: Eligible check failure and budget remains
    Cleanup --> Stopped: Cleanup uncertain or terminal outcome
    Cleanup --> PersistResult: Passed and cleanup confirmed
    PersistResult --> Stopped: Storage or integrity failure
    PersistResult --> ReadyForReview: Durable candidate and result
    ReadyForReview --> [*]: M4 handoff
    Stopped --> [*]
```

| State | Input and output | Owner | Stop condition |
|---|---|---|---|
| Proposed | Verified repository/CI attempt, patch base, diagnosis and a bounded model response → a transient proposed diff. | `providers` translates the response. `application` binds identity. `core/patch` and `security` check the payload before admission. | Missing or invalid diff, mismatched identity, size limit or screening failure. |
| Preflight | Exact diff bytes, verified base, resolved policy and plan → checked bytes and declared path/change manifest. | `core/patch` decides scope. `integrations/git` inspects the verified base tree. `security` screens the exact diff. | Unsupported syntax, unsafe paths or types, excluded change, limit exceeded, uncertain base or unavailable authorized plan. |
| Apply and verify | Checked bytes and fresh isolated workspace/index at the verified base → actual manifest and full Git result tree. | `integrations/git` checks and applies the diff, then measures tree and workspace state. `core/patch` checks agreement. | Failed applicability or apply, extra or missing changes, unexpected file contents, types or modes, or ambiguous tree. Dispose of any allocated workspace. |
| Frozen | Checked bytes, verified base, actual manifest and result tree → immutable candidate identity and matching read-only validation snapshot. | `application` freezes the candidate. `security` screens the snapshot. `sandbox` verifies the staged snapshot and plan before execution. | Snapshot fails screening, cannot be verified against the tree, or the approved sandbox controls cannot be established. |
| Validating | Matching snapshot and immutable authorized plan → check outcomes and screened feedback. | `sandbox` runs and observes checks. `core/validation` classifies the outcome. | Stop checks on timeout, loss of confinement or source integrity, resource exhaustion, cancellation, unsafe output, or untrustworthy result. A normal completed nonzero exit can qualify for repair retry. |
| Cleanup | Attempt outcome and run-owned resources → verified attempt cleanup and, at run end, VM disposal confirmation from outside the guest. | `sandbox` cleans attempt resources. `application` captures the trusted VM disposal confirmation. | Uncertain cleanup blocks retry and publication. Apply the quarantine and disposal policy. Resources allocated before execution also require cleanup. |
| Persist result | Passing checks, retained exact candidate, matching validation binding, confirmed cleanup and VM disposal → durable eligible record and verified artifact reference. | `application` coordinates the handoff. `storage` persists safe metadata and the reference to the screened artifact. | Missing, mismatched, incomplete or unverifiable artifact/result, or inability to commit the eligible record durably. |
| Ready for review | Eligible record and exact artifact → M4 review input. | `application` provides M4 with the candidate and validation binding. | A failed identity or eligibility check blocks the preview or subsequent publication. |

The first repair attempt starts from the verified base. Start another only after an ordinary completed check has a nonzero exit, usable screened evidence is available, attempt cleanup is confirmed, and repair budget remains. The next proposal is a full diff against the **same verified base** in a fresh workspace and container. Never layer it on the earlier candidate or adopt files from the previous validation workspace. Consume `agent.max_retries` only for additional repair attempts. Transport retries use their own budget. Policy rejection, integrity drift, insufficient evidence, runtime loss, cancellation, and uncertain cleanup stop the repair loop.

The VM belongs to the run, so a permitted retry requires attempt cleanup and does not require VM disposal between attempts. Dispose of the VM at run end under ADR 0004. A passing check outcome is provisional until cleanup, VM disposal and durable handoff succeed.

## Candidate identity and validation binding

Use a versioned, immutable candidate record and compare its typed fields individually. A local record ID is a lookup key. The content identity is the tuple of repository and pinned CI attempt, Git object format, full base commit ID, exact diff digest and length, actual change manifest, full result tree ID and patch-policy revision.

| Field | Representation and timing |
|---|---|
| Repository, run and base SHA | Verified repository ID, workflow run ID, attempt number and full Git base commit ID, qualified by repository object format. Pin before patch generation. The M4 path requires this base to equal the pinned CI head SHA. |
| Exact diff bytes and digest | Strict UTF-8 without BOM for the decoded unified-diff field. Encode the decoded text once. Compute SHA-256 over that exact byte sequence, including headers, whitespace, line endings and final newline if present. Record the byte length. Exclude the JSON envelope, renderer formatting and terminal escaping. Compute the digest after screening and preflight, before apply. |
| Change manifest | Sort by exact repository-relative path bytes after resolving supported patch syntax. Record change kind (`add`, `modify`, `delete`), old and new paths, and the old/new Git modes and blob IDs where present. An absent side is explicit. Keep paths and content representations byte-exact. Compare the declared path/kind projection to actual changes, then include the full actual manifest in the frozen record. |
| Result tree | Full Git tree object ID of the verified post-image index, using the repository's object format. Confirm the materialized snapshot has the same paths, types, relevant modes and file bytes. A tree written from an index describes that index, so verify workspace parity separately. [Git write-tree](https://git-scm.com/docs/git-write-tree) |
| Patch policy | Resolved policy revision covering scope, excluded paths, file types, limits and the apply/identity contract. Record the effective revision used in preflight and snapshot verification. |
| Validation plan | Immutable identified plan with authorized ordered argv, working directory, allowed non-secret environment, image digest, runtime/profile revision and effective limits. Store an approved plan reference and compare effective settings. Use the [data policy](DATA_HANDLING.md#data-lifetime) for what may be persisted or displayed. |
| Validation result | Durable result ID bound to the frozen candidate and exact plan, screened per-check outcomes, structure and source-integrity observations, cleanup status, and VM disposal confirmation. A result can be associated only with the inputs used for those checks. |
| Publication commit | Created in M4 after approval. Record its full commit ID, its single parent (the verified patch base) and its tree (the validated result tree). M4 records this as the repair-head SHA. Commit metadata is outside the candidate diff and tree identity. [Git commit-tree](https://git-scm.com/docs/git-commit-tree) |

Freeze candidate identity after applying and verifying the post-image, before mounting the snapshot for validation. Preserve the exact checked diff bytes from preflight onward. Transport decoding is the only representation conversion in this proposal. Never trim, normalize newlines or Unicode, fix whitespace, add headers, or regenerate a patch from the tree along the apply, validation or publication path. If the input needs normalization or is edited, treat the output as a new proposal and repeat screening, preflight, apply and validation. Equal result trees do not make different diff bytes interchangeable for approval.

The eligible record combines the frozen candidate identity with the exact plan and durable passing result. Changes to the base, diff, actual manifest, tree, applicable policy or effective plan invalidate the existing validation binding. A superseding CI attempt also requires fresh eligibility and validation under the GitHub policy. A changed approval input requires new approval. A different result ID cannot be silently substituted. An unavailable or corrupted record or artifact blocks publication. If the exact previously validated evidence cannot be recovered and verified, obtain a fresh candidate and result through M3.

## Checks before and after apply

1. **Before materializing.** Check the pinned repository, CI attempt and base. Bound the raw diff, file count, hunk and changed-line counts and resulting snapshot size. Parse only supported unified diffs for additions, edits and deletions of ordinary text files inside the approved scope. Refuse empty, ambiguous or malformed patches, binary data, renames/copies, mode changes, symlinks, special files, submodules and changes to protected workflow or Cygnus policy paths. Screen the whole diff, including path headers, removed lines and context, before applying or writing an artifact.
2. **In the fresh workspace before apply.** Verify an isolated index and workspace exactly at the full base commit. Resolve both old and new paths against that root, including existing ancestors and the parent of newly added paths. Reject absolute paths, traversal, aliases or case/normalization collisions, symlink traversal and file/directory conflicts. Permit the unified-diff absent-side marker only for an unambiguous add or delete. Check existing base-entry type and mode, expected absence for additions, and actual-path containment. Recheck the verified byte sequence and run Git's applicability check against the same base and index used for apply.
3. **Apply all or reject.** Use the isolated index and workspace. Disallow partial application, three-way fallback, whitespace fixing and unsafe path options. Neutralize repository-controlled hooks, filters and byte conversions. If the tool or host cannot preserve and verify exact bytes and paths, stop before executing repository code. [Git apply semantics](https://git-scm.com/docs/git-apply)
4. **After apply.** Derive the actual manifest by comparing base and resulting index trees. Require exact agreement with declared path/kind changes, permitted file modes and types, and resolved limits. Verify the workspace inventory against the post-image, including ignored and untracked entries, so extras or conversions cannot alter what runs. Refuse a no-op, unexpected additions/deletions, entries outside scope or bytes that differ from the candidate tree.
5. **Before validation.** Stage the full authorized post-image without Git metadata and verify the staged snapshot against the tree. Screen the snapshot and verify read-only mounting and the effective plan under ADR 0004. Stop before running checks on any gap. During checks only the bounded scratch areas may change. Verify source integrity again at the trusted boundary after checks. A detected write to the source or an identity drift invalidates the outcome even with exit zero. Scratch outputs are discarded with attempt cleanup and cannot become patch content.

## M3 handoff and M4 reconstruction

1. **Complete M3.** Require all checks to pass for the frozen tree under the exact plan, confirmed attempt cleanup and external VM disposal, and an intact, screened artifact. Persist the exact diff in an access-restricted local artifact and store only the allowed metadata and reference in SQLite. Make the eligibility record visible only after the durable artifact and matching result have been verified. An interrupted or partial store can leave a report, but it cannot produce an eligible handoff. [Storage and screening policy](DATA_HANDLING.md)
2. **Before approval in M4.** Reload and verify the exact diff bytes, identity tuple, eligible result, plan reference, current policy and existing GitHub gates. Present the complete screened diff from the retained artifact with the base, changed paths, digest and validation summary. A safe renderer may escape control characters while preserving a complete review view. If the exact candidate cannot be shown safely, block approval. No scoped commit or write credential is needed for this step. [Publication approval](GITHUB_INTEGRATION.md#publication-approval)
3. **After approval in M4.** Reverify and reapply the approved bytes to a fresh isolated base using the same contract. Compare the full actual manifest and actual tree ID with the candidate bound to the M3 result. Stage only those scoped changes, then create the scoped commit with that tree and the verified base as its only parent. Verify the created commit's parent, tree and scoped change manifest before recording its SHA. A mismatch stops publication before the first remote write. Recheck the binding at the existing write gates and use only the verified commit. Resume reconciles the same recorded commit and uses the existing confirmation rules. [Publication sequence](GITHUB_INTEGRATION.md#publication-sequence)

## M3 and M4 acceptance cases

Future tests use synthetic fixtures. These cases specify expected behavior.

| Milestone | Case | Expected result |
|---|---|---|
| M3 | Valid text-file add, edit and delete with passing checks | Full manifest and tree match the verified snapshot. The matching artifact/result becomes eligible only after cleanup, VM disposal and durable persistence. |
| M3 | Diff exceeds limits or names a prohibited path in either side, a symlink ancestor or an unsupported change type | Reject before application and run no validation. Preserve the caller's index and working tree. |
| M3 | Actual manifest differs from declared operations, or the workspace has an unexpected tracked, ignored or untracked entry | Reject after apply and before validation. Clean up the allocated workspace. |
| M3 | Candidate or resulting snapshot fails sensitive-data screening | Block use and review of the affected bytes. Record a safe outcome and perform any required cleanup. |
| M3 | A check attempts to write to the read-only source, or source bytes change during checks | The source write is denied. Any observed source mutation or lost read-only guarantee prevents a passing result. Legitimate bounded scratch writes are discarded and never enter the patch or commit. |
| M3 | Normal nonzero check with screened evidence and budget, versus timeout or terminal policy rejection | Only the first case, with confirmed attempt cleanup, may generate a fresh full diff against the verified base. No attempt reuses mutated files. |
| M3 | Checks pass but cleanup, VM disposal or durable recording cannot be confirmed | No eligible handoff. Report the safe failure and follow sandbox containment policy where applicable. |
| M4 | Retained diff changed after validation, including newline-only changes with the same eventual tree | Digest or byte length fails verification. Block the approval preview and publication. Edited bytes require a fresh M3 lifecycle and approval. |
| M4 | Correct bytes and base rebuild to a different tree or manifest | Stop before remote writes. A matching diff digest alone cannot authorize publication. |
| M4 | Scope, plan, result, target or prior repair head changes after preview | Apply the existing eligibility and approval invalidation rules. Block the write on mismatch. A later invocation needs fresh confirmation for its remaining operations. |
| M4 | Rebuild and approval match and the publication commit is created | Commit has one parent at the approved base and the M3-validated tree. Record its distinct SHA and use it for the existing GitHub checks. |

## Decisions to review

| When | Decision |
|---|---|
| M0 accepted | Use strict byte identity for the approval artifact, the full Git tree and manifest as independent post-image checks, and fresh validation for changed inputs. A semantic match of regenerated diffs is insufficient. |
| M0 accepted | Use the specified handoff and retry boundaries. Only ordinary nonzero checks with screened feedback and successful attempt cleanup can trigger repair. Successful handoff requires source integrity, cleanup, VM disposal and durable binding to the exact plan and candidate. |
| M3 | Qualify supported Git apply and snapshot materialization behavior, supported text encodings, path parsing and exact resource ceilings. Choose concrete artifact format, reference layout, integrity checks and durable recovery protocol. |
| M4 | Specify the safe complete preview renderer, scoped commit construction, and recovery checks for the recorded commit and publication intents. The existing GitHub scope and approval boundary apply. |

Changing the sandbox profile, allowing transformed approval diffs, or widening who can publish requires a separate owner decision.
