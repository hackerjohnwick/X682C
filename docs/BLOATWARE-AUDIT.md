# X682C bloatware and system-package audit

Device: Infinix HOT 10 X682C, stock Android 10 V366, build
`X682C-H694CD-Q-GL-220729V366`. Generated 2026-12-01 from the live phone.

Installed packages: 251. Binder services: 190. Third-party packages: 2
(`com.google.android.apps.docs`, `com.transsion.compass`).

No root is required for this audit. `pm disable-user --user 0` and
`pm uninstall --user 0` are reversible with `cmd package install-existing`.
Disable first, reboot, test, then uninstall only if nothing breaks.

Recommendation codes:

- **PURGE** — safe for user 0 on this build; ads, telemetry, redundant apps,
  factory/test tools.
- **CAUTION** — may remove a feature, hardware integration, or vendor cross-link.
- **KEEP** — do not remove; boot, telephony, setup, permissions, keyboard,
  launcher, or only-app-for-a-task.

Color column:

- **🟢** — purge does not crash the system; you may lose an optional
  app or feature.
- **🟡** — normal phone operation or the only app for a core
  task; not spyware/adware, but removing it breaks calls, SMS, camera, keyboard,
  launcher, GPS, IMS, or similar.
- **🔴** — removal can bootloop or crash system/framework/UI.

## OEM, Google, MediaTek, carrier, factory packages

