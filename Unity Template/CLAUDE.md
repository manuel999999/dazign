# <Game name>

<One paragraph: what the game is, the genre, the target platforms, and the orientation and
reference resolution.>

Built with **Unity <6000.x.y>, <URP 2D>, C#**. The game scene is
`Assets/_projectAssets/Scenes/<GameScene>.unity`. <List the other scenes and the build order.>

**The working name and the release name can differ.** The project, folder, namespace and assembly
names keep the working name: don't rename code when the store name changes.

**The design lives in the design folder** (`/Users/SpaceSheep/Documents/Space Sheep/Clode/Games/<Game>/`).
The design doc is the source of truth for rules and features. It marks open questions **TBD** and
Claude's ideas as *Draft* or *Suggested*: never build a TBD or Suggested rule as if the user had
decided it. Ask, or build it behind a data value that is easy to change, and say so.

**Where things are:**

| What | Where |
|---|---|
| Design doc | `<design folder>/Game_Design_Document.md` |
| Source art | `<e.g. a .pen file, or *.aseprite files in the design folder>` |
| UI mockups | `<e.g. a .fig in the design folder (OpenPencil), or frames in the .pen file>` |
| Unity project | `/Users/SpaceSheep/Documents/Unity/Personal/<repo-folder>` (git repo) |
| Code notes (in place of code comments) | `Docs/CodeNotes.md` in the Unity project |

**Source files stay outside `Assets/`; only exports go into the Unity project.** Never edit an
exported or generated file (a cut PNG, a generated `.asset`): change the source and re-export.

**Keep secrets and store identifiers out of this file**: keystores and their passwords, store and
console ids, ad unit ids, analytics project ids, API keys, account emails. Keep them in Player
Settings, an untracked file, or your own notes. This file is committed and read by every session.

---

## Keeping this file current: read this first

**This file is the handover between sessions. After making changes, update it in the same session,
before reporting the work as done.** A future session starts with nothing but this file, so
anything left out is lost.

Update it when you:

- **Add, rename, move or delete a system, component, interface, event or asset**: fix the scene
  map, the prefab map and the system's note.
- **Change a seam**: the `Initialize()` chain, what a pool injects, how events are shaped.
- **Make a non-obvious decision**: record the *why*, not just the what.
- **Hit a trap that cost you time**: add it to **Gotchas**. It is the most valuable section here.
- **Finish or abandon a feature**: keep **Not built yet** honest.

Don't record: routine bug fixes with no lasting lesson, tuning values (they live in the inspector
or in data files), or anything plain from the code or git history. **Edit sections in place
rather than appending a changelog**: this file describes how the project *is*. Prune anything that
has become untrue.

**Say who decided what.** Mark a choice as the user's or as ours, and mark anything unverified
("unplayed on a phone", "unseen in a screenshot", "by arithmetic, not measured"). A later session
must be able to tell a decision from a guess.

If you are unsure whether a change deserves an entry, write a short one.

---

## Project setup

### Checklist (new projects)

Settle these first, then fill in the table below:

- **Company and product name** (Player Settings). **Set them before anything is saved**:
  `Application.persistentDataPath` is built from both, so renaming either starts on a fresh save.
- **The Android application id and the release keystore.** Free to change until the first upload
  to Play Console, **never after**. Every upload must be signed with the same key; the keystore's
  file name doesn't matter.
- **Orientation**: lock it (`UIOrientation`, the other rotations off). Keep
  `androidRenderOutsideSafeArea` **true**: the game fills the display and only the UI is inset.
- **Render pipeline and 2D sorting.** For a top-down or front-facing 2D field, set the 2D
  renderer's transparency sort mode to **CustomAxis (0, 1, 0)** so sprites sort by Y without
  per-object sorting orders.
- **Doge, the in-house helper package: required in every project** (see **Doge** under
  **Architecture**). Copy `Assets/Doge/` in, with its `.meta` files, before writing the first
  script, and note its version in the table below.
- **DOTween: remind the user to import it** (see **DOTween** under **Architecture**). Claude
  cannot install it; the user gets it from the Asset Store or Demigiant's site.
- **Input**: decide between polling `Pointer.current` and an action asset. Delete Unity's template
  `InputSystem_Actions.inputactions` if nothing uses it, so nobody wires into it by mistake.
- **Assembly definitions** from the first script (see **Architecture**).
- **UI system**: UI Toolkit by default. If the game needs something it can't do, discuss it with
  the user first (see **UI**).
- **UI scale**: one `PanelSettings` asset with `ScaleWithScreenSize`, a reference resolution in
  the game's aspect, and a screen match mode chosen on purpose (see **UI**).
- **Texture compression**: an Android override (ASTC 6x6 is a good default) on sprites.
- **Enter Play Mode options**: if domain reload is ever disabled, every static needs a
  `[RuntimeInitializeOnLoadMethod(SubsystemRegistration)]` reset. Write those resets anyway.
- **Scenes**: ask the user whether to use the standard layout before building the first one
  (see **Scenes: ask before building one**). Then put the scenes in the build list, in order. A
  scene reloaded by build index must stay in it.
- **Version control**: `git init` with Unity's `.gitignore`. Commit every `.meta`.

| Setting | Value | Why |
|---|---|---|
| Unity version | <6000.x.y> | |
| Doge version | <e.g. 1.10.2, from `Assets/Doge/README.md`> | |
| DOTween | <imported, version / not yet: the user was reminded on <date>> | |
| Render pipeline | <URP 2D> | |
| Orientation | <portrait / landscape> | |
| Game resolution (design) | <e.g. 1080x1920> | |
| UI system | <UI Toolkit; note any agreed exception> | |
| UI reference resolution / match | <e.g. 810x1440, Expand> | |
| Camera | <orthographic, size N> | |
| Minimum target device | <oldest phone to support> | |
| Platforms | <Android / iOS> | |

### Folder layout

