# Guitar Quest

A gamified guitar practice app for a young beginner, set on a rock star tour from the garage to the stadium. Practice earns XP, levels and ranks. Music coins buy real rewards that a parent approves. Along the way there are bingo, boss battles for the songs her teacher assigns, badges, monthly challenges and surprise wild monsters.

It runs in the browser. Add it to the Home Screen on an iPad or phone and it behaves like an app. Progress syncs between the family's devices through Firebase and still works offline.

It's built on the same engine as [Piano Quest](https://github.com/tylergrote/piano-quest), lives next to it on the same website, and uses the same Firebase project. Each game keeps its own family link, browser storage, offline cache and parent code. A family link opened in the wrong game moves to the right one by itself.

## First-time setup (once, on a parent's phone)

1. Open the site and type the player's first name. Tap **Create our game**.
2. The game shows your **family link** and a QR code. That link is the key to this game. Keep it in the family.
3. On the player's iPad, scan the QR code with the camera (or send her the link). In Safari, tap **Share**, then **Add to Home Screen**.
4. Do the same on your own phone so you can approve rewards and send monsters.
5. Open the **Parent corner** (the key icon, top right) and set a 4-digit parent code she doesn't know. Until you do, the game shows a reminder banner.

To add another device later, open **Parent corner → Add a device** for the link and QR code again.

## If something goes wrong

**A device opens the setup screen instead of the game.** That device lost its family link (for example, Safari's website data was cleared). Open the link again from Parent corner → Add a device on another device. Don't create a new game, because that starts a separate, empty one.

**Forgot the parent code.**
1. In the [Firebase console](https://console.firebase.google.com/), open the project, then **Firestore Database → families**.
2. Open the document whose ID matches the text after `?f=` in this game's family link. It has `app: "guitar"`.
3. Change the `pin` field to an empty value.
4. Add 1 to the `updatedAt` number so devices that are already open pick up the change.
5. Then open Parent corner and set a new code.

## How it's built

- `index.html`: the whole game, generated from Piano Quest's engine with guitar content, a tour map and rock theme.
- `cloud.js`: connects to Firestore (anonymous sign-in, no account for the player), runs first-time setup, and sends a family link opened in the wrong game to the right one.
- `firebase-config.js`, `firestore.rules`: same Firebase project and rules as Piano Quest.
- `sw.js`: lets the game open offline. **Bump `VERSION` whenever you change any file.** It only clears its own `gq-` caches, so it never touches Piano Quest's.
- `art/`: the painted art (map, venues, marker, monsters, badges, coin, chest, die and crest). If a file fails to load, the game falls back to its drawn-in-code version.
- `icons/`: Home Screen icons.
- `vendor/`: Firebase SDK 13.4.0 and a QR code generator.

### Players

One family link can hold several players. The first player's save is the family document itself, so a family set up before players existed keeps all its progress. Each added player gets a save of their own (`<family ID>-<player ID>`), and the shared list of names, pictures (`art/av-a.png`, `av-b.png`, `av-c.png`), order and the family's parent code lives in `<family ID>-roster`. Each device remembers which player it is on; when there is more than one player, the game opens on a *Who's playing?* screen, and the player's picture at the top switches players. A parent adds, renames, reorders and removes players in the Parent corner. Removing a player only hides them: adding the same name again brings their progress back.
