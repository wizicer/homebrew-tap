class MlxStt < Formula
  desc "Local speech-to-text CLI powered by MLX and Qwen3-ASR"
  homepage "https://github.com/wizicer/mlx-stt"
  license "MIT"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  on_macos do
    if MacOS.version >= :tahoe
      url "https://github.com/wizicer/mlx-stt/releases/download/v0.4.0/mlx-stt-0.4.0-macos26-arm64.tar.gz"
      sha256 "6c4893299e274bc3096215d714fb6451e056af34fb5f8e5a1834212b22d2444b"
    elsif MacOS.version == :sequoia
      url "https://github.com/wizicer/mlx-stt/releases/download/v0.4.0/mlx-stt-0.4.0-macos15-arm64.tar.gz"
      sha256 "edcedeeba5582798e0d387b8006b10a1dc7099a15ae5d5e27dd06eaa073fd824"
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
