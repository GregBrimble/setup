class Dbmgr < Formula
  desc "CLI to help work with internal databases"
  homepage "https://gitlab.cfdata.org/cloudflare/db/dbmgr"
  # https://gitlab.cfdata.org/cloudflare/db/dbmgr/-/merge_requests/57
  url "ssh://git@gitlab.cfdata.org/cloudflare/db/dbmgr.git",
    using: :git,
    revision: "6ab69f2eaecb71d71c0ebc1cf0f5302b581bd3d8"
  version "2026.7.0-mr57-6ab69f2"

  depends_on "go" => :build

  def install
    system "go", "build", "-trimpath", "."
    bin.install "dbmgr"
  end
end
