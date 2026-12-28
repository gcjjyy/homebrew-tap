# Homebrew tap · 아기사슴과 맥용 두기런처

Choose the app you want. Homebrew selects the right build for Apple silicon or Intel.
설치할 앱의 명령만 실행하세요. Homebrew가 맥의 프로세서에 맞는 파일을 받아요.

To install both, run one command. 두 앱을 한꺼번에 설치할 수도 있어요.

```sh
brew install --cask gcjjyy/tap/babydeer gcjjyy/tap/doogie-mac
```

## Baby Deer · 아기사슴

```sh
brew install --cask gcjjyy/tap/babydeer
```

[Baby Deer](https://github.com/gcjjyy/babydeer) requires macOS 13.3 or later. The cask
includes the app, the `babydeer` command, manual pages and zsh, bash and fish completions.
Try `man babydeer-extract`. For Finder actions, enable **Settings > Right-click menu**,
then right-click an archive and open **Quick Actions** or **Services**.

[아기사슴](https://github.com/gcjjyy/babydeer/blob/main/README.ko.md)은 macOS 13.3 이상에서
실행할 수 있어요. `man babydeer`로 명령 목록을 볼 수 있어요. **설정 > 오른쪽 메뉴**를
켜고 Finder에서 압축 파일을 오른쪽 클릭하세요. **빠른 동작**이나 **서비스**에서
**여기에 풀기** 또는 **알아서 풀기**를 고를 수 있어요. 스페이스 바를 누르면 미리 볼 수 있어요.

## Doogie Launcher · 맥용 두기런처

```sh
brew install --cask gcjjyy/tap/doogie-mac
```

[Doogie Launcher](https://github.com/gcjjyy/doogie-mac#desktop) is an unofficial macOS
launcher unaffiliated with the original project. Open **Doogie Launcher** in Applications
and select **설치** to download the runtime tools.

오리지널 두기런처 및 원작자와 관계없는 비공식 빌드예요. 응용 프로그램에서
**Doogie Launcher**를 열고 **설치**를 누르면 실행에 필요한 도구를 받아요.

Both apps lack Apple notarization. macOS may block the first launch.
두 앱 모두 아직 애플 공증을 받지 않아 처음 실행할 때 차단될 수 있어요.

## Move from an older tap · 기존 탭에서 옮기기

If you previously installed from `gcjjyy/babydeer` or `gcjjyy/doogie`, quit the
app and reinstall it from this tap once. Run only the reinstall command for
the app you already have. This keeps your preferences.

기존 개별 탭에서 설치했다면 앱을 종료하고 아래 두 줄을 먼저 실행하세요.

```sh
brew update
brew tap gcjjyy/tap
```

설치된 앱에 해당하는 명령만 한 번 실행하세요. 기존 설정은 유지돼요.

```sh
brew reinstall --cask gcjjyy/tap/babydeer
brew reinstall --cask gcjjyy/tap/doogie-mac
```

## Update or remove · 업데이트와 제거

Run `brew update` first, then upgrade the installed app. 먼저 `brew update`를 실행한 뒤
설치한 앱을 업데이트하세요.

```sh
brew upgrade --cask gcjjyy/tap/babydeer
brew upgrade --cask gcjjyy/tap/doogie-mac
```

To remove an app, replace `upgrade` with `uninstall`. If you enabled Finder actions or
associations, run `babydeer setup --undo` before removing Baby Deer.
지울 때는 `upgrade`를 `uninstall`로 바꾸세요. 아기사슴에서 Finder 메뉴나 파일 연결을
켰다면 지우기 전에 `babydeer setup --undo`로 등록을 해제하세요.

## Release checks · 배포 검증

The [workflow](https://github.com/gcjjyy/homebrew-tap/actions/workflows/install.yml)
checks each app independently twice a day. It compares the downloaded files with
GitHub's SHA-256 digests and `SHA256SUMS`. Baby Deer also requires a build attestation
for the release workflow, tag and commit. Doogie Launcher publishes separate ZIPs for
each architecture without attestations. Only updates that pass Homebrew upgrade and
removal checks on both architectures are published automatically.

하루 두 번 앱별로 새 정식 버전과 체크섬을 확인해요. 아기사슴은 빌드 출처도 검증해요.
애플 실리콘 맥과 인텔 맥에서 업데이트와 제거를 모두 확인한 앱만 자동으로 배포해요.

To verify the current versions locally, sign in to the GitHub CLI and run these commands.

```sh
python3 scripts/sync.py babydeer --check
python3 scripts/sync.py doogie-mac --check
```
