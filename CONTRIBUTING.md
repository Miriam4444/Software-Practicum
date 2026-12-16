# Contributing

How we work in this repository.

## Branches

- `main` should always build and pass tests. **Don't commit directly to `main`.**
- Create a branch for each change, named `area/short-description`:
  - `backend/protect-waterdata`
  - `ios/upload-ble-readings`
  - `docs/update-readme`
- Delete your branch after it's merged.

## Making a change

```bash
git checkout main
git pull
git checkout -b ios/my-change
# ...make changes...
git add <files>
git commit -m "Short summary of what changed"
git push -u origin ios/my-change
```

Then open a **pull request** on GitHub and ask at least one teammate to review it.

Please use git from the command line or GitHub Desktop rather than GitHub's "Add files via upload". Uploading through the website makes it easy to add duplicate folders and personal files by accident.

## Before opening a pull request

**Backend changes**

- [ ] `uv run pytest` passes
- [ ] `uv run ruff check .` is clean
- [ ] If you changed anything in `Backend/model/`, you updated `Backend/docs/SCHEMA.md`
- [ ] If you added or changed an endpoint, you updated the endpoint table in `Backend/README.md`

**iOS changes**

- [ ] The app builds in Xcode with no new warnings
- [ ] New code is inside `softwarePracticum/softwarePracticum/` (the folder Xcode builds)
- [ ] If you changed a backend-facing type, `WaterTestingService.swift` still matches `Backend/model/waterdata.py`
- [ ] If you changed `Message.swift` or `BLEConstants.swift`, the sender app was updated to match

**Everyone**

- [ ] No secrets (`.env`, API keys), `xcuserdata/`, `.DS_Store`, or `.zip` files are included
- [ ] Docs are updated if behavior changed

## Commit messages

Write a short summary in the imperative mood, under about 70 characters:

- ✅ `Add GET /waterdata/{id} endpoint`
- ✅ `Fix phone number validation on registration`
- ❌ `stuff`, `update`, `Add files via upload`

## Where things go

| Kind of file | Location |
|---|---|
| Backend code | `Backend/` |
| iOS app code | `softwarePracticum/softwarePracticum/` |
| Test and dev tools | `tools/` |
| Course docs, plans, mockups | `docs/` |
