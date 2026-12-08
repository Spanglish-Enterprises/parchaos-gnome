# ==============================================================================
# ParchaOS (GNOME) desktop meta-package -- exists for exactly one reason:
# real end-user feedback (2026-09-23) that `dnf update` alone does NOT
# pick up packages added to this profile after a user's already installed
# it. That's correct, standard dnf behavior -- `update`/`upgrade` only
# touches packages already installed; it never installs something new
# just because it now exists in an enabled repo. This project's own ISO
# build (engine/build-iso.sh Phase 5) installs every
# profiles/parchaos/packages.sh entry as an individually, directly
# requested package -- there was no single thing tying them together
# that a later `dnf update` could expand.
#
# The fix is the standard RPM/dnf pattern for exactly this problem (the
# same shape as Debian/Ubuntu's `ubuntu-desktop`, or Fedora's own
# `@workstation-product-environment` comps group, just done as a plain
# meta-package instead of a comps group since this project's engine
# doesn't have comps.xml infrastructure and retrofitting one is a much
# bigger change than this deserves): a package with no real content of
# its own, just a `Requires:` line naming every package this profile
# ships. Once THIS package is installed on a real system, bumping its
# Release with an EXPANDED Requires: list (whenever a new package gets
# added to packages.sh) means a plain `sudo dnf update` on that real
# system will pull the new dependency in automatically as part of the
# same transaction that upgrades this package -- genuine "OTA blanket
# update" behavior, no manual `dnf install <new-package-name>` needed
# going forward.
#
# MAINTENANCE: whenever profiles/parchaos/packages.sh gains or loses an
# entry, update the Requires: list below to match and bump Release. The
# two lists are NOT auto-generated from each other (deliberately kept
# simple rather than adding build-pipeline machinery for this) -- it's
# on whoever edits packages.sh to keep this spec in sync, same as any
# other two-places-must-agree convention already in this project (e.g.
# a package's %files list vs. what it actually installs).
#
# Deliberately excludes PROFILE_NVIDIA_PACKAGES (akmod-nvidia and
# friends) -- those are opt-in via --nvidia at build time for a real
# hardware-dependent reason (no point requiring NVIDIA kernel modules on
# a machine that doesn't have an NVIDIA GPU), not part of "the desktop".
#
# Also deliberately excludes parchaos-gnome-calamares-config, even
# though it IS one of packages.sh's PROFILE_REPO_PACKAGES entries. Real
# bug found 2026-09-24 (see the project's development notes sibling
# incident, fixed here): parchaos-gnome-calamares-config Requires:
# calamares, and this meta-package used to Require:
# parchaos-gnome-calamares-config in turn. The Calamares-removal
# shellprocess step (parchaos-remove-calamares-app, the very last exec
# step of a fresh install -- see
# packaging/parchaos-gnome-calamares-config's settings.conf) runs
# `dnf -y remove calamares --noautoremove` to get rid of the installer
# app icon after a real disk install finishes. Because of the Requires
# chain above, that single removal cascaded through
# parchaos-gnome-calamares-config and then through THIS package too,
# silently deregistering parchaos-desktop itself on every fresh
# install (caught live on real hardware: `dnf remove calamares` pulled
# parchaos-desktop into the same removal transaction). Calamares and
# its config package are install-time-only tooling with no purpose on
# an installed system, so they don't belong in the OTA meta-package's
# Requires: list at all, unlike everything else here which the user
# actually keeps using after install.
# ==============================================================================

Name:           parchaos-desktop
Version:        2026.09.23
Release:        99%{?dist}
Summary:        ParchaOS (GNOME) desktop meta-package -- installing/updating this pulls in the full profile

License:        GPL-3.0-or-later
URL:            https://github.com/Spanglish-Enterprises/parchaos-gnome
# Desktop-wide ParchaOS preferences (visual style), read by the
# ParchaOS extensions and set from ParchaOS Settings.
Source0:        org.parchaos.desktop.gschema.xml
# Theme and extension-tuning defaults. Until 2026.09.23-22 only the ISO
# build (customize.sh) wrote these, so older installs never got changes.
Source1:        01-parchaos-theme
Source2:        02-parchaos-extensions-tuning
# Flathub as a static system remote (flatpak reads remotes.d), instead of
# a one-off `flatpak remote-add` in the ISO build.
Source3:        flathub.flatpakrepo
# Adds newly shipped default extensions to users who have their own
# enabled-extensions list (which otherwise hides new defaults forever).
Source4:        parchaos-extensions-migrate
Source5:        parchaos-extensions-migrate.service
# Repository priority so ParchaOS's patched Fedora packages aren't replaced
# by newer Fedora builds.
Source6:        80-parchaos-copr.repo
# Keeps the GTK, window and Shell themes matching light/dark and the style.
Source7:        parchaos-theme-sync
Source8:        parchaos-theme-sync.service
# Phone connection only on trusted networks (ticket #156).
Source30:       parchaos-phone-guard
Source31:       parchaos-phone-guard.service
# Safe mode: all extensions off for a boot that has parchaos.safe-mode on
# the kernel command line (ticket #115).
Source9:        parchaos-safe-mode
Source10:       parchaos-safe-mode.service
# Back off when gvfs-metadata crashes in a loop (ticket #206).
Source11:       10-parchaos-restart-limit.conf
Source90:       LICENSE
BuildArch:      noarch
Requires(post): dconf
Requires(postun): dconf
Requires:       flatpak
Requires:       python3-gobject
BuildRequires:  systemd-rpm-macros