```
<repo>/
├── Assets/
│   ├── _project/Scripts/      # assembly <Game>: all gameplay, one folder per feature
│   │   ├── Scriptables/       # ScriptableObject types
│   │   ├── Serializables/     # plain [Serializable] data classes
│   │   └── Utility/
│   ├── _projectShared/        # assembly <Game>.Shared: interfaces, enums, shared data
│   │   └── Enums/             # EVERY project enum lives here
│   ├── _projectEvents/        # assembly <Game>.Events: static events
│   ├── _projectAssets/        # Scenes/ Prefabs/ Sprites/ Audio/ Fonts/ Scriptables/ Shaders/ UI/
│   ├── _projectDefaults/      # pipeline and renderer settings
│   ├── _projectDebugging/     # assembly <Game>.Debugging: editor-only debug tools
│   ├── Doge/                  # assembly Doge: in-house helpers, required, never edited here
│   ├── Plugins/
│   └── <third-party folders>  # don't edit
├── Tools/                     # Node tooling and run_script sources: never imported by Unity
├── Docs/CodeNotes.md          # what would have been code comments (see "Code notes")
└── .claude/prompts/           # one plan per larger change (see "How work is done")
```

The `_project…` prefix sorts our folders above third-party ones. Generated output under `Tools/`
(`out/`, `export/`, `dist/`, `node_modules/`) is gitignored: the generators are the committed
artefact, and the copies under `Assets/` are the ones that ship.

---

## Working in this project

### Unity CLI

A Unity Editor is normally connected and drivable from the terminal:

```bash
unity command <name> --json --no-banner [--flag value]
unity command --query <text> --detail full --json   # discover commands and their parameters
```

**Do prefab, scene and asset work through the Editor, never by hand-editing `.prefab`, `.unity`,
`.asset` or `.meta` YAML.** The reliable tool is `run_script`, which compiles a `.cs` file from
*outside* `Assets/` and runs a static entry point without triggering an asset import:

```bash
unity command run_script --json --no-banner --file /abs/path/Foo.cs --entry Foo.Run --args '[12]'
```

Useful commands: `recompile` + `recompile_status`, `console`, `clear_console`, `eval`,
`eval_file`, `editor_play` / `editor_stop`, `capture_game_view`, `menu`, `set_autotick`.

- **`run_script` is for edit-mode asset work; `eval` is for asking a running game.** `run_script`
  ends play mode.
- **Keep build scripts in `Tools/` and make them safe to re-run.** A `run_script` that builds
  assets from a data file is the project's record of how those assets were made.

### `!OP`: OpenPencil, and mockups first

**`!OP` is the user's shorthand for OpenPencil**, the mockup tool, and its MCP tools
(`openpencil`). "Do it in !OP", "check !OP" and "!OP first" all mean: work in OpenPencil.

**A big change or a chunk of UI is mocked up in OpenPencil before any of it is built.** That
covers a new screen, window or panel, a new HUD area, a rework of an existing layout, and any
feature whose look or flow the user has not seen yet. The order is:

1. Draw the mockup in OpenPencil, at the game's resolution, with a few options when the look is
   open.
2. Show it to the user and wait for their pick or their changes.
3. Build what was approved, and record the pick in this file (see **UI art source**).

**Don't build UI from a description alone, and don't skip the mockup to save time.** Small
changes need none: a text or colour change, a spacing fix, a new row in a list that already has
a look, a bug fix.

**If the OpenPencil tools are missing or fail to connect, stop and ask the user to open
OpenPencil** (and the mockup file), then try again. Don't fall back to building the UI without a
mockup, and don't switch to another design tool unasked.

Working in OpenPencil:

- Mockups live in `<the .fig file, see "Where things are">`. **Draw natively, not by importing
  SVG**: `render` with JSX (`Frame`, `Rectangle`, `Ellipse`, `Text`; props like `w`, `h`, `x`,
  `y`, `bg`, `color`, `size`, `weight`, `rounded`, `stroke`, `strokeWidth`, `opacity`,
  `flex="row|col"`, `gap`, `p`, `items`, `justify`, `grow`, `w="fill"`).
- What doesn't work: dashed strokes, and `align` on Text (centre text with an auto-layout parent
  frame). Inline `<svg>` inside `render` comes out at the wrong scale. For lines and arrows,
  `import_svg` into a temporary spot, reparent the group into a native transparent frame, then
  delete the import wrapper (it carries a white fill).
- Draw at the game's resolution (`<e.g. 1080x1920>`), on an 8 px grid, text 20 px and up, text
  contrast 4.5:1 or better. Run `describe` to check for warnings.
- Give layers clear, unique names (`Card - Cannon (selected)`, `Row 2 - Buy button`).
- Every number, name and label in a mockup is a placeholder unless the user said otherwise.
- Don't export images unless the user asks.

### Model and effort: recommend before important work

The user switches between Fable and Opus 5.5 and sometimes forgets to. **Before an important
task, say in one or two lines which model and effort level fit it, and ask whether to go on or
switch first** (`/model`). Important means: design work (a design-doc change, a system proposal,
a mockup in OpenPencil), building a feature, a big change, or a balance pass. Do the same when
the user asks which to use for a prompt. Don't ask for small or routine work, and not more than
once per task.

| Work | Model | Effort |
|---|---|---|
| Features touching many systems, design proposals, new mockup screens or flows, balance and system design, bugs that cross systems | Fable | high |
| A well-specified feature in one system, UI built from an approved mockup, revising existing mockup frames | Opus 5.5 | medium or high |
| Small fixes, tuning numbers, regenerating data, batches, exports, renames, commits | Opus 5.5 | low or medium |

The session knows its model but may not see its effort level, so ask the user what it is set to
rather than guessing.

### Code conventions (C#)

- **Always brace `if` / `else`**, even single statements. **Always write `private` explicitly.**
- `[SerializeField] private` fields are camelCase and referenced with `this.` inside methods.
  Other private fields use `_underscore`.
- Guard-clause early returns over nested conditionals.
- Wrap `Debug.Log` / `Debug.LogError` in `#if UNITY_EDITOR`.
- **No comments in C# code: they go in `Docs/CodeNotes.md` instead** (see **Code notes** below).
  No `//`, no `/* */`, no XML doc comments in project code. Third-party packages keep theirs:
  don't match them and don't strip them.
- **`ScriptableObject` types take an `SO` suffix** (`EnemyTableSO`), so a type that lives as an
  asset is recognisable at the call site.
- **One type per file, sorted by what the type *is*, not what it is *for*.** A `ScriptableObject`
  goes in its assembly's `Scriptables/` folder under a `…Scriptables` namespace; a plain
  `[Serializable]` data class goes in `Serializables/` under `…Serializables`, including one that
  was nested inside the `MonoBehaviour` that drives it.
- **Every enum lives in `_projectShared/Enums/`**, whichever assembly uses it. **Give enums
  explicit values and only append**: they are serialized as ints, in assets and in saves.
