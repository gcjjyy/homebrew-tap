#!/usr/bin/env bash
# Run in a fresh macOS CI job after installation. The last step removes the app.
set -euo pipefail

cask=${1:?expected a cask token}
case "$cask" in
  babydeer) app="/Applications/Baby Deer.app" ;;
  doogie-mac) app="/Applications/Doogie Launcher.app" ;;
  *) echo "Unknown cask $cask" >&2; exit 1 ;;
esac
info="$app/Contents/Info.plist"
version=$(awk -F'"' '/^  version / {print $2}' "Casks/$cask.rb")
test "$(plutil -extract CFBundleShortVersionString raw "$info")" = "$version"

if [[ $cask == doogie-mac ]]; then
  # Inspect the installed bundle without launching it or fetching runtime tools.
  test "$(plutil -extract CFBundleIdentifier raw "$info")" = dev.local.doogielauncher
  test "$(plutil -extract CFBundleVersion raw "$info")" = "$version"
  test "$(plutil -extract CFBundleExecutable raw "$info")" = doogie-launcher
  launcher="$app/Contents/MacOS/doogie-launcher"
  test -x "$launcher"
  test "$(stat -f '%Lp' "$launcher")" = 755
  lipo "$launcher" -verify_arch "$(uname -m)"
  brew uninstall --cask gcjjyy/tap/doogie-mac
  test ! -e "$app"
  exit 0
fi

bin="$app/Contents/MacOS"
resources="$app/Contents/Resources"
preview="$app/Contents/PlugIns/BabyDeerPreview.appex"
prefix=$(brew --prefix)

codesign --verify --deep --strict "$app"
codesign --verify --deep --strict "$preview"
for binary in "$bin"/{babydeer,babydeer-gui} "$preview/Contents"/{MacOS/BabyDeerPreview,Helpers/babydeer-list}; do
  test -x "$binary"
  lipo "$binary" -verify_arch x86_64 arm64
done

links=()
check_link() {
  test -s "$1"
  test -L "$2"
  test "$1" -ef "$2"
  links+=("$2")
}
check_link "$bin/babydeer" "$prefix/bin/babydeer"
test "$(command -v babydeer)" -ef "$bin/babydeer"
for page in "$resources/man"/babydeer*.1; do
  check_link "$page" "$prefix/share/man/man1/$(basename "$page")"
done
check_link "$resources/completions/babydeer.bash" "$prefix/etc/bash_completion.d/babydeer"
check_link "$resources/completions/_babydeer" "$prefix/share/zsh/site-functions/_babydeer"
check_link "$resources/completions/babydeer.fish" "$prefix/share/fish/vendor_completions.d/babydeer.fish"

babydeer --version | grep -F "$version"
(
  cd "$(mktemp -d)"
  echo '아기사슴' > example.txt
  for format in zip egg alz; do
    babydeer create "example.$format" example.txt --test
    babydeer extract "example.$format" --folder never --output "$format"
    cmp example.txt "$format/example.txt"
  done
  unzip -t example.zip
)

brew uninstall --cask gcjjyy/tap/babydeer
test ! -e "$app"
for link in "${links[@]}"; do
  test ! -L "$link"
  test ! -e "$link"
done