Requires:       parcher
Requires:       parchaos-dock
Requires:       parchaos-global-menu
Requires:       parchaos-gtk-theme >= 2026.09.23-26
Requires:       parchaos-icon-theme >= 2026.09.23-25
Requires:       parchaos-gnome-plymouth-theme
Requires:       parchaos-gnome-wallpaper
Requires:       parchaos-keyboard-remap
Requires:       parchaos-cloud
Requires:       parchaos-app-store
Requires:       parchaos-focus-schedule
Requires:       parchaos-yin-yang
Requires:       parchaos-browser
Requires:       parchaos-app-renames
Requires:       parchaos-notification-position
Requires:       parchaos-magic-lamp-effect
Requires:       parchaos-wiggle
Requires:       parchaos-clipboard
Requires:       parchaos-dictation
Requires:       parchaos-speak
Requires:       parchaos-lookup
Requires:       parchaos-reader
Requires:       parchaos-widgets
Requires:       parchaos-automations
# Organisations' managed settings (ticket #168); idle until /etc/parchaos/policy.toml exists.
Requires:       parchaos-policy
# Send files to nearby computers and phones (LocalSend protocol), ticket #149.
Requires:       parchaos-nearby
# Ctrl+Alt+T translates the selection on this computer (ticket #152); the engine and
# models are added on first use, after asking.
Requires:       parchaos-translate
# Bring files and bookmarks from another computer (ticket #157).
Requires:       parchaos-bring
# Phone connection (ticket #156): GSConnect, KDE Connect for GNOME (GPL-2.0-or-later, in Fedora).
Requires:       gnome-shell-extension-gsconnect
# Not nautilus-gsconnect: it runs on nautilus-python 4.1, which needs the
# Nautilus 4.1 extension API (Nautilus 49+); Parcher is Nautilus 48 (API 4.0),
# so it only logged an error in every Parcher window. Removed on upgrade.
Obsoletes:      nautilus-gsconnect < 100
Obsoletes:      nautilus-python < 5
Requires:       parchaos-glass
Requires:       sushi
Requires:       parchaos-snapshots
Requires:       parchaos-ui-tune
Requires:       parchaos-gdm-logo
Requires:       parchaos-hblock
Requires:       parchaos-hanabi
Requires:       parchaos-desktop-icons
Requires:       parchaos-launcher
Requires:       parchaos-controls
Requires:       parchaos-settings
Requires:       parchaos-session
Requires:       parchaos-live-icons
Requires:       parchaos-release
Requires:       parchaos-updates
Requires:       parchaos-welcome
Requires:       parchaos-boot
Requires:       parchaos-whatsnew
Requires:       parchaos-desktop-schemas = %{version}-%{release}
# Apps people may not want (ticket #118): installed by default and on upgrade, but removing one
# (from Parcha Store or dnf) no longer removes this package, and dnf does not bring it back.
Recommends:     parchaos-sky
Recommends:     parchaos-gaming
Recommends:     parchaos-dev-tools
Recommends:     parchaos-image-search
Recommends:     parchaos-android
Recommends:     parchaos-assistant
Recommends:     parchaos-ambient

# TMOG is no longer part of ParchaOS; remove the launcher on update.
Obsoletes:      parchaos-tmog < 1.0.0-3

%description
A real, no-content meta-package: installing it (or updating it) simply
pulls in every package this ParchaOS GNOME profile ships, via a plain
Requires: list kept in sync with profiles/parchaos/packages.sh. Exists
so a plain `sudo dnf update` becomes a genuine "OTA" mechanism for this
project's own packages going forward -- without this, `dnf update`
never installs a package that's new since the user's own install, only
upgrades ones already present. See this spec's own banner comment for
the full reasoning and the maintenance rule (keep Requires: in sync
with packages.sh, bump Release on every change).

%package schemas
Summary:        ParchaOS desktop settings schema (org.parchaos.desktop)
Requires(post): glib2
Requires(postun): glib2

%description schemas
The org.parchaos.desktop GSettings schema: the visual style, session
restore, the Focus schedule and the launcher arrangement. Split out so
the packages that read it can require the version they need without
depending on the whole desktop meta-package.

%prep
cp -p %{SOURCE90} .