| # | Package | Purpose | Purge? | Color |
|---:|---|---|---|---|
| 1 | `com.google.android.gms` | Play services: auth, location, FCM push, Play Integrity | KEEP | 🔴 |
| 2 | `com.google.android.gsf` | Legacy Google Services Framework used by GMS | KEEP | 🔴 |
| 3 | `com.google.android.gms.location.history` | Google Location History stub | PURGE | 🟢 |
| 4 | `com.google.android.googlequicksearchbox` | Google app: Search, Assistant, Discover, voice | CAUTION | 🟢 |
| 5 | `com.google.android.ext.services` | Mainline ExtServices: notification ranking, autofill matching | KEEP | 🔴 |
| 6 | `com.google.android.ext.shared` | Shared library for ExtServices | KEEP | 🔴 |
| 7 | `com.google.android.overlay.modules.ext.services` | RRO config for ExtServices | KEEP | 🔴 |
| 8 | `com.google.android.permissioncontroller` | Runtime permission UI and state | KEEP | 🔴 |
| 9 | `com.google.android.overlay.modules.permissioncontroller` | Config overlay for permission controller | CAUTION | 🟢 |
| 10 | `com.google.android.overlay.modules.permissioncontroller.forframework` | Incident-report approver config | CAUTION | 🟢 |
| 11 | `com.google.android.overlay.gmsconfig` | GMS config: scan-for-location, WebView, BT | CAUTION | 🟢 |
| 12 | `com.google.android.overlay.gmsgsaconfig` | Sets Google app as default assistant | CAUTION | 🟢 |
| 13 | `com.google.android.modulemetadata` | Mainline module list metadata | KEEP | 🔴 |
| 14 | `com.google.android.configupdater` | TLS pins, premium-SMS codes, APN/carrier, emergency numbers | CAUTION | 🟢 |
| 15 | `com.google.android.packageinstaller` | APK installer and install-time permission UI | KEEP | 🔴 |
| 16 | `com.google.android.webview` | System WebView provider | KEEP | 🟡 |
| 17 | `com.google.android.documentsui` | System file picker (Storage Access Framework) | KEEP | 🟡 |
| 18 | `com.google.android.setupwizard` | First-boot and account setup | KEEP | 🟡 |
| 19 | `com.google.android.onetimeinitializer` | One-time post-setup init | PURGE | 🟢 |
| 20 | `com.google.android.partnersetup` | Partner provisioning/account integration | PURGE | 🟢 |
| 21 | `com.google.android.feedback` | Crash/feedback upload to Google | PURGE | 🟢 |
| 22 | `com.google.android.printservice.recommendation` | Suggests print services | PURGE | 🟢 |
| 23 | `com.google.android.tts` | Google TTS; only TTS engine | CAUTION | 🟢 |
| 24 | `com.google.android.marvin.talkback` | Accessibility screen reader | CAUTION | 🟢 |
| 25 | `com.google.android.inputmethod.latin` | Gboard; only keyboard | KEEP | 🟡 |
| 26 | `com.google.android.ims` | Carrier Services: RCS and carrier IMS helpers | CAUTION | 🟡 |
| 27 | `com.google.android.syncadapters.contacts` | Google Contacts sync | CAUTION | 🟢 |
| 28 | `com.google.android.syncadapters.calendar` | Google Calendar sync | CAUTION | 🟢 |
| 29 | `com.google.android.apps.messaging` | Google Messages; only SMS/MMS/RCS UI | KEEP | 🟡 |
| 30 | `com.google.android.apps.docs` | Drive client (third-party) | PURGE | 🟢 |
| 31 | `com.google.android.apps.maps` | Maps client | PURGE | 🟢 |
| 32 | `com.google.android.apps.restore` | Restore-from-backup during setup | PURGE | 🟢 |
| 33 | `com.google.android.apps.wellbeing` | Digital Wellbeing: usage stats, app timers | PURGE | 🟢 |
| 34 | `com.google.android.apps.youtube.music` | YouTube Music | PURGE | 🟢 |
| 35 | `com.google.android.gm` | Gmail | PURGE | 🟢 |
| 36 | `com.google.android.youtube` | YouTube | PURGE | 🟢 |
| 37 | `com.google.android.projection.gearhead` | Android Auto | PURGE | 🟢 |
| 38 | `com.android.chrome` | Chrome browser | PURGE | 🟢 |
| 39 | `com.android.vending` | Google Play Store | KEEP | 🟢 |
| 40 | `com.facebook.appmanager` | Facebook app manager/updater | PURGE | 🟢 |
| 41 | `com.facebook.services` | Facebook background service stub | PURGE | 🟢 |
| 42 | `com.facebook.system` | Facebook App Installer stub | PURGE | 🟢 |
| 43 | `com.fpsensor.fpSensorExtensionSvc2` | Fingerprint sensor extension/test service | CAUTION | 🟡 |
| 44 | `com.funbase.xradio` | FunBase FM tuner backend | CAUTION | 🟢 |
| 45 | `com.gallery20` | AI Gallery; only gallery/photo viewer | CAUTION | 🟡 |
| 46 | `com.hoffnung` | TPMS telemetry hub; hosts `com.transsion.dataservice` | KEEP | 🔴 |
| 47 | `com.idea.questionnaire` | OS feedback questionnaire | PURGE | 🟢 |
| 48 | `com.infinix` | XOS launcher resource package | KEEP | 🔴 |
| 49 | `com.infinix.xshare` | XShare file transfer (ads) | PURGE | 🟢 |
| 50 | `com.kikaoem.qisiemoji.inputmethod.cy.se` | Kika emoji keyboard (IME) | CAUTION | 🟢 |
| 51 | `com.rlk.mi` | XAccount provider (Transsion ID) | CAUTION | 🟢 |
| 52 | `com.rlk.weathers` | Daily Weather (ads, trackers) | PURGE | 🟢 |
| 53 | `com.scorpio.securitycom` | SecurityCom vendor plugin | CAUTION | 🔴 |
| 54 | `com.sh.smart.caller` | SmartCaller = stock dialer/phone UI | KEEP | 🟡 |
| 55 | `com.swfp.factory` | Fingerprint factory test (HIDL) | PURGE | 🟢 |
| 56 | `com.cdfinger.factorytest` | CDFinger fingerprint factory test | PURGE | 🟢 |
| 57 | `com.debug.loggerui` | MediaTek debug logger UI | PURGE | 🟢 |
| 58 | `com.theme.icondefaultshape` | Default icon-shape overlay | PURGE | 🟢 |
| 59 | `com.xtsapp.coolvideo` | CoolVideo player | PURGE | 🟢 |
| 60 | `com.zaz.translate` | Hi Translate (trackers) | PURGE | 🟢 |
| 61 | `net.bat.store` | AHA Games store (ads, popups) | PURGE | 🟢 |
| 62 | `com.transsion.aftersalecalibrationtool` | After-sales camera calibration | PURGE | 🟢 |
| 63 | `com.transsion.agingfunction` | Factory aging/burn-in test; CVE-2024-10576 reset vector | PURGE | 🟢 |
| 64 | `com.transsion.applock` | App Lock priv-app; removal can break recents | CAUTION | 🟡 |
| 65 | `com.transsion.batterylab` | Battery & Power Saving Settings section | CAUTION | 🟢 |
| 66 | `com.transsion.batterylab.icon` | Power Marathon icon only | PURGE | 🟢 |
| 67 | `com.transsion.calculator` | Stock calculator (telemetry) | PURGE | 🟢 |
| 68 | `com.transsion.calendar` | Stock calendar; only calendar UI | CAUTION | 🟡 |
| 69 | `com.transsion.camera` | Stock camera; no other camera app | KEEP | 🟡 |
| 70 | `com.transsion.carlcare` | After-sales app (trackers) | PURGE | 🟢 |
| 71 | `com.transsion.chromecustomization` | Chrome homepage/bookmark preload, ad ID | PURGE | 🟢 |
| 72 | `com.transsion.compass` | Compass app (third-party install) | PURGE | 🟢 |
| 73 | `com.transsion.datatransfer` | Backup & Restore / phone clone | PURGE | 🟢 |
| 74 | `com.transsion.defaultwallpaperoverlay` | Default wallpaper overlay | CAUTION | 🟢 |
| 75 | `com.transsion.deskclock` | Alarm/clock; only clock UI | CAUTION | 🟡 |
| 76 | `com.transsion.dtsaudio` | DTS sound effects | PURGE | 🟢 |
| 77 | `com.transsion.faceid` | Face unlock core | KEEP | 🟡 |
| 78 | `com.transsion.faceidsub` | Face unlock helper | CAUTION | 🟡 |
| 79 | `com.transsion.filemanagerx` | File Manager (trackers) | PURGE | 🟢 |
| 80 | `com.transsion.fmradio` | FM radio UI | PURGE | 🟢 |
| 81 | `com.transsion.health` | Step/health app, Firebase telemetry | PURGE | 🟢 |
| 82 | `com.transsion.magazineservice` | Magazine lockscreen content | PURGE | 🟢 |
| 83 | `com.transsion.magicfont` | Font installer; only custom-font path | CAUTION | 🟢 |
| 84 | `com.transsion.magicshow` | Video player (ads) | PURGE | 🟢 |
| 85 | `com.transsion.manualguide` | User manual viewer | PURGE | 🟢 |
| 86 | `com.transsion.microintelligence` | Raise-to-wake/tap-to-wake/gesture hooks | CAUTION | 🟡 |
| 87 | `com.transsion.nephilim` | Per-game quality settings | PURGE | 🟢 |
| 88 | `com.transsion.notebook` | Notepad | PURGE | 🟢 |
| 89 | `com.transsion.os.typeface` | FontManager priv-app | CAUTION | 🟢 |
| 90 | `com.transsion.overlaysuw` | XOS OOBE/setup wizard | KEEP | 🟡 |
| 91 | `com.transsion.phonemanager` | HiManager/Phone Master services | PURGE | 🟢 |
| 92 | `com.transsion.phonemaster` | Phone Master UI (ads, many perms) | PURGE | 🟢 |
| 93 | `com.transsion.plat.appupdate` | App Update for Palm Store apps | PURGE | 🟢 |
| 94 | `com.transsion.powercenter` | Power UI: ultra saving, WhatsApp mode | CAUTION | 🟢 |
| 95 | `com.transsion.repaircard` | E-warranty card | PURGE | 🟢 |
| 96 | `com.transsion.screenrecord` | Screen recorder | PURGE | 🟢 |
| 97 | `com.transsion.screenshot` | Screenshot capture/editor service | CAUTION | 🟡 |
| 98 | `com.transsion.smartpanel` | Smart Panel sidebar/game mode | PURGE | 🟢 |
| 99 | `com.transsion.soundrecorder` | Sound recorder (telemetry) | PURGE | 🟢 |
| 100 | `com.transsion.statisticalsales` | Sales/usage statistics uploader | PURGE | 🟢 |
| 101 | `com.transsion` | Second package from `SysStasl.apk`; unlock-related inference | CAUTION | 🔴 |
| 102 | `com.transsion.systemupdate` | FOTA updater | CAUTION | 🟢 |
| 103 | `com.transsion.theme.icon` | OSIcon icon-pack provider | CAUTION | 🟢 |
| 104 | `com.transsion.trancare` | Telemetry upload (IMEI, app list) | PURGE | 🟢 |
| 105 | `com.transsion.tsdsmartcomm` | Smart call/SMS enrichment service | CAUTION | 🟢 |
| 106 | `com.transsion.videocallenhancer` | WhatsApp video-call beauty effect | PURGE | 🟢 |
| 107 | `com.transsion.wifiplaytogether` | YoParty Wi-Fi multi-speaker | PURGE | 🟢 |
| 108 | `com.transsion.XOSLauncher` | Home launcher and recents | KEEP | 🟡 |
| 109 | `com.transsnet.store` | Palm Store app store | PURGE | 🟢 |
| 110 | `com.trassion.infinix.xclub` | XClub community/store | PURGE | 🟢 |
| 111 | `com.tsapps.xkit` | XOS system toolkit/diagnostics | PURGE | 🟢 |
| 112 | `com.xui.xhide` | Hidden apps/vault; fingerprint shortcut | CAUTION | 🟡 |
| 113 | `com.verizon.remoteSimlock` | Verizon remote SIM-lock service; unused | PURGE | 🟢 |
| 114 | `com.westalgo.factorycamera` | Westalgo camera calibration | PURGE | 🟢 |
| 115 | `android.autoinstalls.config.transsion.device` | Play Auto Install config; silently installs partner apps | PURGE | 🟢 |
| 116 | `com.mediatek.atmwifimeta` | Wi-Fi ATE/metadata test | PURGE | 🟢 |
| 117 | `com.mediatek.autobootcontroller` | Scheduled power on/off backend | PURGE | 🟢 |
| 118 | `com.mediatek.autodialer` | MediaTek autodial helper (STK/USSD) | PURGE | 🟢 |
| 119 | `com.mediatek.batterywarning` | Battery temperature/low warnings | CAUTION | 🟡 |
| 120 | `com.mediatek.callrecorder` | MediaTek call recording + dialer hook | KEEP | 🔴 |
| 121 | `com.mediatek.capctrl.service` | MediaTek capability control (telephony/radio) | KEEP | 🔴 |
| 122 | `com.mediatek.emcamera` | Engineering camera test | PURGE | 🟢 |
| 123 | `com.mediatek.engineermode` | EngineerMode service menus | PURGE | 🟢 |
| 124 | `com.mediatek.frameworkresoverlay` | Vendor framework RRO (AOD, power) | KEEP | 🔴 |
| 125 | `com.mediatek.gba` | GBA bootstrap auth for carrier IMS | CAUTION | 🟡 |
| 126 | `com.mediatek.gnssdebugreport` | GNSS debug reporting | PURGE | 🟢 |
| 127 | `com.mediatek.gnss.nonframeworklbs` | Non-framework LBS/SUPL helper | PURGE | 🟢 |
| 128 | `com.mediatek.ims` | MediaTek IMS stack | KEEP | 🟡 |
| 129 | `com.mediatek.lbs.em2.ui` | LocationEM2 GPS test UI | PURGE | 🟢 |
| 130 | `com.mediatek.location.lppe.main` | LPPeService: LTE positioning/emergency location | CAUTION | 🟡 |
| 131 | `com.mediatek.mdmconfig` | MDM config stub | PURGE | 🟢 |
| 132 | `com.mediatek.mdmlsample` | MDM debug sample | PURGE | 🟢 |
| 133 | `com.mediatek.omacp` | OMA client provisioning (carrier APN via SMS) | PURGE | 🟢 |
| 134 | `com.mediatek.schpwronoff` | Scheduled power on/off | PURGE | 🟢 |
| 135 | `com.mediatek.security` | NetworkDataController per-app network control | CAUTION | 🟢 |
| 136 | `com.mediatek.security.service` | NetworkDataControllerService | CAUTION | 🟢 |
| 137 | `com.mediatek.sensorhub.ui` | SensorHub settings/test UI | PURGE | 🟢 |
| 138 | `com.mediatek.simprocessor` | SIM contact import | CAUTION | 🟢 |
| 139 | `com.mediatek.telephony` | MtkTelephonyAssist: SIM/subscription APIs | KEEP | 🟡 |
| 140 | `com.mediatek.ygps` | YGPS GPS test | PURGE | 🟢 |
| 141 | `com.reallytek.wg` | SemiAutoMidtest factory station app | PURGE | 🟢 |

