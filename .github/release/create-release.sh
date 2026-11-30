#!/usr/bin/env bash
# Creates the GitHub releases for a pull request merged into a plugin repository.
# .github/workflows/create-release.yml runs it. macrobond-suite publishes it with
# the plugins (code/macrobond-plugin/.github/release/), so change it there.
#
# Each plugin in plugins/ is released on its own. When the version in its manifests
# has no <plugin>-v<version> release yet, the plugin gets one: its Microsoft 365 app
# package and its ChatGPT web plugin as ZIPs, and its changelog section as the
# notes. A merge that changes no version releases nothing.
#
# Each ZIP is attached versioned and under a fixed name. Every release carries every
# plugin's fixed-name ZIPs, because /releases/latest/download/<name>.zip resolves
# against the newest release, whichever plugin it belongs to.
#
# Needs GH_TOKEN, REPOSITORY (owner/name) and COMMIT (the merge commit to tag).

set -euo pipefail
: "${GH_TOKEN:?}" "${REPOSITORY:?}" "${COMMIT:?}"

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/latest"
: > "$work/latest.txt"
pending=""

# Zips a package folder with its contents at the ZIP root: Microsoft rejects a
# nested app package, and ChatGPT web expects the plugin at the root too.
# Arguments: plugin, version, package folder, asset name, asset title.
zip_package() {
  local plugin=$1 version=$2 source=$3 name=$4 title=$5
  ( cd "$source" && zip -qr "$work/$plugin/${name}-V${version}.zip" . )
  cp "$work/$plugin/${name}-V${version}.zip" "$work/latest/${name}.zip"
  # file#label: the label is what the release page shows for each asset.
  echo "$work/$plugin/${name}-V${version}.zip#${title} V${version}" >> "$work/$plugin/assets"
  echo "$work/latest/${name}.zip#${title} (latest)" >> "$work/latest.txt"
}

for directory in plugins/*/; do
  plugin=$(basename "$directory")
  packages=plugins/$plugin/packages
  version=$(jq -r '.version' "$packages/agent-plugin/plugin.json")
  if [[ ! "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo "::error::$packages/agent-plugin/plugin.json has no version like 1.2.3: '$version'."
    exit 1
  fi
  # Asset names leave out the staging suffix: a README's download link has none.
  title=$(jq -r '.displayName // empty' "$packages/claude/.claude-plugin/plugin.json" 2>/dev/null || true)
  title=${title%-staging}
  title=${title:-$plugin}
  prefix=${title// /-}

  mkdir -p "$work/$plugin"
  : > "$work/$plugin/assets"
  echo "$version" > "$work/$plugin/version"
  echo "$title" > "$work/$plugin/title"
  echo "$prefix" > "$work/$plugin/prefix"

  app=$packages/m365/appPackage
  if [ -f "$app/manifest.json" ]; then
    # Every artefact of a release carries its version, or a customer downloads
    # "V1.2.3" and Teams shows them something else.
    app_version=$(jq -r '.version' "$app/manifest.json" | tr -d '\r')
    if [ "$app_version" != "$version" ]; then
      echo "::error::$app/manifest.json says $app_version, but $plugin is at $version."
      exit 1
    fi
    zip_package "$plugin" "$version" "$app" "${prefix}-M365-Copilot-Agent" "${title} - M365 Copilot Agent"
  fi
  if [ -d "$packages/codex" ]; then
    zip_package "$plugin" "$version" "$packages/codex" "${prefix}-ChatGPT-Web" "${title} - ChatGPT Web"
  fi

  if gh release view "${plugin}-v${version}" --repo "$REPOSITORY" > /dev/null 2>&1; then
    echo "$plugin $version is already released."
  else
    pending="$pending $plugin"
  fi
done

if [ -z "$pending" ]; then
  echo "No plugin has a new version; nothing to release."
  exit 0
fi

for plugin in $pending; do
  version=$(cat "$work/$plugin/version")
  title=$(cat "$work/$plugin/title")
  prefix=$(cat "$work/$plugin/prefix")
  tag=${plugin}-v${version}
  blob=https://github.com/${REPOSITORY}/blob/${tag}/plugins/${plugin}/packages
  notes=$work/$plugin/notes.md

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
    if [ -d "plugins/$plugin/packages/m365" ]; then
      echo
      echo "**Microsoft 365 Copilot**: download \`${prefix}-M365-Copilot-Agent-V${version}.zip\` and upload it as a custom app. See the [guide](${blob}/m365/README.md)."
    fi
    if [ -d "plugins/$plugin/packages/codex" ]; then
      echo
      echo "**ChatGPT web**: download \`${prefix}-ChatGPT-Web-V${version}.zip\` and upload it as a plugin. See the [guide](${blob}/codex/README.md)."
    fi
  } >> "$notes"

  # This plugin's versioned ZIPs, then every plugin's fixed-name ZIPs.
  set --
  while IFS= read -r asset; do
    set -- "$@" "$asset"
  done < <(cat "$work/$plugin/assets" "$work/latest.txt")
  gh release create "$tag" "$@" \
    --repo "$REPOSITORY" \
    --target "$COMMIT" \
    --title "${title} ${version}" \
    --notes-file "$notes"
  echo "Released $title $version as $tag ✓"
done