%build
%install
install -d %{buildroot}%{_sharedstatedir}/parchaos
install -Dm0644 %{SOURCE0} %{buildroot}%{_datadir}/glib-2.0/schemas/org.parchaos.desktop.gschema.xml
mkdir -p %{buildroot}%{_sysconfdir}/dconf/db/local.d
install -m0644 %{SOURCE1} %{SOURCE2} %{buildroot}%{_sysconfdir}/dconf/db/local.d/
install -Dm0644 %{SOURCE3} %{buildroot}%{_sysconfdir}/flatpak/remotes.d/flathub.flatpakrepo
install -Dm0755 %{SOURCE4} %{buildroot}%{_libexecdir}/parchaos-extensions-migrate
install -Dm0644 %{SOURCE6} %{buildroot}%{_datadir}/dnf5/repos.override.d/80-parchaos-copr.repo
install -Dm0755 %{SOURCE7} %{buildroot}%{_libexecdir}/parchaos-theme-sync
install -Dm0644 %{SOURCE8} %{buildroot}%{_userunitdir}/parchaos-theme-sync.service
install -Dm0755 %{SOURCE30} %{buildroot}%{_libexecdir}/parchaos-phone-guard
install -Dm0644 %{SOURCE31} %{buildroot}%{_userunitdir}/parchaos-phone-guard.service
install -Dm0644 %{SOURCE5} %{buildroot}%{_userunitdir}/parchaos-extensions-migrate.service
install -Dm0755 %{SOURCE9} %{buildroot}%{_libexecdir}/parchaos-safe-mode
install -Dm0644 %{SOURCE10} %{buildroot}%{_unitdir}/parchaos-safe-mode.service
install -Dm0644 %{SOURCE11} %{buildroot}%{_userunitdir}/gvfs-metadata.service.d/10-parchaos-restart-limit.conf
# Enabled by a packaged symlink (as the user units below are), not by
# %%systemd_post: that only enables on a first install, so an upgrade from a
# release without this unit would leave it off.
mkdir -p %{buildroot}%{_unitdir}/multi-user.target.wants
ln -s ../parchaos-safe-mode.service \
    %{buildroot}%{_unitdir}/multi-user.target.wants/parchaos-safe-mode.service
mkdir -p %{buildroot}%{_userunitdir}/graphical-session.target.wants
ln -s ../parchaos-extensions-migrate.service \
    %{buildroot}%{_userunitdir}/graphical-session.target.wants/parchaos-extensions-migrate.service
ln -s ../parchaos-theme-sync.service \
    %{buildroot}%{_userunitdir}/graphical-session.target.wants/parchaos-theme-sync.service
ln -s ../parchaos-phone-guard.service \
    %{buildroot}%{_userunitdir}/graphical-session.target.wants/parchaos-phone-guard.service
# Desktop defaults that must also reach existing installs over OTA
# (profiles/parchaos/customize.sh only affects freshly built ISOs).
# Default extensions for new user accounts. Previously written only by the
# ISO build (customize.sh), so older installs kept an outdated list. Plain
# (non-%%config) file so RPM replaces the old unowned copy on upgrade.
# hanabi-extension is installed but deliberately not enabled: with no
# video configured it fails and retries at every login.
# disable-extension-version-validation lets extensions whose metadata
# stops at an older GNOME version (e.g. notification-position) load.
cat > %{buildroot}%{_sysconfdir}/dconf/db/local.d/00-parchaos-extensions <<'DCONF'
[org/gnome/shell]
enabled-extensions=['parcha-dock@parchaos.org', 'parchaos-global-menu@parchaos.org', 'parchaos-launcher@parchaos.org', 'parchaos-controls@parchaos.org', 'parchaos-session@parchaos.org', 'parchaos-live-icons@parchaos.org', 'user-theme@gnome-shell-extensions.gcampax.github.com', 'xremap@k0kubun.com', 'appindicatorsupport@rgcjonas.gmail.com', 'blur-my-shell@aunetx', 'just-perfection-desktop@just-perfection', 'no-overview@fthx', 'notification-banner-reloaded@marcinjakubowski.github.com', 'compiz-alike-magic-lamp-effect@hermes83.github.com', 'wiggle@mechtifs', 'gnome-ui-tune@itstime.tech', 'ding@rastersoft.com', 'clipboard-indicator@tudmotu.com', 'wisp@epogonii.github.io', 'parchaos-dictation@parchaos.org', 'parchaos-speak@parchaos.org', 'parchaos-lookup@parchaos.org', 'parchaos-translate@parchaos.org', 'gsconnect@andyholmes.github.io', 'parchaos-widgets@parchaos.org']
disable-user-extensions=false
disable-extension-version-validation=true
DCONF

cat > %{buildroot}%{_sysconfdir}/dconf/db/local.d/05-parchaos-desktop <<'DCONF'
# GNOME hides "Log Out" from the system menu on single-user machines;
# a desktop OS should always offer it.
[org/gnome/shell]
always-show-log-out=true

