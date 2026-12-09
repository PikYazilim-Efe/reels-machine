<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/logo-koyu.svg">
    <img src="assets/logo/logo.svg" alt="reels machine" width="440">
  </picture>
</p>

<p align="center"><a href="README.md">🇹🇷 Türkçe</a> · <b>🇬🇧 English</b></p>

<h3 align="center">Type a topic, get a finished Reel.</h3>

<p align="center">
  Research, script, voiceover, word-by-word captions, music, cover and quality check.<br>
  All inside Claude, in a single chat. 1080×1920 MP4 for Instagram Reels, TikTok and YouTube Shorts.
</p>

<p align="center">
  <a href="https://github.com/PikYazilim-Efe/reels-machine/releases/latest"><img alt="Version" src="https://img.shields.io/badge/version-1.3.0-FF5A1F?style=flat-square"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/license-MIT-111111?style=flat-square"></a>
  <img alt="Claude Skill" src="https://img.shields.io/badge/Claude-Skill%20%26%20Plugin-111111?style=flat-square">
  <a href="README.md"><img alt="Türkçe" src="https://img.shields.io/badge/dil-T%C3%BCrk%C3%A7e-FFD43B?style=flat-square"></a>
  <a href="README.en.md"><img alt="English" src="https://img.shields.io/badge/language-English-4A90E2?style=flat-square"></a>
  <img alt="Royalty-free music" src="https://img.shields.io/badge/music-royalty--free-F8AE8F?style=flat-square">
</p>

<p align="center">
  <a href="#-installation">Installation</a> ·
  <a href="#-usage">Usage</a> ·
  <a href="#-styles">Styles</a> ·
  <a href="#%EF%B8%8F-options">Options</a> ·
  <a href="#-faq">FAQ</a> ·
  <a href="#-team">Team</a>
</p>

<p align="center">
  <img src="assets/demo.gif" alt="reels-machine demo: Luxury, Brutalist, Neon, Pixel, Chalkboard, Newspaper and Party styles" width="320">
  <br><sub>One engine, seven styles, each with its own scene transition. (The GIF is silent; the videos have voiceover and music.)</sub>
</p>

> **Language note:** reels-machine is built for Turkish first: Turkish voiceover, Turkish captions with correct İ/ı casing, Turkish-ready fonts and Turkish platform rules. Every style and scene type also has an English name you can use, and you can talk to Claude in English, but the terminal commands, default content and examples are Turkish.

---

## ✨ Start with one sentence

> **You:** Make a 30-second Reel about deepfake scams, luxury style.
>
> **Claude:** I researched the topic and will use the 2024 Hong Kong case. Script and scene plan below. The voiceover costs 376 credits. Go ahead?
>
> **You:** Yes.
>
> **Claude:** Done: `reels.mp4` (31 s), `kapak.jpg` and a ready-to-post caption. It passed the quality check.

You approve every key step. You see a free preview first; the voiceover is only generated after you say yes.

## 🧩 What it does

<table>
<tr>
<td width="33%" valign="top">

**🎬 Topic to video**<br>
Researches, writes a script that opens with a hook, plans the scenes, voices it and renders the video.

</td>
<td width="33%" valign="top">

**🎨 20 styles, 25 scenes**<br>
Luxury, Neon, Brutalist, Newspaper, Pixel, Chalkboard… Countdowns, versus battles, myth/fact stamps, price tags, 10 chart types.

</td>
<td width="33%" valign="top">

**🎥 Cinematic motion**<br>
Content fills the screen, the camera slowly pushes in, light drifts across the background, and every style changes scenes with its own transition.

</td>
</tr>
<tr>
<td valign="top">

**💬 Word-by-word captions**<br>
Each word lights up the moment it is spoken. 10 caption modes.

</td>
<td valign="top">

**🎙️ Your own ElevenLabs account**<br>
Works through the connector, no copying keys. The cost is shown first, and the same text is never charged twice.

</td>
<td valign="top">

**✅ Knows the platform rules**<br>
20-point quality check: UI safe zones, legibility, speaking speed, hashtag count, loudness (-14 LUFS).

</td>
</tr>
<tr>
<td valign="top">