- **Namespaces track assemblies** (`<Game>`, `<Game>.Shared`, `<Game>.Events`). **Never end a
  namespace in `.Editor`**: it collides with `UnityEditor.Editor`. Use `<Game>.SaveEditor`,
  `<Game>.Debugging.Inspectors`.
- **Renaming or moving a script: move the `.cs` and its `.cs.meta` together** (`git mv` both), and
  change the file name and class name in the same pass. Assets bind to the GUID in the `.meta`,
  not to the path or type name.
- Editor-only helpers on runtime classes take a `…ForEditor` suffix and sit inside
  `#if UNITY_EDITOR`.
- `using System;` in a file makes `Random` ambiguous: qualify as `UnityEngine.Random`.

### Code notes (`Docs/CodeNotes.md`)

**What would have been a comment in the code is written in `Docs/CodeNotes.md`** (the user's
rule). The C# stays free of comments; the notes file is where a reader learns *why* the code is
the way it is. It sits outside `Assets/`, so Unity never imports it.

- **One section per script, one entry per member**, keyed by names, never by line numbers (they
  go stale on the next edit):

  ```markdown
  ## Assets/_project/Scripts/Save/GameSaveManager.cs

  ### `Flush()`
  - Writes past the throttle: a pause on mobile may be the last callback the app ever gets.

  ### `_dirty`
  - Dropped on a clear, or a write queued before the wipe would put the old values back.
  ```

- **Sections are in path order**, so a script's notes are found by its path.
- **Write what a comment would have said: the why, the trap, the thing that looks wrong and
  isn't.** Not what the code does, which the code already says. A member with nothing worth
  saying has no entry, and a script with none has no section.
- **Update it in the same change as the code.** A member renamed, moved or deleted has its entry
  renamed, moved or deleted in that edit; a script moved has its section's heading changed.
- **Read a script's section before changing the script.** The reason a line must stay is there,
  not in the file.
- **If a comment turns up in project code, move it into the notes and delete it from the code.**
- These are not comments and stay in the code: `[Tooltip]`, `[Header]` and other attributes,
  `#if` / `#region` directives, and `#pragma`.
- **This file (`CLAUDE.md`) is still the handover.** A decision that shapes a system, a seam or
  a gotcha goes here; the notes file holds what is local to one method or field.

### How work is done

Larger changes are specified as a prompt in `.claude/prompts/NN-name.md` first, then executed.
A prompt records the intent and the verification that was expected. **Prompts are a record of
what was asked for; this file is the record of what the project is now.** When a pass lands, fold
its outcome into the sections below, and note what was left unverified.

**The order for anything large: model and effort check, then an OpenPencil mockup if it touches
UI (see `!OP` above), then the prompt, then the build.**

The user playtests on a phone between sessions. **Ask what they found before starting the next
feature.**

### Verifying work

Don't judge by eye where a number is available. Examples that have worked:

- Layout and spacing: read `worldBound` / `resolvedStyle` a frame after the change.
- Audio: reflect on the player's active sources and read clip, pitch, volume and mixer group.
  You cannot hear it, so say "unheard" when a volume was set by measurement.
- Behaviour over time: a temporary editor-only probe hooked on `EditorApplication.update`
  survives between `eval` calls and can run a queue of settings in one play session.
- Rates and rolls: sample 100k+ and compare with the closed form.
- **A measurement taken in play varies a lot between sessions.** Compare only runs from the same
  session, with a reference run among them.

Always finish with: the console clean, pool counts stable, and draw calls or batching checked
when a renderer was added.

---

## Architecture

Defaults that have worked well. Drop any that don't fit the game, and record why here.

### Assemblies

| Assembly | Path | Holds |
|---|---|---|
| `<Game>` | `Assets/_project/Scripts/` | All gameplay. References Doge, Shared and Events |
| `<Game>.Shared` | `Assets/_projectShared/` | Interfaces, enums, small shared data. **References nothing** |
| `<Game>.Events` | `Assets/_projectEvents/` | Static events, built on Doge's event types. References Doge and Shared |
| `Doge` | `Assets/Doge/` | In-house helpers (see **Doge** below). Its editor scripts are `Doge.EditorScripts` |
| `<Game>.<X>.Editor` | beside the code it serves | Editor-only menus and loaders (`includePlatforms: ["Editor"]`) |
| `<Game>.Debugging` | `Assets/_projectDebugging/` | Editor-only debug tools: can never reach a build |

A type used in an interface or an event payload has to live where both sides can see it, which
usually means Shared, however tidy another home would look.

### Doge (required)

**Every project uses Doge, the user's in-house helper package** (the user's rule). It lives at
`Assets/Doge/` as one assembly, `Doge` (root namespace `Doge`), plus `Doge.EditorScripts`.

- **Installing it**: copy the whole `Assets/Doge/` folder, `.meta` files included, from the Doge
  project at `/Users/SpaceSheep/Documents/Unity/Personal/Doge`. The `.meta`s carry the GUIDs the
  assembly references bind to, so never copy the scripts without them. It needs TextMeshPro
  (the `com.unity.ugui` package). If the folder is missing from a project, stop and ask the user
  before writing code that would need it.
- **Never edit Doge inside a game project.** A fix or an addition is made in the Doge project and
  the folder copied over again, so every game stays on one version. If a game needs something
  Doge lacks, say so and ask.
- **Reach for Doge before writing a helper of our own.** What it holds:

  | Folder | What it gives |
  |---|---|
  | `Events/` | `GenericEvent<T>`, `ActionEvent`, `ParameterEvent`: the base of every project event |
  | `UIToolkit/` | `BaseDocumentControl`, `BaseView`, and the `Views/` displays (`LabelDisplay`, `ButtonDisplay`, `ImageDisplay`, `ElementDisplay`), `MediaQuery` |
  | `Common/` | `PersistenceMarker` (`DontDestroyOnLoad`), `CameraRescaler`, the `Helper.*` statics |
  | `Scenes/` | `SceneController`, `AdditiveSceneManager`, scene events |
  | `Pooling/` | `PoolAgent<T>`: **not used, see Pooling** |
  | `Collections/`, `Probability/`, `Messaging/` | asset collections, weighted rolls, message boxes |

- **Events are built on Doge's types**: see **Events** below.
- **Every UI Toolkit control derives from `BaseDocumentControl`.** Several can sit on one
  GameObject and resolve from the one `UIDocument`.