# blur-my-shell's application blur draws a rectangular blurred copy of
# the wallpaper behind each window, with one fixed corner radius. Window
# radii differ per toolkit (libadwaita, GTK3, Chromium), so the blurred
# square showed outside the rounded top corners. Windows are fully
# opaque here (opacity=255), so the blur was only ever visible there.
[org/gnome/shell/extensions/blur-my-shell/applications]
blur=false
DCONF

%post
dconf update >/dev/null 2>&1 || :

%postun
dconf update >/dev/null 2>&1 || :

# A running shell keeps the old extension code when these files are replaced
# (ticket #169). Leave a marker once per transaction; the session extension
# tells a shell that started earlier to log out and back in.
%transfiletriggerin -- /usr/share/gnome-shell/extensions /usr/share/themes
cat >/dev/null
mkdir -p %{_sharedstatedir}/parchaos
touch %{_sharedstatedir}/parchaos/session-updated || :

# touchegg (installed by older ISOs) autostarts a client that retries
# its disabled daemon every 5 seconds all session; GNOME on Wayland
# has its own touchpad gestures. Hide the autostart entry, again after
# every touchegg update.
%triggerin -- touchegg
f=/etc/xdg/autostart/touchegg.desktop
if [ -f "$f" ] && ! grep -q '^Hidden=true' "$f"; then
    echo 'Hidden=true' >> "$f"
fi

%files schemas
%license LICENSE
%{_datadir}/glib-2.0/schemas/org.parchaos.desktop.gschema.xml

%files
%dir %{_sharedstatedir}/parchaos
%ghost %{_sharedstatedir}/parchaos/session-updated
%license LICENSE
%{_sysconfdir}/dconf/db/local.d/00-parchaos-extensions
%{_sysconfdir}/dconf/db/local.d/01-parchaos-theme
%{_sysconfdir}/dconf/db/local.d/02-parchaos-extensions-tuning
%{_sysconfdir}/flatpak/remotes.d/flathub.flatpakrepo
%{_libexecdir}/parchaos-extensions-migrate
%{_datadir}/dnf5/repos.override.d/80-parchaos-copr.repo
%{_libexecdir}/parchaos-theme-sync
%{_userunitdir}/parchaos-theme-sync.service
%{_userunitdir}/graphical-session.target.wants/parchaos-theme-sync.service
%{_libexecdir}/parchaos-phone-guard
%{_userunitdir}/parchaos-phone-guard.service
%{_userunitdir}/graphical-session.target.wants/parchaos-phone-guard.service
%{_userunitdir}/parchaos-extensions-migrate.service
%{_userunitdir}/graphical-session.target.wants/parchaos-extensions-migrate.service
%{_libexecdir}/parchaos-safe-mode
%{_unitdir}/parchaos-safe-mode.service
%{_unitdir}/multi-user.target.wants/parchaos-safe-mode.service
%dir %{_userunitdir}/gvfs-metadata.service.d
%{_userunitdir}/gvfs-metadata.service.d/10-parchaos-restart-limit.conf
%{_sysconfdir}/dconf/db/local.d/05-parchaos-desktop

%changelog
* Tue Dec 08 2026 ParchaOS packaging - 2026.09.23-99
- Ticket #206: user-service drop-in for gvfs-metadata.service. A crash loop
  (SIGBUS more than 20 times in 11 seconds on a full disk) now backs off:
  at most 5 starts in 60 seconds, 2 seconds between restarts.

* Sun Nov 15 2026 ParchaOS packaging - 2026.09.23-98
- Ticket #37: the ParchaOS repository follows the Fedora release
  (baseurl with $releasever in the dnf5 override). ISO installs had
  fedora-44 written into the repo file, so a 44 -> 45 upgrade failed.

* Sat Nov 14 2026 ParchaOS packaging - 2026.09.23-97
- Ticket #157: Requires parchaos-bring (Bring Your Stuff).

* Sat Nov 14 2026 ParchaOS packaging - 2026.09.23-96
- Ticket #152: Requires parchaos-translate (Translate Selection, Ctrl+Alt+T)
  and enables its extension for everyone.

* Sat Nov 14 2026 ParchaOS packaging - 2026.09.23-95
- Ticket #149: Requires parchaos-nearby (Nearby Devices: send files to nearby
  computers and phones from Parcher's Share button, and receive them).

* Sat Nov 14 2026 ParchaOS packaging - 2026.09.23-94
- Ticket #168: Requires parchaos-policy (one file sets and locks settings for a
  school or office; does nothing until /etc/parchaos/policy.toml exists).

* Sat Nov 14 2026 ParchaOS packaging - 2026.09.23-93
- Ticket #186: Requires parchaos-automations (the Automations app and the
  user service that runs them).

