# Stack pack: mobile-app

Native and cross-platform mobile apps (Flutter, React Native / Expo, Swift /
iOS, Kotlin / Android), talking to either a custom backend API or a BaaS
(Supabase, Firebase). Everything below is a prompt for the interview or a
checklist, not a statement about the user's project. Defaults marked "recommend"
are starting points the user can overrule; always give the reason from the
project's own answers.

Platform SDKs, store rules and build-tool settings change between releases;
read versions from manifests (`pubspec.yaml`, `package.json`, `Podfile`,
`build.gradle`) or ask.

## Detect

Brownfield signals (any two suggest this pack):
- React Native / Expo (`expo`, `react-native`, `app.json`, `app.config.*`,
  `eas.json`).
- Flutter (`pubspec.yaml` with `flutter:` dependency, `lib/main.dart`).
- Native iOS (`*.xcodeproj`, `*.xcworkspace`, `Package.swift`, `Info.plist`) or
  native Android (`AndroidManifest.xml`, `build.gradle(.kts)` with Android
  application plugin).
- Mobile deep-link or push configs (`apple-app-site-association`,
  `assetlinks.json`, `google-services.json`, `GoogleService-Info.plist`).

Greenfield: matches when the user describes an iOS, Android, Flutter, React
Native or Expo mobile app.

## Discover

Ask in addition to the base questions:
- Platforms: iOS, Android, or web/tablet too?
- Offline expectations: must core flows work without a network connection?
- Backend ownership: custom REST/GraphQL API or BaaS (Supabase, Firebase), and
  are other clients sharing the same backend?

## Constraints add-ons

Use these to propose constraints; ask only what the repository and research
cannot answer, at most three per round:

1. **OS floors and devices**: minimum iOS/Android versions and low-end device
   targets.
2. **Installed app versions**: how long do older store binaries stay in the
   wild, and can the team force an upgrade? App Store / Play Store review times
   constrain hotfixes.
3. **Over-the-air (OTA) updates**: is OTA (for example EAS Update) used, and
   which JS/asset changes may ship OTA versus requiring a store binary?
4. **Offline and sync**: must reads or writes work offline, and how are
   conflicts resolved on reconnect?
5. **Store compliance and permissions**: privacy disclosures, in-app purchases
   versus external billing rules, camera/location/notification permissions.
6. **Backend / BaaS environments**: dev, staging, production separation and
   shared-backend impact across clients.

## Questions

Architecture decision points, in order. Each becomes a `(default)` in the
proposal; ask at most the three with the highest cost of reversal.

1. **Where trusted logic lives**: never trust the mobile client for money,
   pricing, permissions or multi-row invariants because binaries can be
   inspected or modified on device. Put trusted logic on the backend API (or
   server-side DB functions / Edge Functions when using BaaS).
2. **Authentication and secure on-device storage**: store refresh/access tokens
   only in OS secure storage (iOS Keychain / Android Keystore), never plain
   preferences or unencrypted files. Define token refresh and biometric/PIN lock
   behaviour.
3. **Backward compatibility with released binaries**: store users cannot be
   forced onto today's build instantly. Recommend additive API and schema
   changes, explicit API versioning, and a minimum-supported-version endpoint
   for emergency force-upgrades.
4. **Offline cache and sync strategy**: read-only local cache versus offline
   mutation queue (SQLite/Drift/WatermelonDB/Room/CoreData). Define conflict
   resolution (server-wins, last-write-wins, or merge) and idempotency keys for
   replayed offline writes.
5. **BaaS authorization (when using Supabase/Firebase)**: role matrix first,
   row level security (or Firestore rules) enabled on every exposed table/bucket
   with default deny and policies in the same migration.
6. **Navigation and deep linking**: Universal Links (iOS), App Links (Android),
   custom URI schemes, and behaviour when a deep link arrives while signed out.
7. **Push notifications**: provider (APNs/FCM/Expo Push), token registration
   and cleanup on logout, permission priming (ask in context, never on cold
   launch).
8. **Configuration and secrets**: anything bundled into the app (`EXPO_PUBLIC_*`,
   Dart `--dart-define`, `Info.plist`, Gradle buildConfig) is extractable by
   anyone. Never embed private API keys or service-role keys in the binary.
9. **Build, signing and release channels**: dev/preview/prod flavours, CI
   signing (Fastlane, EAS Build, Xcode Cloud), runtime-version policy for OTA.
10. **Observability**: crash reporting with symbolication/source maps, ANR/frame
    drop monitoring, structured breadcrumbs, correlation IDs on API requests.
11. **Testing approach**: unit tests for domain/state logic, widget/component
    tests, integration tests against local backend/BaaS (including RLS role
    tests if BaaS), and device/emulator E2E smoke tests for critical flows.

## ADR seeds

Offer these as ADR candidates once the user has settled them:

- Mobile framework and target OS floors.
- Where trusted logic lives (backend API versus BaaS functions).
- On-device token storage and authentication lifecycle.
- Backward-compatibility and force-upgrade policy for released binaries.
- Offline storage, sync queue and conflict-resolution strategy.
- Release channels, code signing and OTA policy.
- Deep-linking and push-notification architecture.

## Architecture sections

Add to ARCHITECTURE.md:

- **Clients and compatibility**: platforms, OS floors, minimum-supported-version
  policy, shared-backend clients.
- **Trusted boundary & security**: what stays server-side, on-device storage,
  public-bundle config vs server secrets (and RLS matrix if BaaS).
- **Offline and sync**: local store, mutation queue, conflict rule.
- **Release channels**: build profiles, signing, OTA runtime-version policy.

## Spec prompts

Edge cases to walk through for features in this stack:

- App goes offline mid-action, then reconnects: queued write, retry and
  conflict resolution.
- Older installed app version calls the updated backend.
- Session expires while the app is backgrounded or mid-submission.
- Double tap on submit or payment buttons (idempotency).
- Deep link opened while signed out or from a cold start.
- OS permission (camera, location, notifications) denied or revoked later.
- App killed by the OS mid-flow (state restoration).
- Large lists on low-memory devices: pagination and image memory limits.
- Cross-user / role denial (especially if using BaaS RLS).

## Verify

What integration tests need in this stack:

- Unit and widget/component tests covering offline, loading, error and
  permission-denied states.
- Local backend or BaaS stack for integration tests (plus per-role policy tests
  when using RLS/BaaS).
- Emulator/simulator smoke test of the critical user flow and deep-link entry.
- Static check confirming no secret key is embedded in client config or bundle.

Ask what the project already uses for each; do not choose tools.

## Drift signals

Beyond the generic signals:

- Changes to `app.json`, `app.config.*`, `eas.json`, `pubspec.yaml`,
  `Info.plist`, `AndroidManifest.xml`, or signing/release configs.
- New OS permissions requested without updating compliance/spec docs.
- New public bundle variables (`EXPO_PUBLIC_*`, buildConfig, dart-define):
  verify none holds a secret.
- Backend API or BaaS migration changes that break older app binaries.
- New deep-link routes, push payload types, or offline storage tables.

## CLAUDE.md conventions

Ask which of these hold, and record only the confirmed ones:

- Commands to run on simulator/emulator, type-check/analyze, run unit tests,
  run a single test, and build preview/release artifacts.
- Rule: never embed secret keys or service-role keys in the app binary or
  public-prefixed variables.
- Rule: store auth tokens only in OS secure storage (Keychain/Keystore).
- Rule: backend and schema changes used by released binaries are additive only.
- Rule: handle offline, expired-session and permission-denied states in every
  user-facing flow.