**🏷️ Brand kit**<br>
Give it your logo; colors are pulled from it, a custom style is built, and your logo appears in every video.

</td>
<td valign="top">

**📅 Series and batches**<br>
Set up "Monday Tip #1, #2, #3…" once, then produce the whole week with one approval.

</td>
<td valign="top">

**✂️ Captions for your own video** <sup>experimental</sup><br>
Adds captions to a talking-head video and cuts silences and filler words.

</td>
</tr>
</table>

## ⚙️ How it works

```mermaid
flowchart LR
    A([Topic]) --> B[Research<br>and script]
    B -->|approval| C[Free<br>preview]
    C -->|cost + approval| D[ElevenLabs<br>voiceover]
    D --> E[Render and<br>quality check]
    E --> F([MP4 + cover<br>+ caption])
```

Every video is a project folder. You can switch styles and re-render at any time; the voice is not generated again.

```
my-video/
├── senaryo.txt      script to be voiced
├── plan.json        scenes: which visual on which word
├── ayar.json        style, voice, speed, music, caption mode
└── cikti/           reels.mp4 · kapak.jpg · onizleme.jpg · aciklama.txt
```

## 🚀 Installation

**Requirements:** a Claude environment that can run code (Claude Code, or the Claude app with code execution turned on) and an ElevenLabs account (the free plan works). On your computer, Python 3.9+ is enough; you don't need to install ffmpeg separately.

<details open>
<summary><b>A) Claude Code: one command (recommended)</b></summary>

```
/plugin install reels-machine --marketplace PikYazilim-Efe/reels-machine
```
On older Claude Code versions, two steps:
```
/plugin marketplace add PikYazilim-Efe/reels-machine
/plugin install reels-machine@pik-yazilim
```
Then just say "turn this topic into a Reel", or start with a command: `/reels-machine:reels-machine stiller`. On first use Claude checks the environment and installs missing Python packages with your approval. To update: `/plugin marketplace update pik-yazilim`.
</details>

<details>
<summary><b>B) Claude app (web, desktop, mobile)</b></summary>

1. Download `reels-machine.skill` from the [Releases](https://github.com/PikYazilim-Efe/reels-machine/releases/latest) page.
2. Upload it in Claude under **Customize > Skills**. Code execution (file creation) must be enabled in settings.
3. Connect the ElevenLabs connector (below). The video is delivered to you as a file.
</details>

<details>
<summary><b>C) Manual installation</b></summary>

```bash
git clone https://github.com/PikYazilim-Efe/reels-machine.git
mkdir -p ~/.claude/skills && cp -R reels-machine/plugins/reels-machine/skills/reels-machine ~/.claude/skills/
python3 -m pip install --user -r ~/.claude/skills/reels-machine/requirements.txt
python3 ~/.claude/skills/reels-machine/scripts/reels.py kontrol
```
</details>

### Connect ElevenLabs

**1. Connect it to Claude (easiest).** In Claude, connect ElevenLabs under **Settings → Connectors**. Claude lists the voices, shows how many credits it will cost, and after your approval generates the voiceover and gets the word timings. No key copying needed.

**2. API key (terminal / Claude Code).** Don't paste your key into the chat; set it in your own terminal:
```bash
export ELEVENLABS_API_KEY=your_key_here         # or a .env file in the project folder:
cp .env.ornek my-video/.env                      # put ELEVENLABS_API_KEY=... inside
```
The skill only reads the key from these places; it never prints it or copies it into files.

**Your own voice:** Record the script yourself and hand over the audio file; the word timings are extracted and the video is made with your voice.

**Cost:** A 40-second Reel is roughly 500–700 characters. Claude shows the cost before generating and waits for your approval.

## 💡 Usage

```
/reels-machine neon deepfake scams
/reels-machine luxury new year collection
/reels-machine chalkboard 5 most confused English words
/reels-machine stiller                           ← gallery of all 20 styles
```
The command name depends on how you installed: `/reels-machine` for a manual install, `/reels-machine:reels-machine` for the plugin. In the Claude app it appears in the list when you type `/reels`. No command needed either: "Make a 40-second Reel about phone scams, neon style." or "Render the same video in pastel too."

