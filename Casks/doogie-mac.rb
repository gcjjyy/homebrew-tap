cask "doogie-mac" do
  arch arm: "arm64", intel: "x64"

  version "1.8.5"
  sha256 arm:   "83cab239e0b37675703376af7f55d954a349ba14194416cb9efcd5f4dafc51b9",
         intel: "9c1f2f57c1f1c7c620f5dfed39c7e8bdea6fd75ebbf16ab85117d90b1a087423"

  url "https://github.com/gcjjyy/doogie-mac/releases/download/v#{version}/doogie-desktop-macos-#{arch}.zip"
  name "Doogie Launcher"
  desc "Unofficial macOS launcher for DOS and classic Windows games"
  homepage "https://github.com/gcjjyy/doogie-mac"

  app "Doogie Launcher.app"
end
