# whisper-cz-en

[🇬🇧 English](README.md) · **🇨🇿 Čeština** · [🇪🇸 Español](i18n/README.es.md) · [🇧🇷 Português](i18n/README.pt-BR.md) · [🇩🇪 Deutsch](i18n/README.de.md) · [🇫🇷 Français](i18n/README.fr.md) · [🇨🇳 简体中文](i18n/README.zh-CN.md) · [🇯🇵 日本語](i18n/README.ja.md) · [🇸🇪 Svenska](i18n/README.sv.md) · [🇳🇴 Norsk](i18n/README.nb.md) · [🇩🇰 Dansk](i18n/README.da.md)

Lokální přepis audia a videa v **češtině** a **angličtině** přes [whisper.cpp](https://github.com/ggml-org/whisper.cpp) na macOS. Pro každého, kdo potřebuje přepsat podcast, rozhovor, přednášku nebo video a nechce nahrávky posílat do cloudu ani platit za minuty. Běží offline, na Apple Siliconu s GPU akcelerací.

Postavené pro práci s [Claude Code](https://claude.ai/claude-code) a dalšími AI kódovacími agenty, ale samostatně z terminálu funguje stejně dobře.

Autor: [Jindřich Fáborský](https://www.faborsky.cz) · kurz [AI First](https://aifirst.cz)

> [!TIP]
> **Appka je zdarma a je tvoje.** Naklonuj si ji, používej ji, přestav si ji po svém.
>
> Nevíš, jak ji rozjet? Nebo chceš AI v marketingu používat systematicky: řídit z jednoho místa všechny kanály, automatizovat rutinu, postavit si vlastní znalostní bázi a vibe codovat si nástroje na míru své firmě? To učím v kurzu **[AI First](https://aifirst.cz)**. Tahle appka je v něm vysvětlená i s tím, jak si postavit vlastní.

## Co to umí

- **Čeština i angličtina**, každý jazyk má vlastní skript
- **Jakýkoliv vstupní formát**: MP4, MOV, MP3, M4A, WAV, FLAC, OGG, AVI, MKV (převod přes ffmpeg proběhne sám)
- **Ochrana proti halucinacím**: pětiminutové úseky, Silero VAD a doladěné parametry dekodéru zabrání tomu, aby se Whisper zacyklil v opakovaném textu
- **Dva výstupy naráz**: čistý text (`.md`/`.txt`) a titulky (`.srt`) se správnými globálními časy
- **Offline**: nahrávky neopustí tvůj počítač, nevolá se žádné API
- **Vyladěné na Apple Silicon**, whisper.cpp tu počítá na GPU přes Metal
- **Připravené pro agenty**: skripty jsou navržené tak, aby je spouštěly skilly v Claude Code

## Co potřebuješ

- **macOS s Apple Siliconem** (M1/M2/M3/M4), kvůli Metal GPU akceleraci
- [Homebrew](https://brew.sh)
- `cmake` a `ffmpeg` (nainstaluješ přes Homebrew)

### Podpora platforem

| Platforma | Stav |
|----------|--------|
| macOS Apple Silicon | Plná podpora, Metal GPU |
| macOS Intel | Funguje, ale bez GPU akcelerace (výrazně pomalejší) |
| Linux | Možné: zkompiluj whisper.cpp bez `-DGGML_METAL=ON`, použij CUDA nebo CPU |
| Windows | Možné přes WSL2, netestováno a oficiálně nepodporováno |

Na ostatních platformách to po úpravě build flagů může fungovat, ale aktivně se to neudržuje.

## Instalace

### 1. Nainstaluj závislosti

```bash
brew install cmake ffmpeg
```

### 2. Naklonuj repozitář

```bash
git clone --recursive https://github.com/faborsky/whisper-cz-en.git
cd whisper-cz-en
```

> Pokud jsi klonoval bez `--recursive`:
> ```bash
> git submodule init && git submodule update
> ```

### 3. Zkompiluj whisper.cpp

```bash
cd whisper.cpp
cmake -B build -DGGML_METAL=ON
cmake --build build -j --config Release
cd ..
```

### 4. Stáhni modely

```bash
# Whisper Large V3 (~3.1 GB)
cd whisper.cpp/models
bash download-ggml-model.sh large-v3

# Silero VAD v6.2.0 (~865 KB)
bash download-vad-model.sh silero-v6.2.0
cd ../..
```

### 5. Nastav práva

```bash
chmod +x prepsat.sh transcribe.sh
```

### 6. Ověř

```bash
./prepsat.sh -h
./transcribe.sh -h
```

## Použití

### Přepis češtiny

```bash
./prepsat.sh recording.m4a               # → recording.md + recording.srt
./prepsat.sh --md recording.m4a          # → jen recording.md
./prepsat.sh --srt recording.m4a         # → jen recording.srt
```

### Přepis angličtiny

```bash
./transcribe.sh lesson.mov               # → lesson.txt + lesson.srt
./transcribe.sh --txt lesson.mov         # → jen lesson.txt
./transcribe.sh --srt lesson.mov         # → jen lesson.srt
```

Výstupní soubory vzniknou v aktuálním adresáři.

### Podporované vstupní formáty

Cokoliv, co umí dekódovat ffmpeg: **MP4, MOV, MP3, M4A, WAV, FLAC, OGG, AVI, MKV** a další. Skripty si každý vstup samy převedou na 16 kHz mono WAV a teprve pak ho přepisují.

## Jak to funguje

### Třífázový pipeline

1. **Převod**: ffmpeg převede jakýkoliv audio nebo video vstup na WAV (16 kHz, mono, PCM s16le)
2. **Rozdělení**: zvuk se rozseká na pětiminutové úseky (nastavíš přes `CHUNK_MINUTES`)
3. **Přepis**: každý úsek přepíše whisper-cli samostatně a výstupy se pak spojí dohromady

### Jak se brání halucinacím

Whisper má známý zlozvyk: v tichu nebo u nezřetelného zvuku začne dokola opakovat stejný text. Projekt proti tomu staví tři opatření:

| Technika | Co dělá |
|-----------|-------------|
| **Pětiminutové úseky** | Model začíná u každého úseku nanovo, opakovací smyčka se nepřenese dál |
| **Silero VAD** | Detekce řeči přeskočí tichá místa úplně, takže halucinace nemá kde začít |
| **Doladěný dekodér** | `-mc 0` (nulový přenos kontextu), `-et 2.0` (nízký práh entropie), `-ml 80` (maximální délka segmentu) s `-sow` (dělení jen mezi slovy), `--suppress-nst` (potlačení tokenů mimo řeč) |

Díky tomu zůstane přepis čistý i u dlouhých nahrávek s kolísavou kvalitou zvuku.

## Použití s Claude Code

Ukázka volání ze skillu v Claude Code:

```bash
# Přepis české epizody podcastu
./prepsat.sh episode.mp4

# Přepis anglického obsahu kurzu
./transcribe.sh lecture.mov --txt
```

Skripty hlásí průběh přes stderr a stav vracejí návratovým kódem, takže se dají řídit programově.

## Aktualizace

Po `git pull` aktualizuj a znovu zkompiluj přibalený whisper.cpp, jinak dál poběží stará binárka:

```bash
git submodule update --init
cmake -B whisper.cpp/build -S whisper.cpp -DGGML_METAL=ON
cmake --build whisper.cpp/build -j --config Release
```

Změny mezi verzemi najdeš v [CHANGELOG.md](CHANGELOG.md).

## Testy

```bash
./tests/run_tests.sh
```

Lokálně vygeneruje českou a anglickou řeč přes macOS `say`, spustí oba skripty a zkontroluje výstupy (asi 2 minuty, nic neopouští tvůj počítač).

## Když něco nefunguje

### „whisper-cli not found“

Zkompiluj whisper.cpp znovu:
```bash
cd whisper.cpp && cmake -B build -DGGML_METAL=ON && cmake --build build -j --config Release
```

### „Model not found“

Stáhni modely:
```bash
cd whisper.cpp/models
bash download-ggml-model.sh large-v3
bash download-vad-model.sh silero-v6.2.0
```

### „ffmpeg: command not found“

```bash
brew install ffmpeg
```

### Zacyklený opakovaný text (halucinace)

Skripty to řeší samy dělením na úseky a přes VAD. Pokud se to i tak stane, zkus úseky zkrátit: uprav `CHUNK_MINUTES` na začátku skriptu (výchozí hodnota je 5).

## Licence

MIT, viz [LICENSE](LICENSE).

## Autor

[Jindřich Fáborský](https://www.faborsky.cz), marketér a lektor. Vibe coding a AI v marketingu učím v kurzu [AI First](https://aifirst.cz).

`whisper-cz-en` jsem postavil pro vlastní potřebu a jako učební materiál: v kurzu [Vibe Coding for Marketers](https://vibecodingformarketers.com) ho studenti potkají v lekci o automatizaci podcastu a můžou si ho vzít tak, jak je, nebo z něj udělat základ vlastního nástroje na přepis. Další appky pro foundery a marketéry najdeš na **[faborsky.cz/appky](https://www.faborsky.cz/appky)**.
