# Refreshing the profile

The [profile workflow](../.github/workflows/profile.yml) runs at 00:23 UTC, after changes to the generator, and on manual dispatch. It uses the built-in repository token. The default branch must allow the workflow to push artwork updates. No personal token is needed.

[Git Koi v1.1.1](https://github.com/yalongwastaken/git-koi/tree/v1.1.1) collects the public calendar through the last completed UTC day. Its Action also leaves the version 3 snapshot in the runner’s temporary directory. Check the file location and schema when upgrading.

To reproduce the cards with the Git Koi CLI, authenticated GitHub CLI and Python 3.12 or newer, run these commands from the repository root.

```sh
work=$(mktemp -d)
git-koi collect Vortex-ParthAjmera --output "$work/snapshot.json"
git-koi render "$work/snapshot.json" --output-dir "$work/koi" --body asagi --size 416x256 --scale 1
python3 scripts/render.py "$work/snapshot.json" "$work/koi"
git diff --stat -- assets
```

The city uses the last 365 days. Roof colors separate days with 1–2, 3–8 and 9 or more contributions. Tower height follows the square root of the daily count to keep quieter days visible. The orbit map counts each distinct public non-fork repository with a primary language once, including repositories recognized as contributions by Git Koi. The pond swatches follow the orbit legend. The fish itself uses Git Koi’s own language colors and behavior.

The first local render used the public contribution calendar and owned public repositories. The scheduled collector can include additional repositories. The CodeAnvil preview is a screenshot of the [public beta](https://codeanvil-gamma.vercel.app/). The avatar is a local copy of Parth’s GitHub avatar. The tools panel uses [Devicon](https://github.com/devicons/devicon) and [Simple Icons](https://github.com/simple-icons/simple-icons) artwork. Git Koi and Devicon license notices are included in this directory.
