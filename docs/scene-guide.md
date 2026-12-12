# Sahna yaratish qo'llanmasi

Bu qo'llanma dars mualliflari uchun: `scene.json` qanday yoziladi, qanday
tekshiriladi va qaysi vizual tur qaysi tushunchaga mos keladi.

## 1. Sahna qayerda turadi

Har dars papkasida bitta `scene.json` bo'ladi:

```text
content/<track>/<module>/<lesson>/
  lesson.mdx        ← <Scene id="..." /> shu sahnani ko'rsatadi
  scene.json        ← sahna hujjati (shu qo'llanma)
  quiz.yaml
  practice.py
  glossary.yaml
  translations/ru.mdx, translations/en.mdx
```

`scene.json` dagi `id` lesson MDX'dagi `<Scene id="...">` bilan bir xil bo'lishi
kerak. Sxema manbasi: `packages/content-schema/schemas/scene.schema.json`.
TypeScript tiplari va validator: `apps/web/src/lib/scenes/`.

## 2. Format (v1)

```json
{
  "id": "variable-scene",
  "actors": [{ "id": "quti", "type": "box", "label": "Quti" }],
  "steps": [
    {
      "caption": "Bo‘sh quti turadi.",
      "do": [{ "type": "show", "actor": "quti" }]
    },
    {
      "caption": "Qutiga 5 tushadi.",
      "do": [{ "type": "set", "actor": "quti", "value": 5 }]
    }
  ],
  "controls": [{ "type": "predict", "question": "Qanday qiymat qoladi?" }]
}
```

### Actors

| Maydon   | Talab                                                         |
| -------- | ------------------------------------------------------------- |
| `id`     | slug (`a-z0-9-`), sahnada noyob                               |
| `type`   | slug; mavjud turlari pastda                                   |
| `label`  | bo'sh emas matn (ba'zi turlarda maxsus format, pastga qarang) |
| `parent` | ixtiyoriy — ota actor id'si (daraxt/graf uchun)               |

### Steps (1–7 ta)

Har qadamda `caption` (bola tilida, qisqa jumla) va bitta `do` action:

| Action | Ma'nosi                                           |
| ------ | ------------------------------------------------- |
| `show` | actorni ko'rsatish                                |
| `hide` | actorni yashirish                                 |
| `set`  | actor qiymatini belgilash (son/matn/bool/null)    |
| `keep` | qiymat saqlanishini belgilash (holat o'zgarmaydi) |

### Controls

- `predict` — majburiy, kamida bitta. `question` + ixtiyoriy `options`
  (kamida 2 ta, noyob) va `answer` (options ichidan). Oxirgi qadamda o'quvchi
  avval taxmin qiladi, keyin qiymatlar ochiladi.
- `slider` — ixtiyoriy parametr: `label`, `min < max`, ixtiyoriy `step`,
  `default`, `unit`. Birinchi slider `plot` sahnalarida egri chiziqni siljitadi.

### Edges (ixtiyoriy)

`edges: [{ "from": "...", "to": "..." }]` — graf qirralari. Bo'lmasa qirralar
actor `parent` havolalaridan chiqariladi. Noma'lum actor va takroriy qirra
xato hisoblanadi.

## 3. Sahna turlari

| `type`      | Qachon ishlatiladi                      | Maxsus format                                                       |
| ----------- | --------------------------------------- | ------------------------------------------------------------------- |
| `box`       | qiymat saqlovchi quti, umumiy obyekt    | —                                                                   |
| `flow`      | jarayon bosqichlari (tartib bilan)      | raqam + strelka                                                     |
| `tree`      | Git commit daraxti, ierarxiya           | `parent` bilan                                                      |
| `graph`     | graf, neyron tarmoq qatlamlari          | `edges`/`parent`                                                    |
| `plot`      | gradient descent, funksiya grafigi      | `set` = nuqta x qiymati, 1-slider = minimum                         |
| `memory`    | xotira kataklari (o'zgaruvchi = qiymat) | —                                                                   |
| `code`      | kod bajarilish qadamlari                | label = kod matni ( `\n` qatorlar), `set` = qator indeksi           |
| `table`     | DataFrame, jadval                       | label = `Sarlavha\nUstun1\|Ustun2\nqator...`, `set` = qator indeksi |
| `embedding` | vektor fazo, klasterlar                 | `set` = `"x,y"` koordinata (-1..1)                                  |
| `terminal`  | virtual terminal (ls/cd/cat...)         | label = fayl deklaratsiyalari (pastga qarang)                       |

### Terminal deklaratsiyasi

```text
docs/
docs/salom.txt = Salom, dunyo!
readme.txt = Boshlang
```

`path/` — papka, `path = matn` — fayl. Buyruqlar: `pwd`, `ls`, `cd`, `cat`,
`echo`, `clear`, `help`. Hammasi xotirada — haqiqiy tizimga murojaat yo'q.

## 4. Yaxshi sahna qoidalari

1. **Bitta g'oya, bitta sahna.** 7 qadamdan oshmang; har qadam bitta o'zgarish.
2. **Avval taxmin, keyin javob.** `predict` savolini oxirgi qadamda gozal
   javob tasdiqlasin — qiymatlar taxmindan oldin yashirin bo'ladi.
3. **Caption — bola tili.** Qisqa jumla (15 so'zdan kam), termin birinchi
   chiqishida `<GlossaryTip>` bilan lesson MDX'da beriladi.
4. **Qiymatlar haqiqatni aks ettirsin.** Kod sahnasida qator indekslari va
   xotira qiymatlari `lesson.mdx` dagi kod bilan bir xil bo'lsin.
5. **Sluglar barqaror.** `id` va actor id'lar = o'zgarmas shartnoma; o'zgartirsangiz
   lesson sahifasi ham yangilanishi kerak.

## 5. Tekshirish

```bash
make content-lint        # sxema + tuzilma + jumla/glossary tekshiruvlari
make import-content      # DB ga yuklash (idempotent)
cd apps/web && pnpm exec vitest run # validator + player unit testlari
```

Storybook'da yangi sahna turini ko'rish uchun `ScenePlayer` stories'iga
namuna qo'shing (`apps/web/src/components/scenes/scene-player.stories.tsx`).

## 6. To'liq misol: gradient descent

```json
{
  "id": "gradient-descent",
  "actors": [{ "id": "nuqta", "type": "plot", "label": "Hozirgi x" }],
  "steps": [
    {
      "caption": "Nuqta parabolada chiqadi.",
      "do": [{ "type": "show", "actor": "nuqta" }]
    },
    {
      "caption": "Nuqta chapdan boshlaydi.",
      "do": [{ "type": "set", "actor": "nuqta", "value": -4 }]
    },
    {
      "caption": "Bir qadam minimum tomon.",
      "do": [{ "type": "set", "actor": "nuqta", "value": -1.5 }]
    },
    {
      "caption": "Nuqta minimumga yetdi.",
      "do": [{ "type": "set", "actor": "nuqta", "value": 1 }]
    }
  ],
  "controls": [
    {
      "type": "predict",
      "question": "Nuqta qayerda to'xtaydi?",
      "options": ["1", "-4"],
      "answer": "1"
    },
    {
      "type": "slider",
      "label": "Minimum (a)",
      "min": -3,
      "max": 3,
      "step": 0.5,
      "default": 1
    }
  ]
}
```

> Eslatma: qo'llanma v1 formatni tasvirlaydi. Yangi sahna turi kerak bo'lsa —
> sxema major o'zgarishi sifatida (yangi actor `type`), mavjud maydonlarni
> buzmasdan qo'shing.
