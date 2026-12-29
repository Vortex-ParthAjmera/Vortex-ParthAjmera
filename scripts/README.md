# Midnight Observatory

The profile uses artwork in `assets/v3/`. Keep the README, the renderer and the capture script on the same directory when changing designs. The pond, city, skills and timeline have compact and desktop versions. The city and solar system use the V2 designs. Every animation has a still alternative. Select the city, solar system or skills to open the full-size artwork.

## Daily refresh

[Refresh profile artwork](../.github/workflows/profile.yml) runs at 00:23 UTC (05:53 IST), on generator changes pushed to main and on manual dispatch. It uses only the repository token. The branch must allow the workflow to push the generated artwork.

[Git Koi v1.1.1](https://github.com/yalongwastaken/git-koi/tree/v1.1.1) provides the animated fish, still and public contribution history through the last complete UTC day. Its Action leaves a version 3 snapshot in the runner’s temporary directory. Check the file location and schema before changing the pinned commit.

The generator also requests a 200-pixel avatar from GitHub using Parth’s numeric account ID. It embeds the same image in the header and the orbit map, including the reduced-motion versions. If the request fails or the format is unsupported, it keeps the most recent local portrait. GitHub may cache the image for a while after a change.

To regenerate locally with Python 3.12+, the Git Koi CLI and an authenticated GitHub CLI, run from the repository root.

```sh
work=$(mktemp -d)
git-koi collect Vortex-ParthAjmera --output "$work/snapshot.json"
git-koi render "$work/snapshot.json" --output-dir "$work/koi" --body asagi --size 416x256 --scale 1
python3 scripts/render.py "$work/snapshot.json" "$work/koi" --refresh-avatar
python3 scripts/check.py
git diff --stat -- assets
```

The moving telescope and road lights are drawn in `scenery.py`. The city and planets are drawn in `render.py`. The landscape generator supplies the static mountain background.

Omit `--refresh-avatar` to work offline with an existing snapshot and koi. Run `python3 scripts/landscape.py` before rendering if you change the original pixel landscape.

## Reading the artwork

- The pond shows the lifetime total and consecutive active days ending on its displayed date. The 14 squares run from oldest to newest. Dark squares mean zero contributions, mint means one to four, and gold means five or more. The current partial UTC day is excluded. Git Koi chooses the fish pigments and swimming behavior.
- The city and heatmap share a 365-day calendar. Each day occupies a lot. Built lots use the square root of activity to set tower height. Roof colors distinguish 1–2, 3–8 and 9+ contributions. The line chart uses the last 90 completed days.
- The orbit map counts each distinct public non-fork repository with a detected language once, including contributions to repositories recognized by Git Koi. The five most common languages get planets and the rest share one. The legend shows each group’s percentage, with up to twelve moons drawn per planet.
- Tools and milestones are curated in `render.py`. Mobile readers get compact versions. Every animated card has a still alternative.
- The tool icons come from [Devicon](https://github.com/devicons/devicon), [Simple Icons](https://github.com/simple-icons/simple-icons) and [Lobe Icons](https://github.com/lobehub/lobe-icons). License notices for Git Koi and Devicon are included here.

## Project previews

The Doon Linux Club preview is a static screenshot of the signed-out homepage in a rounded frame. The daily artwork refresh leaves it unchanged.

[Capture public CodeAnvil preview](../.github/workflows/demo.yml) records the public beta and a guided bubble sort example on the first day of each month or by manual dispatch. It runs with read-only access and uploads a candidate for review. Check that the website still fits the capture area before replacing the two CodeAnvil files under `assets/v3`. A layout change, login screen or error page should never automatically replace the profile demo.

To capture locally with a current Node.js installation, run from the repository root.

```sh
npm ci --ignore-scripts --prefix scripts/media
scripts/media/node_modules/.bin/playwright install chromium
node scripts/media/capture.cjs candidate
```
