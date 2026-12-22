# 21-12-2026

New Roblox game (name not picked yet). Rojo project, checked with Rojo 7.8.1.

## Run it
1. In Roblox Studio: new **Baseplate** place, save it.
2. In this folder: `rokit install` (first time only), then `rojo serve`
3. In Studio: Plugins > Rojo > **Connect**, then press Play. The Output window should show "Hello world, from server!" and "Hello world, from client!".

## Folders
| Folder | In Studio | For |
|---|---|---|
| `src/server` | ServerScriptService.Server | scores, money, saving, purchases |
| `src/client` | StarterPlayerScripts.Client | UI, input, effects |
| `src/shared` | ReplicatedStorage.Shared | configs and modules both sides use |

The map, lighting and meshes are **not** in Rojo. They live in the place file, so save the place in Studio.