* Sat Nov 14 2026 ParchaOS packaging - 2026.09.23-92
- Ticket #165: desktop widgets on by default (parchaos-widgets) and the
  desktop-widgets and widgets-editing settings they use.

* Sat Nov 14 2026 ParchaOS packaging - 2026.09.23-91
- Ticket #156: drop nautilus-gsconnect again and remove it (and
  nautilus-python) on upgrade. nautilus-python 4.1 needs Nautilus 49's
  extension API; Parcher is Nautilus 48, so the menu never appeared and
  every Parcher start logged an error. Sending to the phone works from the
  phone connection's own menu.

* Fri Nov 13 2026 ParchaOS packaging - 2026.09.23-90
- Ticket #156: Requires nautilus-gsconnect, so Parcher's right-click menu
  has "Send to Mobile Device" (Parcher 48.7-40 provides nautilus-extensions
  for it).

* Fri Nov 13 2026 ParchaOS packaging - 2026.09.23-89
- Ticket #156: phone connection. Requires GSConnect and turns it on by default;
  parchaos-phone-guard (user service) lets it run only while it is turned
  on and the computer is on a network marked as trusted in ParchaOS
  Settings > Phone (phone-link, phone-trusted-networks).

* Fri Nov 13 2026 ParchaOS packaging - 2026.09.23-88
- Ticket #184: Requires parchaos-reader (Ctrl+Alt+R opens the selected text
  in Parcha Reader).

* Fri Nov 13 2026 ParchaOS packaging - 2026.09.23-87
- Ticket #180: Screen Lookup (Super+Shift+Space on the ParchaOS layout) is
  on by default. Requires parchaos-lookup.

* Fri Nov 13 2026 ParchaOS packaging - 2026.09.23-86
- Ticket #178: theme-sync copies theme assets that are new since an account
  was created (the new title buttons) into ~/.config/gtk-4.0, where GTK 4
  looks for them; nothing already there is changed.

* Fri Nov 13 2026 ParchaOS packaging - 2026.09.23-85
- Ticket #177: icon-style setting (standard, dark, glass, mono). theme-sync
  now follows GNOME's accent colour too: it switches GTK 3 to the theme
  copy in that colour and, with the mono icon style, the icons as well.

* Fri Nov 13 2026 ParchaOS packaging - 2026.09.23-84
- Ticket #154: focus-mode, focus-mode-apps and focus-mode-dark settings for focus modes (Work, Sleep, Personal).

* Tue Nov 10 2026 ParchaOS packaging - 2026.09.23-83
- Ticket #159: privacy-report setting (on by default), for the privacy report in ParchaOS Settings.

* Mon Nov 09 2026 ParchaOS packaging - 2026.09.23-82
- Ticket #183: ambient-sound, ambient-volume, ambient-tone and ambient-minutes settings; Recommends parchaos-ambient.

* Mon Nov 09 2026 ParchaOS packaging - 2026.09.23-81
- Ticket #176: new menu-bar-background setting (auto, clear, tinted, solid); auto is clear with the glass style and tinted with classic.

* Sun Nov 08 2026 ParchaOS packaging - 2026.09.23-80
- Ticket #122: Recommends parchaos-assistant (Parcha Assistant, Ctrl+Alt+Space).

* Sun Nov 08 2026 ParchaOS packaging - 2026.09.23-79
- Ticket #117: Recommends parchaos-android (Android Apps, opt-in Waydroid setup).

* Sun Nov 08 2026 ParchaOS packaging - 2026.09.23-78
- Ticket #118: Parcha Sky, Gaming, Install Developer Tools and Photo Search are Recommends instead of Requires, so removing one of them from Parcha Store no longer removes the desktop meta-package.

* Sun Nov 08 2026 ParchaOS packaging - 2026.09.23-77
- Ticket #201: Require parchaos-gaming (Gaming setup app, gamemode, gamescope, controller rules, Game Mode session).

* Fri Oct 02 2026 ParchaOS packaging - 2026.09.23-76
- Ticket #170: Require parchaos-whatsnew (what changed in this version, once after a major update).

* Fri Oct 02 2026 ParchaOS packaging - 2026.09.23-75
- Ticket #171: schema key glass-clarity (0 Clear .. 1 Tinted, default 0.35).

* Fri Oct 02 2026 ParchaOS packaging - 2026.09.23-74
- Ticket #192: Require parchaos-sky, Parcha Sky, the ParchaOS weather app (replaces GNOME Weather on the ISO; an installed GNOME Weather is left alone).

* Thu Oct 01 2026 ParchaOS packaging - 2026.09.23-73
- Ticket #148: new setting learn-usage (on): Control Center may keep a private record of which of its controls are used, to suggest them in Edit Controls; off deletes the record.

* Thu Oct 01 2026 ParchaOS packaging - 2026.09.23-72
- Ticket #135: the third-party glass extension (parchaos-glass-effects) is no longer required or enabled. Refractive glass is drawn by ParchaOS's own parchaos-glass, used by the session and Parcha Controls extensions; parchaos-theme-sync only keeps the switch consistent (Classic turns it off) and turns the dock's own blur off while it is on.