- **Pooling is the one place we don't use Doge's**: pools are `UnityEngine.Pool.ObjectPool`,
  not `PoolAgent` (decided with the user, who said to use whichever is better; see **Pooling**
  for why).
- <Record which Doge modules this project uses, and which it leaves untouched.>

### DOTween (ask the user to get it)

**DOTween is the tween library for every project it is compatible with** (the user's rule).
It is not something Claude can add: the user imports it. So:

- **At project setup, and again whenever work would use a tween and DOTween is not in the
  project, ask or remind the user to get it.** It is in the project when
  `Assets/Plugins/Demigiant/DOTween/` exists. Say what it is needed for, and wait: don't write
  a home-made tween helper or a coroutine stand-in to get round its absence, and don't write
  code against it before it is there.
- **After the import, the user runs its set-up panel** (`Tools → Demigiant → DOTween Utility
  Panel → Setup DOTween`), and has the panel create its assembly definitions. Then
  `DOTween.Modules` is referenced by each of our asmdefs that uses the audio, sprite, physics
  or UI shortcuts (see **Gotchas**).
- **"Compatible" is nearly always yes.** Raise it with the user instead of assuming when the
  project already uses another tween library, or when its Unity version or a platform it
  targets is one DOTween does not support. Check that against DOTween's own notes, not memory.
- **Where it is not the right tool even when present**: UI Toolkit animation (USS transitions
  and class flips), and floods of short-lived effects (one `Update` on their spawner). See
  **UI** and the DOTween gotchas.
- Call `DOTween.SetTweensCapacity` once at start-up, first thing in the game scene's
  initializer, sized by measurement.
- <Record here whether DOTween is in this project, its version, and the capacity set.>

### Scenes: ask before building one

**Before creating a scene, or restructuring one, ask the user whether they want it built in the
standard layout below** (the user's rule). It is the layout Slimebane shipped with. Show the
layout in the question, ask once per scene, and build nothing in the scene until they answer.
If they want something different, build that and record it in **Scene and prefab map**.

**The standard layout is two scenes and a scratch scene:**

```
LandingScene                  FIRST in the build list: the app opens on it
├── Scripts                   services that only need starting at launch
│   └── <e.g. Firebase>
├── PersistentScripts         Doge's PersistenceMarker (DontDestroyOnLoad): once per app run
│   └── <e.g. AdsInitializer, Banner, Review>
└── Scene
    ├── Main Camera           cleared to the landing screen's colour
    ├── Initialize            LandingSceneInitializer: the landing scene's Initialize() chain
    └── Landing               UIDocument + UISafeArea + LandingControl

GameScene                     second in the build list
├── Scripts                   everything with logic and nothing to draw
│   ├── Initialize            GameSceneInitializer, with the status systems as its children
│   ├── SaveManager
│   ├── AudioSettings, SfxPlayer, MusicPlayer
│   ├── Input
│   ├── HUD                   one UIDocument + every UI control + UISafeArea
│   └── <spawners and pools>
└── Scene                     everything placed in the world
    ├── Main Camera
    ├── Background
    ├── Bounds
    └── <one parent per pool>

Sandbox                       scratch scene: a camera and one prefab instance. Not in the build
```

What makes it work:

- **`Scripts` and `Scene` are the two roots of every scene**: logic under one, world objects
  under the other. The landing scene adds `PersistentScripts`.
- **The landing scene owns what belongs to the app, not to a run**: SDK start-up (analytics,
  crash reporting, ads, review) and the objects that must outlive a scene load. **Game systems
  and game state never live there**: they are in the game scene, and progress is in the save.
- **The landing control loads the game scene with `LoadSceneAsync` and holds activation** until
  the load is done *and* a minimum time has passed, with a loading bar showing the smaller of
  the two. A public `SetProgress(float)` lets anything else hold the screen (a sign-in, an SDK).
- **The game scene's initializer raises a "game scene ready" event as its last line.** Persistent
  objects listen from `Awake` and act on the **first** one only (a flag), because a reload of
  the game scene raises it again and they are still alive.
- **The game scene must work when played by itself in the Editor.** None of the persistent
  objects exist then, so anything in the game that uses one has to cope with it missing.
- **A restart of the game scene reloads it by its own build index** and does not pass through
  the landing scene. A reload is also the cleanest reset of a run: it cannot leave a pooled
  object, a coroutine or a tween behind. Anything static that must survive it is reset on
  `SubsystemRegistration`.
- **Both scenes use the same `PanelSettings` asset**, so the UI scale matches across the
  hand-over.
- Each scene has its own initializer and its own chain. A service that needs starting at launch
  joins the landing chain; a system that belongs to a run joins the game chain.

### Core seams

- **Systems are constructed, not found.** One `<Scene>Initializer.Start()` calls `Initialize()`
  on each system in dependency order and hands each its dependencies. Anything new that needs
  setup joins that chain. **Write the order here, and say why each position matters:**

  ```
  <safeArea → hud → saveManager → ... → pool → spawnManager>
  ```

  Typical load-bearing positions: the safe area before the HUD, the HUD before any status system
  (so it is listening for their first announce), the save manager before whatever reads the save.
- **Every status system announces its starting state once from `Initialize()`**, so a listener
  that came up first sees it. Events have no replay.
- **A system that needs a per-frame loop gets one `Update` for everything it moves**: never an
  `Update` per bullet, coin, number or enemy. Prefer tweens or events where nothing moves per
  frame.
- **One behaviour per concern** on a prefab, each with serialized references to its collaborators
  rather than `GetComponent` at runtime.
- **A null dependency means "feature off", not a crash**, so a bare prefab in a scratch scene
  still works.

### Events (`<Game>.Events`)

Static events, one class per area (`EventPlayer`, `EventSave`, ...), **each a Doge
`GenericEvent<T>` (with a payload) or `ActionEvent` (without)**. Coarse events, each carrying
one coherent snapshot (level *and* XP together, not two events for one change). A payload raised
tens of times a second is a struct.

- **Doge's events take `EventTypes.GenericEvents<T>`, not `Action<T>`**: an `Action` will not
  bind. Its full name, for an `eval` with no `using`s, is
  `Doge.Events.Types.EventTypes.GenericEvents<T>`.
- **They have no replay**, which is why status systems announce once from `Initialize()`.

- **Subscribe in `Awake`, unsubscribe in `OnDestroy`.** Events raised from the `Initialize()`
  chain run from `Start`.
- A save request is a *request*: the listener coalesces it, so raising it a hundred times a frame
  costs one write.

<List each event here: name, payload, who raises it and when.>

### Pooling

- **Pools are `UnityEngine.Pool.ObjectPool<T>`**, with `collectionCheck` on and an explicit
  prewarm sized for the worst case, so the pool never grows mid-play.
- **Not Doge's `PoolAgent<T>`**, compared as of Doge 1.10.2. Its `Get()` walks the whole list
  for a free object on every call, where Unity's pops a stack. It is a fixed size and returns
  null when empty. It fills itself in its own private `Start()`, outside the `Initialize()`
  chain, so nothing can be injected in order. It has no check for an object released twice. And
  `T` must be a `MonoBehaviour`, so it cannot pool an `AudioSource`. If a later Doge version
  closes those gaps, compare again before switching.
- A pool that must never grow and reuses its oldest object when full (damage numbers, effect
  sprites) is a plain array on its spawner, stepped by that spawner's one `Update`.
- **The pool injects dependencies when it creates an object**, through interfaces. Where several
  components on one prefab implement the same interface, use `GetComponents(List<T>)`:
  `TryGetComponent` silently initialises only the first.
- **Per-object state resets on spawn, never in `Awake`.**
- **Every delayed action aimed at a pooled object carries a life id** that bumps on each spawn,
  so a stale hit never lands on the object's next use.
- **Kill every tween in `OnDisable`.** A live tween on a pooled object holds a transform that is
  about to be reused.
- Anything stamped per life (a level, a flag) is stamped before the object activates, not by a
  spawn listener whose order depends on component order in the inspector.

### Data

- **Content and tuning live in `ScriptableObject`s.** The scene references a catalogue asset, so
  adding content is an asset change and never a scene edit.
- **When a tool owns the numbers, the assets are generated.** Balance lives in one file under
  `Tools/`, a simulator plays against it, a generator writes TSVs, and a `run_script` builds the
  assets. **Never hand-tune a generated asset**, and re-run the simulator after any change.
- **An `id` used as a save key is immutable once the game ships.** Free to rename before the
  first store upload, never after.
- **Art fields survive a rebuild**: a builder writes numbers and leaves inspector-set sprites and
  colours alone.
- **Currency and anything that compounds is a `long`**, end to end, and goes through one number
  formatter before it reaches a label.
- **Visual numbers are not balance.** Timings, sizes and colours live on the component or an
  asset, never in the balance file.

### Saving

- One file in `Application.persistentDataPath`, plain JSON, with a format version.
- **Write to `<name>.tmp` and promote with `File.Replace`.** Opening the live file for writing
  truncates it at once, and being killed mid-write is normal on mobile.
- **Flush on `OnApplicationPause(true)`.** `OnApplicationQuit` does not reliably run on phones.
- **Writes are coalesced** (one write per few seconds, on realtime so a pause at `timeScale = 0`
  can still save). Only a gamble the player could undo by killing the app writes at once.
- **A version bump migrates, never rejects**, in one migrator class that owns every version
  compare. A file newer than the build is left on disk untouched. Bad input is a fresh run, never
  a crash.
- **Keep a real save of each shipped version** in `Tools/SaveFixtures/`, captured before the
  bump. A hand-written fixture only proves the migration handles the file you imagined.
- **Config is never progress.** Tables ship with the build; a save holds levels and ids, and
  everything they buy is derived. Save rolled values, not seeds.
- **Per-device preferences go in `PlayerPrefs`**, not the save: volumes, panel modes, "seen it"
  flags.
- **Status systems read the loaded store directly in their own `Initialize()`**, and the save
  manager mirrors later changes from the events that fire anyway. One way to read state.

### UI (UI Toolkit)

**The UI is built in Unity UI Toolkit by default** (UXML, USS, `UIDocument`, controls on Doge's
`BaseDocumentControl`): the user's rule. **If UI Toolkit doesn't fit something the game needs,
stop and discuss it with the user before building it another way.** Don't reach for uGUI
(`Canvas`) or a third-party UI package unasked, and don't mix two UI systems quietly. Bring the
problem, what UI Toolkit can't do there, and the options.

- Cases worth raising, not deciding alone: UI that must sit in the world among sprites and sort
  with them, UI that needs particles or a custom shader on an element, and a third-party plugin
  that ships only uGUI prefabs. Check what the project's Unity version supports first: UI
  Toolkit gains features between versions.
- **Labels and bars attached to an entity in the world are not this question**: they are
  world-space TextMeshPro and `SpriteRenderer`s on the prefab (see **Rendering and sorting**).
- <Record here what this project uses, and any exception the user agreed to and why.>

- **Scale the whole HUD with the `PanelSettings` reference resolution**, not by editing USS
  values one at a time. Nothing in code hardcodes a resolution: work in ratios across the panel
  root.
- **Animate with USS `transition`s and class flips**, not tweens.
- **Everything is `picking-mode="Ignore"` unless it must take a press.** If gameplay input polls
  the pointer outside UI Toolkit, an element that swallows a press costs the player a hit with no
  error. Elements that do block carry one class (e.g. `ui-blocking`), and the input code walks
  the picked element and its ancestors for it. **Walk for the class, never for a non-null pick**:
  the document root is itself pickable.
- **Build rows once and toggle classes afterwards.** An event that arrives many times a second
  (per coin, per hit) only toggles state: it writes no label and allocates no string.
- **A buy button only asks.** The row redraws from the change event, so a failed purchase cannot
  leave a label lying.
- **A hidden window is `display: none`**, set after its fade has run. `opacity: 0` alone leaves an
  invisible wall that still takes presses.
- **Safe area**: pad one root element below the panel root, at runtime. Never resize or offset
  the panel root, or everything that maps positions across it goes wrong.
- A new button, window or toast gets its states listed here: hidden until when, what it blocks,
  what closes it.
- **A new screen, window, panel or layout rework starts as an OpenPencil mockup the user has
  approved** (see `!OP` under **Working in this project**).

### Rendering and sorting

- **Reserve sorting-order ranges and write them down:**

  | Range | Layer |
  |---|---|
  | <-100 … -40> | <background> |
  | <0> | <entities, sorted by Y> |
  | <20 … 29> | <effects> |
  | <30 … 39> | <world-space labels and bars> |
  | <40 … 49> | <damage text> |

- **Never change a per-instance `sortingOrder` on batched objects**: it splits the batch. Sort by
  position through the renderer's custom axis instead, and nudge a child's sort point when it
  must draw just behind or in front of its own parent.
- **Tint through `SpriteRenderer.color`** (vertex colour) so one material stays one batch. Art
  meant to be tinted is drawn white with light-grey shading.

### Audio

- **Pooled `AudioSource`s with a voice cap**, never `PlayClipAtPoint` (it instantiates per call).
  A stolen voice's pending release must be cancelled, or it cuts off the sound that took it.
- **SFX import as PCM / Decompress On Load / preload on. Music is the opposite**: Vorbis /
  Streaming / Load In Background, on one source made once.
- **Sounds that come in floods get a minimum gap**, so a dozen copies in one frame play once.
- **Volume goes through the mixer's exposed parameters** (`20 × log10(v)` dB), never the sources.
- Haptics: decide which few moments buzz. Everything buzzing is nothing buzzing.

### Mobile performance

- Test on the minimum target device early. The Editor measures the Editor.
- Keep texture sizes multiples of 4 (see **Gotchas**), crop sprites to their alpha bounds, and
  set PPU per sprite.
- Pool anything spawned often, and keep per-hit and per-frame paths free of allocation
  (`SetCharArray`, cached `WaitForSeconds`, no string building).
- If DOTween is used: call `DOTween.SetTweensCapacity` once at startup, sized by measurement.

---

## Gotchas

**Everything under "Unity CLI and the Editor" and "Unity engine" was learned the hard way in
Slimebane (Unity 6000.3).** On another Unity version, re-check before leaning on one. Reword or
delete an entry that turns out not to hold here.

### This machine and its shell

<Edit for the machine this project is developed on.>

- **There is no Python imaging stack on this machine** (no PIL, numpy, ImageMagick or
  `rsvg-convert`). Node + `@resvg/resvg-js` is the image path. resvg **aborts the process** on a
  Rust panic when a group with opacity lands wholly off-canvas.
- **`sed` on macOS is BSD `sed` and has no `\b`**: a rename looks done and isn't. Use `perl -pi -e`.
- **In `perl -pi -e 's|…|…|'`, `\|` is not a literal pipe**, it is alternation. For any edit
  touching `||`, in any language, use the Edit tool.
- **An unmatched glob aborts the whole zsh command line.** Quote patterns like `'*.cs'`.

### Unity CLI and the Editor

- **Args use flag syntax**: `--file x --entry y`, not `file=x entry=y`.
- **`recompile_status` returns its result as a JSON *string*.** Parse twice.
- **`run_script` swallows exceptions**: a throw returns an empty result with nothing in the
  console. Wrap the body in try/catch and return the exception text.
- **`run_script` ends play mode.** Use `eval` for a running game.
- **`eval` has no `using` directives.** Fully qualify everything, and call extension methods as
  statics: `UQueryExtensions.Q<Button>(root, "x", new string[0])` (the explicit empty array
  matters: passing `null` is ambiguous). `eval_file --file x.cs` runs a probe from a file under
  the same rule.
- **The Editor does not tick while unfocused.** `unity command set_autotick --enable true` (turn
  it off after), and if `runInBackground` is off in Player Settings, set
  `Application.runInBackground = true` from `eval` once play has started. Don't change Player
  Settings to fix this.
- **With autotick on and the Editor unfocused, play runs at about 10 frames a second.** Set
  `Time.captureFramerate = 60` from `eval` for a probe that depends on frame timing.
- **Never recompile while play mode is running**, and don't save a `.cs` during play either (with
  autotick on the Editor refreshes by itself). The mid-play domain reload wipes runtime-assigned
  private fields while serialized ones survive, which looks exactly like a dependency-injection
  bug. Stop play, recompile, play.
- **`editor_play` sent straight after `recompile` can be dropped without an error.** Check
  `Application.isPlaying` before probing.
- **A modal dialog freezes the CLI**: a menu item that asks for confirmation waits unseen and
  every later command times out. Do the work directly instead of through that menu.
- **`unity pipeline list` can report an Editor as running after it quit.** Check `pgrep -l Unity`
  and `~/Library/Logs/Unity/Editor.log`; `unity open .` brings it back.
- **`capture_game_view`**: `--save_path` is relative to `Assets/` (write to a temp folder and
  delete it with `AssetDatabase.DeleteAsset`); pass the real aspect (`--width 540 --height 960`
  for portrait) or the image is stretched; `--source screen` needs play mode and includes gizmos;
  `--source camera` works in edit mode but omits the UI Toolkit overlay. A capture into a *new*
  folder triggers an import that can rebuild the UI tree mid-play.
- **`Screen.width` / `Screen.height` read in a `run_script` or `eval` body are the focused
  EditorWindow's**, not the game view's (`UnityEngine.Device.Screen` too). Derive sizes from the
  panel root or the camera's `pixelWidth` / `pixelHeight`. A `DelayedCall` inside the same eval
  runs on a game frame where `Screen` is right again, so don't mix the two.
- **`Screen.safeArea` is the whole screen in the plain Game view**; the Device Simulator reports
  a real one. Give the safe-area component a public `Apply(Rect, Vector2)` so synthetic rects can
  be driven through it.
- **Timing measured from inside an `eval` is off by the eval's compile time.** Start the
  measurement from a short delayed call so it runs on ordinary frames.
- **An eval probe's delayed calls and event handlers outlive the eval.** Restart play between
  probes that touch the same objects.
- **Probing a play session writes the developer's real save.** Note whether a save file existed
  before, and put that state back after stopping play (if there was none, the restore is a
  delete).
- **A new `[SerializeField]`'s initializer reaches an open scene or prefab once, at the first
  compile.** Changing it later does nothing there. Set the value through a `SerializedObject` in
  a `run_script` and save.
- **A prefab reference held across `EditorSceneManager.OpenScene` in one `run_script` can save as
  null.** Re-load it with `AssetDatabase.LoadAssetAtPath` after opening the scene.
- **`GetComponent<T>() ?? AddComponent<T>()` does not work in the Editor**: a missing component is
  Unity's fake-null, which `??` treats as present. Use `== null`.
- **`FindFirstObjectByType<T>()` skips inactive objects.** Pass `FindObjectsInactive.Include`.
- **Don't open a `GenericMenu` from a `MenuItem` or context-menu command**: there is no GUI event
  for it to open at, and nothing appears. Open a small window instead.
- **`GC.GetAllocatedBytesForCurrentThread` returned 0 in an `eval`.** Use a `ProfilerRecorder` on
  `GC Allocated In Frame`. `Profiler.GetRuntimeMemorySizeLong` reports double in the Editor.

### Unity engine

**Serialization and assets**

- **`[Serializable]` sub-objects are written inline with no type name**, so such a class can be
  renamed, moved or change namespace without touching any asset. A `MonoBehaviour` or
  `ScriptableObject` binds by script GUID: move the `.meta` with it.
- **`m_EditorClassIdentifier` in a `.asset` goes stale after a rename and Unity won't rewrite
  it.** It breaks nothing. Prove the binding by loading the asset by its new type.
- **A sprite can arrive as `spriteMode: Multiple` holding one sub-sprite**, and
  `LoadAssetAtPath<Sprite>` then returns null. Check `spriteMode` before debugging a "missing"
  sprite.
- **`JsonUtility` writes nothing for a type it doesn't support, with no error**: `Dictionary`,
  properties, interfaces, `object`. Save public fields of concrete `[Serializable]` classes,
  primitives, strings and `List<T>` / arrays of those. `long` is exact.
- **`JsonUtility` never returns a null `List`** or nested object: absent, `null` and `[]` all
  come back empty. Don't write null-guards for it.
- **`JsonUtility` silently drops a `[Serializable]` class defined inside the `run_script`
  assembly**, in both directions. Emit a TSV beside any JSON a build script reads.

**Textures and import**

- **Texture dimensions must be multiples of 4 or block compression silently dies** (fallback to
  RGBA32, no warning). Power of two is not required. Check `Texture2D.format`.
- **The default max texture size is 2048**: a wider source is silently downsampled.
- **Transparent pixels cost full memory.** Crop to alpha bounds; PPU is then per sprite.
- **`Wrap Mode: Repeat` applies on both axes.** Set `wrapModeU` and `wrapModeV` separately.
- **A tiling texture must not vary with absolute position**, or its wrapped copies stop matching.
- **A mask or data texture imports as Default, sRGB off, uncompressed**: compression smears
  channels into each other.
- **A freshly dropped `.wav` imports as Vorbis with preload off.** Copy `defaultSampleSettings`
  from a clip that is already right.
- **Import a new asset by copying a sibling's importer** (`EditorUtility.CopySerialized`) rather
  than setting fields by hand.

**UI Toolkit**

- **`PanelSettings` scaling is not `CanvasScaler`'s.** `MatchWidthOrHeight` is a plain linear
  lerp, not a log-weighted average; `Expand` takes the smaller of the two ratios.
- **`RuntimePanelUtils.ScreenToPanel` came back as the identity, with no Y flip.** Map a screen
  point by ratio across `rootVisualElement.worldBound` and flip Y by hand.
- **`ClickEvent` fires on pointer UP.** Input that acts on pointer down must test UI blocking on
  the press, not infer it from a click.
- **`resolvedStyle` and `worldBound` update on the next layout pass.** An element shown this
  frame has no layout, and one hidden with `display: none` keeps stale bounds.
- **Editing a `.uss` during play rebuilds the tree under the running controls**: the HUD shows its
  UXML defaults and looks broken. Restart play before judging a style change.
- **Absolutely positioned children ignore the parent's padding**, safe-area padding included.
  Anything that must clear the notch goes in flow, or inside an in-flow parent.
- **An element outside the root that sets the font does not inherit it.** Give it its own
  `-unity-font-definition`.
- **In a column with `align-items: flex-end`**, a child without `align-self` is only as wide as
  its content, and siblings that can shrink get squeezed by a tall one.
- **`-unity-slice-scale` needs a unit** (`0.5px`). 9-slice borders are the art's measured corner
  radius, and the slice scale is what draws them at the drawn size.
- **USS has no `:not()`.** Make the "off" look the base rule and override it with a class.
- **A `:disabled` selector cannot reach a sibling**, and the default theme dims disabled elements:
  pin `opacity: 1` when the disabled art is already a finished look.
- **A ScrollView's content container is not its grandchild in Unity 6.** Use a descendant
  selector (`.x .unity-scroll-view__content-container`). Inside a ScrollView, a `flex-wrap`
  container needs `flex-shrink: 0`.
- **A USS `translate` is scaled along with the element**, and `left: 50%` with
  `translate: -50% 0` did not centre a label. Centre with a full-width flex parent, or from code.
- **Tint a white glyph sprite with `-unity-background-image-tint-color`**; a coloured sprite
  tinted to another colour goes muddy.
- **Sprites wider than the panel's `m_MaxSubTextureSize` stay out of its dynamic atlas** and cost
  their own draw call.
- **A real pointer can be driven from `eval`**: wrap a `UnityEngine.Event` with
  `PointerDownEvent.GetPooled(e)` and `SendEvent` it on `panel.visualTree`. `SendEvent` is queued:
  read its effect in a later call.

**TextMeshPro and fonts**

- **`TMP_Text.outlineWidth` / `outlineColor` set in code instantiate a material per object** and
  split every batch. Make a shared material asset and assign `fontSharedMaterial`.
- **3D `TextMeshPro` requires a `RectTransform`**: `AddComponent<TextMeshPro>()` on a plain
  GameObject replaces its `Transform`. Create it as
  `new GameObject(name, typeof(RectTransform), typeof(TextMeshPro))`.
- **World-space font size is not world units.** Measure a real instance's bounds.
- **Setting `TMP_Text.color` every frame regenerates the mesh.** Fade by writing vertex colours
  and calling `UpdateVertexData(Colors32)`.
- **UI Toolkit and TMP need separate font assets** (`FontAsset` and `TMP_FontAsset`). Pick weight
  with the font asset, never faux-bold on top of a real bold face.
- **Turn `Clear Dynamic Data On Build` OFF on a pre-baked dynamic font**, or the build wipes the
  glyphs and each one rasterises on first use on the phone.
- **A play session leaves dynamic font assets modified.** `git checkout` them before committing.

**Rendering**

- **In Unity 6, `SpriteRenderer.color` does not arrive in a custom sprite shader's vertex
  colour.** It is `unity_SpriteColor`. Copy the vertex stage of URP's `Sprite-Unlit-Default`.
- **Never write a material asset at runtime.** Copy it once and share the copy.

**Audio**

- **`AudioMixer` groups and exposed parameters have no public creation API**: reflect on
  `UnityEditor.Audio.AudioMixerController`. Back the asset up first.
- **`AudioMixer.SetFloat` is ignored in `Awake`**, and returns false until the parameter is
  exposed under that exact name.

**DOTween**

- Its module shortcuts (`DOFade`, sprite and UI shortcuts) live in a separate `DOTween.Modules`
  assembly that each asmdef must reference.
- `DOTween.TotalActiveTweeners()` does not count tweeners nested in a sequence.
- Tweens are not recycled by default, so a flood of short sequences is garbage. Past a few
  hundred a second, move that effect onto one `Update`.

**Numbers**

- **A `float` at 10⁹ does not change when 5 is subtracted.** Use 10⁶ for a probe's "huge health".
- Gold and XP that compound pass `int.MaxValue` in ordinary play.

**Builds and stores**

- **Minified Android release builds rename classes that plugins reach by name through JNI.** Put
  each plugin's keep rules in `Assets/Plugins/Android/proguard-user.txt` and turn on Custom
  Proguard File.
- **A plugin's sample folder with no assembly definition compiles into every platform**, and an
  Android-only sample breaks the iOS build. Delete it.
- **Ads**: consent comes first, and a new app with no published consent message never starts
  ads. The Editor's placeholder ads prove nothing about unit ids.
- **In-app review flows have quotas** and may show nothing. That is not a bug.
- Store graphics for Play must have no alpha and no rounded corners.

### This project

<Add traps as they are found.>

---

## UI art source (optional; delete if unused)

<Where the UI and sprite designs live (e.g. a Pen.app `.pen` file or an OpenPencil `.fig` file),
its path, and which frames are the source of which sprites. The file usually lives outside the
repository, so this note is the only pointer.>

| Node | Frame | Status / source of |
|---|---|---|
| <id> | <name> | <which sprites, or "options: the user picked B"> |

**Anything cut from the design file still goes through an import pass**: Single sprite mode,
measured 9-slice borders, `-unity-slice-scale`, per-sprite PPU, the Android compression override.
The design file decides none of those. Copy a new PNG over the old one to keep its `.meta`.

**Options boards**: when the user picks from mockups, record the pick and what was rejected and
why, so the rejected look isn't proposed again.

### Pen.app (pen.dev) notes

It is an MCP stdio server (`pencil`) that drives the **running desktop app**:

```json
{"name":"pencil","transport":"stdio",
 "command":"/Applications/Pen.app/Contents/Resources/app.asar.unpacked/out/mcp-server-darwin-arm64",
 "args":["--app","desktop"],"env":{}}
```

- **Call `get_app_state` first, always.** It returns the active canvas and every top-level node id.
- **`execute` acts on the canvas that is OPEN in Pen.app, whatever `filePath` says.**
- When an `execute` snippet fails, retry with `edits` + the `editId` from the failure.
- **Pen.app can't be started from the CLI**: ask for it to be opened.
- **`TakeScreenshot` / `Export` can fail with "wrong .pen file"** while reads still work; check
  with `Get` and `ctx.bounds`. A screenshot of a node made in the same call can come back blank.
- **`Generate("svg", …)` can fail silently** (no children). After two failures, build from shapes.
- **`Generate("remove-background", …)` cannot lift a subject off a painted scene**, and a cutout
  keeps the source's full canvas.
- **Copying a path drops its geometry** unless read with `includePathGeometry: true`.
- **No scaling of a drawing**: copy children with `x`, `y`, `width`, `height`, `cornerRadius`,
  `strokeWidth` multiplied. Paths rescale through their `viewBox`, so author geometry as paths
  with a fixed `viewBox`.
- **Resizing an instance of a `layout: "none"` component does not scale its contents.**
- **Place rotated nodes by maths**: `x = cx − (w/2)(cos θ + sin θ)`, `y = cy − (w/2)(cos θ − sin θ)`.
- **A group's `x` / `y` is an offset from where its children already are**, not a position.
- **Exports can grow past the frame** (icon trimming, rotated strokes, round caps): use
  `clip: true` frames and check each PNG's pixel size is a multiple of 4.
- **A `stroke` on a text node draws nothing**: outline text with a ring of zero-blur shadows.
- **Pen.app keeps showing an old image after its file is replaced under the same name.** Save
  under a new name and re-point the fill.

---

## Scene and prefab map

<The real hierarchy of each scene, once built. Say whether it follows the standard layout (see
**Scenes: ask before building one**) or what the user chose instead.>

```
<LandingScene>
├── Scripts
├── PersistentScripts         <what lives for the whole app run>
└── Scene
    ├── Main Camera
    ├── Initialize            <LandingSceneInitializer>
    └── Landing               UIDocument + <controls>
```

```
<GameScene>
├── Scripts
│   ├── Initialize            <Scene>Initializer
│   │   └── <SystemName>      <what it owns>
│   ├── SaveManager
│   ├── HUD                   UIDocument + <controls>
│   └── <pools and spawners>
└── Scene
    ├── Main Camera           <orthographic, size N>
    ├── Background
    ├── Bounds
    └── <pool parents>
```

```
<Entity>.prefab   (<layer, collider>)
├── <EntityScript>            spawn / despawn lifecycle
├── <EntityXBehavior>         <one concern each>
└── <children>
```

## Key systems

<One section per system, in this shape:>

### <SystemName>

- **Does:** <one or two sentences>
- **Owns:** <the state only it changes>
- **Listens to / raises:** <events>
- **Depends on:** <what `Initialize()` receives>
- **Decisions:** <non-obvious choices and why, and who made them>
- **Verified / not verified:** <what was measured, and what waits on a phone>

## Tools outside `Assets/`

| Path | What it does |
|---|---|
| `Tools/<name>/` | <generator or run_script, its inputs and outputs> |

## Third-party

- **Doge** (`Assets/Doge/`): **required, in every project.** In-house helpers; see **Doge** under
  **Architecture**.

<Delete the rows below that don't apply.>

- **DOTween** (`Assets/Plugins/Demigiant/`): the tween library wherever it is compatible. **The
  user imports it; remind them if it is missing** (see **DOTween** under **Architecture**).
- **Feel / MMFeedbacks / NiceVibrations** (`Assets/Feel/`): feedbacks and haptics. Don't use its
  demo `AudioMixer`. Copy a clip out of it rather than changing its import settings in place.
- <others>

## Not built yet

<Keep this list honest.>
