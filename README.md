# wizicer Homebrew Tap

wizicer's personal Homebrew tap for macOS command-line tools and small applications.
It includes [`mlx-stt`](https://github.com/wizicer/mlx-stt) and
[`am`](https://github.com/wizicer/agents-management).

[![CI](https://github.com/wizicer/homebrew-tap/actions/workflows/ci.yml/badge.svg)](https://github.com/wizicer/homebrew-tap/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

## 使用这个 tap

不需要先手动 tap，直接用完整名称安装 Formula 即可；Homebrew 会在首次安装时自动添加 `wizicer/tap`：

```bash
brew install wizicer/tap/<formula>
```

如果你明确希望 tap 的 git remote 使用 SSH，也可以先手动添加：

```bash
brew tap wizicer/tap git@github.com:wizicer/homebrew-tap.git
```

## 可用 Formula

| Formula | 说明 | 安装 |
| --- | --- | --- |
| `mlx-stt` | Apple Silicon 本地中文语音转文字 CLI，基于 MLX、mlx-audio、Qwen3-ASR 与 ForcedAligner | `brew install wizicer/tap/mlx-stt` |
| `am` | Workspace synchronization and coding-agent session search | `brew install wizicer/tap/am` |

## am: macOS installation

The `am` formula installs prebuilt ARM64 or AMD64 binaries and Bash/Zsh
completions. No Go toolchain or source checkout is required. Release assets are
available from [`wizicer/agents-management`](https://github.com/wizicer/agents-management/releases).

```sh
brew install wizicer/tap/am
am --version
```

To update its release version, URLs, and verified checksums:

```sh
python3 scripts/update_am_formula.py --version 0.2.2 --artifact-dir "$AM_ARTIFACT_DIR"
```

The artifact directory contains both macOS archives and `checksums.txt` from the
release. The helper verifies any local archives before updating the manifest.

To validate a locally built snapshot through Homebrew:

```sh
python3 scripts/local_am_brew_test.py "$AM_ARTIFACT_DIR" --version "$AM_SNAPSHOT_VERSION"
```

This uses a temporary tap and loopback HTTP server, runs `brew install` and
`brew test`, then removes the test installation. It refuses to replace an
existing Homebrew `am` or another executable in its destination. The checked-in
formula never contains local download URLs. The main project is MIT licensed;
the release archive and Homebrew installation both include its `LICENSE` file.

## mlx-stt 快速示例

```bash
brew install wizicer/tap/mlx-stt
mlx-stt --version
mlx-stt transcribe input.wav -o result.json
```

`mlx-stt` 仅支持 macOS arm64。首次使用会下载模型；默认模型约 3.75 GB。处理 MP3、M4A 或其他非 WAV 输入前，请安装 `ffmpeg`：

```bash
brew install ffmpeg
```

更多使用方法请查看 [`mlx-stt` 的文档](https://github.com/wizicer/mlx-stt)。

## 升级与卸载

升级某个 Formula：

```bash
brew upgrade <formula>
```

卸载某个 Formula：

```bash
brew uninstall <formula>
```

<details>
<summary>维护者说明</summary>

仓库结构：

```text
Formula/                  每个软件一个 .rb Formula
scripts/update_formula.py 更新版本、URL 和 sha256
scripts/local_brew_test.sh 用本地 artifact 验证 mlx-stt Formula
tests/                    Formula helper 测试
```

更新 `mlx-stt` Formula：

```bash
python3 scripts/update_formula.py \
  --version <version> \
  --sha256-macos15 <macos15-artifact-sha256> \
  --sha256-macos26 <macos26-artifact-sha256>
```

运行维护者测试：

```bash
python3 -m unittest discover -s tests -v
```

本地 artifact 验证：

```bash
./scripts/local_brew_test.sh /path/to/mlx-stt-<version>-macos15-arm64.tar.gz  # 或 macos26 artifact
```

开发 clone：

```bash
git clone git@github.com:wizicer/homebrew-tap.git
```

</details>

## License

[MIT](LICENSE)