* Thu Oct 01 2026 ParchaOS packaging - 2026.09.23-71
- Ticket #135: the third-party glass extension's notification and popup glass is switched off in the refraction preset (it no longer draws anything with the preset).

* Thu Oct 01 2026 ParchaOS packaging - 2026.09.23-70
- Ticket #135: the third-party glass extension's dock glass is switched off in the refraction preset.

* Thu Oct 01 2026 ParchaOS packaging - 2026.09.23-69
- Ticket #148: removed the controls-menubar setting.

* Thu Oct 01 2026 ParchaOS packaging - 2026.09.23-67
- Ticket #135: the third-party glass extension's menu glass is switched off in the refraction preset, since menus use ParchaOS's own glass.

* Thu Oct 01 2026 ParchaOS packaging - 2026.09.23-66
- Ticket #135: Refraction preset tells the third-party glass extension to leave Control Center's menu alone (it draws its own glass now).

* Thu Oct 01 2026 ParchaOS packaging - 2026.09.23-65
- Ticket #148: refraction preset for Control Center: per-tile glass (apply to toggles), lighter tint, round tiles.

* Thu Oct 01 2026 ParchaOS packaging - 2026.09.23-64
- Ticket #148: Parcha Controls (with its Edit Controls button) now stays on in every style, including with refractive glass on; the standard Quick Settings glass is off.

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-63
- Ticket #148: new setting controls-sizes (the sizes chosen with Edit Controls).

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-62
- Ticket #20: parchaos-theme-sync switches refraction off whenever the style is Classic, and reacts to the style changing.

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-61
- Ticket #135: Refractive glass menu tint 0.6 and saturation 1.0 (neutral dark pane like the kit).

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-60
- Ticket #135: Refractive glass preset for menus follows the UI kit: 12 px corners, white text whatever the wallpaper (the extension's automatic dark/light text is off for menus), darker tint, more blur.

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-59
- Builds again (-58 failed: the marker directory was not created in the
  buildroot). The refractive glass preset also tightens menus and popovers
  (22 px corners, dark tint, no springing) instead of the 60 px bubble.
- Ticket #135: parchaos-theme-sync now points an account's ~/.config/gtk-4.0
  stylesheets at the ParchaOS theme that matches the style and light/dark
  setting. They were frozen copies of the dark glass theme, so libadwaita apps
  ignored Classic and light mode. A stylesheet of the user's own is left alone.

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-58
- After an update that replaces shell extensions or themes, leave a marker
  the session extension turns into a "log out and back in" notice. A running
  shell keeps the old code, and owners saw the wallpaper and menu bar vanish
  mid-upgrade.

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-57
- Ticket #162: read the selected text aloud (Ctrl+Alt+S). Requires parchaos-speak
  and enables its extension by default.

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-56
- Changelog header fixed (the last releases were built with it garbled).

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-55
- Ticket #148: new keys controls-order and controls-hidden (Edit Controls).

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-54
- Quick Preview (ticket): Requires sushi, the file previewer Parcher calls when Space
  is pressed on a file.

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-53
- Ticket #123: Requires parchaos-image-search (photo search, off until turned on in
  ParchaOS Settings).

* Wed Sep 30 2026 ParchaOS packaging - 2026.09.23-52
- Ticket #135: new org.parchaos.desktop key glass-effects (off by default).
  parchaos-theme-sync turns the optional glass-effects extension on and
  Parcha Controls off (and back) when it changes. Requires
  parchaos-glass-effects.

* Tue Sep 29 2026 ParchaOS packaging - 2026.09.23-51
- Ticket #119: voice dictation (Ctrl+Alt+D). Requires parchaos-dictation
  and enables its extension by default; the speech engine and model
  download on first use.
* Tue Sep 29 2026 ParchaOS packaging - 2026.09.23-50
- Ticket #116: snapshots. Requires parchaos-snapshots and turns its top-bar
  menu on by default (existing accounts get it at next login).
* Tue Sep 29 2026 ParchaOS packaging - 2026.09.23-49
- Ticket #79: folder colours. New org.parchaos.desktop key folder-colour
  (passion by default) and parchaos-theme-sync switches the icon theme to
  the matching dark or light colour variant. The default colour changes
  nothing for existing accounts.
* Tue Sep 29 2026 ParchaOS packaging - 2026.09.23-48
- Ticket #124: clipboard history. Requires parchaos-clipboard and turns its
  extension on by default (existing accounts get it at next login through
  parchaos-extensions-migrate).
* Tue Sep 29 2026 ParchaOS packaging - 2026.09.23-47
- parchaos-extensions-migrate clears GNOME Shell's crash guard
  (disable-user-extensions) at login unless booted in safe mode. A shell
  crash during login left a desktop with no menu bar, dock or launcher.
