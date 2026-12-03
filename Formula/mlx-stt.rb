class MlxStt < Formula
  desc "Local speech-to-text CLI powered by MLX and Qwen3-ASR"
  homepage "https://github.com/wizicer/mlx-stt"
  license "MIT"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  on_macos do
    if MacOS.version >= :tahoe
      url "https://github.com/wizicer/mlx-stt/releases/download/v0.3.0/mlx-stt-0.3.0-macos26-arm64.tar.gz"
      sha256 "617f0e8bb5aa473c97d3721e3ef3b4ecb4126475b4474ec6d16e7c8ffb419742"
    elsif MacOS.version == :sequoia
      url "https://github.com/wizicer/mlx-stt/releases/download/v0.3.0/mlx-stt-0.3.0-macos15-arm64.tar.gz"
      sha256 "eb3a46b57ac0addbb9333f92fd75b2e5e1b418a68e11fcd030d0a4f6263bb9e8"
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
