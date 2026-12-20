# 01-product.md

## Problem to Solve
Users need a visual way to explore GitHub Gists for any username, including file contents and languages, without using a JSON API or the GitHub UI directly.

## Measuring Success
- Successful search for any valid GitHub username via web UI.
- Display of gist files, languages, and raw previews.
- Existing API contracts pass in `tests/test_api.py` and `tests/test_github_client.py`.

## Desired Behavior
1. User visits `/`.
2. User enters GitHub username.
3. UI displays a list of public gists.
4. User clicks a gist to see files and metadata.

## Non-Goals
- Editing or deleting gists.
- Authenticated user gists (private).
- Complex search filters (repo name, date).