* Tue Sep 29 2026 ParchaOS packaging - 2026.09.23-46
- parchaos-theme-sync recolors an older account's ~/.config/gtk-4.0 window
  buttons with the helper from parchaos-gtk-theme (ticket #111).
* Tue Sep 29 2026 ParchaOS packaging - 2026.09.23-45
- Rebuild safe mode (ticket #115); the version shipped in -40 could not work,
  found by checking the installed files on a real desktop:
  * it was a *user* unit -- it can't order against gdm.service, runs only
    after login (the thing that is broken), needs root to write /etc/dconf,
    and wasn't enabled anywhere;
  * its trigger was /run/parchaos-safe-mode, and /run is a tmpfs wiped on
    every boot, so "touch the marker, then reboot" always lost it;
  * once triggered there was no way back.
  Now: a system service, enabled by a packaged multi-user.target.wants
  symlink, running /usr/libexec/parchaos-safe-mode on every boot before the
  display manager. Booting with `parchaos.safe-mode` on the kernel command
  line (GRUB: press e, append it to the linux line, Ctrl-X) writes a locked
  empty enabled-extensions override; a boot without it removes the override
  again. Sandbox-tested (on/off/idempotent/look-alike word/unreadable
  cmdline; the generated override compiles with dconf). Not yet proven
  across a real reboot with the flag.
* Tue Sep 29 2026 ParchaOS packaging - 2026.09.23-44
- theme-sync (ticket #100): a private ~/.themes or ~/.icons copy of an old
  MacTahoe* name no longer stops the migration. Found on real hardware
  after upgrading from COPR: the first version left such a copy alone as
  "the user's own choice", but the only such copies are the ones useradd
  made from /etc/skel at account creation, so the migration did nothing
  for anyone whose account came from the installer -- gtk-theme, window
  theme and Shell theme all kept pointing at the stale copy, which also
  hid every later theme update (the ticket #113 dock artwork never
  appeared). The old files stay in place, just unused.
* Mon Sep 28 2026 ParchaOS packaging - 2026.09.23-43
- Require parchaos-dev-tools and parchaos-app-store in meta-package
  to align with profiles/parchaos/packages.sh (tickets #121, #125).
* Sun Sep 27 2026 ParchaOS packaging - 2026.09.23-42
- theme-sync: migrate stored MacTahoe* theme values to ParchaOS* (ticket
  #100). Existing accounts kept the pre-rename name in their own dconf,
  which no longer matches any shipped dir; only values that no longer
  resolve are rewritten, so a user's own MacTahoe install is left alone.
* Sun Sep 27 2026 ParchaOS packaging - 2026.09.23-41
- Require parchaos-updates so the update-checking timer reaches existing
  installs on dnf update.
* Sun Sep 27 2026 ParchaOS packaging - 2026.09.23-40
- Add parchaos-safe-mode: a oneshot service that disables all ParchaOS
  extensions when /run/parchaos-safe-mode exists, so a broken update
  that crashes GNOME Shell can be recovered from a stock desktop.
* Sun Sep 27 2026 ParchaOS packaging - 2026.09.23-39
- Add a favorite-apps dconf default so Parcha Browser appears in the dock
  on fresh installs (previously only the live session set this).
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-38
- Ship the license text (%license) with an accurate SPDX License tag.
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-37
- Drop TMOG: no longer part of ParchaOS; Obsoletes parchaos-tmog so
  existing installs remove it.
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-36
- Turn off Just Perfection's support pop-up, which showed donation
  buttons on new installs and extension updates.
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-35
- Default to GNOME's Adwaita cursors.
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-34
- Require parchaos-boot, so kernel updates reach the boot menu on
  existing installs.
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-33
- Move the org.parchaos.desktop schema into a parchaos-desktop-schemas
  subpackage that other packages can require.
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-32
- Add parchaos-theme-sync, a user service that switches the GTK, window
  and Shell themes between ParchaOS Light and Dark (solid for Classic)
  whenever light/dark or the style changes. Fix a stale comment about
  location.
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-31
- Require parchaos-welcome (first-login assistant). Location services
  default to off; the welcome asks.
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-30
- Schema: add launcher-order (the launcher's arrangement).
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-29
- Check the ParchaOS repository for updates every 6 hours like Fedora's
  updates (it used dnf's 48-hour default), so new releases show up in
  the app store promptly.
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-28
- Require parcher (the file manager package, renamed from parchaos-
  finder).
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-27
- Schema: add focus-schedule, focus-start and focus-end (scheduled Do
  Not Disturb).
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-26
- Hide touchegg's autostart entry (installed by older ISOs; its client
  retried a disabled daemon every 5 seconds).
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-25
- Require parchaos-release (os-release branding that survives Fedora updates).
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-24
- Prefer the ParchaOS repository over Fedora's for same-name packages (dnf priority 90), so the patched GNOME Settings isn't replaced by newer Fedora builds.
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-23
- Turn on newly added ParchaOS extensions for users with their own extension list (parchaos-extensions-migrate user service, once per extension).
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-22
- Ship the theme (01-parchaos-theme) and extension tuning (02-parchaos-extensions-tuning) dconf defaults and a static Flathub remote, previously written only by the ISO build.
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-21
- Require and enable parchaos-live-icons (live Clock and Calendar icons).
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-20
- Schema: add restore-session (default on).
- Require and enable parchaos-session (session restore).
* Sat Sep 26 2026 ParchaOS packaging - 2026.09.23-19
- Add the org.parchaos.desktop schema with the "style" key (glass or
  classic) that ParchaOS's extensions follow.
* Fri Sep 25 2026 ParchaOS packaging - 2026.09.23-18
- Require parchaos-settings (ParchaOS Settings app).
* Fri Sep 25 2026 ParchaOS packaging - 2026.09.23-17
- Ship the default enabled-extensions list (00-parchaos-extensions),
  previously written only by the ISO build: older installs gave new user
  accounts just the dock, global menu and theme. customize.sh no longer
  writes it.
* Fri Sep 25 2026 ParchaOS packaging - 2026.09.23-16
- Require parchaos-controls, the new Parcha Controls control center.
* Fri Sep 25 2026 ParchaOS packaging - 2026.09.23-15
- Require parchaos-launcher, the new full-screen app launcher.
* Fri Sep 25 2026 ParchaOS packaging - 2026.09.23-14
- Turn off blur-my-shell application blur: its rectangular blur showed
  behind the rounded top corners of windows (worst in Chromium).
* Fri Sep 25 2026 ParchaOS packaging - 2026.09.23-13
- Drop pafari: Parcha Browser replaces it (and Obsoletes it).
* Fri Sep 25 2026 ParchaOS packaging - 2026.09.23-12
- Ship a dconf default so existing installs get it over OTA:
  always-show-log-out=true (GNOME hides Log Out on single-user machines;
  found when the user couldn't find a way to log out).
* Fri Sep 25 2026 ParchaOS packaging - 2026.09.23-11
- Require parchaos-keyboard-remap, the new name of parchaos-macos-remap.
* Fri Sep 25 2026 ParchaOS packaging - 2026.09.23-10
- Added Requires: parchaos-desktop-icons -- real Desktop Icons NG,
  closing another gap from the earlier Pulsar-config extension diff.
* Thu Sep 24 2026 ParchaOS packaging - 2026.09.23-9
- Added Requires: parchaos-hanabi -- the third and final phase3-scoped
  "bigger feature" gap, real live/video wallpaper for GNOME Wayland.
* Thu Sep 24 2026 ParchaOS packaging - 2026.09.23-8
- Added Requires: parchaos-hblock -- real, independent hosts-file
  ad-blocker, one of the phase3-scoped "bigger feature" gaps that
  doesn't depend on Inled's licensing answer.
* Thu Sep 24 2026 ParchaOS packaging - 2026.09.23-7
- Added Requires: parchaos-gdm-logo -- real user feedback, GDM login
  screen still showed Fedora's logo.
* Thu Sep 24 2026 ParchaOS packaging - 2026.09.23-6
- Added Requires: parchaos-magic-lamp-effect, parchaos-wiggle,
  parchaos-ui-tune -- three more real, licensed extensions matching
  Pulsar OS's own config.
* Thu Sep 24 2026 ParchaOS packaging - 2026.09.23-5
- Added Requires: parchaos-notification-position (real user priority
  request), packaging/parchaos-notification-position/.
* Thu Sep 24 2026 ParchaOS packaging - 2026.09.23-4
- Added Requires: parchaos-app-renames (packaging/parchaos-app-renames/),
  the new Loupe/Clocks/Geary display-name overrides.
* Thu Sep 24 2026 ParchaOS packaging - 2026.09.23-3
- Added Requires: parchaos-browser (packaging/parchaos-browser/), the
  new Chromium-based browser rebrand added to packages.sh.
* Thu Sep 24 2026 ParchaOS packaging - 2026.09.23-2
- Dropped Requires: parchaos-gnome-calamares-config. Real bug found on
  real hardware: it cascade-removed this whole meta-package (and
  parchaos-gnome-calamares-config itself) the moment a fresh install's
  finalize step ran `dnf remove calamares`, since calamares config
  Requires calamares. Install-time-only tooling doesn't belong in this
  meta-package's Requires: list. See the banner comment above.
* Wed Sep 23 2026 ParchaOS packaging - 2026.09.23-1
- Initial package, in direct response to real user feedback that
  `dnf update` alone doesn't pick up newly-added ParchaOS packages.
  Requires: list matches profiles/parchaos/packages.sh's
  PROFILE_REPO_PACKAGES as of this date (14 packages).