10 ready-made examples (café campaign, real estate listing, hotel early booking, English vocabulary, monthly report…): [`ornekler/`](plugins/reels-machine/skills/reels-machine/ornekler/README.md). Copy one and swap in your own details.

<details>
<summary><b>Manual use from the terminal</b></summary>

The commands are in Turkish:

```bash
R=~/.claude/skills/reels-machine/scripts/reels.py
python3 $R stiller --galeri galeri.jpg     # see the styles
python3 $R sesler --ara turkish            # voices in your account (key route)
python3 $R yeni ~/reels/first --stil neon  # new project skeleton
python3 $R tahmini ~/reels/first && python3 $R onizle ~/reels/first   # free preview
python3 $R seslendir ~/reels/first         # cost estimate
python3 $R seslendir ~/reels/first --onay  # generate the voiceover
python3 $R ses-al ~/reels/first --ses ses.mp3 --stt word_timings.json   # existing audio
python3 $R uret ~/reels/first              # video + cover + quality check
```
</details>

## 🎨 Styles

![Style gallery](assets/stil-galerisi.jpg)

Switching styles is free: the video is redrawn and the voice stays the same. Every style has a Turkish and an English name.

<details>
<summary><b>All 20 styles and what they suit</b></summary>

| Style | Look | Suits |
|---|---|---|
| `minimal` | Off-white background, big black headline, blue accent | education, tips, business |
| `neon` | Midnight blue, glowing pink-cyan text | tech, AI, gaming |
| `brutal` · Brutalist | Paper background, thick framed cards, hard shadows | boutique, café, list videos |
| `gazete` · Newspaper | Aged paper, serif headline, red accent | stories, history, documentary |
| `pastel` | Pink-blue gradient, rounded cards | café, bakery, beauty |
| `sinema` · Cinema | Black, film grain, huge thin titles | countdowns, mystery, drama |
| `kurumsal` · Corporate | Light background, navy text, soft cards | B2B, real estate, law, clinics |
| `karatahta` · Chalkboard | Green board, chalk handwriting, wooden frame | education, courses, languages |
| `cizgiroman` · Comic | Yellow burst background, halftone, bold panels | fun, kids, food |
| `retro` · Retro 80s | Purple sky, striped sunset, neon grid | music, gaming, nostalgia |
| `defter` · Notebook | Lined page, blue handwriting, sticky notes | tips, recipes, students |
| `aurora` | Dark background, soft colored light clouds | apps, AI, launches |
| `piksel` · Pixel | Grid background, 8-bit text, stepped cards | gaming, esports, software |
| `luks` · Luxury | Black background, gold frame, serif titles | jewelry, hotels, boutiques |
| `haber` · News | Navy background, red bands | news, announcements, alerts |
| `uzay` · Space | Starry sky, purple nebula, glowing cards | science, astronomy |
| `parti` · Party | Purple background, confetti, dropping titles | campaigns, openings, giveaways |
| `blueprint` | Blue technical paper, white grid | engineering, architecture |
| `okyanus` · Ocean | Turquoise–navy gradient, layered waves | tourism, hotels, spa |
| `sehir` · City Lights | Night city bokeh, glowing cards | nightlife, restaurants, events |

Adding your own style: [`stiller/STIL_EKLE.md`](plugins/reels-machine/skills/reels-machine/stiller/STIL_EKLE.md) (Turkish).
</details>

### Style-specific transitions

<details>
<summary><b>Brutalist push · Pixel blocks · Neon glitch · Newspaper page turn · Chalkboard eraser · Pastel zoom</b></summary>

![Transition examples](assets/gecisler.jpg)
</details>

## 🎛️ Options

Override a style's defaults with one line in `ayar.json`, or just tell Claude "make the captions one word at a time and the music cinematic". To see everything: `reels.py secenekler`.