## AOSP / Android framework packages — all KEEP

These are Android 10 modules, providers, overlays, or system UI. Removing them
is not a debloat win; several are boot-critical.

| Color | AOSP packages |
|---|---|
| 🔴 | `com.android.systemui`, `com.android.settings`, `com.android.phone`, `com.android.server.telecom`, `com.android.shell`, `com.android.bluetooth`, `com.android.networkstack.inprocess`, `com.android.networkstack.permissionconfig`, `com.android.quickstep`, `com.android.launcher3`, `com.android.location.fused`, `com.android.externalstorage`, `com.android.keychain`, `com.android.certinstaller`, `com.android.inputdevices`, `com.android.statementservice`, `com.android.managedprovisioning`, and all `com.android.providers.*` |
| 🟡 | `com.android.contacts`, `com.android.incallui`, `com.android.mms.service`, `com.android.cellbroadcastreceiver`, `com.android.emergency`, `com.android.carrierconfig`, `com.android.carrierdefaultapp`, `com.android.ons`, `com.android.vpndialogs`, `com.android.se`, `com.android.stk`, `com.android.dynsystem` |
| 🟢 | `com.android.egg`, `com.android.dreams.basic`, `com.android.traceur`, `com.android.bips`, `com.android.htmlviewer`, `com.android.musicfx`, `com.android.bluetoothmidiservice`, `com.android.bookmarkprovider`, `com.android.calllogbackup`, `com.android.simappdialog`, `com.android.sharedstoragebackup`, `com.android.localtransport`, `com.android.storagemanager`, `com.android.printspooler`, `com.android.hotspot2`, `com.android.nfc`, `com.android.settings.intelligence`, and all `com.android.theme.*` / `com.android.wallpaper*` overlays |

