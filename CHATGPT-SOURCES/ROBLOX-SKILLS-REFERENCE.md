# ROBLOX-SKILLS-REFERENCE.md

This is the consolidated ChatGPT reference bundle. For each task, use `SKILLS-ROUTER.md` to select only relevant skills; do not read the entire bundle every time.

## Section A — Roblox Assistant-format technical reference (23 files)

These are the flattened Assistant-oriented documents corresponding to the EL4CTEO 23-skill technical pack. They consolidate long-form guidance and referenced recipes. They are an alternate format, not extra tasks.


# roblox-analytics-liveops

> Source file: `sources/roblox/assistant-format/roblox-analytics-liveops.md`


---
name: roblox-analytics-liveops
description: Analytics and live ops - AnalyticsService economy/funnel/onboarding/progression/custom events, player segments, experience configs via ConfigService, A/B experiments, badges, experience notifications, timed events, daily rewards, season passes. Use when instrumenting a game, tuning economy or onboarding, running A/B tests or feature flags, or planning live events and re-engagement.
enabled: true
---
# Analytics and live operations

## Analytics events (server-side, `AnalyticsService`)

Standard events feed the Creator Hub dashboards automatically (economy, funnels, progression,
custom). The `Fire*` methods are deprecated; use the `Log*` family.

```luau
--!strict
local AnalyticsService = game:GetService("AnalyticsService")

local Analytics = {}

-- Currency sources and sinks → Economy dashboard.
function Analytics.coinsEarned(player: Player, amount: number, balance: number, source: string)
	AnalyticsService:LogEconomyEvent(
		player,
		Enum.AnalyticsEconomyFlowType.Source,
		"Coins", -- currency type
		amount,
		balance, -- ending balance
		Enum.AnalyticsEconomyTransactionType.Gameplay.Name, -- or a custom string like "QuestReward"
		source -- item SKU / source id
	)
end

function Analytics.itemBought(player: Player, price: number, balance: number, itemSku: string)
	AnalyticsService:LogEconomyEvent(
		player,
		Enum.AnalyticsEconomyFlowType.Sink,
		"Coins",
		price,
		balance,
		Enum.AnalyticsEconomyTransactionType.Shop.Name,
		itemSku
	)
end

-- First-session tutorial funnel (steps must be sequential, 1-based).
function Analytics.onboarding(player: Player, step: number, stepName: string)
	AnalyticsService:LogOnboardingFunnelStepEvent(player, step, stepName)
end

-- Recurring funnels (e.g. shop purchase flow); share a session id per attempt.
function Analytics.shopFunnel(player: Player, sessionId: string, step: number, stepName: string)
	AnalyticsService:LogFunnelStepEvent(player, "ShopPurchase", sessionId, step, stepName)
end

-- Level progression.
function Analytics.levelStarted(player: Player, level: number)
	AnalyticsService:LogProgressionStartEvent(player, "MainPath", level, `Level{level}`)
end
function Analytics.levelCompleted(player: Player, level: number)
	AnalyticsService:LogProgressionCompleteEvent(player, "MainPath", level, `Level{level}`)
end

-- Anything else: numeric custom events, sliced by up to 3 custom fields.
function Analytics.bossKilled(player: Player, bossId: string, seconds: number)
	AnalyticsService:LogCustomEvent(player, "BossKillTime", seconds, {
		[Enum.AnalyticsCustomFieldKeys.CustomField01.Name] = bossId,
	})
end

return Analytics
```

Guidelines:
- Log from the **server** (trustworthy, and required by these APIs). Keep event names and custom-field
  values low-cardinality (IDs of categories, not free text or user IDs).
- Economy events need accurate `endingBalance`; log every source and sink or the dashboard misleads.
- Design funnels before building features (onboarding steps, shop flow, first purchase).
- `AnalyticsService:GetPlayerSegmentsAsync(player)` returns segment info (payer status, account age in
  your game, ...) at runtime to tailor onboarding and offers — `pcall` it.

## Experience configs (live values without republishing)

Create configs in Creator Hub (or Open Cloud) — balance numbers, feature flags, event toggles — and read them
on the server with `ConfigService`. Published changes arrive in running servers.

```luau
--!strict
local ConfigService = game:GetService("ConfigService")

local ok, snapshot = pcall(function()
	return ConfigService:GetConfigAsync()
end)

local function get(key: string, default: any): any
	if not ok then
		return default
	end
	local value = snapshot:GetValue(key)
	return if value == nil then default else value
end

local bossHealth = get("bossHealth", 500)
print("boss health", bossHealth)

if ok then
	snapshot.UpdateAvailable:Connect(function()
		snapshot:Refresh() -- apply newly published values at a safe moment (e.g. between rounds)
		print("new boss health", get("bossHealth", 500))
	end)
end
```

- Always code a default: configs may fail to load.
- **Experiments / targeted configs** evaluate per player: use `ConfigService:GetConfigForPlayerAsync(player)`
  (`GetConfigAsync` ignores targeting). Experiments run 14–60 days, up to two variants plus control; pick a
  goal metric and respect the minimum detectable effect. Manage via Creator Hub or the Open Cloud
  experimentation API (`roblox-open-cloud`). **Early Harm Detection** shows near-real-time playtime, payer
  conversion, and ARPU (every 5 min) for the first 24 h — stop a harmful variant early. Metric sets now
  include **Custom** (up to three metrics from custom, economy, and funnel events) and **Rewarded Video Ads**.
- **Journeys** (Analytics → Journeys) show branching player paths and where players drop off, beyond linear funnels.
- Studio testing: `ConfigService:SetTestingValue(key, value)` / `ClearTestingValue`.

## Badges

`BadgeService:AwardBadgeAsync(userId, badgeId)` (server, `pcall`; skip if `UserHasBadgeAsync` or
`CheckUserBadgesAsync` already says owned). `AwardBadge`/`UserHasBadge` are deprecated. Badges are
great onboarding and progression milestones and show on players' profiles. Rate-limited
`UserHasBadgeAsync`/`GetBadgeInfoAsync` error with "Too many requests": back off and retry.

## Experience notifications (re-engagement)

1. Ask players to opt in at a meaningful moment: `ExperienceNotificationService:CanPromptOptInAsync()` then
   `PromptOptIn()` (client).
2. Create notification strings in Creator Hub; send from your backend via Open Cloud
   `POST /cloud/v2/users/{userId}/notifications` (e.g. "your crops are ready", "event starts now").
   Notifications are rate-limited and moderated; send ones players value.

## Live-ops patterns

- **Timed events**: schedule with UTC timestamps in a config (`eventStart`, `eventEnd`); compare with
  `os.time()` on the server; broadcast state via attributes; clients show countdowns from
  `workspace:GetServerTimeNow()`.
- **Season pass / rotating shops**: rotation seed = `math.floor(os.time() / 86400)` for daily shops; store
  claimed rewards per season id in player data.
- **Daily rewards/streaks**: store `lastClaimDay` (UTC day number) and streak count; grant on the server.
- Ship content behind config flags, validate with a small rollout/experiment, then roll out to 100%.
- Watch Creator Hub dashboards: retention (D1/D7/D30), session length, conversion, ARPPU, funnels, and
  performance (crash rate, FPS, memory) after every release. Discovery impressions/plays use a new
  measurement pipeline from Oct 12, 2026 (higher counts, slightly lower play-through rate) — don't read the
  jump as a real change.
- **Before launch**: invite up to 10 friends or group members as early testers from the publish flow.
  Reaching Kids and Select audiences needs 100 Highly Engaged Players (was 250; Publish Settings → Manage Audience).
- **Player Support** (early access, age-checked 13+): add an in-game "report a problem" button that calls
  `SocialService:PromptFeedbackSubmissionAsync({ FeedbackType = Enum.FeedbackType.PlayerSupport })`
  (client, `pcall`); reports arrive with device info and screenshots in Creator Hub → Audience → Player Support.

## Related skills

`roblox-monetization` (offers, pricing), `roblox-data-stores` (streaks, season data),
`roblox-open-cloud` (configs/experiments/notifications APIs), `roblox-game-systems`.




# roblox-architecture

> Source file: `sources/roblox/assistant-format/roblox-architecture.md`


---
name: roblox-architecture
description: Roblox project structure and client/server model - replication, where code and assets belong (ServerScriptService, ReplicatedStorage, StarterPlayer), RunContext, service/controller bootstrapping, player/character lifecycle, CollectionService components, attributes, streaming-safe client code, library choices. Use when starting a project, deciding where code goes, or fixing replication/streaming bugs.
enabled: true
---
# Roblox game architecture

## The model in one paragraph

Every Roblox game is a **server** (authoritative, runs `Script`s, sees everything, owns DataStores)
plus one **client** per player (runs `LocalScript`s / client `Script`s, renders, reads input).
The server's DataModel **replicates** to clients automatically. Client changes do **not** replicate
back, except: physics of parts the client has network ownership of (its character by default),
its own `Humanoid` state/animations, and remote calls. Assume every client is compromised
(see `roblox-security`). Design every feature as: *client requests → server validates and
decides → state replicates → clients render*.

## Where things go

| Container | Runs/visible on | Put here |
| --- | --- | --- |
| `ServerScriptService` | Server only | Server `Script`s and server-only ModuleScripts (game logic, data, anti-cheat). |
| `ServerStorage` | Server only | Server-only assets: maps, NPC templates, tools to clone, secrets-adjacent config. |
| `ReplicatedStorage` | Both | Shared modules (types, config, pure utils), `RemoteEvent`s, assets clients clone. |
| `ReplicatedFirst` | Client, first | Loading screen only. Replicates before everything else. |
| `StarterPlayer.StarterPlayerScripts` | Client (copied once to `PlayerScripts`) | Client entry point and controllers. |
| `StarterPlayer.StarterCharacterScripts` | Client (copied per spawn into character) | Per-character client scripts (rarely needed). |
| `StarterGui` | Client (copied to `PlayerGui`) | `ScreenGui`s. Set `ResetOnSpawn = false` unless you want reset on death. |
| `Workspace` | Both (streamed to clients) | The 3D world only. Not a place for code or templates. |
| `Lighting`, `SoundService`, `Teams`, `TextChatService` | Both | Their respective config objects. |

Rules:
- Code in `ReplicatedStorage` is **downloadable by exploiters**. Never put server logic, secrets,
  admin lists, or anti-cheat thresholds there.
- `Script.RunContext`: `Legacy` (default: behavior depends on the container), `Server`, `Client`, or
  `Plugin`. A non-Legacy RunContext makes a `Script` run **regardless of container** (e.g. a `Client`
  Script in `ReplicatedStorage` runs on every client) — so templates you clone must not contain such
  scripts unintentionally. Legacy `Script`s don't run in `ReplicatedStorage`/`ServerStorage`.

## Project layout (Rojo-style, recommended)

```text
src/
  server/            -> ServerScriptService.Server   (init.server.luau = entry point)
    Services/        -> one ModuleScript per system (DataService, CombatService, ...)
  client/            -> StarterPlayer.StarterPlayerScripts.Client (init.client.luau)
    Controllers/     -> one ModuleScript per client system (InputController, UIController, ...)
  shared/            -> ReplicatedStorage.Shared (types, config, pure logic, network definitions)
Packages/            -> ReplicatedStorage.Packages (Wally/pesde dependencies)
ServerPackages/      -> ServerScriptService.ServerPackages
```

One entry script per side, everything else is a ModuleScript. This gives deterministic load order,
testable modules, and a single place to wire dependencies. Roblox's own recommendation is equivalent:
one `Script` (`RunContext = Server`) in `ServerScriptService` and one `Script` (`RunContext = Client`) in
`ReplicatedStorage`, each requiring modules and calling their `start()`. Tooling setup: `roblox-tooling`.

## Bootstrapping services (no framework needed)

```luau
--!strict
-- ServerScriptService/Server/init.server.luau
type Service = {
	init: ((self: Service) -> ())?, -- sync setup; may reference other services; must not yield
	start: ((self: Service) -> ())?, -- runs after every init; may yield / connect events
}

local servicesFolder = script:WaitForChild("Services")
local services: { [string]: Service } = {}

for _, module in servicesFolder:GetChildren() do
	if module:IsA("ModuleScript") then
		services[module.Name] = (require :: any)(module)
	end
end

for name, service in services do
	if service.init then
		debug.setmemorycategory(name)
		service:init()
		debug.resetmemorycategory()
	end
end

for name, service in services do
	if service.start then
		task.spawn(function()
			debug.setmemorycategory(name)
			service:start()
		end)
	end
end
```

- Services reference each other with plain `require` (no cycles) or receive dependencies in `init`.
- The client mirrors this with `Controllers`. Keep names symmetrical (`ShopService` / `ShopController`).
- Frameworks like Knit are unnecessary for this; if a project already uses one, follow its conventions.

## Player and character lifecycle

```luau
--!strict
local Players = game:GetService("Players")

local function onCharacterAdded(player: Player, character: Model)
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	humanoid.Died:Once(function()
		print(`{player.Name} died`)
	end)
end

local function onPlayerAdded(player: Player)
	-- Load data first (see roblox-data-stores), then set up character handling.
	if player.Character then
		task.spawn(onCharacterAdded, player, player.Character)
	end
	player.CharacterAdded:Connect(function(character)
		onCharacterAdded(player, character)
	end)
end

local function onPlayerRemoving(player: Player)
	-- Save data, release session locks, clear every table keyed by this player.
	print(`{player.Name} left`)
end

Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(onPlayerRemoving)
for _, player in Players:GetPlayers() do -- players who joined before this script connected
	task.spawn(onPlayerAdded, player)
end

game:BindToClose(function()
	-- Server shutdown: flush saves for remaining players (max ~30 s total).
end)
```

- Always handle players/characters that already exist when your code starts.
- Characters respawn: anything bound to a character must be re-created on `CharacterAdded`.
- On the client, character descendants may not exist yet (streaming): `WaitForChild` them.

## Components with CollectionService tags

Tag instances (Studio **Tags** section or `CollectionService:AddTag`) and attach behavior in code.
This scales better than copying scripts into every model and works with streaming because the
added/removed signals fire as instances stream in and out.

```luau
--!strict
local CollectionService = game:GetService("CollectionService")

local TAG = "KillBrick"
local cleanups: { [Instance]: () -> () } = {}

local function onAdded(instance: Instance)
	if not instance:IsA("BasePart") then
		return
	end
	local connection = instance.Touched:Connect(function(hit)
		local humanoid = hit.Parent and hit.Parent:FindFirstChildOfClass("Humanoid")
		if humanoid then
			humanoid.Health = 0
		end
	end)
	cleanups[instance] = function()
		connection:Disconnect()
	end
end

local function onRemoved(instance: Instance)
	local cleanup = cleanups[instance]
	if cleanup then
		cleanup()
		cleanups[instance] = nil
	end
end

CollectionService:GetInstanceAddedSignal(TAG):Connect(onAdded)
CollectionService:GetInstanceRemovedSignal(TAG):Connect(onRemoved)
for _, instance in CollectionService:GetTagged(TAG) do
	task.spawn(onAdded, instance)
end
```

Configure components with **attributes** (`instance:GetAttribute("Damage")`,
`GetAttributeChangedSignal`) instead of `IntValue`/`StringValue` children. Attributes replicate
server → client, are cheaper, and show in the Properties panel.

## Sharing state

| Need | Use |
| --- | --- |
| Small per-instance/per-player values visible to clients | Attributes on the instance / `Player` (server sets). |
| Events and requests | `RemoteEvent` / `UnreliableRemoteEvent` (see `roblox-networking`). |
| Large or per-player private state (inventory, quests) | Server-owned tables + remotes that send snapshots/diffs to that player only. |
| Same-side communication | Module function calls or a typed Signal module — not `BindableEvent`, `_G`, or `shared`. |
| Persistent data | `roblox-data-stores`. Cross-server: MessagingService / MemoryStore. |

## Streaming (on by default for new places)

With `Workspace.StreamingEnabled`, clients only have nearby parts. Client code must:
- `WaitForChild` (with a timeout when it may never arrive) or nil-check anything in `Workspace`.
- Use `ModelStreamingMode = Atomic` for models whose parts scripts need together;
  `Persistent` only when a model must always be present (costs memory).
- Treat `GetChildren`, raycasts, and property reads of streamed-out parts as partial/stale; do full-world
  queries on the server.
- Pre-stream destinations on the server with `player:RequestStreamAroundAsync(position)` before teleporting a character.
- Scopes, racing, free cameras: `player.FrustumStreaming = Enum.FrustumStreamingMode.Automatic` streams what
  the camera sees instead of raising the radius.

Full pattern catalog and recommended Workspace settings: [references/streaming.md](#reference-references-streaming-md).

## Anti-patterns

- Dozens of loose `Script`s inside parts/models (use tags + one service).
- Polling loops (`while task.wait(0.1) do check() end`) instead of events or `Heartbeat` with `deltaTime`.
- Trusting the client for game state, or firing remotes every frame.
- `_G`/`shared` globals, circular requires, yielding at module top level.
- Cloning maps into `Workspace` from the client (client-only copies never get server updates).
- Storing per-player data in the character (it's destroyed on death).

Library ecosystem (signals, cleanup, networking, UI, ECS, data): [references/ecosystem.md](#reference-references-ecosystem-md).

## Related skills

`roblox-networking`, `roblox-security`, `roblox-data-stores`, `roblox-tooling`, `roblox-performance`, `roblox-game-systems`.

---

<a id="reference-references-ecosystem-md"></a>

## Appendix: references/ecosystem.md

### Roblox open-source ecosystem (2026)

Guidance, not endorsements. **Always check the project's repository for its current status and API
before adding it** — several popular libraries were archived or rewritten recently. If a project already
uses a library, follow it instead of introducing an alternative. Install with Wally or pesde (see
`roblox-tooling`).

## Frameworks

- **None (recommended)** — a single entry script per side that requires service/controller modules
  (see SKILL.md). Fully typed, no magic.
- **Knit** — archived by its author in July 2024. Don't start new projects on it; maintain existing ones.
- **Flamework** — decorator-based framework for roblox-ts projects.

## Utilities

| Need | Libraries |
| --- | --- |
| Signals | `sleitnick/signal`, GoodSignal, LemonSignal |
| Cleanup | Trove (`sleitnick/trove`), Janitor, Maid |
| Promises | `evaera/promise` (Promise-based async; optional — plain `task` + `pcall` is fine) |
| Tables/functional | Sift, Dash |

## Networking (buffer-packed, schema-driven)

- **Zap** and **Blink** — IDL compilers: you write a schema, they generate typed, validated,
  buffer-serialized remote code for client and server. Both have had rewrites/forks; check which
  branch/fork is maintained.
- **ByteNet**, **Packet** — runtime (non-codegen) buffer networking libraries.
- Plain `RemoteEvent`s are fine for most games; adopt these when bandwidth or remote CPU shows up in profiling.

## Data

- **ProfileStore** (loleris) — session-locked player data, successor to ProfileService; uses
  MessagingService to resolve lock conflicts quickly. The default choice for player data.
- **Lapis** — alternative DataStore wrapper with session locking and migrations.
- **Replica** (loleris) — replicate server state tables to clients.
- DataStore2 — legacy; don't use for new work.

## UI

- **React** (`jsdotlua/react` + `jsdotlua/react-roblox`, the Roblox port of React 17) — hooks, large apps.
- **Fusion** — reactive state + declarative instances.
- **Vide** — lightweight reactive UI library.
- Plain instances + Studio's UI editor + StyleSheets for simple UIs.

## ECS

- **jecs** — fast archetype ECS with relationships and a typed Luau API.
- **Matter** — earlier ECS with a debugger; less active.

## Testing / tooling libs

- **Jest Lua** (`jsdotlua/jest`) — Jest port; the modern test framework. TestEZ is legacy.
- See `roblox-testing` and `roblox-tooling`.

## roblox-ts

TypeScript → Luau compiler (`roblox-ts`, npm `@rbxts/*` packages). If a project has `tsconfig.json` and
`@rbxts/types`, write TypeScript, not Luau, and use `@rbxts/services` imports.

---

<a id="reference-references-streaming-md"></a>

## Appendix: references/streaming.md

### Instance streaming — settings and client patterns

Source: Roblox "Instance streaming" and "Techniques and conversion" docs (2026).

## Recommended Workspace settings

| Property | Value |
| --- | --- |
| `StreamingEnabled` | `true` (default for new places; required by server authority) |
| `ModelStreamingBehavior` | `Improved` |
| `StreamingIntegrityMode` | `PauseOutsideLoadedArea` |
| `StreamingMinRadius` | `64` (default) |
| `StreamingTargetRadius` | `1024` (default) |
| `StreamOutBehavior` | `Opportunistic` (lowers client memory, prevents OOM crashes) |
| `EnableSLIMAvatars` | `Enabled` (lightweight stand-ins for distant R15 avatars) |

## Model settings

- `Model.ModelStreamingMode`:
  - `Default`/`Nonatomic` — parts stream individually.
  - `Atomic` — all **initial** descendants arrive together; scripts can index children directly once the
    model exists. Instances added later are not atomic.
  - `Persistent` — always present on every client, never streams out. Use sparingly (memory).
  - `PersistentPerPlayer` — persistent only for players added via `Model:AddPersistentPlayer(player)`.
- `Model.LevelOfDetail = SLIM` for static models: distant models render as optimized composite meshes.
  Not for animated or runtime-modified models.
- Keep models spatially compact (≈64 studs extents); split huge "container" models; flatten nesting
  (a persistent model inside an atomic one forces the parent persistent).

## Client script patterns

| Pattern | Problem under streaming | Fix |
| --- | --- | --- |
| `workspace.House1.Door` | Errors if not streamed in. | `WaitForChild` (with timeout if optional), nil-check, or make `House1` Atomic. |
| `character.Humanoid` in `CharacterAdded` | Character is parented before descendants replicate. | `character:WaitForChild("Humanoid")`. |
| Remote carries an `Instance` | Signal can arrive before (or without) the instance. | `WaitForChild` with timeout, pre-stream with `RequestStreamAroundAsync`, or tolerate `nil`. |
| Reading `part.Position` of a far part | Returns the last replicated (stale) value. | Do distance logic on the server, or check `part:IsDescendantOf(workspace)`. |
| `folder:GetChildren()` / `GetDescendants()` | Only streamed-in subset. | Enumerate on the server, or `PersistentPerPlayer`, or document that partial is fine. |
| Client raycasts / `GetPartBoundsInBox` | Only streamed-in geometry. | Full-world queries on the server; local-radius queries are fine. |
| `ChildAdded` / tag added signals | Fire again on every stream-in. | Mark first-time effects with an attribute; treat add/remove as stream in/out. |
| Cloning map from ReplicatedStorage on client | Client copy never receives server updates; can stream out. | Build the world on the server. |
| Loading screen waits for a map part | Hangs: no replication focus before spawn. | Wait for character + surroundings, or `player:AddReplicationFocus(part)` before spawn. |
| `Sound`/`AudioPlayer` in a far part | Stops when the part streams out. | Parent ambient audio to a persistent model or `SoundService`. |
| `Touched`, `ProximityPrompt`, `ClickDetector` | Don't work for clients without the part. | Expected; keep interactions local to the player. |
| Client pathfinding | Sees only streamed geometry. | Compute paths on the server. |

```luau
--!strict
local Players = game:GetService("Players")

local player = Players.LocalPlayer

local function onCharacterAdded(character: Model)
	local humanoid = character:WaitForChild("Humanoid", 10) :: Humanoid?
	if not humanoid then
		warn("Humanoid did not replicate in time")
		return
	end
	print("walk speed", humanoid.WalkSpeed)
end

if player.Character then
	task.spawn(onCharacterAdded, player.Character)
end
player.CharacterAdded:Connect(onCharacterAdded)
```

## Proactive streaming (server)

```luau
--!strict
local function teleportCharacter(player: Player, target: CFrame)
	local ok, err = pcall(function()
		player:RequestStreamAroundAsync(target.Position, 5) -- optional timeout in seconds
	end)
	if not ok then
		warn(err)
	end
	local character = player.Character
	if character and character.Parent then
		character:PivotTo(target)
	end
end

return teleportCharacter
```

`Player:AddReplicationFocus(part)` / `RemoveReplicationFocus(part)` keep an extra area loaded for a player
(e.g. a camera cutscene location). Keep the number of extra foci small.

## Frustum streaming (camera view)

`Player.FrustumStreaming` also streams what the camera looks at (out to the render distance, max 100,000
studs) without raising the radius in every direction — scopes, racing, free cameras. Opt-in per player:

- `Enum.FrustumStreamingMode.Automatic` — the engine turns it on for narrow FOV, fast movement in the
  looking direction, or a camera far from the avatar. Best default.
- `Enabled` / `Disabled` — manual control, e.g. force it on when a scope starts equipping. Set it on the server.
- No occlusion culling; wider FOV streams more. With `Opportunistic` stream-out, things leave shortly after
  they exit the view (and the normal radius). Usual streaming-safe client code still applies.

```luau
--!strict
local function setScoped(player: Player, scoped: boolean)
	player.FrustumStreaming = if scoped then Enum.FrustumStreamingMode.Enabled else Enum.FrustumStreamingMode.Automatic
end

return setScoped
```

## Testing

- Test with `StreamingTargetRadius = 64` to surface bugs.
- Traverse the whole map, teleport between distant areas, revisit areas.
- Watch Output/Developer Console for `attempt to index nil with ...`.
- Roblox publishes an official AI **streaming conversion skill** (`/rbx-convert-to-streaming`) that runs
  through the Studio MCP server; see the `roblox-studio-mcp` skill.




# roblox-audio

> Source file: `sources/roblox/assistant-format/roblox-audio.md`


---
name: roblox-audio
description: Sound and music - the Audio API (AudioPlayer, AudioEmitter, AudioListener, AudioDeviceOutput, Wire, effects, faders), classic Sound/SoundGroup, 2D vs 3D audio, music and SFX volume, client vs server playback, asset permissions, streaming caveats, voice routing, text-to-speech. Use when adding music, sound effects, spatial audio, mixing, or fixing sounds that don't play.
enabled: true
---
# Roblox audio

Two systems coexist:
- **Audio API** (modular, current): `AudioPlayer` → `Wire` → (`AudioEmitter` … `AudioListener`) → `Wire`
  → `AudioDeviceOutput`, with effect objects inserted in the chain. Required for voice-chat processing,
  mixing graphs, analyzers, text-to-speech/speech-to-text.
- **`Sound`** (classic, still supported): one object, parented to a part for 3D or to `SoundService`/UI for 2D;
  routed through `SoundGroup`s with `SoundEffect` children. Fine for simple games and existing code.

Don't mix both for the same feature; follow what the project uses.

## 2D audio (music, UI) with the Audio API

```luau
--!strict
-- Client: build a music player once.
local SoundService = game:GetService("SoundService")

local player = Instance.new("AudioPlayer")
player.Name = "Music"
player.Asset = "rbxassetid://1843463175" -- AudioPlayer.AssetId is deprecated; use Asset
player.Looping = true
player.Volume = 0.5
player.Parent = SoundService

local fader = Instance.new("AudioFader") -- one place to control music volume (settings menu)
fader.Name = "MusicVolume"
fader.Parent = SoundService

local output = Instance.new("AudioDeviceOutput")
output.Parent = SoundService

local function wire(source: Instance, target: Instance)
	local w = Instance.new("Wire")
	w.SourceInstance = source
	w.TargetInstance = target
	w.Parent = target
end

wire(player, fader)
wire(fader, output)
player:Play()
```

## 3D audio with the Audio API

- Put an `AudioEmitter` on the sound's part/attachment; wire `AudioPlayer → AudioEmitter`.
- Listening: `SoundService.ListenerLocation` controls the default `AudioListener` (camera or character);
  wire `AudioListener → AudioDeviceOutput` (done automatically in default setups).
- Distance falloff and directionality are set on the emitter/listener (`AudioEmitter:SetDistanceAttenuation`,
  the `AudioInteractionGroup` string property on emitters and listeners scopes who hears what).
- **Acoustic simulation** (fully released for the Audio API; `Sound` support is a Studio beta, see below): set
  `SoundService.AcousticSimulationEnabled = true` (in Studio) and 3D audio is muffled by walls, bends around
  corners, and reverbs in rooms. Per part: `BasePart.AudioCanCollide` (false = doesn't block sound); thicker and
  denser parts muffle more. Per emitter/listener: `AcousticSimulationEnabled`. Set
  `SoundService.CharacterSoundsUseNewApi` so character sounds are simulated too. Quality scales down on weak devices.
- **`Sound` + acoustic simulation** (Studio beta, Nov 2026: File → Beta Features → **Sounds Use Wiring**):
  `Sound`s are rebuilt as `AudioPlayer` + `AudioEmitter` internally, so `AcousticSimulationEnabled` applies with
  no migration; opt individual sounds out with `Sound.AcousticSimulationEnabled = false`. Every part blocks sound
  by default: set `AudioCanCollide = false` on decoration and invisible walls that muffle unexpectedly, and tune
  restyled materials with `PhysicalProperties.AudioAbsorption` (reverb) and `Density` (occlusion).

## Classic Sound quick reference

```luau
--!strict
local SoundService = game:GetService("SoundService")

local sfxGroup = Instance.new("SoundGroup")
sfxGroup.Name = "SFX"
sfxGroup.Volume = 0.8
sfxGroup.Parent = SoundService

local function playAt(part: BasePart, soundId: string)
	local sound = Instance.new("Sound")
	sound.SoundId = soundId
	sound.SoundGroup = sfxGroup
	sound.RollOffMaxDistance = 80
	sound.Parent = part -- 3D: plays from the part; parent to SoundService/UI for 2D
	sound:Play()
	sound.Ended:Once(function()
		sound:Destroy()
	end)
end

return playAt
```

- `SoundService:PlayLocalSound(sound)` for client-only UI clicks.
- Preload critical sounds: `ContentProvider:PreloadAsync({ sound })` (not everything — slows joins).
- Pool frequently played sounds instead of creating one per shot.

## Where to play

- Sounds started **on the client** are heard only by that client (UI, local feedback, music tracks
  the player chose). Sounds started **on the server** replicate to everyone (use sparingly; prefer a
  remote telling clients to play locally, which also lets each client apply its own volume settings).
- With `SoundService.RespectFilteringEnabled = true` (default), client-played sounds don't replicate.
- Streaming: a sound or emitter in a part that streams out stops. Keep ambient audio in persistent
  models or `SoundService`.

## Assets and permissions

- Use audio you own, uploaded to the same owner (user/group) as the experience, or Creator Store
  audio marked free-to-use. Private audio from other creators won't play unless shared with your
  experience (asset permissions). Check the Output for "failed to load" / permission errors.
- Uploads are auto-classified as sound effects or songs; eligible songs can show on the game page.

## Extras

- Effects: `AudioEqualizer`, `AudioCompressor`, `AudioReverb`, `AudioEcho`, `AudioChorus`, `AudioDistortion`,
  `AudioFlanger`, `AudioPitchShifter`, `AudioTremolo`, `AudioFilter`, `AudioLimiter`, `AudioAnalyzer` (read
  loudness/spectrum for visualizers).
- `AudioTextToSpeech` (artificial voices) and `AudioSpeechToText` (transcription). `AudioTextToSpeech.AutoLocalize`
  (default `true`) translates the text into each player's language (11 languages) and picks a matching
  voice; set it to `false` for text that must stay as written (names, chants). Uploaded TTS assets aren't translated.
- Voice chat: each player's `AudioDeviceInput` can be wired through effects (radios, walkie-talkies,
  proximity) — see the voice chat docs; respect players' voice settings.
- Give players separate Music/SFX volume sliders (faders or SoundGroups) and a mute option.
- Raw samples in Luau: `AudioStreamReader:Read(into)` pulls buffers (one per channel) from the wired
  input for custom analysis; `AudioStreamWriter:Write(buffers)` pushes synthesized audio (check `Space()`
  first). Both are thread-safe, so the processing can run in parallel Luau.
- `VideoFrame.SubtitlesChanged(cues)` fires when on-screen subtitle cues change (including live streams).

## Related skills

`roblox-ui` (settings menus), `roblox-architecture` (client vs server), `roblox-performance` (audio memory).




# roblox-characters-animation

> Source file: `sources/roblox/assistant-format/roblox-characters-animation.md`


---
name: roblox-characters-animation
description: Characters and animation - Humanoid properties/states, spawning (LoadCharacterAsync), health and damage, HumanoidDescription appearance, Animator/AnimationTrack playback, priorities and markers, default animation replacement, Tools, TweenService, IKControl, Character Controller Library (beta). Use when changing movement, abilities, damage, respawn, avatars, animations, tweens, or tools/weapons.
enabled: true
---
# Characters and animation

## Character basics

- A player character is a `Model` with a `Humanoid`, `HumanoidRootPart` (the root; move the character
  with `character:PivotTo(cframe)`), R15 body parts, and an `Animate` LocalScript.
- Defaults (walk speed, jump, health, R6/R15, collisions, body scaling) are configured in Studio's
  **Avatar Settings** window and `StarterPlayer` (`CharacterWalkSpeed`, `CharacterJumpHeight` or
  `CharacterUseJumpPower` + `CharacterJumpPower`).
- Custom character: put a `Model` named `StarterCharacter` in `StarterPlayer`. Custom per-player
  spawns: `Players.CharacterAutoLoads = false`, then `player:LoadCharacterAsync()` when ready
  (e.g. after data loads). `LoadCharacter` (non-Async) is deprecated.
- Characters are destroyed and recreated on death/respawn: bind per-character logic in `CharacterAdded`.
- `Workspace.PlayerCharacterDestroyBehavior` is on by default since Nov 11, 2026: the old character is
  destroyed right after `CharacterRemoving` handlers run, and the `Player` 5 s after `PlayerRemoving`.
  Read what you need (leaderstats, attributes, `UserId`) **before** yielding in those handlers. `Disabled`
  is a temporary opt-out that is removed at the end of February 2027.
- Client-set `WalkSpeed`/`JumpHeight` are trivially exploitable; enforce limits on the server or use
  server authority (`roblox-security`, `roblox-physics`).

## Health and damage (server)

```luau
--!strict
local Players = game:GetService("Players")

local function damage(target: Model, amount: number, source: Player?)
	local humanoid = target:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 then
		return
	end
	humanoid:SetAttribute("LastDamagedBy", if source then source.UserId else 0)
	humanoid:TakeDamage(amount) -- respects ForceField; use Health -= amount to bypass
end

Players.PlayerAdded:Connect(function(player)
	player.CharacterAdded:Connect(function(character)
		local humanoid = character:WaitForChild("Humanoid") :: Humanoid
		humanoid.MaxHealth = 150
		humanoid.Health = 150
		humanoid.Died:Once(function()
			local killerId = humanoid:GetAttribute("LastDamagedBy")
			print(`{player.Name} died (killer {killerId})`)
		end)
	end)
end)

return damage
```

- Disable default regen by deleting/replacing the `Health` script via `StarterCharacterScripts`.
- `Humanoid.BreakJointsOnDeath = false` + ragdoll constraints for ragdolls.
- States: `humanoid:ChangeState(Enum.HumanoidStateType.Jumping)`, `SetStateEnabled(state, false)`,
  `StateChanged`. `MoveDirection`, `FloorMaterial`, `RootPart`, `SeatPart` are read-only helpers.
- `humanoid:MoveTo(position)` walks NPCs (times out after 8 s; re-issue for long paths — see `roblox-npc-ai`).

## Appearance

```luau
--!strict
local Players = game:GetService("Players")

local function applyUniform(player: Player)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		return
	end
	local ok, description = pcall(function()
		return Players:GetHumanoidDescriptionFromUserIdAsync(player.UserId)
	end)
	if not ok then
		return
	end
	description.Shirt = 123456 -- asset ids
	description.Pants = 654321
	description.HeightScale = 1.05
	pcall(function()
		humanoid:ApplyDescriptionAsync(description) -- server-side; replicates
	end)
end

return applyUniform
```

`Player:LoadCharacterWithHumanoidDescriptionAsync(description)` spawns directly with an outfit.
All the non-Async variants (`ApplyDescription`, `GetHumanoidDescriptionFromUserId`, ...) are deprecated.

## Animation playback

```luau
--!strict
local function playAttack(character: Model, animation: Animation): AnimationTrack?
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		return nil
	end
	local track = animator:LoadAnimation(animation) -- Humanoid:LoadAnimation is deprecated
	track.Priority = Enum.AnimationPriority.Action
	track.Looped = false
	track:GetMarkerReachedSignal("Hit"):Connect(function(param)
		print("hit frame reached", param) -- apply damage window, play sound, etc.
	end)
	track:Play(0.1) -- fade time
	return track
end

return playAttack
```

- **Where to play**: the local player's own character → play on the client (replicates automatically via
  its Animator); NPCs → play on the server (or on clients for purely cosmetic, high-count NPCs).
- Load each `Animation` once per Animator and reuse the track; don't call `LoadAnimation` every time an
  action happens (there's a per-Animator track limit). Exception: server authority (query live tracks).
- Priorities: `Core < Idle < Movement < Action < Action2 < Action3 < Action4`. Blend with `AdjustWeight`,
  change speed with `AdjustSpeed`, stop with `Stop(fadeTime)`.
- Events: `track.Stopped`, `track.Ended`, markers via `GetMarkerReachedSignal` (`KeyframeReached` is superseded).
- Animation assets must be owned by (or shared with, via asset permissions) the experience's owner —
  otherwise they silently fail to play in live servers.
- Replace defaults by editing the `Animate` script's `StringValue`/`Animation` children
  (`animate.run.RunAnim.AnimationId`) on `CharacterAdded`, or ship a custom `Animate` in
  `StarterCharacterScripts`.
- Procedural: `IKControl` (look-at, foot planting, reaching) instead of hand-written joint math.
- **Animation Graphs** (Animation Graph Editor): blend and switch animations from parameters set with
  `track:SetParameter(name, value)`. **State Machine** nodes (fully released Nov 2026, live games and server
  authority) track the current state and allowed transitions (Wait For an expression or Finished; `(Any)` state
  for interrupts like holstering), so combos and locomotion need no state-tracking script. **Expression** nodes
  hold one line of Luau math (`math.*`, comparisons, `if` expressions; no loops, tables, calls, or DataModel).

## Tweening

```luau
--!strict
local TweenService = game:GetService("TweenService")

local door = Instance.new("Part")
door.Anchored = true
door.Parent = workspace

local info = TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local open = TweenService:Create(door, info, { CFrame = door.CFrame * CFrame.new(0, 8, 0) })
open.Completed:Once(function(state)
	print("door tween finished:", state)
end)
open:Play()
```

- Tween **anchored** parts or UI. For unanchored/physics objects use constraints.
- Tweening on the server replicates every frame and stutters: for visual-only motion, tween on each client
  (the server sets the final state or an attribute clients react to).
- Models: tween a `CFrameValue` and call `model:PivotTo(value)` in its `Changed` handler, or tween the
  primary part with the rest welded to it.
- `TweenService:GetValue(alpha, style, direction)` for custom interpolation; `SmoothDamp` for follow motion.

## Tools

`Tool` in `StarterPack`/`Backpack` with a `Handle` part (or `RequiresHandle = false`). `Equipped`,
`Unequipped`, `Activated` fire on both client and server (`Activated` comes from the client: validate
rate and state on the server). Keep weapon logic in modules and use tags rather than scripts inside
every tool clone.

## Character Controller Library (beta)

Roblox's CCL (`require("@rbx/AvatarAbilities")`) replaces the fixed Humanoid state machine with
composable **abilities** (Running, Jumping, Climbing, custom Dash...) coordinated by labels, sensors,
conditions (`StartsWhen`/`RunsWhile` with `All`/`Any`/`Not`), conflicts (`Blocks`/`Stops`/`Suspends`),
and lifecycle callbacks. Enable it via **File → Beta Features** and **Avatar Settings → Movement →
Abilities**. Only use it when the project has opted in; APIs may change while in beta.
Sketch: [references/character-controller-library.md](#reference-references-character-controller-library-md).

## Related skills

`roblox-npc-ai` (NPC movement), `roblox-physics` (ragdolls, knockback), `roblox-input` (ability inputs),
`roblox-security` (movement/damage validation), `roblox-game-systems` (combat).

---

<a id="reference-references-character-controller-library-md"></a>

## Appendix: references/character-controller-library.md

### Character Controller Library (CCL) — beta

Source: Roblox "Character Controller Library" and "Custom abilities" docs (2026). Beta: enable
**File → Beta Features → AvatarAbilities Character Controller Library**, then **Avatar Settings →
Movement → Abilities → Character Controller Library**. APIs may change; re-check the docs.

## Concepts

- **Ability**: a table (`AvatarAbilities.AbilityDefinition`) in a ModuleScript shared by server and client.
- **Labels**: named bits in a 64-bit world mask. Active abilities broadcast `Labels`; `TimedLabels`
  (`OnStart`, `OnStop` with durations in seconds, `Consumes` list) broadcast or remove labels temporarily.
- **Sensors**: engine facts such as `Identifiers.Sensor.Ground`.
- **Conditions**: `StartsWhen` / `RunsWhile` built from labels, sensors, and `Rule.All`, `Rule.Any`, `Rule.Not`
  (`Not` takes a single label). They compile to bitmask math.
- **Conflicts**: `Blocks`, `Stops`, `Suspends`, `ExclusiveGroup`.
- **Input**: `{ InputName = "Dash", Mode = "Press", ActionSlot = 5 }` — injected into `StartsWhen`.
- **Callbacks**: `OnSetup`, `OnStart`, `OnUpdate`, `OnStop`, `OnTeardown` with
  `(managerCtx: AvatarAbilities.ManagerContext, abilityCtx: AvatarAbilities.AbilityContext)`.
  `managerCtx.AbilityOwner` is the character; `abilityCtx.Config` / `abilityCtx.State` hold per-ability config and replicated state.

## Custom dash ability

```luau
-- ReplicatedStorage/CustomAbilities/Dash (ModuleScript)
local AvatarAbilities = require("@rbx/AvatarAbilities")
local Identifiers = AvatarAbilities.Identifiers
local Rule = AvatarAbilities.Rule
local Sensor = Identifiers.Sensor
local All, Not = Rule.All, Rule.Not

local Dash: AvatarAbilities.AbilityDefinition = {
	Name = "Dash",
	Labels = { "Dashing" },
	StartsWhen = All(Sensor.Ground, Not("DashCooldown")),
	RunsWhile = "DashWindow",
	Input = { InputName = "Dash", Mode = "Press", ActionSlot = 5 },
	TimedLabels = {
		OnStart = { DashWindow = 0.2 }, -- active for 0.2 s
		OnStop = { DashCooldown = 1.0 }, -- then 1 s cooldown
	},
}

function Dash.OnStart(managerCtx: AvatarAbilities.ManagerContext, _abilityCtx: AvatarAbilities.AbilityContext)
	local rootPart = managerCtx.AbilityOwner.PrimaryPart
	if rootPart then
		rootPart:ApplyImpulse(managerCtx.RootLookVector * 80 * rootPart.AssemblyMass)
	end
end

return Dash
```

## Registering abilities (server)

```luau
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AvatarAbilities = require("@rbx/AvatarAbilities")

local CUSTOM_ABILITIES = {
	ReplicatedStorage.CustomAbilities.Dash,
}

local function onCharacterAdded(character: Model)
	local actor = character:WaitForChild("AbilityManagerActor", 10)
	if not actor then
		return
	end
	while not actor:IsDescendantOf(game) do
		actor.AncestryChanged:Wait()
	end
	for _, abilityModule in CUSTOM_ABILITIES do
		AvatarAbilities.addAbilityForCharacter(character, abilityModule) -- pass the module, don't require it
	end
end

local function onPlayerAdded(player: Player)
	player.CharacterAdded:Connect(onCharacterAdded)
	if player.Character then
		task.spawn(onCharacterAdded, player.Character)
	end
end

Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in Players:GetPlayers() do
	onPlayerAdded(player)
end
```

Callbacks run in both the predicted client simulation and the authoritative server simulation: keep
them deterministic (no `math.random` without shared seeds, no client-only state).




# roblox-code-review

> Source file: `sources/roblox/assistant-format/roblox-code-review.md`


---
name: roblox-code-review
description: Review Roblox/Luau code for exploits, data loss, memory leaks, performance problems, lifecycle bugs, policy issues, and deprecated or superseded APIs, using a severity-ranked checklist and the full 2026 deprecation map. Use when reviewing a PR or script, auditing a game before launch, modernizing legacy code, or asked what is wrong with some Roblox code.
enabled: true
---
# Roblox code review

Review in severity order. Report each finding with **file:line, severity, what breaks, and the fix**.
Verify claims against the code (and the engine reference when unsure) — don't pattern-match blindly.

## Severity guide

| Severity | Examples |
| --- | --- |
| **Critical** | Client-authoritative rewards/damage/currency; unvalidated remote args (NaN, instance spoofing); purchases granted outside `ProcessReceipt` or non-idempotent; data saved with `SetAsync` from multiple servers without session locking; secrets/API keys in replicated code; unfiltered player text shown to others. |
| **High** | Data loss paths (no `BindToClose`, saving default data after a failed load, no retry); memory leaks (connections, player-keyed tables); `InvokeClient`; per-frame remotes; infinite yields (`WaitForChild` without timeout on optional instances, `RemoteFunction` handlers that can yield forever); streaming-unsafe client indexing. |
| **Medium** | Deprecated/superseded APIs; `wait`/`spawn`/`delay`; polling loops; server-side tweens; missing `pcall` on network/yielding APIs; missing late-joiner handling; race conditions on `CharacterAdded`. |
| **Low** | Style, naming, missing types, magic numbers, dead code, minor inefficiencies. |

## Checklist

**Security** (`roblox-security`)
- Every `OnServerEvent`/`OnServerInvoke`: types checked with `typeof`, numbers `math.isfinite`, strings
  length/UTF-8 checked, instances `IsA` + `IsDescendantOf(trusted)`, rate limited, context checked.
- No server-only logic, admin lists, or secrets in `ReplicatedStorage`/`StarterPlayer`/`Workspace`.
- `ProximityPrompt`/`ClickDetector`/`Touched` handlers re-validate distance/state on the server.
- Gameplay-critical unanchored parts are server-owned.

**Data** (`roblox-data-stores`)
- Session locking (ProfileStore or equivalent); `UpdateAsync` for read-modify-write; retries with backoff.
- `BindToClose` flushes saves in parallel; no saves of `Instance`/`Vector3`/mixed tables.
- Failed loads never overwritten with defaults; player-keyed tables cleared on leave.
- Keys stable (`User_{UserId}`), Studio uses a separate store/universe.

**Monetization** (`roblox-monetization`)
- Single `ProcessReceipt`; idempotent by `PurchaseId`; returns `PurchaseGranted` only after persisting.
- Pass perks checked on join **and** after in-session purchase; prices not hardcoded; paid random items
  disclose odds and respect `PolicyService`.

**Correctness & lifecycle** (`roblox-architecture`)
- Handles players already in game (`for _, p in Players:GetPlayers()`) and characters already spawned.
- Per-character state rebuilt on respawn; per-player state cleaned on `PlayerRemoving`.
- No yields at module top level; no circular requires; one owner per piece of state.
- Deferred-event safe (doesn't rely on handlers running synchronously).
- Client code streaming-safe (`WaitForChild`/nil checks for `Workspace` content).

**Performance** (`roblox-performance`)
- No per-frame `FindFirstChild`/`GetDescendants`/`Instance.new`; params objects reused.
- Event-driven instead of polling; think loops throttled and staggered.
- Tweens and cosmetic effects on clients; remotes batched/throttled; payloads minimal.
- Connections disconnected / instances destroyed; no unbounded caches.

**Text & safety** (`roblox-text-chat`)
- All player-authored text shown to others filtered server-side (`FilterStringAsync`), fail closed.
- Chat uses `TextChatService`; public editable text rate-limited (≥ 1 minute).

**Modern API usage**
- `task.*`, `*Async` variants, `Raycast`, mover constraints, `PivotTo`, `Animator:LoadAnimation`,
  `TextChatService`, `UIDragDetector`, `workspace` collision-group APIs, `CreatePath`+`ComputeAsync`.
- Full map of deprecated and superseded members: [references/deprecated-apis.md](#reference-references-deprecated-apis-md).

**Code quality** (`roblox-luau`)
- `--!strict` with typed public APIs; services via `GetService`; no `_G`/`shared`.
- Clear module boundaries; config separated from logic; tests for pure logic (`roblox-testing`).

## Output format

```text
## Summary
<2–3 sentences: overall risk, the most important fixes>

## Findings
1. [Critical] src/server/Shop.server.luau:42 — Price read from client argument.
   Impact: exploiters buy anything for 0 coins. Fix: look up ITEMS[itemId].price on the server.
2. [High] ...

## Modernization (optional)
- Replace `wait()` → `task.wait()` (12 occurrences) ...
```

Offer to apply fixes; when fixing, keep behavior identical except for the bug, and re-run the relevant
checks (type check, tests, Studio playtest via `roblox-studio-mcp`).

---

<a id="reference-references-deprecated-apis-md"></a>

## Appendix: references/deprecated-apis.md

### Deprecated and superseded Roblox APIs (engine reference, Studio 0.740, September 2026)

"Superseded" members still work but have a documented replacement — treat them as deprecated in new
code. Search this file for the member you're looking at. Camel-case aliases (`:findFirstChild`,
`:remove`, `.className`, ...) are all deprecated in favor of their PascalCase versions.

## Globals and libraries

| Deprecated | Use |
| --- | --- |
| `wait()` / `spawn()` / `delay()` | `task.wait()` / `task.spawn()` / `task.delay()` |
| `ypcall`, `elapsedTime`, `version`, `printidentity`, `stats()` | `pcall`, `os.clock`/`time()`, — , — , `game:GetService("Stats")` |
| `getfenv` / `setfenv` | nothing (disables optimizations) |
| `table.getn`, `table.foreach`, `table.foreachi` | `#t`, `for k, v in t do` |
| `Ray.new` + `FindPartOnRay*` | `workspace:Raycast(origin, direction, RaycastParams)` |
| `Region3` + `FindPartsInRegion3*`, `IsRegion3Empty*` | `workspace:GetPartBoundsInBox(cframe, size, OverlapParams)` |

## Players and characters

| Deprecated | Use |
| --- | --- |
| `Player:LoadCharacter()` | `Player:LoadCharacterAsync()` |
| `Player:LoadCharacterWithHumanoidDescription()` | `LoadCharacterWithHumanoidDescriptionAsync()` |
| `Player:LoadCharacterAppearance()`, `Player.CharacterAppearance`, `Players:GetCharacterAppearanceAsync()` | `HumanoidDescription` APIs |
| `Player:GetRankInGroup(Async)`, `Player:GetRoleInGroup(Async)` | `GroupService:GetRolesInGroupAsync()` |
| `Player:IsInGroup()` | `Player:IsInGroupAsync()` |
| `Player:IsFriendsWith()`, `IsBestFriendsWith()` | `Player:IsFriendsWithAsync()` |
| `Player:GetFriendsOnline()` | `Player:GetFriendsOnlineAsync()` |
| `Player.MembershipType` | `Player.HasRobloxSubscription` |
| `Player:Save*/Load*`, `DataReady`, `WaitForDataReady`, `DataComplexity` | `DataStoreService` |
| `Players.NumPlayers` | `#Players:GetPlayers()` |
| `Players:GetHumanoidDescriptionFromUserId/OutfitId()` | `...Async()` variants |
| `Players:CreateHumanoidModelFromDescription/UserId()` | `...Async()` variants |
| `Humanoid:LoadAnimation()`, `AnimationController:LoadAnimation()` | `Animator:LoadAnimation()` |
| `Humanoid:ApplyDescription()` / `ApplyDescriptionReset()` / `PlayEmote()` | `...Async()` variants |
| `Humanoid:*Status*` (RbxStatus), `Humanoid.Torso/LeftLeg/RightLeg` (R6-only) | attributes/tags; R15 body parts |
| `AnimationTrack.KeyframeReached` | `AnimationTrack:GetMarkerReachedSignal(name)` |
| `KeyframeSequenceProvider:GetKeyframeSequence*`, `AnimationClipProvider:GetAnimationClip*` | `AnimationClipProvider:GetAnimationClipAsync()` |
| `PoseBase.Weight`, `Pose.MaskWeight` | `AnimationTrack:AdjustWeight()` |

## Physics and parts

| Deprecated | Use |
| --- | --- |
| `BodyVelocity`, `BodyPosition`, `BodyGyro`, `BodyForce`, `BodyThrust`, `BodyAngularVelocity`, `RocketPropulsion` | `LinearVelocity`, `AlignPosition`, `AlignOrientation`, `VectorForce`, `AngularVelocity`, `LineForce` |
| `BasePart.Velocity` / `RotVelocity` | `AssemblyLinearVelocity` / `AssemblyAngularVelocity` (or `ApplyImpulse`) |
| `BasePart.Friction/Elasticity/SpecificGravity` | `CustomPhysicalProperties` |
| `BasePart:MakeJoints/BreakJoints`, `Model:MakeJoints`, surface joints (`Glue`, `Snap`, `Rotate*`, `Motor`, `ManualWeld`), `JointsService` | `WeldConstraint`, `HingeConstraint`, `GetJoints()` + `Destroy()` |
| `BasePart:GetRenderCFrame()` | `BasePart.CFrame` |
| `BasePart.StoppedTouching`, `LocalSimulationTouched` | `TouchEnded`, `Touched` |
| `PhysicsService:CreateCollisionGroup/RemoveCollisionGroup/GetCollisionGroups` | `workspace:RegisterCollisionGroup/UnregisterCollisionGroup/GetRegisteredCollisionGroups` |
| `PhysicsService:RegisterCollisionGroup`, `CollisionGroupSetCollidable`, `CollisionGroupsAreCollidable`, `IsCollisionGroupRegistered`, `RenameCollisionGroup`, `UnregisterCollisionGroup`, `GetMaxCollisionGroups` (superseded) | same methods on `workspace` (WorldRoot) |
| `PhysicsService:SetPartCollisionGroup`, `GetCollisionGroupId/Name`, `CollisionGroupContainsPart`, `BasePart.CollisionGroupId` | `BasePart.CollisionGroup` (string) |
| `Model:SetPrimaryPartCFrame()` / `GetPrimaryPartCFrame()` | `Model:PivotTo()` / `Model:GetPivot()` |
| `Model:GetModelCFrame()` / `GetModelSize()` | `GetPivot()`/`GetBoundingBox()` / `GetExtentsSize()` |
| `AlignOrientation.PrimaryAxisOnly` | `AlignOrientation.AlignType` |
| `Attachment.Rotation/WorldRotation`, `Get/SetAxis`, `Get/SetSecondaryAxis` | `Orientation`/`WorldOrientation`, `Axis`/`SecondaryAxis` properties / `CFrame` |
| `TorsionSpringConstraint.LimitEnabled` | `LimitsEnabled` |
| `VehicleSeat.Steer` / `Throttle` | `SteerFloat` / `ThrottleFloat` |
| `SkateboardPlatform`, `Flag`, `FlagStand` | custom systems |
| `FormFactorPart.FormFactor` | `Size` directly |

## Workspace, world, rendering

| Deprecated | Use |
| --- | --- |
| `Workspace.FilteringEnabled` | nothing (always on) |
| `game.Workspace`, `game.lighting` | `workspace`, `game:GetService("Lighting")` |
| `Lighting.Technology` (superseded) | `Lighting.LightingStyle` + `PrioritizeLightingQuality` |
| `Lighting.Outlines`, `ShadowColor`, `GetMoonPhase` | nothing |
| `Decal.Texture`, `Decal.TextureContent` (superseded) | `Decal.ColorMapContent` |
| `Decal.Shiny/Specular` | `SurfaceAppearance` / materials |
| `Terrain:SetCell/GetCell/SetCells/AutowedgeCell(s)/GetWaterCell/SetWaterCell`, `ConvertToSmooth`, `IsSmooth` | `FillBlock/FillBall/ReadVoxels/WriteVoxels` |
| `Sparkles.Color`, `ParticleEmitter.VelocitySpread`, `SelectionBox/Sphere.SurfaceColor`, `GuiBase3d.Color` | `SparkleColor`, `SpreadAngle`, `SurfaceColor3`, `Color3` |
| `Camera.CoordinateFrame`, `Camera:Interpolate`, `InterpolationFinished`, `SetRoll/GetRoll`, `PanUnits/TiltUnits`, `SetCameraPanMode` | `Camera.CFrame`, `TweenService`, CFrame math |
| `Hint`, `Message` | `TextLabel` in a `ScreenGui` |
| `Hat` | `Accessory` |
| `Skin` | `BodyColors` |
| `HopperBin`, `Hopper` | `Tool`, `StarterPack` |
| `FloorWire`, `SelectionPartLasso`, `SelectionPointLasso` | `Beam` |
| `CustomEvent`, `CustomEventReceiver` | `BindableEvent` (or a Luau signal module) |
| `IntConstrainedValue`, `DoubleConstrainedValue` | `IntValue`/`NumberValue` + `math.clamp`, or attributes |
| `Debris.MaxItems` | nothing |
| `Instance:Remove()` | `Instance:Destroy()` / `Parent = nil` |
| `Instance.RobloxLocked` | nothing |
| `DataModel.OnClose` | `game:BindToClose()` |
| `DataModel.VIPServerId/VIPServerOwnerId` | `PrivateServerId` / `PrivateServerOwnerId` |
| `Workspace.AvatarUnificationMode` (deprecation planned Dec 1, 2026) | remove dependencies on it |
| `DataModel:GetRemoteBuildMode()` | `RunService:IsServer()` |
| `DataModel.ItemChanged` | `Instance.Changed` / `GetPropertyChangedSignal` |
| `BaseScript.LinkedSource`, `ModuleScript.LinkedSource` | Packages |
| `CollectionService.ItemAdded/ItemRemoved`, `GetCollection` | `GetInstanceAddedSignal/GetInstanceRemovedSignal`, `GetTagged` |

## UI and input

| Deprecated | Use |
| --- | --- |
| `GuiObject:TweenPosition/TweenSize/TweenSizeAndPosition` | `TweenService:Create()` |
| `GuiObject.Draggable`, `DragBegin`, `DragStopped` | `UIDragDetector` |
| `GuiObject.BackgroundColor/BorderColor/Transparency` | `BackgroundColor3`/`BorderColor3`/`BackgroundTransparency` |
| `TextLabel/TextButton/TextBox.FontSize`, `TextColor`, `TextWrap` | `TextSize`, `TextColor3`, `TextWrapped` |
| `StarterGui.ResetPlayerGuiOnSpawn` | `ScreenGui.ResetOnSpawn` |
| `GuiService:IsTenFootInterface()` (superseded) | `GuiService.ViewportDisplaySize` |
| `GuiService.IsModalDialog`, `IsWindows`, `AddSelectionParent/Tuple`, `RemoveSelectionGroup` | `SelectionGroup`, `UserInputService.PreferredInput` |
| `UIGridStyleLayout:SetCustomSortFunction` | `SortOrder = LayoutOrder`/`Name` |
| `Mouse.KeyDown/KeyUp` | `UserInputService` / Input Action System |
| `UserInputService.ModalEnabled` | `GuiService.TouchControlsEnabled` |
| `UserInputService.VREnabled`, `UserHeadCFrame`, `GetUserCFrame`, `UserCFrameChanged` | `VRService` equivalents |
| `ContextActionService:BindActionToInputTypes` | `BindAction` (or Input Action System) |
| `InputAction:Fire()` | `InputBinding:Fire()` |
| `UserGameSettings.ControlMode` | `UserInputService.MouseBehavior` for shift-lock style control |

## Services

| Deprecated | Use |
| --- | --- |
| `MarketplaceService:GetProductInfo()` | `GetProductInfoAsync()` |
| `MarketplaceService:PlayerOwnsAsset()` / `PlayerOwnsBundle()` | `...Async()` variants |
| `MarketplaceService:PromptPremiumPurchase()` | `PromptRobloxSubscriptionPurchase()` |
| `GamePassService:PlayerHasPass()` | `MarketplaceService:GetPassOwnershipAsync()` (`UserOwnsGamePassAsync` still works) |
| `BadgeService:AwardBadge()` / `UserHasBadge()` / `IsDisabled()` / `IsLegal()` | `AwardBadgeAsync()` / `UserHasBadgeAsync()` / `GetBadgeInfoAsync().IsEnabled` / — |
| `TeleportService:Teleport`, `TeleportToPlaceInstance`, `TeleportToPrivateServer`, `TeleportPartyAsync`, `TeleportToSpawnByName` | `TeleportService:TeleportAsync()` + `TeleportOptions` |
| `TeleportService:ReserveServer()` / `ReserveServerAsync()`, `TeleportOptions.ShouldReserveServer` / `ReservedServerAccessCode` | `TeleportOptions.ReservedServerId = HttpService:GenerateGUID(false)` |
| `AssetService:PromptCreateAssetAsync()` (removed) | `PromptCreatePlatformContentAsync()` |
| `TeleportService.CustomizedTeleportUI` | `SetTeleportGui` |
| `GlobalDataStore:OnUpdate()` | `MessagingService` |
| `DataStore:RemoveVersionAsync()` | versions expire automatically; `RemoveAsync` for keys |
| `PathfindingService:FindPathAsync()` (superseded), `ComputeRawPathAsync`, `ComputeSmoothPathAsync`, `Path:GetPointCoordinates`, `Path:CheckOcclusionAsync` | `CreatePath()` + `Path:ComputeAsync()`, `GetWaypoints()`, `Path.Blocked` |
| `AnalyticsService:FireEvent/FireCustomEvent/FireInGameEconomyEvent/FirePlayerProgressionEvent/FireLogEvent` | `LogCustomEvent`, `LogEconomyEvent`, `LogProgressionEvent` (+ Start/Complete/Fail), `LogFunnelStepEvent` |
| `Chat` service, `Chat:FilterStringForPlayerAsync`, legacy ChatService modules, `TextChatService.ChatVersion` | `TextChatService`; `TextService:FilterStringAsync` |
| `TextFilterResult:GetChatForUserAsync()` (returns empty string) | `TextChannel`s for chat; `GetNonChatStringForUserAsync/ForBroadcastAsync` for other text |
| `TextService:FilterAndTranslateStringAsync()` | `FilterStringAsync` |
| `LocalizationService:GetTranslatorForPlayer()` | `GetTranslatorForPlayerAsync()` |
| `LocalizationTable:GetString/GetContents/SetContents/SetEntry/RemoveKey`, `DevelopmentLanguage` | `GetTranslator`, `GetEntries/SetEntries`, `RemoveEntry`, `SourceLocaleId` |
| `InsertService:Insert/GetFreeModels/GetFreeDecals`, sets APIs | `LoadAsset`, `GetFreeModelsAsync`, `GetFreeDecalsAsync` |
| `AssetService:SearchAudio/GetAssetIdsForPackage` | `SearchAudioAsync`/`GetAssetIdsForPackageAsync` |
| `AudioPlayer.AssetId` | `AudioPlayer.Asset` |
| `Sound.Pitch`, `Sound.MinDistance/MaxDistance/EmitterSize` | `PlaybackSpeed`, `RollOffMinDistance/RollOffMaxDistance` |
| `SocialService:PromptLinkSharing()` | `PromptLinkSharingAsync()` |
| `OpenCloudService`, `OpenCloudApiV1` | `HttpService:RequestAsync` with an API key secret |
| `ContentProvider:Preload()` | `PreloadAsync()` |
| `Stats.HeartbeatTimeMs/PhysicsStepTimeMs` | `HeartbeatTime`/`PhysicsStepTime` |
| `TestService:Run()`, `FunctionalTest` | `TestService:RunAsync()` / a test framework (Jest Lua) |
| `Teams:RebalanceTeams()`, `Team.Score`, `Team.AutoColorCharacters` | custom logic |
| `PointsService` | badges / your own progression |
| `AdService:ShowVideoAd`, `AdGui.OnAdEvent` | Rewarded video via `AdService:ShowRewardedVideoAdAsync` |
| `GenerationService:GenerateMeshAsync` (scheduled for deprecation) | `GenerateModelAsync` |




# roblox-data-stores

> Source file: `sources/roblox/assistant-format/roblox-data-stores.md`


---
name: roblox-data-stores
description: Persistence and cross-server data - DataStoreService (UpdateAsync, retries, budgets, limits), session locking with ProfileStore, schema migrations, OrderedDataStore leaderboards, MemoryStore queues/sorted maps/hash maps, MessagingService, right-to-be-forgotten. Use when saving player data, building leaderboards or queues, or fixing data loss, duplication, or throttling.
enabled: true
---
# Roblox data stores and cloud services

## Choose the service

| Need | Service | Notes |
| --- | --- | --- |
| Player progress, inventory, settings | **DataStore** via ProfileStore (session-locked) | One key per player (`User_{UserId}`), ≤ 4 MB. |
| Global leaderboards | `OrderedDataStore` | Integer values only; periodic updates, cached reads. |
| Fast, temporary, cross-server state | `MemoryStoreService` | Sorted maps, queues, hash maps; everything expires (TTL ≤ 45 days). |
| Matchmaking queues, live events, server lists | MemoryStore queue / sorted map | Not durable — never the only copy of valuable data. |
| Broadcast to all servers | `MessagingService` | ≤ 1 kB per message, best effort, no delivery guarantee. |
| Values changed by live-ops without publishing | Experience configs (`ConfigService`) | See `roblox-analytics-liveops`. |

## Player data: use session locking

Two servers must never own the same player's data at once (teleports, fast rejoins), or items duplicate
and progress is lost. **ProfileStore** (loleris) implements session locking, auto-save, and
`BindToClose` flushing, and is the recommended default. Install it from Wally/the Creator Store and put
it in `ServerScriptService`.

```luau
-- ServerScriptService/Server/Services/DataService.luau (ProfileStore)
local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")

local ProfileStore = require(ServerScriptService.ServerPackages.ProfileStore)

local TEMPLATE = {
	version = 1,
	coins = 0,
	inventory = {} :: { [string]: number },
}
type PlayerData = typeof(TEMPLATE)

local PlayerStore = ProfileStore.New("PlayerData", TEMPLATE)
local profiles: { [Player]: typeof(PlayerStore:StartSessionAsync("")) } = {}

local function onPlayerAdded(player: Player)
	local profile = PlayerStore:StartSessionAsync(`User_{player.UserId}`, {
		Cancel = function()
			return player.Parent ~= Players -- stop waiting if the player left
		end,
	})
	if profile == nil then
		player:Kick("Could not load your data. Please rejoin.")
		return
	end
	profile:AddUserId(player.UserId) -- GDPR / right-to-be-forgotten linkage
	profile:Reconcile() -- fill in fields added to TEMPLATE since this profile was created
	profile.OnSessionEnd:Connect(function()
		profiles[player] = nil
		player:Kick("Your data was loaded on another server. Please rejoin.")
	end)
	if player.Parent == Players then
		profiles[player] = profile
	else
		profile:EndSession() -- left while loading
	end
end

for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end
Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(function(player)
	local profile = profiles[player]
	if profile then
		profile:EndSession() -- saves and releases the lock
	end
end)

local DataService = {}
function DataService.get(player: Player): PlayerData?
	local profile = profiles[player]
	return profile and profile.Data
end
return DataService
```

Mutate `profile.Data` directly on the server (it is cached in memory and auto-saved). Don't
`SetAsync` per change. Check the ProfileStore docs for the exact current API before relying on less
common features (global updates, `MessageAsync`, mock stores for Studio).

## Raw DataStoreService rules (when not using a wrapper)

- **Buffer in memory**: load once on join, mutate the in-memory table, save periodically (e.g. every
  2–5 minutes with random jitter), on leave, at checkpoints (purchases), and in `game:BindToClose`.
- **`UpdateAsync` over `SetAsync`** whenever the write depends on the old value or multiple servers may
  write the key. The transform function must be pure and fast (no yields); return `nil` to cancel.
- **Retry transient errors** with exponential backoff + jitter, capped attempts; process retries for
  a key in order (an old retry must not overwrite newer data). Treat a failed write as "outcome unknown".
- Never save `Instance`s, `Vector3`, `CFrame`, functions, or mixed/sparse tables: store plain tables,
  numbers, strings, booleans, and `buffer`s. Serialize datatypes (`{ x, y, z }`). Validate UTF-8 strings.
- Keys and data store names ≤ 50 characters; value ≤ 4,194,304 characters after JSON encoding.
- Stable key patterns (`User_{UserId}`), never display names. Few data stores, few keys per player.
- Studio needs **File → Experience Settings → Security → Enable Studio Access to API Services**; use a separate test
  universe or a different data store name so testing never touches production data.

Complete raw implementation (session lock, autosave, BindToClose, retries):
[references/raw-datastore.md](#reference-references-raw-datastore-md).

## Budgets and limits (2026)

| Limit | Value |
| --- | --- |
| Experience-wide standard reads / writes | `300 + 40 × CCU` / `300 + 20 × CCU` per minute (shared with Open Cloud) |
| Default per-server reads/writes | `60 + 40 × players` per minute each (configurable) |
| Ordered writes per server | `30 + 5 × players` per minute |
| Per-key throughput | 25 MB/min read, 4 MB/min write |
| Storage (latest versions, compressed) | `500 MB + 1 MB × lifetime users` per experience |
| Queue per request type | 30 pending requests, then errors 301–306 |

- `UpdateAsync` consumes both read and write budget.
- Check `DataStoreService:GetRequestBudgetForRequestType(Enum.DataStoreRequestType.StandardWrite)` before
  bulk work; tune per-server limits once at startup with `SetRateLimitForRequestType`.
- Don't pre-compress data; Roblox compresses automatically. Shard only genuinely hot keys.
- Use versions (`ListVersionsAsync`, `GetVersionAtTimeAsync`) to restore data instead of writing backup keys.

## Schema versioning and migrations

Store a `version` field. On load, run ordered migration functions until the data reaches the current
version, then reconcile defaults. Never delete fields in the same release that stops writing them;
never reuse field names with different meanings.

```luau
--!strict
type Data = { [string]: any }

local MIGRATIONS: { (Data) -> () } = {
	[1] = function(data) -- v1 -> v2: "gold" renamed to "coins"
		data.coins = data.gold or 0
		data.gold = nil
	end,
	[2] = function(data) -- v2 -> v3: inventory list -> counts
		local counts: { [string]: number } = {}
		for _, itemId in data.inventory or {} do
			counts[itemId] = (counts[itemId] or 0) + 1
		end
		data.inventory = counts
	end,
}
local CURRENT_VERSION = #MIGRATIONS + 1

local function migrate(data: Data): Data
	local version = data.version or 1
	while version < CURRENT_VERSION do
		MIGRATIONS[version](data)
		version += 1
	end
	data.version = CURRENT_VERSION
	return data
end

print(migrate({ gold = 5, inventory = { "Sword", "Sword" } }))
```

## Leaderboards (OrderedDataStore)

- Values must be integers. Write on a schedule or on meaningful change, not every increment.
- Read top N with `GetSortedAsync(false, 100)` on **one** server loop (e.g. every 60 s), cache the
  result, and replicate to clients. Don't let every server/client read constantly.
- For "this week" boards, include the period in the store name (`Wins_2026W39`) or use a MemoryStore sorted map.
- **Roblox-native leaderboards** (fully released): register the `OrderedDataStore` in Creator Hub (game →
  leaderboards) and toggle "Active leaderboard"; Roblox renders persistent Global and Friends tabs in the
  player list. The store stays the source of truth (one active board per game). Initialize each player's
  score on join so the tabs render correctly.

## MemoryStore essentials

- Quotas are experience-wide: memory `64 KB + 1.2 KB × users`; requests `1000 + 120 × CCU` units/min.
- `MemoryStoreSortedMap`: ranked data, server browsers, live leaderboards (`SetAsync` with expiration,
  `GetRangeAsync`, `UpdateAsync`).
- `MemoryStoreQueue`: matchmaking/work queues (`AddAsync`, `ReadAsync` + `RemoveAsync` with the returned id
  after successful processing, invisibility timeout for crash safety).
- `MemoryStoreHashMap`: high-volume key-value without sorting (`SetAsync`, `GetAsync`, `UpdateAsync`, `ListItemsAsync`).
- Always set expirations; handle throttling (`pcall` + retry); keep items small.
- Sorted-map and hash-map `UpdateAsync` retry write conflicts internally (jittered backoff, re-reading the
  latest value), so the transform function can run several times: keep it pure, no side effects.

## MessagingService essentials

- Message ≤ 1 kB. Per server: `600 + 240 × players` sends/min; `20 + 8 × players` subscriptions.
- Delivery is **best effort** and not ordered: use it for notifications ("refresh your cache",
  global announcements), never as the source of truth. Pair with DataStore/MemoryStore for state.
- Wrap `SubscribeAsync`/`PublishAsync` in `pcall`; they can fail or yield.

More code (MemoryStore queue matchmaking, cross-server announcement, RTBF): [references/memory-and-messaging.md](#reference-references-memory-and-messaging-md).

## Right to be forgotten

Use static key patterns so **automated RTBF** (configured in Creator Dashboard) can delete player data
templates like `PlayerData/User_{userId}`. Otherwise handle the right-to-erasure webhook (see
`roblox-open-cloud`). Link keys to user IDs: `SetAsync(key, value, { userId })`, return them as the second value from an
`UpdateAsync` transform, or call ProfileStore's `AddUserId`.

## Related skills

`roblox-security` (duplication and trade exploits), `roblox-monetization` (receipts),
`roblox-open-cloud` (external access, bulk operations), `roblox-teleport-matchmaking`.

---

<a id="reference-references-memory-and-messaging-md"></a>

## Appendix: references/memory-and-messaging.md

### MemoryStore and MessagingService recipes

## Matchmaking queue (MemoryStoreQueue)

```luau
--!strict
local MemoryStoreService = game:GetService("MemoryStoreService")

local queue = MemoryStoreService:GetQueue("Ranked1v1", 30) -- 30 s invisibility timeout
local EXPIRATION = 300

local function enqueue(player: Player)
	local ok, err = pcall(function()
		queue:AddAsync({ userId = player.UserId, rating = 1000 }, EXPIRATION)
	end)
	if not ok then
		warn("enqueue failed:", err)
	end
end

-- One matchmaker loop (e.g. on every server, or a dedicated lobby server).
local function matchmakeOnce()
	local ok, items, readId = pcall(function()
		return queue:ReadAsync(2, true, 5) -- exactly 2 items or none; wait up to 5 s
	end)
	if not ok or not items or #items < 2 then
		return
	end
	-- Reserve a server and teleport both players (see roblox-teleport-matchmaking) ...
	-- Only after success, remove the items; otherwise they reappear after the invisibility timeout.
	pcall(function()
		queue:RemoveAsync(readId)
	end)
end

return { enqueue = enqueue, matchmakeOnce = matchmakeOnce }
```

For many game modes and skill-based matching, prefer Roblox's built-in **matchmaking** (configurable
scoring for which server a player joins) where it fits, and see `roblox-teleport-matchmaking`.

## Live leaderboard / server list (MemoryStoreSortedMap)

```luau
--!strict
local MemoryStoreService = game:GetService("MemoryStoreService")

local servers = MemoryStoreService:GetSortedMap("ActiveServers")

local function heartbeat(playerCount: number)
	pcall(function()
		-- value, expiration (s), sort key: sorts by player count
		servers:SetAsync(game.JobId, { players = playerCount, placeId = game.PlaceId }, 60, playerCount)
	end)
end

local function topServers(): { any }
	local ok, entries = pcall(function()
		return servers:GetRangeAsync(Enum.SortDirection.Descending, 20)
	end)
	return if ok then entries else {}
end

return { heartbeat = heartbeat, topServers = topServers }
```

Entries are `{ key, value, sortKey }`. Refresh with a TTL shorter than the heartbeat interval × 2 so
dead servers disappear on their own.

## Atomic counters (MemoryStoreHashMap)

```luau
--!strict
local MemoryStoreService = game:GetService("MemoryStoreService")

local counters = MemoryStoreService:GetHashMap("EventCounters")

local function increment(name: string, by: number): number?
	local ok, result = pcall(function()
		return counters:UpdateAsync(name, function(old: number?)
			return (old or 0) + by
		end, 86400)
	end)
	return if ok then result else nil
end

return increment
```

## Cross-server announcements (MessagingService)

```luau
--!strict
local MessagingService = game:GetService("MessagingService")
local Players = game:GetService("Players")

local TOPIC = "Announcements"

local function publish(text: string)
	local ok, err = pcall(function()
		MessagingService:PublishAsync(TOPIC, { text = text, from = game.JobId }) -- ≤ 1 kB
	end)
	if not ok then
		warn("publish failed:", err)
	end
end

task.spawn(function()
	local ok, err = pcall(function()
		MessagingService:SubscribeAsync(TOPIC, function(message)
			local payload = message.Data -- message.Sent is the publish timestamp
			if typeof(payload) == "table" and typeof(payload.text) == "string" then
				for _, player in Players:GetPlayers() do
					print(`announce to {player.Name}: {payload.text}`)
				end
			end
		end)
	end)
	if not ok then
		warn("subscribe failed:", err)
	end
end)

return publish
```

- Any text shown to players that originated from a player must be filtered (`roblox-text-chat`).
- Messages can be missed (server starting, throttling). For state that must converge, store it in a
  DataStore/MemoryStore and use messages only as a "go re-read" hint.

## Data store vs memory store

| | DataStore | MemoryStore |
| --- | --- | --- |
| Durability | Persistent, versioned | Expires (≤ 45 days); evicted at quota |
| Latency | Higher | Low |
| Use | Player progress, purchases, anything valuable | Queues, live rankings, sessions, locks, caches |

---

<a id="reference-references-raw-datastore-md"></a>

## Appendix: references/raw-datastore.md

### Player data with raw DataStoreService (session-locked)

Use this when a project can't use ProfileStore. It shows every moving part: session lock, retries,
autosave with jitter, and shutdown flushing. Keep it in `ServerScriptService`.

```luau
--!strict
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local STORE = DataStoreService:GetDataStore("PlayerData")
local AUTOSAVE_INTERVAL = 180
local LOCK_EXPIRY = 600 -- a lock older than this is considered abandoned (crashed server)
local SERVER_ID = if RunService:IsStudio() then "studio-" .. HttpService:GenerateGUID(false) else game.JobId

type PlayerData = { version: number, coins: number, inventory: { [string]: number } }
type Record = { data: PlayerData, lock: { server: string, time: number }? }

local function defaultData(): PlayerData
	return { version = 1, coins = 0, inventory = {} }
end

local sessions: { [Player]: PlayerData } = {}

local function withRetries<T>(label: string, fn: () -> T): (boolean, T?)
	local waitTime = 1
	for attempt = 1, 5 do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		warn(`{label} failed (attempt {attempt}): {result}`)
		task.wait(waitTime + math.random())
		waitTime = math.min(waitTime * 2, 16)
	end
	return false, nil
end

local function keyFor(player: Player): string
	return `User_{player.UserId}`
end

-- Acquire the session lock and return the data, or nil if another live server holds it.
local function load(player: Player): PlayerData?
	local loaded: PlayerData? = nil
	local ok = withRetries("load", function()
		STORE:UpdateAsync(keyFor(player), function(record: Record?): Record?
			local now = os.time()
			local current: Record = record or { data = defaultData(), lock = nil }
			local lock = current.lock
			if lock and lock.server ~= SERVER_ID and now - lock.time < LOCK_EXPIRY then
				loaded = nil
				return nil -- cancel the write: someone else owns this session
			end
			current.lock = { server = SERVER_ID, time = now }
			loaded = current.data
			return current
		end)
		return true
	end)
	return if ok then loaded else nil
end

local function save(player: Player, release: boolean)
	local data = sessions[player]
	if not data then
		return
	end
	withRetries("save", function()
		STORE:UpdateAsync(keyFor(player), function(record: Record?): (Record?, { number }?)
			if record and record.lock and record.lock.server ~= SERVER_ID then
				return nil, nil -- we lost the lock; never overwrite another server's session
			end
			local newRecord: Record = {
				data = data,
				lock = if release then nil else { server = SERVER_ID, time = os.time() },
			}
			return newRecord, { player.UserId } -- user IDs link the key for right-to-be-forgotten
		end)
		return true
	end)
end

local function onPlayerAdded(player: Player)
	local data = nil
	for _ = 1, 3 do -- the previous server may still be releasing the lock after a teleport
		data = load(player)
		if data or player.Parent ~= Players then
			break
		end
		task.wait(5)
	end
	if player.Parent ~= Players then
		return
	end
	if not data then
		player:Kick("Your data is still in use on another server. Please rejoin shortly.")
		return
	end
	sessions[player] = data
end

Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end

Players.PlayerRemoving:Connect(function(player)
	save(player, true)
	sessions[player] = nil
end)

task.spawn(function()
	task.wait(math.random() * AUTOSAVE_INTERVAL) -- stagger servers
	while true do
		for player in sessions do
			task.spawn(save, player, false)
		end
		task.wait(AUTOSAVE_INTERVAL)
	end
end)

game:BindToClose(function()
	if RunService:IsStudio() then
		task.wait(1) -- let PlayerRemoving saves start in Studio
	end
	local pending = 0
	for player in sessions do
		pending += 1
		task.spawn(function()
			save(player, true)
			pending -= 1
		end)
	end
	while pending > 0 do
		task.wait()
	end
end)
```

## Notes

- `UpdateAsync`'s transform can run more than once (on conflicts); keep it side-effect free apart from
  capturing the result as above.
- `BindToClose` has about 30 seconds in total. Save all players in parallel, not sequentially.
- A kicked or crashed server leaves a stale lock; `LOCK_EXPIRY` recovers after 10 minutes. ProfileStore
  resolves conflicts faster by messaging the lock holder.
- In Studio, use a separate data store name (e.g. `PlayerData_Studio`) or a separate test universe.
- Log failures to analytics; if a save ultimately fails on leave, the next server loads the last
  good version — never write partial or default data over a failed load.




# roblox-game-systems

> Source file: `sources/roblox/assistant-format/roblox-game-systems.md`


---
name: roblox-game-systems
description: Recipes for common systems built on server authority - currency service and leaderstats, XP/levels, round loops with intermission and teams, validated melee/ranged combat, inventory and tools, soft-currency shops, obby checkpoints, daily rewards, pets. Use when implementing or reviewing gameplay systems such as rounds, combat, weapons, inventories, shops, currencies, or progression.
enabled: true
---
# Game systems recipes

Every recipe follows the same contract:
1. **State lives on the server** in a service module; persistent parts go through the data layer
   (`roblox-data-stores`).
2. **Clients send intents** through validated, rate-limited remotes (`roblox-security`,
   `roblox-networking`) and render state they receive (attributes, snapshots/deltas).
3. **Config is data**: tunables in a shared/server config module (or live `ConfigService` configs).
4. **Lifecycle-safe**: handles late joiners, respawns, leaving mid-action, and server shutdown.

| System | Reference |
| --- | --- |
| Leaderstats, currency service, XP/levels, daily rewards, obby checkpoints | [references/progression.md](#reference-references-progression-md) |
| Round loop (intermission → match → results), teams, spawning | [references/round-system.md](#reference-references-round-system-md) |
| Melee and ranged combat with server validation, cooldowns, damage attribution | [references/combat.md](#reference-references-combat-md) |
| Inventory, equipping tools, shop purchases (soft currency), pets that follow | [references/inventory-shop.md](#reference-references-inventory-shop-md) |

## Currency service (the pattern every economy uses)

```luau
--!strict
-- ServerScriptService/Server/Services/CurrencyService.luau
local Players = game:GetService("Players")

type Balances = { [Player]: number }

local MAX_BALANCE = 1e12

local CurrencyService = {}
local balances: Balances = {}

local function publish(player: Player)
	player:SetAttribute("Coins", balances[player]) -- replicated to every client; UI listens
end

function CurrencyService.load(player: Player, saved: number?)
	balances[player] = math.clamp(saved or 0, 0, MAX_BALANCE)
	publish(player)
end

function CurrencyService.get(player: Player): number
	return balances[player] or 0
end

-- Positive amount only; returns the new balance.
function CurrencyService.add(player: Player, amount: number, _source: string): number?
	local balance = balances[player]
	if balance == nil or not math.isfinite(amount) or amount <= 0 then
		return nil
	end
	balances[player] = math.min(balance + math.floor(amount), MAX_BALANCE)
	publish(player)
	return balances[player]
end

-- Atomic check-and-spend; false if insufficient.
function CurrencyService.spend(player: Player, amount: number, _sink: string): boolean
	local balance = balances[player]
	if balance == nil or not math.isfinite(amount) or amount <= 0 or balance < amount then
		return false
	end
	balances[player] = balance - math.floor(amount)
	publish(player)
	return true
end

Players.PlayerRemoving:Connect(function(player)
	balances[player] = nil -- after the data layer has saved it
end)

return CurrencyService
```

- One module owns each resource; nothing else writes it. Log sources/sinks to analytics
  (`roblox-analytics-liveops`).
- The in-memory balance is saved by the data layer (ProfileStore `profile.Data.coins`) — or make the
  profile table the balance store directly.
- For display, clients read `player:GetAttribute("Coins")` and `GetAttributeChangedSignal("Coins")`.
  `leaderstats` (a Folder with `IntValue`s under the player) shows values in the player list.

## Design checklist for any new system

- [ ] Where does authoritative state live, and how is it persisted?
- [ ] What can the client request, and how is each request validated and rate-limited?
- [ ] What happens on join mid-session, respawn, leave, teleport, and server shutdown?
- [ ] How is it tuned (config) and measured (analytics)?
- [ ] How does it behave with 1 player, full servers, and high latency?
- [ ] Is it streaming-safe on the client?

## Related skills

`roblox-architecture`, `roblox-security`, `roblox-data-stores`, `roblox-networking`,
`roblox-characters-animation`, `roblox-monetization`, `roblox-ui`.

---

<a id="reference-references-combat-md"></a>

## Appendix: references/combat.md

### Server-validated combat

Clients predict (play the swing/shot instantly) and send **intent**; the server owns cooldowns, hit
detection or hit validation, and damage.

## Weapon config (shared)

```luau
--!strict
-- ReplicatedStorage/Shared/WeaponConfig.luau
export type Weapon = {
	kind: "Melee" | "Ranged",
	damage: number,
	cooldown: number,
	range: number,
	hitboxSize: Vector3?, -- melee
}

return table.freeze({
	Sword = { kind = "Melee", damage = 25, cooldown = 0.6, range = 7, hitboxSize = Vector3.new(6, 5, 7) },
	Blaster = { kind = "Ranged", damage = 18, cooldown = 0.25, range = 300 },
} :: { [string]: Weapon })
```

## Server combat service

```luau
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WeaponConfig = require(ReplicatedStorage.Shared.WeaponConfig)

local attackRemote = Instance.new("RemoteEvent")
attackRemote.Name = "Attack"
attackRemote.Parent = ReplicatedStorage

local lastAttack: { [Player]: number } = {}
local equipped: { [Player]: string } = {} -- set by the inventory/tool system, never by the client

local overlap = OverlapParams.new()
overlap.FilterType = Enum.RaycastFilterType.Exclude
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude

local function rootOf(player: Player): BasePart?
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 then
		return nil
	end
	return humanoid.RootPart
end

local function damageModel(model: Model, attacker: Player, amount: number)
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local victim = Players:GetPlayerFromCharacter(model)
	if not humanoid or humanoid.Health <= 0 or victim == attacker then
		return
	end
	if victim and victim.Team and victim.Team == attacker.Team and not victim.Neutral then
		return -- no friendly fire
	end
	humanoid:SetAttribute("LastAttacker", attacker.UserId)
	humanoid:TakeDamage(amount)
end

local function meleeAttack(player: Player, root: BasePart, damage: number, range: number, hitboxSize: Vector3)
	-- Server-side hitbox in front of the attacker (uses server positions: no client-reported targets).
	local boxCFrame = root.CFrame * CFrame.new(0, 0, -range / 2)
	overlap.FilterDescendantsInstances = { player.Character :: Model }
	local hitModels: { [Model]: boolean } = {}
	for _, part in workspace:GetPartBoundsInBox(boxCFrame, hitboxSize, overlap) do
		local model = part:FindFirstAncestorOfClass("Model")
		if model and not hitModels[model] then
			hitModels[model] = true
			damageModel(model, player, damage)
		end
	end
end

local function rangedAttack(player: Player, root: BasePart, damage: number, range: number, direction: Vector3)
	-- Client sends only an aim direction; the server casts from its own muzzle position.
	local origin = root.Position + Vector3.new(0, 1.5, 0)
	local offset = direction.Unit * range
	rayParams.FilterDescendantsInstances = { player.Character :: Model }
	local result = workspace:Raycast(origin, offset, rayParams)
	if result then
		local model = result.Instance:FindFirstAncestorOfClass("Model")
		if model then
			damageModel(model, player, damage)
		end
	end
	attackRemote:FireAllClients(player, origin, if result then result.Position else origin + offset)
end

attackRemote.OnServerEvent:Connect(function(player: Player, direction: unknown)
	local weaponName = equipped[player]
	local weapon = weaponName and WeaponConfig[weaponName]
	local root = rootOf(player)
	if not weapon or not root then
		return
	end
	local now = os.clock()
	if now - (lastAttack[player] or 0) < weapon.cooldown * 0.9 then -- small tolerance for jitter
		return
	end
	lastAttack[player] = now

	if weapon.kind == "Melee" then
		meleeAttack(player, root, weapon.damage, weapon.range, weapon.hitboxSize or Vector3.one * 5)
	elseif
		typeof(direction) == "Vector3"
		and direction.Magnitude > 0.01
		and direction.Magnitude == direction.Magnitude
	then
		rangedAttack(player, root, weapon.damage, weapon.range, direction) -- Magnitude == Magnitude rejects NaN
	end
end)

Players.PlayerRemoving:Connect(function(player)
	lastAttack[player] = nil
	equipped[player] = nil
end)

return { equipped = equipped }
```

## Lag compensation (fast shooters)

Server-side raycasts against **current** server positions miss targets the shooter saw earlier.
Options:
- **Hit claims + validation**: client reports `(targetCharacter, hitPosition, clientTime)`; server checks
  the target was within tolerance of that position recently (keep a short position history per
  character, ~1 s, sampled on Heartbeat, rewound by `player:GetNetworkPing()`), line of sight against
  static geometry, range, and fire rate.
- **Server authority** mode handles prediction/rollback for you (`roblox-physics`).

## Client side

- On input: play the animation/sound/muzzle flash immediately, then `Attack:FireServer(aimDirection)`.
- On `Attack.OnClientEvent(shooter, from, to)`: draw tracers for other players' shots (skip your own if
  already predicted).
- Health bars read `Humanoid.Health`; damage numbers from a server event carrying `(target, amount)`.
- Use `GetMarkerReachedSignal` on swing animations to time client VFX; the server uses its own timing.

---

<a id="reference-references-inventory-shop-md"></a>

## Appendix: references/inventory-shop.md

### Inventory, equipment, shop, pets

## Item catalog (server-authoritative data)

```luau
--!strict
-- ReplicatedStorage/Shared/Items.luau — shared so clients can render names/icons/prices.
-- The server still re-reads prices from here; never from client messages.
export type Item = {
	id: string,
	name: string,
	price: number?, -- nil = not sold in the shop
	maxStack: number,
	toolTemplate: string?, -- name of a Tool in ServerStorage.Tools
}

local Items: { [string]: Item } = {
	Sword = { id = "Sword", name = "Iron Sword", price = 100, maxStack = 1, toolTemplate = "Sword" },
	Potion = { id = "Potion", name = "Health Potion", price = 25, maxStack = 20 },
}

return table.freeze(Items)
```

## Inventory service (server)

```luau
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Items = require(ReplicatedStorage.Shared.Items)

type Inventory = { [string]: number }

local inventories: { [Player]: Inventory } = {} -- point this at profile.Data.inventory on load
local changed = Instance.new("RemoteEvent")
changed.Name = "InventoryChanged"
changed.Parent = ReplicatedStorage

local InventoryService = {}

function InventoryService.load(player: Player, saved: Inventory)
	inventories[player] = saved
	changed:FireClient(player, "snapshot", saved)
end

function InventoryService.count(player: Player, itemId: string): number
	local inventory = inventories[player]
	return inventory and inventory[itemId] or 0
end

function InventoryService.add(player: Player, itemId: string, amount: number): boolean
	local inventory = inventories[player]
	local item = Items[itemId]
	if not inventory or not item or amount <= 0 then
		return false
	end
	local current = inventory[itemId] or 0
	if current + amount > item.maxStack then
		return false
	end
	inventory[itemId] = current + amount
	changed:FireClient(player, "delta", itemId, inventory[itemId])
	return true
end

function InventoryService.remove(player: Player, itemId: string, amount: number): boolean
	local inventory = inventories[player]
	local current = inventory and inventory[itemId] or 0
	if not inventory or amount <= 0 or current < amount then
		return false
	end
	local remaining = current - amount
	inventory[itemId] = if remaining > 0 then remaining else nil
	changed:FireClient(player, "delta", itemId, remaining)
	return true
end

-- Equip = clone the Tool template into the backpack; the tool's behavior lives in a tagged service.
function InventoryService.equip(player: Player, itemId: string): boolean
	local item = Items[itemId]
	local backpack = player:FindFirstChildOfClass("Backpack")
	if not item or not item.toolTemplate or not backpack or InventoryService.count(player, itemId) < 1 then
		return false
	end
	local template = ServerStorage:WaitForChild("Tools"):FindFirstChild(item.toolTemplate)
	if not template or backpack:FindFirstChild(template.Name) then
		return false
	end
	template:Clone().Parent = backpack
	return true
end

Players.PlayerRemoving:Connect(function(player)
	inventories[player] = nil
end)

return InventoryService
```

Tools in the backpack are lost on respawn unless re-granted: re-equip owned items on `CharacterAdded`
(or clone into `player.StarterGear` so Roblox restores them).

## Shop purchase with soft currency (server)

```luau
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Items = require(ReplicatedStorage.Shared.Items)
local CurrencyService = require(ServerScriptService.Server.Services.CurrencyService)
local InventoryService = require(ServerScriptService.Server.Services.InventoryService)

local buy = Instance.new("RemoteFunction")
buy.Name = "BuyItem"
buy.Parent = ReplicatedStorage

local lastBuy: { [Player]: number } = {}

buy.OnServerInvoke = function(player: Player, itemId: unknown): (boolean, string)
	local now = os.clock()
	if now - (lastBuy[player] or 0) < 0.3 then
		return false, "Too fast"
	end
	lastBuy[player] = now

	if typeof(itemId) ~= "string" then
		return false, "Invalid item"
	end
	local item = Items[itemId]
	if not item or not item.price then
		return false, "Not for sale"
	end
	if InventoryService.count(player, itemId) >= item.maxStack then
		return false, "Inventory full"
	end
	if not CurrencyService.spend(player, item.price, `Shop:{itemId}`) then
		return false, "Not enough coins"
	end
	if not InventoryService.add(player, itemId, 1) then
		CurrencyService.add(player, item.price, "Refund") -- keep the operation atomic
		return false, "Could not add item"
	end
	return true, "Purchased"
end

Players.PlayerRemoving:Connect(function(player)
	lastBuy[player] = nil
end)
```

Robux purchases go through developer products and `ProcessReceipt` instead (`roblox-monetization`).

## Pets that follow the player

- Server spawns the pet model (cosmetic ownership is server-side data), sets
  `pet.PrimaryPart:SetNetworkOwner(player)` so the owner's client moves it smoothly, and replicates
  `PetOwner` as an attribute.
- The owner's client moves the pet each frame toward an offset behind the character with
  `AlignPosition`/`AlignOrientation` (see `roblox-physics` recipes) — or all clients animate every pet
  locally from the owner's position (no physics, cheapest for many pets).
- Hatching/random pets bought with Robux or Robux-bought currency are **paid random items**: disclose
  odds and respect `PolicyService` restrictions (`roblox-monetization`).

---

<a id="reference-references-progression-md"></a>

## Appendix: references/progression.md

### Progression recipes

## leaderstats (player list display)

```luau
--!strict
local Players = game:GetService("Players")

local function setupLeaderstats(player: Player)
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats" -- exact lowercase name is required

	local coins = Instance.new("IntValue")
	coins.Name = "Coins"
	local function sync()
		local value = player:GetAttribute("Coins")
		coins.Value = if typeof(value) == "number" then value else 0
	end
	sync()
	coins.Parent = leaderstats
	player:GetAttributeChangedSignal("Coins"):Connect(sync)

	leaderstats.Parent = player
end

Players.PlayerAdded:Connect(setupLeaderstats)
for _, player in Players:GetPlayers() do
	task.spawn(setupLeaderstats, player)
end
```

`leaderstats` values are display only — the source of truth stays in the service/data layer.

## XP and levels

```luau
--!strict
local Levels = {}

-- XP needed to go from `level` to `level + 1`: gentle exponential curve.
function Levels.xpForLevel(level: number): number
	return math.floor(100 * level ^ 1.5)
end

-- Adds XP and returns the new (level, xp, levelsGained). Pure: easy to unit test.
function Levels.addXp(level: number, xp: number, amount: number, maxLevel: number): (number, number, number)
	local gained = 0
	xp += amount
	while level < maxLevel and xp >= Levels.xpForLevel(level) do
		xp -= Levels.xpForLevel(level)
		level += 1
		gained += 1
	end
	if level >= maxLevel then
		xp = 0
	end
	return level, xp, gained
end

print(Levels.addXp(1, 0, 450, 100))
return Levels
```

## Daily rewards with streaks (server)

```luau
--!strict
type RewardState = { lastClaimDay: number?, streak: number }

local REWARDS = { 50, 75, 100, 150, 200, 300, 500 } -- day 1..7, then repeat day 7

local function utcDay(): number
	return os.time() // 86400
end

-- Returns (granted amount or nil, reason). Mutates `state`.
local function claimDaily(state: RewardState): (number?, string)
	local today = utcDay()
	if state.lastClaimDay == today then
		return nil, "already claimed"
	end
	if state.lastClaimDay == today - 1 then
		state.streak += 1
	else
		state.streak = 1 -- missed a day (or first claim)
	end
	state.lastClaimDay = today
	return REWARDS[math.min(state.streak, #REWARDS)], "ok"
end

local state: RewardState = { streak = 0 }
print(claimDaily(state))
return claimDaily
```

Store `RewardState` in the player's profile; call from a rate-limited remote; save immediately after.
Show the next claim time using `(utcDay() + 1) * 86400` and `workspace:GetServerTimeNow()` on the client.

## Obby checkpoints (server-validated)

```luau
--!strict
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")

local stageOf: { [Player]: number } = {}

local function onCheckpoint(checkpoint: BasePart)
	local stage = checkpoint:GetAttribute("Stage")
	if typeof(stage) ~= "number" then
		return
	end
	checkpoint.Touched:Connect(function(hit)
		local character = hit:FindFirstAncestorOfClass("Model")
		local player = character and Players:GetPlayerFromCharacter(character)
		if not player then
			return
		end
		local current = stageOf[player] or 0
		if stage == current + 1 then -- only the next stage counts (no skipping ahead)
			stageOf[player] = stage
			player:SetAttribute("Stage", stage)
		end
	end)
end

for _, checkpoint in CollectionService:GetTagged("Checkpoint") do
	if checkpoint:IsA("BasePart") then
		onCheckpoint(checkpoint)
	end
end

Players.PlayerAdded:Connect(function(player)
	player.CharacterAdded:Connect(function(character)
		local stage = stageOf[player] or 0
		for _, checkpoint in CollectionService:GetTagged("Checkpoint") do
			if checkpoint:IsA("BasePart") and checkpoint:GetAttribute("Stage") == stage then
				task.defer(function()
					character:PivotTo(checkpoint.CFrame + Vector3.new(0, 4, 0))
				end)
			end
		end
	end)
end)

Players.PlayerRemoving:Connect(function(player)
	stageOf[player] = nil
end)
```

Add timing heuristics (minimum plausible time per stage) to flag teleport exploits (`roblox-security`).

---

<a id="reference-references-round-system-md"></a>

## Appendix: references/round-system.md

### Round-based game loop

State machine on the server; clients render from replicated attributes on a shared instance.
Timers use absolute end times so clients count down locally without per-second remotes.

```luau
--!strict
-- ServerScriptService/Server/Services/RoundService.luau
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Teams = game:GetService("Teams")

type Phase = "Waiting" | "Intermission" | "Playing" | "Results"

local MIN_PLAYERS = 2
local INTERMISSION = 15
local ROUND_LENGTH = 180
local RESULTS = 8

-- Shared state instance: clients read attributes (Phase, PhaseEndsAt, Map, Winner).
local state = Instance.new("Folder")
state.Name = "RoundState"
state.Parent = ReplicatedStorage

local maps = ServerStorage:WaitForChild("Maps")
local lobbySpawn = workspace:WaitForChild("LobbySpawn") :: BasePart

local participants: { [Player]: boolean } = {}
local currentMap: Model? = nil

local function setPhase(phase: Phase, duration: number?)
	state:SetAttribute("Phase", phase)
	state:SetAttribute("PhaseEndsAt", if duration then workspace:GetServerTimeNow() + duration else nil)
end

local function aliveParticipants(): { Player }
	local alive = {}
	for player in participants do
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if player.Parent == Players and humanoid and humanoid.Health > 0 then
			table.insert(alive, player)
		end
	end
	return alive
end

local function loadMap(): Model
	local choices = maps:GetChildren()
	local template = choices[math.random(1, #choices)] :: Model
	local map = template:Clone()
	map.Parent = workspace
	state:SetAttribute("Map", template.Name)
	return map
end

local function teleportTo(player: Player, target: CFrame)
	local character = player.Character
	if character then
		character:PivotTo(target + Vector3.new(0, 4, 0))
	end
end

local function startRound()
	currentMap = loadMap()
	local spawns = (currentMap :: Model):WaitForChild("Spawns"):GetChildren()
	local red, blue = Teams:FindFirstChild("Red") :: Team?, Teams:FindFirstChild("Blue") :: Team?
	for index, player in Players:GetPlayers() do
		participants[player] = true
		if red and blue then
			player.Team = if index % 2 == 0 then red else blue
		end
		local spawnPart = spawns[(index - 1) % #spawns + 1] :: BasePart
		teleportTo(player, spawnPart.CFrame)
	end
end

local function endRound(winner: string)
	state:SetAttribute("Winner", winner)
	for player in participants do
		teleportTo(player, lobbySpawn.CFrame)
		player.Neutral = true
	end
	table.clear(participants)
	if currentMap then
		currentMap:Destroy()
		currentMap = nil
	end
end

Players.PlayerRemoving:Connect(function(player)
	participants[player] = nil -- leaving mid-round must not break win checks
end)

local function run()
	while true do
		if #Players:GetPlayers() < MIN_PLAYERS then
			setPhase("Waiting")
			repeat
				task.wait(1)
			until #Players:GetPlayers() >= MIN_PLAYERS
		end

		setPhase("Intermission", INTERMISSION)
		task.wait(INTERMISSION)
		if #Players:GetPlayers() < MIN_PLAYERS then
			continue
		end

		startRound()
		setPhase("Playing", ROUND_LENGTH)
		local deadline = os.clock() + ROUND_LENGTH
		local winner = "Nobody"
		while os.clock() < deadline do
			local alive = aliveParticipants()
			if #alive <= 1 then
				winner = if alive[1] then alive[1].Name else "Nobody"
				break
			end
			task.wait(0.5)
		end

		setPhase("Results", RESULTS)
		endRound(winner)
		task.wait(RESULTS)
	end
end

task.spawn(run)
return {}
```

## Client countdown

```luau
--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local state = ReplicatedStorage:WaitForChild("RoundState")

RunService.Heartbeat:Connect(function()
	local endsAt = state:GetAttribute("PhaseEndsAt")
	local phase = state:GetAttribute("Phase")
	if typeof(endsAt) == "number" then
		local remaining = math.max(0, math.ceil(endsAt - workspace:GetServerTimeNow()))
		-- update a TextLabel only when `remaining` changes
		local _text = `{phase}: {remaining}s`
	end
end)
```

## Variations

- **Teams**: create `Team` objects in `Teams` (`AutoAssignable = false` when you assign manually); set
  `player.Team`; team spawns via `SpawnLocation.TeamColor`.
- **Late joiners** during `Playing`: spectate (camera on a random alive player) until next round.
- **Rewards**: grant through the currency service at `Results` for participants still in the server.
- **Round per reserved server** (competitive): the lobby teleports a full match to a reserved server
  that runs exactly one round, then teleports everyone back (`roblox-teleport-matchmaking`).




# roblox-input

> Source file: `sources/roblox/assistant-format/roblox-input.md`


---
name: roblox-input
description: Player input and cameras across keyboard/mouse, touch, gamepad, VR - Input Action System (InputContext, InputAction, InputBinding), UserInputService (PreferredInput, gameProcessedEvent, mouse lock), ContextActionService, reserved keys, custom cameras with BindToRenderStep. Use when adding controls, keybinds, abilities, vehicles, on-screen buttons, or custom cameras.
enabled: true
---
# Roblox input and camera

## Choose an approach

| Approach | Use when |
| --- | --- |
| **Input Action System** (`InputContext` → `InputAction` → `InputBinding`) | New gameplay controls. Cross-device bindings configured as instances, contexts you enable/disable, built-in on-screen button binding, prompt display. Recommended. |
| `UserInputService` events | Raw input, text-free hotkeys, mouse position/delta, touch gestures, device detection. |
| `ContextActionService:BindAction` | Legacy/simple bind-with-mobile-button; existing code. |

All input handling is **client-side**. Send *intent* to the server via remotes; the server validates.

## Input Action System

Build and audit it visually in the **Input Action Manager** (Window → Input → Input Action Manager; fully
released): a table of contexts/actions/bindings per device that flags missing bindings and duplicate keys,
and shows live action state in Play Solo. With `Workspace.PlayerScriptsUseInputActionSystem` enabled, the converted
built-in player scripts (such as the default mobile thumbsticks) also show up there, at edit time and at run time.

Structure (typically in `ReplicatedStorage.Inputs`, or created from a client script):

```text
Inputs (Folder)
  PlayContext (InputContext, Priority 1000)      -- gameplay controls
    Sprint (InputAction, Type = Bool)
      Keyboard (InputBinding, KeyCode = LeftShift)
      Gamepad  (InputBinding, KeyCode = ButtonL3)
      Touch    (InputBinding, UIButton = <on-screen TextButton>)
  MenuContext (InputContext, Priority 2000, Sink = true, Enabled = false)
```

- `InputAction.Type`: `Bool` (press/release), `Direction1D` (triggers, zoom), `Direction2D` (move, camera),
  `Direction3D` (flying), `ViewportPosition` (pointer position).
- Events: `Pressed`, `Released` (Bool only), `StateChanged(value)` for every type. `action:GetState()` reads the current value.
- `InputBinding` fields: `KeyCode`; composite directions `Up/Down/Left/Right/Forward/Backward`; `Scale`
  (e.g. `0.01` for `MouseDelta`/`TouchDelta`); `PressedThreshold`/`ReleasedThreshold` for analog triggers;
  `PrimaryModifier`/`SecondaryModifier` for chords (Ctrl+S); `UIButton` to drive the action from a GUI button;
  `DisplayName`/`DisplayImage` for prompts.
- `InputContext.Enabled` switches whole control schemes (gameplay ↔ menu ↔ vehicle); `Priority` + `Sink`
  lets a higher context consume keys so lower contexts don't also fire.
- Set `Workspace.PlayerScriptsUseInputActionSystem = Enabled` to have Roblox's default player/camera
  scripts use the system too (required for server authority).

```luau
--!strict
-- Client: build a Sprint action in code and react to it.
local Players = game:GetService("Players")

local player = Players.LocalPlayer

local context = Instance.new("InputContext")
context.Name = "PlayContext"
context.Priority = 1000

local sprint = Instance.new("InputAction")
sprint.Name = "Sprint"
sprint.Type = Enum.InputActionType.Bool
sprint.Parent = context

local keyboard = Instance.new("InputBinding")
keyboard.KeyCode = Enum.KeyCode.LeftShift
keyboard.Parent = sprint

local gamepad = Instance.new("InputBinding")
gamepad.KeyCode = Enum.KeyCode.ButtonL3
gamepad.Parent = sprint

context.Parent = player:WaitForChild("PlayerScripts")

local function setSprinting(on: boolean)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.WalkSpeed = if on then 24 else 16 -- server should validate/own real speed limits
	end
end

sprint.Pressed:Connect(function()
	setSprinting(true)
end)
sprint.Released:Connect(function()
	setSprinting(false)
end)
```

Show the right key/button: an `InputActionLabel` (beta) auto-renders the binding for the current device,
or read `action.PreferredBinding` (+ its `DisplayName`/`KeyCode`) and `UserInputService:GetStringForKeyCode`
/ `GetImageForKeyCode`, updating on `GetPropertyChangedSignal("PreferredBinding")`.

## UserInputService essentials

```luau
--!strict
local UserInputService = game:GetService("UserInputService")

UserInputService.InputBegan:Connect(function(input: InputObject, gameProcessedEvent: boolean)
	if gameProcessedEvent then
		return -- typing in a TextBox, clicking UI, or a core-script action consumed it
	end
	if input.KeyCode == Enum.KeyCode.E then
		print("interact")
	elseif input.UserInputType == Enum.UserInputType.MouseButton1 then
		print("click at", input.Position)
	end
end)

local function onPreferredInputChanged()
	local preferred = UserInputService.PreferredInput -- KeyboardAndMouse | Touch | Gamepad
	print("show prompts for", preferred)
end
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(onPreferredInputChanged)
onPreferredInputChanged()
```

- **Always honor `gameProcessedEvent`** or players trigger abilities while typing in chat.
- `PreferredInput` reflects what the player is actually using (phone + Bluetooth gamepad → `Gamepad`);
  don't branch on `TouchEnabled`/`KeyboardEnabled` alone.
- Mouse: `UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter` for FPS (set every frame while
  in first person if other scripts may reset it), `GetMouseLocation()` (includes top-bar inset),
  `MouseDeltaSensitivity`, `MouseIconEnabled`.
- Gamepad: `GetConnectedGamepads`, `GamepadConnected/Disconnected`, thumbstick `input.Position` in
  `InputChanged` (apply a dead zone ≈ 0.15). Haptics: `HapticService` / `HapticEffect`.
- Touch: `TouchTap`, `TouchLongPress`, `TouchPinch`, `TouchSwipe`; hide default controls only if you
  replace them (`GuiService.TouchControlsEnabled`).
- Reserved keys you can't override: Esc/Start (menu), F9 (console), F11, F12, PrintScreen; chat `/`,
  Tab (player list), backpack and tool-number keys unless you disable those core features.

## ContextActionService (legacy-compatible)

`ContextActionService:BindAction(name, handler, createTouchButton, ...inputs)` with handler
`(actionName, inputState, inputObject) -> Enum.ContextActionResult?`; return `Pass` to let other
bindings see the input. Use `BindActionAtPriority` for ordering and `UnbindAction` when the context
ends (e.g. tool unequipped). Prefer the Input Action System for new work.

## Custom cameras

```luau
--!strict
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local camera = workspace.CurrentCamera
local OFFSET = Vector3.new(0, 30, 20)

camera.CameraType = Enum.CameraType.Scriptable

RunService:BindToRenderStep("TopDownCamera", Enum.RenderPriority.Camera.Value + 1, function()
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then
		local target = root.Position
		camera.CFrame = CFrame.lookAt(target + OFFSET, target)
	end
end)

-- Restore: RunService:UnbindFromRenderStep("TopDownCamera"); camera.CameraType = Enum.CameraType.Custom
```

- Update cameras in `BindToRenderStep` (runs before render, ordered), not `Heartbeat`/`task.wait` loops.
- Smooth with `camera.CFrame:Lerp(goal, 1 - math.exp(-speed * deltaTime))` (frame-rate independent).
- First person: `player.CameraMode = Enum.CameraMode.LockFirstPerson`; zoom limits with
  `player.CameraMinZoomDistance`/`CameraMaxZoomDistance`. Shake: offset the CFrame, don't move parts.
- Screen → world: `camera:ViewportPointToRay(x, y)` / `ScreenPointToRay` + `workspace:Raycast`.

## Cross-platform checklist

- Every action has keyboard, gamepad, **and** touch bindings (touch via `UIButton` or on-screen buttons).
- Prompts/hints update when `PreferredInput` changes. Console UI is navigable with D-pad and closes with B.
- No hover-only interactions (touch has no hover). Hold-to-confirm for destructive actions.
- Test in Studio's Device Simulator (touch hints included) and Controller Emulator.

## Related skills

`roblox-ui` (buttons, gamepad selection), `roblox-characters-animation` (movement, abilities),
`roblox-networking` (sending intents), `roblox-physics` (vehicles).




# roblox-luau

> Source file: `sources/roblox/assistant-format/roblox-luau.md`


---
name: roblox-luau
description: Modern, type-safe Luau for Roblox, covering --!strict and the new type solver, generics, string interpolation, if-expressions, task library, require-by-string, module/OOP patterns, error handling with retries, buffer/vector, and legacy APIs to avoid. Use when writing, refactoring, or explaining any Roblox script, fixing type errors, or modernizing old Lua code.
enabled: true
---
# Modern Luau for Roblox

Luau is Roblox's gradually-typed Lua 5.1 derivative. Engine and language move fast; many
patterns from older tutorials (and older training data) are deprecated. Apply these defaults
to **every** script you write unless the project clearly uses another convention.

## Defaults for all generated code

1. `--!strict` at the top of new ModuleScripts (and Scripts when practical). Type public functions.
2. Get services with `game:GetService("Name")` at the top of the file, never `game.Name`.
3. Use the `task` library: `task.wait`, `task.spawn`, `task.defer`, `task.delay`, `task.cancel`.
   Never `wait`, `spawn`, `delay` (deprecated, throttled, imprecise).
4. Yielding engine calls that can fail (DataStore, HTTP, Marketplace, Teleport, `*Async`) go inside `pcall`.
5. Prefer the `*Async` variants of APIs; Roblox renamed most yielding methods
   (`LoadCharacterAsync`, `GetProductInfoAsync`, `UserHasBadgeAsync`, ...). See the table below.
6. Disconnect connections / destroy instances you create (see "Cleanup" below).
7. Naming: `PascalCase` for services, modules, classes, types, and instance names;
   `camelCase` for locals and functions; `SCREAMING_SNAKE_CASE` for constants.
8. Tabs for indentation (StyLua default in the Roblox ecosystem), double quotes.

## Modern syntax cheat sheet

```luau
local Players = game:GetService("Players")

local count = 0
count += 1 -- compound assignment: += -= *= /= //= %= ^= ..=

local label = if count > 1 then "many" else "one" -- if-expression (no `and/or` pitfalls)
print(`Player count: {#Players:GetPlayers()} ({label})`) -- string interpolation

for index, player in Players:GetPlayers() do -- generalized iteration: no pairs/ipairs needed
	if player.AccountAge < 1 then
		continue -- continue is a keyword
	end
	print(index, player.Name)
end

local half = 7 // 2 -- floor division → 3
local frozen = table.freeze({ Speed = 16 }) -- read-only table; writes throw
local list = table.create(100, 0) -- preallocated array
local copy = table.clone(frozen) -- shallow copy (unfrozen)
local mid = math.lerp(0, 10, 0.5) -- also: math.map, math.clamp, math.round, math.sign
print(half, list[1], copy.Speed, mid)
```

- `pairs`/`ipairs` still work; generalized iteration is preferred and iterates arrays in order.
- `#t` is only defined for arrays without holes. Setting `t[i] = nil` in the middle creates holes.
- Numbers are doubles: integers are exact to 2^53. Use `math.floor`/`//` for integer math.
- `tick()` is discouraged: use `os.clock()` for benchmarks, `workspace:GetServerTimeNow()` for
  synced time across clients/server, `os.time()`/`DateTime.now()` for wall-clock UTC.
- **Studio betas (not for published code yet):** `if local`/`if const` bindings, now also `while local`/
  `while const` (fresh narrowed binding per iteration, loop exits on `nil`/`false`); **Luau Modularity**:
  `export` values/functions/types from a module (exported module tables are frozen) and cyclic requires
  when every module in the cycle uses `export`. Enable under File → Beta Features before using them.

## Types (new type solver)

Roblox's **new type solver** is generally available (Nov 2025) and `Workspace.UseNewLuauTypeSolver`
controls it; `Workspace.LuauTypeCheckMode` sets the default mode. Write code that checks cleanly
under `--!strict`.

```luau
--!strict
export type Item = {
	id: string,
	name: string,
	stack: number,
	tags: { string }?, -- optional field
}

type Rarity = "Common" | "Rare" | "Legendary" -- singleton (literal) union

local function totalStack(items: { Item }, filter: ((Item) -> boolean)?): number
	local total = 0
	for _, item in items do
		if filter == nil or filter(item) then
			total += item.stack
		end
	end
	return total
end

local function first<T>(list: { T }): T? -- generics
	return list[1]
end

local rarity: Rarity = "Rare"
local part = workspace:FindFirstChild("Door") :: BasePart? -- cast with ::
print(totalStack({}, nil), first({ 1, 2 }), rarity, part)
```

- Refine before use: `if part then ... end`, `if typeof(x) == "Instance" and x:IsA("BasePart") then`.
- `typeof(v)` knows Roblox types (`"Vector3"`, `"Instance"`, ...); `type(v)` only knows Lua types.
- Instance types come from `IsA` refinement or `FindFirstChildOfClass`/`FindFirstChildWhichIsA`.
- Avoid `any` except at trust boundaries (remote payloads, decoded JSON) — validate there, then narrow.

Details: generics, type packs, `read`/`write` properties, user-defined type functions, typing
OOP classes, and migrating legacy code to strict: [references/type-system.md](#reference-references-type-system-md).

## Modules and require

ModuleScripts run once per environment (server or each client) and return one value, cached for every
later `require`. A module in `ReplicatedStorage` required by both sides runs twice, once per side, with
separate state.

```luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Signal = require(ReplicatedStorage.Packages.Signal) -- instance path (always works)
local Config = require("./Config") -- require-by-string: sibling of this script (script.Parent)
local Utils = require("@self/Utils") -- child of this script
local Shared = require("@game/ReplicatedStorage/Shared") -- absolute from game
print(Signal, Config, Utils, Shared)
```

- String paths: `./` = `script.Parent`, `../` = `script.Parent.Parent`, `@self/` = `script`,
  `@game/` = `game`. They **do not wait** for instances to exist. Use instance paths with
  `WaitForChild` when the module may not have replicated yet.
- Never create circular requires; they deadlock/error. Break cycles with dependency injection or events.
- Don't yield at module top level (no `WaitForChild` chains on things that may never exist, no
  DataStore calls): every requirer blocks until the module returns.

### Module / class pattern

```luau
--!strict
local Counter = {}
Counter.__index = Counter

export type Counter = typeof(setmetatable({} :: { value: number, step: number }, Counter))

function Counter.new(step: number?): Counter
	return setmetatable({ value = 0, step = step or 1 }, Counter)
end

function Counter.increment(self: Counter): number
	self.value += self.step
	return self.value
end

return Counter
```

Prefer plain modules of functions + data tables over deep inheritance. Use composition.

## Errors and retries

```luau
local DataStoreService = game:GetService("DataStoreService")
local store = DataStoreService:GetDataStore("PlayerData")

local function retry<T...>(attempts: number, fn: () -> T...): (boolean, T...)
	local delaySeconds = 1
	for attempt = 1, attempts do
		local result = table.pack(pcall(fn))
		if result[1] then
			return table.unpack(result, 1, result.n)
		end
		if attempt < attempts then
			warn(`attempt {attempt} failed: {result[2]}`)
			task.wait(delaySeconds)
			delaySeconds *= 2 -- exponential backoff
		end
	end
	return false
end

local ok, data = retry(3, function()
	return store:GetAsync("Player_1")
end)
print(ok, data)
```

- `error("message", 2)` blames the caller; `error({ code = "X" })` throws a table for structured errors.
- `xpcall(fn, debug.traceback)` keeps the stack trace.
- Don't wrap everything in `pcall` — only calls that can fail for reasons outside your code.

## Concurrency: the task library

| Call | Behavior |
| --- | --- |
| `task.spawn(fn, ...)` | Run now (until first yield) on a new thread. |
| `task.defer(fn, ...)` | Run at the end of the current resumption cycle. Good for "after this finishes". |
| `task.delay(t, fn, ...)` | Run after `t` seconds. Returns a thread you can `task.cancel`. |
| `task.wait(t?)` | Yield ≥ `t` seconds (one frame if omitted); returns elapsed time. |
| `task.cancel(thread)` | Stop a spawned/delayed thread. |
| `task.desynchronize()` / `task.synchronize()` | Parallel Luau (inside Actors) — see `roblox-performance`. |

- Per-frame work: `RunService.Heartbeat` (after physics), `RunService.PreSimulation`/`PostSimulation`,
  `RunService:BindToRenderStep` (client, before render, ordered). Don't `while true do task.wait() end` for
  per-frame logic; connect to an event and use its `deltaTime`.
- Write handlers that work under **deferred** signal behavior (`Workspace.SignalBehavior`): handlers run
  later in the frame, not inline. New template places use `Deferred`, `Default` will switch to it, and
  server authority requires it. Don't rely on handler side effects being visible right after `:Fire()`.
- Never yield inside metamethods or `Changed`-style callbacks that must be synchronous.

## Cleanup (memory leaks are the #1 Roblox bug)

```luau
local Players = game:GetService("Players")

local connections: { RBXScriptConnection } = {}

table.insert(
	connections,
	Players.PlayerRemoving:Connect(function(player)
		print(`{player.Name} left`)
	end)
)

local function cleanup()
	for _, connection in connections do
		connection:Disconnect()
	end
	table.clear(connections)
end

cleanup()
```

- `Instance:Destroy()` disconnects that instance's connections and locks `Parent`; it does **not**
  clear your Lua references — nil out tables that hold players/instances on `PlayerRemoving`.
- Use `:Once()` for one-shot connections. Use a Trove/Janitor/Maid-style helper for groups.
- Keys that are Player/Instance objects in long-lived tables leak unless removed on leave/destroy.

## Buffers and vectors (performance-sensitive data)

```luau
local packet = buffer.create(10)
buffer.writeu16(packet, 0, 513) -- item id
buffer.writef32(packet, 2, 12.5) -- amount
buffer.writei32(packet, 6, -4)
print(buffer.readu16(packet, 0), buffer.readf32(packet, 2), buffer.len(packet))

local v = vector.create(1, 2, 3) -- native 3-float vector (same type as Vector3 at runtime)
print(vector.magnitude(v), vector.normalize(v), vector.dot(v, vector.one))
```

`buffer` is the right tool for compact network payloads, large grids, and binary serialization.
`buffer.readvectorf32x3(b, offset)` / `buffer.writevectorf32x3(b, offset, v)` (and the `x2` variants, Z = 0)
move a whole `vector` in one instruction, 2-3× faster than three `readf32`/`writef32` calls.
`SerializationService:SerializeValue(value)` / `:DeserializeValue(b)` turn a Luau value into a `buffer` and back.
Standard-library quick reference: [references/stdlib-cheatsheet.md](#reference-references-stdlib-cheatsheet-md).

## Legacy → current (most common mistakes)

| Don't write | Write instead |
| --- | --- |
| `wait()`, `spawn()`, `delay()` | `task.wait()`, `task.spawn()`, `task.delay()` |
| `game.Workspace`, `game.Players` | `workspace`, `game:GetService("Players")` |
| `Instance.new("Part", parent)` | create, set properties, **then** set `.Parent` last |
| `Humanoid:LoadAnimation()` | `Animator:LoadAnimation()` |
| `Model:SetPrimaryPartCFrame()` | `Model:PivotTo()` / `Model:GetPivot()` |
| `workspace:FindPartOnRay(Ray.new(...))` | `workspace:Raycast(origin, direction, params)` |
| `BodyVelocity`, `BodyPosition`, `BodyGyro` | `LinearVelocity`, `AlignPosition`, `AlignOrientation` |
| `player:LoadCharacter()` | `player:LoadCharacterAsync()` |
| `MarketplaceService:GetProductInfo()` | `:GetProductInfoAsync()` |
| `BadgeService:AwardBadge()` | `:AwardBadgeAsync()` |
| `player:GetRankInGroup()` | `GroupService:GetRolesInGroupAsync()` / `player:IsInGroupAsync()` |
| `TeleportService:Teleport*()` variants | `TeleportService:TeleportAsync()` |
| `Chat` service / `ChatService` modules | `TextChatService` |
| `GuiObject.Draggable` | `UIDragDetector` |
| `table.getn`, `table.foreach`, `getfenv` | `#t`, `for ... in`, nothing |

The full deprecation map lives in the `roblox-code-review` skill.

## Performance idioms (only where it matters)

- Measure first (`debug.profilebegin/profileend`, MicroProfiler, Script Profiler).
- `--!native` at the top of a script, or `@native` on a function, compiles hot numeric code natively.
  Use it on math-heavy modules, not everywhere (compile time + memory limits). Type annotations help it,
  and since Studio 747 native code also re-specializes hot paths for the types it actually sees.
- Cache `Instance` lookups and service references outside loops; avoid `FindFirstChild` chains per frame.
- Build large strings with `table.concat` or `buffer`, not repeated `..` in loops.
- Reuse `RaycastParams`/`OverlapParams` objects instead of creating them per call.

## Related skills

`roblox-architecture` (project structure, client/server), `roblox-networking` (remotes),
`roblox-performance` (profiling, Parallel Luau), `roblox-code-review` (review checklist, full deprecation map).

---

<a id="reference-references-stdlib-cheatsheet-md"></a>

## Appendix: references/stdlib-cheatsheet.md

### Luau standard library on Roblox — cheat sheet

Only libraries and functions available in Roblox are listed. Deprecated: `table.getn`, `table.foreach`,
`table.foreachi`, `getfenv`, `setfenv`, globals `wait`, `spawn`, `delay`, `ypcall`, `version`, `elapsedTime`.

## task

`spawn(fnOrThread, ...)`, `defer(fnOrThread, ...)`, `delay(seconds, fnOrThread, ...)`, `wait(seconds?)`,
`cancel(thread)`, `desynchronize()`, `synchronize()` (Parallel Luau only).

## table

| Function | Notes |
| --- | --- |
| `table.create(n, value?)` | Preallocate an array of `n` slots. |
| `table.insert(t, v)` / `table.insert(t, i, v)` | Append / insert (shifts). |
| `table.remove(t, i?)` | Remove (shifts). For unordered removal: swap with last, then remove last. |
| `table.find(t, v, init?)` | Linear search in an array; returns index or nil. |
| `table.clear(t)` | Empties in place, keeps capacity (good for reused buffers). |
| `table.clone(t)` | Shallow copy. Deep copy must be written manually. |
| `table.freeze(t)` / `table.isfrozen(t)` | Shallow immutability. |
| `table.move(a, i, j, k, b?)` | Bulk copy ranges. |
| `table.concat(t, sep?)` | Join strings — use for building large strings. |
| `table.sort(t, lt?)` | In-place, not stable. Comparator must be a strict weak ordering (`<`, never `<=`). |
| `table.pack(...)` / `table.unpack(t, i?, j?)` | `pack` sets `n` (handles nils). |

## string

`split(s, sep)`, `format` (`%d %s %q %.2f %x`), `find/match/gmatch/gsub` (Lua patterns, not regex),
`sub`, `rep`, `lower/upper`, `byte/char`, `pack/unpack/packsize` (binary), `len`, `reverse`.
Interpolation: `` `Hi {name}` `` (use `\{` for a literal brace). `utf8` library for Unicode:
`utf8.len`, `utf8.codes`, `utf8.char`, `utf8.offset`, and Roblox additions `utf8.graphemes`,
`utf8.nfcnormalize`, `utf8.nfdnormalize` (use graphemes when counting/truncating user-visible text).

## math

`clamp`, `round`, `sign`, `floor`, `ceil`, `abs`, `min/max`, `lerp(a, b, t)`, `map(x, inMin, inMax, outMin, outMax)`,
`noise(x, y?, z?)` (Perlin, returns about -1..1), `random(m?, n?)`, `isnan`, `isinf`, `isfinite`,
`huge`, `pi`, `tau`. Prefer `Random.new(seed)` objects (`:NextInteger`, `:NextNumber`, `:Shuffle`) over
global `math.random` for reproducible or per-system RNG.

## buffer

Fixed-size mutable byte arrays. `create(size)`, `fromstring`, `tostring`, `len`, `copy`, `fill`,
`read/write` + `i8 u8 i16 u16 i32 u32 f32 f64`, `readstring/writestring(b, offset, str, count?)`,
`readbits/writebits(b, bitOffset, bitCount, value)`. Little-endian. Buffers can be sent through remotes
and stored in DataStores (serialized), and are the fastest way to pack network data.

## vector

`vector.create(x, y, z)`, `zero`, `one`, `magnitude`, `normalize`, `cross`, `dot`, `angle(a, b, axis?)`,
`floor`, `ceil`, `abs`, `sign`, `clamp`, `lerp`, `max`, `min`. Operates on the same immutable 3-component
value type as `Vector3`, with faster, native-codegen-friendly calls.

## bit32

`band`, `bor`, `bxor`, `bnot`, `lshift`, `rshift`, `arshift`, `extract`, `replace`, `btest`, `countlz`, `countrz`, `byteswap`.

## coroutine

`create`, `resume`, `yield`, `wrap`, `status`, `running`, `isyieldable`, `close`. Use coroutines for
generators/state machines; use `task.spawn`/`task.defer` to run code concurrently (errors inside a
`coroutine.resume` are returned, not reported to Output, and are easy to lose).

## os / time

`os.clock()` (high-res CPU time, benchmarking), `os.time()` (UTC seconds), `os.date(fmt, t)`,
`os.difftime`. Roblox datatypes: `DateTime.now()`, `DateTime.fromUnixTimestamp`, `:ToIsoDate()`,
`:FormatLocalTime(fmt, locale)`. Synced server clock: `workspace:GetServerTimeNow()`.

## debug

`traceback(msg?, level?)`, `info(level|fn, "slnaf")`, `profilebegin(label)` / `profileend()` (MicroProfiler
labels), `setmemorycategory(name)` / `resetmemorycategory()` (Developer Console memory tags),
`dumpcodesize()` (native codegen size in Studio).

## Roblox globals

`game`, `workspace`, `script`, `plugin` (plugins only), `shared` (avoid: untyped global table — use
modules), `typeof`, `require`, `settings()`, `UserSettings()`, `warn`, `print`, `error`, `tick` (avoid).
Datatypes: `Vector3`, `Vector2`, `CFrame`, `Color3`, `UDim`, `UDim2`, `Rect`, `NumberRange`,
`NumberSequence`, `ColorSequence`, `BrickColor`, `Enum`, `Instance`, `RaycastParams`, `OverlapParams`,
`TweenInfo`, `Random`, `DateTime`, `Font`, `Content`, `Path2DControlPoint`, `SharedTable`.

---

<a id="reference-references-type-system-md"></a>

## Appendix: references/type-system.md

### Luau type system (new solver) — reference

Authoritative spec: <https://luau.org/typecheck>. Everything here type-checks under the new solver in `--!strict`.

## Modes

| Hot comment | Behavior |
| --- | --- |
| `--!nocheck` | No type errors reported. |
| `--!nonstrict` | Infers types, reports only definite errors. Unannotated values are `any`-ish. |
| `--!strict` | Full inference and checking. Use for all new modules. |

`Workspace.LuauTypeCheckMode` sets the default for scripts without a hot comment;
`Workspace.UseNewLuauTypeSolver` (a `RolloutState`) selects the solver. With Rojo + luau-lsp, set
`"luau-lsp.fflags.enableNewSolver": true` (or the equivalent in your editor) so editor and Studio agree.

## Building blocks

```luau
--!strict
type Id = string
type Maybe<T> = T? -- same as T | nil
type Vec = { x: number, y: number } -- table (record) type
type List = { number } -- array
type Map = { [string]: number } -- dictionary
type Callback = (player: Player, amount: number) -> boolean
type Varargs = (...number) -> () -- variadic, returns nothing
type Pair<K, V = string> = { key: K, value: V } -- generic with a default
type Shape = { kind: "circle", radius: number } | { kind: "rect", w: number, h: number } -- tagged union

local function area(shape: Shape): number
	if shape.kind == "circle" then
		return math.pi * shape.radius ^ 2 -- refined to the circle variant
	else
		return shape.w * shape.h
	end
end

local lookup: Map = { a = 1 }
local pair: Pair<number> = { key = 1, value = "one" }
print(area({ kind = "rect", w = 2, h = 3 }), lookup, pair)
```

- Tagged unions + `if x.kind == ...` give exhaustive, refined handling — prefer them over loose optional fields.
- Intersections `A & B` combine table types; overloaded function types are intersections of function types.

## Generics and type packs

```luau
--!strict
local function map<T, U>(list: { T }, fn: (T) -> U): { U }
	local out = table.create(#list)
	for i, v in list do
		out[i] = fn(v)
	end
	return out
end

local function wrap<A..., R...>(fn: (A...) -> R...): (A...) -> R...
	return function(...: A...): R...
		return fn(...)
	end
end

local names = map({ 1, 2, 3 }, function(n)
	return `#{n}`
end)
print(names, wrap(math.max)(1, 5))
```

`T...` is a type pack (a list of types), used for varargs and multiple returns.

## Refinement

```luau
--!strict
local function describe(value: unknown): string
	if typeof(value) == "Instance" then
		if value:IsA("BasePart") then
			return `part at {value.Position}` -- refined to BasePart
		end
		return value:GetFullName()
	elseif type(value) == "number" then
		return string.format("%.2f", value)
	end
	return "unknown"
end
print(describe(workspace))
```

- Use `unknown` (not `any`) for values you haven't validated: the checker forces you to refine.
- `assert(x, "msg")` refines `x` to non-nil after the call.
- `FindFirstChild` returns `Instance?`; use `FindFirstChildOfClass("Humanoid")` or `FindFirstChildWhichIsA`
  to get a typed result, or refine with `IsA`.

## Casts

`expr :: T` asserts a type. It's only allowed when the types are related (e.g. `Instance` → `Part`).
To force an unrelated cast, go through `any`: `(x :: any) :: T` — a code smell; prefer refinement.

## Read-only / write-only properties

```luau
--!strict
type Settings = { read version: number, volume: number }

local settings: Settings = { version = 2, volume = 0.5 }
settings.volume = 1 -- ok
-- settings.version = 3 -- type error: property is read-only
print(settings.version)
```

Pair with `table.freeze` for runtime immutability.

## Built-in type functions

`keyof<T>` (union of a table's key literals), `index<T, K>` (type of a property), `typeof(expr)`,
plus `rawkeyof`, `rawget`, `getmetatable`, `setmetatable` type functions.

```luau
--!strict
local DEFAULTS = { walkSpeed = 16, jumpPower = 50 }
type SettingName = keyof<typeof(DEFAULTS)> -- "walkSpeed" | "jumpPower"

local function get(name: SettingName): number
	return DEFAULTS[name]
end
print(get("walkSpeed"))
```

## User-defined type functions

Type functions run at analysis time and build types programmatically with the `types` library.

```luau
--!strict
type function Partial(t)
	local result = types.newtable()
	for key, prop in t:properties() do
		result:setproperty(key, types.optional(prop.read))
	end
	return result
end

type Stats = { health: number, mana: number }
local patch: Partial<Stats> = { mana = 10 }
print(patch)
```

Use sparingly: they improve library APIs but make code harder for teammates to read.

## Typing classes (OOP)

Pattern A — infer from the constructor (least boilerplate):

```luau
--!strict
local Account = {}
Account.__index = Account

type AccountData = { owner: Player, balance: number }
export type Account = typeof(setmetatable({} :: AccountData, Account))

function Account.new(owner: Player): Account
	return setmetatable({ owner = owner, balance = 0 }, Account)
end

function Account.deposit(self: Account, amount: number)
	assert(amount > 0, "amount must be positive")
	self.balance += amount
end

return Account
```

Pattern B — explicit interface (best for public library APIs; decouples the shape from the metatable):

```luau
--!strict
export type Timer = {
	start: (self: Timer) -> (),
	elapsed: (self: Timer) -> number,
}

local function newTimer(): Timer
	local startedAt = os.clock()
	local timer = {}
	function timer.start(_self: Timer)
		startedAt = os.clock()
	end
	function timer.elapsed(_self: Timer): number
		return os.clock() - startedAt
	end
	return timer
end

return newTimer
```

Inheritance: prefer composition (a field holding another object). If you must inherit, set the child
metatable's `__index` to the parent class and type the child as an intersection of both shapes.

## Common errors → fixes

| Error | Fix |
| --- | --- |
| `Value of type 'Instance?' could be nil` | Refine: `local x = parent:FindFirstChild("X"); if not x then return end`. |
| `Key 'Foo' not found in external type 'Instance'` | Refine with `IsA`, cast (`:: Folder`), or use a Rojo sourcemap so luau-lsp knows children. |
| `Type 'string' could not be converted into 'number'` | Convert explicitly (`tonumber(s)`) and handle `nil`. |
| `Unknown type used in + operation` | Annotate the parameter (`function f(a: number)`). |
| `Cannot add property 'x' to table` | Declare the field in the table type or constructor literal. |
| Types from a required module are `any` | The require path isn't resolvable statically: use instance paths or string requires, and a sourcemap with Rojo. |

## Migrating a codebase to strict

1. Enable the new solver; add `--!strict` file by file, starting with leaf modules (utilities, data).
2. Add `export type` for every module's public data shape; annotate function parameters and returns.
3. Replace `FindFirstChild` chains with typed accessors or validated lookups.
4. Treat remote payloads and DataStore data as `unknown` and write validators that return typed values.
5. Keep `any` only at explicit boundaries, with a comment explaining why.




# roblox-monetization

> Source file: `sources/roblox/assistant-format/roblox-monetization.md`


---
name: roblox-monetization
description: Robux monetization - developer products with idempotent ProcessReceipt, passes, pass free trials, subscriptions, rewarded video ads, personalized shops, regional pricing and trade arbitrage, paid random item policy (PolicyService), commerce products, private servers, Roblox Plus, refunds, age checks and the US 18+ rate. Use when adding purchases, shops, game passes, subscriptions, ads, or loot boxes, or debugging lost/duplicated purchases.
enabled: true
---
# Roblox monetization

## Product types

| Type | Buy | Use for | Grant via |
| --- | --- | --- | --- |
| Developer product | Repeatedly | Currency, consumables, boosts, revives | `MarketplaceService.ProcessReceipt` (server) |
| Pass | Once, permanent (or a free trial) | VIP, permanent perks, extra slots | `GetPassOwnershipAsync` check on join + purchase-finished event |
| Subscription | Monthly, revocable | Recurring perks (daily currency, VIP) | `GetUserSubscriptionStatusAsync` + `UserSubscriptionStatusChanged` |
| Rewarded video ad | Free (watch ad) | Small rewards (≈3–10 Robux value) | Developer product granted through `ProcessReceipt` |
| Commerce product | Real money (physical goods) | Merch with bundled digital benefits | `CommerceService`; digital benefits via `ProcessReceipt` |
| Private server | Monthly | Paid private servers | Enable in Creator Dashboard; prompt in-game with `MarketplaceService:PromptVIPServerPurchase(player)` (no return value; wrap in `pcall`) |

All granting happens on the **server**. Never grant from client events like
`PromptProductPurchaseFinished` — clients can fake them.

## Developer products: ProcessReceipt

Rules:
- Exactly **one** server script sets `MarketplaceService.ProcessReceipt`.
- Return `PurchaseGranted` only after the grant is **persisted**. Otherwise return `NotProcessedYet`;
  Roblox retries later (including on the player's next join) with the same `PurchaseId`.
- Handlers must be **idempotent**: record handled `PurchaseId`s in the player's saved data so a retry
  never grants twice.
- Receipts arrive for players who may not be loaded yet or may have left: wait for their data, or
  return `NotProcessedYet`.

```luau
--!strict
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

type PlayerData = { coins: number, purchaseIds: { string } }
type ReceiptInfo = {
	PlayerId: number,
	ProductId: number,
	PurchaseId: string,
	CurrencySpent: number,
	CurrencyType: Enum.CurrencyType,
	PlaceIdWherePurchased: number,
}

local MAX_REMEMBERED_PURCHASES = 100

-- Provided by your data layer (ProfileStore profile.Data, etc.).
local function getLoadedData(_player: Player): PlayerData?
	return nil
end
local function saveNow(_player: Player): boolean
	return true
end

local PRODUCTS: { [number]: (Player, PlayerData) -> () } = {
	[1234567] = function(_player, data) -- 100 coins
		data.coins += 100
	end,
}

local function processReceipt(receipt: ReceiptInfo): Enum.ProductPurchaseDecision
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	if not player then
		return Enum.ProductPurchaseDecision.NotProcessedYet -- granted on their next visit
	end

	local data = getLoadedData(player)
	local deadline = os.clock() + 20
	while not data and player.Parent == Players and os.clock() < deadline do
		task.wait(0.5)
		data = getLoadedData(player)
	end
	if not data then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end

	if table.find(data.purchaseIds, receipt.PurchaseId) then
		return Enum.ProductPurchaseDecision.PurchaseGranted -- already granted earlier
	end

	local handler = PRODUCTS[receipt.ProductId]
	if not handler then
		warn(`No handler for product {receipt.ProductId}`)
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end

	local ok, err = pcall(handler, player, data)
	if not ok then
		warn(`Grant failed for {receipt.PurchaseId}: {err}`)
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end

	table.insert(data.purchaseIds, receipt.PurchaseId)
	while #data.purchaseIds > MAX_REMEMBERED_PURCHASES do
		table.remove(data.purchaseIds, 1)
	end

	if not saveNow(player) then
		return Enum.ProductPurchaseDecision.NotProcessedYet -- the idempotency list prevents a double grant
	end
	return Enum.ProductPurchaseDecision.PurchaseGranted
end

MarketplaceService.ProcessReceipt = processReceipt :: any
```

With ProfileStore, "persisted" means waiting until the `PurchaseId` appears in `profile.LastSavedData`
(or calling `profile:Save()` and waiting); see ProfileStore's developer products guide.

Prompt from the client (UI) — the server still grants:
`MarketplaceService:PromptProductPurchase(Players.LocalPlayer, productId)`.

## Passes

```luau
--!strict
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local VIP_PASS_ID = 987654

local function grantVip(player: Player)
	player:SetAttribute("VIP", true) -- apply perks from one place
end

local function checkPass(player: Player)
	-- { Owned, Active, StartTime?, EndTime? }: Active = owned OR in a free trial right now.
	local ok, status = pcall(MarketplaceService.GetPassOwnershipAsync, MarketplaceService, player, VIP_PASS_ID)
	if ok and status.Active then
		grantVip(player) -- session perks only; grant permanent items/currency only when status.Owned
	end
end

Players.PlayerAdded:Connect(checkPass)
for _, player in Players:GetPlayers() do
	task.spawn(checkPass, player)
end

-- Fires on the server too (also when a free trial starts); re-verify rather than trusting `purchased`.
MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, passId, purchased)
	if purchased and passId == VIP_PASS_ID then
		checkPass(player)
	end
end)
```

`GetPassOwnershipAsync` replaces `UserOwnsGamePassAsync` (which still works and returns `Active`). On the
client it can only query `LocalPlayer`.

**Pass free trials** (live December 2, 2026; opt in per pass in Creator Hub → Monetization → Shop → Free
Trials, or via Open Cloud): players get a pass's benefits for one session. Starting a trial fires
`PromptGamePassPurchaseFinished(player, passId, true)`, and no event fires when it ends. So:
- Grant anything permanent (currency, items, saved data) only when `GetPassOwnershipAsync(...).Owned` is true.
- Don't cache ownership for the whole session; re-check `Active` when it matters.
- Trials work in Studio playtests (≥ 10 minutes, redeemable repeatedly).

## Subscriptions

- Check with `MarketplaceService:GetUserSubscriptionStatusAsync(player, "EXP-...")` → `{ IsSubscribed, IsRenewing }`
  on join and on `Players.UserSubscriptionStatusChanged(player, subscriptionId)`.
- Benefits must be **revocable**: when `IsSubscribed` is false, remove perks you persisted.
- Prompt with `MarketplaceService:PromptSubscriptionPurchase(player, subscriptionId)`.
- Replacing a pass with a subscription: keep honoring existing pass owners, take the pass off sale.

## Shops that sell

- Personalize order with `MarketplaceService:RankProductsAsync(identifiers)` (call once on join —
  strict rate limit) and "Top picks" with `RecommendTopProductsAsync({ Enum.InfoType.Product, Enum.InfoType.GamePass })`
  (needs a sale in the last 28 days; call in `task.spawn`).
- Show live prices from `GetProductInfoAsync(id, Enum.InfoType.Product)` / `GetDeveloperProductsAsync()` — never
  hardcode Robux prices: **managed pricing** (regional pricing + price optimization) shows different
  users different prices. `receipt.CurrencySpent` has what the user actually paid.
- Contextual offers (revive on death, boost when stuck) outperform static menus. Also list items in
  the game's **Shop** tab in Creator Hub.
- Open the Roblox Shop overlay from your own buttons, NPCs, or zones with `MarketplaceService:OpenShop(player)`.
- **Listed** passes and developer products can also be sold outside the game (Home, search, after Robux
  purchases); the player joins with the item already bought. Developer products qualify only with a correct
  `ProcessReceipt` — Creator Hub → Monetization → Shop flags products that need a fix.

## Refunds and chargebacks

Refunded passes (and avatar items) lose ownership automatically — re-check ownership instead of caching it
forever. Developer product grants live in your data, so revoke them yourself: subscribe to the
**Transaction Refunded** webhook (covers developer products, passes, private servers, Paid Access) and
match it by the transaction/receipt ID in the payload (see `roblox-open-cloud`). Keep handled `PurchaseId`s
with what each granted so a refund can be reversed.

## Compliance

- **Paid random items** (loot boxes, gacha, spins bought with Robux or Robux-bought currency): disclose
  odds before purchase, and check `PolicyService:GetPolicyInfoForPlayerAsync(player)`:
  - `ArePaidRandomItemsRestricted` → offer a free earnable path, a disclosed fixed sequence, or direct purchase.
  - `IsPaidItemTradingAllowed` → disable trading of paid items when false.
- **Regional pricing arbitrage**: gate gifting/trading of purchased items using
  `MarketplaceService:GetUsersPriceLevelsAsync(userIds)` (1–1000, % of global price); fetch at join,
  don't cache across sessions.
- Rewarded video rewards must be developer products, not random, and must not harm the player's
  character while the ad plays.
- Respect age/region restrictions returned by `PolicyService` for ads, social links, and trading.
- Timed options for avatar items are being retired: `PromptBulkPurchase` rejects `Enum.PurchaseOption.TimedOption`
  line items and `SearchCatalog` errors on `Enum.SalesTypeFilter.TimedOptions`.

Rewarded video ads, commerce products, Premium/Roblox Plus hooks, US 18+ DevEx rate and age checks:
[references/ads-and-extras.md](#reference-references-ads-and-extras-md).

## Related skills

`roblox-data-stores` (persisting grants), `roblox-security` (economy exploits), `roblox-ui` (shop UI),
`roblox-analytics-liveops` (economy events, funnels, experiments).

---

<a id="reference-references-ads-and-extras-md"></a>

## Appendix: references/ads-and-extras.md

### Rewarded video ads, commerce products, Premium and Roblox Plus, 18+ rate

## Rewarded video ads (AdService)

Requirements: creator 13+ and ID-verified, public game with ≥ 2k monthly unique visitors, serving
enabled in **Creator Hub → Monetization → Ads → Settings**, and a developer product as the reward.

Client — show the button only when an ad is available (check right before showing):

```luau
--!strict
local AdService = game:GetService("AdService")

local function isAdAvailable(): boolean
	local ok, result = pcall(function()
		return AdService:GetAdAvailabilityNowAsync(Enum.AdFormat.RewardedVideo)
	end)
	return ok and result.AdAvailabilityResult == Enum.AdAvailabilityResult.IsAvailable
end

print(isAdAvailable())
```

Server — play the ad; the reward arrives through `ProcessReceipt` like any developer product:

```luau
--!strict
local AdService = game:GetService("AdService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local REWARD_PRODUCT_ID = 1919753834 -- developer product in this universe
local requestAd = Instance.new("RemoteEvent")
requestAd.Name = "RequestRewardedAd"
requestAd.Parent = ReplicatedStorage

local watching: { [Player]: boolean } = {}

requestAd.OnServerEvent:Connect(function(player)
	if watching[player] then
		return
	end
	watching[player] = true
	local ok, result = pcall(function()
		local reward = AdService:CreateAdRewardFromDevProductId(REWARD_PRODUCT_ID)
		return AdService:ShowRewardedVideoAdAsync(player, reward)
	end)
	watching[player] = nil
	requestAd:FireClient(player, ok, result) -- Enum.ShowAdResult.ShowCompleted on success
end)
```

- Protect the character during the ad (lobby/safe zone or pause damage).
- Clearly label "Watch an ad to get X"; rewards can't be random.

## Commerce products (real-world goods)

Eligible creators can sell physical products (e.g. imported from Shopify) with bundled digital
benefits. Prompt with `MarketplaceService:PromptCommerceProductPurchase(player, commerceProductId)`
(a string ID); bundled developer-product benefits are granted through `ProcessReceipt`, avatar items
are granted by Roblox. Check eligibility requirements in the Commerce products docs before building.

## Premium and Roblox Plus

- `player.HasRobloxSubscription` is `true` for players with an active Roblox subscription (use it for
  subscriber perks; `Player.MembershipType` is deprecated). Engagement-based payouts reward subscriber
  playtime automatically — make perks cosmetic/convenience, never pay-to-win.
- **Roblox Plus** subscribers get 10–20% off eligible purchases (Roblox covers the discount; your
  earnings don't drop), free paid private servers (you're still compensated), and free Robux transfers.
- `MarketplaceService:PromptRobloxSubscriptionPurchase(player)` prompts a Roblox Plus sign-up and
  earns a referral payout. `PromptPremiumPurchase` is deprecated.

## US 18+ DevEx rate and age checks

Spend from age-checked 18+ US players in eligible games cashes out at $0.54 per 100 earned Robux instead
of $0.38 (passes, developer products, in-game subscriptions, private servers, and Paid Access in Robux).
Check eligibility in Creator Dashboard; nothing to switch on.

- `player.AgeChecked` (`Enum.AgeCheckStatus.Checked` / `Unchecked`, read-only, replicated) shows whether
  the player completed an age check.
- `player:PromptAgeCheck()` opens the age-check flow (non-yielding). Max one prompt per player per 15
  minutes per session; extra calls are dropped silently, so prompt on a deliberate player action, not on spawn.
- Console and VR can't complete it, and some players can't (parental consent, cooldown). Treat `Unchecked`
  as normal: gate optional rewards behind it, never core gameplay.

```luau
--!strict
local function offerAgeCheck(player: Player)
	if player.AgeChecked == Enum.AgeCheckStatus.Unchecked then
		player:PromptAgeCheck()
	end
end

return offerAgeCheck
```

## Private servers

Enable and price in Creator Dashboard. Detect with `game.PrivateServerId ~= ""` and
`game.PrivateServerOwnerId` (`VIPServerId`/`VIPServerOwnerId` are deprecated). Reserved servers
(`TeleportOptions.ReservedServerId`) also have a non-empty `PrivateServerId` but owner id `0`.
VIP servers now work in every place of the experience: keep the group together by teleporting with
`TeleportOptions.VipServerId = game.PrivateServerId` (see `roblox-teleport-matchmaking`).

## Analytics for monetization

Log currency sources/sinks with `AnalyticsService:LogEconomyEvent` and purchase funnels with
`LogFunnelStepEvent` (see `roblox-analytics-liveops`) so you can see which offers convert.




# roblox-networking

> Source file: `sources/roblox/assistant-format/roblox-networking.md`


---
name: roblox-networking
description: Client-server communication - RemoteEvent, UnreliableRemoteEvent, RemoteFunction, what survives serialization, typed remote modules, server validation and rate limiting, bandwidth (deltas, buffers, batching), synced time, Zap/Blink. Use when adding remotes, syncing state to clients, debugging nil/lost remote arguments, or reducing lag and bandwidth.
enabled: true
---
# Roblox networking

## Pick the right channel

| Channel | Delivery | Use for |
| --- | --- | --- |
| `RemoteEvent` | Reliable, ordered | Requests (client→server), game events, UI updates. The default. |
| `UnreliableRemoteEvent` | May drop or reorder; payload ≤ **1000 bytes** (larger payloads are dropped) | Continuous, superseded-by-next data: aim direction, cosmetic VFX, positions of non-physics objects. |
| `RemoteFunction` | Request/response, yields caller | Client→server queries that need an answer (e.g. "can I buy X?"). |
| Attributes / properties | Automatic replication server→client | Persistent state clients read (health, team, round state). |
| Physics replication | Automatic for owned assemblies | Moving parts; see `roblox-physics`. |

Never use `RemoteFunction:InvokeClient`: if the client errors, disconnects, or never returns, the server
throws or **yields forever**. Use a `RemoteEvent` to the client and another back if you need a reply.

## Defining remotes once (typed)

Create remotes on the server; clients wait for them. Centralize names so typos can't happen.

```luau
--!strict
-- ReplicatedStorage/Shared/Net.luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FOLDER_NAME = "Remotes"
local IS_SERVER = RunService:IsServer()

local folder: Instance
if IS_SERVER then
	folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME) or Instance.new("Folder")
	folder.Name = FOLDER_NAME
	folder.Parent = ReplicatedStorage
else
	folder = ReplicatedStorage:WaitForChild(FOLDER_NAME)
end

local function get<T>(className: string, name: string): T
	if IS_SERVER then
		local existing = folder:FindFirstChild(name)
		if existing then
			return existing :: any
		end
		local remote = Instance.new(className)
		remote.Name = name
		remote.Parent = folder
		return remote :: any
	end
	return folder:WaitForChild(name) :: any
end

return {
	RequestPurchase = get("RemoteEvent", "RequestPurchase") :: RemoteEvent,
	InventoryChanged = get("RemoteEvent", "InventoryChanged") :: RemoteEvent,
	AimDirection = get("UnreliableRemoteEvent", "AimDirection") :: UnreliableRemoteEvent,
	GetShopStock = get("RemoteFunction", "GetShopStock") :: RemoteFunction,
}
```

## Server handler template

Every `OnServerEvent`/`OnServerInvoke` handler: **rate limit → type-check every argument → check
game rules → act**. The first parameter is always the real `Player` (Roblox fills it in; it can't be forged).

```luau
--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)

local ITEM_PRICES: { [string]: number } = { Sword = 100, Shield = 150 }
local MIN_INTERVAL = 0.25
local lastRequest: { [Player]: number } = {}

Net.RequestPurchase.OnServerEvent:Connect(function(player: Player, itemId: unknown)
	local now = os.clock()
	if now - (lastRequest[player] or 0) < MIN_INTERVAL then
		return -- rate limited
	end
	lastRequest[player] = now

	if typeof(itemId) ~= "string" or #itemId > 64 then
		return -- malformed: never trust argument types
	end
	local price = ITEM_PRICES[itemId]
	if not price then
		return -- unknown item
	end
	-- check the player's server-side balance, deduct, grant, then notify:
	Net.InventoryChanged:FireClient(player, { added = itemId })
end)

game:GetService("Players").PlayerRemoving:Connect(function(player)
	lastRequest[player] = nil -- avoid leaking Player keys
end)
```

Full validation toolkit (NaN/inf checks, instance ownership, distance and cooldown checks): `roblox-security`.

## What survives the wire

- Tables are **copied**: identity and metatables are lost; functions become `nil`.
- Don't mix array and dictionary keys in one table; don't put `nil` holes in arrays.
- Non-string dictionary keys (Instances, numbers in sparse tables) are converted to strings — send arrays of pairs instead.
- Instances arrive as `nil` if the receiver can't see them (e.g. `ServerStorage` items, or parts not
  yet streamed in on the client).
- Supported: `nil`, booleans, numbers, strings, tables, `buffer`, Roblox datatypes (`Vector3`, `CFrame`,
  `Color3`, `EnumItem`, ...), and replicated `Instance` references.
- Server→client ordering vs. property replication is not guaranteed: a remote may arrive before or
  after a property change it relates to.

## Bandwidth and CPU

- Send **changes**, not full state (item added, not the whole inventory). Send on change, not per frame.
- Throttle input-driven sends on the client (e.g. aim at most 20 Hz) and still rate-limit on the server.
- Send IDs/enums as small numbers; quantize floats; pack hot, high-frequency data into a `buffer`.
- Batch many small messages into one per frame (queue in a table, flush on `Heartbeat`).
- Server-side `TweenService` replicates every frame and looks jittery: tween on clients instead.
- VFX: the server decides the outcome and fires a minimal event; each client spawns effects locally.
- Profile with the MicroProfiler (`ProcessPackets`, `Allocate Bandwidth and Run Senders`) and the
  Developer Console **Network** tab.

```luau
--!strict
-- Pack a hit notification into 11 bytes instead of a table with string keys.
local function encodeHit(targetId: number, damage: number, position: Vector3): buffer
	local b = buffer.create(11)
	buffer.writeu32(b, 0, targetId)
	buffer.writeu16(b, 4, math.clamp(math.round(damage), 0, 65535))
	buffer.writei16(b, 6, math.clamp(math.round(position.X), -32768, 32767))
	buffer.writei16(b, 8, math.clamp(math.round(position.Z), -32768, 32767))
	buffer.writeu8(b, 10, math.clamp(math.round(position.Y / 4), 0, 255))
	return b
end

local function decodeHit(b: buffer): (number, number, Vector3)
	return buffer.readu32(b, 0),
		buffer.readu16(b, 4),
		Vector3.new(buffer.readi16(b, 6), buffer.readu8(b, 10) * 4, buffer.readi16(b, 8))
end

print(decodeHit(encodeHit(42, 25, Vector3.new(10, 20, 30))))
```

For many remotes with hot paths, schema-driven generators (**Zap**, **Blink**) produce typed,
validated, buffer-packed remotes automatically. Adopt them when profiling shows network cost.

## Time and latency

- `workspace:GetServerTimeNow()` is a synchronized clock on server and clients: send a start timestamp
  and let clients compute progress locally (round timers, cooldown bars, projectiles).
- `player:GetNetworkPing()` returns round-trip network latency in seconds (clients may only query
  `LocalPlayer`); use it to size lag-compensation windows.
- Don't send countdown ticks every second; send the end time once.

More patterns (request/response with timeouts, state snapshots + deltas, per-frame batching, client
prediction): [references/patterns.md](#reference-references-patterns-md).

## Related skills

`roblox-security` (validation, anti-exploit), `roblox-architecture` (where remotes live),
`roblox-physics` (network ownership, server authority), `roblox-performance`.

---

<a id="reference-references-patterns-md"></a>

## Appendix: references/patterns.md

### Networking patterns

## Request/response without RemoteFunction hangs

`InvokeServer` is fine (the server always answers), but the server handler must never yield forever
and must return quickly. Wrap slow work (DataStore) and always return a result table.

```luau
--!strict
-- Server
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)

type StockResult = { ok: true, stock: { [string]: number } } | { ok: false, reason: string }

local stock: { [string]: number } = { Sword = 5 }

Net.GetShopStock.OnServerInvoke = function(_player: Player): StockResult
	-- Never yield indefinitely here: the client is blocked until you return.
	return { ok = true, stock = table.clone(stock) }
end
```

Client side, add a timeout so UI never freezes if the server is slow:

```luau
--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)

local function invokeWithTimeout(remote: RemoteFunction, timeout: number, ...: any): (boolean, any)
	local thread = coroutine.running()
	local done = false
	local args = table.pack(...)
	task.spawn(function()
		local result = table.pack(pcall(remote.InvokeServer, remote, table.unpack(args, 1, args.n)))
		if not done then
			done = true
			task.spawn(thread, table.unpack(result, 1, result.n))
		end
	end)
	task.delay(timeout, function()
		if not done then
			done = true
			task.spawn(thread, false, "timeout")
		end
	end)
	return coroutine.yield()
end

local ok, result = invokeWithTimeout(Net.GetShopStock, 5)
print(ok, result)
```

## State replication: snapshot + deltas

For per-player private state (inventory, quests) keep the truth on the server and send one snapshot
on join, then small deltas. Clients apply deltas to their copy and fire local signals for UI.

```luau
--!strict
-- Server: InventoryService (excerpt)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)

type Inventory = { [string]: number }
local inventories: { [Player]: Inventory } = {}

local function sendSnapshot(player: Player)
	Net.InventoryChanged:FireClient(player, "snapshot", inventories[player])
end

local function addItem(player: Player, itemId: string, amount: number)
	local inventory = inventories[player]
	if not inventory then
		return
	end
	local newCount = (inventory[itemId] or 0) + amount
	inventory[itemId] = if newCount > 0 then newCount else nil
	Net.InventoryChanged:FireClient(player, "delta", itemId, inventory[itemId] or 0)
end

return { sendSnapshot = sendSnapshot, addItem = addItem, inventories = inventories }
```

Shared, public state (round phase, scores) is simpler as attributes on a replicated instance (for
example `ReplicatedStorage.GameState:SetAttribute("Phase", "Intermission")`) — clients listen with
`GetAttributeChangedSignal`.

## Per-frame batching

```luau
--!strict
local RunService = game:GetService("RunService")

local remote = Instance.new("RemoteEvent")
local queue: { { any } } = {}

local function send(...: any)
	table.insert(queue, table.pack(...))
end

RunService.Heartbeat:Connect(function()
	if #queue == 0 then
		return
	end
	local batch = queue
	queue = {}
	remote:FireAllClients(batch) -- one packet instead of many
end)

send("hit", 1, 25)
```

## Client prediction for responsiveness

1. Client plays the action immediately (animation, sound, local VFX, UI change).
2. Client fires the request with the minimum data (e.g. aim direction, target id, client timestamp).
3. Server validates against **its** state (cooldowns, range, ammo, line of sight with ping allowance)
   and applies the authoritative result.
4. Server broadcasts the result; the originating client reconciles (e.g. rolls back ammo if rejected).

For competitive games, Roblox's built-in **server authority** model (client prediction + rollback,
`RunService:BindToSimulation`) handles movement/physics prediction for you — see `roblox-security`
and `roblox-physics`.

## Unreliable events done right

```luau
--!strict
-- Client: stream aim direction at most 20 times per second.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Net = require(ReplicatedStorage.Shared.Net)

local SEND_INTERVAL = 1 / 20
local accumulator = 0
local lastSent = Vector3.zero

RunService.Heartbeat:Connect(function(deltaTime)
	accumulator += deltaTime
	if accumulator < SEND_INTERVAL then
		return
	end
	accumulator = 0
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local direction = camera.CFrame.LookVector
	if direction:FuzzyEq(lastSent, 1e-3) then
		return -- unchanged: send nothing
	end
	lastSent = direction
	Net.AimDirection:FireServer(direction)
end)
```

- Each message must make sense on its own (full value, not a delta), since earlier ones may be lost.
- Keep payloads far below 1000 bytes.

## Schema-driven networking (Zap / Blink style)

Define events once in a schema file; the generator emits `client.luau` and `server.luau` modules with
typed `Fire`/`On` functions, validation, and buffer packing. Typical schema shape:

```text
event DamageDealt = {
    from: Server,
    type: Reliable,
    call: SingleSync,
    data: struct { target: u32, amount: u16, critical: boolean },
}
```

Check the generator's docs for exact syntax — it differs between tools and versions.




# roblox-npc-ai

> Source file: `sources/roblox/assistant-format/roblox-npc-ai.md`


---
name: roblox-npc-ai
description: NPCs and enemy AI - PathfindingService (CreatePath, ComputeAsync, costs, modifiers, links, blocked paths), chase/follow loops, state machines, perception and line of sight, spawning/pooling, scaling to many NPCs. Use when creating enemies, pets, followers, shopkeepers, wave spawners, or fixing NPCs that get stuck, jitter, or lag the server.
enabled: true
---
# NPCs and AI

## Architecture

- NPC **logic runs on the server** (authoritative targets, damage, drops). Visual extras (idle
  animations, nameplates, effects) can run on clients.
- One NPC service drives all NPCs from a single loop (e.g. 5–10 Hz "think" rate, staggered), not one
  script + `while true` per NPC. Tag NPC models (`CollectionService`) and keep per-NPC state in a table.
- Server-owned physics: `npc.PrimaryPart:SetNetworkOwner(nil)` after spawning, so NPCs don't stutter
  when ownership moves between nearby players (and exploiters can't push them).
- Use `Humanoid` for NPCs that need walking/jumping/climbing; for simple movers (turrets, floating
  enemies, crowds) use an `AnimationController` + `Animator` and move with constraints or CFrames.

## Pathfinding

```luau
--!strict
local PathfindingService = game:GetService("PathfindingService")

local path = PathfindingService:CreatePath({
	AgentRadius = 2,
	AgentHeight = 5,
	AgentCanJump = true,
	AgentCanClimb = false,
	WaypointSpacing = 4,
	Costs = {
		Water = 20, -- avoid water (Enum.Material name)
		DangerZone = math.huge, -- PathfindingModifier.Label: never cross
	},
})

-- Walk `humanoid` to `goal`. Returns true on arrival, false if unreachable or interrupted.
local function walkTo(humanoid: Humanoid, goal: Vector3): boolean
	local root = humanoid.RootPart
	if not root then
		return false
	end
	local ok = pcall(function()
		path:ComputeAsync(root.Position, goal)
	end)
	if not ok or path.Status ~= Enum.PathStatus.Success then
		return false -- NoPath: try a fallback (direct MoveTo, new goal, teleport if stuck long)
	end

	local waypoints = path:GetWaypoints()
	local blocked = false
	local blockedConnection = path.Blocked:Connect(function(blockedIndex)
		blocked = true -- an obstacle appeared on a waypoint ahead; caller recomputes
		print("path blocked at waypoint", blockedIndex)
	end)

	for index = 2, #waypoints do
		local waypoint = waypoints[index]
		if waypoint.Action == Enum.PathWaypointAction.Jump then
			humanoid.Jump = true
		end
		humanoid:MoveTo(waypoint.Position)
		local reached = humanoid.MoveToFinished:Wait() -- false after 8 s timeout
		if not reached or blocked or humanoid.Health <= 0 then
			blockedConnection:Disconnect()
			return false
		end
	end
	blockedConnection:Disconnect()
	return true
end

return walkTo
```

- `CreatePath` + `ComputeAsync` is the current API (`FindPathAsync` is superseded). Reuse `Path` objects
  per agent type; `ComputeAsync` yields — never call it every frame for every NPC.
- **Chasing moving targets**: recompute when the target moved more than a few studs since the last
  compute or every ~0.5–1 s, and skip pathfinding entirely when there's a clear line of sight
  (`workspace:Raycast` from NPC to target) — just `MoveTo` the target.
- `PathfindingModifier` (child of a part/region, `Label` matching a `Costs` key, `PassThrough` for doors)
  and `PathfindingLink` (between two attachments, e.g. ladders, teleporters, boats; the waypoint has
  `Label` and `Action = Custom`) shape paths.
- Limits: start→goal straight-line distance ≤ 3,000 studs, 20,000-node budget; far goals need
  intermediate targets. Visualize the navmesh with Studio's **Navigation Mesh** visualization option.
- On clients, pathfinding sees only streamed-in geometry: compute paths on the server.

## Behavior: state machine

```luau
--!strict
type State = "Idle" | "Chase" | "Attack" | "Return"

type Npc = {
	model: Model,
	humanoid: Humanoid,
	home: Vector3,
	state: State,
	target: Model?,
	lastAttack: number,
}

local AGGRO_RANGE = 40
local ATTACK_RANGE = 5
local LEASH_RANGE = 80
local ATTACK_COOLDOWN = 1.2

local losParams = RaycastParams.new()
losParams.FilterType = Enum.RaycastFilterType.Exclude

local function hasLineOfSight(from: Vector3, target: BasePart, ignore: { Instance }): boolean
	losParams.FilterDescendantsInstances = ignore
	local result = workspace:Raycast(from, target.Position - from, losParams)
	return result == nil or result.Instance:IsDescendantOf(target.Parent :: Instance)
end

local function think(npc: Npc, findTarget: (Vector3, number) -> Model?)
	local root = npc.humanoid.RootPart
	if not root or npc.humanoid.Health <= 0 then
		return
	end
	local targetRoot = npc.target and npc.target:FindFirstChild("HumanoidRootPart") :: BasePart?
	local distance = if targetRoot then (targetRoot.Position - root.Position).Magnitude else math.huge

	if npc.state == "Idle" then
		npc.target = findTarget(root.Position, AGGRO_RANGE)
		if npc.target then
			npc.state = "Chase"
		end
	elseif npc.state == "Chase" then
		if not targetRoot or (root.Position - npc.home).Magnitude > LEASH_RANGE then
			npc.state = "Return"
		elseif distance <= ATTACK_RANGE then
			npc.state = "Attack"
		elseif hasLineOfSight(root.Position, targetRoot, { npc.model }) then
			npc.humanoid:MoveTo(targetRoot.Position)
		end -- else: request a path (throttled) via walkTo in a separate thread
	elseif npc.state == "Attack" then
		if not targetRoot or distance > ATTACK_RANGE * 1.5 then
			npc.state = "Chase"
		elseif os.clock() - npc.lastAttack >= ATTACK_COOLDOWN then
			npc.lastAttack = os.clock()
			local targetHumanoid = npc.target and npc.target:FindFirstChildOfClass("Humanoid")
			if targetHumanoid then
				targetHumanoid:TakeDamage(10)
			end
		end
	elseif npc.state == "Return" then
		npc.target = nil
		npc.humanoid:MoveTo(npc.home)
		if (root.Position - npc.home).Magnitude < 4 then
			npc.state = "Idle"
		end
	end
end

return think
```

For complex AI (many behaviors, priorities), use a behavior tree or utility AI; keep the same "think
at a fixed rate, act through small primitives" structure. See [references/scaling-npcs.md](#reference-references-scaling-npcs-md)
for spawning, pooling, and performance with hundreds of NPCs.

## Perception tips

- Find targets with `workspace:GetPartBoundsInRadius` against a collision group/filter containing only
  characters, or iterate `Players:GetPlayers()` (cheaper for small counts) and compare squared distances.
- Add reaction delays and field-of-view checks (`root.CFrame.LookVector:Dot(direction.Unit) > 0.5`)
  so NPCs feel fair.
- Stagger thinking: `npcIndex % 5 == frame % 5` spreads work across frames.

## Related skills

`roblox-characters-animation` (humanoids, animation), `roblox-physics` (ownership, raycasts),
`roblox-performance` (profiling, parallel Luau), `roblox-game-systems` (waves, combat, drops).

---

<a id="reference-references-scaling-npcs-md"></a>

## Appendix: references/scaling-npcs.md

### Scaling NPCs

## Spawning and pooling

```luau
--!strict
local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")

local template = ServerStorage:WaitForChild("Enemies"):WaitForChild("Zombie") :: Model
local pool: { Model } = {}
local POOL_PARENT = ServerStorage

local function spawnEnemy(at: CFrame): Model
	local npc = table.remove(pool) or template:Clone()
	local humanoid = npc:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.Health = humanoid.MaxHealth
	end
	npc:PivotTo(at)
	npc.Parent = workspace
	if npc.PrimaryPart then
		npc.PrimaryPart:SetNetworkOwner(nil) -- must be in Workspace first
	end
	CollectionService:AddTag(npc, "Enemy")
	return npc
end

local function despawnEnemy(npc: Model)
	CollectionService:RemoveTag(npc, "Enemy")
	npc.Parent = POOL_PARENT
	table.insert(pool, npc)
end

return { spawn = spawnEnemy, despawn = despawnEnemy }
```

- Pooling avoids replication cost of creating/destroying complex models repeatedly. Reset every piece of
  state (health, attributes, velocity, animations) when reusing.
- Humanoids with `BreakJointsOnDeath = true` can't be reused after death — set it `false` for pooled NPCs.
- Set `Humanoid.RequiresNeck = false` only if your NPC rig has no neck joint.

## Performance levers (measure with the MicroProfiler first)

| Cost | Lever |
| --- | --- |
| Humanoid physics/state machine | Fewer Humanoids: `AnimationController` + anchored/CFrame movement for simple mobs; disable unused states (`SetStateEnabled(Enum.HumanoidStateType.Climbing, false)`, `Swimming`, `Ragdoll`, `FallingDown`). |
| Pathfinding | Share paths between NPCs heading to the same goal; flow fields/grids for hordes; lower recompute rate. |
| AI thinking | Fixed think rate (5–10 Hz), staggered; skip NPCs far from all players. |
| Replication | Fewer parts per NPC (MeshParts), no unnecessary descendants, avoid per-frame property changes on the server. |
| Animation | Let clients animate NPCs (server sets an attribute like `State = "Run"`, clients play tracks). |
| Heavy math (steering, flocking) | `--!native` module; Parallel Luau `Actor`s with `task.desynchronize()` for read-only computation, then `task.synchronize()` to write. |
| Rendering far NPCs | Streaming + `Model.LevelOfDetail`; hide/disable NPCs outside interest range. |

## Client-simulated crowds

For hundreds of purely cosmetic NPCs (city crowds, ambient animals), simulate on clients only:
the server sends a seed + spawn areas, each client spawns and animates locally. Nothing gameplay-
relevant can depend on these NPCs, because every client sees slightly different positions.




# roblox-open-cloud

> Source file: `sources/roblox/assistant-format/roblox-open-cloud.md`


---
name: roblox-open-cloud
description: Open Cloud REST APIs and HttpService - API keys/OAuth, v2 patterns, data/memory stores from outside, publishMessage, place publishing, server restarts, Luau execution, bans, configs/experiments, notifications, webhooks with roblox-signature verification, rate limits, Secrets. Use when building external tools, dashboards, bots, CI/CD, admin panels, or calling web APIs from a game.
enabled: true
---
# Roblox Open Cloud and HttpService

Base URL: `https://apis.roblox.com`. Prefer **Open Cloud** endpoints (API key or OAuth 2.0, stable).
Legacy cookie-authenticated `*.roblox.com` web APIs can break without notice — don't build on them.

## Authentication

- **API keys** (Creator Dashboard → Open Cloud → API Keys): for your own/your group's resources and
  automation. Grant the minimum scopes per universe, set an **IP allowlist** (CIDR) and **expiration**,
  store as a secret (CI secret, vault), send as header `x-api-key: <key>`. Group-owned resources need a
  key created under the group. Introspect a key with `POST /api-keys/v1/introspect`.
- **OAuth 2.0** (authorization code + PKCE): apps acting on behalf of other users (third-party tools).
- Never ship keys in game scripts, attributes, or client code.

## Common endpoints (v2 unless noted)

| Task | Endpoint |
| --- | --- |
| Data store entries | `GET/POST /cloud/v2/universes/{u}/data-stores/{ds}/entries`, `GET/PATCH/DELETE .../entries/{id}`, `:increment`, `:listRevisions`; scopes via `/scopes/{scope}/entries` |
| Ordered data stores | `/cloud/v2/universes/{u}/ordered-data-stores/{ods}/scopes/{scope}/entries[...]` |
| Memory stores | `/cloud/v2/universes/{u}/memory-store/sorted-maps/{map}/items`, `/queues/{q}/items[:read|:discard]`, `memory-store:flush` |
| Cross-server message into live servers | `POST /cloud/v2/universes/{u}:publishMessage` `{ "topic": "...", "message": "..." }` |
| Publish a place file | `POST /universes/v1/{u}/places/{p}/versions?versionType=Published|Saved` (body: `.rbxl`) |
| Restart servers (after an update) | `POST /cloud/v2/universes/{u}:restartServers` |
| Run Luau in a cloud server | `POST /cloud/v2/universes/{u}/places/{p}[/versions/{v}]/luau-execution-session-tasks` |
| Bans | `PATCH /cloud/v2/universes/{u}/user-restrictions/{userId}?updateMask=gameJoinRestriction` (scope `universe.user-restriction:write`), `user-restrictions:listLogs` |
| Experience notifications | `POST /cloud/v2/users/{userId}/notifications` |
| Secrets store | `/cloud/v2/universes/{u}/secrets` |
| Configs / experiments | `/creator-configs-public-api/v1/configs/universes/{u}/repositories/{repo}[/draft|/publish]`, `/experimentation/...` |
| Universe/place settings | `GET/PATCH /cloud/v2/universes/{u}`, `/cloud/v2/universes/{u}/places/{p}` |
| Assets, badges, game passes, developer products, groups, users, inventory | See the Open Cloud reference by feature. |

The authoritative list with scopes and per-endpoint rate limits is the Open Cloud reference
(`create.roblox.com/docs/cloud/reference`) and its OpenAPI description — check it before writing a client.

## Patterns

- **Pagination**: pass `maxPageSize`; follow `nextPageToken` → `pageToken` until empty.
- **Long-running operations**: some calls return an operation `path`; poll `GET /cloud/v2/{path}` until `done`.
- **Filtering**: `filter` query parameter on list endpoints that support it.
- **Rate limits**: read the `x-ratelimit-*` response headers; on `429`, back off exponentially with jitter.
  Data store budgets are **shared** between Open Cloud and live game servers — throttle bulk scripts so they
  don't starve the game (see `roblox-data-stores`).
- **Errors**: JSON `{ code, message }`; retry only `429` and `5xx`.
- **Optional fields**: from Dec 7, 2026 `GetUser` omits `description` when the user restricts their bio;
  treat missing fields as absent, not as an error.
- **Legacy web APIs** (cookie or unauthenticated IP): after Oct 19, 2026, limits on the badges, datastores,
  game-persistence, inventory, thumbnails, and users APIs drop sharply (often to 100 requests/min). Open Cloud
  limits don't change: use Open Cloud with an API key for tools and bots, and cache responses.
- **Thumbnails**: from Oct 26, 2026 an unapproved or broken thumbnail returns `200` with a completed
  operation containing an `error` object (not `503`); check `error` before reading `response.imageUri`.

```bash
# Read one player's data store entry
curl -s "https://apis.roblox.com/cloud/v2/universes/$UNIVERSE_ID/data-stores/PlayerData/entries/User_$USER_ID" \
  -H "x-api-key: $ROBLOX_API_KEY"

# Announce to all live servers (the game subscribes to the "Announcements" topic)
curl -s -X POST "https://apis.roblox.com/cloud/v2/universes/$UNIVERSE_ID:publishMessage" \
  -H "x-api-key: $ROBLOX_API_KEY" -H "Content-Type: application/json" \
  -d '{"topic":"Announcements","message":"{\"text\":\"Update in 5 minutes\"}"}'
```

## HttpService inside games

- Enable **Allow HTTP Requests** (Experience Settings → Security). Server-side only.
- Limits: 500 requests/min per server for external URLs; Open Cloud calls have a separate
  2,500/min per server budget. Always `pcall`; handle non-2xx (`response.Success`).
- Store keys in the experience **Secrets store** (Creator Hub) and read with `HttpService:GetSecret(name)`,
  which returns an opaque `Secret` usable in headers (and `AddPrefix`/`AddSuffix`), not a readable string.
- Only a **subset** of Open Cloud endpoints can be called from games (assets, bans, configs, data/memory
  stores, messaging, notifications, and more — check the in-game HTTP docs list). Calls to other
  `roblox.com` domains are blocked.

```luau
--!strict
local HttpService = game:GetService("HttpService")

local function postToWebhook(url: string, payload: { [string]: any }): boolean
	local ok, response = pcall(function()
		return HttpService:RequestAsync({
			Url = url,
			Method = "POST",
			Headers = { ["Content-Type"] = "application/json" },
			Body = HttpService:JSONEncode(payload),
		})
	end)
	if not ok then
		warn("HTTP request failed to send:", response)
		return false
	end
	if not response.Success then
		warn(`HTTP {response.StatusCode}: {response.StatusMessage}`)
	end
	return response.Success
end

local function banViaOpenCloud(universeId: number, userId: number, reason: string): boolean
	local ok, response = pcall(function()
		return HttpService:RequestAsync({
			Url = `https://apis.roblox.com/cloud/v2/universes/{universeId}/user-restrictions/{userId}?updateMask=gameJoinRestriction`,
			Method = "PATCH",
			Headers = {
				["Content-Type"] = "application/json",
				["x-api-key"] = HttpService:GetSecret("OpenCloudKey"),
			},
			Body = HttpService:JSONEncode({
				gameJoinRestriction = { active = true, displayReason = reason, privateReason = reason },
			}),
		})
	end)
	return ok and response.Success
end

return { postToWebhook = postToWebhook, banViaOpenCloud = banViaOpenCloud }
```

In-game, prefer native APIs (`Players:BanAsync`, `DataStoreService`) over calling Open Cloud for the same thing.
Never log or send player chat/PII to third parties without a legitimate purpose and compliance review.

## Webhooks (Roblox → your server)

Configure in Creator Hub → Account Settings → Webhooks (max 5; for group games only the group owner).
Triggers: subscription purchased/renewed/cancelled/refunded/resubscribed, right-to-erasure requests,
commerce order paid/refunded, **transaction refunded** (Robux refunds/chargebacks of developer products,
passes, private servers, Paid Access — revoke developer product benefits yourself).
Verification details and a Node/Python verifier: [references/webhooks.md](#reference-references-webhooks-md).

## Related skills

`roblox-data-stores` (budgets, schema), `roblox-tooling` (CI publishing), `roblox-testing` (Luau
execution tests), `roblox-analytics-liveops` (configs, experiments), `roblox-security` (bans, secrets).

---

<a id="reference-references-webhooks-md"></a>

## Appendix: references/webhooks.md

### Verifying Roblox webhooks

When a webhook has a secret, Roblox sends header `roblox-signature: t=<timestamp>,v1=<signature>`.
Signature = Base64( HMAC-SHA256( key = secret, message = `<timestamp>.<raw JSON body>` ) ).
Reject requests whose signature doesn't match, and requests older than a few minutes (replay protection).
Use the **raw** request body bytes, not a re-serialized object.

## Node.js (Express)

```javascript
import crypto from "node:crypto";
import express from "express";

const app = express();
const SECRET = process.env.ROBLOX_WEBHOOK_SECRET;

app.post("/roblox-webhook", express.raw({ type: "application/json" }), (req, res) => {
  const header = req.get("roblox-signature") ?? "";
  const parts = Object.fromEntries(header.split(",").map((kv) => kv.split("=", 2)));
  const timestamp = parts.t;
  const signature = parts.v1;
  if (!timestamp || !signature) return res.sendStatus(401);

  const ageSeconds = Math.abs(Date.now() / 1000 - Number(timestamp));
  if (ageSeconds > 300) return res.sendStatus(401);

  const expected = crypto
    .createHmac("sha256", SECRET)
    .update(`${timestamp}.${req.body.toString("utf8")}`)
    .digest("base64");
  const ok =
    expected.length === signature.length &&
    crypto.timingSafeEqual(Buffer.from(expected), Buffer.from(signature));
  if (!ok) return res.sendStatus(401);

  const event = JSON.parse(req.body.toString("utf8"));
  // Idempotency: store processed event IDs; Roblox retries failed deliveries and may send duplicates.
  console.log("webhook", event.EventType ?? event.eventType, event);
  res.sendStatus(200);
});

app.listen(3000);
```

## Python (Flask)

```python
import base64, hashlib, hmac, os, time
from flask import Flask, request, abort

app = Flask(__name__)
SECRET = os.environ["ROBLOX_WEBHOOK_SECRET"].encode()

@app.post("/roblox-webhook")
def roblox_webhook():
    header = request.headers.get("roblox-signature", "")
    parts = dict(p.split("=", 1) for p in header.split(",") if "=" in p)
    ts, sig = parts.get("t"), parts.get("v1")
    if not ts or not sig or abs(time.time() - int(ts)) > 300:
        abort(401)
    body = request.get_data(as_text=True)
    expected = base64.b64encode(hmac.new(SECRET, f"{ts}.{body}".encode(), hashlib.sha256).digest()).decode()
    if not hmac.compare_digest(expected, sig):
        abort(401)
    event = request.get_json()
    # handle event idempotently
    return "", 200
```

## Handling events

- **Right to erasure**: delete the user's data from every data store/key and any external storage; see
  automated RTBF in `roblox-data-stores` (preferred when keys follow static patterns).
- **Transaction Refunded** (developer products, passes, private servers, Paid Access; fires immediately on
  a refund or chargeback): `EventPayload` carries the buyer's user ID, product type and ID, Robux amount
  (the product's original price, not what the buyer paid), universe and place, transaction/receipt ID,
  and refund time. Pass and avatar-item ownership is revoked by Roblox; developer product benefits must be
  removed by you — queue a revocation in the player's data store entry (Open Cloud) or notify live servers
  with `publishMessage`. A delivery missed while your endpoint is down isn't re-sent, so keep it available.
- Subscription refunds use the subscription webhooks, not Transaction Refunded.
- **Commerce order paid**: may be delivered more than once — deduplicate by order ID.
- Respond `2xx` quickly and process asynchronously; failed deliveries are retried.




# roblox-performance

> Source file: `sources/roblox/assistant-format/roblox-performance.md`


---
name: roblox-performance
description: Performance diagnosis and optimization - MicroProfiler, Script Profiler, Developer Console, Scene Analysis, Luau heap and memory categories, memory leaks, network/replication cost, rendering and physics cost, streaming, native codegen, Parallel Luau with Actors. Use when a game lags, stutters, drops FPS, crashes on mobile, has high ping, or before optimizing hot code.
enabled: true
---
# Roblox performance

**Measure before optimizing.** Identify whether the bottleneck is server compute, client compute
(CPU/GPU), memory, network, or load time, then use the matching tool.

## Tools

| Tool | Open | Use for |
| --- | --- | --- |
| Developer Console | F9 (in game) | Errors, server/client memory by category, network, script activity. Works in live servers. |
| MicroProfiler | Ctrl+Alt+F6 (⌘⌥F6); Dev Console for server | Per-frame timing; spikes; dump a frame for detail. |
| Script Profiler | Studio / Dev Console | Which functions consume Luau time (sampling). |
| Luau heap snapshots | Dev Console → Memory → Luau Heap | What tables/closures/instances are held and by what (leaks). |
| Scene Analysis | Studio | Script memory, unparented instances (leaks), instance composition, audio/animation memory, triangles. Also `SceneAnalysisService` via Studio MCP. |
| Performance Stats / Debug Stats | Ctrl+Alt+F7 / Shift+Ctrl+F1–F5 | Live CPU/GPU/memory/network overlays. |
| Network Simulator | Studio Device Simulator toolbar | Test with latency, jitter, packet loss (3G/4G/Wi-Fi profiles). |
| Performance dashboard | Creator Hub | Live aggregate FPS, server heartbeat, memory, crash rates by device. |

Label your own code in the MicroProfiler and memory views:

```luau
--!strict
local RunService = game:GetService("RunService")

debug.setmemorycategory("EnemyAI") -- memory allocated by this thread is attributed to "EnemyAI"

RunService.Heartbeat:Connect(function(_deltaTime)
	debug.profilebegin("EnemyAI.think") -- shows as a labeled bar in the MicroProfiler
	-- ... work ...
	debug.profileend()
end)
```

## Targets

- Client: 60 FPS on mid-range phones (≈16.6 ms/frame); many players are on low-end Android.
- Server: heartbeat near 60 Hz; `Stats` (`workspace:GetRealPhysicsFPS()`, Dev Console Server Stats).
- Memory: mobile clients crash from OOM first. Keep client memory well under ~1–1.5 GB on low-end
  devices; watch `PlaceMemory`, `LuaHeap`, `GraphicsTexture`, `Sounds`, `Animation` categories.
- Server OOM: `game.ServerLowMemoryWarning` fires (server only, live servers and Team Test, not Studio
  playtests) when memory leaves normal levels, then every 60 s while it stays high. Use it to free memory
  fast (destroy debris/effects, pause spawning, unload empty map areas) and log it; it frees nothing itself.

```luau
--!strict
game.ServerLowMemoryWarning:Connect(function()
	warn("Server memory high: cleaning up")
	-- e.g. destroy temporary effects, pause NPC/item spawners until memory recovers
end)
```

## Most common problems → fixes

| Symptom | Usual cause | Fix |
| --- | --- | --- |
| Memory grows over time | Leaked connections, tables keyed by players/instances, destroyed-but-referenced instances, unparented instances | Disconnect/clean up per player & per character; clear tables on `PlayerRemoving`; use Scene Analysis "unparented instances" and heap snapshots. |
| Server lag with many players | Per-player loops each frame, `while true do task.wait() end` loops, heavy remote handlers, physics of many unanchored parts | Event-driven code, one scheduler loop, throttled think rates, anchor static parts, server-own fewer assemblies. |
| Client FPS drops | Too many parts/draw calls, shadows from many lights, transparency/particles overdraw, per-frame UI updates | Merge/instance meshes, `CastShadow = false` on small parts, fewer shadowed lights, limit particles, update UI on change only. |
| Spikes every N seconds | Autosave/GC bursts, synchronized loops across players, big `Clone()`s | Stagger with random offsets; pool objects; spread work across frames. |
| High ping / rubber banding | Remote spam, large payloads, replicating many property changes | Batch, delta-compress, throttle; tween on clients; see `roblox-networking`. |
| Long join times | Huge place, many unique assets, no streaming | Streaming, SLIM LOD, fewer unique meshes/textures, `ContentProvider:PreloadAsync` only for critical assets. |

## Luau hot paths

- Cache services, instances, and `RaycastParams` outside loops; avoid `FindFirstChild`/`GetDescendants`
  per frame. Replace `GetDescendants` scans with tags (`CollectionService`) or maintained sets.
- Use `deltaTime` from `Heartbeat`/`PreSimulation` rather than `task.wait()` loops for per-frame work.
- Avoid creating closures/tables per frame in hot loops; reuse buffers with `table.clear`.
- `--!native` (whole script) or `@native` (per function) for math-heavy code; typed parameters help
  the native compiler. Don't blanket-enable: compile time and a global native-code memory limit.
- `--!optimize 2` is how Roblox compiles live games already; don't rely on Studio timings for micro-benchmarks.

## Rendering and assets

- Parts: fewer, larger parts; `MeshPart`s with shared `MeshId` are instanced (cheap); unions (`PartOperation`)
  can be expensive — check triangle counts in Scene Analysis.
- `RenderFidelity = Automatic`/`Performance` for detailed meshes; `CollisionFidelity = Box`/`Hull` for
  decorative meshes; `CanCollide/CanQuery/CanTouch = false` for pure decoration.
- Lights: limit shadow-casting `PointLight`/`SpotLight`/`SurfaceLight`; limit `ParticleEmitter.Rate`
  and particle size (overdraw); `Beam`/`Trail` counts.
- Textures/images: reuse, keep resolutions reasonable (1024² max for most); `SurfaceAppearance` sparingly.
- The lowest graphics quality now draws at least 500 studs (was 200): budget distant detail with that in
  mind and test at Studio Settings → Rendering → Editor Quality Level 1.
- Enable streaming (`roblox-architecture`), `Model.LevelOfDetail = SLIM` for static models, and let
  `StreamOutBehavior = Opportunistic` free memory.

## Physics

- Anchor everything that doesn't need to move. Welded decorative parts on moving assemblies add cost.
- Fewer, simpler collisions (`CollisionFidelity`, collision groups to skip pairs); `CanTouch = false`
  where `Touched` isn't needed.
- Avoid setting `CFrame` of unanchored parts every frame; use constraints or anchor + CFrame.
- `workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)` to move many anchored parts.
- Adaptive timestepping (`PhysicsSteppingMethod = Adaptive`) reduces physics CPU.

## Parallel Luau

Scripts under different `Actor` instances can run in parallel:

```luau
--!strict
-- Script parented under an Actor (one Actor per logical unit, e.g. per NPC group or chunk).
local RunService = game:GetService("RunService")

local results: { number } = {}

RunService.Heartbeat:ConnectParallel(function(_deltaTime)
	-- Parallel phase: read-only access to most instances, pure computation, thread-safe APIs (raycasts).
	for i = 1, 100 do
		results[i] = math.noise(i / 10, os.clock())
	end
	task.synchronize()
	-- Serial phase: write to instances, fire events, call thread-unsafe APIs.
end)
```

- `task.desynchronize()` / `task.synchronize()` switch phases; `ConnectParallel` starts in parallel.
- Scripts in the **same** Actor run serially relative to each other: split work across many Actors.
- Can't `require` or modify most instances while desynchronized. Communicate with `Actor:SendMessage` /
  `BindToMessageParallel` or `SharedTable` (`SharedTableRegistry`).
- Good fits: raycast validation, procedural generation, pathfinding-adjacent math, large simulations.
  Bad fits: tiny tasks (sync overhead), instance-heavy work.

Profiling walkthrough and memory-leak hunting: [references/profiling.md](#reference-references-profiling-md).

## Related skills

`roblox-architecture` (streaming), `roblox-networking` (bandwidth), `roblox-physics`, `roblox-npc-ai`,
`roblox-studio-mcp` (Roblox's `rbx-perf-profiling`/scene analysis via MCP).

---

<a id="reference-references-profiling-md"></a>

## Appendix: references/profiling.md

### Profiling walkthrough

## 1. Classify the problem

| Observation | Look at |
| --- | --- |
| Low FPS for everyone, server fine | Client MicroProfiler (render vs script vs physics). |
| Everyone lags at once, ping spikes | Server: Dev Console → Server Stats heartbeat, server MicroProfiler, Script Profiler (server). |
| Only mobile crashes | Client memory categories, textures, sounds, streaming settings. |
| Degrades over session length | Memory leak: heap snapshots over time, unparented instances. |

## 2. MicroProfiler

1. Ctrl+Alt+F6 (client) or Dev Console → MicroProfiler (server). Pause (Ctrl+P) on a spike frame.
2. Read the frame: `Render` (GPU/CPU render prep), `Physics`/`worldStep`, `Heartbeat`/`RunService`,
   `Replicator`/`ProcessPackets` (network), `WaitingForGPU` (GPU bound).
3. Expand script scopes: your `debug.profilebegin` labels appear under `$Script`/Heartbeat.
4. Dump (Dev Console → MicroProfiler → Dump) to an HTML file for offline analysis. Roblox Assistant's
   `rbx-perf-profiling` skill and the Studio MCP can interpret dumps.

## 3. Script Profiler

Start recording (client or server), reproduce the lag for 10–30 s, stop, sort by total/self time.
Look for functions called far more often than expected (per-frame loops, event storms).

## 4. Memory leaks

1. Dev Console → Memory: which category grows (`LuaHeap`, `Instances`, `Signals`, `PhysicsParts`...)?
2. Luau Heap: take a snapshot, play for a while, take another, compare. Inspect "Unique references" to
   find which table/closure holds objects.
3. Scene Analysis → **Unparented instances**: instances with `Parent = nil` still referenced from Luau
   (classic: cached characters, UI clones, removed parts kept in tables).
4. Typical culprits:
   - `Players.PlayerAdded` handlers creating connections that are never disconnected.
   - Tables keyed by `Player`/`Instance` never cleared on leave/destroy.
   - `character.Humanoid.Died:Connect` inside `CharacterAdded` capturing big upvalues — OK if the character is
     destroyed (connections are cleaned on `Destroy`), a leak if characters are only reparented.
   - Instances removed with `Parent = nil` instead of `:Destroy()`.

```luau
--!strict
-- Pattern: per-player cleanup bag.
local Players = game:GetService("Players")

local bags: { [Player]: { () -> () } } = {}

local function track(player: Player, cleanup: () -> ())
	local bag = bags[player]
	if not bag then
		bag = {}
		bags[player] = bag
	end
	table.insert(bag, cleanup)
end

Players.PlayerRemoving:Connect(function(player)
	for _, cleanup in bags[player] or {} do
		task.spawn(cleanup)
	end
	bags[player] = nil
end)

return track
```

## 5. Verify

Re-measure after each change on the **lowest-end target device** (a real low-end
phone — the Device Simulator models screen and input, not hardware speed), in a live server with realistic player counts — Studio's single-player timings hide server load.




# roblox-physics

> Source file: `sources/roblox/assistant-format/roblox-physics.md`


---
name: roblox-physics
description: Physics and spatial queries - Raycast/Blockcast/Spherecast, overlap queries, collision groups, Touched pitfalls, collision summaries (impact point/normal/speed), assemblies and welds, mover constraints replacing BodyMovers, mechanical constraints, network ownership, CFrame math, vehicles/projectiles, and server authority (BindToSimulation, prediction, rollback). Use when moving parts, detecting hits, building vehicles or projectiles, or fixing jitter, flinging, or ownership bugs.
enabled: true
---
# Roblox physics and spatial queries

## Spatial queries (use these, not Touched, for gameplay decisions)

```luau
--!strict
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.FilterDescendantsInstances = {} -- e.g. { character } of the shooter
params.IgnoreWater = true

local function castRay(origin: Vector3, direction: Vector3): RaycastResult?
	-- direction's length is the max distance
	return workspace:Raycast(origin, direction, params)
end

local result = castRay(Vector3.new(0, 50, 0), Vector3.new(0, -100, 0))
if result then
	print(result.Instance, result.Position, result.Normal, result.Material, result.Distance)
end

-- Swept volumes: thick bullets, melee arcs, ground checks with width.
local sphereHit = workspace:Spherecast(Vector3.new(0, 10, 0), 2, Vector3.new(0, 0, 50), params)
local boxHit = workspace:Blockcast(CFrame.new(0, 10, 0), Vector3.new(4, 4, 4), Vector3.new(0, 0, 50), params)

-- Volume overlap: explosions, hitboxes, zone checks.
local overlap = OverlapParams.new()
overlap.FilterType = Enum.RaycastFilterType.Exclude
overlap.MaxParts = 50
local partsInBox = workspace:GetPartBoundsInBox(CFrame.new(0, 5, 0), Vector3.new(10, 10, 10), overlap)
local partsInSphere = workspace:GetPartBoundsInRadius(Vector3.zero, 15, overlap)
print(sphereHit, boxHit, #partsInBox, #partsInSphere)
```

- **Reuse** params objects; update `FilterDescendantsInstances` (or `params:AddToFilter(instance)`) instead
  of allocating per call.
- Newer filters: `params.ExcludeInstances` / `IncludeInstances` (can be combined; exclude wins) supersede
  `FilterType` + `FilterDescendantsInstances` for new code.
- `RespectCanCollide = true` to ignore non-collidable parts; `CollisionGroup = "Name"` to query as a group.
- Shapecasts (October 2026): `params.Margin` inflates/rounds the cast shape (a `Raycast` with a margin acts
  as a spherecast — use a thin one where rays slip through seams); `params.SizeGradient` grows/shrinks it
  along the cast (`0.5` ends 50% larger, `-1` shrinks to nothing) for cones and funnels;
  `workspace:Shapecast(part, direction, params, cframeOverride?, sizeOverride?)` casts a part from any
  pose/size without moving it (placement previews). Debug: Studio Visualization Modes → Physics → Shapecasts.
- `GetPartsInPart(part, params)` does exact geometry overlap (costlier); `GetPartBoundsIn*` use bounding boxes.
- Deprecated: `FindPartOnRay*`, `Ray.new`, `FindPartsInRegion3*` → use the APIs above.
- Client queries only see streamed-in parts; authoritative checks run on the server.

## Touched: know its limits

`Touched` fires from the physics engine, only for parts that physically contact, is fired by whoever
simulates the part (clients can spoof or suppress it for parts they own), and can fire many times per
contact. Use it for triggers (pads, pickups) with a debounce and server-side validation; use spatial
queries for hit detection and zones.

```luau
--!strict
local Players = game:GetService("Players")

local pad = Instance.new("Part")
pad.Anchored = true
pad.Parent = workspace

local recently: { [Player]: boolean } = {}

pad.Touched:Connect(function(hit)
	local character = hit:FindFirstAncestorOfClass("Model")
	local player = character and Players:GetPlayerFromCharacter(character)
	if not player or recently[player] then
		return
	end
	recently[player] = true
	print(`{player.Name} stepped on the pad`)
	task.delay(1, function()
		recently[player] = nil
	end)
end)
```

## Collision summaries (impact data)

For *how* parts hit (impact FX, impact audio, damage by impact speed), use
`BasePart:BindToCollisionSummaries(callback)` instead of `Touched`. Once per frame after the physics step,
the callback gets every contact of that part: `Part0` (the bound part), `Part1`, `Point`, `Normal` (points
away from `Part0`), `RelativeVelocity` (before the solver resolves the hit), `Area`, and `Time`.

- Fires only where the part is simulated (its network owner); nothing replicates. Send what others need
  through your own remote, validated on the server.
- No summaries for `CanCollide = false` parts or between two sleeping parts; non-convex parts can produce
  several summaries per pair. Cost scales with bound parts, not total collisions.

```luau
--!strict
local function bindImpacts(part: BasePart, onImpact: (point: Vector3, speed: number) -> ()): RBXScriptConnection
	return part:BindToCollisionSummaries(function(summaries: { any })
		for _, summary in summaries do
			local speed = math.abs(summary.RelativeVelocity:Dot(summary.Normal)) -- head-on impact speed
			if speed > 10 then
				onImpact(summary.Point, speed)
			end
		end
	end)
end

return bindImpacts
```

## Collision groups

```luau
--!strict
-- Collision group APIs now live on WorldRoot (workspace); the PhysicsService versions are superseded.
workspace:RegisterCollisionGroup("Players")
workspace:RegisterCollisionGroup("Ghosts")
workspace:CollisionGroupSetCollidable("Players", "Ghosts", false)

local ghost = Instance.new("Part")
ghost.CollisionGroup = "Ghosts" -- assign by name (CollisionGroupId/SetPartCollisionGroup are deprecated)
ghost.Parent = workspace
```

Register groups once at server start (max 32, see `workspace:GetMaxCollisionGroups()`). `CanCollide = false` removes all collisions;
`CanQuery = false` hides a part from raycasts; `CanTouch = false` disables `Touched` (saves CPU);
`NoCollisionConstraint` disables collision between two specific parts.

`MeshPart` collision shape: `CollisionFidelity` `Box`/`Hull` (cheap), `Default`, `PreciseConvexDecomposition`
(costly), or `Tunable` with a `CollisionPrecision` slider (set in Studio; scripts can't write it) to trade
precision for performance per mesh.

## Assemblies and joints

- An **assembly** = parts rigidly connected (welds, `WeldConstraint`, `Motor6D`, rigid constraints). It
  simulates as one body; the root part (`part.AssemblyRootPart`) determines network ownership.
- Anchor static geometry. Unanchored + welded to an anchored part = anchored assembly.
- Weld at edit time with `WeldConstraint` (keeps current offset); in code set `Part0`/`Part1` and parent.
- Move whole models with `model:PivotTo(cframe)`. Moving many parts at once: `workspace:BulkMoveTo`.
- Read/set physics via `AssemblyLinearVelocity`/`AssemblyAngularVelocity`, `part:ApplyImpulse()`,
  `ApplyAngularImpulse()`, `AssemblyMass`. `Velocity`/`RotVelocity` are deprecated.
- `CustomPhysicalProperties = PhysicalProperties.new(density, friction, elasticity, frictionWeight, elasticityWeight)`.
- Units: 1 stud ≈ 0.28 m, `workspace.Gravity` default 196.2 studs/s².

## Mover constraints (replace BodyMovers)

| Goal | Constraint | Replaces |
| --- | --- | --- |
| Hold/drive a velocity | `LinearVelocity` (`VelocityConstraintMode` Vector/Plane/Line) | `BodyVelocity` |
| Move toward a position | `AlignPosition` (`Mode = OneAttachment` + `Position`, `Responsiveness`, `MaxForce`) | `BodyPosition` |
| Rotate toward an orientation | `AlignOrientation` (`CFrame`/`LookAtPosition`) | `BodyGyro` |
| Constant force | `VectorForce` (`RelativeTo = World`) | `BodyForce`, `BodyThrust` |
| Spin | `AngularVelocity` | `BodyAngularVelocity` |
| Pull toward point | `LineForce` | `RocketPropulsion` |
| Torque | `Torque` | — |

All need an `Attachment` (`Attachment0`). Set `MaxForce`/`MaxTorque` realistically (not `math.huge`
unless intended) or objects fling. Mechanical constraints: `HingeConstraint` (Motor/Servo actuators for
wheels, doors), `PrismaticConstraint` (sliders, elevators), `SpringConstraint` (suspension),
`RopeConstraint`, `RodConstraint`, `BallSocketConstraint`, `CylindricalConstraint` (wheel + steering),
`UniversalConstraint`, `RigidConstraint`.

Vehicle and projectile recipes, CFrame cookbook: [references/recipes.md](#reference-references-recipes-md).

## Network ownership

- The server auto-assigns ownership of unanchored assemblies to a nearby client (smooth for that client,
  exploitable by it). Characters are owned by their player.
- `part:SetNetworkOwner(nil)` = server simulates (secure, laggier for players); `SetNetworkOwner(player)`
  for a vehicle driver; `SetNetworkOwnershipAuto()` to restore. Call on the root part, server-side, after
  the assembly is in `Workspace`. Anchored parts have no owner.
- Ownership changes cause hitches; don't flip it every frame. Visualize with the viewport's
  **Visualization options → Network owners** toggle.

## Server authority (competitive games)

Workspace `AuthorityMode = Server` makes the server simulate everything while clients **predict** a few
frames ahead and **roll back/resimulate** on mispredictions. Requirements: `NextGenerationReplication`,
`PlayerScriptsUseInputActionSystem`, `SignalBehavior = Deferred`, `UseFixedSimulation`, `StreamingEnabled`
(setting `AuthorityMode` sets these). Core rules:
- Game logic lives in functions bound with `RunService:BindToSimulation(fn)` inside a ModuleScript required
  by both server and client.
- Clients affect the game only through **Input Actions** (InputContexts parented under the `Player`),
  not `UserInputService` events.
- Sync custom state through **attributes** on predicted instances, written only inside simulation callbacks.
- `AnimationTrack`s stay valid through reconciliation (Studio 747), but a client-only `Play()` on your own
  character is undone when server state applies: play gameplay animations from shared simulation code.
- `Workspace.AuthorityMode` is readable by scripts, so shared modules can branch on it.
- Read a player's camera on the server with `player:GetCameraState()` (`CFrame`, `FieldOfView`,
  `ViewportSize`); the old camera `InputAction` replication no longer syncs.

Fully released (opt-in) since July 2026. Details and patterns: [references/server-authority.md](#reference-references-server-authority-md).

## Stability tips

- Jitter: conflicting ownership, constraints fighting, huge mass ratios (> 1:100), or setting CFrame on
  unanchored parts every frame (use constraints instead).
- Flinging: `MaxForce = math.huge` on light parts, overlapping collisions at spawn, NaN/huge velocities.
- Sleeping assemblies stop simulating until disturbed — wake with a small impulse if needed.
- Adaptive timestepping (`Workspace.PhysicsSteppingMethod = Adaptive`) saves CPU; use fixed for precise mechanisms.

## Related skills

`roblox-security` (ownership exploits), `roblox-characters-animation`, `roblox-networking`,
`roblox-performance`, `roblox-input`.

---

<a id="reference-references-recipes-md"></a>

## Appendix: references/recipes.md

### Physics recipes

## CFrame cookbook

```luau
--!strict
local origin = CFrame.new(0, 5, 0)

local lookAt = CFrame.lookAt(Vector3.new(0, 5, 0), Vector3.new(10, 5, 10)) -- position facing a target
local rotated = origin * CFrame.Angles(0, math.rad(90), 0) -- rotate in local space
local worldRotated = CFrame.Angles(0, math.rad(90), 0) * origin -- rotate around world origin
local offset = origin * CFrame.new(0, 0, -5) -- 5 studs "forward" (LookVector is -Z)
local relative = origin:ToObjectSpace(lookAt) -- lookAt expressed relative to origin
local back = origin:ToWorldSpace(relative) -- == lookAt
local halfway = origin:Lerp(lookAt, 0.5)
local rx, ry, rz = lookAt:ToOrientation() -- radians (Y-X-Z order like Orientation)
local flat = CFrame.fromMatrix(Vector3.zero, Vector3.xAxis, Vector3.yAxis) -- from basis vectors

print(rotated, worldRotated, offset, back, halfway, rx, ry, rz, flat)
print(lookAt.LookVector, lookAt.RightVector, lookAt.UpVector, lookAt.Position)
```

- Compose right-to-left in world space, left-to-right in local space: `a * b` applies `b` in `a`'s space.
- Use `PivotTo`/`GetPivot` for models; `part.CFrame` for single parts.

## Projectiles

Pick by speed and precision:
1. **Hitscan** (instant): one server-validated `workspace:Raycast` — rifles, lasers.
2. **Simulated** (visible travel, drop): step a ray each frame; no physics parts needed.
3. **Physical** parts: only for slow, physics-interactive objects (grenades); set ownership deliberately.

```luau
--!strict
local RunService = game:GetService("RunService")

local GRAVITY = Vector3.new(0, -workspace.Gravity, 0)

local function fireProjectile(origin: Vector3, velocity: Vector3, params: RaycastParams, onHit: (RaycastResult) -> ())
	local position = origin
	local currentVelocity = velocity
	local travelled = 0
	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function(deltaTime)
		local step = currentVelocity * deltaTime + 0.5 * GRAVITY * deltaTime * deltaTime
		local result = workspace:Raycast(position, step, params)
		if result then
			connection:Disconnect()
			onHit(result)
			return
		end
		position += step
		currentVelocity += GRAVITY * deltaTime
		travelled += step.Magnitude
		if travelled > 1000 then
			connection:Disconnect() -- max range
		end
	end)
end

return fireProjectile
```

Clients render the bullet visuals locally (object pool of tracer parts or Beams); the server runs the
same stepping (or validates the client's reported hit — see `roblox-security`).

## Hover / follow with AlignPosition + AlignOrientation

```luau
--!strict
local function makeFollower(part: BasePart, target: BasePart)
	local attachment = Instance.new("Attachment")
	attachment.Parent = part

	local align = Instance.new("AlignPosition")
	align.Mode = Enum.PositionAlignmentMode.OneAttachment
	align.Attachment0 = attachment
	align.MaxForce = part.AssemblyMass * workspace.Gravity * 4
	align.Responsiveness = 20
	align.Parent = part

	local orient = Instance.new("AlignOrientation")
	orient.Mode = Enum.OrientationAlignmentMode.OneAttachment
	orient.Attachment0 = attachment
	orient.Responsiveness = 20
	orient.Parent = part

	return function()
		align.Position = target.Position + Vector3.new(0, 4, 0)
		orient.CFrame = target.CFrame
	end
end

return makeFollower
```

## Simple car (constraint-based)

- Chassis part (root) + 4 wheel parts (cylinders), each joined with a `CylindricalConstraint` (or
  `HingeConstraint` for non-steering wheels) whose `ActuatorType = Motor`; set `AngularVelocity` and
  `MotorMaxTorque` from the throttle. Steering: a `HingeConstraint` servo on the front wheel mounts
  (`ActuatorType = Servo`, `TargetAngle`).
- Suspension: `SpringConstraint` (`Stiffness`, `Damping`, `FreeLength`) or `CylindricalConstraint` limits.
- Read input from `VehicleSeat.ThrottleFloat`/`SteerFloat` (the integer `Throttle`/`Steer` are deprecated)
  or Input Actions; give the driver network ownership (`chassis:SetNetworkOwner(driver)`) for responsive
  handling, and validate speed on the server — or use server authority.

## Explosion without the Explosion instance's side effects

```luau
--!strict
local function blast(center: Vector3, radius: number, maxDamage: number)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local hitHumanoids: { [Humanoid]: boolean } = {}
	for _, part in workspace:GetPartBoundsInRadius(center, radius, params) do
		local model = part:FindFirstAncestorOfClass("Model")
		local humanoid = model and model:FindFirstChildOfClass("Humanoid")
		if humanoid and not hitHumanoids[humanoid] then
			hitHumanoids[humanoid] = true
			local distance = (part.Position - center).Magnitude
			humanoid:TakeDamage(maxDamage * (1 - math.clamp(distance / radius, 0, 1)))
		elseif not part.Anchored then
			local direction = (part.Position - center).Unit
			part:ApplyImpulse(direction * part.AssemblyMass * 60)
		end
	end
end

return blast
```

---

<a id="reference-references-server-authority-md"></a>

## Appendix: references/server-authority.md

### Server authority model

Source: Roblox "Server authority model" and "Server authority techniques" docs (2026). Fully released for
all games in July 2026; it is opt-in per place.

## What it is

The server is the single source of truth; clients send only **inputs**. To hide latency, each client
**predicts** a few frames ahead of the last known server state, compares its prediction with the
authoritative state when it arrives, and on a **misprediction** rolls back to the server state and
resimulates forward, re-applying its inputs. Movement exploits (speed, fly, teleport) disappear because
clients never report positions.

## Setup (Workspace)

`AuthorityMode = Server` (automatically sets the rest): `NextGenerationReplication` on,
`PlayerScriptsUseInputActionSystem` on, `SignalBehavior = Deferred`, `UseFixedSimulation` on,
`StreamingEnabled` on.

## Rules for code

1. **Simulation sync**: put core logic in functions bound with `RunService:BindToSimulation(fn)` inside a
   ModuleScript that both a server Script and a client LocalScript require and initialize. These run on
   fixed steps and are re-run during resimulation.
2. **Only simulation-access APIs** (labelled "Simulation Access" in the API reference, e.g.
   `BasePart.CFrame`) can be used inside bound functions.
3. **Inputs**: clients influence the game only through Input Actions. `InputContext`s must be descendants
   of the `Player` (e.g. the server clones an `Inputs` folder into each player on join). Read
   `action:GetState()` for every player inside the simulation on both sides. Don't use
   `UserInputService` events in core simulation.
4. **State**: sync custom data via **attributes** on predicted instances, written only inside simulation
   callbacks. Replicated attributes: first 64 per instance, names ≤ 50 chars, string values ≤ 50 chars.
5. **Remote events** still work for discrete, non-simulation messages (score popups, purchases) but are
   not ordered relative to property/attribute replication.
6. **Prediction control**: Roblox predicts simulation-access properties near the local character by default;
   force it on/off with `RunService:SetPredictionMode(instance, mode)`.
7. **Camera**: read a player's camera on the server with `player:GetCameraState()` (table with `CFrame`,
   `FieldOfView`, `ViewportSize`). Camera `InputAction` replication (`CameraContext.CameraAction`) no longer
   syncs since the full release.

Known limits at full release: 8 playing animation tracks per `Animator`; Backpacks and Tools are supported.

```luau
--!strict
-- ReplicatedStorage/Simulation.luau — required by a server Script and a client LocalScript.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Simulation = {}

function Simulation.initialize()
	RunService:BindToSimulation(function(deltaTime: number)
		for _, player in Players:GetPlayers() do
			local inputs = player:FindFirstChild("Inputs")
			local dash = inputs and inputs:FindFirstChild("Dash", true)
			if dash and dash:IsA("InputAction") and dash:GetState() == true then
				local character = player.Character
				local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
				if root then
					root:ApplyImpulse(root.CFrame.LookVector * root.AssemblyMass * 50 * deltaTime)
				end
			end
		end
	end)
end

return Simulation
```

## Techniques

- **Instance stitching**: create instances (`Instance.new`, `Clone`, `Instance.fromExisting`) inside a
  simulation callback from a module required on both sides; client and server derive the same GUID and
  the client's predicted instance is merged with the server's copy. Parent them within the same frame.
- **Position smoothing**: simulate an invisible object and render a massless, non-collidable visual
  copy that follows it with `TweenService:SmoothDamp` to hide correction snaps.
- **Animations**: since Studio 747 `AnimationTrack`s survive client reconciliation, so connect to their
  events once. This covers server-played tracks and predicted plays from shared simulation code. A
  client-only `Play()` on the player's own character still stops when server state is applied, so play
  gameplay animations from shared code and mirror animation logic on both sides.
- **Sounds/VFX**: play effects from predicted state carefully — they may need to be cancelled if the
  prediction is rolled back; trigger irreversible effects from confirmed (server) state.
- **Other players' inputs** can't be known in advance; design mechanics tolerant of small corrections
  (wind-ups, telegraphed attacks) and use smoothing.
- Debug with the **server authority visualizer** and tune the simulation radius.

Official templates: Racing, Soccer, and Laser Tag "Server Authority Template" games on Roblox.




# roblox-security

> Source file: `sources/roblox/assistant-format/roblox-security.md`


---
name: roblox-security
description: Anti-exploit design - never trust the client, validate every remote argument (NaN, spoofed instances, strings), rate limiting, ProximityPrompt/ClickDetector abuse, network ownership, movement and hit validation, economy/trade duplication, code confidentiality, secure teleports, Device Trust API, heuristics, Ban API. Use when writing server handlers for client input, combat/economy/trading, or reviewing for exploits.
enabled: true
---
# Roblox security

**Exploiters fully control their client**: they can run any Luau, read every replicated script
(decompiled), fire any remote with any arguments at any rate, edit any local property (WalkSpeed,
prompt `Enabled`, `MaxActivationDistance`), and move anything they have network ownership of.
Client-side anti-cheat is at best a speed bump. Security comes from server design.

## Core rules

1. **The server decides.** Clients send *intent* ("I pressed attack aiming here"), never *results*
   ("I dealt 50 damage", "give me 100 coins").
2. **Validate every argument** of every `OnServerEvent`/`OnServerInvoke`: type, structure, range, finiteness.
3. **Validate context**: is the player alive, in range, not on cooldown, owns the item, allowed to act?
4. **Rate limit** everything a client can trigger (remotes, prompts, touches, clicks).
5. **Keep secrets server-side**: server code in `ServerScriptService`/`ServerStorage`; API keys via
   `HttpService:GetSecret()`; never ship unreleased content to production places.
6. **Prefer silent mitigation** (drop, clamp, correct state) over instant kicks; escalate on repeated signals.

## Argument validation toolkit

```luau
--!strict
-- ServerScriptService/Server/Validate.luau
local Validate = {}

function Validate.number(value: unknown, min: number, max: number): number?
	if typeof(value) ~= "number" or not math.isfinite(value) then
		return nil -- rejects NaN and ±inf (NaN fails every comparison, so range checks alone don't catch it)
	end
	if value < min or value > max then
		return nil
	end
	return value
end

function Validate.integer(value: unknown, min: number, max: number): number?
	local n = Validate.number(value, min, max)
	return if n and n == math.floor(n) then n else nil
end

function Validate.string(value: unknown, maxLength: number): string?
	if typeof(value) ~= "string" or #value > maxLength or utf8.len(value) == nil then
		return nil -- also rejects invalid UTF-8 (which DataStores refuse)
	end
	return value
end

function Validate.vector3(value: unknown, maxMagnitude: number): Vector3?
	if typeof(value) ~= "Vector3" then
		return nil
	end
	if not (math.isfinite(value.X) and math.isfinite(value.Y) and math.isfinite(value.Z)) then
		return nil
	end
	return if value.Magnitude <= maxMagnitude then value else nil
end

-- Accept only a real instance of the expected class that lives under a trusted container.
-- Exploiters can send tables shaped like instances ({ ClassName = "Part", ... }).
function Validate.instanceIn(value: unknown, className: string, container: Instance): Instance?
	if typeof(value) ~= "Instance" or not value:IsA(className) or not value:IsDescendantOf(container) then
		return nil
	end
	return value
end

function Validate.enum<T>(value: unknown, allowed: { [T]: boolean }): T?
	if allowed[value :: any] then
		return value :: any
	end
	return nil
end

return Validate
```

- Treat every handler parameter after `player` as `unknown` and narrow it with these helpers.
- Look items up by ID in **server** tables (`ITEMS[itemId]`); never read prices/stats from client data
  or from replicated `NumberValue`s the client could reference.
- Cap table sizes and iterate client tables defensively (keys may be NaN-like, nested, huge).

## Rate limiting (token bucket)

```luau
--!strict
local Players = game:GetService("Players")

type Bucket = { tokens: number, last: number }

local function newLimiter(capacity: number, windowSeconds: number)
	local refillRate = capacity / windowSeconds
	local buckets: { [Player]: Bucket } = {}

	Players.PlayerRemoving:Connect(function(player)
		buckets[player] = nil
	end)

	return function(player: Player): boolean
		local now = os.clock()
		local bucket = buckets[player]
		if not bucket then
			bucket = { tokens = capacity, last = now }
			buckets[player] = bucket
		else
			bucket.tokens = math.min(capacity, bucket.tokens + (now - bucket.last) * refillRate)
			bucket.last = now
		end
		if bucket.tokens >= 1 then
			bucket.tokens -= 1
			return true
		end
		return false
	end
end

local allowAttack = newLimiter(5, 1) -- bursts of 5, refills 5/second
print(allowAttack)
```

Rate-limit expensive or exploitable operations especially: DataStore/Badge/HTTP calls (they have
their own budgets), cloning large models, teleports, currency grants, anything broadcast to all clients.

## Client-triggered instances are not safe

| Object | What exploiters can do | Server must |
| --- | --- | --- |
| `ProximityPrompt` | Fire events while disabled; change distance/line-of-sight/`HoldDuration` locally. Only `Triggered` gets a distance check. | Re-check enabled state, distance from character, alive, cooldown. |
| `ClickDetector` | Fire from any distance even when disabled. No server checks at all. | Same as above. |
| `DragDetector` | Inherited click events unchecked; drag respects only `Enabled` and `PermissionPolicy`. | Validate drag results on the server. |
| `Touched` on client-owned parts | Fake or suppress touches. | Validate with server-side distance/overlap queries. |

If these objects sit in **unanchored** parts the client can own, an exploiter can pull the part to
themselves: anchor them, or `part:SetNetworkOwner(nil)` for server ownership.

## Network ownership and movement

Clients own their character's physics, so they can teleport, fly, noclip, speed hack, fling other
players (NaN/huge velocities), and suppress `Touched`. Options, strongest first:

1. **Server authority** (Workspace `AuthorityMode = Server`; fully released, opt-in): the
   server simulates movement with client prediction and rollback, eliminating movement exploits.
   See `roblox-physics`.
2. Server-side movement checks: compare horizontal (XZ) displacement per interval against max speed
   plus latency tolerance; exempt legitimate teleports (set a flag server-side when *you* move them);
   rubber-band to the last valid position instead of kicking.
3. Keep gameplay-critical unanchored parts server-owned: `part:SetNetworkOwner(nil)`.

## Combat validation (hit reports)

Client sends origin, direction/target part, and timestamp. Server checks:
- Origin is near the character's **server** position (tolerance scaled by `player:GetNetworkPing()`).
- Target is alive, an enemy, and within weapon range; claimed hit point is near the target's server position.
- A server raycast against **static** geometry finds no wall between origin and target.
- Fire rate, ammo, reload/sprint state tracked on the server.

## Economy, trading, purchases

- Currency, inventory, and prices exist only on the server. Clients request; the server checks balance
  and applies changes atomically.
- Trades: validate both sides fully, then commit both, then save both; on any failure revert everything.
  Beware "trade then leave before save" duplication: lock items during trades and save immediately after.
- Robux purchases: grant only in `MarketplaceService.ProcessReceipt` (developer products) or after a server
  ownership check (passes). Never trust `PromptProductPurchaseFinished` from the client. See `roblox-monetization`.

## Confidentiality

- Any `LocalScript`, client `Script`, or `ModuleScript` that replicates can be decompiled — even if
  disabled or never required. Don't mix server-only branches into shared modules.
- Anything replicated (models, UI, attributes) can be data-mined. Keep unreleased content in separate
  private universes, not hidden in production.
- Clients can teleport to **any place in the universe**: set **Access Control for Places → Secure within
  universe only** in Creator Dashboard, and verify eligibility on join in restricted places (default deny).
- Never put API keys in scripts or attributes; use the in-experience Secrets store (`HttpService:GetSecret`).

## Device trust (hardware attestation)

`Player.DeviceTrustLevel` (server-read) reports `Pending` → `Unknown` / `None` / `Standard` / `Full`. Supported
today on Android, Chromebook, and Meta Quest; web reports `None`; iOS, desktop, and consoles report `Unknown`
until supported (**`Unknown` ≠ untrusted**). Studio is always `Pending`. It describes the device, not the
player — it complements server validation, never replaces it.

- Prefer routing (ranked place for `Standard`/`Full`) or gating features (trading) over rejecting players;
  check the impact first in Creator Hub → Safety → Anti-cheat.
- Treat `Pending` as untrusted for sensitive features. Decide on the server; tell the client via a remote.
- To reject on join, assign the one-per-place callback in a server script:

```luau
--!strict
local IntegrityService = game:GetService("IntegrityService")

type Decision = { Action: Enum.PlayerDeviceTrustDecision, Message: string? }

IntegrityService.EvaluatePlayerDeviceTrust = function(player: Player, _measures): Decision
	if player.DeviceTrustLevel == Enum.PlayerDeviceTrustLevel.None then
		return { Action = Enum.PlayerDeviceTrustDecision.Reject, Message = "This game can't verify your device." }
	end
	return { Action = Enum.PlayerDeviceTrustDecision.Accept }
end
```

## Detection and consequences

Layer server-side heuristics on top of validation: fastest-possible completion time, rate of resource
gain, inhumanly regular action cadence, honeypot remotes no legit client fires. Accumulate a
suspicion score; act on multiple signals. Ladder: silent logging → quiet mitigation → restrict
features → kick/ban. Delay visible consequences so exploiters can't bisect your checks.

```luau
--!strict
local Players = game:GetService("Players")

local function banForExploiting(player: Player, evidence: string)
	local ok, err = pcall(function()
		Players:BanAsync({
			UserIds = { player.UserId },
			Duration = 7 * 24 * 60 * 60, -- seconds; -1 = permanent
			DisplayReason = "Exploiting detected.", -- shown to the user (max 400 chars, filtered)
			PrivateReason = evidence, -- visible to you only
			ExcludeAltAccounts = false, -- also ban detected alt accounts
			ApplyToUniverse = true,
		})
	end)
	if not ok then
		warn("BanAsync failed:", err)
		player:Kick("Exploiting detected.")
	end
end

return banForExploiting
```

Enable `Players.BanningEnabled` for the Ban API. Prefer reversible, time-limited bans (check
`Players:GetBanHistoryAsync` to escalate); version detection rules and monitor false-positive rates.
From January 29, 2027, **Ban Lists** (Creator Dashboard) let you ban across several of your games and share
lists with other creators.

Security review checklist and common vulnerable-code patterns: [references/checklist.md](#reference-references-checklist-md).

## Related skills

`roblox-networking`, `roblox-physics` (ownership, server authority), `roblox-data-stores`,
`roblox-monetization`, `roblox-code-review`.

---

<a id="reference-references-checklist-md"></a>

## Appendix: references/checklist.md

### Security review checklist

Run through this for any code that handles client input, currency, items, or player data.

## Remotes

- [ ] Every `OnServerEvent`/`OnServerInvoke` validates **every** argument's type with `typeof`.
- [ ] Numbers checked with `math.isfinite` before range checks (NaN/inf bypass comparisons).
- [ ] Strings length-capped and UTF-8 validated (`utf8.len(s) ~= nil`) before use or saving.
- [ ] Tables: expected shape only, size-capped, no trusting of nested fields; no reading "Instance-like" tables.
- [ ] Instances checked with `IsA` **and** `IsDescendantOf(trustedContainer)`.
- [ ] Per-player rate limit; per-player state cleared on `PlayerRemoving`.
- [ ] Handler checks context: alive, distance, cooldown, ownership, permissions, game phase.
- [ ] No handler grants rewards based on client-reported outcomes (damage dealt, score, kills, coins).
- [ ] No `RemoteFunction:InvokeClient` anywhere.
- [ ] Remotes that relay to other clients (`FireAllClients` on client request) validate and rate-limit,
      and clamp what other clients receive (effect positions near the sender, bounded sizes).
- [ ] No remote loads assets or requires modules by client-supplied IDs/paths.

## Physics and movement

- [ ] Gameplay-critical unanchored parts are server-owned (`SetNetworkOwner(nil)`) or anchored.
- [ ] Interactables (`ProximityPrompt`, `ClickDetector`) are not in client-ownable assemblies.
- [ ] Movement-sensitive rewards (races, obbies) validate checkpoints in order with plausible timing.
- [ ] Server authority considered for competitive games.

## Economy and data

- [ ] Prices, drop rates, stats defined only in server modules.
- [ ] Currency changes happen in one server module with invariant checks (never negative, capped).
- [ ] Trades are atomic (validate both → commit both → save both; revert on failure; lock during trade).
- [ ] Developer products granted only in `ProcessReceipt`, idempotently by `PurchaseId`.
- [ ] Session locking for player data (ProfileStore or equivalent) to prevent cross-server duplication.

## Confidentiality and access

- [ ] No server logic or secrets in `ReplicatedStorage`, `ReplicatedFirst`, `StarterPlayer`, `StarterGui`, `Workspace`.
- [ ] API keys stored as experience Secrets and read with `HttpService:GetSecret`.
- [ ] Restricted places: "Secure within universe only" access control + server-side eligibility check, default deny.
- [ ] Admin commands check `player.UserId` against a server-side list (or group role via
      `GroupService:GetRolesInGroupAsync`), never `player.Name`, never a client flag.

## Common vulnerable patterns

```luau nocheck
-- ❌ Client decides the outcome
Remote.OnServerEvent:Connect(function(player, amount)
	player.leaderstats.Coins.Value += amount
end)

-- ❌ NaN passes both checks
if typeof(amount) == "number" and amount > 0 and amount <= balance then end

-- ❌ Trusting a client-provided "item" table or ReplicatedStorage value object for the price
BuyItem.OnServerInvoke = function(player, item) return charge(player, item.Price.Value) end

-- ❌ Relay without validation: any client can make everyone's screen flash anywhere
Cast.OnServerEvent:Connect(function(player, position) Cast:FireAllClients(position) end)

-- ❌ Admin check by name or by client-sent flag
if player.Name == "Owner" or isAdminFlagFromClient then end
```

```luau
--!strict
-- ✅ Server owns the numbers; client only asks
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ITEMS: { [string]: { price: number } } = { Sword = { price = 100 } }
local balances: { [Player]: number } = {}

local buyItem = Instance.new("RemoteFunction")
buyItem.Name = "BuyItem"
buyItem.Parent = ReplicatedStorage

buyItem.OnServerInvoke = function(player: Player, itemId: unknown): boolean
	if typeof(itemId) ~= "string" then
		return false
	end
	local item = ITEMS[itemId]
	local balance = balances[player] or 0
	if not item or balance < item.price then
		return false
	end
	balances[player] = balance - item.price
	-- grant item in the server-side inventory here
	return true
end
```




# roblox-studio-mcp

> Source file: `sources/roblox/assistant-format/roblox-studio-mcp.md`


---
name: roblox-studio-mcp
description: Drive Roblox Studio from an AI agent via the built-in Studio MCP server - connecting Claude Code, Codex, Cursor, OpenCode, Gemini CLI; tools to explore the DataModel, read/edit scripts, run Luau in edit/server/client, playtest, read output, capture screenshots, simulate input, insert assets. Use when an agent should inspect, modify, or playtest an open Studio place, or to set up the connection.
enabled: true
---
# Working in Roblox Studio through MCP

Roblox Studio ships a **built-in MCP server** (stdio). With it, an agent can explore the open place,
edit scripts, run Luau in edit/server/client contexts, playtest, read the Output, capture the viewport,
and simulate player input. It is the fastest way to **verify** Roblox changes instead of guessing.

## Setup

1. Latest Studio → open **Assistant** → **…** → **Manage MCP Servers** → enable **Enable Studio as MCP server**.
2. Use **Quick connect** (Claude Code, Claude Desktop, Codex CLI, Cursor, Gemini CLI, VS Code, Antigravity)
   or configure the client manually:

| OS | Command |
| --- | --- |
| macOS | `/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP` |
| Windows | `cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat` |

```bash
# Claude Code
claude mcp add Roblox_Studio -- /Applications/RobloxStudio.app/Contents/MacOS/StudioMCP
claude mcp add Roblox_Studio -- cmd.exe /c "%LOCALAPPDATA%\Roblox\mcp.bat"   # Windows
```

```json
{ "mcpServers": { "Roblox_Studio": { "command": "/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP" } } }
```

Client-specific config (Codex `config.toml`, OpenCode `opencode.json`, Cursor/VS Code `mcp.json`):
[references/client-setup.md](#reference-references-client-setup-md). A green indicator in **Manage MCP Servers**
confirms the connection. Only connect clients you trust: they can read and modify your places.

## Tools

| Group | Tools |
| --- | --- |
| Session | `list_roblox_studios` (every call takes a `studio_id`), `get_studio_state` (play state, available DataModels) |
| Explore | `search_game_tree` (filter by path/class/keyword, depth), `inspect_instance` (properties, attributes, children), `script_search` (fuzzy by name), `script_grep` (text across scripts, ≤ 50 hits), `script_read` (dot path like `game.ServerScriptService.Main`, line ranges) |
| Edit | `multi_edit` (several edits to one script, creates it if missing; `datamodel_type = Edit`) |
| Run | `execute_luau` (`datamodel_type` = `Edit`, `Server`, or `Client`; returns the result or error) |
| Playtest | `start_stop_play`, `get_console_output`, `screen_capture` (screenshot, optional camera position/look-at, or video during play), `character_navigation`, `user_keyboard_input`, `user_mouse_input` |
| Save and report | `save_place` (Ctrl+S with a version-history note; never publishes), `submit_feedback` (reports MCP tool problems to Roblox; tell the user each time) |
| Assets | `search_asset` (Creator Store / inventory), `insert_asset`, `upload_image`, `store_image`, `generate_mesh`, `generate_material`, `generate_procedural_model` + `wait_job_finished` |
| Delegation | `subagent` (`explore` or `playtest` types for multi-step investigations) |
| Knowledge | `http_get` (Roblox docs, API reference, Cloud docs), `skill` (Roblox-authored skills: debugging, device simulation, docs search, profiling, scene analysis, unit tests, `rbx-open-cloud-usage`, `rbx-permissions`, `rbx-import-asset`) |
| Open Cloud | `open_cloud_invoke` (any Open Cloud API, no API key; limited to the game's MCP permissions) |

**MCP Permissions** (Assistant → … → Settings → MCP Permissions, or the MCP status in Studio's bottom-right)
are per user and per game: Open Cloud scopes, upload folders, data/memory store access from `execute_luau`,
and the HTTP domain allow list. Only the user can turn them on; ask before anything touching money, players,
secrets, or publishing, and never work around one that is off. Data store calls also need **Enable Studio
Access to API Services**. Unsaved places can't get an HTTP allow list yet: save to Roblox first.

## The working loop

1. **Orient**: `list_roblox_studios` → pick `studio_id`; `get_studio_state`. Map the project with
   `search_game_tree` (depth-limited: services first), then `script_grep`/`script_search` for the feature.
2. **Read before writing**: `script_read` every script you'll touch and its requirers. Check for a
   Rojo/Script Sync setup (see below) before editing in Studio.
3. **Edit** with `multi_edit` (exact, minimal edits; keep existing style). Create instances/attributes/
   tags with `execute_luau` in `Edit` context — changes made this way are **real edits to the place**.
4. **Verify statically**: re-read the script; for pure modules, `execute_luau` a quick check
   (`require` the module in `Edit` and call functions).
5. **Playtest**: `start_stop_play` (start) → wait → `get_console_output` for errors → drive the scenario
   with `character_navigation` / input tools → `execute_luau` in `Server`/`Client` to assert state →
   `screen_capture` for visual checks (screenshots by default; record video only for motion, flicker, or
   timing) → `start_stop_play` (stop). Always stop play when done.
6. **Save** with `save_place` and a short note when the user asks or the requested change is done (a place
   that was never saved needs one manual save first).
7. **Report** what changed and what was verified (and what wasn't).

```luau
-- Example execute_luau (Server context during play): assert game state instead of eyeballing.
local Players = game:GetService("Players")
local results = {}
for _, player in Players:GetPlayers() do
	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	table.insert(results, `{player.Name}: {if coins and coins:IsA("IntValue") then coins.Value else "missing"}`)
end
return table.concat(results, "\n")
```

## Rules of thumb

- `execute_luau` in `Edit` mutates the place: prefer read-only queries while exploring, and batch
  intentional changes into one clear script. Use `ChangeHistoryService` recording (`TryBeginRecording`/
  `FinishRecording`) so the user can undo your edit as one step.
- Changes made during play (Server/Client contexts) are discarded when play stops — edit in `Edit`.
- **Rojo projects**: the file system is the source of truth — edit files on disk, let Rojo sync, and use
  MCP to playtest/inspect. Editing synced scripts via `multi_edit` gets overwritten. **Script Sync**
  projects sync both ways, so either side works, but don't edit the same script in both at once.
- Keep `search_game_tree` queries narrow (path + depth); large places produce huge outputs.
- Multiple Studio windows: always pass the right `studio_id`; tell the user which place you touched.
- Inserted assets from the Creator Store can contain scripts: inspect them (`search_game_tree` +
  `script_read`) before keeping them; remove unexpected scripts (backdoors are common in free models).
- Don't claim success without evidence: cite console output, assertion results, or screenshots.

## Roblox-authored skills and conversions

Studio exposes Roblox-authored skills through the `skill` tool (e.g. `rbx-debug`, `rbx-perf-profiling`,
`rbx-scene-analysis`, `rbx-unit-test`, `rbx-docs-search`, `rbx-device-simulator-lua`). Roblox also
publishes an official **streaming conversion** skill (`/rbx-convert-to-streaming`, downloadable from the
"Techniques and conversion" streaming docs) that runs through this MCP server; back up the place first.

## Related skills

`roblox-testing` (test runners), `roblox-performance` (profiling), `roblox-tooling` (Rojo/Script Sync),
`roblox-architecture` (where things belong), `roblox-code-review`.

---

<a id="reference-references-client-setup-md"></a>

## Appendix: references/client-setup.md

### Connecting MCP clients to Roblox Studio

Server command:
- macOS: `/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP`
- Windows: `cmd.exe` with args `/c %LOCALAPPDATA%\Roblox\mcp.bat`

Enable it first in Studio: **Assistant → … → Manage MCP Servers → Enable Studio as MCP server**.
Client config formats change over time; if one below doesn't load, check that client's MCP docs.

## Claude Code

```bash
claude mcp add Roblox_Studio -- /Applications/RobloxStudio.app/Contents/MacOS/StudioMCP
# Windows (PowerShell/cmd):
claude mcp add Roblox_Studio -- cmd.exe /c "%LOCALAPPDATA%\Roblox\mcp.bat"
```

Or project-scoped `.mcp.json` at the repo root:

```json
{
  "mcpServers": {
    "Roblox_Studio": {
      "command": "/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP"
    }
  }
}
```

## Claude Desktop / Cursor / VS Code (mcp.json-style)

```json
{
  "mcpServers": {
    "Roblox_Studio": {
      "command": "cmd.exe",
      "args": ["/c", "%LOCALAPPDATA%\\Roblox\\mcp.bat"]
    }
  }
}
```

(VS Code's `.vscode/mcp.json` uses a top-level `"servers"` key instead of `"mcpServers"`.)

## OpenAI Codex CLI (`~/.codex/config.toml`)

```toml
[mcp_servers.roblox_studio]
command = "/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP"
```

## OpenCode (`opencode.json`)

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "roblox_studio": {
      "type": "local",
      "command": ["/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP"],
      "enabled": true
    }
  }
}
```

## Gemini CLI (`~/.gemini/settings.json`)

```json
{
  "mcpServers": {
    "Roblox_Studio": { "command": "/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP" }
  }
}
```

## Troubleshooting

- Restart both Studio and the client after changing config.
- Verify the binary path exists (Studio updates can move it; re-copy from **Manage MCP Servers**).
- JSON syntax errors (missing commas) silently prevent loading.
- Remote/cloud agents (running on another machine or in a container) can't reach a local Studio over
  stdio; run the agent on the machine where Studio runs.
- Older setups used the standalone open-source `Roblox/studio-rust-mcp-server` + plugin; the built-in
  server supersedes it.




# roblox-teleport-matchmaking

> Source file: `sources/roblox/assistant-format/roblox-teleport-matchmaking.md`


---
name: roblox-teleport-matchmaking
description: Multi-place and multi-server games - universes and places, TeleportAsync with TeleportOptions (ReservedServerId, VipServerId, specific servers, teleport data), retrying failed teleports, secure access control, lobby-to-match flows, parties and queues, Roblox matchmaking with custom signals, server type detection, data handoff. Use when adding lobbies, match servers, dungeons, parties, server browsers, or customizing server selection.
enabled: true
---
# Teleports, places, and matchmaking

## Structure

- A **universe** (experience) contains a start place plus sub-places. All places share DataStores,
  MemoryStores, MessagingService, developer products, and passes.
- Typical layouts: Lobby (start place) → Match place (reserved servers) → back to Lobby; or a hub with
  separate world places. Keep shared code in packages or a shared Rojo tree.
- **Access Control for Places** (Creator Dashboard): `Fully open`, `Limited to same universe`, or
  **`Secure within universe only`** (only server-initiated teleports into non-start places — recommended
  for progression gates and test places). Clients can otherwise teleport themselves anywhere in the universe.

## Teleporting (server)

```luau
--!strict
local TeleportService = game:GetService("TeleportService")

local ATTEMPTS = 5
local RETRY_DELAY = 1
local FLOOD_DELAY = 15

local function safeTeleport(placeId: number, players: { Player }, options: TeleportOptions?): (boolean, any)
	local ok: boolean, result: any = false, nil
	for _ = 1, ATTEMPTS do
		ok, result = pcall(function()
			return TeleportService:TeleportAsync(placeId, players, options)
		end)
		if ok then
			break
		end
		task.wait(RETRY_DELAY)
	end
	if not ok then
		warn("Teleport failed:", result)
	end
	return ok, result
end

-- A teleport can still fail after TeleportAsync succeeds: retry transient failures.
TeleportService.TeleportInitFailed:Connect(function(player, teleportResult, errorMessage, placeId, options)
	if teleportResult == Enum.TeleportResult.Flooded then
		task.wait(FLOOD_DELAY)
	elseif teleportResult == Enum.TeleportResult.Failure then
		task.wait(RETRY_DELAY)
	else
		warn(`Invalid teleport [{teleportResult.Name}]: {errorMessage}`)
		return
	end
	safeTeleport(placeId, { player }, options)
end)

return safeTeleport
```

`TeleportOptions` (set **at most one** of `ReservedServerId`, `VipServerId`, `ServerInstanceId`, or it errors):
- `ReservedServerId = HttpService:GenerateGUID(false)` → a **reserved server** (private, developer-created)
  — ideal for matches, dungeons, and parties. The first teleport with a new GUID creates the server; reusing
  the same GUID (store it in a DataStore/MemoryStore) sends more players to it. Generate GUIDs on the server.
  On arrival, `game.PrivateServerId` equals that GUID.
- `VipServerId = id` → a player's **VIP server** (its `game.PrivateServerId`), usable with any place in the
  experience. Carry the id in teleport data to keep a VIP group private across places (VIP → match → VIP);
  handle `TeleportInitFailed` (server closed, full, or player not allowed).
- `ServerInstanceId = jobId` → a specific public server (e.g. "join friend's server"). Find friends with
  `LocalPlayer:GetFriendsInUniverseAsync()` (client, `LocalPlayer` only) → `{ User, PlaceId, GameId }`, where
  `GameId` is the JobId string; `Player:GetFriendsInServerAsync()` returns friends' `Player`s in this server.
  `pcall` both; hidden online status means they're omitted.
- `SetTeleportData(table)` → non-secure data readable on arrival with `player:GetJoinData().TeleportData`
  (server) or `TeleportService:GetLocalPlayerTeleportData()` (client). **Clients can tamper with it**:
  never trust it for currency, items, or permissions — use DataStores/MemoryStores keyed by user ID
  or by the reserved server's `PrivateServerId`.

Deprecated: `Teleport`, `TeleportToPlaceInstance`, `TeleportToPrivateServer`, `TeleportPartyAsync`,
`TeleportToSpawnByName` → `TeleportAsync` + `TeleportOptions`. `ReserveServer`/`ReserveServerAsync`,
`ShouldReserveServer`, and `ReservedServerAccessCode` → `ReservedServerId` (old access codes still work).

```luau
--!strict
local HttpService = game:GetService("HttpService")
local TeleportService = game:GetService("TeleportService")

-- New reserved match server; returns its id so more players can be sent later.
local function teleportToNewMatch(placeId: number, players: { Player }): string
	local serverId = HttpService:GenerateGUID(false)
	local options = Instance.new("TeleportOptions")
	options.ReservedServerId = serverId
	TeleportService:TeleportAsync(placeId, players, options)
	return serverId
end

return teleportToNewMatch
```

## Data handoff between places

1. Save the player's data **before** teleporting (ProfileStore: end the session / wait for save).
2. The destination loads with session locking (ProfileStore retries while the old server releases).
3. For match parameters (mode, map, team assignments), write a MemoryStore/DataStore entry keyed by
   the reserved server's id (the `ReservedServerId` GUID) before teleporting; the match server reads
   `game.PrivateServerId` on start and loads its config.
4. On arrival, `TeleportService:SetTeleportGui(gui)` (client, before teleport) keeps a loading screen
   up across the transition; use `ReplicatedFirst` loading screens on arrival.

## Testing teleports in Studio

`TeleportAsync` works in Studio **Test** and **Team Test** without publishing, for every supported teleport
type and with no code changes. Studio tools (server view, Device Simulator, debugger) and MCP playtest
automation carry over across the teleport. Its players parameter is typed `{Player}` under `--!strict`.

## Detecting server type

| Server | `game.PrivateServerId` | `game.PrivateServerOwnerId` |
| --- | --- | --- |
| Public | `""` | `0` |
| Reserved (`ReservedServerId`) | non-empty (the GUID) | `0` |
| Private (VIP) server | non-empty | owner's user id |

`game.ServerRegion` is the IATA code of the hosting datacenter (e.g. `"IAD"`, `"SYD"`) for region-aware
matchmaking and analytics.

## Lobby → match flow

1. Players queue in the lobby (party leader invites; party members stored server-side).
2. Queue in a **MemoryStoreQueue** / sorted map by mode and rating (see `roblox-data-stores`), or use
   Roblox matchmaking to fill public servers.
3. When a match forms: generate a GUID, write match config to MemoryStore keyed by it, then `TeleportAsync`
   all players with `ReservedServerId = guid` (the match server reads its config via `game.PrivateServerId`).
4. Match server: waits for expected players (timeout), runs the round, saves results, teleports everyone
   back to the lobby place (a public server, or the party's lobby via `ServerInstanceId`).

## Roblox matchmaking (which server a joining player gets)

Default matchmaking scores eligible public servers by signals (friends, latency, language, age group,
occupancy...) and picks the highest weighted sum. You can customize it per place in Creator Hub:
- Adjust weights of Roblox signals, or add **custom signals** based on **custom attributes**:
  - Player attributes: values stored in a **DataStore** (e.g. `PlayerElo`), configured in the matchmaking settings.
  - Server attributes: set at runtime with `MatchmakingService:SetServerAttribute(name, value)` (e.g.
    `GameMode`, `ServerLevel`); `InitializeServerAttributesForStudio` for testing.
- Preview scores against mock servers before applying, then apply the configuration to places.
Use it for skill-based public servers; use reserved servers when you need exact team composition.

## Server lifecycle

- `game:BindToClose` for shutdown saves; `game.JobId` identifies the server; soft shutdowns after updates
  (Open Cloud `:restartServers` or "Restart servers for updates") teleport players to fresh servers.
- Server browsers: each server heartbeats `{ jobId, players, mode }` into a MemoryStore sorted map
  (TTL) — see `roblox-data-stores`.

## Related skills

`roblox-data-stores` (session locking, MemoryStore queues), `roblox-security` (access control),
`roblox-game-systems` (round loops), `roblox-open-cloud` (server restarts).




# roblox-testing

> Source file: `sources/roblox/assistant-format/roblox-testing.md`


---
name: roblox-testing
description: Testing Roblox code - testable modules with dependency injection, Jest Lua (runCLI, .spec files), legacy TestEZ, running tests in Studio, via Studio MCP, run-in-roblox, or CI with Open Cloud Luau Execution, Lune for pure Luau, multi-client playtests, QA checklist. Use when adding tests, setting up a test runner or CI, or verifying a gameplay change works.
enabled: true
---
# Testing Roblox games

## Make code testable first

- Keep game rules in **pure ModuleScripts** (inputs → outputs, no services, no yields): damage formulas,
  inventory operations, shop pricing, state machines, serialization, validation. These are trivially testable.
- Services take their dependencies as parameters (**dependency injection**) so tests can pass fakes
  instead of real DataStores, remotes, or `Players`.

```luau
--!strict
-- ReplicatedStorage/Shared/Inventory.luau — pure logic, no Roblox services.
export type Inventory = { [string]: number }

local Inventory = {}

function Inventory.add(inventory: Inventory, itemId: string, amount: number, maxStack: number): (boolean, string?)
	if amount <= 0 or amount ~= math.floor(amount) then
		return false, "invalid amount"
	end
	local current = inventory[itemId] or 0
	if current + amount > maxStack then
		return false, "stack full"
	end
	inventory[itemId] = current + amount
	return true, nil
end

return Inventory
```

```luau
--!strict
-- A service that receives its data store, so tests can inject an in-memory fake.
type Store = {
	GetAsync: (self: Store, key: string) -> any,
	SetAsync: (self: Store, key: string, value: any) -> (),
}

local function newCurrencyService(store: Store)
	local service = {}
	function service.award(userId: number, amount: number): number
		local key = `User_{userId}`
		local balance = (store:GetAsync(key) or 0) + amount
		store:SetAsync(key, balance)
		return balance
	end
	return service
end

-- In tests: a fake store backed by a table.
local fakeData: { [string]: any } = {}
local fakeStore: Store = {
	GetAsync = function(_self, key)
		return fakeData[key]
	end,
	SetAsync = function(_self, key, value)
		fakeData[key] = value
	end,
}
print(newCurrencyService(fakeStore).award(1, 50))

return newCurrencyService
```

## Jest Lua (recommended framework)

Port of Jest (`describe`/`it`/`expect`, mocks, snapshots). TestEZ is legacy; Jest Lua 3 includes a
migration guide.

```toml
# wally.toml
[dev-dependencies]
Jest = "jsdotlua/jest@3.10.0"
JestGlobals = "jsdotlua/jest-globals@3.10.0"
```

```luau
-- src/shared/Inventory.spec.luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local JestGlobals = require(ReplicatedStorage.DevPackages.JestGlobals)
local Inventory = require(ReplicatedStorage.Shared.Inventory)

local describe, it, expect = JestGlobals.describe, JestGlobals.it, JestGlobals.expect

describe("Inventory.add", function()
	it("stacks items up to the limit", function()
		local inventory = {}
		expect(Inventory.add(inventory, "Apple", 3, 5)).toBe(true)
		expect(inventory.Apple).toBe(3)
		local ok, reason = Inventory.add(inventory, "Apple", 3, 5)
		expect(ok).toBe(false)
		expect(reason).toBe("stack full")
	end)

	it("rejects fractional amounts", function()
		expect(Inventory.add({}, "Apple", 0.5, 5)).toBe(false)
	end)
end)
```

- Put a `jest.config.luau` (`return { testMatch = { "**/*.spec" } }`) in each test root.
- Runner script (Studio command bar, a test place Script, or cloud task):
  `require(ReplicatedStorage.DevPackages.Jest).runCLI(root, { ci = true }, { root }):awaitStatus()` →
  inspect `result.results.numFailedTests`.
- Jest Lua 3 needs the fast flag `FFlagEnableLoadModule = true` in Studio's `ClientAppSettings.json`
  when run locally.
- Map `DevPackages` into the DataModel only for test builds (separate Rojo project, e.g. `test.project.json`).

## Where tests run

| Runner | Use |
| --- | --- |
| Studio (command bar / test Script) | Local development. |
| Studio MCP (`execute_luau`, `start_stop_play`, `get_console_output`) | Agents running tests and playtests against the open place — see `roblox-studio-mcp`. |
| `run-in-roblox` | CLI that opens Studio, runs a script, pipes output (needs Studio installed; local/Windows/mac CI runners). |
| **Open Cloud Luau Execution** | Headless CI: runs a script in a real Roblox server for a published place version. |
| Lune | Pure-Luau modules with no Roblox API dependencies (fast, runs anywhere). |

Open Cloud Luau Execution flow (details and a script: [references/cloud-test-runner.md](#reference-references-cloud-test-runner-md)):
1. Build the test place (`rojo build test.project.json -o test.rbxl`) and upload it as a **Saved** version
   of a dedicated test place.
2. `POST /cloud/v2/universes/{u}/places/{p}/versions/{v}/luau-execution-session-tasks` with `{ "script": ... }`
   (API key scope `universe.place.luau-execution-session:write`; rate limit ≈ 5 tasks/min per key owner).
3. Poll the task `path` until `state` is `COMPLETE`/`FAILED`; read `output.results` and `.../logs`.

## Playtesting in Studio

- **Test** tab: Play (you + server), Run (server only, no character), **Clients and Servers** with 2+
  players to test replication, trading, and PvP. Most multiplayer bugs only appear with ≥ 2 clients.
- **Device Simulator** toolbar (Test → Device Simulator, top of the viewport): switch phone/tablet/console
  mid-playtest, with touch-control hints; its **Network Simulator** applies 3G/4G/Wi-Fi/wired or custom
  inbound/outbound latency, jitter, and packet loss to test lag compensation and loading/retry UX.
  Controller Emulator for gamepad input.
- Streaming: test with `StreamingTargetRadius = 64`.
- Teleports work in Test/Team Test without publishing (`roblox-teleport-matchmaking`).
- Team Test shows collaborators' client output in the Output window; read it with `LogService:GetLogHistoryAsync`.
- DataStores in Studio: enable API access and use a separate test universe or data store names.

## QA checklist before shipping a feature

- [ ] Works for a player who joins **after** the feature started (late joiners), and after respawn.
- [ ] Works with 2+ clients; server state is authoritative; UI updates on all clients.
- [ ] Player leaving mid-action (trade, purchase, round) leaves no broken state or leaked tables.
- [ ] Remotes rejected when spammed or sent malformed arguments.
- [ ] Data saves and reloads (rejoin), including teleports between places.
- [ ] Mobile, gamepad, and keyboard all work; UI readable on a phone.
- [ ] No errors/warnings in Output (server and client).

## Related skills

`roblox-tooling` (CI, Rojo), `roblox-studio-mcp` (agent-driven playtests), `roblox-open-cloud`,
`roblox-code-review`.

---

<a id="reference-references-cloud-test-runner-md"></a>

## Appendix: references/cloud-test-runner.md

### Running tests in the cloud with Open Cloud Luau Execution

Runs a Luau script inside a real Roblox server for a specific place version. Good for CI of code that
needs the engine (instances, services, physics). Not available: players/characters, and DataStores
behave like a live server of that universe (use a dedicated test universe).

## One-time setup

1. Create a **test universe** with a test place (never run tests against production data).
2. Creator Dashboard → Open Cloud → API Keys: create a key with
   `universe.place.luau-execution-session:write` for the test universe (plus `universe-places` write
   to upload versions). Store it as a CI secret.

## Test script executed by the task

```luau
--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Jest = require(ReplicatedStorage.DevPackages.Jest) :: any
local root = ReplicatedStorage.Shared

local status, result = Jest.runCLI(root, { ci = true, verbose = true }, { root }):awaitStatus()
if status ~= "Resolved" then
	error(`Jest failed to run: {result}`)
end
local failed = result.results.numFailedTests + result.results.numFailedTestSuites
if failed > 0 then
	error(`{failed} failing tests/suites`) -- makes the task FAILED
end
return result.results.numPassedTests
```

## Driver (bash + curl + jq)

```bash
#!/usr/bin/env bash
set -euo pipefail
: "${ROBLOX_API_KEY:?}" "${UNIVERSE_ID:?}" "${PLACE_ID:?}"
API=https://apis.roblox.com

# 1. Upload the built test place as a new saved version.
VERSION=$(curl -sf -X POST \
  "$API/universes/v1/$UNIVERSE_ID/places/$PLACE_ID/versions?versionType=Saved" \
  -H "x-api-key: $ROBLOX_API_KEY" -H "Content-Type: application/octet-stream" \
  --data-binary @test.rbxl | jq -r .versionNumber)

# 2. Start the task.
TASK=$(jq -n --rawfile script scripts/run-tests.luau '{script: $script, timeout: "300s"}' |
  curl -sf -X POST \
    "$API/cloud/v2/universes/$UNIVERSE_ID/places/$PLACE_ID/versions/$VERSION/luau-execution-session-tasks" \
    -H "x-api-key: $ROBLOX_API_KEY" -H "Content-Type: application/json" --data @- | jq -r .path)

# 3. Poll until done.
while true; do
  RESPONSE=$(curl -sf "$API/cloud/v2/$TASK" -H "x-api-key: $ROBLOX_API_KEY")
  STATE=$(echo "$RESPONSE" | jq -r .state)
  case "$STATE" in
    COMPLETE) echo "$RESPONSE" | jq .output; break ;;
    FAILED|CANCELLED) echo "$RESPONSE" | jq .error; FAILED=1; break ;;
    *) sleep 5 ;;
  esac
done

# 4. Print the script's log output.
curl -sf "$API/cloud/v2/$TASK/logs" -H "x-api-key: $ROBLOX_API_KEY" | jq -r '.luauExecutionSessionTaskLogs[]?.messages[]?'
exit "${FAILED:-0}"
```

- Tasks default to a 5-minute timeout; the rate limit is about 5 task creations per minute per API key owner.
- Check the Open Cloud reference for the current response field names if `jq` paths return null.




# roblox-text-chat

> Source file: `sources/roblox/assistant-format/roblox-text-chat.md`


---
name: roblox-text-chat
description: Chat and text safety - TextChatService (channels, SendAsync, ShouldDeliverCallback, OnIncomingMessage, commands, bubbles, custom UI, platform-integrated chat and TextChannelWindow migration due May 2027), mandatory TextService filtering of any player-authored text, rate limits, privacy checks, PolicyService restrictions, legacy Chat migration. Use when adding chat features or commands, or any feature that shows one player's text to others (names, signs, notes).
enabled: true
---
# Chat and text safety

## Non-negotiable rules (Roblox Community Standards)

1. Player-to-player conversation must go through **TextChatService** `TextChannel`s (handles filtering,
   privacy/parental settings, and abuse reporting). The legacy `Chat` service/`ChatService` Lua modules
   are gone — `TextChatService` is the only chat system.
2. **Any text authored by one player and shown to another** (pet names, signs, guild names, trade notes,
   custom UI) must be filtered with `TextService:FilterStringAsync` on the server before display — and
   re-filtered when loaded from a DataStore later.
3. Editable text others can see (signs, bulletin boards) needs a rate limit of at least 1 minute (one
   submission per player per 60 seconds). Enforced from December 3, 2026: filtering APIs used for
   back-and-forth player chat outside `TextChannel`s get temporary limits.
4. Respect privacy settings with `CanUserChatAsync`/`CanUsersChatAsync`/`CanUsersDirectChatAsync` and mark
   direct-message channels with `TextChannel:SetDirectChatRequester()`.

Not chat (no filtering needed): your own UI text, game status messages, admin announcements you write.

## Filtering player-authored text

```luau
--!strict
local TextService = game:GetService("TextService")

-- Broadcast (e.g. a sign everyone sees). Returns nil if filtering failed: then show nothing.
local function filterForEveryone(text: string, fromUserId: number): string?
	local ok, result = pcall(function()
		local filterResult = TextService:FilterStringAsync(text, fromUserId, Enum.TextFilterContext.PublicChat)
		return filterResult:GetNonChatStringForBroadcastAsync()
	end)
	return if ok then result else nil
end

-- Per-recipient (respects each viewer's age/settings; e.g. a private note).
local function filterForUser(text: string, fromUserId: number, toUserId: number): string?
	local ok, result = pcall(function()
		local filterResult = TextService:FilterStringAsync(text, fromUserId, Enum.TextFilterContext.PrivateChat)
		return filterResult:GetNonChatStringForUserAsync(toUserId)
	end)
	return if ok then result else nil
end

return { forEveryone = filterForEveryone, forUser = filterForUser }
```

- Filter on the **server**, after the player submits (not per keystroke); rate-limit and length-cap first.
- On failure, **fail closed** (show nothing / a placeholder), never the raw text.
- Store the raw text if you must, but always filter at display time (filters and viewer settings change).
- Numbers-only or short strings can still be filtered (hashtags `###`); design UI for that.

## TextChatService essentials

- Defaults: `CreateDefaultTextChannels` creates `RBXGeneral` and `RBXSystem`; `CreateDefaultCommands`
  adds built-ins (`/whisper`, `/team`, `/mute`, ...). Configure look via `ChatWindowConfiguration`,
  `ChatInputBarConfiguration`, `BubbleChatConfiguration` (or disable and build your own UI with
  `TextChannel:SendAsync` and `TextChatService.MessageReceived`).
- Flow: client `TextChannel:SendAsync(text)` → server `TextChannel.ShouldDeliverCallback(message, textSource)`
  per recipient → filtering → clients' `OnIncomingMessage` callbacks → display.
- Callbacks must **not yield**. `ShouldDeliverCallback` is server-only; `TextChatService.OnIncomingMessage`
  and `TextChannel.OnIncomingMessage` are client-only (formatting).
- System messages: `channel:DisplaySystemMessage(text)` on the client (local only).
- Custom channels (team, party, proximity): create `TextChannel`s under `TextChatService` on the server,
  `channel:AddUserAsync(userId)` to add members; check the returned `TextSource`'s `CanSend`.

```luau
--!strict
-- Client: chat tags and colors via OnIncomingMessage (formatting only; never yields).
local Players = game:GetService("Players")
local TextChatService = game:GetService("TextChatService")

TextChatService.OnIncomingMessage = function(message: TextChatMessage)
	local properties = Instance.new("TextChatMessageProperties")
	local source = message.TextSource
	if source then
		local player = Players:GetPlayerByUserId(source.UserId)
		if player and player:GetAttribute("VIP") then
			properties.PrefixText = `<font color="#F5CD30">[VIP]</font> {message.PrefixText}`
		end
	end
	return properties
end
```

```luau
--!strict
-- Server: a /spawn command, restricted to admins.
local Players = game:GetService("Players")
local TextChatService = game:GetService("TextChatService")

local ADMINS: { [number]: boolean } = { [123456] = true }

local command = Instance.new("TextChatCommand")
command.Name = "SpawnCommand"
command.PrimaryAlias = "/spawn"
command.Parent = TextChatService

command.Triggered:Connect(function(source: TextSource, unfilteredText: string)
	if not ADMINS[source.UserId] then
		return
	end
	local player = Players:GetPlayerByUserId(source.UserId)
	print(`{player and player.Name} ran: {unfilteredText}`)
end)
```

## Platform-integrated chat (required May 2027)

Roblox is making chat native. Opt in to test now: select `TextChatService` in Studio and set
`PlatformIntegratedChat = Enabled` (Studio only, not scriptable). When enabled:
- Roblox renders all chat, in the default window or `TextChannelWindow`s you place in UI (one per
  `TextChannel` via `Target`; works in `SurfaceGui`s). Custom chat UIs can no longer render messages.
- Message text is hidden from code: `TextChatMessage.Text`/`Translation`/`PrefixText`, `OnIncomingMessage`,
  `Player.Chatted`, and `TextChannel:SendAsync` stop working (return `""` + warning). No chat logging.
- Commands must be `TextChatCommand`s; preset phrases → Quick Words; chat tags/prefixes → role badges
  (planned Feb 2027 — don't opt in yet if you rely on prefixes). `DisplaySystemMessage` and
  `BubbleChatConfiguration`/`OnBubbleAdded` styling still work.
- **New code**: build on `TextChatCommand`, `TextChannelWindow`, and system messages; avoid reading message
  text. The `OnIncomingMessage` tag example above only works until migration.

More: proximity chat, team channels, custom UI, and migrating from legacy chat:
[references/chat-recipes.md](#reference-references-chat-recipes-md).

**Quick Words** (preset safe phrases for all ages, for coordinating where free chat is limited): add game-specific
ones in Creator Hub → game → Configure → Chat → Quick Words — up to 3 categories of 3–10 phrases, in English
(auto-translated), reviewed before going live. They replace the default categories; General stays.

## PolicyService (per-user restrictions)

`PolicyService:GetPolicyInfoForPlayerAsync(player)` (server, `pcall`) returns flags such as
`ArePaidRandomItemsRestricted`, `IsPaidItemTradingAllowed`, `AreAdsAllowed`, `AllowedExternalLinkReferences`,
`IsSubjectToChinaPolicies`, `IsContentSharingAllowed`. Gate loot boxes, trading, ads, and links to
social media (only show platforms listed in `AllowedExternalLinkReferences`) per player.

## Related skills

`roblox-security` (rate limits, validation), `roblox-ui` (text input UI), `roblox-monetization`
(paid random items), `roblox-data-stores` (storing user text).

---

<a id="reference-references-chat-recipes-md"></a>

## Appendix: references/chat-recipes.md

### Chat recipes

## Proximity chat (server)

```luau
--!strict
local Players = game:GetService("Players")
local TextChatService = game:GetService("TextChatService")

local RANGE = 50
local channels = TextChatService:WaitForChild("TextChannels")
local general = channels:WaitForChild("RBXGeneral") :: TextChannel

local function positionOf(userId: number): Vector3?
	local player = Players:GetPlayerByUserId(userId)
	local character = player and player.Character
	return character and character:GetPivot().Position
end

general.ShouldDeliverCallback = function(message: TextChatMessage, target: TextSource): boolean
	local source = message.TextSource
	if not source or source.UserId == target.UserId then
		return true -- always show senders their own message
	end
	local from, to = positionOf(source.UserId), positionOf(target.UserId)
	return from ~= nil and to ~= nil and (from - to).Magnitude <= RANGE
end
```

## Team or party channel (server)

```luau
--!strict
local TextChatService = game:GetService("TextChatService")

local function createPartyChannel(partyId: string, members: { Player }): TextChannel
	local channel = Instance.new("TextChannel")
	channel.Name = `Party_{partyId}`
	channel.Parent = TextChatService:WaitForChild("TextChannels")
	for _, member in members do
		local ok, source = pcall(function()
			return channel:AddUserAsync(member.UserId)
		end)
		if not ok or not source then
			warn(`could not add {member.Name}`)
		end
	end
	return channel -- clients send with channel:SendAsync(text); Destroy() when the party ends
end

return createPartyChannel
```

Teams: the built-in `/team` command and team channels exist when `CreateDefaultCommands`/
`CreateDefaultTextChannels` are on and `Teams` are set up.

## Rate-limited bulletin board (server)

```luau
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")

local COOLDOWN = 60 -- at least 1 minute for player-editable public text
local MAX_LENGTH = 140

local postNote = Instance.new("RemoteEvent")
postNote.Name = "PostNote"
postNote.Parent = ReplicatedStorage

local lastPost: { [Player]: number } = {}

postNote.OnServerEvent:Connect(function(player, text: unknown)
	if typeof(text) ~= "string" or #text == 0 or #text > MAX_LENGTH or utf8.len(text) == nil then
		return
	end
	local now = os.clock()
	if lastPost[player] and now - lastPost[player] < COOLDOWN then
		return
	end
	lastPost[player] = now
	local ok, filtered = pcall(function()
		return TextService:FilterStringAsync(text, player.UserId):GetNonChatStringForBroadcastAsync()
	end)
	if ok then
		postNote:FireAllClients(player.UserId, filtered)
	end
end)

Players.PlayerRemoving:Connect(function(player)
	lastPost[player] = nil
end)
```

## Custom chat UI

Set `ChatWindowConfiguration.Enabled = false` and `ChatInputBarConfiguration.Enabled = false`, then:
- Send: `(TextChatService.TextChannels.RBXGeneral :: TextChannel):SendAsync(textBox.Text)`.
- Receive: `TextChatService.MessageReceived:Connect(function(message) ... end)`; render
  `message.PrefixText` and `message.Text` (already filtered). Use `message.MessageId` to replace the
  sender's local pending message when the server-processed version arrives.
- Keep bubble chat via `BubbleChatConfiguration` or `TextChatService.OnBubbleAdded`.

## Migrating from legacy Chat

| Legacy | TextChatService |
| --- | --- |
| `Chat:Chat(part, text)` bubbles | `TextChatService:DisplayBubble(part, text)` (client) |
| ChatService speakers/channels | `TextChannel` + `AddUserAsync`; permissions via `TextSource.CanSend` |
| Extra data (tags, colors) on speakers | `OnIncomingMessage` returning `TextChatMessageProperties` (`PrefixText`, `Text`) with rich text |
| `Chat:FilterStringAsync` | `TextService:FilterStringAsync` |
| Custom commands via message hooks | `TextChatCommand` instances (`PrimaryAlias`, `SecondaryAlias`, `Triggered`) |




# roblox-tooling

> Source file: `sources/roblox/assistant-format/roblox-tooling.md`


---
name: roblox-tooling
description: Professional Roblox toolchain - Studio Script Sync vs Rojo, Rokit, Wally/pesde packages, luau-lsp with sourcemaps, StyLua, selene, darklua, Lune, roblox-ts, .luaurc, git, GitHub Actions CI and Open Cloud publishing. Use when creating a Roblox repo, configuring VS Code/Cursor, adding packages, fixing sourcemap/require typing, or automating builds and deploys.
enabled: true
---
# Roblox tooling

## Pick a sync model

| Need | Use |
| --- | --- |
| Edit scripts in an external editor / git for code only; keep Studio as source of truth; Team Create | **Studio Script Sync** (built in: right-click a folder → **Sync to…**) |
| Whole project as files, file system is the source of truth, CI builds, packages | **Rojo** (`rojo serve` + Studio plugin) |

Script Sync syncs only `Script`/`LocalScript`/`ModuleScript`/`Folder` (≤ 10,000 scripts per synced
root, ≤ 128 roots); don't sync scripts that carry attributes/tags (they're not written to disk).
Pair either with the **Luau Language Server** VS Code extension + its **Luau Language Server Companion**
Studio plugin (sends the DataModel tree so requires and instance paths type-check).

## Rokit: pinned toolchain

```toml
# rokit.toml (commit it; run `rokit install`)
[tools]
rojo = "rojo-rbx/rojo@7.7.1" # 7.7.1+ required: Studio saves asset refs as Content since Nov 11, 2026
wally = "UpliftGames/wally@0.3.2"
lune = "lune-org/lune@0.10.5"
stylua = "JohnnyMorganz/StyLua@2.5.2"
selene = "Kampfkarren/selene@0.31.0"
luau-lsp = "JohnnyMorganz/luau-lsp@1.70.1"
darklua = "seaofvoices/darklua@0.19.0"
```

Install Rokit: `curl -sSf https://raw.githubusercontent.com/rojo-rbx/rokit/main/scripts/install.sh | bash`
(Windows: `install.ps1`). Add tools with `rokit add owner/repo`. Versions above are current as of
September 2026; bump deliberately. (Aftman and Foreman are older equivalents.)

## Rojo project

```json
{
  "name": "my-game",
  "tree": {
    "$className": "DataModel",
    "ReplicatedStorage": {
      "Shared": { "$path": "src/shared" },
      "Packages": { "$path": "Packages" }
    },
    "ServerScriptService": {
      "Server": { "$path": "src/server" },
      "ServerPackages": { "$path": "ServerPackages" }
    },
    "StarterPlayer": {
      "StarterPlayerScripts": {
        "Client": { "$path": "src/client" }
      }
    },
    "Workspace": {
      "$properties": { "StreamingEnabled": true }
    }
  }
}
```

File mapping: `Foo.luau` → ModuleScript, `Foo.server.luau` → Script, `Foo.client.luau` → LocalScript,
folder with `init.luau`/`init.server.luau`/`init.client.luau` → that script with children,
`*.meta.json` → properties/attributes, `*.model.json`/`.rbxm`/`.rbxmx` → instances, `*.json`/`*.toml`/`*.txt`
→ ModuleScript returning data / StringValue. Commands: `rojo serve`, `rojo build -o game.rbxl`,
`rojo sourcemap default.project.json -o sourcemap.json` (for luau-lsp), `rojo upload` / Open Cloud for
publishing. Keep maps/art in Studio (or `.rbxm` files) and code in Rojo — partially managed trees are fine.

## Packages

- **Wally** (`wally.toml`, `wally install` → `Packages/`, `ServerPackages/` for `realm = "server"`):
  ```toml
  [dependencies]
  React = "jsdotlua/react@17.2.1"
  ReactRoblox = "jsdotlua/react-roblox@17.2.1"
  [server-dependencies]
  ProfileStore = "lm-loleris/profilestore@1.0.3"
  ```
  Wally thunks lose types: run `wally-package-types --sourcemap sourcemap.json Packages/` after install.
  Check each package's page on wally.run for its exact name/version.
- **pesde** (`pesde.toml`): newer manager for Roblox/Lune/Luau that can also depend on Wally packages.
- Commit `wally.lock`/`pesde.lock`; don't commit `Packages/`.

## Code quality

- **luau-lsp** (editor + CLI) — type checking against Roblox definitions. CLI:
  `luau-lsp analyze --definitions=@roblox=globalTypes.d.luau --sourcemap=sourcemap.json --base-luaurc=.luaurc src/`
  (definitions: `https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/main/scripts/globalTypes.d.luau`).
  Enable the new solver in the editor (`luau-lsp.fflags.enableNewSolver`) to match Studio.
- **StyLua** — formatter. `stylua.toml`: `indent_type = "Tabs"`, `column_width = 120`. `stylua --check src`.
- **selene** — linter. `selene.toml`: `std = "roblox"` (generate/refresh with `selene generate-roblox-std`).
- **darklua** — code transforms (e.g. convert string requires, bundle) for publishing pipelines.
- `.luaurc` — per-directory type-check mode and require aliases:
  ```json
  { "languageMode": "strict", "aliases": { "Shared": "src/shared", "Packages": "Packages" } }
  ```
  Roblox resolves string requires relative to the DataModel (`./`, `../`, `@self`, `@game`); custom
  `.luaurc` aliases need tooling (luau-lsp/darklua) that understands your mapping.

## Lune

Standalone Luau runtime for scripts outside Roblox: build steps, place file manipulation
(`@lune/roblox` reads/writes `.rbxl`/`.rbxm`), asset pipelines, running pure-Luau unit tests, calling
Open Cloud with `@lune/net`. `lune run scripts/build`.

## roblox-ts

If the repo has `tsconfig.json`, `package.json` with `roblox-ts` and `@rbxts/types`, write TypeScript:
`npx rbxtsc -w` compiles `src/*.ts` to `out/*.luau`, and Rojo syncs `out/`. Use `@rbxts/services`,
`@rbxts/*` packages from npm. Don't hand-edit generated Luau.

## Git and CI

`.gitignore`: `*.rbxl.lock`, `*.rbxlx.lock`, `Packages/`, `ServerPackages/`, `sourcemap.json`, build outputs.
A ready-to-use GitHub Actions workflow (install tools, format check, lint, type-check, build, publish via
Open Cloud): [references/ci-workflow.md](#reference-references-ci-workflow-md).

## Studio quality-of-life

- **Copy as Json**: copy Instances, then paste as plain-text JSON (same serialization as `SerializationService`).
  Pasting JSON such as `{"ClassName":"Part","Anchored":"true"}` onto a selection batch-updates properties,
  attributes, and tags. Descendant hierarchies are not supported yet.
- **Asset Manager Omnisearch** (Home → Assets): one query searches every asset type, with Asset Type and creator filters.

## Related skills

`roblox-testing` (running tests in CI), `roblox-open-cloud` (publishing, Luau execution),
`roblox-studio-mcp` (driving Studio from an agent), `roblox-luau`.

---

<a id="reference-references-ci-workflow-md"></a>

## Appendix: references/ci-workflow.md

### GitHub Actions CI for a Rojo project

Assumes `rokit.toml` (with rojo, wally, stylua, selene, luau-lsp), `default.project.json`, `wally.toml`,
`selene.toml`, `stylua.toml`, and optionally `.luaurc`.

```yaml
# .github/workflows/ci.yml
name: CI
on:
  push:
    branches: [main]
  pull_request:

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install Rokit and tools
        run: |
          curl -sSf https://raw.githubusercontent.com/rojo-rbx/rokit/main/scripts/install.sh | bash
          echo "$HOME/.rokit/bin" >> "$GITHUB_PATH"
          "$HOME/.rokit/bin/rokit" authenticate github --token "$GITHUB_PAT" # avoid API rate limits
          "$HOME/.rokit/bin/rokit" install --no-trust-check
        env:
          GITHUB_PAT: ${{ secrets.GITHUB_TOKEN }}

      - name: Install packages
        run: |
          wally install
          rojo sourcemap default.project.json -o sourcemap.json

      - name: Format
        run: stylua --check src

      - name: Lint
        run: selene src

      - name: Type check
        run: |
          curl -fsSL -o globalTypes.d.luau \
            https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/main/scripts/globalTypes.d.luau
          luau-lsp analyze \
            --definitions=@roblox=globalTypes.d.luau \
            --sourcemap=sourcemap.json \
            --base-luaurc=.luaurc \
            --ignore="Packages/**" \
            src

      - name: Build place
        run: rojo build default.project.json -o build.rbxl

      - uses: actions/upload-artifact@v4
        with:
          name: place
          path: build.rbxl
```

Notes:
- Rokit's installer path and flags may change between versions; check its README if the step fails.
- Cache `~/.rokit` and `Packages/` with `actions/cache` keyed on `rokit.toml`/`wally.lock` for speed.

## Publishing with Open Cloud

Create an API key (Creator Dashboard → Open Cloud → API Keys) with the **universe-places** permission (write) for the
target universe, store it as a repository secret `ROBLOX_API_KEY`, then:

```yaml
  publish:
    needs: check
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: place
      - name: Publish place version
        run: |
          curl --fail -X POST \
            "https://apis.roblox.com/universes/v1/${{ vars.UNIVERSE_ID }}/places/${{ vars.PLACE_ID }}/versions?versionType=Published" \
            -H "x-api-key: ${{ secrets.ROBLOX_API_KEY }}" \
            -H "Content-Type: application/octet-stream" \
            --data-binary @build.rbxl
```

Use `versionType=Saved` to upload without publishing (e.g. to a staging place). Publish to a separate
**staging universe** first and run tests there (see `roblox-testing` for running tests in the cloud
with Open Cloud Luau execution).




# roblox-ui

> Source file: `sources/roblox/assistant-format/roblox-ui.md`


---
name: roblox-ui
description: Responsive cross-platform UI - ScreenGui and safe areas (ScreenInsets), Scale vs Offset, UIListLayout flex/UIFlexItem, constraints, StyleSheets/tokens/themes, RichText, gamepad/touch navigation, UIDragDetector, CanvasGroup, tweens, BillboardGui/SurfaceGui, React-lua/Fusion/Vide. Use when building HUDs, menus, shops, inventories, or fixing UI that breaks on mobile, console, or other screen sizes.
enabled: true
---
# Roblox UI

## Foundations

- Put UI in `StarterGui` as `ScreenGui`s (copied to each player's `PlayerGui`), or create it from a
  client controller. UI code is client-only; the server never touches `PlayerGui` in normal designs.
- `ScreenGui` defaults to set: `ResetOnSpawn = false` (keep UI across deaths), `ZIndexBehavior = Sibling`,
  `IgnoreGuiInset` per design, `ScreenInsets = CoreUISafeInsets` for interactive UI (clears notches and
  the Roblox top bar); `DeviceSafeInsets`/`None` only for full-bleed backgrounds.
- **Size and position with Scale** (`UDim2.fromScale`) plus constraints; use Offset only for fixed
  details (padding, strokes, icons). Pure-Offset UI breaks on phones and 4K screens.
- `AnchorPoint = Vector2.new(0.5, 0.5)` + `Position = UDim2.fromScale(0.5, 0.5)` centers an element.
- `UIAspectRatioConstraint` keeps shapes square/consistent; `UISizeConstraint` caps sizes;
  `UITextSizeConstraint` with `TextScaled` bounds text size (prefer fixed `TextSize` + `AutomaticSize`
  where possible — `TextScaled` produces inconsistent sizes).
- `AutomaticSize` lets frames grow with content (lists, tooltips, chat bubbles).
- Test every screen in the **Device Simulator** (phone portrait/landscape, tablet, console 10-foot, 4K).

## Layout

| Need | Use |
| --- | --- |
| Rows/columns that adapt | `UIListLayout` (`FillDirection`, `Padding`, `HorizontalFlex`/`VerticalFlex`, `Wraps`) |
| One item grows to fill space | `UIFlexItem` child with `FlexMode = Fill` (or `Grow`/`Shrink`/`Custom`) |
| Grids (inventory) | `UIGridLayout` inside a `ScrollingFrame` with `AutomaticCanvasSize` |
| Carousels/pages | `UIPageLayout` |
| Rounded corners, borders, padding | `UICorner`, `UIStroke`, `UIPadding` |
| Gradients, shadows | `UIGradient` (`Type` = `Linear`/`Radial`/`Conical`/`Elliptical`), `UIShadow` |
| Scale a whole group | `UIScale` |
| UI particles (sparkles, coin bursts) | `ParticleEmitter2D` under any `GuiObject` (Studio beta, Nov 2026: can't publish yet; `Emit(n)`, flipbooks, `EmissionMode`, `Speed`/`Acceleration`/`Drag`) |

```luau
--!strict
local Players = game:GetService("Players")

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")

local screenGui = Instance.new("ScreenGui")
screenGui.Name = "Hud"
screenGui.ResetOnSpawn = false
screenGui.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets

local bar = Instance.new("Frame")
bar.Name = "Toolbar"
bar.AnchorPoint = Vector2.new(0.5, 1)
bar.Position = UDim2.new(0.5, 0, 1, -16)
bar.Size = UDim2.fromScale(0.6, 0.1)
bar.BackgroundTransparency = 0.3
bar.Parent = screenGui

local list = Instance.new("UIListLayout")
list.FillDirection = Enum.FillDirection.Horizontal
list.HorizontalFlex = Enum.UIFlexAlignment.Fill -- slots share the width equally
list.Padding = UDim.new(0, 8)
list.Parent = bar

Instance.new("UICorner").Parent = bar
local padding = Instance.new("UIPadding")
padding.PaddingLeft, padding.PaddingRight = UDim.new(0, 8), UDim.new(0, 8)
padding.Parent = bar

for slot = 1, 5 do
	local button = Instance.new("TextButton")
	button.Name = `Slot{slot}`
	button.Text = tostring(slot)
	button.Size = UDim2.fromScale(0, 1)
	button.Parent = bar
	Instance.new("UIAspectRatioConstraint").Parent = button
end

screenGui.Parent = playerGui -- parent last: one layout pass, no flicker
```

## Styling: StyleSheets (CSS-like)

Roblox's engine-level styling replaces copy-pasted property values:
- `StyleSheet` with `StyleRule`s (`Selector` like `"TextButton"`, `".Primary"` (tag), `"#Close"` (name),
  `"TextButton:Hover"` (state), `"::UICorner"` (modifier pseudo-instance)) and `rule:SetProperties({...})`.
- **Tokens** are attributes on a token sheet (`$Primary`, `$Radius`); **themes** are sheets deriving tokens
  (`StyleDerive`); swap themes by retargeting the `StyleDerive`.
- A `StyleLink` under a `ScreenGui` applies one sheet to that tree. **Style queries** (`@Name`) switch
  styles by screen size, input type, or accessibility settings.
- Edit visually in Studio's **Style Editor**. Details and a code example: [references/styling-and-frameworks.md](#reference-references-styling-and-frameworks-md).

## Cross-platform input in UI

- Read `UserInputService.PreferredInput` (`KeyboardAndMouse`, `Touch`, `Gamepad`) and listen to
  `UserInputService:GetPropertyChangedSignal("PreferredInput")` to swap button prompts and layouts.
  Don't infer platform from `TouchEnabled`/`KeyboardEnabled` alone.
- Use `GuiButton.Activated` (works for mouse, touch, and gamepad) instead of `MouseButton1Click`.
- Gamepad/console: every interactive element `Selectable`, set `GuiService.SelectedObject` when a menu
  opens, group with `SelectionGroup`/`NextSelection*` for predictable D-pad navigation, support `ButtonB`
  to close. Minimum touch target ≈ 44×44 px; readable text ≥ 14 px on phones.
- Bind actions through the **Input Action System** (`InputBinding.UIButton` makes an on-screen button
  trigger an action) — see `roblox-input`.

## Text

- `RichText = true` enables `<b>`, `<i>`, `<font color="#FF0">`, `<stroke>`, etc. Escape user text.
- **Any text from one player shown to another must be filtered** with `TextService:FilterStringAsync`
  on the server (`roblox-text-chat`). That includes pet names, signs, guild names, trade notes.
- Use `FontFace = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Bold)` for weights.
- Localize with `LocalizationTable`s and auto-translation; avoid baking text into images (image
  auto-translation is in beta for seven languages: Creator Hub → Audience → Localization).
- Readable text on any background: `bg:GetContrastingColor()` returns black or white (or the best of the
  candidates you pass); `a:GetContrastRatio(b)` gives the WCAG ratio (aim for ≥ 4.5 for body text).

## Animation and feel

- Tween on the client: `TweenService:Create(frame, TweenInfo.new(0.2, Enum.EasingStyle.Quad), { Position = ... }):Play()`.
- Animate `UIScale.Scale` for pop effects rather than `Size` (keeps layout stable).
- `CanvasGroup` fades a whole subtree (`GroupTransparency`) but renders to a texture: use it for
  fading panels, not for large always-visible UI (memory/quality cost).
- `ClipsDescendants` now clips **rotated** children and `Path2D` too (default since Sep 24, 2026;
  `StarterGui.ClipsDescendantsSupportsRotation` opt-out is removed in November 2026). To keep a rotated child
  unclipped, make it a sibling with a higher `ZIndex`. A rotated parent still clips only inside a `CanvasGroup`.
- Drag-and-drop: `UIDragDetector` (the deprecated `GuiObject.Draggable` no longer works for new work).
- Tweens and StyleSheet transitions blend colors in linear space since Studio 746 (midpoints look brighter).
- Gamepad navigation: `SelectionGained`/`SelectionLost` pass an `inputDirection` (`Enum.GuiNavigationDirection`).

## World-space UI

- `BillboardGui` (faces camera: names, health bars) — set `MaxDistance`, `AlwaysOnTop` sparingly,
  use `Size` in Scale for distance scaling; `SurfaceGui` for screens/signs on parts. Prefer
  `Adornee` + keep them in `PlayerGui` for per-player content. They stop rendering when their part streams out.
- `ProximityPrompt` gives cross-platform interaction UI for free (validate on the server!).

## Frameworks

For more than a few screens, a declarative framework keeps state and UI in sync:
- **React** (`jsdotlua/react` + `react-roblox`) — components + hooks, familiar to web devs, scales to big apps.
- **Fusion** — reactive state objects and declarative instance creation.
- **Vide** — small, fast reactive library.
Match whatever the project already uses. Keep game state in controllers; UI only renders it and
emits user intents.

## Performance

- Avoid updating text/properties every frame when values haven't changed.
- Hide closed menus with `Visible = false` (or `Enabled = false` on the ScreenGui) instead of
  destroying/recreating them repeatedly; build large lists lazily or virtualize them.
- Too many `UIGradient`/`CanvasGroup`/`UIStroke` on dynamic UI costs frame time; check the MicroProfiler.

## Related skills

`roblox-input` (actions, gamepad), `roblox-text-chat` (filtering), `roblox-monetization` (shops),
`roblox-luau`, `roblox-performance`.

---

<a id="reference-references-styling-and-frameworks-md"></a>

## Appendix: references/styling-and-frameworks.md

### UI styling and declarative frameworks

## StyleSheet selectors

| Selector | Matches | Example |
| --- | --- | --- |
| `Class` | GuiObject/UIComponent class | `"TextButton"`, `"UICorner"` |
| `.Tag` | CollectionService tag | `".Primary"` |
| `#Name` | Instance name | `"#CloseButton"` |
| `:State` | `Enum.GuiState` (`Hover`, `Press`, `NonInteractable`, `Idle`) | `"TextButton:Hover"` |
| `@Query` | Active `StyleQuery`, or built-ins: `@PreferredInput{Gamepad,KeyboardAndMouse,Touch}`, `@ViewportDisplaySize{Small,Medium,Large}`, `@PreferredTextSize{Medium,Large,Larger,Largest}`, `@ReducedMotionEnabled{True,False}` | `"@ViewportDisplaySizeSmall"` |
| `::Class` | Pseudo-instance modifier (adds e.g. a UICorner without inserting one) | `"TextButton::UICorner"` |
| `A > B`, `A B` | Child / descendant combinators | `".Container > ImageLabel"` |

Property values can reference tokens with `$TokenName`. One `StyleSheet` applies per tree via a `StyleLink`.

## Tokens, theme, and rules in code

```luau
--!strict
local Players = game:GetService("Players")

local screenGui = Instance.new("ScreenGui")
screenGui.ResetOnSpawn = false

-- Design tokens live as attributes.
local tokens = Instance.new("StyleSheet")
tokens.Name = "Tokens"
tokens:SetAttribute("Primary", Color3.fromHex("3B82F6"))
tokens:SetAttribute("PrimaryHover", Color3.fromHex("60A5FA"))
tokens:SetAttribute("Radius", UDim.new(0, 8))

-- The sheet linked to the UI derives the tokens.
local sheet = Instance.new("StyleSheet")
sheet.Name = "AppStyle"
local derive = Instance.new("StyleDerive")
derive.StyleSheet = tokens
derive.Parent = sheet

local button = Instance.new("StyleRule")
button.Selector = ".Primary"
button:SetProperties({
	BackgroundColor3 = "$Primary",
	TextColor3 = Color3.new(1, 1, 1),
	AutoButtonColor = false,
})
button.Parent = sheet

local hover = Instance.new("StyleRule")
hover.Selector = ".Primary:Hover"
hover:SetProperty("BackgroundColor3", "$PrimaryHover")
hover.Parent = sheet

local corner = Instance.new("StyleRule")
corner.Selector = ".Primary::UICorner"
corner:SetProperty("CornerRadius", "$Radius")
corner.Parent = sheet

local link = Instance.new("StyleLink")
link.StyleSheet = sheet
link.Parent = screenGui

local buy = Instance.new("TextButton")
buy.Text = "Buy"
buy.Size = UDim2.fromOffset(160, 48)
buy:AddTag("Primary")
buy.Parent = screenGui

tokens.Parent = screenGui
sheet.Parent = screenGui
screenGui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
```

Themes: create `LightTheme`/`DarkTheme` sheets that define the same token names, and point the
app sheet's `StyleDerive.StyleSheet` at the active theme to switch at runtime.

## React (jsdotlua/react)

```luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local React = require(ReplicatedStorage.Packages.React)
local ReactRoblox = require(ReplicatedStorage.Packages.ReactRoblox)

local function Counter(props: { label: string })
	local count, setCount = React.useState(0)
	return React.createElement("TextButton", {
		Size = UDim2.fromOffset(200, 50),
		Text = `{props.label}: {count}`,
		[React.Event.Activated] = function()
			setCount(count + 1)
		end,
	})
end

local container = Instance.new("ScreenGui")
container.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
local root = ReactRoblox.createRoot(container)
root:render(React.createElement(Counter, { label = "Clicks" }))
```

- Keep game state outside components (a store/controller); pass data down, emit intents up.
- Use `React.useEffect` cleanup to disconnect Roblox signals.

## Fusion (0.3 style)

```luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Fusion = require(ReplicatedStorage.Packages.Fusion)

local scope = Fusion.scoped(Fusion)
local count = scope:Value(0)

local button = scope:New("TextButton")({
	Size = UDim2.fromOffset(200, 50),
	Text = scope:Computed(function(use)
		return `Clicks: {use(count)}`
	end),
	[Fusion.OnEvent("Activated")] = function()
		count:set(Fusion.peek(count) + 1)
	end,
})

-- scope:doCleanup() destroys everything created in this scope.
```

APIs differ between major versions of these libraries: check the installed version's docs.




# roblox-world-building

> Source file: `sources/roblox/assistant-format/roblox-world-building.md`


---
name: roblox-world-building
description: Building worlds with code - parts, models and pivots, materials, Lighting (LightingStyle, Atmosphere, post-processing), day/night, Terrain API, in-game CSG and destruction (GeometryService Subtract/Union/Fragment), ProceduralModel, EditableMesh/EditableImage, particles/beams/trails/highlights. Use when creating maps, environments, lighting, destructible objects, procedural levels, or visual effects.
enabled: true
---
# World building with code

## Parts and models

```luau
--!strict
local function makePart(size: Vector3, cframe: CFrame, props: { [string]: any }?): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.Size = size
	part.CFrame = cframe
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	for key, value in props or {} do
		(part :: any)[key] = value
	end
	return part -- caller sets Parent last
end

local floor = makePart(Vector3.new(64, 1, 64), CFrame.new(0, 0, 0), {
	Material = Enum.Material.Slate,
	Color = Color3.fromRGB(90, 90, 100),
})
local model = Instance.new("Model")
model.Name = "Arena"
floor.Parent = model
model.WorldPivot = floor.CFrame
model.Parent = workspace
model:PivotTo(CFrame.new(0, 10, 0) * CFrame.Angles(0, math.rad(45), 0))
```

- Set properties first, **parent last** (one replication/physics insert). Anchor static geometry.
- Move/rotate models with `PivotTo`/`GetPivot`; `Model.WorldPivot` / `PrimaryPart` define the pivot.
- Group logically related parts in Models (streaming, LOD, `ModelStreamingMode`), not giant containers.
- Decorative parts: `CanCollide/CanTouch/CanQuery = false`, `CastShadow = false` for tiny details.
- Materials: `Enum.Material.*`; custom looks via `MaterialVariant` in `MaterialService` (set
  `part.MaterialVariant = "Name"`) or `SurfaceAppearance` on MeshParts (PBR). `Decal.Texture` is
  superseded by `ColorMapContent`.
- Pixel art: set `ResampleMode = Enum.ResamplerMode.Pixelated` on `SurfaceAppearance`, `Decal`, or `Texture`
  (not `MeshPart.TextureID`, terrain, or `MaterialVariant`) and upload at original size; these stay uncompressed
  and fully loaded, so keep them small.
- Many identical meshes are cheap (instanced); many unique meshes/unions are not.

## Lighting

| Property | Guidance |
| --- | --- |
| `Lighting.LightingStyle` | `Realistic` (naturalistic) or `Soft` (stylized). Replaces the superseded `Lighting.Technology`. |
| `Lighting.LightAttenuationMode` | `Legacy` or `Realistic` (new in Studio 0.748): how point and spot light intensity falls off with distance. Compare both before switching an existing map. |
| `Lighting.PrioritizeLightingQuality` | Prefer quality (e.g. shadow maps with Soft) vs performance on lower-end devices. |
| `ClockTime` / `GeographicLatitude` | Sun position; animate `ClockTime` for day/night. |
| `Brightness`, `ExposureCompensation`, `Ambient`/`OutdoorAmbient` | Overall exposure and fill light. |
| `EnvironmentDiffuseScale`/`EnvironmentSpecularScale` | Skybox contribution to lighting and reflections. |
| Children | `Atmosphere` (haze/density, replaces fog), `Sky`, `Clouds` (in Terrain), `BloomEffect`, `ColorCorrectionEffect`, `ColorGradingEffect`, `DepthOfFieldEffect`, `SunRaysEffect`, `BlurEffect`. |

```luau
--!strict
-- Server: smooth day/night cycle (one full day every 20 minutes).
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local DAY_LENGTH_SECONDS = 20 * 60

RunService.Heartbeat:Connect(function(deltaTime)
	Lighting.ClockTime = (Lighting.ClockTime + deltaTime * 24 / DAY_LENGTH_SECONDS) % 24
end)
```

For per-frame visual changes, prefer computing `ClockTime` on each client from
`workspace:GetServerTimeNow()` (no replication traffic, perfectly smooth). Local lights: `PointLight`,
`SpotLight`, `SurfaceLight` — few with `Shadows = true`.

## Terrain

```luau
--!strict
local terrain = workspace.Terrain

terrain:FillBlock(CFrame.new(0, -10, 0), Vector3.new(512, 20, 512), Enum.Material.Grass)
terrain:FillBall(Vector3.new(0, 0, 0), 24, Enum.Material.Air) -- carve a crater
terrain:FillBlock(CFrame.new(40, -2, 0), Vector3.new(30, 4, 30), Enum.Material.Water)
terrain:FillCylinder(CFrame.new(-40, 5, 0), 20, 8, Enum.Material.Rock)
```

- Bulk generation: build a `Region3` (aligned with `:ExpandToGrid(4)`) and use `ReadVoxels`/`WriteVoxels`
  with materials/occupancy arrays (4-stud voxels), in chunks, yielding between chunks.
- `terrain:Clear()`; water look via `Terrain.WaterColor`, `WaterWaveSize`, etc.
- **Custom terrain materials** (fully launched): up to 62 custom materials painted onto terrain, plus smaller
  files and faster loads. Opt in per place: Workspace → **Expanded Terrain = Enabled**, save, reopen; manage
  them in Window → 3D → Terrain Materials Manager. Thin terrain can show LOD gaps — keep it thick.
- Procedural heightmaps: sample `math.noise(x * scale, z * scale, seed)` with octaves; use a `Random.new(seed)`
  for deterministic worlds; generate on the server or use Parallel Luau for heavy math.

## In-game solid modeling and destruction (GeometryService)

```luau
--!strict
local GeometryService = game:GetService("GeometryService")

-- Punch a hole through a wall (e.g. explosions, building games).
local function carve(wall: BasePart, cutter: BasePart): { Instance }?
	local ok, results = pcall(function()
		return GeometryService:SubtractAsync(wall, { cutter }, {
			CollisionFidelity = Enum.CollisionFidelity.Default,
			RenderFidelity = Enum.RenderFidelity.Automatic,
			SplitApart = true, -- disconnected pieces become separate parts
		})
	end)
	if not ok or not results then
		return nil
	end
	for _, piece in results do
		if piece:IsA("BasePart") then
			piece.Anchored = wall.Anchored
			piece.Parent = wall.Parent
		end
	end
	wall:Destroy()
	return results
end

return carve
```

- `UnionAsync`, `IntersectAsync`, `SubtractAsync` return new unparented parts; `FragmentAsync(part, sites)`
  shatters a part (Voronoi) using points from `GenerateFragmentSites`; `SweepPartAsync` extrudes a part
  along CFrames; `CalculateConstraintsToPreserve` keeps welds/constraints when replacing parts.
- Operations are expensive: run on the server, rate-limit, and pool/clean up fragments.

## ProceduralModel (parameter-driven models)

`ProceduralModel` instances regenerate their contents from a **generator ModuleScript** exposing
`Attributes` (parameters) and `OnGenerate(params, targetContainer)`; works at edit time (undo/redo,
Team Create) and runtime. Generate from Studio, Assistant, or the Studio MCP (`generate_procedural_model`).
Creator Store procedural models are sandboxed automatically.

## Asset references

Studio saves asset references as `Content` since Nov 11, 2026. Prefer the `*Content` properties in new code
(`Sound.AudioContent`, `ImageLabel.ImageContent`, `Trail.TextureContent`); the legacy
string properties (`SoundId`, `Image`, ...) still work. Rojo must be 7.7.1+ (`roblox-tooling`). From January 19,
2027, meshes and images can get new versions under the same ID: pin one with `rbxassetid://ID&version=N`.

## Runtime meshes and images

`AssetService:CreateEditableMesh()` / `CreateEditableMeshAsync(content)` and `CreateEditableImage` enable
runtime geometry and pixel editing (deformable terrain chunks, painting, custom avatars). Published games
require the owner to be ID + 13+ verified and **Enable Mesh / Image APIs** in Creator Dashboard; strict
client memory budgets apply; only assets owned by/shared with the game owner can be loaded. Display via
`AssetService:CreateMeshPartAsync(Content.fromObject(editableMesh))`. For many vertices/faces use the
EditableMesh **batch APIs** and parallel queries (released for live games) instead of per-element calls.
Players can publish an `EditableImage` to their inventory from the server with
`AssetService:PromptCreatePlatformContentAsync(player, image, Enum.AssetType.Image)` (`pcall`; replaces
`PromptCreateAssetAsync`; needs a published place).
`EditableMesh` quad faces are released for published games. `AssetService:CreateSurfaceAppearanceAsync`
also accepts asset IDs and DataModel `Content` (Studio beta: "Mixed Content for CreateSurfaceAppearanceAsync").

## Effects

- `ParticleEmitter` (use `:Emit(n)` for bursts), `Beam` (between attachments; lasers, ropes), `Trail`
  (swords, projectiles), `Highlight` (outline/fill; limited count), `Explosion` (sets off physics —
  set `DestroyJointRadiusPercent = 0` and `BlastPressure = 0` for visual-only).
- Spawn cosmetic effects on clients; destroy or pool them (`Debris:AddItem(obj, seconds)` is fine).

## Related skills

`roblox-performance` (rendering cost, streaming), `roblox-architecture` (streaming settings),
`roblox-studio-mcp` (build in Studio through MCP), `roblox-physics` (constraints, destruction physics).




# Section B — Roblox production and workflow skills (AshExplained pack)

These skills complement the technical pack with lifecycle, design, production, combat workflow, UX, liveops, publishing and operations. The `setup-roblox-skills` entry is Claude-specific and should not be run in ChatGPT/Codex.


# handoff

> Source file: `sources/roblox/production/handoff/SKILL.md`


---
name: handoff
description: Compact the current conversation into a durable handoff document for another agent or future session to pick up. Use when the user says "handoff", "handoff to /prototype", "summarize for next session", "another agent should continue", or when switching skills/sessions after substantial context has accumulated.
argument-hint: "What will the next session be used for?"
---

# Handoff

Write a concise handoff document so a fresh agent can continue from the current state without rereading the whole conversation.

## When to use

- User asks for `/handoff`, "handoff this", "handoff to /prototype", "handoff back", "summarize for next session", or "another agent should continue".
- A long planning, prototype, diagnosis, or implementation thread is about to switch focus or end.
- A side quest should run in another session and return with a compact verdict.

## Process

1. Identify the handoff target. If the user passed arguments, treat them as the next session's focus, such as `/prototype`, `/tdd`, or "back to grilling session".
2. Create `.scratch/handoffs/` if needed.
3. Save the handoff as `.scratch/handoffs/YYYY-MM-DD-<short-slug>.md`. Use the current local date and a slug for the target or topic. If a file already exists, append a short numeric suffix rather than overwriting.
4. Before writing, read any existing file at that path so you do not clobber prior notes.
5. Write only the context the next agent actually needs.

## Content

Include:

- Goal: what the next session should do.
- Current state: what has already been decided or done.
- Key unresolved questions.
- Relevant artifacts: PRDs, issues, ADRs, design docs, prototype paths, commits, diffs, URLs.
- Suggested next skill or command.
- Return instructions: what result should come back to this thread or parent skill.

Do not duplicate content already captured in PRDs, plans, ADRs, issues, commits, diffs, or prototype notes. Reference them by path or URL.

## Patterns

- "handoff to /prototype" -> explain the question the prototype must answer, the relevant app/module context, and that prototype output is disposable.
- "handoff back" -> summarize what the side quest learned, where the artifact lives, and what decision can now be made.
- "handoff to implementation" -> point at the approved PRD/issues/design artifacts and note remaining risks.

## Anti-patterns

- Do not turn the handoff into a full project history.
- Do not write vague instructions like "continue the work"; name the next concrete move.
- Do not put durable project decisions only in the handoff. If a decision belongs in `CONTEXT.md`, an ADR, an issue, or a PRD, put it there and link to it.

## Next

Start the next session with the skill you named as the handoff target (for example `roblox-to-issues`, `roblox-debugging-bugfix`, or `roblox-game-development-lifecycle`). When a side quest returns, hand its verdict back with `handoff` again.




# roblox-admin-tools-observability

> Source file: `sources/roblox/production/roblox-admin-tools-observability/SKILL.md`


---
name: roblox-admin-tools-observability
description: Design Roblox admin tools and observability systems. Use for safe grant/revoke tools, moderation commands, audit logs, live diagnostics, economy inspection, player support, operational dashboards, and abuse-resistant admin workflows.
---

# Roblox Admin Tools Observability

## Goal

Give operators enough power to support the game without creating new abuse or data-loss risks.

## Admin Tools

Useful tools include:

- Player lookup.
- Grant/revoke currency or items.
- Teleport, kick, ban, mute, or warn.
- Reset quest or stuck state.
- View purchase and receipt status.
- Inspect profile summary.
- Trigger event or server announcement.

## Safety Rules

- Restrict admin access on the server.
- Log every valuable or moderation action.
- Include actor, target, time, reason, before/after values.
- Prefer reversible actions.
- Require confirmation for destructive or valuable changes.
- Never expose admin power through client-only checks.

## Observability

Track:

- Errors and warnings.
- Save/load failures.
- Purchase/grant failures.
- Economy anomalies.
- Remote spam or invalid payloads.
- Server performance and instance growth.

## Output

Return:

- Admin use cases.
- Permission model.
- Audit log fields.
- Abuse risks.
- Implementation and verification plan.

## Next

Wire admin and ops signals into `roblox-analytics-instrumentation`, and route surfaced player issues through `roblox-community-ops`.




# roblox-analytics-instrumentation

> Source file: `sources/roblox/production/roblox-analytics-instrumentation/SKILL.md`


---
name: roblox-analytics-instrumentation
description: Plan Roblox analytics instrumentation and event logging. Use for retention funnels, first-action timing, tutorial drop-off, economy events, monetization conversion, session milestones, progression analytics, A/B test planning, and live game KPI review.
---

# Roblox Analytics Instrumentation

## Goal

Measure whether the game is fun, understandable, and profitable. Instrument the core loop before optimizing it.

## Core Events

Track:

- Session start, spawn complete, and first playable action.
- Tutorial step shown, completed, skipped, or abandoned.
- Core loop start, success, fail, and reward claim.
- Currency earned, spent, purchased, and sunk.
- Upgrade viewed, purchased, unaffordable, and equipped.
- Quest accepted, progressed, completed, abandoned, and claimed.
- Social invite, party join, group join, trade started, trade completed.
- Shop opened, product viewed, purchase attempted, purchase completed.
- Death, retry, teleport, zone unlock, level up, prestige, and churn-risk exits.

## Funnel Checks

Prioritize:

- First action within 10-30 seconds.
- First reward within the first loop.
- First upgrade or meaningful progress in session one.
- Day 1, Day 3, and Day 7 return hooks.
- Mobile-specific control or UI friction.

## Event Design

- Use stable event names and versioned payloads.
- Include player segment, platform, session age, current zone, level, and economy state when useful.
- Avoid sending personally sensitive or noisy data.
- Log server-authoritative economy and purchase events from the server.
- Keep high-frequency events sampled or aggregated.

## Output

Return:

- KPI goals.
- Event list and payload fields.
- Funnel questions each event answers.
- Server/client ownership.
- Validation plan after implementation.

## Next

Act on what the data shows: tune with `roblox-economy-balancing` or `roblox-retention-monetization`, and schedule the follow-up work with `roblox-liveops-roadmap`.




# roblox-animation-audio-feedback

> Source file: `sources/roblox/production/roblox-animation-audio-feedback/SKILL.md`


---
name: roblox-animation-audio-feedback
description: Improve Roblox feel through animation, audio, VFX, haptics-like feedback, reward juice, movement feel, combat feedback, UI transitions, emotes, and satisfying loop feedback without hurting mobile performance.
---

# Roblox Animation Audio Feedback

## Goal

Make every core action feel satisfying and understandable.

## Feedback Stack

Use layered feedback:

- Animation: anticipation, impact, recovery.
- Sound: action, hit, reward, failure, purchase, unlock.
- VFX: particles, highlights, trails, popups, camera-safe effects.
- UI: counters tick, bars fill, buttons press, reward deltas appear.
- World response: object changes, enemy reaction, collectible burst.

## Rules

- Feedback must clarify state, not obscure it.
- Keep first-session effects readable and quick.
- Budget particles, transparency, lights, and looping sounds for mobile.
- Use consistent audio language for success, danger, rarity, and progression.
- Make rare rewards feel distinct without requiring long animations.

## MCP Workflow

1. Search scripts and assets for animation, sound, reward, and effect hooks.
2. Inspect relevant instances with `search_game_tree` and `inspect_instance`.
3. Use `search_asset` for audio/visual assets before generating new ones.
4. Patch trigger code with `multi_edit` or use `execute_luau` for instance setup.
5. Playtest and capture with `screen_capture`.
6. Check `get_console_output`.

## Output

Return:

- Feedback moments.
- Asset or effect choices.
- Trigger ownership.
- Mobile performance risks.
- Verification notes.

## Next

Confirm the added juice does not hurt mobile frame rate with `roblox-performance-optimization` and `roblox-mobile-playtest`.




# roblox-asset-pipeline

> Source file: `sources/roblox/production/roblox-asset-pipeline/SKILL.md`


---
name: roblox-asset-pipeline
description: Plan and execute Roblox asset workflows. Use for Creator Store search, inventory/group/universe assets, inserting assets, generated meshes, generated materials, procedural models, uploaded images, thumbnails, icons, decals, style consistency, import security audits, and asset performance budgets.
---

# Roblox Asset Pipeline

## Goal

Choose assets that fit the game fantasy, load reliably, and stay within mobile performance budgets.

## Selection Order

1. Search existing assets with `search_asset`.
2. Before inserting Creator Store or third-party model/package assets, plan a `roblox-creator-store-security-audit` pass.
3. Insert selected assets with `insert_asset`.
4. Generate custom meshes with `generate_mesh` only when existing assets do not fit.
5. Generate custom materials with `generate_material` for unique surface treatments.
6. Generate procedural models with `generate_procedural_model` when configurable primitive-based models are useful.
7. Use `store_image` or `upload_image` for local or web images that need to become Roblox assets.

## Cross-Owner Caution

When an inventory asset belongs to a different owner than the current place, ask for explicit user consent before inserting it. Name the source owner and destination.

## Security Audit Requirement

Creator Store and third-party model/package imports can include scripts. After inserting any third-party model, package, UI, gameplay asset, or plugin-like asset, use `roblox-creator-store-security-audit` before trusting it or leaving its scripts enabled. Prefer visual-only assets when possible. Treat obfuscated code, suspicious `require` calls, dynamic asset loading, HTTP usage, DataStore mutation, remote creation, hidden scripts, and deceptive names as high risk.

## Art Direction

- Keep a consistent silhouette language, scale, color palette, and material style.
- Make important interactables visually louder than background props.
- Design icons and thumbnails for click clarity at small sizes.
- Avoid dark, noisy, or over-detailed first-area assets that obscure gameplay.

## Performance Budgets

- Prefer low-to-moderate poly meshes for mobile.
- Watch texture size, transparency, particles, dynamic lighting, and physics complexity.
- Anchor decorative props unless they must simulate.
- Convert repeated decorative objects into cheaper reusable patterns where possible.
- Run performance review for large asset drops.

## MCP Workflow

1. Search or generate the asset.
2. Insert third-party assets into a controlled quarantine folder or workspace location.
3. Inspect with `inspect_instance`.
4. Run an import security audit for third-party model/package/gameplay/UI assets.
5. Use `screen_capture` for visual fit.
6. Playtest if the asset affects collision, navigation, UI, or interaction.
7. Check `get_console_output`.

## Output

Return:

- Asset source or generation method.
- Placement and ownership notes.
- Security audit result for third-party imports.
- Visual-fit notes.
- Performance risks.
- Verification performed.

## Next

Audit any imported third-party asset with `roblox-creator-store-security-audit` before trusting it, and check its cost with `roblox-performance-optimization`.




# roblox-code-maintenance-refactor

> Source file: `sources/roblox/production/roblox-code-maintenance-refactor/SKILL.md`


---
name: roblox-code-maintenance-refactor
description: Maintain and refactor Roblox Luau code safely. Use for technical debt, dead code removal, module boundaries, naming cleanup, duplicate logic, dependency review, regression prevention, and long-term codebase health.
---

# Roblox Code Maintenance Refactor

## Goal

Improve code health without changing player-facing behavior accidentally.

## Refactor Rules

- Read before editing.
- Keep changes scoped.
- Preserve remote contracts unless intentionally migrating.
- Avoid mixing behavior changes with cleanup.
- Playtest after meaningful refactors.
- Check console output.

## Targets

- Duplicated constants and reward formulas.
- Large scripts with mixed responsibilities.
- Client/server boundary confusion.
- Dead remotes, stale UI paths, unused modules.
- Repeated event connection patterns.
- Unclear names around valuable state.
- Magic numbers that should be balance tables.

## Finding Deepening Opportunities

Beyond obvious cleanup, hunt for **shallow modules** to deepen — where the interface is nearly as complex as the implementation, so callers carry complexity that should be hidden.

- Where does understanding one concept require bouncing between many tiny scripts?
- Where were pure helpers extracted only for tidiness, but the real bugs live in how they're called (no locality)?
- Where do client and server share a responsibility that leaks across the remote boundary?

Apply the **deletion test** to anything you suspect is shallow: if deleting it just moves complexity around, inline it; if deleting it would scatter the same complexity across many call sites, keep it and give it a small, stable interface named from the game's vocabulary. Present each opportunity as: files involved · the friction today · the proposed change · the benefit (locality + testability). Don't propose new indirection for a single implementation. See `roblox-luau-architecture` for the deep-module model.

## MCP Workflow

1. Use `script_grep` to find duplication, old names, or call sites.
2. Read all affected scripts with `script_read`.
3. Make small edits with `multi_edit`.
4. Use `start_stop_play` to verify the relevant loop.
5. Check `get_console_output`.

## Output

Return:

- Refactor goal.
- Behavior preserved.
- Scripts changed.
- Verification performed.
- Follow-up debt items.

## Next

Verify no behavior changed with `roblox-playtest-qa`. For larger structural changes, design them in `roblox-luau-architecture` and slice them with `roblox-to-issues` so they land one safe step at a time.




# roblox-combat-systems

> Source file: `sources/roblox/production/roblox-combat-systems/SKILL.md`


---
name: roblox-combat-systems
description: Design, implement, and review Roblox combat systems. Use for melee, ranged, abilities, cooldowns, hit detection, damage validation, status effects, enemy AI hooks, combat UI, balance knobs, VFX/SFX, and exploit-resistant remotes.
---

# Roblox Combat Systems

## Goal

Make combat readable, responsive, and server-authoritative.

## Authority

- Let the client request intent, animation, aim direction, or target candidate.
- Let the server validate range, cooldown, line of sight, team, state, and damage.
- Never let the client decide final hit, damage, reward, kill credit, or loot.
- Rate-limit combat remotes.
- Use deterministic balance tables shared or mirrored carefully.

## Combat Loop

Design:

- Anticipation, action, impact, recovery.
- Clear cooldowns and ability availability.
- Strong feedback for hit, miss, crit, block, dodge, and death.
- Enemy tells and fair counterplay.
- Early encounters that teach through safe repetition.

## Implementation Areas

- Hitboxes and raycasts.
- Cooldown and stamina/energy systems.
- Damage types and modifiers.
- Status effects with duration, stacking, and cleanup.
- Enemy AI target selection and leash rules.
- Reward grants tied to server-confirmed contribution.

## MCP Workflow

1. Locate combat scripts with `script_search` and `script_grep`.
2. Read attack, damage, enemy, and reward scripts with `script_read`.
3. Inspect remotes and combat instances with `search_game_tree` and `inspect_instance`.
4. Edit with `multi_edit`.
5. Playtest attacks using `start_stop_play`, `user_keyboard_input`, `user_mouse_input`, and `screen_capture`.
6. Check `get_console_output`.

## Output

Return:

- Combat state flow.
- Server validations.
- Balance knobs.
- Feedback hooks.
- Exploit and regression tests.

## Next

Validate every combat remote and damage path with `roblox-security-economy`, add impact with `roblox-animation-audio-feedback`, and verify with `roblox-playtest-qa` and `roblox-mobile-playtest`.




# roblox-community-ops

> Source file: `sources/roblox/production/roblox-community-ops/SKILL.md`


---
name: roblox-community-ops
description: Manage Roblox community operations. Use for player feedback triage, bug reports, feature requests, moderation concerns, sentiment review, update communication, community-to-roadmap conversion, and long-term player trust.
---

# Roblox Community Ops

## Goal

Turn player feedback into better priorities while protecting community trust.

## Feedback Sources

Track:

- Bug reports.
- Feature requests.
- Balance complaints.
- Monetization sentiment.
- New player confusion.
- Mobile control complaints.
- Exploit reports.
- Social or moderation concerns.

## Triage

Classify each item by:

- Player impact.
- Reproduction clarity.
- Frequency.
- Retention or revenue risk.
- Safety/moderation urgency.
- Effort and owner.

## Communication

- Acknowledge high-impact issues.
- Avoid promising dates unless they are real.
- Explain balance changes in player language.
- Highlight fixes that came from community reports.
- Keep update notes clear and short.

## Roadmap Conversion

Convert feedback into:

- Immediate hotfix.
- Next patch candidate.
- Experiment.
- Backlog item.
- Declined with reason.

## Output

Return:

- Triage summary.
- Top issues by impact.
- Suggested response.
- Roadmap actions.
- Risk notes.

## Next

Convert triaged feedback into work with `roblox-triage` and `roblox-to-issues`, and fold recurring themes into the plan with `roblox-liveops-roadmap`.




# roblox-creator-store-security-audit

> Source file: `sources/roblox/production/roblox-creator-store-security-audit/SKILL.md`


---
name: roblox-creator-store-security-audit
description: Audit Roblox Creator Store, Toolbox, inventory, group, universe, package, model, UI, gameplay, plugin-like, and other third-party imported assets for malicious or risky scripts. Use whenever Claude imports, inserts, reviews, or trusts Creator Store assets, especially assets with Scripts, LocalScripts, ModuleScripts, hidden descendants, require calls, HTTP, DataStore, remote creation, obfuscated code, or suspicious names.
---

# Roblox Creator Store Security Audit

## Goal

Treat every third-party Creator Store or Toolbox import as untrusted until inspected. Roblox documentation identifies third-party assets as a security risk because they can contain malicious scripts/backdoors, and Creator Store assets can include scripts. Audit before enabling, shipping, or building on imported behavior.

## Source Baseline

When current policy or platform behavior matters, verify official Roblox docs first:

- `https://create.roblox.com/docs/scripting/security/third-party-vulnerabilities`
- `https://create.roblox.com/docs/scripting/capabilities`
- `https://create.roblox.com/docs/production/creator-store`

Use the audit workflow even if Roblox adds platform protections. Platform safeguards reduce risk; they do not replace reading and understanding imported scripts.

## Import Rule

For third-party model/package/gameplay/UI assets:

1. Insert into a quarantine folder or isolated location.
2. Do not enable HTTP requests or other security-sensitive settings because an imported asset prompts for it.
3. Disable or remove imported scripts unless the game explicitly needs them and they pass review.
4. Prefer visual-only extraction: keep meshes, parts, textures, sounds, particles, and UI art; remove unknown behavior.
5. Record asset name, asset ID, creator/source, inserted path, and audit result.

## MCP Audit Workflow

1. Confirm Studio connection with `list_roblox_studios`, `set_active_studio` if needed, and `get_studio_state`.
2. Locate the imported asset with `search_game_tree`.
3. Inspect the imported root with `inspect_instance`.
4. Search code with `script_grep` for suspicious patterns:
   - `require`
   - `getfenv`
   - `setfenv`
   - `loadstring`
   - `HttpService`
   - `GetObjects`
   - `InsertService`
   - `MarketplaceService`
   - `DataStore`
   - `MessagingService`
   - `TeleportService`
   - `RemoteEvent`
   - `RemoteFunction`
   - `rbxassetid`
   - `asset`
   - `string.reverse`
   - `string.char`
   - `byte`
   - `spawn`
   - `coroutine`
   - `while true`
5. Use `script_search` and `script_read` on every imported `Script`, `LocalScript`, and `ModuleScript`.
6. Inspect descendants for scripts hidden under unexpected objects, disabled scripts, deceptive names, or deeply nested containers.
7. If scripts are not needed, remove or disable them with `multi_edit` or targeted `execute_luau`.
8. Playtest in isolation with `start_stop_play`, then check `get_console_output`.

## Red Flags

Treat as high risk:

- Obfuscated or unusually complex code.
- Code that fetches or executes external modules by asset ID.
- Prompts to enable `HttpService`, paste command-bar code, or install another asset/plugin.
- Unknown remotes, admin panels, backdoor-looking commands, or hidden GUIs.
- Scripts named like `AntiLag`, `MainModule`, `Loader`, `Handler`, `Update`, `Version`, `HDAdmin`, `Free`, `Fix`, or names unrelated to the asset purpose.
- DataStore writes, purchase handling, teleporting, moderation/admin commands, or player messaging inside a decorative asset.
- Code that reparents itself, clones itself, destroys audit-visible objects, or spreads through services.

## Verdicts

Return one of:

- `Safe to keep visual content only`: scripts removed or unnecessary.
- `Safe with reviewed scripts`: scripts are simple, necessary, and explained.
- `Quarantine`: suspicious but not proven malicious; do not ship.
- `Reject/remove`: malicious, obfuscated, backdoor-like, or unjustified sensitive behavior.

## Output

Report:

- Asset name, ID/source, creator when known, and inserted path.
- Script inventory and suspicious-pattern findings.
- Actions taken: disabled, removed, retained, or unchanged.
- Security-sensitive settings checked.
- Final verdict and follow-up tests.

## Next

Once an asset is cleared, bring it in through `roblox-asset-pipeline` and check its runtime cost with `roblox-performance-optimization`.




# roblox-datastore-persistence

> Source file: `sources/roblox/production/roblox-datastore-persistence/SKILL.md`


---
name: roblox-datastore-persistence
description: Design, implement, and review Roblox DataStore persistence. Use for save/load schemas, migrations, autosave, retries, player leave saves, server shutdown saves, rollback-safe state, profile locking, and data-loss debugging.
---

# Roblox DataStore Persistence

## Goal

Save player progress reliably without corrupting or losing valuable state.

## Schema Rules

- Store compact canonical state, not UI state.
- Include `schemaVersion`.
- Keep defaults centralized.
- Validate loaded data before using it.
- Write migrations that can handle old, missing, or partial data.
- Keep transient match/session state separate from permanent profile state.

## Save Strategy

- Load once when the player joins.
- Keep an in-memory authoritative profile on the server.
- Save on meaningful intervals and player leave.
- Save on server shutdown with a bounded timeout.
- Debounce rapid save requests.
- Retry transient failures with backoff.
- Mark dirty profiles and avoid unnecessary writes.

## Valuable State

Treat these carefully:

- Currency and premium currency.
- Inventory, pets, cosmetics, boosts, quest progress, achievements.
- Purchases and receipt-granted items.
- Trading or gifting results.
- Daily streaks and time-gated rewards.

## MCP Review Workflow

1. Use `script_grep` for `DataStore`, `UpdateAsync`, `SetAsync`, `GetAsync`, profile, save, and load.
2. Read all persistence scripts with `script_read`.
3. Map load, mutation, save, and shutdown flow.
4. Patch with `multi_edit`.
5. Playtest join/change/leave-like paths where possible and check `get_console_output`.

## Output

Return:

- Profile schema.
- Save/load flow.
- Migration plan.
- Failure modes handled.
- Manual tests still needed in published or multi-server conditions.

## Next

Harden the save path against exploits with `roblox-security-economy`, then verify saves survive rejoin and shutdown with `roblox-playtest-qa`.




# roblox-debugging-bugfix

> Source file: `sources/roblox/production/roblox-debugging-bugfix/SKILL.md`


---
name: roblox-debugging-bugfix
description: Debug and fix Roblox bugs through Studio MCP. Use for repro steps, console errors, script search/read/edit flow, broken UI, failed gameplay systems, data issues, remotes, regressions, root-cause reports, and post-fix verification.
---

# Roblox Debugging Bugfix

## Goal

Move from symptom to verified fix without guessing. For hard or intermittent bugs, follow the discipline below; skip phases only when you can justify it.

## Phase 1 — Build a repro loop first (this is the skill)

Everything else is mechanical once you have a fast, repeatable pass/fail signal for the bug. Spend disproportionate effort here. Be aggressive and creative before you touch a fix.

Ways to construct one, roughly in order:

1. **Studio playtest repro** — the exact steps in Play mode that surface the bug; watch `get_console_output`.
2. **`execute_luau` harness** — call the suspect server/module function directly with a fixture input and assert the result, instead of clicking through the whole game.
3. **Targeted scenario** — spawn the minimal instances/state that trigger the code path (one part, one remote, one player state).
4. **Replay a captured payload** — save the real remote payload / data profile that misbehaves and push it back through the code path in isolation.

Make the loop **fast, sharp, and deterministic**: narrow to the specific symptom, pin any randomness/timing, and cut unrelated setup. A 2-second deterministic check beats a 30-second flaky one.

**Intermittent bugs:** the goal is a higher reproduction rate, not a clean one-shot. Loop the trigger many times, add stress, narrow timing windows. A 50%-flake bug is debuggable; keep raising the rate until it is.

If you genuinely cannot build a loop, stop and say so — list what you tried and ask the user for the environment, a captured artifact (log dump, screen recording with timestamps, the offending data), or permission to add temporary instrumentation. Do not hypothesize without a loop.

## Phase 2 — Reproduce

Run the loop. Confirm it produces the failure the **user** described (not a nearby lookalike), that it repeats, and that you've captured the exact symptom for later verification.

## Phase 3 — Hypothesize

Generate **3–5 ranked, falsifiable hypotheses** before testing any — single-hypothesis debugging anchors on the first guess. Each states a prediction: "If X is the cause, then changing Y makes it disappear." Show the ranked list to the user before probing; they often re-rank instantly ("we just changed #3"). Proceed on your ranking if they're AFK.

## Phase 4 — Instrument

Each probe maps to one hypothesis; change one variable at a time. Prefer inspecting real values (`inspect_instance`, `execute_luau`) over log spam. **Tag every temporary log** with a unique prefix like `[DEBUG-a4f2]` so cleanup is a single `script_grep`. For performance regressions, measure first (timing/`os.clock`, MicroProfiler, instance counts) and bisect — logs are usually the wrong tool.

## Phase 5 — Fix + regression check

Make the smallest safe fix with `multi_edit`. Before declaring done, turn the repro into a durable check where a correct seam exists (an `execute_luau` assertion or a documented playtest step). If no good seam exists, that itself is a finding — note that the architecture is preventing the bug from being locked down.

## Debug Loop (mechanics)

1. Capture the user-visible symptom and expected behavior.
2. Reproduce in Play mode when possible.
3. Read `get_console_output`.
4. Search with `script_grep` and `script_search`.
5. Read relevant scripts with `script_read`.
6. Inspect relevant instances with `search_game_tree` and `inspect_instance`.
7. Make the smallest safe fix with `multi_edit`.
8. Re-run the repro and check console output again.
9. Remove all `[DEBUG-...]` instrumentation (`script_grep` the prefix).

## Common Bug Classes

- Client/server state mismatch.
- Remote payload trust issue.
- UI not updating after server state changes.
- Event connections duplicated or never disconnected.
- DataStore load/save race.
- Object path renamed or missing.
- Play mode DataModel mismatch.
- Race between character spawn, UI creation, and server initialization.

## Fix Rules

- Prefer root-cause fixes over defensive silence.
- Do not swallow errors without logging context.
- Add validation near trust boundaries.
- Keep unrelated refactors out of bug fixes.
- Verify no new console errors.

## Output

Return:

- Repro.
- Root cause (state which hypothesis proved correct).
- Files/scripts changed.
- Verification performed.
- Residual risks.
- Post-mortem: what would have prevented this bug? If the answer is architectural (no good test seam, tangled client/server boundary, hidden coupling), recommend `roblox-code-maintenance-refactor` or `roblox-luau-architecture` — after the fix is in, not before.

## Next

Verify the fix holds with `roblox-playtest-qa` (and `roblox-mobile-playtest` if it touched UI/mobile). If the post-mortem surfaced architectural debt, hand off to `roblox-luau-architecture` or `roblox-code-maintenance-refactor`. Return to `roblox-game-development-lifecycle` to resume the roadmap.




# roblox-economy-balancing

> Source file: `sources/roblox/production/roblox-economy-balancing/SKILL.md`


---
name: roblox-economy-balancing
description: Balance Roblox economies and progression math. Use for currency sources and sinks, pricing, reward curves, upgrade costs, inflation control, event economies, progression pacing, premium offers, and profitability without pay-to-win pressure.
---

# Roblox Economy Balancing

## Goal

Create an economy that rewards play, supports monetization, and lasts long enough for retention.

## Economy Map

Define:

- Sources: core loop rewards, quests, streaks, events, social rewards, purchases.
- Sinks: upgrades, crafting, cosmetics, rerolls, prestige, entry fees, repairs.
- Multipliers: boosts, VIP, game passes, events, group/friend bonuses.
- Gates: zones, levels, equipment, quests, timers.

## Balance Rules

- Reward every loop, but keep meaningful upgrades paced.
- Make early upgrades fast and satisfying.
- Avoid runaway compounding that destroys long-term goals.
- Add enough sinks before adding large sources.
- Keep premium boosts convenient, not mandatory.
- Preserve social fairness and competitive integrity.

## Curves

Use simple tables first:

- Early: quick wins and teaching.
- Mid: visible planning and choice.
- Late: prestige, collections, rarity, social flex.

Watch for the 2-3 hour content wall and add meaningful unlocks before it.

## Output

Return:

- Source/sink table.
- Upgrade or reward curve.
- Inflation risks.
- Monetization fairness notes.
- Playtest metrics to collect.

## Next

Protect the tuned economy from exploits with `roblox-security-economy`, and instrument sources and sinks with `roblox-analytics-instrumentation` to watch for inflation live.




# roblox-game-development-lifecycle

> Source file: `sources/roblox/production/roblox-game-development-lifecycle/SKILL.md`


---
name: roblox-game-development-lifecycle
description: Orchestrate the full Roblox game development lifecycle. Use as the umbrella entrypoint for broad requests like create a Roblox game, build a new game, continue development, what should we do next, take this from idea to launch, make this game profitable, plan the roadmap, manage production, or maintain a live Roblox game. Routes to the right Roblox specialist skills by GDLC phase.
---

# Roblox Game Development Lifecycle

## Goal

Keep Roblox development from drifting. For broad game-development requests, identify the current lifecycle phase, enforce the next useful gate, and route to the right specialist skills.

## Lifecycle Phases

Use this order:

1. Market and player research.
2. Concept and core loop.
3. Prototype.
4. Vertical slice.
5. Production.
6. Internal QA and security.
7. Soft launch or private testing.
8. Polish and balance.
9. Publishing and launch.
10. Live ops.
11. Maintenance and growth.

Do not scale content until the core loop, mobile usability, save/security basics, and retention signals are credible.

## Session Start

For an existing Roblox place:

1. Read project instructions and `ROADMAP.md` when present.
2. Use `roblox-studio-workflow` to connect to Studio.
3. Check the first incomplete roadmap item.
4. If no roadmap exists, create or propose one with lifecycle phases and approval gates.
5. Resume from the earliest phase whose exit criteria are not met.

## Phase Routing

Use these specialist clusters:

- Market and player research: `roblox-game-ideas`, `roblox-genre-patterns`, `roblox-growth-marketing`, `roblox-publishing-discovery`.
- Concept and core loop: `roblox-game-ideas`, `roblox-retention-monetization`, `roblox-economy-balancing`, `roblox-game-ux`.
- Prototype: `roblox-studio-workflow`, `roblox-luau-architecture`, `roblox-ui-implementation`, `roblox-world-level-design`, `roblox-asset-pipeline`.
- Vertical slice: `roblox-game-ux`, `roblox-animation-audio-feedback`, `roblox-datastore-persistence`, `roblox-quest-progression-systems`, `roblox-social-systems`.
- Production: `roblox-luau-architecture`, `roblox-combat-systems`, `roblox-quest-progression-systems`, `roblox-social-systems`, `roblox-datastore-persistence`, `roblox-security-economy`, `roblox-asset-pipeline`, `roblox-world-level-design`.
- Internal QA and security: `roblox-playtest-qa`, `roblox-mobile-playtest`, `roblox-performance-optimization`, `roblox-debugging-bugfix`, `roblox-security-economy`, `roblox-creator-store-security-audit`, `roblox-policy-compliance`.
- Soft launch or private testing: `roblox-analytics-instrumentation`, `roblox-playtest-qa`, `roblox-mobile-playtest`, `roblox-release-operations`, `roblox-community-ops`.
- Polish and balance: `roblox-economy-balancing`, `roblox-animation-audio-feedback`, `roblox-game-ux`, `roblox-performance-optimization`, `roblox-code-maintenance-refactor`.
- Publishing and launch: `roblox-publishing-discovery`, `roblox-growth-marketing`, `roblox-policy-compliance`, `roblox-release-operations`.
- Live ops: `roblox-liveops-roadmap`, `roblox-analytics-instrumentation`, `roblox-community-ops`, `roblox-quest-progression-systems`, `roblox-monetization-optimization`.
- Maintenance and growth: `roblox-debugging-bugfix`, `roblox-code-maintenance-refactor`, `roblox-admin-tools-observability`, `roblox-community-ops`, `roblox-growth-marketing`, `roblox-monetization-optimization`.

## Exit Criteria

Before advancing phases, check:

- Research: audience, genre, differentiator, and success metrics are clear.
- Concept: first 30 seconds and core loop are written and testable.
- Prototype: core action, reward, and next goal work in Studio.
- Vertical slice: one small section feels representative of final quality.
- Production: major systems are implemented with server authority and save/load.
- QA/security: mobile, performance, console, purchases, DataStores, remotes, and Creator Store imports are checked.
- Soft launch: analytics events exist and tester feedback is triaged.
- Polish: top retention leaks and balance problems are addressed.
- Launch: store page, policy, release notes, growth plan, and rollback plan are ready.
- Live ops: update cadence, events, analytics review, and community loop are active.
- Maintenance: bug triage, refactors, admin tooling, and growth iteration continue.

## Roadmap Discipline

- Create or maintain `ROADMAP.md` as the single source of next work.
- Use `[ ]` for not started.
- Use `[~]` for built and tested but awaiting human approval.
- Use `[x]` only after implementation, testing/playtesting, and explicit human approval.
- Append completion dates only after approval.

## Default Output

For broad planning requests, return:

- Current lifecycle phase.
- Phase evidence or missing evidence.
- Next milestone.
- Specialist skills to use next.
- Acceptance criteria.
- Playtest or validation plan.
- Risks before moving to the next phase.

For implementation requests, act on the current phase instead of only describing the plan.

## Next

Route to the specialist skills for the current phase (listed above). For anything you are about to build, pass it through `roblox-to-prd` → `roblox-to-issues` → `roblox-triage` first so it lands one playtestable slice at a time instead of all at once.




# roblox-game-ideas

> Source file: `sources/roblox/production/roblox-game-ideas/SKILL.md`


---
name: roblox-game-ideas
description: Generate or evaluate Roblox game ideas using retention, social, monetization, mobile-first, and first-session best practices. Use when pitching concepts, choosing a game direction, or improving a core loop.
---

# Roblox Game Ideas

## Goal

Create Roblox concepts that can win attention and keep players. Ideas must be playable quickly, social early, mobile-first, monetizable without breaking fairness, and suitable for frequent updates.

## Winner Checklist

Every strong concept should include:

- First fun action within 10-30 seconds.
- One clear core loop that repeats cleanly and rewards every cycle.
- Short-term goals for instant gratification.
- Long-term goals that can last for weeks.
- A Day-1 return hook and a visible Day-7 aspiration reward.
- Social mechanics in the first session, such as co-op objectives, friends, groups, gifting, trading, leaderboards, or shared progress.
- Mobile-first controls with large targets, forgiving input, and no keyboard dependency.
- Progression signals: XP, currency, collections, zones, meters, rank, or visible unlocks.
- Fair monetization woven into the loop through optional passes, boosts, cosmetics, VIP, private servers, or event items.
- Server-authoritative handling for valuable state such as currency, inventory, purchases, rewards, and progression.
- A click-worthy icon, thumbnail, and searchable name direction.

## Idea Format

For each idea, provide:

- Title and one-line promise.
- Player fantasy and target audience.
- First 30 seconds.
- Core loop.
- Social hook.
- Progression ladder.
- Retention hooks for Day 1, Day 3, and Day 7.
- Monetization that avoids pay-to-win.
- Mobile UX considerations.
- Update/event pipeline.
- Main risk and mitigation.

## Scoring

Score concepts from 1-5 on:

- First-session clarity.
- Core-loop repeatability.
- Social retention.
- Progression depth.
- Mobile fit.
- Fair monetization.
- Live-ops potential.
- Build feasibility.

Prefer fewer, sharper concepts over many vague ones. If a concept scores poorly on first-session clarity or mobile fit, revise it before recommending it.

## Grilling Mode (stress-test a chosen concept)

Once the user has picked a direction, switch from generating to **grilling** — interview them one question at a time to find the holes before any code is written. This is where a fuzzy concept becomes a buildable one.

- Ask **one question at a time** and wait for the answer before the next. For each, offer your recommended answer.
- Walk the design tree in dependency order: core loop → first 30 seconds → progression → economy → social → monetization → mobile controls → live-ops cadence. Resolve each before moving on.
- **Probe with concrete scenarios**, not abstractions: "A new mobile player spawns with 0 coins — what is the very first tap, and what does it give them?"
- **Sharpen fuzzy terms** into one canonical word the whole project will use ("is it a *coin*, a *gem*, or a *token*? pick one"). Consistent vocabulary now saves confusion in every later skill.
- **Pressure-test against the Winner Checklist and Anti-Patterns** above — if an answer implies a long tutorial, desktop-only control, or pay-to-win shortcut, call it out immediately.
- Capture resolved decisions as you go (in the concept notes or, if the project uses one, `CONTEXT.md`) so they aren't re-litigated later.

Stop when the core loop, first session, and monetization are concrete enough to write down without hand-waving.

## Anti-Patterns

Avoid concepts that depend on forced cutscenes, long tutorials, desktop-only controls, hidden progression, harsh early penalties, pay-to-win shortcuts, or content that exhausts before the 2-3 hour mark.

## Next

When the concept survives grilling, lock it into a spec with `roblox-to-prd`, then break it into playtestable slices with `roblox-to-issues`. To apply proven mechanics for the chosen genre, use `roblox-genre-patterns`; to shape the first-session flow, use `roblox-game-ux`.




# roblox-game-ux

> Source file: `sources/roblox/production/roblox-game-ux/SKILL.md`


---
name: roblox-game-ux
description: Design and critique Roblox game UX, HUDs, menus, onboarding, mobile controls, and progression surfaces. Use when making a Roblox experience feel clear, fast, touch-friendly, and retention-aware.
---

# Roblox Game UX

## UX Principles

- Put the player into the core action within 10-30 seconds.
- Teach by doing, with objective markers and contextual prompts instead of instruction walls.
- Keep the first screen focused on play, not menus or exposition.
- Make rewards loud enough to understand but short enough to keep momentum.
- Design for phone screens first, then expand to desktop and tablet.

## Mobile-First Controls

- Use large touch targets and generous spacing.
- Avoid controls that require precision dragging unless the whole game is built around it.
- Add auto-targeting, aim assist, snapping, or simplified actions where useful.
- Keep critical buttons away from screen edges and system gesture zones.
- Make HUD text readable on small screens and keep important information out of thumb-heavy areas.

## HUD And Menus

- Surface current objective, currency, progress, health/energy, and next reward.
- Keep deep menus optional during the first session.
- Use clear iconography and consistent button placement.
- Make progress bars and collection meters visible during the loop.
- Avoid popups that interrupt core action, especially in the first five minutes.

## Onboarding Flow

Recommended first-session order:

1. Spawn facing the first interactable or objective.
2. Prompt one action.
3. Give immediate feedback and reward.
4. Show the next short goal.
5. Reveal social or progression context after the player has already acted.

## UX Review Output

When reviewing a Roblox UX, report:

- First-action time.
- Friction points before gameplay.
- Mobile-control risks.
- Missing progression signals.
- Social visibility gaps.
- Monetization interruptions.
- Priority fixes ranked by retention impact.

## Design The UI Before It Is Built

For any non-trivial UI surface, produce and get approval on a **UI design artifact** before `roblox-ui-implementation` builds it. This is the visual contract; it prevents Claude from improvising layout, states, and mobile behavior mid-build. Roblox UI is built in Studio, so the artifact is a markdown design brief (optionally with reference images/screenshots), not an HTML mockup.

Create it under `design/features/<feature-slug>/design.md` (global patterns live in `design/DESIGN.md`; see `docs/agents/design.md`). The brief must cover:

- User goal and which surface/flow this is (HUD, shop, reward, menu…).
- Layout and responsive behavior across **mobile, tablet, and desktop**, including safe areas and thumb zones.
- Every relevant state: **default, empty, loading, error, and permission/locked**.
- Interactions and copy rules.
- A `Status:` line — `draft` until the user approves, then `approved`.

Iterate with the user until they approve, then set `Status: approved`. A UI slice cannot become `ready-to-build` (in `roblox-to-issues` / `roblox-triage`) until this artifact is approved.

## Next

Once the design brief is approved, hand it to `roblox-ui-implementation` to build. If the UI is part of a larger feature, slice it with `roblox-to-issues`. Verify the built result with `roblox-mobile-playtest` and `roblox-playtest-qa`.




# roblox-genre-patterns

> Source file: `sources/roblox/production/roblox-genre-patterns/SKILL.md`


---
name: roblox-genre-patterns
description: Apply Roblox genre-specific design patterns. Use for simulator, tycoon, obby, RPG, adventure, pet collector, tower defense, survival, horror, battlegrounds, roleplay, racing, and hybrid genre planning from idea to live ops.
---

# Roblox Genre Patterns

## Goal

Use proven Roblox genre patterns without copying them blindly.

## Genre Lenses

- Simulator: satisfying repeat action, upgrade ladder, prestige, pets, zones.
- Tycoon: visible build progress, income pacing, co-op or competition, rebirth.
- Obby: immediate challenge, fast retries, checkpoints, cosmetics, UGC-like flex.
- RPG/adventure: quests, zones, combat, loot, bosses, social parties.
- Pet collector: hatch loop, rarity, trading, collection book, events.
- Tower defense: waves, units, upgrades, co-op, map rotation, balance.
- Survival: resource loop, risk/reward, base building, social tension.
- Horror: atmosphere, pursuit, team survival, replayable objectives.
- Battlegrounds: combat readability, matchmaking, ability balance, anti-exploit.
- Roleplay: identity, customization, social spaces, user-generated stories.
- Racing: short sessions, upgrades, ghosts, leaderboards, events.

## Pattern Checklist

For any genre, define:

- First 30 seconds.
- Core loop.
- Progression ladder.
- Social hook.
- Monetization fit.
- Content update cadence.
- Mobile control risks.
- Security-sensitive systems.

## Output

Return:

- Genre fit.
- Differentiating twist.
- MVP feature list.
- Live-ops content pipeline.
- Biggest retention and production risks.

## Next

Fold the chosen patterns into a concept with `roblox-game-ideas`, lock it with `roblox-to-prd`, and shape the first-session flow with `roblox-game-ux`.




# roblox-growth-marketing

> Source file: `sources/roblox/production/roblox-growth-marketing/SKILL.md`


---
name: roblox-growth-marketing
description: Plan Roblox growth marketing and user acquisition. Use for launch campaigns, Roblox sponsored ads, trailers, TikTok/YouTube/influencer outreach, social promotion, creative testing, update promotion, acquisition funnels, retention-aware growth loops, and launch-day push planning.
---

# Roblox Growth Marketing

## Goal

Bring the right players into the game and make the first session match the marketing promise.

## Growth Channels

Plan across:

- Roblox sponsored experiences or platform-native paid promotion.
- YouTube, TikTok, Shorts, and creator/influencer campaigns.
- Trailers, thumbnails, gameplay clips, and update teasers.
- Discord or community announcements when appropriate.
- Cross-promotion from existing experiences or groups.
- Update-driven reactivation campaigns.

## Creative Strategy

- Lead with the core fantasy and the most clickable moment.
- Show real gameplay quickly.
- Match the ad, thumbnail, and first 30 seconds of the game.
- Test multiple hooks, visuals, and calls to action.
- Avoid misleading clips that create early churn.
- Use social proof only when it is real.

## Launch Plan

Define:

- Target player and genre expectation.
- Launch date and content readiness.
- Creator outreach list and pitch angle.
- Short-form content calendar.
- Paid promotion budget and test cells.
- First update or event that gives players a reason to return.

## Metrics

Track:

- Click-through rate.
- Cost per qualified player where paid ads are used.
- First-action completion.
- Session length.
- D1 and D7 retention.
- New player conversion to core loop, social action, and first purchase.

## Output

Return:

- Growth hypothesis.
- Channel plan.
- Creative concepts.
- Launch-day checklist.
- Metrics and iteration plan.
- Risks where marketing promise and gameplay reality diverge.

## Next

Measure campaign performance with `roblox-analytics-instrumentation`, and keep acquired players with the retention plan in `roblox-liveops-roadmap`.




# roblox-liveops-roadmap

> Source file: `sources/roblox/production/roblox-liveops-roadmap/SKILL.md`


---
name: roblox-liveops-roadmap
description: Plan Roblox live ops, update cadence, event systems, retention milestones, roadmap checkboxes, approval gates, content pacing, Day-1/Day-3/Day-7 hooks, quests, rewards, and release-ready task sequencing.
---

# Roblox Live Ops Roadmap

## Goal

Turn a Roblox idea into a shippable, updateable game plan that protects retention and avoids premature polish.

## Roadmap Discipline

- Read project roadmap and instruction files before choosing work.
- Resume from the first unchecked item unless the user redirects.
- Mark an item complete only after implementation, testing/playtesting, and explicit human approval.
- Use an awaiting-approval marker for work that is built and tested but not approved.
- Keep current-state notes in sync with what was actually shipped.

## First Week Design

- Day 1: immediate fun, clear loop, first reward, first goal.
- Day 2: daily streak, unfinished objective, or friend/social reason to return.
- Day 3: unlock meaningful new content around 2-3 hours of play.
- Days 4-6: visible medium-term goals, collection progress, social identity.
- Day 7: advertised reward or milestone visible from Day 1.

## Update Cadence

Plan updates around:

- New zones, modes, enemies, quests, pets, cosmetics, or upgrades.
- Limited events and seasonal items.
- Balance changes driven by funnel and retention data.
- Social goals that encourage friends to return together.

## Task Sequencing

Prioritize:

1. Core action and reward loop.
2. Progression signals and save/load.
3. Social and return hooks.
4. Mobile UX and performance.
5. Monetization that fits the loop.
6. Content expansion and live events.

## Output Format

For roadmap work, provide:

- Current phase.
- Next buildable milestone.
- Acceptance criteria.
- Playtest criteria.
- Approval gate.
- Risks to retention, monetization fairness, or mobile performance.

## Next

Break the roadmap into playtestable slices with `roblox-to-issues`, and ship each update through `roblox-release-operations`.




# roblox-localization-accessibility

> Source file: `sources/roblox/production/roblox-localization-accessibility/SKILL.md`


---
name: roblox-localization-accessibility
description: Improve Roblox localization and accessibility readiness. Use for UI text scaling, language-ready copy, icon clarity, color contrast, younger-player comprehension, readable HUDs, input accessibility, and reducing text-heavy onboarding.
---

# Roblox Localization Accessibility

## Goal

Make the game understandable to more players across devices, languages, and abilities.

## Text

- Keep UI copy short and simple.
- Avoid idioms that translate poorly.
- Separate display strings from logic where practical.
- Leave room for longer translated text.
- Prefer icons plus short labels for repeated actions.
- Avoid tutorial walls.

## Readability

- Use strong contrast for HUD and buttons.
- Keep text readable on phone screens.
- Avoid placing text over busy backgrounds.
- Ensure numbers, timers, and reward deltas are legible.
- Use consistent icon meaning.

## Accessibility

- Avoid color-only state communication.
- Provide clear disabled/pressed/selected states.
- Keep tap targets large.
- Avoid core actions that require precise timing unless that is the genre.
- Reduce flashing and excessive screen shake for common actions.

## Review Output

Return:

- Localization risks.
- Accessibility risks.
- UI copy improvements.
- Mobile readability fixes.
- Highest-impact changes before launch.

## Next

Verify readability and input across devices with `roblox-mobile-playtest` and `roblox-playtest-qa`.




# roblox-luau-architecture

> Source file: `sources/roblox/production/roblox-luau-architecture/SKILL.md`


---
name: roblox-luau-architecture
description: Design, inspect, and refactor Roblox Luau game architecture. Use for ModuleScript/service boundaries, client-server flow, RemoteEvents/RemoteFunctions, ReplicatedStorage organization, reusable systems, script placement, and safe Studio MCP code-edit workflows.
---

# Roblox Luau Architecture

## Goal

Keep Roblox game code modular, server-authoritative, and easy to extend. Use Roblox Studio MCP to inspect existing scripts before changing architecture.

## MCP Workflow

1. Start with `list_roblox_studios`, `set_active_studio` if needed, and `get_studio_state`.
2. Locate code with `script_search` or `script_grep`.
3. Read relevant scripts with `script_read` before editing.
4. Apply edits with `multi_edit`.
5. Playtest with `start_stop_play`.
6. Check `get_console_output` for regressions.

## Placement Rules

- Put authoritative game logic in `ServerScriptService` or server-owned modules.
- Put shared constants, type definitions, remotes, and pure shared helpers in `ReplicatedStorage`.
- Put player input, camera, local-only UI, and visual prediction in client scripts.
- Keep workspace scripts rare and intentional; prefer service-style scripts that manage tagged instances or configured folders.
- Avoid scattering duplicated constants across client and server.

## Remote Boundaries

- Treat every client remote payload as untrusted.
- Prefer narrow remotes with explicit action names and typed payload checks.
- Rate-limit player-triggered remotes that can affect economy, inventory, combat, or placement.
- Use RemoteFunctions sparingly; avoid long-yielding server calls from the client.
- Never let the client decide currency, inventory, ownership, damage, quest completion, or purchase grants.

## Module Pattern

Use modules for:

- Services with `Init` and `Start` style lifecycle.
- Data access wrappers.
- Economy calculations.
- Reward tables and balancing constants.
- UI controllers on the client.
- Shared utility functions that are deterministic and side-effect-light.

Keep modules small enough that another system can depend on them without importing unrelated behavior.

## Prefer Deep Modules

Aim for **deep** modules: a lot of behavior behind a small, stable interface. A **shallow** module — where the interface is nearly as complex as its implementation — earns its keep only if it hides real complexity.

- **Interface** = everything a caller must know: the function signature *plus* invariants, ordering, error modes, and which side (client/server) may call it. In Roblox, a remote's contract is part of its interface.
- **Deletion test:** imagine deleting a module. If complexity vanishes, it was a pass-through — inline it. If the same complexity reappears across several call sites, it was earning its keep — keep it and deepen it.
- **Locality:** put related behavior and its valuable-state rules in one module so a change, a bug, or the knowledge to reason about it lives in one place — not scattered across a LocalScript, a server Script, and three constants files.
- One adapter satisfying an interface is a hypothetical seam; two is a real one. Don't build indirection for a single implementation.

Good seams get names from the game's own vocabulary (the "coin economy service", the "quest tracker"), not generic ones ("Handler", "Manager").

## Refactor Output

When proposing or making architecture changes, include:

- Current script locations and responsibilities.
- Proposed module/service boundaries.
- Remote contract changes.
- Migration steps.
- Playtest and console checks.

## Next

Slice the architecture work with `roblox-to-issues` so it lands one safe change at a time, and verify each with `roblox-playtest-qa`. For valuable-state modules, review the trust boundary with `roblox-security-economy`; for cleanup of existing debt, use `roblox-code-maintenance-refactor`.




# roblox-mobile-playtest

> Source file: `sources/roblox/production/roblox-mobile-playtest/SKILL.md`


---
name: roblox-mobile-playtest
description: Playtest and QA Roblox experiences for mobile and tablet. Use for device simulator checks, touch controls, safe areas, thumb zones, text readability, orientation, HUD overlap, first-action friction, and mobile performance verification through Studio MCP.
---

# Roblox Mobile Playtest

## Goal

Verify that the Roblox experience works and feels good for phone-first players.

## Use Device Simulator

When available, invoke `rbx-device-simulator-lua` before device-specific UI checks. Use it to test phone and tablet form factors, orientation, and layout behavior.

## MCP Workflow

1. Confirm Studio state with `get_studio_state`.
2. Start play mode with `start_stop_play`.
3. Use device simulation when relevant.
4. Exercise controls with `user_mouse_input`, `user_keyboard_input`, and direct character movement through `character_navigation`.
5. Capture evidence with `screen_capture`.
6. Check `get_console_output`.

## Mobile Checks

- First core action is reachable in 10-30 seconds.
- Tap targets are large and spaced apart.
- Important buttons avoid thumb conflict and system gesture zones.
- HUD does not block movement, combat, collection, or objectives.
- Text is readable on phone and tablet sizes.
- Objective markers and reward feedback are visible without opening menus.
- No keyboard-only requirement exists for core play.
- Menus scroll cleanly and do not hide primary actions.
- Performance remains smooth in the first playable area.

## Report Format

Return:

- Devices or simulated form factors checked.
- First-action time.
- Control and HUD issues.
- Readability issues.
- Console or performance risks.
- Highest-impact fixes before launch.

## Next

Run the full first-session pass with `roblox-playtest-qa`, and send any defect to `roblox-debugging-bugfix`.




# roblox-monetization-optimization

> Source file: `sources/roblox/production/roblox-monetization-optimization/SKILL.md`


---
name: roblox-monetization-optimization
description: Optimize Roblox monetization strategy. Use for game passes, developer products, bundles, store UX, pricing ladders, premium anchors, cosmetics, conversion experiments, offer placement, revenue analysis, and fair non-pay-to-win monetization.
---

# Roblox Monetization Optimization

## Goal

Increase revenue while protecting trust, retention, and the core loop.

## Offer Types

- Game passes: permanent convenience, VIP, cosmetics, extra loadouts, auto-collect.
- Developer products: consumables, timed boosts, currency packs, refills, event pulls.
- Cosmetics: skins, pets, trails, emotes, nameplates, housing decor.
- Private servers and social perks.
- Event bundles and limited-time cosmetic sets.

## Store UX

- Show value clearly.
- Avoid first-session pressure before the core loop proves fun.
- Put offers near natural need moments.
- Use clear ownership and duration labels.
- Keep purchase buttons separated from accidental taps.
- Do not hide progression behind payment.

## Pricing

- Offer low, mid, and premium anchors.
- Make bundles understandable.
- Keep premium convenience from invalidating non-paying progress.
- Use analytics to test views, attempts, completions, and repeat purchase rate.

## Output

Return:

- Offer ladder.
- Placement in the player loop.
- Fairness risks.
- Analytics events.
- Experiments to run.

## Next

Check offers against platform rules with `roblox-policy-compliance`, and measure conversion with `roblox-analytics-instrumentation`.




# roblox-performance-optimization

> Source file: `sources/roblox/production/roblox-performance-optimization/SKILL.md`


---
name: roblox-performance-optimization
description: Analyze and optimize Roblox scene and script performance. Use for mobile frame rate, memory, instance count, rendering cost, physics, particles, lighting, asset budgets, streaming, leaks, and using the rbx-scene-analysis workflow.
---

# Roblox Performance Optimization

## Goal

Keep the experience smooth on lower-end phones. Favor measurable fixes over visual guesses.

## Use The Scene Analysis Skill

When available, invoke `rbx-scene-analysis` before deep performance work. Use it to inspect rendering, memory, instance composition, unparented instances, and animation or audio asset usage.

## MCP Workflow

1. Confirm Studio state with `get_studio_state`.
2. Use `search_game_tree` and `inspect_instance` to identify heavy hierarchies.
3. Use `execute_luau` for targeted counts, tag scans, memory snapshots, or property audits.
4. Use `screen_capture` to preserve before/after visuals.
5. Playtest with `start_stop_play` and check `get_console_output`.

## Optimization Targets

- Instance count and deeply nested hierarchies.
- Unanchored parts causing physics cost.
- Excessive constraints, touched events, or per-frame loops.
- Large textures, too many unique materials, and high-poly meshes.
- Particle emitters with high rate/lifetime combinations.
- Dynamic lights, shadows, post-processing, and expensive transparency.
- Scripts that connect events repeatedly or leave stale connections.
- Workspace content that should stream or load later.

## Mobile Budget Habits

- Build the first area to be visually strong but technically cheap.
- Prefer fewer meaningful effects over many constant effects.
- Use Level of Detail thinking for distant props.
- Keep UI lightweight and avoid per-frame layout work.
- Test phones and tablet-like viewport sizes, not only desktop Studio.

## Report Format

Return:

- Biggest performance risks.
- Evidence from scene analysis, instance inspection, console output, or captures.
- Fixes ranked by likely player impact.
- Verification steps and any tradeoffs.

## Next

Confirm the gains on-device with `roblox-mobile-playtest`, and re-run `roblox-playtest-qa` to make sure nothing regressed.




# roblox-playtest-qa

> Source file: `sources/roblox/production/roblox-playtest-qa/SKILL.md`


---
name: roblox-playtest-qa
description: Playtest Roblox experiences through Studio MCP with attention to first-session fun, mobile UX, console errors, progression, social hooks, performance, and exploit-sensitive flows.
---

# Roblox Playtest QA

## Purpose

Use this skill to verify that a Roblox change works in Studio and supports player-facing quality. A playtest should prove both behavior and feel.

## Setup

1. Run `list_roblox_studios`.
2. Use `set_active_studio` if needed.
3. Run `get_studio_state`.
4. Start play mode with `start_stop_play` when verification requires live behavior.

## Test Checklist

- First action is reachable within 10-30 seconds.
- Controls work without keyboard-only assumptions.
- HUD text is readable and not blocking gameplay.
- Rewards, currency, XP, or progress update correctly.
- The next objective is visible after each loop.
- Social features are visible early when relevant.
- Monetization prompts are optional and do not interrupt first-session flow.
- Server-side systems own valuable state.
- No obvious frame drops or runaway instance/script growth.
- `get_console_output` has no new errors.

## MCP Tools To Use

- `character_navigation` for movement and route checks.
- `user_keyboard_input` and `user_mouse_input` for controls and UI.
- `screen_capture` for visual verification.
- `get_console_output` for errors and warnings.
- `inspect_instance` or `execute_luau` for state checks after interaction.

## Report Format

Return:

- What was tested.
- Evidence gathered, including screenshots or console results when available.
- Pass/fail by area.
- Bugs or risks ranked by player impact.
- Recommended next verification step.

Do not mark roadmap items complete without human approval, even after a passing playtest.

## Next

Send any bug to `roblox-debugging-bugfix` and any performance issue to `roblox-performance-optimization`. If the slice passes, mark it in `roblox-triage` / `ROADMAP.md` and prepare the build with `roblox-release-operations`.




# roblox-policy-compliance

> Source file: `sources/roblox/production/roblox-policy-compliance/SKILL.md`


---
name: roblox-policy-compliance
description: Review Roblox platform policy and compliance risk. Use for Community Standards, advertising rules, Roblox Economy rules, paid random rewards or gacha odds disclosure, maturity and age labels, IP, privacy, off-platform links, scams, moderation risk, and pre-publish compliance checks.
---

# Roblox Policy Compliance

## Goal

Reduce moderation, takedown, trust, and legal risk. Roblox policies can change, so verify current official Roblox rules before final compliance advice.

## Source Rule

For policy-sensitive work, check official Roblox sources before giving final advice. Prefer:

- Roblox Community Standards.
- Roblox Creator Hub publishing, monetization, advertising, and promotion docs.
- Roblox Terms, privacy, subscription, advertising, and restricted content policies when relevant.

If current official sources cannot be checked, state that limitation clearly and treat the answer as a non-final risk review.

## High-Risk Areas

Review:

- Paid random items, loot boxes, gacha, pet eggs, drop tables, and odds disclosure.
- Developer products, subscriptions, game passes, and premium benefits.
- Advertising claims, sponsored content, branded content, and influencer disclosure.
- Maturity labels, age suitability, restricted content, horror, violence, gambling-like mechanics, and regulated goods.
- Off-platform links, Discord/social links, personal information, and privacy.
- Intellectual property, copied assets, music, logos, brands, and user-generated content.
- Scams, misleading content, fake rewards, fake scarcity, and impersonation.
- Trading, gifting, currency, and player-to-player value exchange.

## Compliance Review Workflow

1. Identify the feature, audience, monetization, data collected, and player value involved.
2. Check current official Roblox policy for each high-risk area.
3. Map concrete risks to specific game surfaces.
4. Recommend design or copy changes.
5. Add a pre-publish checklist item when the risk can recur.

## Output

Return:

- Policy areas checked.
- Risk level.
- Required or recommended changes.
- Unresolved policy questions.
- Official sources used.

## Next

Apply any required disclosures to the store page with `roblox-publishing-discovery`, and gate the build on the compliance checklist in `roblox-release-operations`.




# roblox-publishing-discovery

> Source file: `sources/roblox/production/roblox-publishing-discovery/SKILL.md`


---
name: roblox-publishing-discovery
description: Prepare Roblox games for publishing and discovery. Use for icon, thumbnail, name, description, store copy, launch positioning, genre fit, CTR improvement, first impression review, and pre-launch page readiness.
---

# Roblox Publishing Discovery

## Goal

Get the right players to click and understand the game promise immediately.

## Discovery Surface

Review:

- Game name: searchable, memorable, genre-clear.
- Icon: readable at small size, high contrast, clear subject.
- Thumbnail: shows real gameplay fantasy, not vague atmosphere.
- Description: first lines explain what players do and why to return.
- Update notes: make fresh content visible.
- Age and platform expectations.

## Positioning

- State the player fantasy plainly.
- Match genre conventions without becoming generic.
- Make the first 30 seconds align with the promise in the icon and thumbnail.
- Avoid misleading monetization or overpromising features.

## Launch Checklist

- Core loop works and is fun quickly.
- Mobile UI is readable.
- No console errors in smoke test.
- Data save/load works.
- Purchases and grants are server-authoritative.
- First live update or event is already planned.

## Output

Return:

- Name options.
- Icon/thumbnail direction.
- Store copy.
- Discovery risks.
- Pre-publish fixes ranked by click-through and retention impact.

## Next

Drive traffic to the finished page with `roblox-growth-marketing`, and gate the launch on `roblox-release-operations`.




# roblox-quest-progression-systems

> Source file: `sources/roblox/production/roblox-quest-progression-systems/SKILL.md`


---
name: roblox-quest-progression-systems
description: Design and implement Roblox quests, achievements, collections, unlocks, prestige, daily/weekly goals, progression pacing, reward claims, and objective tracking. Use for short-term and long-term goals tied to retention.
---

# Roblox Quest Progression Systems

## Goal

Give players clear short-term wins and long-term reasons to return.

## Progression Layers

- Immediate: first reward, first upgrade, first objective complete.
- Session: quest chain, zone unlock, collection progress.
- Multi-day: daily streak, weekly challenge, Day 7 reward.
- Long-term: prestige, mastery, rare collections, leaderboards, social status.

## Quest Design

- Use objectives that reinforce the core loop.
- Show current objective and next reward in the HUD.
- Avoid vague objectives that require menu hunting.
- Reward every cycle, but reserve big unlocks for meaningful milestones.
- Unlock new content near the 2-3 hour mark to fight the Day 3 wall.

## Implementation Rules

- Track canonical quest progress on the server.
- Validate all client-reported actions against server state.
- Separate objective definitions from player progress.
- Make reward claims idempotent.
- Save progress through DataStore-backed profile state.

## MCP Workflow

1. Search for quest/progression scripts and UI.
2. Read definitions, progress mutation, reward, and save scripts.
3. Inspect objective markers and reward UI instances.
4. Patch with `multi_edit` or targeted `execute_luau`.
5. Playtest a full quest loop and check console output.

## Output

Return:

- Progression ladder.
- Objective definitions.
- Reward and claim flow.
- Save requirements.
- Day 1, Day 3, and Day 7 retention impact.

## Next

Tune the reward pacing with `roblox-economy-balancing`, persist progress with `roblox-datastore-persistence`, and verify claims cannot be spoofed with `roblox-security-economy`.




# roblox-release-operations

> Source file: `sources/roblox/production/roblox-release-operations/SKILL.md`


---
name: roblox-release-operations
description: Run Roblox release operations. Use for pre-publish checklists, smoke tests, release notes, staged rollout thinking, rollback plans, live issue response, release gates, version readiness, and post-release monitoring.
---

# Roblox Release Operations

## Goal

Ship updates with confidence and a clear recovery path.

## Pre-Release Gate

Verify:

- Core loop smoke test passes.
- Mobile layout and controls are usable.
- Save/load and valuable grants are checked.
- Purchases are server-authoritative.
- Console has no new errors.
- Performance risks are known.
- Update notes and player-facing promise match the build.

## Release Notes

Include:

- New content.
- Balance changes.
- Bug fixes.
- Known issues when necessary.
- Return hook or event deadline.

## Rollback Thinking

- Know which changes are data-schema-sensitive.
- Avoid irreversible migrations without fallback.
- Stage risky economy or persistence changes behind server flags where possible.
- Keep manual admin recovery steps for grant/data issues.

## Post-Release Watch

Track:

- Error spikes.
- Purchase/grant failures.
- Save/load failures.
- Funnel drop-offs.
- Economy inflation.
- Community reports.

## Output

Return:

- Release readiness status.
- Blocking issues.
- Smoke test plan.
- Rollback or mitigation plan.
- Post-release watchlist.

## Next

After release, watch metrics with `roblox-analytics-instrumentation` and player sentiment with `roblox-community-ops`; hand any live bug to `roblox-debugging-bugfix`.




# roblox-retention-monetization

> Source file: `sources/roblox/production/roblox-retention-monetization/SKILL.md`


---
name: roblox-retention-monetization
description: Plan Roblox retention, progression, live ops, and fair monetization systems. Use when designing daily rewards, content pacing, economy, game passes, developer products, cosmetics, events, or anti-pay-to-win strategy.
---

# Roblox Retention And Monetization

## Retention Targets

Design around the first week:

- Day 1: prove the core action is fun fast.
- Day 2: create a return habit through streaks, unfinished goals, or social pull.
- Day 3: unlock meaningful new content around the 2-3 hour mark.
- Days 4-6: deepen progress visibility and social investment.
- Day 7: deliver a reward advertised from Day 1.

## Progression

- Pair instant rewards with longer ladders.
- Show the next upgrade, next zone, next item, or next rank at all times.
- Prevent the early loop from exhausting before players reach their first major unlock.
- Add collection, prestige, mastery, badges, or cosmetics for long-term chase.

## Social Retention

Prioritize mechanics that make friends useful early:

- Co-op objectives.
- Group or clan membership.
- Trading, gifting, or help requests.
- Shared events and public celebrations.
- Leaderboards that reward participation as well as mastery.

## Monetization

Good monetization feels optional and integrated:

- Game passes: permanent conveniences, VIP areas, cosmetics, auto-collect, extra loadouts.
- Developer products: boosts, refills, currency packs, event pulls, temporary perks.
- Cosmetics: pets, trails, emotes, skins, profile effects, housing decor.
- Premium anchor: one high-value item can frame the store, but it must not dominate progression.

Avoid selling direct skips that bypass the core loop. Never let purchases invalidate non-paying players.

## Economy Safety

- Treat currency, inventory, rewards, purchases, trades, and progression as server-authoritative.
- Validate all client requests on the server.
- Save important state through reliable DataStore patterns.
- Add logging or audit trails for valuable grants and trades.

## Output Format

When planning a retention or monetization system, include:

- Player loop placement.
- Day 1 / Day 3 / Day 7 impact.
- Economy inputs and sinks.
- Store offers and fairness notes.
- Abuse/exploit risks.
- Implementation checkpoints for server validation.

## Next

Sequence the retention and event work with `roblox-liveops-roadmap`, and track its impact with `roblox-analytics-instrumentation`.




# roblox-security-economy

> Source file: `sources/roblox/production/roblox-security-economy/SKILL.md`


---
name: roblox-security-economy
description: Build and review Roblox security-sensitive economy systems. Use for currency, inventory, DataStores, trading, purchases, rewards, anti-dupe logic, RemoteEvent validation, server authority, receipt handling, and exploit-resistant progression.
---

# Roblox Security Economy

## Goal

Protect valuable game state while keeping the player loop fair. Anything that grants, spends, trades, saves, or purchases value must be server-authoritative.

## High-Risk Surfaces

- Currency and premium currency.
- Inventory, pets, skins, tools, boosts, and quest rewards.
- Trading, gifting, crafting, upgrades, prestige, and loot rolls.
- Developer product receipts and game pass checks.
- Daily rewards, streaks, event rewards, and group rewards.
- Client remotes that request grants, damage, teleport, placement, or progression.

## Server Authority Rules

- Calculate rewards on the server.
- Validate player eligibility on the server.
- Store canonical balances and inventory on the server.
- Treat client UI as display and intent only.
- Use idempotency for purchases and valuable grants.
- Reject malformed, replayed, impossible, or too-frequent remote requests.

## DataStore And Receipt Patterns

- Save compact canonical state, not UI state.
- Use versioned data schemas and migration guards.
- Queue or debounce saves during active sessions.
- Bind saves to player leaving and server shutdown paths.
- For developer products, grant through receipt processing and record processed purchase IDs before considering the transaction complete.

## Trading And Gifting

- Use server-owned trade sessions.
- Lock offered items while a trade is pending.
- Require both parties to confirm the exact final offer.
- Revalidate ownership immediately before commit.
- Commit atomically from server state where possible.
- Log valuable trades and grant paths for later investigation.

## MCP Review Workflow

1. Use `script_grep` for remotes, currency names, DataStore usage, receipt handlers, and grant functions.
2. Read every script that touches value with `script_read`.
3. Inspect relevant instances with `search_game_tree` and `inspect_instance`.
4. Patch with `multi_edit` only after mapping source-to-sink flow.
5. Playtest purchase-free paths and console errors with `start_stop_play` and `get_console_output`.

## Output

Report:

- Assets or values protected.
- Trust boundary.
- Server validation rules.
- Abuse cases prevented.
- Remaining risks or manual Roblox purchase tests.

## Next

Verify the protected flows in a playtest with `roblox-playtest-qa`, and confirm the save path is safe with `roblox-datastore-persistence`.




# roblox-social-systems

> Source file: `sources/roblox/production/roblox-social-systems/SKILL.md`


---
name: roblox-social-systems
description: Design and implement Roblox social systems. Use for parties, clans, groups, friend boosts, gifting, trading, co-op objectives, leaderboards, public celebrations, invites, social retention, and safe player-to-player value exchange.
---

# Roblox Social Systems

## Goal

Make friends useful early. Social connection is one of the strongest retention multipliers.

## First-Session Social Hooks

- Visible other players doing the core loop.
- Co-op objective or shared reward.
- Friend boost or group bonus that does not punish solo players.
- Public celebration for level up, rare drop, boss defeat, or zone unlock.
- Simple invite or help-request moment.

## System Patterns

- Parties: shared objectives, teleport together, contribution rewards.
- Groups/clans: identity, weekly goals, group upgrades, leaderboards.
- Trading/gifting: server-owned sessions, locked offers, double confirmation.
- Leaderboards: reward participation as well as mastery.
- Commendations: lightweight positive feedback after co-op play.

## Safety

- Validate all player-to-player value exchange on the server.
- Add rate limits for invite, gift, and trade requests.
- Add audit logs for valuable exchanges.
- Avoid designs that enable harassment, spam, or coercive monetization.

## MCP Workflow

1. Search for social, trade, party, leaderboard, and group scripts.
2. Read server and client code before edits.
3. Inspect remotes and UI.
4. Patch with `multi_edit`.
5. Playtest with available players or simulate state with `execute_luau`.
6. Check `get_console_output`.

## Output

Return:

- Social loop.
- Server authority and abuse checks.
- UX surfaces.
- Retention goal.
- Verification steps.

## Next

Secure any player-to-player value exchange (trading, gifting) with `roblox-security-economy`, then verify the social flow with `roblox-playtest-qa`.




# roblox-studio-workflow

> Source file: `sources/roblox/production/roblox-studio-workflow/SKILL.md`


---
name: roblox-studio-workflow
description: Use Roblox Studio MCP safely and productively from Claude. Use when connecting to Studio, inspecting a Roblox place, editing scripts or instances, inserting assets, generating models/materials, or playtesting through MCP tools.
---

# Roblox Studio Workflow

## Purpose

Use this skill when work needs the local `Roblox_Studio` MCP server. Keep the loop grounded in the live Studio session: connect, inspect, read, edit, playtest, and check output.

## Start Every Roblox MCP Session

1. Run `list_roblox_studios` first.
2. If more than one Studio is open, use `set_active_studio` before making changes.
3. Run `get_studio_state` to confirm play state and available DataModel types.
4. If the place has a `ROADMAP.md` or project instruction file, read it before deciding what to build next.

## Tool Loading

If MCP tools are deferred in the current Claude session, use Tool Search to select the exact `mcp__Roblox_Studio__<tool>` names needed before calling them.

## Code Change Rule

For scripts, follow this sequence:

1. Locate with `script_search` or `script_grep`.
2. Read the target with `script_read`.
3. Edit with `multi_edit`.
4. Playtest with `start_stop_play`.
5. Check `get_console_output`.

Never edit a Roblox script you have not read in the current task context.

## Instance And World Changes

- Use `search_game_tree` to find relevant objects.
- Use `inspect_instance` before changing a specific object or hierarchy.
- Use `execute_luau` for small targeted queries, scene setup, or one-off validation.
- Prefer server-side validation and authoritative server logic for currency, inventory, purchases, item grants, and progression.

## Assets

- Search existing assets first with `search_asset`.
- Insert third-party Creator Store or inventory assets with `insert_asset` only into a controlled location first.
- Run `roblox-creator-store-security-audit` after importing any third-party model, package, gameplay asset, UI asset, or plugin-like asset before trusting it or leaving scripts enabled.
- Generate only when marketplace or inventory assets do not fit:
  - `generate_mesh` for one custom mesh.
  - `generate_material` for a surface look.
  - `generate_procedural_model` for configurable primitive-built models.
- Use `store_image` or `upload_image` when local or web images need to become Roblox-ready assets.

## Playtesting

- Use `start_stop_play` for live verification.
- Use `character_navigation`, `user_keyboard_input`, and `user_mouse_input` to exercise gameplay and UI.
- Use `screen_capture` to verify visual state.
- Always check `get_console_output` after a playtest.

## Roadmap Discipline

Only mark roadmap items complete after implementation, testing, and explicit human approval. Use an awaiting-approval marker when a feature is built and tested but not yet approved.

## Next

With Studio connected, move to the task at hand — usually `roblox-luau-architecture` for code, `roblox-ui-implementation` for UI, or `roblox-debugging-bugfix` for a bug. Use `roblox-game-development-lifecycle` if you are unsure what to work on.




# roblox-to-issues

> Source file: `sources/roblox/production/roblox-to-issues/SKILL.md`


---
name: roblox-to-issues
description: Break a Roblox game PRD, roadmap, or plan into small independently-playtestable vertical slices instead of building the whole game at once. Use when the user wants to turn a concept or PRD into buildable tickets, split work into slices, plan what to build next, or stop Claude from trying to build an entire game in one pass. Each slice cuts through client, server, remotes, data, and UI for one small player-facing capability, verified with a Studio playtest.
---

# Roblox → Issues (Vertical Slices)

Break a plan into small issues that are each **buildable and playtestable on their own**. This is the antidote to "build the whole game in one go, everything half-broken."

The tracker location and label vocabulary should have been provided to you in `CLAUDE.md` / `docs/agents/`. If not, run `setup-roblox-skills`. Slices publish either as GitHub issues (`gh`) or as markdown files under `roadmap/<feature-slug>/slices/` — whichever the setup configured. In all cases, keep `ROADMAP.md` as the human-readable index.

## What a Roblox vertical slice is

A **tracer bullet**: the thinnest end-to-end path that a player can actually feel, cutting through **every layer it touches** — client input, server authority, remotes, DataStore, and UI — not one horizontal layer.

- **Right (vertical):** "Player taps the ore, server grants 1 coin, HUD shows the new balance, balance survives rejoin." Touches input + remote + server + data + UI. Playable.
- **Wrong (horizontal):** "Build the entire economy module." / "Build all the UI." Nothing is playable until everything is done — exactly the failure we are avoiding.

### Slice rules

- Each slice delivers one narrow but **complete** player-facing capability.
- Each slice is **verifiable in a Studio playtest** on its own (this is the acceptance signal).
- Prefer many thin slices over a few thick ones. If a slice can't be playtested in isolation, split it.
- Valuable state (currency, inventory, purchases, rewards, progression) is **server-authoritative from the first slice** — never a client-trust shortcut you plan to fix later.
- The **first slice is the tracer bullet**: the smallest thing that proves the core loop end-to-end (one action → one reward → one visible next goal). Build it before anything else.

### Slice types

- **AFK** — can be built and verified without a human decision. Prefer these.
- **HITL** — needs a human: a design approval, a balance judgment call, a Studio action only the user can take. UI slices are **HITL until an approved UI design artifact exists** (see `roblox-game-ux`); if UI design is missing, create a design-approval slice first and block the UI slice on it.

## Process

### 1. Gather context

Work from the PRD / conversation. If the user passes a reference (issue number, `ROADMAP.md` line, or file path), read it fully. Connect via `roblox-studio-workflow` if you need to see current place state. Use the game's own vocabulary.

### 2. Draft the slices

Order them so the **core loop tracer bullet is slice 1**, then layer capability outward (persistence → progression → social → monetization → polish). Each later slice should build on a slice that is already playable.

### 3. Quiz the user

Present the breakdown as a numbered list. For each slice show:

- **Title** — short, player-facing.
- **Type** — AFK / HITL.
- **Blocked by** — which slices must ship first.
- **Playtest check** — the exact in-Studio action that proves it works.
- **Server-authoritative?** — yes/no and which state it protects.

Ask: is the granularity right (too coarse / too fine)? Are dependencies correct? Should any slice split further? Are HITL/AFK correct? Iterate until approved.

### 4. Publish

Publish each approved slice to the configured tracker with the `needs-triage` label/status, blockers first so you can reference real IDs. Mirror each slice as a checkbox in `ROADMAP.md` using the pack's convention: `[ ]` not started, `[~]` built and tested but awaiting approval, `[x]` only after build + playtest + explicit human approval.

<slice-template>
## What to build

The end-to-end player-facing behavior for this slice. Describe what the player does and what the server does — not a layer-by-layer implementation.

## Layers touched

- Client: ...
- Server (authoritative): ...
- Remotes: ...
- Data / persistence: ...
- UI: ...

## Playtest check (acceptance)

- [ ] In a Studio playtest, <exact action> produces <exact result>.
- [ ] Valuable state is server-validated and survives rejoin (if applicable).
- [ ] No new console errors.
- [ ] Mobile: readable and tappable on a phone-sized viewport (if UI).

## UI design artifact

For UI slices: link the approved artifact (see `roblox-game-ux`) or "blocked on UI design approval".

## Blocked by

Reference the blocking slice, or "None — can start immediately".
</slice-template>

Do NOT close or modify a parent PRD/issue.

## Next

Run **`roblox-triage`** to sort the slices and mark which are ready to build, then build each slice with its phase specialist (e.g. `roblox-luau-architecture`, `roblox-combat-systems`, `roblox-ui-implementation`, `roblox-datastore-persistence`) and verify with `roblox-playtest-qa`. Keep `roblox-game-development-lifecycle` as the umbrella that decides slice order.




# roblox-to-prd

> Source file: `sources/roblox/production/roblox-to-prd/SKILL.md`


---
name: roblox-to-prd
description: Turn a Roblox game concept or the current conversation into a short, buildable PRD (game design brief) and publish it to the project tracker. Use when the user wants to lock a chosen concept into a spec before building, write a design brief, or create a PRD for a Roblox game or feature. Pairs with roblox-to-issues, which slices the PRD into vertical slices so the game is built one playable piece at a time instead of all at once.
---

# Roblox → PRD

Turn what is already decided into a concise, buildable **game design brief (PRD)**. Do NOT interview the user from scratch — synthesize the concept, conversation, and place state you already have. If the concept has not been pressure-tested yet, run `roblox-game-ideas` (grilling mode) first.

The tracker location and label vocabulary should have been provided to you in `CLAUDE.md` / `docs/agents/`. If not, run `setup-roblox-skills`.

## Why this exists

The single biggest failure mode in AI-built Roblox games is trying to build the whole game in one pass, which leaves everything half-working. A PRD is the contract that a later step (`roblox-to-issues`) slices into small, independently playtestable pieces. Keep it tight: enough to slice, not a novel.

## Process

1. **Read the current state.** Connect through `roblox-studio-workflow` if a place exists. Read `ROADMAP.md` if present. Use the game's own vocabulary consistently (currency names, entity names, zone names).

2. **Sketch the systems, not the whole game.** List the major server-authoritative systems and client controllers this concept needs (core loop, economy, save/load, progression, social, UI surfaces). Flag which hold **valuable state** (currency, inventory, purchases, rewards, progression) — those must be server-authoritative. Confirm the system list matches the user's expectation before writing.

3. **Handle UI up front.** If the concept has meaningful UI, note whether a Roblox UI design artifact exists yet (see `roblox-game-ux`). If not, record an explicit **design step** rather than treating UI as ready to build.

4. **Write the PRD** using the template, then publish it to the tracker with the `needs-triage` label/status so it enters the normal flow.

<prd-template>

## Player Promise

What the player gets, in their words. One or two sentences.

## Core Loop

The single repeating loop, start to reward to next goal. Name the first fun action and how fast it happens (target: 10–30 seconds).

## First Session

What the first 30–60 seconds look like: spawn, first action, first reward, first visible goal.

## Systems To Build

A list of the server-authoritative systems and client controllers. For each: one line on what it does and whether it holds valuable state (server-authoritative) or is client-side presentation.

## Player Stories

A numbered list, format: "As a player, I want <capability>, so that <benefit>." Cover the core loop, progression, social, monetization, and mobile paths. Extensive but plain.

## Economy & Monetization

Currency sources and sinks, what is sold (passes, developer products, cosmetics), and the anti-pay-to-win rule for this game. Write "None yet" if pre-monetization.

## Persistence

What must survive rejoin/shutdown (currency, inventory, progression, settings) and what is session-only.

## UI & Design

Which surfaces need a UI design artifact (HUD, shop, reward, menus) and whether that artifact exists and is approved. For non-UI PRDs, write "No UI design step required."

## Mobile & Performance Targets

Mobile-first expectations (touch targets, readability, safe areas) and any frame-rate/instance budgets.

## Out Of Scope

What this PRD deliberately does not cover, so slicing stays focused.

## Risks

The top 1–3 risks and how each is checked (usually a Studio playtest).

</prd-template>

## Next

Hand the published PRD to **`roblox-to-issues`** to break it into small, playtestable vertical slices. If the PRD flagged UI work, run **`roblox-game-ux`** to produce and approve the UI design artifact before UI slices become buildable.




# roblox-triage

> Source file: `sources/roblox/production/roblox-triage/SKILL.md`


---
name: roblox-triage
description: Triage Roblox game slices and bug reports through a small state machine so only fully-specified, playtestable work gets built. Use when the user wants to review incoming slices or bugs, decide what to build next, prepare a slice for building, mark work ready, or manage the roadmap/issue workflow. Keeps Claude from picking up vague, half-specified work and building the wrong thing.
---

# Roblox Triage

Move slices and bug reports through a small state machine so that anything marked "ready to build" is actually specified enough to build in one focused pass — and playtestable when done.

The tracker location and label vocabulary should have been provided to you in `CLAUDE.md` / `docs/agents/`. If not, run `setup-roblox-skills`. If the tracker is GitHub, prefix any AI-written comment with `> *Generated by AI during triage.*`.

## Reference

- [BUILD-BRIEF.md](BUILD-BRIEF.md) — how to write a durable build brief for a `ready-to-build` slice.

## Roles

Two **category** roles:

- `bug` — something is broken in the place.
- `enhancement` — a new slice / capability.

Five **state** roles:

- `needs-triage` — not yet evaluated.
- `needs-info` — waiting on the user for a decision or detail.
- `ready-to-build` — fully specified; an agent can build it in one pass with no missing context.
- `needs-human` — needs the user (a Studio action, a design call, a balance judgment, a purchase test).
- `wontfix` — will not be actioned.

Every triaged item carries exactly one category and one state role. These are canonical names; the actual label/status strings are in `docs/agents/triage-labels.md`.

Normal flow: `needs-triage` → (`needs-info` ↔ `needs-triage`) → `ready-to-build` / `needs-human` / `wontfix`. The user can override; flag anything unusual and ask first.

## UI design gate

A slice that changes user-facing UI cannot become `ready-to-build` until an **approved Roblox UI design artifact** exists for it (see `roblox-game-ux` for what that artifact contains: layout, states, and mobile/tablet/desktop behavior, marked `Status: approved`). If it is missing or still draft, the slice becomes `needs-human` with a note that it needs the UI design step first.

## Invocation

The user invokes this in natural language: "what should we build next?", "triage this bug", "is this slice ready?", "mark the coin-pickup slice ready to build". Interpret and act.

## Show what needs attention

Present three buckets, oldest first: **untriaged**, **`needs-triage`**, and **`needs-info` with new user input**. Show a one-line summary each and let the user pick.

## Triage one item

1. **Gather context.** Read the item fully (and prior triage notes so you don't re-ask). Connect via `roblox-studio-workflow` and inspect the relevant scripts/instances. For UI items, check the design artifact.
2. **Recommend.** State your category + state recommendation with reasoning and a short summary of the relevant place state. Wait for direction.
3. **Reproduce (bugs only).** Before anything else, try to reproduce in a Studio playtest and read `get_console_output`. A confirmed repro (with the failing code path) makes a far stronger build brief; no repro is a strong `needs-info` signal. Hand hard bugs to `roblox-debugging-bugfix`.
4. **Sharpen (if needed).** If the item is vague, run a short grilling pass (see `roblox-game-ideas` grilling mode) to pin down the decision.
5. **Apply the outcome:**
   - `ready-to-build` — post a build brief ([BUILD-BRIEF.md](BUILD-BRIEF.md)). For UI, include the approved artifact path.
   - `needs-human` — same structure, but say why it can't be delegated.
   - `needs-info` — post triage notes: what's established, and the specific questions still open.
   - `wontfix` — brief reason; for enhancements, note why so it isn't re-suggested.

## Quick override

If the user says "mark X ready to build", trust them and apply it after checking for conflicting state roles and the UI design gate. If a UI artifact is missing, say exactly what's missing and ask for explicit override before applying `ready-to-build`.

## Next

Build the `ready-to-build` slice with its phase specialist (`roblox-luau-architecture`, `roblox-combat-systems`, `roblox-ui-implementation`, `roblox-datastore-persistence`, etc.), then verify with `roblox-playtest-qa` and `roblox-mobile-playtest`. If a bug was triaged, hand it to `roblox-debugging-bugfix`. Return to `roblox-game-development-lifecycle` to pick the next slice.




# roblox-ui-implementation

> Source file: `sources/roblox/production/roblox-ui-implementation/SKILL.md`


---
name: roblox-ui-implementation
description: Implement Roblox UI in Studio. Use for ScreenGui, HUDs, menus, mobile-safe layouts, UI state controllers, touch controls, buttons, progress bars, shop panels, reward surfaces, and verifying UI through Roblox Studio MCP.
---

# Roblox UI Implementation

## Goal

Build Roblox UI that is readable, responsive, touch-friendly, and connected to real game state without trusting the client for valuable decisions.

## Design Gate (read before building)

Do not improvise UI. Before building a non-trivial surface, read its approved design brief:

- `design/DESIGN.md` — global palette, type scale, spacing, and patterns.
- `design/features/<feature-slug>/design.md` — this surface's layout, states, and mobile/tablet/desktop behavior. It must say `Status: approved`.

If the brief is missing or still `draft`, stop and run `roblox-game-ux` to produce and approve it first (or get an explicit user override). Build every state the brief specifies — default, empty, loading, error, and permission/locked — not just the happy path, and match the mobile/tablet/desktop behavior it describes.

## Architecture

- Keep UI construction and state updates in client-side controllers.
- Keep reward, purchase, inventory, and currency decisions on the server.
- Put shared UI constants or formatting helpers in `ReplicatedStorage`.
- Use remotes to request actions, not to grant value directly.
- Separate HUD state, menu state, notification state, and input handling when the UI grows.

## Layout Rules

- Design phone-first.
- Use `UIScale`, constraints, and anchors deliberately.
- Keep important buttons away from corners and system gesture zones.
- Use large tap targets and clear pressed/disabled/loading states.
- Avoid text that can overflow in small buttons or compact panels.
- Keep core HUD visible without blocking the playfield.

## Common Surfaces

- HUD: objective, currency, health/energy, progress, next reward.
- Upgrade panel: current value, next value, cost, affordability.
- Shop: optional offers, clear benefit, no first-session pressure.
- Rewards: short celebration, visible delta, next goal.
- Settings: audio, graphics/performance, input preferences.

## MCP Build Workflow

1. Locate UI scripts and GUI instances with `script_search`, `script_grep`, and `search_game_tree`.
2. Read scripts with `script_read` and inspect GUI instances with `inspect_instance`.
3. Use `multi_edit` for code changes or `execute_luau` for targeted GUI construction.
4. Use `start_stop_play`, `user_mouse_input`, `user_keyboard_input`, and `screen_capture` to verify.
5. Check `get_console_output`.

## Verification

Confirm:

- Text fits on mobile-sized screens.
- Buttons have obvious affordances and state.
- UI does not block first action.
- Valuable actions are server-validated.
- The built surface matches the approved design brief across mobile, tablet, and desktop, including empty/loading/error states.
- No new console errors.

## Next

Verify the surface with `roblox-mobile-playtest` and `roblox-playtest-qa`. If the UI drove new server actions, review the trust boundary with `roblox-security-economy`. Return to `roblox-to-issues` / `roblox-game-development-lifecycle` for the next slice.




# roblox-world-level-design

> Source file: `sources/roblox/production/roblox-world-level-design/SKILL.md`


---
name: roblox-world-level-design
description: Design Roblox worlds, levels, hubs, zones, biomes, obbies, arenas, and exploration spaces. Use for spatial layout, landmarks, player flow, spawn design, objective placement, onboarding paths, traversal, sightlines, social spaces, performance-aware world layout, and guiding players without text.
---

# Roblox World Level Design

## Goal

Build spaces that guide players naturally, support the core loop, and feel good on mobile.

## Spatial Flow

Design for:

- Spawn facing the first objective or landmark.
- First action reachable within 10-30 seconds.
- Clear routes using shape, color, lighting, motion, and landmarks.
- Short loops that bring players back to rewards, upgrades, or social areas.
- New zones that visibly tease future goals.
- Safe space before challenge space.

## Landmarks And Readability

- Give each zone a readable silhouette and color identity.
- Use tall or distinct landmarks to orient players.
- Keep important interactables visually louder than decoration.
- Avoid clutter that hides objectives or enemies.
- Make paths understandable without walls of text.

## Gameplay Placement

Place:

- Objectives where players naturally look and move.
- Rewards immediately after effort.
- Shops and upgrades near loop return points.
- Social spaces where players can show progress.
- Bosses or challenges after preparation cues.
- Hidden secrets off the main path, not on the onboarding path.

## Performance-Aware Layout

- Stream or stage distant content when possible.
- Avoid over-dense prop clusters in the first playable area.
- Keep expensive particles, transparency, physics, and lights intentional.
- Use occlusion, terrain shape, and zone gates to control visual complexity.

## MCP Workflow

1. Inspect the world with `search_game_tree`, `inspect_instance`, and `screen_capture`.
2. Use `character_navigation` during Play mode to test routes and first-action time.
3. Use `execute_luau` for measurements, markers, or layout adjustments.
4. Playtest after layout changes and check `get_console_output`.

## Output

Return:

- Player path.
- Landmarks and guidance cues.
- Objective and reward placement.
- Social space plan.
- Mobile and performance risks.
- Playtest checks.

## Next

Check the layout's cost with `roblox-performance-optimization`, and confirm player flow and first-action clarity with `roblox-game-ux` and `roblox-playtest-qa`.




# setup-roblox-skills

> Source file: `sources/roblox/production/setup-roblox-skills/SKILL.md`


---
name: setup-roblox-skills
description: Bootstrap the Roblox skill pack in a game project by injecting a `## Roblox Skills` block into CLAUDE.md — the full game-development lifecycle map, every skill's purpose, use case, and trigger words, and the next-skill routing so each skill ends by telling the user what to run next. Also records the project's tracker (GitHub issues or local roadmap), triage labels, and UI design artifact layout. Run once when setting up a Roblox project, or if the skills seem to be missing lifecycle, tracker, label, or routing context.
disable-model-invocation: true
---

# Setup Roblox Skills

Wire the Roblox skill pack into a specific game project so every skill knows the lifecycle, its neighbors, and where this project tracks work — and so **each skill ends by suggesting what to run next.**

This is a prompt-driven skill, not a script. Explore, ask a few short questions, confirm, then write.

**The tracker is for planning, not code.** The game's Luau code and instances live in the Roblox cloud experience and are edited through Studio MCP (`roblox-studio-workflow`) — never committed to Git. Git / the tracker holds only planning artifacts: `ROADMAP.md`, PRDs, slices, and UI design briefs. Make this explicit when setting up.

## What it writes

1. A **`## Roblox Skills`** block in the project's `CLAUDE.md`, containing:
   - the game-development **lifecycle map** (phases → which skills run in each),
   - the **skill catalog** — every skill's one-line purpose, *use when*, and *trigger words*,
   - the **next-skill routing** convention: at the end of any skill, tell the user which skill to run next.
   The canonical block is [claude-block.md](claude-block.md) — inject it verbatim (trimming any skill folders this project doesn't have installed).
2. `docs/agents/` config files: the tracker, the triage labels, and the UI design artifact layout.

## Process

### 1. Explore

Read what already exists — don't assume:

- `git remote -v` — is this game project a GitHub repo?
- `CLAUDE.md` at the root — does it exist? Is there already a `## Roblox Skills` block?
- `ROADMAP.md`, `roadmap/`, `.roblox/` — is a local roadmap/tracker convention already in use?
- `docs/agents/` — did a prior run already write config?
- `design/` — do any UI design briefs already exist?

### 2. Ask (one at a time)

Assume the user may be new to this. Give a one-line explainer, then the choices and the default.

**A — Where is work tracked?** Slices from `roblox-to-issues` and bugs from `roblox-triage` need a home.

- **Local roadmap (default, Studio-first)** — `ROADMAP.md` as the index plus markdown files under `roadmap/<feature-slug>/`. Best for solo devs working in Studio without a Git remote. Seed from [tracker-local.md](tracker-local.md).
- **GitHub issues** — issues live in the project's GitHub repo via the `gh` CLI. Propose this if a GitHub remote exists. Seed from [tracker-github.md](tracker-github.md).
- **Other** (Trello, Notion, etc.) — the user describes it in a sentence; record as prose.

**B — Triage labels.** The five canonical states (`needs-triage`, `needs-info`, `ready-to-build`, `needs-human`, `wontfix`) plus categories (`bug`, `enhancement`). Defaults equal their names; ask only if the user already uses different strings. Seed from [triage-labels.md](triage-labels.md).

**C — UI design artifacts.** UI slices can't be built until an approved design brief exists (see `roblox-game-ux`). Confirm the layout (default: markdown briefs under `design/features/<feature-slug>/`, optionally with reference images/screenshots — Roblox UI is built in Studio, so these are specs, not HTML stylekits). Seed from [design-artifacts.md](design-artifacts.md).

### 3. Confirm

Show the user a draft of the `## Roblox Skills` block and the `docs/agents/*.md` files. Let them edit before writing.

### 4. Write

- If `CLAUDE.md` exists, edit it; if not, ask before creating one (don't also create `AGENTS.md` if the user prefers that — edit whichever they choose).
- If a `## Roblox Skills` block already exists, **update it in place** — don't append a duplicate, and don't clobber surrounding sections.
- Inject the block from [claude-block.md](claude-block.md). Omit any skill whose folder isn't installed here rather than inventing it.
- Write `docs/agents/tracker.md`, `docs/agents/triage-labels.md`, and `docs/agents/design.md` from the chosen seed files.

### 5. Done

Tell the user setup is complete, that every Roblox skill will now read this block for lifecycle and routing, and that they can edit `docs/agents/*.md` later without re-running this skill.

## Next

Start (or resume) the game with **`roblox-game-development-lifecycle`**, which reads this block to find the current phase and route to the right specialist. For a brand-new game, go to **`roblox-game-ideas`**.




# write-a-skill

> Source file: `sources/roblox/production/write-a-skill/SKILL.md`


---
name: write-a-skill
description: Create new agent skills with proper structure, progressive disclosure, and bundled resources. Use when user wants to create, write, or build a new skill.
---

# Writing Skills

## Process

1. **Gather requirements** - ask user about:
   - What task/domain does the skill cover?
   - What specific use cases should it handle?
   - Does it need executable scripts or just instructions?
   - Any reference materials to include?

2. **Draft the skill** - create:
   - SKILL.md with concise instructions
   - Additional reference files if content exceeds 500 lines
   - Utility scripts if deterministic operations needed

3. **Review with user** - present draft and ask:
   - Does this cover your use cases?
   - Anything missing or unclear?
   - Should any section be more/less detailed?

## Skill Structure

```
skill-name/
├── SKILL.md           # Main instructions (required)
├── REFERENCE.md       # Detailed docs (if needed)
├── EXAMPLES.md        # Usage examples (if needed)
└── scripts/           # Utility scripts (if needed)
    └── helper.js
```

## SKILL.md Template

```md
---
name: skill-name
description: Brief description of capability. Use when [specific triggers].
---

# Skill Name

## Quick start

[Minimal working example]

## Workflows

[Step-by-step processes with checklists for complex tasks]

## Advanced features

[Link to separate files: See [REFERENCE.md](REFERENCE.md)]
```

## Description Requirements

The description is **the only thing your agent sees** when deciding which skill to load. It's surfaced in the system prompt alongside all other installed skills. Your agent reads these descriptions and picks the relevant skill based on the user's request.

**Goal**: Give your agent just enough info to know:

1. What capability this skill provides
2. When/why to trigger it (specific keywords, contexts, file types)

**Format**:

- Max 1024 chars
- Write in third person
- First sentence: what it does
- Second sentence: "Use when [specific triggers]"

**Good example**:

```
Extract text and tables from PDF files, fill forms, merge documents. Use when working with PDF files or when user mentions PDFs, forms, or document extraction.
```

**Bad example**:

```
Helps with documents.
```

The bad example gives your agent no way to distinguish this from other document skills.

## When to Add Scripts

Add utility scripts when:

- Operation is deterministic (validation, formatting)
- Same code would be generated repeatedly
- Errors need explicit handling

Scripts save tokens and improve reliability vs generated code.

## When to Split Files

Split into separate files when:

- SKILL.md exceeds 100 lines
- Content has distinct domains (finance vs sales schemas)
- Advanced features are rarely needed

## Review Checklist

After drafting, verify:

- [ ] Description includes triggers ("Use when...")
- [ ] SKILL.md under 100 lines
- [ ] No time-sensitive info
- [ ] Consistent terminology
- [ ] Concrete examples included
- [ ] References one level deep

## Next

After creating the skill, register it in the project's routing block by running `setup-roblox-skills` so Claude knows its purpose, use case, and trigger words.




# zoom-out

> Source file: `sources/roblox/production/zoom-out/SKILL.md`


---
name: zoom-out
description: Tell the agent to zoom out and give broader context or a higher-level perspective. Use when you're unfamiliar with a section of code or need to understand how it fits into the bigger picture.
disable-model-invocation: true
---

I don't know this area of code well. Go up a layer of abstraction. Give me a map of all the relevant modules and callers, using the project's domain glossary vocabulary.

## Next

With the map in hand, dive into the specific system using its skill — usually `roblox-luau-architecture` for code structure, or the relevant gameplay, economy, or UI skill for that subsystem.

