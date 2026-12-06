# Contribution and review workflow

Use the repository's normal GitHub workflow for coursework changes. Do not treat a merged pull request as reviewed unless it has an actual review from another account.

## Branch, commit, and test

Start from an up-to-date `main` branch and use a focused branch name:

```bash
git switch main
git pull --ff-only
git switch -c feature/short-description
```

Keep commits small and describe the change with an imperative message, for example `Add appointment cancellation validation`. Before opening a pull request, run:

```bash
python -m pytest --cov=app --cov-report=term-missing
```

Push the branch and open a pull request targeting `main`. Include the reason for the change, a concise summary, and the test result.

## Record both review outcomes

Use two separate pull requests and ask a collaborator to review them:

1. For an accepted change, have the reviewer submit **Approve**, then merge the PR after checks pass.
2. For a change that needs revision, have the reviewer submit **Request changes**. Address each point in a follow-up commit, reply to the review, and request another review. The PR may be merged after the requested changes are addressed.

Keep the review state and discussion on GitHub. Do not create a review under the author's account or claim that a review happened when it did not. A merged PR with no review is not evidence of an accepted review.

## Resolve and document a merge conflict

A conflict occurs when changes on the feature branch overlap with changes already merged into `main`. Fetch the latest branch and merge it into the feature branch:

```bash
git fetch origin
git switch feature/short-description
git merge origin/main
```

If Git reports conflicts, inspect the affected files and the `<<<<<<<`, `=======`, and `>>>>>>>` markers. Edit each file to preserve the intended changes from both sides, remove the markers, then stage and commit the resolution:

```bash
git add path/to/resolved-file
git commit -m "Resolve merge conflict in resolved-file"
```

Run the relevant tests and push the updated branch. In the project report, record the actual PR or branches, conflicted file(s), competing changes, resolution chosen, and verification performed. Do not claim a conflict unless Git actually reported one.

## Evidence checklist

- [ ] One pull request has an actual **Approve** review and is merged.
- [ ] A separate pull request has an actual **Request changes** review and a follow-up addressing it.
- [ ] A real merge conflict was resolved and the resolution is described in the report.
- [ ] Commit messages explain the changes.
- [ ] CI and local test outcomes are reported accurately.