| Setting | Count | Options |
|---|---|---|
| `animasyon` (entrance animation) | 10 | `pop` · `kay` slide up · `dus` drop · `sol` left · `sag` right · `buyu` grow · `kucul` shrink · `don` spin · `silme` wipe · `bulanik` blur-in |
| `altyazi_modu` (caption mode) | 10 | `renk` color · `kutu` box · `alt` underline · `buyut` enlarge · `zipla` bounce · `golge` shadow · `cerceve` outline · `tek` single word · `bant` band · `fosfor` highlighter |
| `muzik` (music) | 10 + none | `lofi` · `enerjik` energetic · `gerilim` suspense · `duygusal` emotional · `kurumsal` corporate · `eglenceli` playful · `ambient` · `hiphop` · `elektronik` electronic · `sinematik` cinematic. Generated in code, royalty-free. |
| `logo_yerleri` (logo placement) | 10 | `kapanis` outro · `kapak` cover · `filigran` watermark (top left) · `filigran_orta` · `filigran_sag` · `filigran_alt` · `ilk_sahne` first scene · `son` end · `gecis` transitions · `damga` faint center |
| `sinematik` (cinematic) | on / off | On by default: screen-filling content, slow camera, drifting light, style-specific transitions, grain and vignette. `false` for the flat look. |
| chart `tur` | 10 | `sutun` column · `yatay` bar · `cizgi` line · `alan` area · `pasta` pie · `halka` donut · `lolipop` · `yigin` stacked · `ilerleme` progress · `piktogram` |

On the visual side there are 20 background patterns, 10 card designs and 21 open-licensed font families with full Turkish character support.

## 🧱 Scene types

![25 scene types](assets/sahne-vitrini.jpg)

<details>
<summary><b>All 25 scene types (Turkish / English names)</b></summary>

| Type (TR / EN) | Used for |
|---|---|
| `baslik` / `title`, `metin` / `text`, `alinti` / `quote` | Hook, explanation, quote |
| `rakam` / `number` | A number counting up ("73%") |
| `madde` / `item`, `liste` / `list` | "Number 1…", items added one by one |
| `karsilastirma` / `compare` | ✗ wrong / ✓ right columns |
| `grafik` / `chart` | 10 chart types, drawn as they grow |
| `zaman_cizelgesi` / `timeline` | History or a step-by-step process |
| `soru` / `quiz` | Quiz: options, 3-2-1 countdown, correct answer |
| `sohbet` / `chat` | Unbranded messaging screen (with a "typing…" bubble) |
| `telefon` / `phone` | Unbranded phone: your screenshot or incoming notifications |
| `once_sonra` / `before_after` | Swipe between two photos |
| `kod` / `code` | Code typed out, line highlighting |
| `uyari` / `warning`, `resim` / `image`, `kapanis` / `outro` | Warning sign, your photo, call-to-action button |
| `kinetik` / `kinetic` | Words slam onto the screen as they are spoken |
| `sira` / `ranking` | "Top 5" countdown, number 1 revealed last |
| `mit_gercek` / `myth_fact` | Common belief, a "WRONG" stamp, then the fact |
| `yuzde` / `percent` | Filling percentage ring |
| `yorum` / `comment` | Follower comment card and the video's answer |
| `vs` / `versus` | Two rivals compared criterion by criterion |
| `fiyat` / `price` | Product photo, crossed-out old price, discount badge |
| `takvim` / `calendar` | Calendar page announcing a date |

![10 chart types](assets/grafikler.jpg)
</details>

## 🧰 More

<details>
<summary><b>✂️ Captions for your own video (experimental)</b></summary>

For a talking video you shot yourself. No voiceover credits are spent; only the word timings of the speech are needed. In the Claude app, add the video to the chat and say "add captions and cut the pauses". In the terminal:
```bash
python3 scripts/reels.py altyazi-ekle video.mp4 --stt stt.json --altyazi-modu tek --baslik "Hook text" --dolgu
```
- **Word timings:** transcription via the ElevenLabs connector, an existing `.srt`/`.vtt`, or `--yaziya-cevir` with an API key.
- **Cutting pauses:** silences longer than 0.45 s are cut (`--esik`, `--kesme`); `--dolgu` also removes filler words.
- **Picture:** vertical video is cropped; horizontal video sits on a blurred 9:16 background.
- **Audio:** normalized to -14 LUFS; `--temizle` reduces hum, `--muzik lofi` adds music underneath.

This feature hasn't been tested enough with real footage yet; opening an issue if something goes wrong helps a lot.
</details>

