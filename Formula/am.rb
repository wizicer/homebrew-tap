class Am < Formula
  desc "Synchronize workspaces and inspect coding-agent sessions across machines"
  homepage "https://github.com/wizicer/agents-management"
  version "0.2.2"
  license "MIT"

  depends_on :macos

  on_arm do
    url "https://github.com/wizicer/agents-management/releases/download/v0.2.2/am_darwin_arm64.tar.gz"
    sha256 "281c5bfaa9e9741dc308726e951946e66821ce3aafaf8d1d53171b4290280417"
  end

  on_intel do
    url "https://github.com/wizicer/agents-management/releases/download/v0.2.2/am_darwin_amd64.tar.gz"
    sha256 "ec16a9f322114d1f8a054afb2a3fe4349eec62de479056390304a0c3d9f7622c"
  end

  def install
    bin.install "am"
    prefix.install "LICENSE"
    bash_completion.install "completions/am.bash" => "am"
    zsh_completion.install "completions/_am"
  end

  def caveats
    <<~EOS
      Workspace synchronization requires Git and SSH on the participating machines.
      File transfers use rsync or tar. SQLite-backed session stores require sqlite3.
      Ollama, Eternal Terminal, and Herdr are optional integrations.

      Shell completions are installed through Homebrew. There is no need to run
      am install unless you specifically want to modify shell startup files.
    EOS
  end

  test do
    assert_match "am version #{version}", shell_output("#{bin}/am --version")
    assert_match "Usage: am", shell_output("#{bin}/am --help")
    assert_path_exists bash_completion/"am"
    assert_path_exists zsh_completion/"_am"
    assert_path_exists prefix/"LICENSE"
  end
end
