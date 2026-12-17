#!/usr/bin/env bash
# Creates the GitHub releases for a pull request merged into a plugin repository.
# .github/workflows/create-release.yml runs it. macrobond-suite publishes it with
# the plugins (code/macrobond-plugin/.github/release/), so change it there.
#
# Each plugin in plugins/ is released on its own. When the version in its manifests
# has no <plugin>-v<version> release yet, the plugin gets one, with its changelog
# section as the notes and its Microsoft 365 app package as a versioned ZIP. The
# plugin's Microsoft 365 README links to that ZIP; `pnpm release` keeps the link on
# the current version. A merge that changes no version releases nothing.
#
# Needs GH_TOKEN, REPOSITORY (owner/name) and COMMIT (the merge commit to tag).

set -euo pipefail
: "${GH_TOKEN:?}" "${REPOSITORY:?}" "${COMMIT:?}"

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
released=0

for directory in plugins/*/; do
  plugin=$(basename "$directory")
  packages=plugins/$plugin/packages
  version=$(jq -r '.version' "$packages/agent-plugin/plugin.json")
  if [[ ! "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo "::error::$packages/agent-plugin/plugin.json has no version like 1.2.3: '$version'."
    exit 1
  fi
  tag=${plugin}-v${version}
  if gh release view "$tag" --repo "$REPOSITORY" > /dev/null 2>&1; then
    echo "$plugin $version is already released."
    continue
  fi

  # Asset names leave out the staging suffix: a README's download link has none.
  title=$(jq -r '.displayName // empty' "$packages/claude/.claude-plugin/plugin.json" 2>/dev/null || true)
  title=${title%-staging}
  title=${title:-$plugin}
  prefix=${title// /-}
  blob=https://github.com/${REPOSITORY}/blob/${tag}/${packages}
  notes=$work/$plugin.md
  set --

  # The changelog section of this version, from its heading to the next one,
  # without the blank lines around it.
  awk -v version="$version" '
    /^## / { if (found) exit; if ($2 == version) { found = 1; next } }
    found && /^[[:space:]]*$/ { blank++; next }
    found { if (printed) for (; blank > 0; blank--) print ""; blank = 0; printed = 1; print }
  ' "plugins/$plugin/CHANGELOG.md" > "$notes"
  if [ ! -s "$notes" ]; then
    echo "::warning::plugins/$plugin/CHANGELOG.md has no section for $version."
  fi
  {
    echo
    echo "**AI code assistants**: see the [README](https://github.com/${REPOSITORY}#readme)."
  } >> "$notes"

  app=$packages/m365/appPackage
  if [ -f "$app/manifest.json" ]; then
    # Every artefact of a release carries its version, or a customer downloads
    # "V1.2.3" and Teams shows them something else.
    app_version=$(jq -r '.version' "$app/manifest.json" | tr -d '\r')
    if [ "$app_version" != "$version" ]; then
      echo "::error::$app/manifest.json says $app_version, but $plugin is at $version."
      exit 1
    fi
    # The app package's files sit at the ZIP root: Microsoft rejects a nested package.
    zip=$work/${prefix}-M365-Copilot-Agent-V${version}.zip
    ( cd "$app" && zip -qr "$zip" . )
    # file#label: the label is what the release page shows for the asset.
    set -- "$zip#${title} - M365 Copilot Agent V${version}"
    {
      echo
      echo "**Microsoft 365 Copilot**: download \`${zip##*/}\` and upload it as a custom app. See the [guide](${blob}/m365/README.md)."
    } >> "$notes"
  fi

  # GitHub keeps the tag of an immutable release for good, even once the release is
  # deleted. A version whose tag is taken that way gets no release in this repository;
  # the other plugins still do. A repository has one Latest release, which no single
  # plugin stands for, and the old /packages M365 README downloads from Latest, so a
  # plugin release never takes it.
  if ! output=$(gh release create "$tag" "$@" \
    --repo "$REPOSITORY" \
    --target "$COMMIT" \
    --latest=false \
    --title "${title} ${version}" \
    --notes-file "$notes" 2>&1); then
    if grep -q "used by an immutable release" <<< "$output"; then
      echo "::warning::GitHub does not allow the tag $tag again: an immutable release used it. $plugin $version has no release in $REPOSITORY."
      continue
    fi
    echo "$output"
    exit 1
  fi
  echo "$output"
  echo "Released $title $version as $tag ✓"
  released=$((released + 1))
done

if [ "$released" -eq 0 ]; then
  echo "No plugin has a new version; nothing to release."
fi
