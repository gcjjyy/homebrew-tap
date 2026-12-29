cask "babydeer" do
  version "1.2.1"
  sha256 "d6659d6dc1436450f183a5c652e2f24837cb844ff83c2b01320a23cbd7176109"

  url "https://github.com/gcjjyy/babydeer/releases/download/v#{version}/BabyDeer_#{version}_universal.dmg"
  name "Baby Deer"
  name "아기사슴"
  desc "Open and create archives including ZIP, 7z, EGG and ALZ"
  homepage "https://github.com/gcjjyy/babydeer/"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on macos: :ventura

  app "Baby Deer.app"
  binary "#{appdir}/Baby Deer.app/Contents/MacOS/babydeer"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-add.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-cat.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-comment.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-completions.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-config.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-convert.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-create.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-delete.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-extract.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-formats.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-guide.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-hash.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-help.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-info.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-list.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-mkdir.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-open.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-password.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-rename.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-repair.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-schema.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-search.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-setup.1"
  manpage "#{appdir}/Baby Deer.app/Contents/Resources/man/babydeer-test.1"
  bash_completion "#{appdir}/Baby Deer.app/Contents/Resources/completions/babydeer.bash"
  zsh_completion "#{appdir}/Baby Deer.app/Contents/Resources/completions/_babydeer"
  fish_completion "#{appdir}/Baby Deer.app/Contents/Resources/completions/babydeer.fish"

  zap trash: "~/Library/Caches/BabyDeer"

  caveats <<~EOS
    Baby Deer requires macOS 13.3 or later. It is not notarized.
    macOS may ask for confirmation in Privacy & Security on first launch.
    To enable Finder actions, open Baby Deer and select Settings > Right-click menu.
  EOS
end