Full installed set:

```
android
android.auto_generated_rro_product__
com.android.backupconfirm
com.android.bips
com.android.bluetoothmidiservice
com.android.bluetooth
com.android.bookmarkprovider
com.android.calllogbackup
com.android.captiveportallogin
com.android.carrierconfig
com.android.carrierdefaultapp
com.android.cellbroadcastreceiver
com.android.certinstaller
com.android.companiondevicemanager
com.android.contacts
com.android.cts.ctsshim
com.android.cts.priv.ctsshim
com.android.dreams.basic
com.android.dynsystem
com.android.egg
com.android.emergency
com.android.externalstorage
com.android.hotspot2
com.android.htmlviewer
com.android.incallui
com.android.inputdevices
com.android.internal.display.cutout.emulation.corner
com.android.internal.display.cutout.emulation.double
com.android.internal.display.cutout.emulation.tall
com.android.internal.systemui.navbar.gestural_extra_wide_back
com.android.internal.systemui.navbar.gestural_narrow_back
com.android.internal.systemui.navbar.gestural
com.android.internal.systemui.navbar.gestural_wide_back
com.android.internal.systemui.navbar.threebutton
com.android.internal.systemui.navbar.twobutton
com.android.keychain
com.android.launcher3
com.android.localtransport
com.android.location.fused
com.android.managedprovisioning
com.android.mms.service
com.android.mtp
com.android.musicfx
com.android.networkstack.inprocess
com.android.networkstack.permissionconfig
com.android.nfc
com.android.ons
com.android.pacprocessor
com.android.phone.auto_generated_rro_product__
com.android.phone
com.android.printspooler
com.android.providers.blockednumber
com.android.providers.calendar
com.android.providers.contacts
com.android.providers.downloads
com.android.providers.downloads.ui
com.android.providers.media
com.android.providers.partnerbookmarks
com.android.providers.settings.auto_generated_rro_product__
com.android.providers.settings
com.android.providers.telephony
com.android.providers.userdictionary
com.android.proxyhandler
com.android.quickstep
com.android.server.telecom
com.android.se
com.android.settings.auto_generated_rro_product__
com.android.settings.intelligence
com.android.settings
com.android.sharedstoragebackup
com.android.shell
com.android.simappdialog
com.android.statementservice
com.android.stk
com.android.storagemanager
com.android.systemui
com.android.theme.color.black
com.android.theme.color.cinnamon
com.android.theme.color.green
com.android.theme.color.ocean
com.android.theme.color.orchid
com.android.theme.color.purple
com.android.theme.color.space
com.android.theme.font.notoserifsource
com.android.theme.icon_pack.circular.android
com.android.theme.icon_pack.circular.launcher
com.android.theme.icon_pack.circular.settings
com.android.theme.icon_pack.circular.systemui
com.android.theme.icon_pack.circular.themepicker
com.android.theme.icon_pack.filled.android
com.android.theme.icon_pack.filled.launcher
com.android.theme.icon_pack.filled.settings
com.android.theme.icon_pack.filled.systemui
com.android.theme.icon_pack.filled.themepicker
com.android.theme.icon_pack.rounded.android
com.android.theme.icon_pack.rounded.launcher
com.android.theme.icon_pack.rounded.settings
com.android.theme.icon_pack.rounded.systemui
com.android.theme.icon.roundedrect
com.android.theme.icon.square
com.android.theme.icon.squircle
com.android.theme.icon.teardrop
com.android.traceur
com.android.vpndialogs
com.android.wallpaperbackup
com.android.wallpapercropper
com.android.wallpaper.livepicker
com.android.wallpaperpicker
```

