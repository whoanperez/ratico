# Ratico

**Puzzle games for older adults. No ads. No data collection. No tricks.**

Ratico is a small Android app with three classic games: sudoku, word search and a tile-matching solitaire. It's free, it works offline, and it doesn't ask for anything in return.

Website: https://ratico-six.vercel.app

---

## Why it exists

Ratico started when I watched my dad try to play a simple game on his tablet. Most of his time went to closing ads and turning down "rewards" that wanted access to his data in exchange.

For many older adults, that's what playing on a phone looks like now. A game for passing the time comes with:

- **Ads that interrupt the game.** Some are hard to close, and some look like part of the game.
- **"Rewards" that cost something.** Watch a video, allow access or sign up, and you get an extra life.
- **Data that leaves the phone.** It goes to ad networks the player never chose and can't see.
- **Pressure.** Red dots, countdowns and limited undos meant to keep people tapping.

Older adults are among the people most exposed to scams, and ad-filled apps are one of the doors. Their children worry about it, and it's hard to find something to install that you can trust.

Ratico is a different answer: a game that only wants you to play.

## The promises

1. **No ads.** None, anywhere, ever.
2. **No data collection.** Progress is saved only on the device. No accounts, no analytics, no tracking.
3. **No internet access.** The Android app doesn't even request the internet permission. Everything it needs is inside the app.
4. **No hidden charges.** Ratico is free. Nothing to buy and no subscriptions.
5. **No pressure.** Undo has no limit, there are no notification dots and nothing counts down.

## Designed for older eyes and hands

- Large type in **Atkinson Hyperlegible Next**, a typeface designed for low vision, with **Fraunces** for titles.
- Large tap targets: you tap a cell, then a number. No dragging and no fast gestures.
- A calm "kitchen table" look: paper, cloth and wooden tiles instead of flashing effects.
- Hints, pencil notes in sudoku and unlimited undo.
- Levels never run out, with easy, medium and hard.

The app's text is in Spanish. It was made in Colombia, for players in Latin America.

## What's in this repository

| Folder | What it is |
|---|---|
| `app/` | The games: plain HTML, CSS and JavaScript, with no frameworks and no external requests. Also works as a web page. |
| `capacitor/` | The Android project. [Capacitor](https://capacitorjs.com) packs `app/` inside the APK so it runs with no server. |
| `herramientas/` | Tools: level generator, logic and screen tests, and the scripts that draw the icons and store images. |
| `sitio/` | The website: sources, build script and the published pages (home, help and privacy policy). |

## Run it

**In a browser:**

```bash
python -m http.server 8180 --directory app
```

Then open http://127.0.0.1:8180.

**Tests** (Node.js):

```bash
npm run probar      # game logic tests
npm run niveles     # regenerate the levels in app/datos/
```

**Android** (Android Studio and Java 21):

```bash
cd capacitor
npm install
npx cap sync android
cd android
./gradlew assembleDebug
```

The debug APK ends up in `capacitor/android/app/build/outputs/apk/debug/`.

## Status

Ratico is being tested with its first players on Android tablets. Its Google Play listing is in preparation.

## Privacy

Ratico collects nothing. The full policy (in Spanish) is at https://ratico-six.vercel.app/privacidad/.

## License

GPL-3.0. You can use, study, change and share Ratico. If you share a modified version, you must publish its source code under the same license. See `LICENSE`.

Fonts: Atkinson Hyperlegible Next and Fraunces, both under the SIL Open Font License. Their license texts are in `app/letras/`.

"Ratico" and its logo are not covered by the code license.

---

Made by Juan Camilo Pérez Cuervo · Contact: hola.ratico@gmail.com
