# Kontent sxemasi

Bu papka API va web birgalikda ishlatadigan JSON Schema shartnomalarini saqlaydi.
Sxemalar JSON Schema Draft 2020-12 formatida.

## Sxemalar

- `schemas/lesson-frontmatter.schema.json` — `lesson.mdx` YAML frontmatter.
- `schemas/track.schema.json` va `schemas/module.schema.json` — katalog metadata.
- `schemas/scene.schema.json` — `scene.json`; 7 tagacha captionli qadam va
  kamida bitta `predict` boshqaruvi.
- `schemas/quiz.schema.json` — `quiz.yaml`; aynan 3 ta savol.
- `schemas/glossary.schema.json` — `glossary.yaml`; `uz`, `ru`, yoki `en`
  terminlari va bolalarcha hamda rasmiy ta'riflar.

Frontmatter `slug`, `title`, `track`, `module`, `order`, `estimatedMinutes`,
`prerequisites`, va `analogy.name`/`analogy.limit` maydonlarini talab qiladi.
`order` nol dan boshlanadi; dars 5–10 daqiqa davom etadi. `track`, `module`, va
`slug` papka nomlariga mos keladi.

YAML fayllari avval JSON qiymatiga parse qilinadi, keyin mos sxema bilan
tekshiriladi. Barcha darslar `content/` ichidagi bir xil papka tuzilmasidan
foydalanadi. Hozirgi formatda `lesson.mdx` o'zbekcha manba; boshqa tillar uchun
fayl joylashuvi keyingi localization vazifasida belgilanadi.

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
        └── glossary.yaml
```

`track.yaml` va `module.yaml` metadata maydonlari tegishli JSON Schema bilan
tekshiriladi. Har ikkisi `slug`, `title`, `summary`, `order`, va `status`
saqlaydi; modul `level` hamda `estimatedMinutes` ni ham olishi mumkin.

`lesson.mdx` frontmatter'dan keyin `<Hook>`, `<Scene>`, `<Practice>`, va
`<Recall>` bloklarini shu tartibda saqlaydi. Importer katalog manifestlari va
frontmatter'ni tekshiradi; barcha JSON Schema qoidalarini content-lint tekshiradi.
`make content-lint` har bir darsning scena, quiz, glossary va practice fayllarini
ham tekshiradi. Tarjima fayllarining manba formati M2-09 vazifasida belgilanadi.
