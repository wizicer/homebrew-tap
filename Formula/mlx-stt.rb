class MlxStt < Formula
  desc "Local speech-to-text CLI powered by MLX and Qwen3-ASR"
  homepage "https://github.com/wizicer/mlx-stt"
  license "MIT"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  on_macos do
    if MacOS.version >= :tahoe
      url "https://github.com/wizicer/mlx-stt/releases/download/v0.2.3/mlx-stt-0.2.3-macos26-arm64.tar.gz"
      sha256 "c92d183223d6f489cc068ae32a5d41c41185862008599ba272e6ce4c5997f87c"
    elsif MacOS.version == :sequoia
      url "https://github.com/wizicer/mlx-stt/releases/download/v0.2.3/mlx-stt-0.2.3-macos15-arm64.tar.gz"
      sha256 "4a5ffd812581617a2f0e2fce6a1f80fbaa8f7ff2032dd7aed1c222f9d2482d01"
    end
  end

  def install
    libexec.install "mlx-stt"
    libexec.install "_internal"
    libexec.install "VERSION"
    libexec.install "build-info.json"
    bin.write_exec_script libexec/"mlx-stt"
  end

  def caveats
    <<~EOS
      Model weights are not bundled. On first use, mlx-stt downloads about
      3.75 GB for the default ASR and forced-aligner models into the shared
      Hugging Face cache. The models are not removed by brew uninstall or
      downloaded again by brew upgrade.

      To use the Hugging Face mirror:
        export HF_ENDPOINT=https://hf-mirror.com

      16 kHz mono PCM WAV is supported directly. For other audio formats:
        brew install ffmpeg
    EOS
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/mlx-stt --version")

    probe_output = shell_output("#{bin}/mlx-stt probe")
    assert_includes probe_output, '"metal_available": true'
    assert_includes probe_output, '"frozen": true'
    assert_path_exists libexec/"_internal/mlx/lib/libmlx.dylib"
    assert_path_exists libexec/"_internal/mlx/lib/mlx.metallib"
  end
end