## Traps on this exact build

- `com.sh.smart.caller` is the only dialer.
- `com.google.android.apps.messaging` is the only SMS/OTP UI.
- `com.gallery20` is the only gallery.
- `com.transsion.camera` is the only camera.
- `com.google.android.inputmethod.latin` is the only keyboard.
- `com.transsion.XOSLauncher` is the launcher and recents.
- `com.transsion.overlaysuw` and `com.google.android.setupwizard` are needed
  until first boot/setup completes.
- `com.hoffnung` has a documented bootloop/flicker report; do not uninstall.
- `com.transsion.applock` and `com.xui.xhide` can break recents on this launcher.
- `com.transsion.agingfunction` is a known factory-reset vulnerability vector;
  removing it is a security improvement.
- `com.google.android.apps.wellbeing` holds notification-policy access; revoke
  before disabling.

## Safe purge method

```sh
# disable for user 0 first; reversible
adb shell pm disable-user --user 0 <package>

# uninstall for user 0 only; system image remains
adb shell pm uninstall --user 0 <package>

# restore a removed system package
adb shell cmd package install-existing <package>
```

Do one package at a time, reboot, and test calls, SMS, Wi-Fi, camera,
fingerprint/face, recents, and Play Store. `pm uninstall --user 0` is not the
same as deleting the APK; it is reversible without root.

Skipped: no packages were disabled or uninstalled during this audit. Risk:
vendor services cross-link; a SAFE label is not a guarantee for every feature.
