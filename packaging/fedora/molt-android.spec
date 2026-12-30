# Fedora package. Build it with packaging/fedora/build.sh on Fedora.
# One package serves every Fedora release. Files in site-packages would tie it to the Python of one release (3.14 in Fedora 44, 3.15 in
# Fedora 45), and dnf would refuse it on the other. So the program lies in /usr/share/molt, and Release has no dist tag.
%{!?molt_version: %global molt_version 0.0.0}

Name:           molt-android
Version:        %{molt_version}
Release:        1
Summary:        Turns off bloatware on Android devices over ADB, with undo
License:        GPL-3.0-or-later AND OFL-1.1 AND MIT
URL:            https://github.com/kapoyhimousername/molt
Source0:        molt.tar.gz
BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  desktop-file-utils
Requires:       python3-pyside6
Requires:       qt6-qtdeclarative
Requires:       hicolor-icon-theme
# Molt downloads the newest ADB from Google on request. The package of Fedora works too.
Recommends:     android-tools
# The window runs on Wayland by itself. Older versions of Qt keep that part in a package of its own.
Recommends:     qt6-qtwayland
# notify-send tells the user at the end of a run when the window is in the background.
Recommends:     libnotify

%description
Molt turns off, silences, limits or uninstalls preinstalled apps on Android phones and tablets without root.
Every change has an undo line on the disk before it is made.

%prep
%autosetup -n molt

%build
# Nothing to build. The program is Python and QML.

%install
install -d %{buildroot}%{_datadir}/molt %{buildroot}%{_bindir}
cp -r src/molt %{buildroot}%{_datadir}/molt/
find %{buildroot}%{_datadir}/molt -name __pycache__ -prune -exec rm -rf {} +
start() {
  printf '#!/usr/bin/python3\nimport sys\nsys.path.insert(0, "%{_datadir}/molt")\nfrom %s import main\nsys.exit(main())\n' "$2" > "%{buildroot}%{_bindir}/$1"
  chmod 755 "%{buildroot}%{_bindir}/$1"
}
start molt molt.core
start molt-window molt.gui.app
# Bytecode for the Python of the build. A Fedora release with another Python ignores it and compiles at the start.
%py_byte_compile %{python3} %{buildroot}%{_datadir}/molt
desktop-file-install --dir %{buildroot}%{_datadir}/applications packaging/fedora/molt.desktop
for s in 16 24 32 48 64 96 256 512; do
  install -Dm644 src/molt/data/brand/app/molt-$s.png %{buildroot}%{_datadir}/icons/hicolor/${s}x${s}/apps/molt.png
done

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/molt.desktop

%files
%license LICENSE
%doc README.md THIRD_PARTY_NOTICES.md
%{_datadir}/molt/
%{_bindir}/molt
%{_bindir}/molt-window
%{_datadir}/applications/molt.desktop
%{_datadir}/icons/hicolor/*/apps/molt.png
