# Kontent sxemasi

Bu papka API va web birgalikda ishlatadigan JSON Schema shartnomalarini saqlaydi.
Sxemalar JSON Schema Draft 2020-12 formatida.

## Sxemalar

- `schemas/lesson-frontmatter.schema.json` — `lesson.mdx` YAML frontmatter.
- `schemas/lesson-translation.schema.json` — `translations/{ru,en}.mdx` frontmatter.
- `schemas/track.schema.json` va `schemas/module.schema.json` — katalog metadata
  va ixtiyoriy `translations` ro'yxati.
- `schemas/scene.schema.json` — `scene.json`; 7 tagacha captionli qadam va
  kamida bitta `predict` boshqaruvi.
- `schemas/quiz.schema.json` — `quiz.yaml`; aynan 3 ta savol. `short_text`
  savolida `answer` (va ixtiyoriy `accepted` variantlar) talab qilinadi.
- `schemas/practice-tests.schema.json` — ixtiyoriy `practice.yaml` testlari
  (`name` + `code` assertlari, Pyodide'da boshlang'ich koddan keyin ishlaydi).
- `schemas/glossary.schema.json` — `glossary.yaml`; `uz`, `ru`, yoki `en`
  terminlari va bolalarcha hamda rasmiy ta'riflar.

Frontmatter `slug`, `title`, `track`, `module`, `order`, `estimatedMinutes`,
`prerequisites`, va `analogy.name`/`analogy.limit` maydonlarini talab qiladi.
`order` nol dan boshlanadi; dars 5–10 daqiqa davom etadi. `track`, `module`, va
`slug` papka nomlariga mos keladi.

YAML fayllari avval JSON qiymatiga parse qilinadi, keyin mos sxema bilan
tekshiriladi. Barcha darslar `content/` ichidagi bir xil papka tuzilmasidan
foydalanadi.

## Tarjima formati

`lesson.mdx` o'zbekcha manba. Rus va ingliz tillari alohida fayllarda:

- `track.yaml`/`module.yaml`: `translations` ro'yxati, har bir element
  `locale` (`ru` yoki `en`), `title`, va `summary` saqlaydi. Asosiy
  `title`/`summary` maydonlari `uz` hisoblanadi.
- `translations/ru.mdx` va `translations/en.mdx`: frontmatter `title` va
  ixtiyoriy `summary`, keyin to'liq MDX tanasi. Ikkala fayl ham majburiy.

Importer tarjimalarni `locale` bo'yicha upsert qiladi. Catalog va roadmap
API'lari `?locale=` parametrini oladi va tarjima topilmasa `uz` ga qaytadi.

## Papka tuzilmasi

```text
content/<track>/
├── track.yaml
└── <module>/
    ├── module.yaml
    └── <lesson-slug>/
        ├── lesson.mdx
        ├── scene.json
        ├── quiz.yaml
        ├── practice.py
        ├── glossary.yaml
        └── translations/
            ├── ru.mdx
            └── en.mdx
```

`track.yaml` va `module.yaml` metadata maydonlari tegishli JSON Schema bilan
tekshiriladi. Har ikkisi `slug`, `title`, `summary`, `order`, va `status`
saqlaydi; modul `level` hamda `estimatedMinutes` ni ham olishi mumkin.

`lesson.mdx` frontmatter'dan keyin `<Hook>`, `<Scene>`, `<Practice>`, va
`<Recall>` bloklarini shu tartibda saqlaydi. Tarjima fayllari ham xuddi shu
blok tartibini va glossary havolalarini saqlaydi. Importer katalog manifestlari
va frontmatter'ni tekshiradi; barcha JSON Schema qoidalarini content-lint
tekshiradi. `make content-lint` har bir darsning scena, quiz, glossary, practice
va tarjima fayllarini ham tekshiradi.
