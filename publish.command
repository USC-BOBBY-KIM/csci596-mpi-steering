#!/bin/sh
set -eu

account="USC-BOBBY-KIM"
repo="$account/csci596-mpi-steering"
base=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
command -v git >/dev/null || { echo "Install Git, then run this file again."; exit 1; }
command -v gh >/dev/null || { echo "Install GitHub CLI from https://cli.github.com/, then run this file again."; exit 1; }
command -v curl >/dev/null || { echo "Install curl to verify the published page, then run this file again."; exit 1; }
if ! gh auth status --hostname github.com >/dev/null 2>&1; then
    gh auth login --hostname github.com --git-protocol https --web
fi
login=$(gh api user --jq .login)
if [ "$(printf '%s' "$login" | tr '[:upper:]' '[:lower:]')" != "usc-bobby-kim" ]; then
    echo "GitHub CLI is signed in as $login. Switch to $account and run this file again."
    exit 1
fi

scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
git clone -q -b main "$base/project.bundle" "$scratch/site"
cd "$scratch/site"
expected=$(git rev-parse HEAD)
git remote set-url origin "https://github.com/$repo.git"
if gh repo view "$repo" --json visibility --jq .visibility > "$scratch/visibility" 2>/dev/null; then
    if [ "$(cat "$scratch/visibility")" != "PUBLIC" ]; then
        echo "An existing repository with this name is not public. Its visibility and contents were left intact."
        exit 1
    fi
else
    gh repo create "$repo" --public --description "GPU scheduling for cross-lingual LLM steering · USC CSCI 596"
fi
authed_git() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}
heads=$(authed_git ls-remote --heads origin)
main_head=$(printf '%s\n' "$heads" | awk '$2=="refs/heads/main"{print $1}')
if [ -z "$heads" ]; then
    authed_git push origin main:refs/heads/main
elif [ "$main_head" = "$expected" ]; then
    echo "The presentation commit is already on main."
elif [ -n "$main_head" ] && git cat-file -e "$main_head^{commit}" 2>/dev/null && git merge-base --is-ancestor "$main_head" "$expected"; then
    authed_git push origin main:refs/heads/main
else
    echo "The remote contains a different history. No push was made."
    exit 1
fi

if gh api "repos/$repo/pages" --jq '[.build_type, .source.branch, .source.path] | join(" ")' > "$scratch/pages-source" 2>/dev/null; then
    if [ "$(cat "$scratch/pages-source")" != "legacy main /" ]; then
        gh api --method PUT "repos/$repo/pages" --input - > /dev/null <<'JSON'
{"build_type":"legacy","source":{"branch":"main","path":"/"}}
JSON
    fi
else
    gh api --method POST "repos/$repo/pages" --input - > /dev/null <<'JSON'
{"build_type":"legacy","source":{"branch":"main","path":"/"}}
JSON
fi
url=$(gh api "repos/$repo/pages" --jq .html_url)
printf 'Public repository: https://github.com/%s\nCommit: %s\nWaiting for the presentation to become public…\n' "$repo" "$expected"
served() {
    for file in index.html CSCI596_One_Minute_Script.pdf assets/site.css assets/fonts/*.otf figures/*.png; do
        if ! curl --silent --fail --location --max-time 8 --output "$scratch/live" "${url%/}/$file" || ! cmp -s "$scratch/live" "$file"; then
            return 1
        fi
    done
    return 0
}
attempt=0
while [ "$attempt" -lt 30 ]; do
    if served; then
        printf 'Verified public presentation: %s\n' "$url"
        exit 0
    fi
    attempt=$((attempt + 1))
    sleep 10
done
printf 'The commit is on GitHub. Pages has not served this version yet. Check the repository Actions tab, then rerun this file.\n'
exit 1
