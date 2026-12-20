# The formula for the project's tap, kept here because this is where it is
# reviewed and versioned; the tap repository is a copy of this one file.
#
# **Why a tap at all, when `pipx install diglibrary` is one line.** Because that
# line is the third of three: somebody has to install Homebrew, then use it to
# get Python, ffmpeg and pipx, then run `pipx ensurepath`, then close the
# Terminal and open it again because their shell has not heard about the new
# path. ffmpeg is the reason Homebrew was needed in the first place — it is not
# a Python package and nothing pip does can bring it.
#
# So the tap is not a second way to install the same thing. It is the route that
# removes the two steps most likely to lose somebody:
#
#     brew tap cankblunt/diglibrary
#     brew install diglibrary
#
# `ffmpeg` arrives as a dependency, the command is on the path when the second
# line returns, and there is no reopened window. `chromaprint` stays out on
# purpose: it is genuinely optional (fingerprinting), and a hundred megabytes
# nobody asked for is not a good first impression.
#
# To update for a release: change `url` and `sha256`, then
#   brew audit --strict --online Formula/diglibrary.rb
#   brew fetch --build-from-source diglibrary
#   brew install --build-from-source diglibrary
# The resources move only when a dependency does.

class Diglibrary < Formula
  include Language::Python::Virtualenv

  desc "Identify albums, detect transcoded FLAC, and rename and tag reversibly"
  homepage "https://cankblunt.github.io/diglibrary/"
  url "https://files.pythonhosted.org/packages/9b/b7/3a7ebd9bbe932568404adc171321fff4e99232ad428d867aa5fccdddd9d4/diglibrary-1.14.0.tar.gz"
  sha256 "823e92a0d4cdf92dae3acbc890b873ac838540f24ac150db10a06531b7c5b78d"
  license "MIT"

  # macOS only, and the application says so itself on any other system. Declared
  # here as well so `brew install` refuses before it builds anything.
  depends_on "ffmpeg"
  depends_on :macos
  # 3.14 rather than the project's declared floor of 3.12, because the numpy
  # wheel below is built for one interpreter and this names the one it is for.
  # The two are checked against each other by the packaging tests, since a
  # disagreement here is an install that cannot work on anybody's machine.
  # It is not a wider promise than the PyPI route already makes: `pipx install
  # diglibrary` uses whichever interpreter the machine offers as default.
  depends_on "python@3.14"

  resource "bottle" do
    url "https://files.pythonhosted.org/packages/7a/71/cca6167c06d00c81375fd668719df245864076d284f7cb46a694cbeb5454/bottle-0.13.4.tar.gz"
    sha256 "787e78327e12b227938de02248333d788cfe45987edca735f8f88e03472c3f47"
  end

  resource "mutagen" do
    url "https://files.pythonhosted.org/packages/df/70/1675da133ea92227da41bf5b24e1c66be597ff736a1533ade41da986852f/mutagen-1.48.1.tar.gz"
    sha256 "8f95637ab9f6f305cec6bd1294e197debe207998e3e068596563c74f86b0a173"
  end

  # numpy arrives as a wheel, not as Homebrew's own build and not as source.
  # Borrowing Homebrew's build tied this formula to the interpreters Homebrew
  # happens to build numpy for, and when that set moved the formula named a
  # series the build no longer had: it could not install at all, while an
  # install that already existed lost the directory its `.pth` pointed at and
  # failed on `ModuleNotFoundError` at every launch. That build also charged
  # every install for a compiler toolchain and a BLAS, both of which this wheel
  # carries inside it; compiling numpy here would charge for the compiler
  # instead. `macosx_11_0` and `macosx_10_15` are the oldest systems the wheels
  # cover, so this reaches as far back as Homebrew itself does.
  resource "numpy" do
    on_arm do
      url "https://files.pythonhosted.org/packages/18/46/5d1c70b54257a56b3137d6fcc90c6db306f6177c02951eac7ebb42e7e1c7/numpy-2.5.5-cp314-cp314-macosx_11_0_arm64.whl",
          using: :nounzip
      sha256 "7ca51125c76817de53473dae31ddc17213776472761bea9cca68a1a0037a4827"
    end
    on_intel do
      url "https://files.pythonhosted.org/packages/6a/9a/f1493d897f51947644c45516ba63a67e66a7b06692f930fe37c58346cfbd/numpy-2.5.5-cp314-cp314-macosx_10_15_x86_64.whl",
          using: :nounzip
      sha256 "ab3ff087826c49d07953d0219eb00663ce5b1a0ef0a6b757e1ac041b09387428"
    end
  end

  resource "proxy-tools" do
    url "https://files.pythonhosted.org/packages/f2/cf/77d3e19b7fabd03895caca7857ef51e4c409e0ca6b37ee6e9f7daa50b642/proxy_tools-0.1.0.tar.gz"
    sha256 "ccb3751f529c047e2d8a58440d86b205303cf0fe8146f784d1cbcd94f0a28010"
  end

  resource "pyobjc-core" do
    url "https://files.pythonhosted.org/packages/a5/78/abc4ce5920305780aeb36b4067a86253378b36e29ba96673a3deb02eb03a/pyobjc_core-12.2.2.tar.gz"
    sha256 "3906452339cd06a3bb07df103c2511d4cb0f7a22d8771c0b802eba15d9a642b6"
  end

  resource "pyobjc-framework-cocoa" do
    url "https://files.pythonhosted.org/packages/75/76/49c6da2c6a831020b4854ba20079d5a1030474bffc776b7b73c2eeff8c15/pyobjc_framework_cocoa-12.2.2.tar.gz"
    sha256 "c96c0ef69a71afbbb0e6a7d594b455c5fe47d62e0db376ee7a2b4b828c16ace9"
  end

  resource "pyobjc-framework-quartz" do
    url "https://files.pythonhosted.org/packages/35/b1/426a37c7ae37280b3ffca2571fb48f211946aee2f4ca31a603ed1943c4a7/pyobjc_framework_quartz-12.2.2.tar.gz"
    sha256 "810f97b210cfd93704d240860286dfd6df09f9f1c52525fc5c2166723aea3f9e"
  end

  resource "pyobjc-framework-security" do
    url "https://files.pythonhosted.org/packages/c2/92/c304b7fc3a0fe7484a2a3cf25711e70c8fa2b6969d82f4010e35b9af2164/pyobjc_framework_security-12.2.2.tar.gz"
    sha256 "33efab1ff7d18570148f8f3ddd44eca305f733aee00b9115d5263bef81018f65"
  end

  resource "pyobjc-framework-uniformtypeidentifiers" do
    url "https://files.pythonhosted.org/packages/70/c6/31ac40c4d918baa36ca06d196bfec0f47f804a74684988cf424060469d98/pyobjc_framework_uniformtypeidentifiers-12.2.2.tar.gz"
    sha256 "12f8ba77dcc949ffb9f0f48743cae326aebec8e69cb1ac55a1d1e04dca7bd59a"
  end

  resource "pyobjc-framework-webkit" do
    url "https://files.pythonhosted.org/packages/6f/1f/766e338197f7051c25f23cb0d350caa88234b31c3a759127f2cbb67f3376/pyobjc_framework_webkit-12.2.2.tar.gz"
    sha256 "e5588df2a73b377b59a994cc2a78b467e4341f4e4d28b52e8671e21a2811d3c1"
  end

  resource "pywebview" do
    url "https://files.pythonhosted.org/packages/59/4a/05307135dafba67778669d194bd1a3822a7685ec9ee8a6d7e70856c1a551/pywebview-6.2.1.tar.gz"
    sha256 "71b7136752e40824655304d938efb62014218d1a90bd8e87e1cbdb1ce9c466af"
  end

  resource "typing-extensions" do
    url "https://files.pythonhosted.org/packages/f6/cc/6253133b5bb138fc3306cebfbda2c520f545d36b5be2c7255cc528bb45d6/typing_extensions-4.16.0.tar.gz"
    sha256 "dc983d19a509c94dba722ee6abd33940f7c05a89e243c47e907eb4db6f1a43e5"
  end

  def install
    # Every resource but numpy is a source archive, which is what Homebrew's
    # installer expects. numpy is held back from that pass and installed from
    # its wheel afterwards: `pip_install` appends a wheel's own filename only
    # for a `py3-none-any` one, and stages every other resource by unpacking
    # it — which would hand pip a directory that is not an installable tree.
    # `:nounzip` above keeps the wheel a file, and this hands it over as one.
    # The interpreter is not named again here. Homebrew finds the one this
    # formula depends on, and raises if there is more than one, so the series
    # is stated in exactly one place and a bump cannot land in half of them.
    venv = virtualenv_install_with_resources(without: "numpy")
    resource("numpy").stage do
      venv.pip_install Dir["*.whl"].fetch(0)
    end
  end

  test do
    # Not a smoke test of the window — this has no display and the application
    # says so. What is asserted is that the entry point is on the path, answers,
    # and reports the version this formula claims to have installed.
    assert_match "Open the DigLibrary window", shell_output("#{bin}/diglibrary --help")
    assert_match "Applications folder", shell_output("#{bin}/diglibrary make-icon --help")
    output = shell_output("#{libexec}/bin/python -c " \
                          "'from diglibrary.metadata.authentication import application_version;" \
                          "print(application_version())'")
    assert_equal version.to_s, output.strip
  end
end