<details>
<summary><b>📅 Series and batch production</b></summary>

```bash
python3 $R seri-olustur --ad monday-tip --gorunen "Monday Tip" --stil brutal \
    --kapanis-cumlesi "Follow for a new tip every Monday." --hashtag "#tips"
python3 $R seri-yeni monday-tip ~/reels/week-50 --konular topics.txt    # #1, #2, #3…
python3 $R toplu ~/reels/week-50 --sadece-onizleme                     # free previews
python3 $R toplu ~/reels/week-50                                       # videos + covers + captions
```
Episode numbers advance automatically; the badge, outro and cover label are added to every episode. The total voiceover cost for all episodes is shown once.
</details>

<details>
<summary><b>🏷️ Brand kit</b></summary>

"Build a brand style for my café with this logo." Colors are taken from the logo, legibility is checked, and the logo is added to the outro, the cover and optionally a corner watermark.
```bash
python3 $R marka --ad my-cafe --logo logo.png --taban pastel --seffaf --onizleme marka.jpg
```
![Brand kit example](assets/marka-ornegi.jpg)
</details>

<details>
<summary><b>🤝 Sister skill</b></summary>

If the `turkce-sosyal-medya` skill is installed, reels-machine uses its hook formula, category rules (pricing, alcohol, health advertising…) and caption checker. Both also work independently.
</details>

## ❓ FAQ

<details>
<summary><b>Is it paid?</b></summary>

The skill is free and open source (MIT). The voiceover uses your ElevenLabs account; you can start with the free plan. The music is generated in code, so there are no royalties. No watermark.
</details>

<details>
<summary><b>Can I try it without audio?</b></summary>

Yes. The `tahmini` and `onizle` commands show the timing and visuals without spending any credits. The voiceover is only generated after you approve it.
</details>

<details>
<summary><b>Can I use a real person's voice or likeness?</b></summary>

No. Imitating a real person's voice, showing them as if they were speaking, or making fake news videos is not allowed; the skill doesn't do it. You can use your own voice.
</details>

<details>
<summary><b>Do I need an AI label?</b></summary>

The note "Seslendirme yapay zekâ ile üretilmiştir." (voiceover generated with AI) is added to the caption automatically. Also turn on the platform's AI label when posting. The skill never posts; you publish the video yourself.
</details>

<details>
<summary><b>Something went wrong</b></summary>

Run `reels.py kontrol` first. Known pitfalls (Turkish casing, missing glyphs, speech speed, file size): [`dersler.md`](plugins/reels-machine/skills/reels-machine/dersler.md) (Turkish). If you can't solve it, open an issue.
</details>

## 🗒️ Release notes

| Version | What's new |
|---|---|
| **1.3.0** | Cinematic layer: screen-filling content, slow camera, drifting light, style-specific transitions, grain and vignette. New logo. |
| 1.2.0 | Captions and pause cutting for your own videos (experimental). |
| 1.1.0 | 20 styles; 10 options each for animation, captions, music and logo; 10 examples. |
| 1.0.0 | First release: topic to Reel, ElevenLabs connector, quality check. |

## 👥 Team

reels-machine is a joint project of two developers under **Pik Yazılım**.

<table>
<tr>
<td align="center" width="200">
<a href="https://github.com/PikYazilim-Efe"><img src="https://github.com/PikYazilim-Efe.png?size=160" width="96" alt="PikYazilim-Efe"><br><b>PikYazilim-Efe</b></a>
</td>
<td align="center" width="200">
<a href="https://github.com/pikyusufaslan"><img src="https://github.com/pikyusufaslan.png?size=160" width="96" alt="pikyusufaslan"><br><b>pikyusufaslan</b></a>
</td>
</tr>
</table>

Contributions are welcome: send a pull request for a new style, scene type or bug fix, or open an issue with your ideas.

## 📄 License

Code: MIT ([LICENSE](LICENSE)) · Fonts: SIL Open Font License 1.1 ([fonts/](plugins/reels-machine/skills/reels-machine/fonts/README.md)) · Voiceover rights follow your ElevenLabs plan.

<p align="center"><sub>Pik Yazılım · Type a topic, get a finished Reel.</sub></p>
